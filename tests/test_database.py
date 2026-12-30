import sqlite3

import pytest

from app import database


@pytest.fixture(params=["new", "legacy"])
def product_id(request):
    """새 DB와 이전 구조에서 반영한 DB에 각각 상품을 등록한다."""
    if request.param == "legacy":
        request.getfixturevalue("legacy_database")
    database.init_db()
    with database.connect() as connection:
        return connection.execute(
            "INSERT INTO products (name) VALUES ('모니터') RETURNING id"
        ).fetchone()[0]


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


@pytest.fixture
def new_database():
    """재고가 7인 상품 1만 있는 새 DB를 만든다."""
    database.init_db()
    with database.connect() as connection:
        connection.execute(
            "INSERT INTO products (id, name, stock) VALUES (1, '키보드', 7)"
        )


def insert_order(product_id, quantity, status):
    with database.connect() as connection:
        connection.execute(
            "INSERT INTO orders (product_id, quantity, status) VALUES (?, ?, ?)",
            (product_id, quantity, status),
        )


def get_orders():
    with database.connect() as connection:
        return connection.execute(
            "SELECT id, product_id, quantity, status FROM orders ORDER BY id"
        ).fetchall()


def test_connect_enables_foreign_keys_on_every_connection():
    states = []
    for _ in range(2):
        with database.connect() as connection:
            states.append(connection.execute("PRAGMA foreign_keys").fetchone()[0])

    assert states == [1, 1]


def test_init_db_creates_stock_with_zero_default():
    database.init_db()

    with database.connect() as connection:
        connection.execute("INSERT INTO products (name) VALUES ('키보드')")
        rows = connection.execute("SELECT name, stock FROM products").fetchall()

    assert rows == [("키보드", 0)]


def test_init_db_adds_stock_to_legacy_database(legacy_database):
    database.init_db()

    with database.connect() as connection:
        rows = connection.execute(
            "SELECT id, name, stock FROM products ORDER BY id"
        ).fetchall()

    assert rows == [(1, "키보드", 0), (2, "마우스", 0)]


def test_init_db_preserves_existing_stock(legacy_database):
    database.init_db()
    set_stock(1, 7)

    database.init_db()

    assert get_stock(1) == 7


@pytest.mark.parametrize("value", [-1, 1.5])
def test_stock_constraint_rejects_invalid_value(product_id, value):
    set_stock(product_id, 7)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"):
        set_stock(product_id, value)

    assert get_stock(product_id) == 7


def test_stock_constraint_rejects_integer_overflow(product_id):
    set_stock(product_id, 2**63 - 1)

    with (
        pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"),
        database.connect() as connection,
    ):
        connection.execute(
            "UPDATE products SET stock = stock + 1 WHERE id = ?", (product_id,)
        )

    assert get_stock(product_id) == 2**63 - 1


def test_orders_rejects_unknown_product(new_database):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY constraint failed"):
        insert_order(2, 3, "completed")

    assert get_orders() == []


def test_orders_requires_product_id(new_database):
    # 외래 키는 NULL을 거부하지 않으므로 NOT NULL 제약을 따로 확인한다.
    with pytest.raises(
        sqlite3.IntegrityError, match="NOT NULL constraint failed: orders.product_id"
    ):
        insert_order(None, 3, "completed")

    assert get_orders() == []


@pytest.mark.parametrize("quantity", [0, -1, 1.5])
def test_orders_rejects_invalid_quantity(new_database, quantity):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"):
        insert_order(1, quantity, "completed")

    assert get_orders() == []


def test_orders_accepts_quantity_above_api_limit(new_database):
    # 100만 상한은 API 정책이므로 DB 제약에는 포함하지 않는다.
    insert_order(1, 1_000_001, "completed")

    assert get_orders() == [(1, 1, 1_000_001, "completed")]


def test_orders_rejects_unknown_status(new_database):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"):
        insert_order(1, 3, "shipped")

    assert get_orders() == []


def test_orders_requires_status(new_database):
    with (
        pytest.raises(
            sqlite3.IntegrityError, match="NOT NULL constraint failed: orders.status"
        ),
        database.connect() as connection,
    ):
        connection.execute("INSERT INTO orders (product_id, quantity) VALUES (1, 3)")

    assert get_orders() == []


@pytest.mark.parametrize("status", ["completed", "cancelled"])
def test_orders_accepts_defined_status(new_database, status):
    insert_order(1, 3, status)

    assert get_orders() == [(1, 1, 3, status)]


@pytest.mark.parametrize(
    ("existing_database", "expected_products"),
    [
        ("legacy_database", [(1, "키보드", 0), (2, "마우스", 0)]),
        ("stock_database", [(1, "키보드", 7), (2, "마우스", 0)]),
    ],
)
def test_init_db_adds_orders_to_existing_database(
    request, existing_database, expected_products
):
    request.getfixturevalue(existing_database)

    database.init_db()

    with database.connect() as connection:
        products = connection.execute(
            "SELECT id, name, stock FROM products ORDER BY id"
        ).fetchall()
    assert products == expected_products
    assert get_orders() == []


def test_init_db_preserves_existing_orders(new_database):
    insert_order(1, 3, "completed")

    database.init_db()

    assert get_orders() == [(1, 1, 3, "completed")]
    assert get_stock(1) == 7
