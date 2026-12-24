"""Agent deliverables. Each one is stored as an immutable, numbered version."""

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import Field, TypeAdapter, computed_field

from studio_schemas.base import Contract, MediumText, ShortText
from studio_schemas.copy import PageCopy
from studio_schemas.direction import Intensity, VisualDirection
from studio_schemas.layout import PageLayout
from studio_schemas.research import ResearchDossier, UXStrategy

SIMULATED_MODEL = "local-deterministic"
"""Stored with every output of the local provider, so nobody mistakes it for a real model's."""


class ProjectBrief(Contract):
    """What the client tells us. Treated as untrusted text everywhere downstream."""

    business_name: ShortText
    description: str = Field(min_length=20, max_length=8_000)
    goal: MediumText
    audience: str = Field(default="", max_length=600)
    language: str = Field(default="en", pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    deadline: str = Field(default="", max_length=120)
    out_of_scope: str = Field(default="", max_length=600)
    # Left out, the art director proposes one.
    intensity: Intensity | None = None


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
    """In the order the studio works. Each stage builds on the approved ones before it."""

    CREATIVE_BRIEF = "creative_brief"
    RESEARCH_DOSSIER = "research_dossier"
    UX_STRATEGY = "ux_strategy"
    PAGE_COPY = "page_copy"
    VISUAL_DIRECTION = "visual_direction"
    PAGE_LAYOUT = "page_layout"


class ArtifactStatus(StrEnum):
    DRAFT = "draft"
    APPROVED = "approved"
    REJECTED = "rejected"


class ArtifactSource(Contract):
    """An approved version that a deliverable was made from."""

    artifact_id: UUID
    kind: ArtifactKind
    version: int = Field(ge=1)


class _ArtifactRecord(Contract):
    id: UUID
    project_id: UUID
    run_id: UUID
    version: int = Field(ge=1)
    status: ArtifactStatus
    model: str
    prompt_ref: str
    created_at: datetime
    sources: list[ArtifactSource]
    # A source has a newer approved version. The deliverable stays as it was approved.
    outdated: bool

    @computed_field  # type: ignore[prop-decorator]
    @property
    def simulated(self) -> bool:
        """Written by the free local provider, not by a real model."""
        return self.model == SIMULATED_MODEL


class BriefArtifact(_ArtifactRecord):
    kind: Literal[ArtifactKind.CREATIVE_BRIEF]
    content: CreativeBrief


class DossierArtifact(_ArtifactRecord):
    kind: Literal[ArtifactKind.RESEARCH_DOSSIER]
    content: ResearchDossier


class StrategyArtifact(_ArtifactRecord):
    kind: Literal[ArtifactKind.UX_STRATEGY]
    content: UXStrategy


class CopyArtifact(_ArtifactRecord):
    kind: Literal[ArtifactKind.PAGE_COPY]
    content: PageCopy


class DirectionArtifact(_ArtifactRecord):
    kind: Literal[ArtifactKind.VISUAL_DIRECTION]
    content: VisualDirection


class LayoutArtifact(_ArtifactRecord):
    kind: Literal[ArtifactKind.PAGE_LAYOUT]
    content: PageLayout


type Artifact = Annotated[
    BriefArtifact
    | DossierArtifact
    | StrategyArtifact
    | CopyArtifact
    | DirectionArtifact
    | LayoutArtifact,
    Field(discriminator="kind"),
]
_artifact: TypeAdapter[Artifact] = TypeAdapter(Artifact)


def parse_artifact(row: Any) -> Artifact:
    return _artifact.validate_python(row)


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
