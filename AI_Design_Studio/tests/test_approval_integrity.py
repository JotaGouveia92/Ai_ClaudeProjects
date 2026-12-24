"""Approved work and its decisions, attacked from every database role, including the owner."""

from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import psycopg
import pytest
from psycopg import errors
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import PoolTimeout
from studio_persistence import (
    Database,
    PrivilegedRoleError,
    UserScope,
    WorkerScope,
    refuse_privileged_role,
)
from studio_persistence import repositories as repo
from studio_schemas import ApprovalDecision

pytestmark = pytest.mark.db


async def approve(db: Database, tenant: Any) -> None:
    async with db.transaction(UserScope(tenant.user)) as conn:
        approval = await repo.get_approval_for_artifact(conn, tenant.artifact)
        assert approval is not None
        await repo.record_decision(conn, approval, ApprovalDecision(decision="approved"))


def rows(admin: str, table: str, column: str, value: UUID) -> list[dict[str, Any]]:
    with psycopg.connect(admin, row_factory=dict_row) as conn:
        return conn.execute(
            f"select to_jsonb(t) as r from studio.{table} t where {column} = %s",  # noqa: S608
            (value,),
        ).fetchall()


def snapshot(admin: str, tenant: Any) -> tuple[Any, Any]:
    (artifact,) = rows(admin, "artifacts", "id", tenant.artifact)
    (approval,) = rows(admin, "approvals", "artifact_id", tenant.artifact)
    return artifact["r"], approval["r"]


# Approved work


@pytest.mark.parametrize("replication_role", ["origin", "replica"])
@pytest.mark.parametrize(
    "statement",
    [
        "update studio.artifacts set content = '{}' where id = %(id)s",
        "update studio.artifacts set status = 'draft' where id = %(id)s",
        "delete from studio.artifacts where id = %(id)s",
        "update studio.approvals set status = 'pending' where artifact_id = %(id)s",
        "update studio.approvals set comment = 'x' where artifact_id = %(id)s",
        "delete from studio.approvals where artifact_id = %(id)s",
        "truncate studio.artifacts, studio.approvals, studio.artifact_recoveries,"
        " studio.artifact_sources",
        "truncate studio.organizations cascade",
        "truncate studio.run_events",
        "truncate studio.llm_usage",
    ],
)
async def test_the_owner_cannot_change_or_empty_approved_work_by_accident(
    test_db: Any, api_db: Database, new_tenant: Any, statement: str, replication_role: str
) -> None:
    tenant = await new_tenant()
    await approve(api_db, tenant)
    before = snapshot(test_db.admin, tenant)
    with (
        psycopg.connect(
            test_db.admin, options=f"-c session_replication_role={replication_role}"
        ) as conn,
        pytest.raises(errors.RestrictViolation),
    ):
        conn.execute(statement, {"id": tenant.artifact} if "%(id)s" in statement else None)
    assert snapshot(test_db.admin, tenant) == before


async def test_recovery_records_are_permanent(
    test_db: Any, api_db: Database, new_tenant: Any
) -> None:
    tenant = await new_tenant()
    await approve(api_db, tenant)
    with psycopg.connect(test_db.admin, autocommit=True) as conn:
        conn.execute(
            "insert into studio.artifact_recoveries"
            " (method, organization_id, project_id, artifact_id, reason, operator)"
            " values ('reinstated_from_backup', %s, %s, %s, 'r', 'o')",
            (tenant.org, tenant.project, tenant.artifact),
        )
        for statement in (
            "update studio.artifact_recoveries set operator = 'someone else'",
            "delete from studio.artifact_recoveries",
            "truncate studio.artifact_recoveries",
        ):
            with pytest.raises(errors.RestrictViolation):
                conn.execute(statement)


async def test_an_outsider_cannot_call_the_restore_function(
    api_db: Database, new_tenant: Any
) -> None:
    victim, attacker = await new_tenant(), await new_tenant()
    await approve(api_db, victim)
    for artifact in (victim.artifact, uuid4()):
        with pytest.raises(errors.InsufficientPrivilege, match="not allowed"):
            async with api_db.transaction(UserScope(attacker.user)) as conn:
                await repo.restore_approved_version(conn, artifact, "mine now")


