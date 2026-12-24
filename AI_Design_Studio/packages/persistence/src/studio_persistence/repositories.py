"""SQL lives here and nowhere else. Functions take a scoped connection from `Database`."""

from datetime import timedelta
from uuid import UUID

from psycopg.types.json import Jsonb
from studio_schemas import (
    Approval,
    ApprovalDecision,
    Artifact,
    ArtifactKind,
    ArtifactRecovery,
    Organization,
    Project,
    ProjectBrief,
    Run,
    RunCreate,
    RunEvent,
    RunEventType,
    RunStatus,
)

from studio_persistence.database import Connection, fetch_all, fetch_one

_ORG = "o.id, o.name, o.slug, m.role, o.created_at"
_PROJECT = "id, organization_id, name, created_at"
_RUN = "id, project_id, workflow, status, error_code, created_at, updated_at"
_ARTIFACT = "id, project_id, run_id, kind, version, status, content, model, prompt_ref, created_at"
_APPROVAL = "id, run_id, artifact_id, status, comment, decided_by, decided_at, created_at"
_RECOVERY = (
    "id, project_id, method, source_artifact_id, artifact_id, reason, performed_by, performed_at"
)


# Organizations and projects


async def list_organizations(conn: Connection, user_id: UUID) -> list[Organization]:
    rows = await fetch_all(
        conn,
        f"select {_ORG} from studio.organizations o join studio.memberships m"
        " on m.organization_id = o.id and m.user_id = %s order by o.name limit 100",
        (user_id,),
    )
    return [Organization.model_validate(r) for r in rows]


async def get_organization(conn: Connection, user_id: UUID, org_id: UUID) -> Organization | None:
    row = await fetch_one(
        conn,
        f"select {_ORG} from studio.organizations o join studio.memberships m"
        " on m.organization_id = o.id and m.user_id = %s where o.id = %s",
        (user_id, org_id),
    )
    return Organization.model_validate(row) if row else None


async def create_organization(conn: Connection, name: str, slug: str) -> UUID:
    row = await fetch_one(conn, "select studio.create_organization(%s, %s) as id", (name, slug))
    assert row is not None  # noqa: S101
    org_id: UUID = row["id"]
    return org_id


async def list_projects(conn: Connection, org_id: UUID) -> list[Project]:
    rows = await fetch_all(
        conn,
        f"select {_PROJECT} from studio.projects where organization_id = %s"
        " order by created_at desc limit 200",
        (org_id,),
    )
    return [Project.model_validate(r) for r in rows]


async def get_project(conn: Connection, org_id: UUID, project_id: UUID) -> Project | None:
    row = await fetch_one(
        conn,
        f"select {_PROJECT} from studio.projects where organization_id = %s and id = %s",
        (org_id, project_id),
    )
    return Project.model_validate(row) if row else None


async def create_project(conn: Connection, org_id: UUID, name: str, user_id: UUID) -> Project:
    row = await fetch_one(
        conn,
        "insert into studio.projects (organization_id, name, created_by) values (%s, %s, %s)"
        f" returning {_PROJECT}",
        (org_id, name, user_id),
    )
    return Project.model_validate(row)


# Runs


async def lock_run_quota(conn: Connection, org_id: UUID) -> tuple[int, int]:
    """Serialize run creation per organization, then return (active, allowed)."""
    await conn.execute("select pg_advisory_xact_lock(hashtextextended(%s, 0))", (str(org_id),))
    row = await fetch_one(
        conn,
        "select o.max_active_runs as allowed, (select count(*) from studio.workflow_runs r"
        " where r.organization_id = o.id and r.status in ('queued', 'running')) as active"
        " from studio.organizations o where o.id = %s",
        (org_id,),
    )
    return (row["active"], row["allowed"]) if row else (0, 0)


async def find_run_by_key(
    conn: Connection, org_id: UUID, key: str
) -> tuple[Run, ProjectBrief] | None:
    row = await fetch_one(
        conn,
        f"select {_RUN}, brief from studio.workflow_runs"
        " where organization_id = %s and idempotency_key = %s",
        (org_id, key),
    )
    if row is None:
        return None
    brief = ProjectBrief.model_validate(row.pop("brief"))
    return Run.model_validate(row), brief


