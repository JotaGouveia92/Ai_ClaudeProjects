"""Worker entry point. Runs `worker_concurrency` claim loops until told to stop."""

import asyncio
import os
import signal
import socket
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg import AsyncConnection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import AsyncConnectionPool
from pydantic import AnyHttpUrl
from studio_agents import StructuredLLM
from studio_observability import configure_observability, get_logger
from studio_orchestration import (
    ClaudeGateway,
    RunnerSettings,
    UsageMeter,
    WorkflowRunner,
    create_client,
    has_credentials,
)
from studio_orchestration.providers import LocalProvider
from studio_persistence import Database, refuse_privileged_role

from studio_worker.settings import ANTHROPIC_URL, WorkerSettings

log = get_logger(__name__)


type LLMFactory = Callable[[UsageMeter], StructuredLLM]


@asynccontextmanager
async def open_provider(settings: WorkerSettings) -> AsyncIterator[LLMFactory]:
    """Who answers the agents. With the local provider, no client for a paid service exists."""
    if settings.ai_provider == "local":
        yield lambda _: LocalProvider()
        return
    key = settings.anthropic_api_key
    base_url = settings.anthropic_base_url
    if settings.environment != "development":
        base_url = base_url or AnyHttpUrl(ANTHROPIC_URL)
    client = create_client(
        api_key=key.get_secret_value() if key else None,
        base_url=str(base_url) if base_url else None,
    )
    if not has_credentials(client):
        log.error("ai_key_missing", fix="Set ANTHROPIC_API_KEY in apps/worker/.env and restart")
    async with client:
        yield lambda meter: ClaudeGateway(client, model=settings.anthropic_model, meter=meter)


async def serve(settings: WorkerSettings, stop: asyncio.Event) -> None:
    db = Database(str(settings.worker_database_url), max_size=settings.worker_concurrency * 2 + 2)
    checkpoint_dsn = settings.worker_checkpoint_database_url or settings.worker_database_url
    checkpoints: AsyncConnectionPool[AsyncConnection[DictRow]] = AsyncConnectionPool(
        str(checkpoint_dsn),
        min_size=1,
        max_size=settings.worker_concurrency + 1,
        open=False,
        configure=refuse_privileged_role,
        kwargs={
            "autocommit": True,
            "row_factory": dict_row,
            "options": "-c search_path=langgraph",
        },
    )
    async with open_provider(settings) as llm_factory, checkpoints:
        await db.open()
        try:
            saver = AsyncPostgresSaver(checkpoints)
            await saver.setup()

            async def loop(index: int) -> None:
                runner = WorkflowRunner(
                    db,
                    saver,
                    llm_factory,
                    RunnerSettings(
                        worker_id=f"{socket.gethostname()}:{os.getpid()}:{index}:{uuid4().hex[:8]}"
                    ),
                )
                while not stop.is_set():
                    try:
                        busy = await runner.run_once()
                    except Exception:
                        log.exception("claim_loop_error")
                        busy = False
                    if not busy:
                        try:
                            await asyncio.wait_for(stop.wait(), settings.worker_poll_seconds)
                        except TimeoutError:
                            continue

            log.info(
                "worker_started",
                concurrency=settings.worker_concurrency,
                ai_provider=settings.ai_provider,
            )
            await asyncio.gather(*(loop(i) for i in range(settings.worker_concurrency)))
            log.info("worker_stopped")
        finally:
            await db.close()


def main() -> None:
    settings = WorkerSettings()
    configure_observability(
        "studio-worker",
        environment=settings.environment,
        log_level=settings.log_level,
        otlp_endpoint=settings.otel_exporter_otlp_endpoint,
    )

    async def run() -> None:
        stop = asyncio.Event()
        for sig in (signal.SIGINT, signal.SIGTERM):
            asyncio.get_running_loop().add_signal_handler(sig, stop.set)
        await serve(settings, stop)

    asyncio.run(run())


if __name__ == "__main__":
    main()