# Recovery from a backup, after the owner has deliberately switched the protection off


def lose_rows(admin: str, tenant: Any) -> None:
    with psycopg.connect(admin) as conn:
        for table in ("approvals", "artifacts"):
            conn.execute(f"alter table studio.{table} disable trigger user")
        conn.execute("delete from studio.approvals where artifact_id = %s", (tenant.artifact,))
        conn.execute("delete from studio.artifacts where id = %s", (tenant.artifact,))
        for table in ("approvals", "artifacts"):
            conn.execute(f"alter table studio.{table} enable trigger user")
        # `enable trigger` alone would drop the "always" setting.
        conn.execute("alter table studio.approvals enable always trigger guard_approval")
        conn.execute("alter table studio.approvals enable always trigger block_truncate")
        conn.execute("alter table studio.artifacts enable always trigger guard_artifact")
        conn.execute("alter table studio.artifacts enable always trigger block_truncate")


REINSTATE = "select studio.reinstate_from_backup(%s, %s, %s, %s)"


async def test_lost_rows_come_back_exactly_with_an_audit_record(
    test_db: Any, api_db: Database, new_tenant: Any
) -> None:
    tenant = await new_tenant()
    await approve(api_db, tenant)
    backup = snapshot(test_db.admin, tenant)
    lose_rows(test_db.admin, tenant)
    with psycopg.connect(test_db.admin) as conn:
        conn.execute(REINSTATE, (*map(Jsonb, backup), "Ana Operator", "Rows lost on 1 May"))
    assert snapshot(test_db.admin, tenant) == backup
    (record,) = rows(test_db.admin, "artifact_recoveries", "artifact_id", tenant.artifact)
    assert record["r"]["operator"] == "Ana Operator"
    assert record["r"]["database_login"] == "postgres"
    assert record["r"]["performed_at"]
    async with api_db.transaction(UserScope(tenant.user)) as aconn:
        assert len(await repo.list_recoveries(aconn, tenant.org, tenant.project)) == 1


async def test_reinstating_needs_an_operator_a_reason_and_the_decision(
    test_db: Any, api_db: Database, new_tenant: Any
) -> None:
    tenant = await new_tenant()
    await approve(api_db, tenant)
    artifact, approval = map(Jsonb, snapshot(test_db.admin, tenant))
    lose_rows(test_db.admin, tenant)
    for arguments in (
        (artifact, approval, None, "reason"),
        (artifact, approval, " ", "reason"),
        (artifact, approval, "Ana", " "),
        (artifact, None, "Ana", "The decision is missing"),
    ):
        with (
            pytest.raises(errors.CheckViolation),
            psycopg.connect(test_db.admin) as conn,
        ):
            conn.execute(REINSTATE, arguments)
    assert rows(test_db.admin, "artifacts", "id", tenant.artifact) == []


def test_the_documented_protection_check_works(test_db: Any) -> None:
    guide = (Path(__file__).parents[1] / "docs/recovery.md").read_text()
    check = guide.split("```sql\n")[1].split("```")[0].encode()
    with psycopg.connect(test_db.admin) as conn:
        assert conn.execute(check).fetchall() == []
        conn.execute("alter table studio.artifacts disable trigger guard_artifact")
        conn.execute("alter table studio.approvals disable trigger check_decision")
        assert conn.execute(check).fetchall() == [("guard_artifact",), ("check_decision",)]
        conn.rollback()


# Decisions


