import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src import database
from src.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """Uygulamayı teste özel, geçici bir SQLite dosyasına bağlar."""
    engine = create_engine(
        f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr(database, "engine", engine)
    session_factory = sessionmaker(bind=engine)
    monkeypatch.setattr(database, "SessionLocal", session_factory)
    # Besin yükleme kodu SessionLocal'ı src.main içine import eder; o ad da değişmelidir.
    monkeypatch.setattr("src.main.SessionLocal", session_factory, raising=False)
    yield engine
    engine.dispose()


@pytest.fixture
def integration_client(test_db):
    with TestClient(app) as test_client:
        yield test_client
