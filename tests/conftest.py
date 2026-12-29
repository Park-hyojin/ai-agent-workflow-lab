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
