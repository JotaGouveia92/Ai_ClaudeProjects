from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from psycopg import AsyncConnection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import AsyncConnectionPool

type Connection = AsyncConnection[DictRow]


@dataclass(frozen=True, slots=True)
class UserScope:
    """An authenticated person. Policies derive what they may see from their memberships."""

    user_id: UUID


@dataclass(frozen=True, slots=True)
class WorkerScope:
    """The worker acting for exactly one organization."""

    organization_id: UUID


class Database:
    def __init__(self, dsn: str, *, max_size: int = 10) -> None:
        # prepare_threshold=None keeps this compatible with Supabase's transaction pooler.
        self._pool: AsyncConnectionPool[Connection] = AsyncConnectionPool(
            dsn,
            min_size=1,
            max_size=max_size,
            open=False,
            kwargs={"row_factory": dict_row, "prepare_threshold": None},
        )

    async def open(self) -> None:
        await self._pool.open()

    async def close(self) -> None:
        await self._pool.close()

    async def ping(self) -> None:
        async with self._pool.connection(timeout=2) as conn:
            await conn.execute("select 1")

    @asynccontextmanager
    async def transaction(self, scope: UserScope | WorkerScope) -> AsyncIterator[Connection]:
        """One transaction, seen through the scope's row level security.

        The setting is transaction-local (third argument true), so it can never leak to the
        next user of a pooled connection.
        """
        match scope:
            case UserScope(user_id):
                name, value = "app.user_id", str(user_id)
            case WorkerScope(organization_id):
                name, value = "app.org_id", str(organization_id)
        async with self._pool.connection() as conn, conn.transaction():
            await conn.execute("select set_config(%s, %s, true)", (name, value))
            yield conn

    async def claim_next_run(
        self, worker: str, *, lease_seconds: int, max_attempts: int
    ) -> tuple[UUID, UUID] | None:
        async with self._pool.connection() as conn:
            row = await fetch_one(
                conn,
                "select run_id, organization_id from studio.claim_next_run(%s, %s, %s)",
                (worker, lease_seconds, max_attempts),
            )
        return (row["run_id"], row["organization_id"]) if row else None


async def fetch_one(conn: Connection, query: Any, params: tuple[Any, ...]) -> DictRow | None:
    return await (await conn.execute(query, params)).fetchone()


async def fetch_all(conn: Connection, query: Any, params: tuple[Any, ...]) -> list[DictRow]:
    return await (await conn.execute(query, params)).fetchall()
