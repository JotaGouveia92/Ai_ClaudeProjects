"""Refuse to run a service for the browser tests unless it can only reach the throwaway stack.

    uv run python scripts/e2e_guard.py && <start the service>

The Playwright configuration puts this in front of every server, so no way of starting the tests
skips it. It reads the services' own settings classes, and so sees exactly what the services will:
a value leaking in from a developer's .env file or shell stops the run before anything connects.

A local address proves little, because a tunnel to a hosted database looks the same. So each
database must also hold the random token that scripts/e2e.sh wrote into the one it created.
"""

import os
import sys
from urllib.parse import urlsplit

import psycopg
from psycopg.conninfo import conninfo_to_dict
from pydantic import PostgresDsn, ValidationError
from pydantic_settings import BaseSettings
from studio_api.settings import ApiSettings
from studio_worker.settings import WorkerSettings

LOCAL_HOSTS = {"127.0.0.1", "localhost"}
# Everything the services and the web app call over HTTP while the tests run.
URLS = ("APP_URL", "STUDIO_API_URL", "SUPABASE_URL", "ANTHROPIC_BASE_URL")


class UnsafeTargetError(Exception):
    """Names the setting, never its value: a real one contains a password."""


def check_urls() -> None:
    for name in URLS:
        if urlsplit(os.environ.get(name, "")).hostname not in LOCAL_HOSTS:
            raise UnsafeTargetError(f"{name} is not a local address")
    if os.environ.get("ANTHROPIC_API_KEY") != "fake":
        raise UnsafeTargetError("ANTHROPIC_API_KEY is not the fake one")


def check_provider(worker: WorkerSettings) -> None:
    if worker.ai_provider != "local":
        raise UnsafeTargetError("AI_PROVIDER is not the free local one")


def database_urls(settings: BaseSettings) -> dict[str, str]:
    """Every database a service is configured with, including settings added later."""
    return {
        name.upper(): str(value)
        for name in type(settings).model_fields
        if isinstance(value := getattr(settings, name), PostgresDsn)
    }


def check_address(name: str, dsn: str, port: str) -> None:
    target = conninfo_to_dict(dsn)
    if target.get("host") not in LOCAL_HOSTS or "hostaddr" in target:
        raise UnsafeTargetError(f"{name} is not a local address")
    if str(target.get("port")) != port:
        raise UnsafeTargetError(f"{name} is not on the test database's port")


def check_marker(name: str, dsn: str, token: str) -> None:
    try:
        with psycopg.connect(dsn, connect_timeout=5) as conn:
            row = conn.execute("select token from studio_e2e.marker").fetchone()
    except psycopg.Error as exc:
        raise UnsafeTargetError(
            f"{name} is not a test database ({type(exc).__name__}): it has no readable marker"
        ) from None
    if row != (token,):
        raise UnsafeTargetError(f"{name} belongs to a different test run")


def check() -> None:
    port, token = os.environ.get("E2E_DATABASE_PORT"), os.environ.get("E2E_DATABASE_TOKEN")
    if not port or not token:
        raise UnsafeTargetError("start the browser tests with `pnpm e2e`")
    if any(name in os.environ for name in ("PGHOSTADDR", "PGSERVICE", "PGOPTIONS")):
        raise UnsafeTargetError("unset PGHOSTADDR, PGSERVICE and PGOPTIONS")
    check_urls()
    try:
        worker = WorkerSettings()
        services: tuple[BaseSettings, ...] = (ApiSettings(), worker)
    except ValidationError as exc:
        fields = ", ".join(str(e["loc"][0]) for e in exc.errors() if e["loc"])
        raise UnsafeTargetError(f"invalid settings: {fields}") from None
    check_provider(worker)
    databases: dict[str, str] = {}
    for settings in services:
        if getattr(settings, "otel_exporter_otlp_endpoint", None):
            raise UnsafeTargetError("OTEL_EXPORTER_OTLP_ENDPOINT would export test traces")
        databases |= database_urls(settings)
    # Every address first, so nothing connects anywhere while one of them is wrong.
    for name, dsn in databases.items():
        check_address(name, dsn, port)
    for name, dsn in databases.items():
        check_marker(name, dsn, token)


if __name__ == "__main__":
    try:
        check()
    except UnsafeTargetError as exc:
        sys.exit(f"Browser tests refused to start: {exc}")
