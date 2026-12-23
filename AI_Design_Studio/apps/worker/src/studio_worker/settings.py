from typing import Literal, Self

from pydantic import Field, PostgresDsn, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file="apps/worker/.env", extra="ignore")

    environment: Literal["development", "staging", "production"] = "development"
    log_level: str = "INFO"
    otel_exporter_otlp_endpoint: str | None = None

    worker_database_url: PostgresDsn
    # LangGraph needs a session-mode connection. Defaults to the one above.
    worker_checkpoint_database_url: PostgresDsn | None = None

    # Optional in development, where the SDK can use an `ant auth login` profile instead.
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-opus-5-6"

    worker_concurrency: int = Field(default=2, ge=1, le=32)
    worker_poll_seconds: float = Field(default=2.0, gt=0)

    @model_validator(mode="after")
    def _deployed_environments_need_a_key(self) -> Self:
        if self.environment != "development" and self.anthropic_api_key is None:
            raise ValueError("ANTHROPIC_API_KEY is required outside development")
        return self
