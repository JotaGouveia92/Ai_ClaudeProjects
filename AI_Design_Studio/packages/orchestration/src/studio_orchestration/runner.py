"""Executes one claimed run until it finishes, fails or needs a person."""

import asyncio
import math
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress
from dataclasses import dataclass
from datetime import timedelta
from typing import Any
from uuid import UUID

import structlog
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.types import Command
from studio_agents import AgentError, StructuredLLM
from studio_observability import get_logger, remote_context, tracer
from studio_persistence import Database, InvalidDataError, WorkerScope
from studio_persistence import repositories as repo
from studio_schemas import (
    ApprovalStatus,
    Artifact,
    ArtifactKind,
    ArtifactStatus,
    BriefArtifact,
    CopyArtifact,
    CreativeBrief,
    DirectionArtifact,
    DossierArtifact,
    EvidenceSourceType,
    LayoutArtifact,
    PageCopy,
    PageLayout,
    ProjectBrief,
    ResearchDossier,
    Run,
    RunEventType,
    RunStatus,
    StrategyArtifact,
    SuppliedMaterial,
    UXStrategy,
    VisualDirection,
    WorkflowName,
)
from studio_workflows import (
    MissingApprovalError,
    Resume,
    StageContent,
    WorkflowContext,
    build_landing_page_graph,
    build_site_design_graph,
)

from studio_orchestration.gateway import (
    BudgetExceededError,
    LLMUsage,
    ProviderRejectedError,
    TransientLLMError,
    UsageMeter,
)

log = get_logger(__name__)
_MAX_RETRY_DELAY_SECONDS = 3_600
_tracer = tracer(__name__)


class LeaseLostError(Exception):
    """Another worker owns this run now. Stop without writing."""


@dataclass(frozen=True, slots=True)
class RunnerSettings:
    worker_id: str
    lease_seconds: int = 60
    max_attempts: int = 4


class RunServices:
    """`WorkflowServices` for one run. Every write first proves the lease is still held."""

    def __init__(self, db: Database, scope: WorkerScope, run: Run, worker_id: str) -> None:
        self._db = db
        self._scope = scope
        self._run = run
        self._worker_id = worker_id

    async def find_artifact(self, step_key: str) -> UUID | None:
        async with self._db.transaction(self._scope) as conn:
            artifact = await repo.find_artifact_by_step(conn, self._run.id, step_key)
        return artifact.id if artifact else None

    async def _load[T: Artifact](self, artifact_id: UUID, expected: type[T]) -> T:
        async with self._db.transaction(self._scope) as conn:
            artifact = await repo.get_artifact(conn, artifact_id)
        if not isinstance(artifact, expected):
            raise LookupError("artifact not found")
        return artifact

    async def is_approved(self, artifact_id: UUID) -> bool:
        async with self._db.transaction(self._scope) as conn:
            artifact = await repo.get_artifact(conn, artifact_id)
        return artifact is not None and artifact.status is ArtifactStatus.APPROVED

    async def load_brief(self, artifact_id: UUID) -> CreativeBrief:
        return (await self._load(artifact_id, BriefArtifact)).content

    async def load_dossier(self, artifact_id: UUID) -> ResearchDossier:
        return (await self._load(artifact_id, DossierArtifact)).content

    async def load_strategy(self, artifact_id: UUID) -> UXStrategy:
        return (await self._load(artifact_id, StrategyArtifact)).content

    async def load_copy(self, artifact_id: UUID) -> PageCopy:
        return (await self._load(artifact_id, CopyArtifact)).content

    async def load_direction(self, artifact_id: UUID) -> VisualDirection:
        return (await self._load(artifact_id, DirectionArtifact)).content

    async def load_layout(self, artifact_id: UUID) -> PageLayout:
        return (await self._load(artifact_id, LayoutArtifact)).content

    async def load_materials(self) -> list[SuppliedMaterial]:
        async with self._db.transaction(self._scope) as conn:
            materials = await repo.list_materials(
                conn, self._scope.organization_id, self._run.project_id
            )
        return [
            SuppliedMaterial(
                id=str(material.id),
                source_type=EvidenceSourceType.USER_PROVIDED,
                source_label=material.source_label,
                captured_at=material.created_at,
                text=material.content,
            )
            for material in materials
        ]

    async def load_feedback(self, artifact_id: UUID) -> str | None:
        async with self._db.transaction(self._scope) as conn:
            approval = await repo.get_approval_for_artifact(conn, artifact_id)
        return approval.comment if approval else None

    async def submit_for_approval(
        self,
        *,
        kind: ArtifactKind,
        step_key: str,
        content: StageContent,
        model: str,
        prompt_ref: str,
        sources: Sequence[UUID] = (),
    ) -> UUID:
        org_id, run_id = self._scope.organization_id, self._run.id
        async with self._db.transaction(self._scope) as conn:
            if not await repo.lock_owned_run(conn, run_id, self._worker_id):
                raise LeaseLostError
            artifact = await repo.add_artifact_for_approval(
                conn,
                org_id=org_id,
                project_id=self._run.project_id,
                run_id=run_id,
                kind=kind,
                step_key=step_key,
                content=content.model_dump(mode="json"),
                model=model,
                prompt_ref=prompt_ref,
                sources=sources,
            )
            detail: dict[str, str | int | None] = {
                "artifact_id": str(artifact.id),
                "kind": kind.value,
                "version": artifact.version,
            }
            await repo.add_event(conn, org_id, run_id, RunEventType.ARTIFACT_CREATED, detail)
            await repo.add_event(conn, org_id, run_id, RunEventType.APPROVAL_REQUESTED, detail)
        return artifact.id


