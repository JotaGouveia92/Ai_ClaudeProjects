"""Attacks the database directly, as if the application code above it were broken."""

from uuid import UUID, uuid4

import psycopg
import pytest
from psycopg import errors
from psycopg.types.json import Jsonb
from studio_persistence import Database, UserScope, WorkerScope
from studio_persistence import repositories as repo
from studio_schemas import ArtifactKind, ProjectBrief, RunCreate

pytestmark = pytest.mark.db

TENANT_TABLES = (
    "organizations",
    "memberships",
    "projects",
    "workflow_runs",
    "artifacts",
    "approvals",
    "run_events",
    "llm_usage",
)
BRIEF = {
    "summary": "s",
    "audience": [{"name": "a", "needs": ["n"]}],
    "goals": ["g"],
    "primary_call_to_action": "Go",
    "tone": ["warm"],
    "sections": [{"name": "Hero", "purpose": "p"}],
    "assumptions": [],
    "open_questions": [],
}


class Tenant:
    def __init__(self, user: UUID, org: UUID, project: UUID, run: UUID, artifact: UUID) -> None:
        self.user, self.org, self.project, self.run, self.artifact = (
            user,
            org,
            project,
            run,
            artifact,
        )


async def make_tenant(test_db, api_db: Database, worker_db: Database) -> Tenant:  # type: ignore[no-untyped-def]
    user = test_db.add_user()
    async with api_db.transaction(UserScope(user)) as conn:
        org = await repo.create_organization(conn, "Org", f"org-{uuid4().hex[:10]}")
        project = await repo.create_project(conn, org, "Site", user)
        run = await repo.create_run(
            conn,
            org_id=org,
            project_id=project.id,
            user_id=user,
            request=RunCreate(
                brief=ProjectBrief(
                    business_name="B", description="A bakery in Porto, Portugal", goal="Sell"
                )
            ),
            idempotency_key=uuid4().hex,
            traceparent=None,
        )
    async with worker_db.transaction(WorkerScope(org)) as conn:
        artifact = await repo.add_artifact_for_approval(
            conn,
            org_id=org,
            project_id=project.id,
            run_id=run.id,
            kind=ArtifactKind.CREATIVE_BRIEF,
            step_key="brief:1",
            content=dict(BRIEF),
            model="m",
            prompt_ref="p@v1",
        )
    return Tenant(user, org, project.id, run.id, artifact.id)


async def count(conn, table: str) -> int:  # type: ignore[no-untyped-def]
    row = await (await conn.execute(f"select count(*) as n from studio.{table}")).fetchone()  # noqa: S608
    n: int = row["n"]
    return n


async def test_tenants_see_only_their_own_rows(test_db, api_db, worker_db) -> None:  # type: ignore[no-untyped-def]
    a = await make_tenant(test_db, api_db, worker_db)
    b = await make_tenant(test_db, api_db, worker_db)
    for tenant, other in ((a, b), (b, a)):
        async with api_db.transaction(UserScope(tenant.user)) as conn:
            for table in ("projects", "workflow_runs", "artifacts", "approvals", "memberships"):
                assert await count(conn, table) == 1, table
            assert await repo.get_run(conn, other.org, other.run) is None
            assert await repo.get_artifact(conn, other.artifact) is None
        async with worker_db.transaction(WorkerScope(tenant.org)) as conn:
            for table in ("organizations", "workflow_runs", "artifacts", "approvals"):
                assert await count(conn, table) == 1, table


async def test_a_user_without_a_membership_sees_nothing(test_db, api_db, worker_db) -> None:  # type: ignore[no-untyped-def]
    await make_tenant(test_db, api_db, worker_db)
    async with api_db.transaction(UserScope(test_db.add_user())) as conn:
        for table in TENANT_TABLES:
            assert await count(conn, table) == 0, table


async def test_forgetting_the_scope_returns_nothing_and_scope_does_not_leak(  # type: ignore[no-untyped-def]
    test_db, api_db, worker_db
) -> None:
    tenant = await make_tenant(test_db, api_db, worker_db)
    with psycopg.connect(test_db.api, autocommit=True) as conn:
        with conn.transaction():
            conn.execute("select set_config('app.user_id', %s, true)", (str(tenant.user),))
            assert conn.execute("select count(*) from studio.projects").fetchone() == (1,)
        assert conn.execute("select count(*) from studio.projects").fetchone() == (0,)


