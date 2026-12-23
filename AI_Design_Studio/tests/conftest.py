"""Fixtures for tests that need real PostgreSQL, where row level security actually runs.

Set TEST_DATABASE_ADMIN_URL to a throwaway server's superuser URL (scripts/test-db.sh prints one).
Without it these tests skip, unless STUDIO_REQUIRE_DB=1, which CI sets so they can never be
skipped silently.
"""

import os
from collections.abc import AsyncIterator, Iterator
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID, uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import make_conninfo
from studio_persistence import Database

MIGRATIONS = Path(__file__).parents[1] / "infrastructure/supabase/migrations"
# The part of Supabase that migrations rely on.
AUTH_STUB = "create schema auth; create table auth.users (id uuid primary key);"


@dataclass(frozen=True)
class TestDatabase:
    __test__ = False
    admin: str
    api: str
    worker: str

    def add_user(self) -> UUID:
        user_id = uuid4()
        with psycopg.connect(self.admin, autocommit=True) as conn:
            conn.execute("insert into auth.users (id) values (%s)", (user_id,))
        return user_id


@pytest.fixture(scope="session")
def test_db() -> Iterator[TestDatabase]:
    server = os.environ.get("TEST_DATABASE_ADMIN_URL")
    if not server:
        if os.environ.get("STUDIO_REQUIRE_DB") == "1":
            pytest.fail("TEST_DATABASE_ADMIN_URL is required when STUDIO_REQUIRE_DB=1")
        pytest.skip("TEST_DATABASE_ADMIN_URL is not set")
    name = f"studio_test_{uuid4().hex[:12]}"
    password = uuid4().hex
    with psycopg.connect(server, autocommit=True) as conn:
        conn.execute(sql.SQL("create database {}").format(sql.Identifier(name)))
    admin = make_conninfo(server, dbname=name)
    try:
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute(AUTH_STUB)
            for path in sorted(MIGRATIONS.glob("*.sql")):
                conn.execute(path.read_bytes())
            for role in ("studio_api", "studio_worker"):
                conn.execute(
                    sql.SQL("alter role {} login password {}").format(
                        sql.Identifier(role), sql.Literal(password)
                    )
                )
        yield TestDatabase(
            admin=admin,
            api=make_conninfo(admin, user="studio_api", password=password),
            worker=make_conninfo(admin, user="studio_worker", password=password),
        )
    finally:
        with psycopg.connect(server, autocommit=True) as conn:
            conn.execute(
                sql.SQL("drop database if exists {} with (force)").format(sql.Identifier(name))
            )


@pytest.fixture
async def api_db(test_db: TestDatabase) -> AsyncIterator[Database]:
    db = Database(test_db.api, max_size=4)
    await db.open()
    yield db
    await db.close()


@pytest.fixture
async def worker_db(test_db: TestDatabase) -> AsyncIterator[Database]:
    db = Database(test_db.worker, max_size=4)
    await db.open()
    yield db
    await db.close()