class WorkflowRunner:
    def __init__(
        self,
        db: Database,
        checkpointer: BaseCheckpointSaver[Any],
        llm_factory: Callable[[UsageMeter], StructuredLLM],
        settings: RunnerSettings,
    ) -> None:
        self._db = db
        self._llm_factory = llm_factory
        self._settings = settings
        self._graphs: dict[WorkflowName, Any] = {
            WorkflowName.LANDING_PAGE: build_landing_page_graph().compile(
                checkpointer=checkpointer
            ),
            WorkflowName.SITE_DESIGN: build_site_design_graph().compile(checkpointer=checkpointer),
        }

    async def run_once(self) -> bool:
        """Claim and execute one run. False when there was nothing to do."""
        claimed = await self._db.claim_next_run(
            self._settings.worker_id,
            lease_seconds=self._settings.lease_seconds,
            max_attempts=self._settings.max_attempts,
        )
        if claimed is None:
            return False
        run_id, org_id = claimed
        scope = WorkerScope(org_id)
        async with self._db.transaction(scope) as conn:
            loaded = await repo.load_claimed_run(conn, run_id, self._settings.worker_id)
        if loaded is None:
            return True
        run, brief, traceparent, attempt = loaded
        with (
            structlog.contextvars.bound_contextvars(run_id=str(run_id), org_id=str(org_id)),
            _tracer.start_as_current_span(
                f"workflow {run.workflow}", context=remote_context(traceparent)
            ) as span,
        ):
            span.set_attribute("studio.run_id", str(run_id))
            span.set_attribute("studio.org_id", str(org_id))
            await self._supervise(scope, run, brief, attempt)
        return True

    async def _supervise(
        self, scope: WorkerScope, run: Run, brief: ProjectBrief, attempt: int
    ) -> None:
        """Run the graph while renewing the lease. Losing the lease cancels the work."""
        work = asyncio.create_task(self._advance(scope, run, brief))
        heartbeat = asyncio.create_task(self._keep_lease(scope, run.id))
        try:
            await asyncio.wait({work, heartbeat}, return_when=asyncio.FIRST_COMPLETED)
            if not work.done():
                log.warning("lease_lost")
                return
            await self._settle(scope, run, attempt, work)
        finally:
            for task in (work, heartbeat):
                task.cancel()
                with suppress(asyncio.CancelledError, Exception):
                    await task

    async def _keep_lease(self, scope: WorkerScope, run_id: UUID) -> None:
        while True:
            await asyncio.sleep(self._settings.lease_seconds / 3)
            async with self._db.transaction(scope) as conn:
                held = await repo.renew_lease(
                    conn, run_id, self._settings.worker_id, self._settings.lease_seconds
                )
            if not held:
                return

    async def _advance(self, scope: WorkerScope, run: Run, brief: ProjectBrief) -> str | None:
        """Start or resume the graph. Returns its outcome, or None when it is paused."""
        config: Any = {"configurable": {"thread_id": str(run.id)}}
        context = WorkflowContext(
            submission=brief,
            services=RunServices(self._db, scope, run, self._settings.worker_id),
            llm=self._llm_factory(self._meter(scope, run.id)),
        )
        graph = self._graphs[run.workflow]
        snapshot = await graph.aget_state(config)
        graph_input: Any
        if not snapshot.created_at:
            async with self._db.transaction(scope) as conn:
                await repo.add_event(conn, scope.organization_id, run.id, RunEventType.RUN_STARTED)
            graph_input = {"revision": 1}
        elif snapshot.interrupts:
            resume = await self._decision(scope, UUID(snapshot.values["artifact_id"]))
            if resume is None:
                return None
            graph_input = Command(resume=resume)
        else:
            graph_input = None  # A worker died mid-run: continue from the last checkpoint.
        if snapshot.created_at and not snapshot.next:
            values = snapshot.values
        else:
            await graph.ainvoke(graph_input, config, context=context, durability="sync")
            after = await graph.aget_state(config)
            if after.next:
                return None
            values = after.values
        outcome: str = values["outcome"]
        return outcome

    async def _decision(self, scope: WorkerScope, artifact_id: UUID) -> Resume | None:
        async with self._db.transaction(scope) as conn:
            approval = await repo.get_approval_for_artifact(conn, artifact_id)
        if approval is None or approval.status is ApprovalStatus.PENDING:
            return None
        return {
            "decision": "approved" if approval.status is ApprovalStatus.APPROVED else "rejected"
        }

    async def _settle(
        self, scope: WorkerScope, run: Run, attempt: int, work: asyncio.Task[str | None]
    ) -> None:
        """Turn the result into exactly one state change, if the lease is still ours."""
        error = work.exception()
        if isinstance(error, LeaseLostError):
            log.warning("lease_lost")
            return
        org_id = scope.organization_id
        async with self._db.transaction(scope) as conn:
            if not await repo.lock_owned_run(conn, run.id, self._settings.worker_id):
                log.warning("lease_lost")
                return
            if error is None:
                outcome = work.result()
                if outcome is None:
                    # The run row is locked, so a decision is either visible here or will wait
                    # for us and then re-queue the run itself.
                    approvals = await repo.list_approvals(conn, org_id, run.id)
                    waiting = any(a.status is ApprovalStatus.PENDING for a in approvals)
                    status = RunStatus.AWAITING_APPROVAL if waiting else RunStatus.QUEUED
                    await repo.release_run(conn, run.id, status, reset_attempts=True)
                elif outcome == "approved":
                    await repo.release_run(conn, run.id, RunStatus.SUCCEEDED)
                    await repo.add_event(conn, org_id, run.id, RunEventType.RUN_SUCCEEDED)
                else:
                    await self._fail(conn, org_id, run.id, outcome)
                return
            if self._is_transient(error) and attempt < self._settings.max_attempts:
                delay = _retry_delay(error, attempt)
                log.warning("run_retry", error=type(error).__name__, attempt=attempt)
                await repo.release_run(conn, run.id, RunStatus.QUEUED, delay=delay)
                await repo.add_event(
                    conn,
                    org_id,
                    run.id,
                    RunEventType.RUN_RETRY_SCHEDULED,
                    {"attempt": attempt, "delay_seconds": int(delay.total_seconds())},
                )
                return
            code = _error_code(error)
            log.error("run_failed", error=type(error).__name__, error_code=code)
            category = error.refusal_category if isinstance(error, AgentError) else None
            extra = {"refusal_category": category} if category else {}
            await self._fail(conn, org_id, run.id, code, extra)

    @staticmethod
    def _is_transient(error: BaseException) -> bool:
        # Unknown errors are retried too: the attempt limit stops a deterministic bug.
        # Data the database cannot store fails every time, and each retry would pay Claude again.
        return not isinstance(
            error,
            AgentError
            | ProviderRejectedError
            | BudgetExceededError
            | InvalidDataError
            | MissingApprovalError,
        )

    @staticmethod
    async def _fail(
        conn: Any, org_id: UUID, run_id: UUID, code: str, extra: Mapping[str, str] | None = None
    ) -> None:
        await repo.release_run(conn, run_id, RunStatus.FAILED, error_code=code)
        await repo.add_event(
            conn, org_id, run_id, RunEventType.RUN_FAILED, {"error_code": code, **(extra or {})}
        )

    def _meter(self, scope: WorkerScope, run_id: UUID) -> UsageMeter:
        async def check_budget() -> None:
            async with self._db.transaction(scope) as conn:
                used, allowed = await repo.tokens_used_this_month(conn, scope.organization_id)
            if used >= allowed:
                raise BudgetExceededError

        async def record(usage: LLMUsage) -> None:
            async with self._db.transaction(scope) as conn:
                await repo.record_usage(
                    conn,
                    org_id=scope.organization_id,
                    run_id=run_id,
                    agent=usage.agent,
                    model=usage.model,
                    prompt_ref=usage.prompt_ref,
                    stop_reason=usage.stop_reason,
                    input_tokens=usage.input_tokens,
                    output_tokens=usage.output_tokens,
                    cache_read_tokens=usage.cache_read_tokens,
                    cache_write_tokens=usage.cache_write_tokens,
                    duration_ms=usage.duration_ms,
                )

        return UsageMeter(check_budget=check_budget, record=record)


def _retry_delay(error: BaseException, attempt: int) -> timedelta:
    """Growing delays, or longer when Anthropic asks for it."""
    delay = float(min(15 * 2 ** (attempt - 1), 300))
    if isinstance(error, TransientLLMError) and error.retry_after:
        delay = max(delay, min(error.retry_after, _MAX_RETRY_DELAY_SECONDS))
    return timedelta(seconds=math.ceil(delay))


def _error_code(error: BaseException) -> str:
    """Stable codes for people and clients. Never the exception text."""
    match error:
        case AgentError():
            return error.code.value
        case BudgetExceededError():
            return "monthly_token_limit_reached"
        case ProviderRejectedError():
            return error.code.value
        case TransientLLMError():
            return "ai_provider_unavailable"
        case _:
            return "internal_error"