async def create_run(
    conn: Connection,
    *,
    org_id: UUID,
    project_id: UUID,
    user_id: UUID,
    request: RunCreate,
    idempotency_key: str,
    traceparent: str | None,
) -> Run:
    row = await fetch_one(
        conn,
        "insert into studio.workflow_runs (organization_id, project_id, workflow, brief,"
        " idempotency_key, traceparent, created_by) values (%s, %s, %s, %s, %s, %s, %s)"
        f" returning {_RUN}",
        (
            org_id,
            project_id,
            request.workflow,
            Jsonb(request.brief.model_dump(mode="json")),
            idempotency_key,
            traceparent,
            user_id,
        ),
    )
    return Run.model_validate(row)


async def list_runs(conn: Connection, org_id: UUID, project_id: UUID) -> list[Run]:
    rows = await fetch_all(
        conn,
        f"select {_RUN} from studio.workflow_runs"
        " where organization_id = %s and project_id = %s order by created_at desc limit 50",
        (org_id, project_id),
    )
    return [Run.model_validate(r) for r in rows]


async def get_run(conn: Connection, org_id: UUID, run_id: UUID) -> Run | None:
    row = await fetch_one(
        conn,
        f"select {_RUN} from studio.workflow_runs where organization_id = %s and id = %s",
        (org_id, run_id),
    )
    return Run.model_validate(row) if row else None


async def list_events(conn: Connection, org_id: UUID, run_id: UUID, after: int) -> list[RunEvent]:
    rows = await fetch_all(
        conn,
        "select id, run_id, type, detail, created_at from studio.run_events"
        " where organization_id = %s and run_id = %s and id > %s order by id limit 200",
        (org_id, run_id, after),
    )
    return [RunEvent.model_validate(r) for r in rows]


async def add_event(
    conn: Connection,
    org_id: UUID,
    run_id: UUID,
    event: RunEventType,
    detail: dict[str, str | int | None] | None = None,
    *,
    actor_id: UUID | None = None,
) -> None:
    if actor_id is None:
        await conn.execute(
            "insert into studio.run_events (organization_id, run_id, type, detail)"
            " values (%s, %s, %s, %s)",
            (org_id, run_id, event, Jsonb(detail or {})),
        )
    else:
        await conn.execute(
            "insert into studio.run_events (organization_id, run_id, type, detail, actor_id)"
            " values (%s, %s, %s, %s, %s)",
            (org_id, run_id, event, Jsonb(detail or {}), actor_id),
        )


# Artifacts and approvals


async def list_artifacts(conn: Connection, org_id: UUID, project_id: UUID) -> list[Artifact]:
    rows = await fetch_all(
        conn,
        f"select {_ARTIFACT} from studio.artifacts"
        " where organization_id = %s and project_id = %s order by kind, version desc limit 100",
        (org_id, project_id),
    )
    return [Artifact.model_validate(r) for r in rows]


async def get_artifact(conn: Connection, artifact_id: UUID) -> Artifact | None:
    row = await fetch_one(
        conn,
        f"select {_ARTIFACT} from studio.artifacts where id = %s",
        (artifact_id,),
    )
    return Artifact.model_validate(row) if row else None


async def artifact_exists(conn: Connection, org_id: UUID, artifact_id: UUID) -> bool:
    row = await fetch_one(
        conn,
        "select id from studio.artifacts where organization_id = %s and id = %s",
        (org_id, artifact_id),
    )
    return row is not None


async def find_artifact_by_step(conn: Connection, run_id: UUID, step_key: str) -> Artifact | None:
    row = await fetch_one(
        conn,
        f"select {_ARTIFACT} from studio.artifacts where run_id = %s and step_key = %s",
        (run_id, step_key),
    )
    return Artifact.model_validate(row) if row else None


