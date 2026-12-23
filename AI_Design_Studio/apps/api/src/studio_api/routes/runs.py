from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Query
from studio_schemas import Approval, ApprovalDecision, Run, RunCreate, RunEvent

from studio_api.dependencies import Runs

router = APIRouter(prefix="/v1/organizations/{org_id}", tags=["runs"])

IdempotencyKey = Annotated[str, Header(min_length=8, max_length=128, pattern=r"^[\w-]+$")]


@router.post("/projects/{project_id}/runs", status_code=202, operation_id="startRun")
async def start_run(
    project_id: UUID, body: RunCreate, service: Runs, idempotency_key: IdempotencyKey
) -> Run:
    return await service.start(project_id, body, idempotency_key)


@router.get("/projects/{project_id}/runs", operation_id="listRuns")
async def list_runs(project_id: UUID, service: Runs) -> list[Run]:
    return await service.list_for_project(project_id)


@router.get("/projects/{project_id}/approvals", operation_id="listPendingApprovals")
async def list_pending_approvals(project_id: UUID, service: Runs) -> list[Approval]:
    return await service.pending_approvals(project_id)


@router.get("/runs/{run_id}", operation_id="getRun")
async def get_run(run_id: UUID, service: Runs) -> Run:
    return await service.get(run_id)


@router.get("/runs/{run_id}/events", operation_id="listRunEvents")
async def list_run_events(
    run_id: UUID, service: Runs, after: Annotated[int, Query(ge=0)] = 0
) -> list[RunEvent]:
    return await service.events(run_id, after)


@router.get("/runs/{run_id}/approvals", operation_id="listApprovals")
async def list_approvals(run_id: UUID, service: Runs) -> list[Approval]:
    return await service.approvals(run_id)


@router.post("/approvals/{approval_id}/decision", operation_id="decideApproval")
async def decide_approval(approval_id: UUID, body: ApprovalDecision, service: Runs) -> Approval:
    return await service.decide(approval_id, body)
