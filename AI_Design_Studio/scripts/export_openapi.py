"""Write the contracts that the web app reads: the API, and what each page section can show."""

import json
from pathlib import Path

from pydantic import AnyHttpUrl, PostgresDsn
from studio_api.app import create_app
from studio_api.settings import ApiSettings
from studio_schemas import SECTION_CATALOG

settings = ApiSettings(
    api_database_url=PostgresDsn("postgresql://unused@localhost/unused"),
    supabase_url=AnyHttpUrl("http://localhost:54321"),
)
catalog = [option.model_dump(mode="json") for option in SECTION_CATALOG]
schemas = Path(__file__).parents[1] / "packages/schemas"
for name, content in (
    ("openapi.json", create_app(settings).openapi()),
    ("section-catalog.json", catalog),
):
    (schemas / name).write_text(json.dumps(content, indent=2) + "\n", "utf-8")
    print(f"wrote {name}")
