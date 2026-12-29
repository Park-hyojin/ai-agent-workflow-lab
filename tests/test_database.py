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
