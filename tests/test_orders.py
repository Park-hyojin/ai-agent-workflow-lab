import sqlite3
import sys

import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app

INVALID_QUANTITIES = [
    pytest.param({}, id="missing"),
    pytest.param({"quantity": None}, id="null"),
    pytest.param({"quantity": "10"}, id="string"),
    pytest.param({"quantity": 10.0}, id="integral-float"),
    pytest.param({"quantity": 1.5}, id="fractional-float"),
    pytest.param({"quantity": True}, id="boolean"),
    pytest.param({"quantity": 0}, id="zero"),
    pytest.param({"quantity": -1}, id="negative"),
    pytest.param({"quantity": 1_000_001}, id="above-max"),
    pytest.param({"quantity": 10**30}, id="huge"),
]
INVALID_PRODUCT_IDS = [
    pytest.param({}, id="missing"),
    pytest.param({"product_id": None}, id="null"),
    pytest.param({"product_id": "1"}, id="string"),
    pytest.param({"product_id": 1.0}, id="integral-float"),
    pytest.param({"product_id": 1.5}, id="fractional-float"),
    pytest.param({"product_id": True}, id="boolean"),
    pytest.param({"product_id": 0}, id="zero"),
    pytest.param({"product_id": -1}, id="negative"),
    pytest.param({"product_id": 2**63}, id="above-max"),
]


@pytest.fixture
def product(client):
    response = client.post("/products", json={"name": "키보드"})
    assert response.status_code == 201
    return response.json()


def set_stock(product_id, stock):
    with database.connect() as connection:
        connection.execute(
            "UPDATE products SET stock = ? WHERE id = ?", (stock, product_id)
        )


def get_stock(product_id):
    with database.connect() as connection:
        return connection.execute(
            "SELECT stock FROM products WHERE id = ?", (product_id,)
        ).fetchone()[0]


def get_orders():
    with database.connect() as connection:
        return connection.execute(
            "SELECT id, product_id, quantity, status FROM orders ORDER BY id"
        ).fetchall()


def test_create_order_records_order_and_decreases_stock(client, product):
    set_stock(product["id"], 10)

    response = client.post("/orders", json={"product_id": product["id"], "quantity": 3})

    assert response.status_code == 201
    orders = get_orders()
    assert len(orders) == 1
    order_id = orders[0][0]
    assert orders == [(order_id, product["id"], 3, "completed")]
    assert response.json() == {
        "id": order_id,
        "product_id": product["id"],
        "quantity": 3,
        "status": "completed",
    }
    # 3 == 3.0이므로 값 비교만으로는 실수 응답을 구분할 수 없다.
    for field in ("id", "product_id", "quantity"):
        assert type(response.json()[field]) is int, field
    assert get_stock(product["id"]) == 7


def test_create_order_can_empty_stock(client, product):
    set_stock(product["id"], 10)

    response = client.post(
        "/orders", json={"product_id": product["id"], "quantity": 10}
    )

    assert response.status_code == 201
    assert [order[1:] for order in get_orders()] == [(product["id"], 10, "completed")]
    assert get_stock(product["id"]) == 0


@pytest.mark.parametrize(("quantity", "expected"), [(1, 999_999), (1_000_000, 0)])
def test_create_order_accepts_quantity_boundary(client, product, quantity, expected):
    set_stock(product["id"], 1_000_000)

    response = client.post(
        "/orders", json={"product_id": product["id"], "quantity": quantity}
    )

    assert response.status_code == 201
    assert response.json()["quantity"] == quantity
    assert [order[1:] for order in get_orders()] == [
        (product["id"], quantity, "completed")
    ]
    assert get_stock(product["id"]) == expected


