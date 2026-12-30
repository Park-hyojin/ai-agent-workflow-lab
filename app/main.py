import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, NoReturn

from fastapi import FastAPI, HTTPException, Path, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StringConstraints

from app.database import connect, init_db

SQLITE_MAX_INTEGER = 2**63 - 1
# 입출고 요청당 최대 수량. 실습용 정책이며 실제 업무 기준이 아니다.
MAX_STOCK_QUANTITY = 1_000_000

ProductId = Annotated[int, Path(ge=1, le=SQLITE_MAX_INTEGER)]


class ProductCreate(BaseModel):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]


class ProductResponse(BaseModel):
    id: int
    name: str
    stock: int


class StockChange(BaseModel):
    quantity: Annotated[int, Field(strict=True, ge=1, le=MAX_STOCK_QUANTITY)]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(title="AI Agent Workflow Lab", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """기본 422 응답을 유지하고, 직렬화할 수 없을 때만 입력값을 제외한다."""
    try:
        return await request_validation_exception_handler(request, error)
    except (ValueError, RecursionError):
        # 무한대, NaN, 잘못된 유니코드, 지나치게 깊은 중첩은 응답에 담을 수 없다.
        details = [
            {key: value for key, value in detail.items() if key != "input"}
            for detail in error.errors()
        ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": jsonable_encoder(details)},
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate) -> ProductResponse:
    with connect() as connection:
        product_id, name, stock = connection.execute(
            "INSERT INTO products (name) VALUES (?) RETURNING id, name, stock",
            (product.name,),
        ).fetchone()
    return ProductResponse(id=product_id, name=name, stock=stock)


@app.get("/products/{product_id}")
def get_product(product_id: ProductId) -> ProductResponse:
    with connect() as connection:
        row = connection.execute(
            "SELECT id, name, stock FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return ProductResponse(id=row[0], name=row[1], stock=row[2])


def raise_stock_update_error(
    connection: sqlite3.Connection, product_id: int, conflict_detail: str
) -> NoReturn:
    """재고가 갱신되지 않은 원인을 상품 없음(404)과 재고 충돌(409)로 구분한다."""
    product = connection.execute(
        "SELECT 1 FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=conflict_detail)


@app.post("/products/{product_id}/stock/receive")
def receive_stock(product_id: ProductId, change: StockChange) -> ProductResponse:
    with connect() as connection:
        row = connection.execute(
            """
            UPDATE products SET stock = stock + :quantity
            WHERE id = :id AND stock <= :limit
            RETURNING id, name, stock
            """,
            {
                "id": product_id,
                "quantity": change.quantity,
                "limit": SQLITE_MAX_INTEGER - change.quantity,
            },
        ).fetchone()
        if row is None:
            raise_stock_update_error(connection, product_id, "Stock limit exceeded")
    return ProductResponse(id=row[0], name=row[1], stock=row[2])


@app.post("/products/{product_id}/stock/issue")
def issue_stock(product_id: ProductId, change: StockChange) -> ProductResponse:
    with connect() as connection:
        row = connection.execute(
            """
            UPDATE products SET stock = stock - :quantity
            WHERE id = :id AND stock >= :quantity
            RETURNING id, name, stock
            """,
            {"id": product_id, "quantity": change.quantity},
        ).fetchone()
        if row is None:
            raise_stock_update_error(connection, product_id, "Insufficient stock")
    return ProductResponse(id=row[0], name=row[1], stock=row[2])
