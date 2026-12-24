from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from studio_observability import configure_observability
from studio_persistence import Database
from studio_schemas import Problem

from studio_api.auth import TokenVerifier
from studio_api.errors import install_error_handlers
from studio_api.middleware import RequestContextMiddleware
from studio_api.routes import deliverables, health, materials, organizations, runs
from studio_api.settings import ApiSettings


def create_app(settings: ApiSettings, *, verifier: TokenVerifier | None = None) -> FastAPI:
    db = Database(str(settings.api_database_url))

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        await db.open()
        try:
            yield
        finally:
            await db.close()

    show_docs = settings.environment == "development"
    app = FastAPI(
        title="AI Design Studio API",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if show_docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if show_docs else None,
        responses={"default": {"model": Problem, "description": "Problem details"}},
    )
    app.state.db = db
    app.state.verifier = verifier or TokenVerifier.from_jwks_url(
        settings.token_issuer, settings.jwks_url
    )
    install_error_handlers(app)
    app.include_router(health.router)
    app.include_router(organizations.router)
    app.include_router(materials.router)
    app.include_router(runs.router)
    app.include_router(deliverables.router)
    # No CORS: browsers never call this service. The Next.js server does.
    app.add_middleware(RequestContextMiddleware)
    FastAPIInstrumentor.instrument_app(app, excluded_urls="healthz,readyz")
    return app


def app_from_env() -> FastAPI:
    """`uvicorn --factory studio_api.app:app_from_env`"""
    settings = ApiSettings()
    configure_observability(
        "studio-api",
        environment=settings.environment,
        log_level=settings.log_level,
        otlp_endpoint=settings.otel_exporter_otlp_endpoint,
    )
    return create_app(settings)
