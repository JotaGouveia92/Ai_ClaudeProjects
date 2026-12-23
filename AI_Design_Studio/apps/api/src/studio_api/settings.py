from typing import Literal

from pydantic import AnyHttpUrl, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseSettings):
    """The API holds no AI key and no Supabase secret key, by design."""

    model_config = SettingsConfigDict(env_file="apps/api/.env", extra="ignore")

    environment: Literal["development", "staging", "production"] = "development"
    log_level: str = "INFO"
    otel_exporter_otlp_endpoint: str | None = None

    api_database_url: PostgresDsn
    supabase_url: AnyHttpUrl

    @property
    def token_issuer(self) -> str:
        return f"{str(self.supabase_url).rstrip('/')}/auth/v1"

    @property
    def jwks_url(self) -> str:
        return f"{self.token_issuer}/.well-known/jwks.json"
