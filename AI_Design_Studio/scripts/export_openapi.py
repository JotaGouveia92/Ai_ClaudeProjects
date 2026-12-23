"""Write the API contract that the TypeScript types are generated from."""

import json
from pathlib import Path

from pydantic import AnyHttpUrl, PostgresDsn
from studio_api.app import create_app
from studio_api.settings import ApiSettings

settings = ApiSettings(
    api_database_url=PostgresDsn("postgresql://unused@localhost/unused"),
    supabase_url=AnyHttpUrl("http://localhost:54321"),
)
target = Path(__file__).parents[1] / "packages/schemas/openapi.json"
target.write_text(json.dumps(create_app(settings).openapi(), indent=2) + "\n", "utf-8")
print(f"wrote {target.name}")