def test_create_order_changes_only_requested_product(client, product):
    other_response = client.post("/products", json={"name": "마우스"})
    assert other_response.status_code == 201
    other = other_response.json()
    set_stock(product["id"], 20)
    set_stock(other["id"], 10)

    response = client.post("/orders", json={"product_id": other["id"], "quantity": 3})

    assert response.status_code == 201
    assert response.json()["product_id"] == other["id"]
    orders = get_orders()
    assert [order[1:] for order in orders] == [(other["id"], 3, "completed")]
    assert response.json()["id"] == orders[0][0]
    # 두 ID가 같으면 서로 바뀌어도 알 수 없으므로 전제를 확인한다.
    assert orders[0][0] != other["id"]
    assert get_stock(product["id"]) == 20
    assert get_stock(other["id"]) == 7


def test_create_order_accumulates(client, product):
    set_stock(product["id"], 10)
    responses = []
    stocks = []

    for quantity in (3, 2):
        responses.append(
            client.post(
                "/orders", json={"product_id": product["id"], "quantity": quantity}
            )
        )
        stocks.append(get_stock(product["id"]))

    assert [response.status_code for response in responses] == [201, 201]
    assert stocks == [7, 5]
    first_id, second_id = (response.json()["id"] for response in responses)
    assert first_id != second_id
    assert get_orders() == [
        (first_id, product["id"], 3, "completed"),
        (second_id, product["id"], 2, "completed"),
    ]


def test_create_order_accepts_max_product_id(client):
    max_id = 2**63 - 1
    with database.connect() as connection:
        connection.execute(
            "INSERT INTO products (id, name, stock) VALUES (?, ?, ?)",
            (max_id, "키보드", 10),
        )

    response = client.post("/orders", json={"product_id": max_id, "quantity": 3})

    assert response.status_code == 201
    assert response.json()["product_id"] == max_id
    assert [order[1:] for order in get_orders()] == [(max_id, 3, "completed")]
    assert get_stock(max_id) == 7


def test_create_order_ignores_extra_fields(client, product):
    set_stock(product["id"], 10)

    response = client.post(
        "/orders",
        json={"product_id": product["id"], "quantity": 3, "status": "cancelled"},
    )

    assert response.status_code == 201
    assert response.json()["status"] == "completed"
    assert [order[1:] for order in get_orders()] == [(product["id"], 3, "completed")]
    assert get_stock(product["id"]) == 7


@pytest.mark.parametrize(
    ("existing_database", "expected_stock"),
    [("legacy_database", 7), ("stock_database", 14)],
)
def test_create_order_on_existing_database(request, existing_database, expected_stock):
    request.getfixturevalue(existing_database)

    with TestClient(app) as client:
        receive_response = client.post(
            "/products/1/stock/receive", json={"quantity": 10}
        )
        response = client.post("/orders", json={"product_id": 1, "quantity": 3})

    assert receive_response.status_code == 200
    assert response.status_code == 201
    assert [order[1:] for order in get_orders()] == [(1, 3, "completed")]
    assert get_stock(1) == expected_stock


@pytest.mark.parametrize("fields", INVALID_QUANTITIES)
def test_create_order_rejects_invalid_quantity(client, product, fields):
    set_stock(product["id"], 2_000_000)

    response = client.post("/orders", json={"product_id": product["id"], **fields})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]
    assert get_stock(product["id"]) == 2_000_000
    assert get_orders() == []


