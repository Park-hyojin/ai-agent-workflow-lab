import sys

import pytest

from app.main import app

RECEIVE_PATH = "/products/{product_id}/stock/receive"
ISSUE_PATH = "/products/{product_id}/stock/issue"

BODY_PARSE_ERROR = (
    "400",
    "요청 본문의 정수가 Python의 정수 변환 제한(기본 4,300자리)을 초과함",
    "There was an error parsing the body",
)
PRODUCT_NOT_FOUND = ("404", "상품이 없음", "Product not found")
STOCK_LIMIT_EXCEEDED = (
    "409",
    "입고 후 재고가 SQLite 정수 최댓값(2^63-1)을 초과함",
    "Stock limit exceeded",
)
INSUFFICIENT_STOCK = ("409", "출고 수량이 현재 재고를 초과함", "Insufficient stock")
ORDER_INSUFFICIENT_STOCK = (
    "409",
    "주문 수량이 현재 재고를 초과함",
    "Insufficient stock",
)


def get_responses(method, path):
    return app.openapi()["paths"][path][method]["responses"]


@pytest.mark.parametrize(
    ("method", "path", "expected"),
    [
        ("get", "/health", {"200"}),
        ("post", "/products", {"201", "400", "422"}),
        ("get", "/products/{product_id}", {"200", "404", "422"}),
        ("post", RECEIVE_PATH, {"200", "400", "404", "409", "422"}),
        ("post", ISSUE_PATH, {"200", "400", "404", "409", "422"}),
        ("post", "/orders", {"201", "400", "404", "409", "422"}),
    ],
)
def test_openapi_status_codes(method, path, expected):
    assert get_responses(method, path).keys() == expected


@pytest.mark.parametrize(
    ("method", "path", "error"),
    [
        ("post", "/products", BODY_PARSE_ERROR),
        ("get", "/products/{product_id}", PRODUCT_NOT_FOUND),
        ("post", RECEIVE_PATH, BODY_PARSE_ERROR),
        ("post", RECEIVE_PATH, PRODUCT_NOT_FOUND),
        ("post", RECEIVE_PATH, STOCK_LIMIT_EXCEEDED),
        ("post", ISSUE_PATH, BODY_PARSE_ERROR),
        ("post", ISSUE_PATH, PRODUCT_NOT_FOUND),
        ("post", ISSUE_PATH, INSUFFICIENT_STOCK),
        ("post", "/orders", BODY_PARSE_ERROR),
        ("post", "/orders", PRODUCT_NOT_FOUND),
        ("post", "/orders", ORDER_INSUFFICIENT_STOCK),
    ],
)
def test_openapi_error_response(method, path, error):
    status_code, description, detail = error

    assert get_responses(method, path).get(status_code) == {
        "description": description,
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                "example": {"detail": detail},
            }
        },
    }


def test_openapi_error_schema():
    schema = app.openapi()["components"]["schemas"].get("ErrorResponse")

    assert schema is not None
    assert schema["type"] == "object"
    assert schema["required"] == ["detail"]
    assert schema["properties"].keys() == {"detail"}
    assert schema["properties"]["detail"]["type"] == "string"


@pytest.mark.parametrize(
    ("method", "path", "success"),
    [
        ("post", "/products", "201"),
        ("get", "/products/{product_id}", "200"),
        ("post", RECEIVE_PATH, "200"),
        ("post", ISSUE_PATH, "200"),
    ],
)
def test_openapi_keeps_success_and_validation_responses(method, path, success):
    responses = get_responses(method, path)

    for status_code, description, schema in [
        (success, "Successful Response", "ProductResponse"),
        ("422", "Validation Error", "HTTPValidationError"),
    ]:
        assert responses[status_code] == {
            "description": description,
            "content": {
                "application/json": {
                    "schema": {"$ref": f"#/components/schemas/{schema}"}
                }
            },
        }


def test_openapi_order_success_and_validation_responses():
    responses = get_responses("post", "/orders")

    for status_code, description, schema in [
        ("201", "Successful Response", "OrderCreateResponse"),
        ("422", "Validation Error", "HTTPValidationError"),
    ]:
        assert responses[status_code] == {
            "description": description,
            "content": {
                "application/json": {
                    "schema": {"$ref": f"#/components/schemas/{schema}"}
                }
            },
        }

    order_schema = app.openapi()["components"]["schemas"]["OrderCreateResponse"]
    for field in ("id", "product_id", "quantity"):
        assert order_schema["properties"][field]["type"] == "integer", field
        assert field in order_schema["required"]


def test_openapi_order_status_allows_only_completed():
    schema = app.openapi()["components"]["schemas"]["OrderCreateResponse"]
    order_status = schema["properties"]["status"]

    # 허용 값이 하나일 때 const와 enum 중 어느 형식으로 표시되어도 비교한다.
    if "const" in order_status:
        allowed = [order_status["const"]]
    else:
        allowed = order_status.get("enum")

    assert allowed == ["completed"], order_status
    assert "status" in schema["required"]


def test_create_product_body_parse_error_matches_documented_detail(client):
    digit_limit = sys.get_int_max_str_digits()
    assert digit_limit > 0

    response = client.post(
        "/products",
        content='{"name": ' + "9" * (digit_limit + 1) + "}",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": BODY_PARSE_ERROR[2]}
