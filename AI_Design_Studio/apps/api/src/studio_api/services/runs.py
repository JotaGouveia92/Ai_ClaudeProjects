from uuid import UUID

from studio_observability import current_traceparent
from studio_persistence import Database, UserScope
from studio_persistence import repositories as repo
from studio_schemas import (
    Approval,
    ApprovalDecision,
    ApprovalStatus,
    Run,
    RunCreate,
    RunEvent,
    RunEventType,
)

from studio_api.errors import ApiError, not_found
from studio_api.services.organizations import require_member


class RunService:
    def __init__(self, db: Database, user_id: UUID, org_id: UUID) -> None:
        self._db = db
        self._user_id = user_id
        self._org_id = org_id
        self._scope = UserScope(user_id)

    async def start(self, project_id: UUID, request: RunCreate, idempotency_key: str) -> Run:
        """Queue a run. Repeating a request with the same key returns the first run."""
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id, write=True)
            if await repo.get_project(conn, self._org_id, project_id) is None:
                raise not_found("Project")
            active, allowed = await repo.lock_run_quota(conn, self._org_id)
            existing = await repo.find_run_by_key(conn, self._org_id, idempotency_key)
            if existing is not None:
                run, brief = existing
                if run.project_id != project_id or brief != request.brief:
                    raise ApiError(
                        409, "idempotency_conflict", "That key was used for a different request"
                    )
                return run
            if active >= allowed:
                raise ApiError(
                    429, "too_many_active_runs", f"Wait for one of your {active} active runs"
                )
            run = await repo.create_run(
                conn,
                org_id=self._org_id,
                project_id=project_id,
                user_id=self._user_id,
                request=request,
                idempotency_key=idempotency_key,
                traceparent=current_traceparent(),
            )
            await repo.add_event(
                conn, self._org_id, run.id, RunEventType.RUN_QUEUED, actor_id=self._user_id
            )
            return run

    async def list_for_project(self, project_id: UUID) -> list[Run]:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id)
            return await repo.list_runs(conn, self._org_id, project_id)

    async def get(self, run_id: UUID) -> Run:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id)
            run = await repo.get_run(conn, self._org_id, run_id)
        if run is None:
            raise not_found("Run")
        return run

    async def events(self, run_id: UUID, after: int) -> list[RunEvent]:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id)
            return await repo.list_events(conn, self._org_id, run_id, after)

    async def approvals(self, run_id: UUID) -> list[Approval]:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id)
            return await repo.list_approvals(conn, self._org_id, run_id)

    async def pending_approvals(self, project_id: UUID) -> list[Approval]:
        """Everything in the project that waits for a decision, whichever run produced it."""
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id)
            return await repo.list_pending_approvals(conn, self._org_id, project_id)

    async def decide(self, approval_id: UUID, decision: ApprovalDecision) -> Approval:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id, write=True)
            approval = await repo.lock_approval(conn, self._org_id, approval_id)
            if approval is None:
                raise not_found("Approval")
            if approval.status is not ApprovalStatus.PENDING:
                raise ApiError(409, "already_decided", f"This was already {approval.status}")
            decided = await repo.record_decision(conn, approval, decision, self._user_id)
            await repo.add_event(
                conn,
                self._org_id,
                approval.run_id,
                RunEventType.APPROVAL_DECIDED,
                {"approval_id": str(approval.id), "decision": decision.decision},
                actor_id=self._user_id,
            )
            return decided