async def add_artifact_for_approval(
    conn: Connection,
    *,
    org_id: UUID,
    project_id: UUID,
    run_id: UUID,
    kind: ArtifactKind,
    step_key: str,
    content: dict[str, object],
    model: str,
    prompt_ref: str,
) -> Artifact:
    """Store the next version and open its approval gate together."""
    await conn.execute(
        "select pg_advisory_xact_lock(hashtextextended(%s, 1))", (f"{project_id}:{kind}",)
    )
    row = await fetch_one(
        conn,
        "insert into studio.artifacts (organization_id, project_id, run_id, kind, version,"
        " step_key, content, model, prompt_ref) values (%s, %s, %s, %s, (select"
        " coalesce(max(version), 0) + 1 from studio.artifacts where project_id = %s and kind = %s),"
        f" %s, %s, %s, %s) returning {_ARTIFACT}",
        (
            org_id,
            project_id,
            run_id,
            kind,
            project_id,
            kind,
            step_key,
            Jsonb(content),
            model,
            prompt_ref,
        ),
    )
    artifact = Artifact.model_validate(row)
    await conn.execute(
        "insert into studio.approvals (organization_id, run_id, artifact_id) values (%s, %s, %s)",
        (org_id, run_id, artifact.id),
    )
    return artifact


async def list_approvals(conn: Connection, org_id: UUID, run_id: UUID) -> list[Approval]:
    rows = await fetch_all(
        conn,
        f"select {_APPROVAL} from studio.approvals"
        " where organization_id = %s and run_id = %s order by created_at",
        (org_id, run_id),
    )
    return [Approval.model_validate(r) for r in rows]


async def list_pending_approvals(
    conn: Connection, org_id: UUID, project_id: UUID
) -> list[Approval]:
    """Across all runs of a project, newest deliverable first."""
    rows = await fetch_all(
        conn,
        "select p.id, p.run_id, p.artifact_id, p.status, p.comment, p.decided_by, p.decided_at,"
        " p.created_at from studio.approvals p join studio.artifacts a on a.id = p.artifact_id"
        " where p.organization_id = %s and a.project_id = %s and p.status = 'pending'"
        " order by a.kind, a.version desc limit 100",
        (org_id, project_id),
    )
    return [Approval.model_validate(r) for r in rows]


async def get_approval_for_artifact(conn: Connection, artifact_id: UUID) -> Approval | None:
    row = await fetch_one(
        conn,
        f"select {_APPROVAL} from studio.approvals where artifact_id = %s",
        (artifact_id,),
    )
    return Approval.model_validate(row) if row else None


async def lock_approval(conn: Connection, org_id: UUID, approval_id: UUID) -> Approval | None:
    """Lock the run, then its approval. The worker takes the same run lock when it pauses."""
    await conn.execute(
        "select r.id from studio.workflow_runs r join studio.approvals a on a.run_id = r.id"
        " where a.organization_id = %s and a.id = %s for update of r",
        (org_id, approval_id),
    )
    row = await fetch_one(
        conn,
        f"select {_APPROVAL} from studio.approvals"
        " where organization_id = %s and id = %s for update",
        (org_id, approval_id),
    )
    return Approval.model_validate(row) if row else None


async def record_decision(
    conn: Connection, approval: Approval, decision: ApprovalDecision
) -> Approval:
    """The database stamps who and when from the scope, and updates the artifact to match."""
    row = await fetch_one(
        conn,
        "update studio.approvals set status = %s, comment = %s"
        f" where id = %s returning {_APPROVAL}",
        (decision.decision, decision.comment or None, approval.id),
    )
    # A run that is still finishing its step re-queues itself when it sees the decision.
    await conn.execute(
        "update studio.workflow_runs set status = 'queued', attempts = 0, available_at = now(),"
        " updated_at = now() where id = %s and status = 'awaiting_approval'",
        (approval.run_id,),
    )
    return Approval.model_validate(row)


async def restore_approved_version(conn: Connection, artifact_id: UUID, reason: str) -> Artifact:
    row = await fetch_one(
        conn, "select studio.restore_approved_version(%s, %s) as id", (artifact_id, reason)
    )
    assert row is not None  # noqa: S101
    restored = await get_artifact(conn, row["id"])
    assert restored is not None  # noqa: S101
    return restored