@pytest.mark.parametrize("fields", INVALID_PRODUCT_IDS)
def test_create_order_rejects_invalid_product_id(client, product, fields):
    # "1", 1.0, true가 정수로 변환되면 실제 상품을 가리켜야 자동 변환을 검출한다.
    assert product["id"] == 1
    set_stock(product["id"], 2_000_000)

    response = client.post("/orders", json={"quantity": 3, **fields})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "product_id"]
    assert get_stock(product["id"]) == 2_000_000
    assert get_orders() == []


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ('{"product_id": 1e309, "quantity": 3}', "product_id"),
        ('{"product_id": 1, "quantity": 1e309}', "quantity"),
    ],
    ids=["product-id", "quantity"],
)
def test_create_order_rejects_unserializable_input(client, product, body, field):
    set_stock(product["id"], 7)
    # 서버 예외를 다시 발생시키지 않고 실제 응답의 상태 코드를 확인한다.
    raw_client = TestClient(app, raise_server_exceptions=False)

    response = raw_client.post(
        "/orders", content=body, headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422
    assert [error["loc"] for error in response.json()["detail"]] == [["body", field]]
    assert "input" not in response.json()["detail"][0]
    assert get_stock(product["id"]) == 7
    assert get_orders() == []


@pytest.mark.parametrize("field", ["product_id", "quantity"])
def test_create_order_returns_400_above_int_digit_limit(client, product, field):
    set_stock(product["id"], 7)
    digit_limit = sys.get_int_max_str_digits()
    assert digit_limit > 0  # 0이면 제한이 꺼져 있어 이 테스트의 전제가 성립하지 않는다.
    values = {"product_id": str(product["id"]), "quantity": "3"}
    values[field] = "9" * (digit_limit + 1)

    response = client.post(
        "/orders",
        content=(
            f'{{"product_id": {values["product_id"]}, "quantity": {values["quantity"]}}}'
        ),
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "There was an error parsing the body"}
    assert get_stock(product["id"]) == 7
    assert get_orders() == []


def test_create_order_returns_422_for_json_syntax_error(client, product):
    set_stock(product["id"], 7)

    response = client.post(
        "/orders",
        content='{"product_id": 1, "quantity": }',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "json_invalid"
    assert get_stock(product["id"]) == 7
    assert get_orders() == []


@pytest.mark.parametrize(
    ("stock", "quantity"), [(10, 11), (0, 1)], ids=["partial-stock", "empty-stock"]
)
def test_create_order_rejects_exceeding_stock(client, product, stock, quantity):
    set_stock(product["id"], stock)

    response = client.post(
        "/orders", json={"product_id": product["id"], "quantity": quantity}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Insufficient stock"}
    assert get_stock(product["id"]) == stock
    assert get_orders() == []


def test_create_order_rejection_preserves_existing_order(client, product):
    set_stock(product["id"], 10)
    accepted = client.post("/orders", json={"product_id": product["id"], "quantity": 3})
    assert accepted.status_code == 201

    rejected = client.post("/orders", json={"product_id": product["id"], "quantity": 8})

    assert rejected.status_code == 409
    assert rejected.json() == {"detail": "Insufficient stock"}
    assert get_stock(product["id"]) == 7
    assert get_orders() == [(accepted.json()["id"], product["id"], 3, "completed")]


def test_create_order_product_not_found(client, product):
    set_stock(product["id"], 7)

    response = client.post(
        "/orders", json={"product_id": product["id"] + 1, "quantity": 3}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}
    assert get_stock(product["id"]) == 7
    assert get_orders() == []


def test_create_order_validates_input_before_product(client, product):
    set_stock(product["id"], 7)

    response = client.post(
        "/orders", json={"product_id": product["id"] + 1, "quantity": -1}
    )

    assert response.status_code == 422
    assert [error["loc"] for error in response.json()["detail"]] == [
        ["body", "quantity"]
    ]
    assert get_stock(product["id"]) == 7
    assert get_orders() == []


def test_create_order_rolls_back_when_insert_fails(client, product):
    set_stock(product["id"], 10)
    # 재고가 7로 차감된 상태에서만 실패하므로 차감 이후의 저장 실패를 재현한다.
    with database.connect() as connection:
        connection.execute(
            """
            CREATE TRIGGER fail_order_insert BEFORE INSERT ON orders
            BEGIN
                SELECT RAISE(ABORT, 'forced order failure')
                FROM products
                WHERE id = NEW.product_id AND stock = 7;
            END
            """
        )
    order = {"product_id": product["id"], "quantity": 3}

    with pytest.raises(sqlite3.IntegrityError, match="forced order failure"):
        client.post("/orders", json=order)

    assert get_stock(product["id"]) == 10
    assert get_orders() == []

    # 서버 예외를 다시 발생시키지 않고 실제 응답을 확인한다.
    raw_client = TestClient(app, raise_server_exceptions=False)
    response = raw_client.post("/orders", json=order)

    assert response.status_code == 500
    assert response.text == "Internal Server Error"
    assert get_stock(product["id"]) == 10
    assert get_orders() == []
