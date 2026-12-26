import sqlite3
from collections.abc import Iterator

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from src.config import get_settings


class Base(DeclarativeBase):
    pass


# SQLite yabancı anahtarları varsayılan olarak denetlemez; ayar her bağlantıda açılmalıdır.
# Engine sınıfı dinlendiği için testlerin kendi engine'lerinde de geçerlidir.
@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection: object, _connection_record: object) -> None:
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def _create_engine(database_url: str) -> Engine:
    # FastAPI senkron endpoint'leri farklı thread'lerde çalıştırabilir.
    is_sqlite = make_url(database_url).get_backend_name() == "sqlite"
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    return create_engine(database_url, connect_args=connect_args)


engine = _create_engine(get_settings().database_url)
SessionLocal = sessionmaker(bind=engine)


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


def init_db() -> None:
    # Modeller import edilmezse Base.metadata boş kalır; üstte import döngü oluşturur.
    from src import models  # noqa: F401

    Base.metadata.create_all(engine)
