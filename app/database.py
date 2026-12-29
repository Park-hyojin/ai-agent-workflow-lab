import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent.parent / "inventory.db"


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    # sqlite3 연결의 with 문은 트랜잭션만 처리하므로 closing으로 연결을 닫는다.
    with closing(sqlite3.connect(DATABASE_PATH)) as connection, connection:
        yield connection


def init_db() -> None:
    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            )
            """
        )
