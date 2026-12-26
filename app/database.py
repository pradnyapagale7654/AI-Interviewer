from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import DATABASE_URL


def _normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


NORMALIZED_DATABASE_URL = _normalize_database_url(DATABASE_URL)
_is_sqlite = NORMALIZED_DATABASE_URL.startswith("sqlite")
connect_args = {"check_same_thread": False} if _is_sqlite else {}
engine_kwargs = {"connect_args": connect_args}
if not _is_sqlite:
    # Serverless Postgres (e.g., Neon) scales to zero; pre-ping recovers dropped connections.
    engine_kwargs["pool_pre_ping"] = True

engine = create_engine(NORMALIZED_DATABASE_URL, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def ensure_schema() -> None:
    from app import models  # noqa: F401 - register all ORM tables before create_all

    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    if "profiles" in inspector.get_table_names():
        columns = {column["name"] for column in inspector.get_columns("profiles")}
        if "owner_key" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE profiles ADD COLUMN owner_key VARCHAR(128)"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
