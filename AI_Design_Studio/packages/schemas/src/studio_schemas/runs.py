from datetime import datetime
from enum import StrEnum
from typing import Literal, Self
from uuid import UUID

from pydantic import Field, model_validator

from studio_schemas.artifacts import ProjectBrief
from studio_schemas.base import Contract


class WorkflowName(StrEnum):
    # The brief alone. Kept so that runs started before the guided steps can finish.
    LANDING_PAGE = "landing_page"
    # One stage per specialist, from brief to visual direction, with a person's approval after each.
    SITE_DESIGN = "site_design"


class RunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    AWAITING_APPROVAL = "awaiting_approval"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class RunCreate(Contract):
    workflow: WorkflowName = WorkflowName.LANDING_PAGE
    brief: ProjectBrief


class Run(Contract):
    id: UUID
    project_id: UUID
    workflow: WorkflowName
    status: RunStatus
    error_code: str | None
    created_at: datetime
    updated_at: datetime


class RunEventType(StrEnum):
    RUN_QUEUED = "run.queued"
    RUN_STARTED = "run.started"
    RUN_SUCCEEDED = "run.succeeded"
    RUN_FAILED = "run.failed"
    RUN_RETRY_SCHEDULED = "run.retry_scheduled"
    ARTIFACT_CREATED = "artifact.created"
    ARTIFACT_RESTORED = "artifact.restored"
    APPROVAL_REQUESTED = "approval.requested"
    APPROVAL_DECIDED = "approval.decided"


class RunEvent(Contract):
    id: int
    run_id: UUID
    type: RunEventType
    detail: dict[str, str | int | None]
    created_at: datetime


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Approval(Contract):
    id: UUID
    run_id: UUID
    artifact_id: UUID
    status: ApprovalStatus
    comment: str | None
    decided_by: UUID | None
    decided_at: datetime | None
    created_at: datetime

    @model_validator(mode="after")
    def _decision_is_complete(self) -> Self:
        """The database enforces the same rule, so this only fails if something bypassed it."""
        if self.status is ApprovalStatus.PENDING:
            if (self.comment, self.decided_by, self.decided_at) != (None, None, None):
                raise ValueError("A pending approval cannot carry a decision")
        elif self.decided_by is None or self.decided_at is None:
            raise ValueError("A decision needs a responsible user and a time")
        elif self.status is ApprovalStatus.REJECTED and not self.comment:
            raise ValueError("A rejection needs a reason")
        return self


class ApprovalDecision(Contract):
    decision: Literal["approved", "rejected"]
    comment: str = Field(default="", max_length=2_000)

    @model_validator(mode="after")
    def _rejection_needs_a_reason(self) -> Self:
        if self.decision == "rejected" and not self.comment:
            raise ValueError("A rejection needs a comment, because the agent revises from it")
        return self
