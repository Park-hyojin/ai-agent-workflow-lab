import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


def test_create_product(client):
    response = client.post("/products", json={"name": "키보드"})

    assert response.status_code == 201
    body = response.json()
    assert body.keys() == {"id", "name", "stock"}
    assert isinstance(body["id"], int)
    assert body["name"] == "키보드"
    assert body["stock"] == 0


def test_get_product(client):
    create_response = client.post("/products", json={"name": "키보드"})
    assert create_response.status_code == 201
    created = create_response.json()

    response = client.get(f"/products/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_product_returns_stored_stock(client):
    create_response = client.post("/products", json={"name": "키보드"})
    assert create_response.status_code == 201
    product_id = create_response.json()["id"]
    with database.connect() as connection:
        connection.execute("UPDATE products SET stock = 7 WHERE id = ?", (product_id,))

    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200
    assert response.json() == {"id": product_id, "name": "키보드", "stock": 7}


def test_get_product_returns_requested_product(client):
    responses = [
        client.post("/products", json={"name": name}) for name in ("키보드", "마우스")
    ]
    assert [response.status_code for response in responses] == [201, 201]
    first, second = (response.json() for response in responses)

    assert first["id"] != second["id"]
    assert client.get(f"/products/{first['id']}").json() == first
    assert client.get(f"/products/{second['id']}").json() == second


def test_get_product_accepts_max_id(client):
    max_id = 2**63 - 1
    with database.connect() as connection:
        connection.execute(
            "INSERT INTO products (id, name, stock) VALUES (?, ?, ?)",
            (max_id, "키보드", 7),
        )

    response = client.get(f"/products/{max_id}")

    assert response.status_code == 200
    assert response.json() == {"id": max_id, "name": "키보드", "stock": 7}


def test_create_product_strips_name(client):
    response = client.post("/products", json={"name": "  무선 키보드  "})

    assert response.status_code == 201
    created = response.json()
    assert created["name"] == "무선 키보드"
    assert client.get(f"/products/{created['id']}").json() == created


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("a", "a"),
        ("a" * 100, "a" * 100),
        (f" {'a' * 100} ", "a" * 100),
    ],
    ids=["min", "max", "max-after-strip"],
)
def test_create_product_accepts_name_length_boundary(client, name, expected):
    response = client.post("/products", json={"name": name})

    assert response.status_code == 201
    assert response.json()["name"] == expected


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": None},
        {"name": 123},
        {"name": ""},
        {"name": "   "},
        {"name": "a" * 101},
    ],
    ids=["missing", "null", "number", "empty", "blank", "too-long"],
)
def test_create_product_rejects_invalid_name(client, payload):
    response = client.post("/products", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "body",
    [
        '{"name": 1e309}',
        '{"name": NaN}',
        r'{"name": "\ud800"}',
        '{"name": ' + "[" * 1000 + "]" * 1000 + "}",
    ],
    ids=["infinity", "nan", "lone-surrogate", "deep-nesting"],
)
def test_create_product_rejects_unserializable_input(client, body):
    # 서버 예외를 다시 발생시키지 않고 실제 응답의 상태 코드를 확인한다.
    raw_client = TestClient(app, raise_server_exceptions=False)

    response = raw_client.post(
        "/products", content=body, headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "name"]
    with database.connect() as connection:
        count = connection.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    assert count == 0


def test_create_product_rejects_undecodable_body(client):
    raw_client = TestClient(app, raise_server_exceptions=False)

    response = raw_client.post(
        "/products", content=b"\xff", headers={"Content-Type": "text/plain"}
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body"]
    with database.connect() as connection:
        count = connection.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    assert count == 0


def test_get_product_not_found(client):
    response = client.get("/products/1")

    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}


@pytest.mark.parametrize("product_id", ["abc", "0", str(2**63)])
def test_get_product_rejects_invalid_id(client, product_id):
    response = client.get(f"/products/{product_id}")

    assert response.status_code == 422


def test_product_persists_after_restart():
    with TestClient(app) as first_client:
        response = first_client.post("/products", json={"name": "키보드"})
        assert response.status_code == 201
        created = response.json()

    with TestClient(app) as second_client:
        response = second_client.get(f"/products/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created
