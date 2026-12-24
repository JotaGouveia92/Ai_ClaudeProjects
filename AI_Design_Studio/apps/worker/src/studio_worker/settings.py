import os
from typing import Any, Literal, Self

from pydantic import AnyHttpUrl, Field, PostgresDsn, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ANTHROPIC_URL = "https://api.anthropic.com"


class WorkerSettings(BaseSettings):
    # A refused setting is reported by name. Its value can be a key or a password.
    model_config = SettingsConfigDict(
        env_file="apps/worker/.env", extra="ignore", hide_input_in_errors=True
    )

    environment: Literal["development", "staging", "production"] = "development"
    log_level: str = "INFO"
    otel_exporter_otlp_endpoint: str | None = None

    worker_database_url: PostgresDsn
    # LangGraph needs a session-mode connection. Defaults to the one above.
    worker_checkpoint_database_url: PostgresDsn | None = None

    # "local" answers on this computer for free. "anthropic" costs money on every step, so it is
    # never a default and never a fallback: someone has to write it here on purpose.
    ai_provider: Literal["local", "anthropic"] = "local"
    # Optional in development, where the SDK can use an `ant auth login` profile instead.
    anthropic_api_key: SecretStr | None = None
    # Anthropic's own address when empty. Only development may use another one.
    anthropic_base_url: AnyHttpUrl | None = None
    anthropic_model: str = "claude-opus-5-6"

    worker_concurrency: int = Field(default=2, ge=1, le=32)
    worker_poll_seconds: float = Field(default=2.0, gt=0)

    @field_validator("anthropic_api_key", "anthropic_base_url", mode="before")
    @classmethod
    def _blank_means_missing(cls, value: Any) -> Any:
        """`ANTHROPIC_API_KEY=` in an .env file is a key nobody filled in."""
        return (value.strip() or None) if isinstance(value, str) else value

    @model_validator(mode="after")
    def _paid_provider_is_strict_when_deployed(self) -> Self:
        if self.environment == "development" or self.ai_provider == "local":
            return self
        if self.anthropic_api_key is None:
            raise ValueError("ANTHROPIC_API_KEY is required outside development")
        if self.anthropic_base_url not in (None, AnyHttpUrl(ANTHROPIC_URL)):
            raise ValueError(f"ANTHROPIC_BASE_URL must be {ANTHROPIC_URL} outside development")
        if os.environ.get("ANTHROPIC_CUSTOM_HEADERS"):
            raise ValueError("ANTHROPIC_CUSTOM_HEADERS is not allowed outside development")
        return self