async def test_cannot_write_into_another_tenant(test_db, api_db, worker_db) -> None:  # type: ignore[no-untyped-def]
    a = await make_tenant(test_db, api_db, worker_db)
    b = await make_tenant(test_db, api_db, worker_db)
    with pytest.raises(errors.InsufficientPrivilege):
        async with api_db.transaction(UserScope(a.user)) as conn:
            await repo.create_project(conn, b.org, "Intruder", a.user)
    # Pointing a row of one's own organization at another tenant's project fails too.
    with pytest.raises(errors.ForeignKeyViolation):
        async with api_db.transaction(UserScope(a.user)) as conn:
            await conn.execute(
                "insert into studio.workflow_runs (organization_id, project_id, workflow, brief,"
                " idempotency_key, created_by) values (%s, %s, 'landing_page', %s, %s, %s)",
                (a.org, b.project, Jsonb({}), uuid4().hex, a.user),
            )
    with pytest.raises(errors.InsufficientPrivilege):
        async with worker_db.transaction(WorkerScope(a.org)) as conn:
            await repo.record_usage(
                conn,
                org_id=b.org,
                run_id=b.run,
                agent="x",
                model="m",
                prompt_ref="p",
                stop_reason=None,
                input_tokens=1,
                output_tokens=1,
                cache_read_tokens=0,
                cache_write_tokens=0,
                duration_ms=1,
            )


async def test_viewer_cannot_write_or_decide(test_db, api_db, worker_db) -> None:  # type: ignore[no-untyped-def]
    tenant = await make_tenant(test_db, api_db, worker_db)
    viewer = test_db.add_user()
    with psycopg.connect(test_db.admin, autocommit=True) as conn:
        conn.execute(
            "insert into studio.memberships (organization_id, user_id, role)"
            " values (%s, %s, 'viewer')",
            (tenant.org, viewer),
        )
    async with api_db.transaction(UserScope(viewer)) as aconn:
        assert await count(aconn, "projects") == 1
        result = await aconn.execute(
            "update studio.approvals set status = 'approved', decided_by = %s, decided_at = now()",
            (viewer,),
        )
        assert result.rowcount == 0
    with pytest.raises(errors.InsufficientPrivilege):
        async with api_db.transaction(UserScope(viewer)) as aconn:
            await repo.create_project(aconn, tenant.org, "Nope", viewer)


@pytest.mark.parametrize(
    "statement",
    [
        "update studio.artifacts set content = '{}'",
        "update studio.organizations set monthly_token_limit = 999999999",
        "update studio.memberships set role = 'owner'",
        "update studio.workflow_runs set brief = '{}'",
        "delete from studio.artifacts",
        "delete from studio.run_events",
        "insert into studio.memberships values (gen_random_uuid(), gen_random_uuid(), 'owner')",
        "select * from studio.claim_next_run('x', 60, 3)",
        "create table langgraph.x ()",
    ],
)
async def test_api_role_lacks_privilege(test_db, api_db, worker_db, statement: str) -> None:  # type: ignore[no-untyped-def]
    tenant = await make_tenant(test_db, api_db, worker_db)
    with pytest.raises(errors.InsufficientPrivilege):
        async with api_db.transaction(UserScope(tenant.user)) as conn:
            await conn.execute(statement)


async def test_approved_deliverable_is_immutable_even_for_the_owner(  # type: ignore[no-untyped-def]
    test_db, api_db, worker_db
) -> None:
    tenant = await make_tenant(test_db, api_db, worker_db)
    with psycopg.connect(test_db.admin, autocommit=True) as conn:
        with pytest.raises(errors.RestrictViolation, match="immutable"):
            conn.execute(
                "update studio.artifacts set content = '{}' where id = %s", (tenant.artifact,)
            )
        conn.execute(
            "update studio.artifacts set status = 'approved' where id = %s", (tenant.artifact,)
        )
        with pytest.raises(errors.RestrictViolation, match="cannot change"):
            conn.execute(
                "update studio.artifacts set status = 'draft' where id = %s", (tenant.artifact,)
            )
        with pytest.raises(errors.RestrictViolation, match="never deleted"):
            conn.execute("delete from studio.artifacts where id = %s", (tenant.artifact,))


def test_every_table_has_row_level_security(test_db) -> None:  # type: ignore[no-untyped-def]
    """Fails when a later migration adds a table and forgets."""
    with psycopg.connect(test_db.admin) as conn:
        rows = conn.execute(
            "select relname, relrowsecurity from pg_class"
            " where relnamespace = 'studio'::regnamespace and relkind = 'r'"
        ).fetchall()
        definers = conn.execute(
            "select proname from pg_proc where pronamespace = 'studio'::regnamespace"
            " and has_function_privilege('public', oid, 'execute')"
        ).fetchall()
    assert {name for name, _ in rows} == set(TENANT_TABLES)
    assert all(enabled for _, enabled in rows)
    assert definers == []
