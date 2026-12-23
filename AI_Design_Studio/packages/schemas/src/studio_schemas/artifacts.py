"""Agent deliverables. Each one is stored as an immutable, numbered version."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import Field

from studio_schemas.base import Contract, MediumText, ShortText


class ProjectBrief(Contract):
    """What the client tells us. Treated as untrusted text everywhere downstream."""

    business_name: ShortText
    description: str = Field(min_length=20, max_length=8_000)
    goal: MediumText
    audience: str = Field(default="", max_length=600)
    language: str = Field(default="en", pattern=r"^[a-z]{2}(-[A-Z]{2})?$")


class AudienceSegment(Contract):
    name: ShortText
    needs: list[MediumText] = Field(min_length=1, max_length=6)


class PageSection(Contract):
    name: ShortText
    purpose: MediumText


class CreativeBrief(Contract):
    """Output of the brief analyst, and input to every later design stage."""

    summary: str = Field(min_length=1, max_length=1_200)
    audience: list[AudienceSegment] = Field(min_length=1, max_length=4)
    goals: list[MediumText] = Field(min_length=1, max_length=5)
    primary_call_to_action: ShortText
    tone: list[ShortText] = Field(min_length=1, max_length=5)
    sections: list[PageSection] = Field(min_length=1, max_length=14)
    assumptions: list[MediumText] = Field(max_length=10)
    open_questions: list[MediumText] = Field(max_length=10)


class ArtifactKind(StrEnum):
    CREATIVE_BRIEF = "creative_brief"


class ArtifactStatus(StrEnum):
    DRAFT = "draft"
    APPROVED = "approved"
    REJECTED = "rejected"


class Artifact(Contract):
    id: UUID
    project_id: UUID
    run_id: UUID
    kind: ArtifactKind
    version: int = Field(ge=1)
    status: ArtifactStatus
    # One contract today. Becomes a union discriminated by kind when more agents land.
    content: CreativeBrief
    model: str
    prompt_ref: str
    created_at: datetime


class ArtifactRestore(Contract):
    reason: str = Field(min_length=1, max_length=2_000)


class RecoveryMethod(StrEnum):
    RESTORED_VERSION = "restored_version"
    REINSTATED_FROM_BACKUP = "reinstated_from_backup"


class ArtifactRecovery(Contract):
    """Audit record. `performed_by` is empty only when an operator used a backup."""

    id: UUID
    project_id: UUID
    method: RecoveryMethod
    source_artifact_id: UUID | None
    artifact_id: UUID
    reason: str
    performed_by: UUID | None
    performed_at: datetime
