import sys

import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app

INVALID_PAYLOADS = [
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
INVALID_PRODUCT_IDS = ["abc", "0", str(2**63)]
# 파싱은 되지만 오류 응답에 그대로 담으면 JSON으로 직렬화할 수 없는 본문
UNSERIALIZABLE_BODIES = [
    pytest.param('{"quantity": 1e309}', id="infinity"),
    pytest.param('{"quantity": NaN}', id="nan"),
    pytest.param(r'{"quantity": "\ud800"}', id="lone-surrogate"),
    pytest.param('{"quantity": ' + "[" * 1000 + "]" * 1000 + "}", id="deep-nesting"),
    pytest.param('{"other": 1e309}', id="missing-with-infinity"),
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


def get_stock(client, product_id):
    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    return response.json()["stock"]


@pytest.mark.parametrize("action", ["receive", "issue"])
@pytest.mark.parametrize("body", UNSERIALIZABLE_BODIES)
def test_stock_change_rejects_unserializable_input(client, product, action, body):
    set_stock(product["id"], 7)
    # 서버 예외를 다시 발생시키지 않고 실제 응답의 상태 코드를 확인한다.
    raw_client = TestClient(app, raise_server_exceptions=False)

    response = raw_client.post(
        f"/products/{product['id']}/stock/{action}",
        content=body,
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]
    assert get_stock(client, product["id"]) == 7


@pytest.mark.parametrize("action", ["receive", "issue"])
def test_stock_change_rejects_undecodable_body(client, product, action):
    set_stock(product["id"], 7)
    raw_client = TestClient(app, raise_server_exceptions=False)

    response = raw_client.post(
        f"/products/{product['id']}/stock/{action}",
        content=b"\xff",
        headers={"Content-Type": "text/plain"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body"]
    assert get_stock(client, product["id"]) == 7


@pytest.mark.parametrize("action", ["receive", "issue"])
def test_stock_change_returns_400_above_int_digit_limit(client, product, action):
    set_stock(product["id"], 7)
    digit_limit = sys.get_int_max_str_digits()
    assert digit_limit > 0  # 0이면 제한이 꺼져 있어 이 테스트의 전제가 성립하지 않는다.

    response = client.post(
        f"/products/{product['id']}/stock/{action}",
        content='{"quantity": ' + "9" * (digit_limit + 1) + "}",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "There was an error parsing the body"}
    assert get_stock(client, product["id"]) == 7


@pytest.mark.parametrize("action", ["receive", "issue"])
def test_stock_change_returns_422_at_int_digit_limit(client, product, action):
    set_stock(product["id"], 7)
    digit_limit = sys.get_int_max_str_digits()
    assert digit_limit > 0

    response = client.post(
        f"/products/{product['id']}/stock/{action}",
        content='{"quantity": ' + "9" * digit_limit + "}",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]
    assert get_stock(client, product["id"]) == 7


@pytest.mark.parametrize("action", ["receive", "issue"])
def test_stock_change_returns_422_for_json_syntax_error(client, product, action):
    set_stock(product["id"], 7)

    response = client.post(
        f"/products/{product['id']}/stock/{action}",
        content='{"quantity": }',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "json_invalid"
    assert get_stock(client, product["id"]) == 7


@pytest.mark.parametrize("action", ["receive", "issue"])
def test_stock_change_keeps_default_validation_error(client, product, action):
    response = client.post(
        f"/products/{product['id']}/stock/{action}", json={"quantity": 1.5}
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": [
            {
                "type": "int_type",
                "loc": ["body", "quantity"],
                "msg": "Input should be a valid integer",
                "input": 1.5,
            }
        ]
    }


def test_receive_stock_increases_stock(client, product):
    expected = {"id": product["id"], "name": "키보드", "stock": 10}

    response = client.post(
        f"/products/{product['id']}/stock/receive", json={"quantity": 10}
    )

    assert response.status_code == 200
    assert response.json() == expected
    assert client.get(f"/products/{product['id']}").json() == expected


def test_receive_stock_accumulates(client, product):
    url = f"/products/{product['id']}/stock/receive"

    responses = [client.post(url, json={"quantity": quantity}) for quantity in (10, 5)]

    assert [response.status_code for response in responses] == [200, 200]
    assert [response.json()["stock"] for response in responses] == [10, 15]
    assert get_stock(client, product["id"]) == 15


def test_receive_stock_changes_only_requested_product(client, product):
    other_response = client.post("/products", json={"name": "마우스"})
    assert other_response.status_code == 201
    other = other_response.json()
    set_stock(product["id"], 3)
    set_stock(other["id"], 20)

    response = client.post(
        f"/products/{other['id']}/stock/receive", json={"quantity": 10}
    )

    assert response.status_code == 200
    assert response.json() == {"id": other["id"], "name": "마우스", "stock": 30}
    assert get_stock(client, product["id"]) == 3
    assert get_stock(client, other["id"]) == 30


def test_receive_stock_persists_after_restart():
    with TestClient(app) as first_client:
        create_response = first_client.post("/products", json={"name": "키보드"})
        assert create_response.status_code == 201
        product_id = create_response.json()["id"]
        response = first_client.post(
            f"/products/{product_id}/stock/receive", json={"quantity": 10}
        )
        assert response.status_code == 200

    with TestClient(app) as second_client:
        assert get_stock(second_client, product_id) == 10


def test_receive_stock_on_legacy_database(legacy_database):
    with TestClient(app) as client:
        response = client.post("/products/1/stock/receive", json={"quantity": 10})

    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "키보드", "stock": 10}


@pytest.mark.parametrize("payload", INVALID_PAYLOADS)
def test_receive_stock_rejects_invalid_quantity(client, product, payload):
    set_stock(product["id"], 7)

    response = client.post(f"/products/{product['id']}/stock/receive", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]
    assert get_stock(client, product["id"]) == 7


@pytest.mark.parametrize("quantity", [1, 1_000_000])
def test_receive_stock_accepts_quantity_boundary(client, product, quantity):
    response = client.post(
        f"/products/{product['id']}/stock/receive", json={"quantity": quantity}
    )

    assert response.status_code == 200
    assert response.json()["stock"] == quantity
    assert get_stock(client, product["id"]) == quantity


def test_receive_stock_product_not_found(client, product):
    set_stock(product["id"], 7)

    response = client.post(
        f"/products/{product['id'] + 1}/stock/receive", json={"quantity": 10}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}
    assert get_stock(client, product["id"]) == 7


def test_receive_stock_rejects_exceeding_integer_limit(client, product):
    set_stock(product["id"], 2**63 - 11)

    response = client.post(
        f"/products/{product['id']}/stock/receive", json={"quantity": 11}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Stock limit exceeded"}
    assert get_stock(client, product["id"]) == 2**63 - 11


def test_receive_stock_reaches_integer_limit(client, product):
    set_stock(product["id"], 2**63 - 11)

    response = client.post(
        f"/products/{product['id']}/stock/receive", json={"quantity": 10}
    )

    assert response.status_code == 200
    assert response.json()["stock"] == 2**63 - 1
    assert get_stock(client, product["id"]) == 2**63 - 1


@pytest.mark.parametrize("product_id", INVALID_PRODUCT_IDS)
def test_receive_stock_rejects_invalid_product_id(client, product, product_id):
    set_stock(product["id"], 7)

    response = client.post(
        f"/products/{product_id}/stock/receive", json={"quantity": 10}
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "product_id"]
    assert get_stock(client, product["id"]) == 7


def test_issue_stock_decreases_stock(client, product):
    set_stock(product["id"], 10)
    expected = {"id": product["id"], "name": "키보드", "stock": 7}

    response = client.post(
        f"/products/{product['id']}/stock/issue", json={"quantity": 3}
    )

    assert response.status_code == 200
    assert response.json() == expected
    assert client.get(f"/products/{product['id']}").json() == expected


def test_issue_stock_can_empty_stock(client, product):
    set_stock(product["id"], 10)

    response = client.post(
        f"/products/{product['id']}/stock/issue", json={"quantity": 10}
    )

    assert response.status_code == 200
    assert response.json()["stock"] == 0
    assert get_stock(client, product["id"]) == 0


@pytest.mark.parametrize(("quantity", "expected"), [(1, 999_999), (1_000_000, 0)])
def test_issue_stock_accepts_quantity_boundary(client, product, quantity, expected):
    set_stock(product["id"], 1_000_000)

    response = client.post(
        f"/products/{product['id']}/stock/issue", json={"quantity": quantity}
    )

    assert response.status_code == 200
    assert response.json()["stock"] == expected
    assert get_stock(client, product["id"]) == expected


def test_issue_stock_changes_only_requested_product(client, product):
    other_response = client.post("/products", json={"name": "마우스"})
    assert other_response.status_code == 201
    other = other_response.json()
    set_stock(product["id"], 20)
    set_stock(other["id"], 10)

    response = client.post(f"/products/{other['id']}/stock/issue", json={"quantity": 3})

    assert response.status_code == 200
    assert response.json() == {"id": other["id"], "name": "마우스", "stock": 7}
    assert get_stock(client, product["id"]) == 20
    assert get_stock(client, other["id"]) == 7


@pytest.mark.parametrize("payload", INVALID_PAYLOADS)
def test_issue_stock_rejects_invalid_quantity(client, product, payload):
    set_stock(product["id"], 7)

    response = client.post(f"/products/{product['id']}/stock/issue", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]
    assert get_stock(client, product["id"]) == 7


@pytest.mark.parametrize("product_id", INVALID_PRODUCT_IDS)
def test_issue_stock_rejects_invalid_product_id(client, product, product_id):
    set_stock(product["id"], 7)

    response = client.post(f"/products/{product_id}/stock/issue", json={"quantity": 3})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "product_id"]
    assert get_stock(client, product["id"]) == 7


def test_issue_stock_rejects_exceeding_stock(client, product):
    set_stock(product["id"], 10)

    response = client.post(
        f"/products/{product['id']}/stock/issue", json={"quantity": 11}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Insufficient stock"}
    assert get_stock(client, product["id"]) == 10


def test_issue_stock_rejects_when_stock_is_zero(client, product):
    response = client.post(
        f"/products/{product['id']}/stock/issue", json={"quantity": 1}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Insufficient stock"}
    assert get_stock(client, product["id"]) == 0


def test_issue_stock_product_not_found(client, product):
    set_stock(product["id"], 7)

    response = client.post(
        f"/products/{product['id'] + 1}/stock/issue", json={"quantity": 3}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}
    assert get_stock(client, product["id"]) == 7