@pytest.mark.parametrize(
    ("status", "comment", "error", "problem"),
    [
        ("pending", "x", errors.CheckViolation, "must be approved or rejected"),
        ("rejected", None, errors.CheckViolation, "approval_rejection_has_reason"),
        ("rejected", "  ", errors.CheckViolation, "approval_rejection_has_reason"),
        ("maybe", None, errors.InvalidTextRepresentation, "maybe"),
        (None, None, errors.IntegrityError, "status"),
    ],
)
async def test_the_api_role_cannot_record_an_invalid_decision(
    api_db: Database,
    new_tenant: Any,
    status: str | None,
    comment: str | None,
    error: type[Exception],
    problem: str,
) -> None:
    tenant = await new_tenant()
    with pytest.raises(error, match=problem):
        async with api_db.transaction(UserScope(tenant.user)) as conn:
            await conn.execute(
                "update studio.approvals set status = %s, comment = %s", (status, comment)
            )


async def test_the_database_stamps_who_decided_and_when(
    test_db: Any, api_db: Database, new_tenant: Any
) -> None:
    tenant = await new_tenant()
    with psycopg.connect(test_db.admin, autocommit=True) as conn:
        decide = "update studio.approvals set status = 'approved' where artifact_id = %s"
        with pytest.raises(errors.CheckViolation, match="responsible user"):
            conn.execute(decide, (tenant.artifact,))
    await approve(api_db, tenant)
    artifact, approval = snapshot(test_db.admin, tenant)
    assert artifact["status"] == approval["status"] == "approved"
    assert approval["decided_by"] == str(tenant.user)
    assert approval["decided_at"] >= approval["created_at"]


async def test_no_role_can_approve_work_without_a_recorded_decision(
    test_db: Any, api_db: Database, worker_db: Database, new_tenant: Any
) -> None:
    tenant = await new_tenant()
    mark = "update studio.artifacts set status = 'approved'"
    with pytest.raises(errors.InsufficientPrivilege):
        async with api_db.transaction(UserScope(tenant.user)) as conn:
            await conn.execute(mark)
    with pytest.raises(errors.InsufficientPrivilege):
        async with worker_db.transaction(WorkerScope(tenant.org)) as conn:
            await conn.execute(mark)
    with pytest.raises(errors.InsufficientPrivilege):
        async with worker_db.transaction(WorkerScope(tenant.org)) as conn:
            await conn.execute(
                "insert into studio.artifacts (organization_id, project_id, run_id, kind, version,"
                " step_key, content, model, prompt_ref, status)"
                " values (%s, %s, %s, 'creative_brief', 9, 's', '{}', 'm', 'p', 'approved')",
                (tenant.org, tenant.project, tenant.run),
            )
    with (
        pytest.raises(errors.CheckViolation, match="must match"),
        psycopg.connect(test_db.admin) as admin,
    ):
        admin.execute(mark + " where id = %s", (tenant.artifact,))
    assert snapshot(test_db.admin, tenant)[0]["status"] == "draft"


@pytest.mark.parametrize("missing", ["decided_by", "decided_at"])
async def test_a_half_recorded_decision_is_refused_even_for_the_owner(
    test_db: Any, api_db: Database, new_tenant: Any, missing: str
) -> None:
    tenant = await new_tenant()
    await approve(api_db, tenant)
    artifact, approval = snapshot(test_db.admin, tenant)
    lose_rows(test_db.admin, tenant)
    with (
        pytest.raises(errors.CheckViolation, match="approval_decision_is_complete"),
        psycopg.connect(test_db.admin) as conn,
    ):
        conn.execute(REINSTATE, (Jsonb(artifact), Jsonb(approval | {missing: None}), "Ana", "r"))


# Service logins


async def test_services_refuse_an_administrator_login(test_db: Any) -> None:
    async with await psycopg.AsyncConnection.connect(test_db.admin) as conn:
        with pytest.raises(PrivilegedRoleError):
            await refuse_privileged_role(conn)
    for dsn in (test_db.api, test_db.worker):
        async with await psycopg.AsyncConnection.connect(dsn) as conn:
            await refuse_privileged_role(conn)
    db = Database(test_db.admin, max_size=1)
    await db.open()
    try:
        with pytest.raises(PoolTimeout):
            await db.ping()
    finally:
        await db.close()
