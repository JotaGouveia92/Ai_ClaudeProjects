"""The browser tests must never reach a database they did not create."""

import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import psycopg
import pytest
from psycopg.conninfo import conninfo_to_dict

GUARD = Path(__file__).parents[1] / "scripts/e2e_guard.py"
REMOTE = "postgresql://studio_worker:hunter2@db.client.example:5432/postgres"
# Nothing listens on port 1, so passing the address checks ends in "no readable marker".
LOCAL = "postgresql://studio_api:hunter2@127.0.0.1:1/postgres"
SAFE = {
    "E2E_DATABASE_PORT": "1",
    "E2E_DATABASE_TOKEN": "token",
    "APP_URL": "http://localhost:3000",
    "STUDIO_API_URL": "http://127.0.0.1:8000",
    "SUPABASE_URL": "http://127.0.0.1:55321",
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:9999",
    "ANTHROPIC_API_KEY": "fake",
    "AI_PROVIDER": "local",
    "API_DATABASE_URL": LOCAL,
    "WORKER_DATABASE_URL": LOCAL,
}


def guard(cwd: Path, **changes: str | None) -> tuple[int, str]:
    env = {"PATH": os.environ["PATH"]} | SAFE | changes
    result = subprocess.run(
        [sys.executable, str(GUARD)],
        cwd=cwd,
        env={k: v for k, v in env.items() if v is not None},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert "hunter2" not in result.stderr, "a password must never be printed"
    return result.returncode, result.stderr


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"E2E_DATABASE_TOKEN": None}, "pnpm e2e"),
        ({"API_DATABASE_URL": REMOTE}, "API_DATABASE_URL is not a local"),
        ({"WORKER_DATABASE_URL": REMOTE}, "WORKER_DATABASE_URL is not a local"),
        ({"WORKER_CHECKPOINT_DATABASE_URL": REMOTE}, "WORKER_CHECKPOINT_DATABASE_URL is not a"),
        ({"API_DATABASE_URL": f"{LOCAL}?hostaddr=203.0.113.1"}, "API_DATABASE_URL is not a local"),
        ({"API_DATABASE_URL": f"{LOCAL}?host=db.client.example"}, "API_DATABASE_URL is not a"),
        ({"API_DATABASE_URL": LOCAL.replace(":1/", ":54322/")}, "not on the test database's port"),
        ({"API_DATABASE_URL": "nonsense"}, "invalid settings: api_database_url"),
        ({"SUPABASE_URL": "https://client.supabase.co"}, "SUPABASE_URL is not a local"),
        ({"ANTHROPIC_BASE_URL": None}, "ANTHROPIC_BASE_URL is not a local"),
        ({"ANTHROPIC_API_KEY": "sk-real"}, "not the fake one"),
        ({"AI_PROVIDER": "anthropic"}, "AI_PROVIDER is not the free local one"),
        ({"OTEL_EXPORTER_OTLP_ENDPOINT": "http://collector"}, "OTEL_EXPORTER_OTLP_ENDPOINT"),
        ({"PGHOSTADDR": "203.0.113.1"}, "PGHOSTADDR"),
        ({}, "no readable marker"),
    ],
)
def test_unsafe_targets_are_refused(
    tmp_path: Path, changes: dict[str, str | None], reason: str
) -> None:
    code, output = guard(tmp_path, **changes)
    assert code == 1
    assert reason in output


def test_a_developers_env_file_cannot_slip_through(tmp_path: Path) -> None:
    (tmp_path / "apps/worker").mkdir(parents=True)
    (tmp_path / "apps/worker/.env").write_text(f"WORKER_CHECKPOINT_DATABASE_URL={REMOTE}\n")
    code, output = guard(tmp_path)
    assert code == 1
    assert "WORKER_CHECKPOINT_DATABASE_URL is not a local" in output


@pytest.mark.db
def test_only_the_database_with_this_runs_token_is_accepted(test_db: Any, tmp_path: Path) -> None:
    urls = {}
    for name in ("api", "worker"):
        parts = conninfo_to_dict(getattr(test_db, name))
        urls[f"{name.upper()}_DATABASE_URL"] = (
            "postgresql://{user}:{password}@{host}:{port}/{dbname}".format(**parts)
        )
    urls["E2E_DATABASE_PORT"] = str(parts["port"])

    code, output = guard(tmp_path, **urls)
    assert (code, "no readable marker" in output) == (1, True), "a local database is not enough"
    with psycopg.connect(test_db.admin, autocommit=True) as conn:
        conn.execute("create schema studio_e2e")
        try:
            conn.execute("create table studio_e2e.marker as select 'another run' as token")
            conn.execute("grant usage on schema studio_e2e to studio_api, studio_worker")
            conn.execute("grant select on studio_e2e.marker to studio_api, studio_worker")
            code, output = guard(tmp_path, **urls)
            assert (code, "different test run" in output) == (1, True)
            conn.execute("update studio_e2e.marker set token = 'token'")
            assert guard(tmp_path, **urls) == (0, "")
        finally:
            conn.execute("drop schema studio_e2e cascade")


def test_every_server_that_holds_a_connection_goes_through_the_guard() -> None:
    config = (GUARD.parents[1] / "e2e/playwright.config.ts").read_text()
    for server in ("uv run uvicorn", "uv run studio-worker", "pnpm --filter @studio/web start"):
        assert f"${{guard}} {server}" in config