async def list_recoveries(
    conn: Connection, org_id: UUID, project_id: UUID
) -> list[ArtifactRecovery]:
    rows = await fetch_all(
        conn,
        f"select {_RECOVERY} from studio.artifact_recoveries"
        " where organization_id = %s and project_id = %s order by performed_at desc limit 100",
        (org_id, project_id),
    )
    return [ArtifactRecovery.model_validate(r) for r in rows]


# Worker side


async def load_claimed_run(
    conn: Connection, run_id: UUID, worker: str
) -> tuple[Run, ProjectBrief, str | None, int] | None:
    row = await fetch_one(
        conn,
        f"select {_RUN}, brief, traceparent, attempts from studio.workflow_runs"
        " where id = %s and claimed_by = %s and status = 'running'",
        (run_id, worker),
    )
    if row is None:
        return None
    brief = ProjectBrief.model_validate(row.pop("brief"))
    traceparent: str | None = row.pop("traceparent")
    attempts: int = row.pop("attempts")
    return Run.model_validate(row), brief, traceparent, attempts


async def lock_owned_run(conn: Connection, run_id: UUID, worker: str) -> bool:
    """Fencing: false when this worker's lease was taken over, so it must not write."""
    row = await fetch_one(
        conn,
        "select id from studio.workflow_runs where id = %s and claimed_by = %s"
        " and status = 'running' for update",
        (run_id, worker),
    )
    return row is not None


async def renew_lease(conn: Connection, run_id: UUID, worker: str, seconds: int) -> bool:
    row = await fetch_one(
        conn,
        "update studio.workflow_runs set lease_expires_at = now() + %s where id = %s"
        " and claimed_by = %s and status = 'running' returning id",
        (timedelta(seconds=seconds), run_id, worker),
    )
    return row is not None


async def release_run(
    conn: Connection,
    run_id: UUID,
    status: RunStatus,
    *,
    error_code: str | None = None,
    delay: timedelta = timedelta(0),
    reset_attempts: bool = False,
) -> None:
    await conn.execute(
        "update studio.workflow_runs set status = %s, error_code = %s, claimed_by = null,"
        " lease_expires_at = null, available_at = now() + %s, updated_at = now(),"
        " attempts = case when %s then 0 else attempts end where id = %s",
        (status, error_code, delay, reset_attempts, run_id),
    )


async def tokens_used_this_month(conn: Connection, org_id: UUID) -> tuple[int, int]:
    row = await fetch_one(
        conn,
        "select o.monthly_token_limit as allowed, coalesce((select sum(u.input_tokens"
        " + u.output_tokens + u.cache_read_tokens + u.cache_write_tokens) from studio.llm_usage u"
        " where u.organization_id = o.id and u.created_at >= date_trunc('month', now())), 0)"
        "::bigint as used from studio.organizations o where o.id = %s",
        (org_id,),
    )
    return (row["used"], row["allowed"]) if row else (0, 0)


async def answers_since_last_artifact(conn: Connection, org_id: UUID, run_id: UUID) -> int:
    """Answers this run has paid for and not turned into a saved draft."""
    row = await fetch_one(
        conn,
        "select count(*) as answers from studio.llm_usage u"
        " join studio.workflow_runs r on r.organization_id = u.organization_id and r.id = u.run_id"
        " where u.organization_id = %s and u.run_id = %s and u.created_at >= r.created_at"
        " and u.created_at > coalesce((select max(a.created_at) from studio.artifacts a"
        " where a.organization_id = r.organization_id and a.run_id = r.id), '-infinity')",
        (org_id, run_id),
    )
    return row["answers"] if row else 0


async def record_usage(
    conn: Connection,
    *,
    org_id: UUID,
    run_id: UUID,
    agent: str,
    model: str,
    prompt_ref: str,
    stop_reason: str | None,
    input_tokens: int,
    output_tokens: int,
    cache_read_tokens: int,
    cache_write_tokens: int,
    duration_ms: int,
) -> None:
    await conn.execute(
        "insert into studio.llm_usage (organization_id, run_id, agent, model, prompt_ref,"
        " stop_reason, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens,"
        " duration_ms) values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (
            org_id,
            run_id,
            agent,
            model,
            prompt_ref,
            stop_reason,
            input_tokens,
            output_tokens,
            cache_read_tokens,
            cache_write_tokens,
            duration_ms,
        ),
    )
