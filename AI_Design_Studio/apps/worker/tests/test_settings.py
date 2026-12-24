"""A deployed worker accepts only its own key and Anthropic's own address."""

from typing import Any

import pytest
from pydantic import ValidationError
from studio_worker.settings import WorkerSettings

KEY = {"ANTHROPIC_API_KEY": "sk-test"}
OFFICIAL = {"ANTHROPIC_BASE_URL": "https://api.anthropic.com"}


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    monkeypatch.chdir(tmp_path)  # Away from a developer's own .env file.
    for name in ("ENVIRONMENT", "ANTHROPIC_API_KEY", "ANTHROPIC_BASE_URL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("ANTHROPIC_CUSTOM_HEADERS", raising=False)
    monkeypatch.setenv("WORKER_DATABASE_URL", "postgresql://w:p@127.0.0.1/x")


def load(monkeypatch: pytest.MonkeyPatch, environment: str, values: dict[str, str]) -> Any:
    for name, value in ({"ENVIRONMENT": environment} | values).items():
        monkeypatch.setenv(name, value)
    return WorkerSettings()


@pytest.mark.parametrize("environment", ["staging", "production"])
@pytest.mark.parametrize(
    ("values", "reason"),
    [
        ({}, "ANTHROPIC_API_KEY is required"),
        ({"ANTHROPIC_API_KEY": ""}, "ANTHROPIC_API_KEY is required"),
        ({"ANTHROPIC_API_KEY": "  "}, "ANTHROPIC_API_KEY is required"),
        (KEY | {"ANTHROPIC_BASE_URL": "https://proxy.example"}, "ANTHROPIC_BASE_URL must be"),
        (KEY | {"ANTHROPIC_BASE_URL": "http://api.anthropic.com"}, "ANTHROPIC_BASE_URL must be"),
        (
            KEY | {"ANTHROPIC_BASE_URL": "https://api.anthropic.com.evil.example"},
            "ANTHROPIC_BASE_URL must be",
        ),
        (KEY | {"ANTHROPIC_CUSTOM_HEADERS": "x: y"}, "ANTHROPIC_CUSTOM_HEADERS"),
    ],
)
def test_unsafe_settings_are_refused_when_deployed(
    monkeypatch: pytest.MonkeyPatch, environment: str, values: dict[str, str], reason: str
) -> None:
    with pytest.raises(ValidationError, match=reason) as caught:
        load(monkeypatch, environment, values)
    assert "sk-test" not in str(caught.value)


def test_a_refused_database_address_does_not_print_its_password(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(ValidationError) as caught:
        load(monkeypatch, "production", KEY | {"WORKER_DATABASE_URL": "mysql://w:hunter2@db/x"})
    assert "hunter2" not in str(caught.value)


@pytest.mark.parametrize("values", [KEY, KEY | OFFICIAL, KEY | {"ANTHROPIC_BASE_URL": ""}])
def test_the_official_service_is_accepted(
    monkeypatch: pytest.MonkeyPatch, values: dict[str, str]
) -> None:
    assert load(monkeypatch, "production", values).anthropic_api_key.get_secret_value() == "sk-test"


def test_development_may_start_without_a_key_and_use_a_local_stand_in(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    local = {"ANTHROPIC_API_KEY": "", "ANTHROPIC_BASE_URL": "http://127.0.0.1:9999"}
    settings = load(monkeypatch, "development", local)
    assert settings.anthropic_api_key is None
    assert str(settings.anthropic_base_url) == "http://127.0.0.1:9999/"
