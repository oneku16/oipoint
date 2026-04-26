"""Shared pytest fixtures.

Each test gets a clean schema, fresh in the same Postgres test database. We
truncate every table at the start of each test for speed (Alembic runs once
per session). Tests run with `CELERY_EAGER=true` so background jobs execute
synchronously inside the request handler.
"""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine.url import make_url

# Configure env *before* the app picks up settings.
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://oipoint:oipoint@localhost:5432/oipoint_test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
os.environ.setdefault("CELERY_EAGER", "true")
os.environ.setdefault("JWT_SECRET", "test-secret-do-not-use-in-prod")
os.environ.setdefault("APP_ENV", "test")


def _ensure_test_database() -> None:
    """Create the `oipoint_test` database if it doesn't exist."""

    url = make_url(os.environ["DATABASE_URL"])
    target = url.database or "oipoint_test"
    admin_url = url.set(database="postgres")
    engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        exists = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": target}
        ).scalar()
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{target}"'))
    engine.dispose()


_ensure_test_database()


@pytest.fixture(scope="session", autouse=True)
def _alembic_upgrade():
    from alembic import command
    from alembic.config import Config

    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
    command.upgrade(cfg, "head")
    yield


@pytest.fixture(autouse=True)
def _truncate_tables():
    from app.core.db import engine

    tables = [
        "votes",
        "thread_tags",
        "answers",
        "threads",
        "tags",
        "reviews",
        "businesses",
        "reports",
        "user_badges",
        "guide_articles",
        "refresh_tokens",
        "users",
    ]
    with engine.begin() as conn:
        conn.execute(
            text("TRUNCATE TABLE " + ", ".join(tables) + " RESTART IDENTITY CASCADE")
        )
    yield


@pytest.fixture
def client() -> TestClient:
    from app.main import app

    return TestClient(app)


@pytest.fixture
def make_user(client: TestClient):
    """Factory fixture that registers a user and returns (user_dict, access_token)."""

    counter = {"n": 0}

    def _factory(*, role: str = "user", password: str = "password123"):
        counter["n"] += 1
        n = counter["n"]
        email = f"u{n}@example.com"
        resp = client.post(
            "/api/v1/auth/register",
            json={"email": email, "name": f"User {n}", "password": password},
        )
        assert resp.status_code == 201, resp.text
        body = resp.json()["data"]
        token = body["tokens"]["access_token"]
        user = body["user"]
        if role != "user":
            from app.core.db import SessionLocal
            from app.modules.identity.infra.models import UserModel

            with SessionLocal() as s:
                u = s.query(UserModel).filter_by(email=email).one()
                u.role = role
                s.commit()
            # Token in `body` was minted with role=user. Log in again to get a
            # token whose `role` claim matches the elevated role.
            login = client.post(
                "/api/v1/auth/login", json={"email": email, "password": password}
            )
            assert login.status_code == 200, login.text
            data = login.json()["data"]
            user = data["user"]
            token = data["tokens"]["access_token"]
        return user, token

    return _factory
