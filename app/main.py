from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, status
from pydantic import BaseModel, StringConstraints

from app.database import connect, init_db

SQLITE_MAX_INTEGER = 2**63 - 1


class ProductCreate(BaseModel):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]


class ProductResponse(BaseModel):
    id: int
    name: str
    stock: int


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(title="AI Agent Workflow Lab", lifespan=lifespan)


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
def get_product(
    product_id: Annotated[int, Path(ge=1, le=SQLITE_MAX_INTEGER)],
) -> ProductResponse:
    with connect() as connection:
        row = connection.execute(
            "SELECT id, name, stock FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return ProductResponse(id=row[0], name=row[1], stock=row[2])
