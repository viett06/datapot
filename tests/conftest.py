"""Mỗi test có database riêng và chạy bản mẫu offline, không cần khóa AI hay mạng.

Mặc định dùng SQLite; đặt TEST_DATABASE_URL để chạy trên PostgreSQL trống dành riêng cho test.
"""

import os
import tempfile
from pathlib import Path

_folder = tempfile.TemporaryDirectory()
os.environ.update({
    "DATABASE_URL": os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{Path(_folder.name) / 'test.sqlite3'}",
    "DB_USER": "test", "DB_PASSWORD": "test", "DB_HOST": "localhost", "DB_PORT": "5432", "DB_NAME": "test",
    "SECRET_KEY": "test-secret-key-with-at-least-32-characters",
    "AI_PROVIDER": "offline", "DEMO_MODE": "false",
})

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import event  # noqa: E402

from app.db.base_model import target_metadata  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from tests.world import World  # noqa: E402

if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def enforce_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")


@pytest.fixture
def world():
    target_metadata.create_all(engine)
    try:
        with TestClient(app) as client:
            yield World(client, SessionLocal)
    finally:
        target_metadata.drop_all(engine)
