import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent.parent / "inventory.db"

# SQLite는 정수 범위를 넘는 연산 결과를 실수로 바꾸므로 타입도 함께 검사한다.
STOCK_COLUMN_DEFINITION = """
stock INTEGER NOT NULL DEFAULT 0
    CHECK (typeof(stock) = 'integer' AND stock >= 0)
"""


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    # sqlite3 연결의 with 문은 트랜잭션만 처리하므로 closing으로 연결을 닫는다.
    with closing(sqlite3.connect(DATABASE_PATH)) as connection, connection:
        yield connection


def init_db() -> None:
    with connect() as connection:
        connection.execute(
            f"""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                {STOCK_COLUMN_DEFINITION}
            )
            """
        )
        columns = connection.execute("PRAGMA table_info(products)").fetchall()
        if "stock" not in {column[1] for column in columns}:
            connection.execute(
                f"ALTER TABLE products ADD COLUMN {STOCK_COLUMN_DEFINITION}"
            )
