import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    """모든 테스트가 실습용 DB 대신 임시 DB를 사용하게 한다."""
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test.db")


@pytest.fixture
def client(isolated_database):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def legacy_database(isolated_database):
    """stock 컬럼이 없는 이전 구조의 임시 DB를 만든다."""
    with database.connect() as connection:
        connection.execute(
            """
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            )
            """
        )
        connection.executemany(
            "INSERT INTO products (id, name) VALUES (?, ?)",
            [(1, "키보드"), (2, "마우스")],
        )


@pytest.fixture
def stock_database(isolated_database):
    """stock 컬럼은 있고 orders 테이블이 없는 04단계 구조의 임시 DB를 만든다."""
    with database.connect() as connection:
        connection.execute(
            """
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0
                    CHECK (typeof(stock) = 'integer' AND stock >= 0)
            )
            """
        )
        connection.executemany(
            "INSERT INTO products (id, name, stock) VALUES (?, ?, ?)",
            [(1, "키보드", 7), (2, "마우스", 0)],
        )
