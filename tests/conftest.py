"""Isolate pytest runs from the real application database and local .env secrets."""

import os
import tempfile
from pathlib import Path

_TEST_DB_DIR = tempfile.TemporaryDirectory(prefix="ai_interviewer_pytest_")
_TEST_DB_PATH = Path(_TEST_DB_DIR.name) / "test.db"

os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH.as_posix()}"
os.environ["SESSION_SECRET"] = "pytest-isolated-session-secret-not-for-production"
os.environ["GROQ_API_KEY"] = ""
os.environ["BEY_API_KEY"] = ""

import pytest
from app.database import Base, engine


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_database():
    yield
    engine.dispose()
    _TEST_DB_DIR.cleanup()


@pytest.fixture(autouse=True)
def reset_test_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
