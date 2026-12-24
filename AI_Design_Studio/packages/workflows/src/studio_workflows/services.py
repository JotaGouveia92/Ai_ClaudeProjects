"""What every workflow needs from the platform, and what a paused one receives back."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal, Protocol, TypedDict
from uuid import UUID

from studio_agents import StructuredLLM
from studio_schemas import (
    ArtifactKind,
    CreativeBrief,
    PageCopy,
    PageLayout,
    ProjectBrief,
    ResearchDossier,
    SuppliedMaterial,
    UXStrategy,
    VisualDirection,
)

MAX_REVISIONS = 3

type Outcome = Literal["approved", "revisions_exhausted"]
type StageContent = (
    CreativeBrief | ResearchDossier | UXStrategy | PageCopy | VisualDirection | PageLayout
)


class Resume(TypedDict):
    """Value the runner passes in after a person decides.

    LangGraph stores it, so it never carries the comment. The next step loads that itself.
    """

    decision: Literal["approved", "rejected"]


class WorkflowServices(Protocol):
    """Persistence as the workflow sees it, already bound to one run and one tenant."""

    async def find_artifact(self, step_key: str) -> UUID | None: ...

    async def is_approved(self, artifact_id: UUID) -> bool: ...

    async def load_brief(self, artifact_id: UUID) -> CreativeBrief: ...

    async def load_dossier(self, artifact_id: UUID) -> ResearchDossier: ...

    async def load_strategy(self, artifact_id: UUID) -> UXStrategy: ...

    async def load_copy(self, artifact_id: UUID) -> PageCopy: ...

    async def load_direction(self, artifact_id: UUID) -> VisualDirection: ...

    async def load_layout(self, artifact_id: UUID) -> PageLayout: ...

    async def load_materials(self) -> list[SuppliedMaterial]:
        """Everything people pasted into the project so far."""
        ...

    async def load_feedback(self, artifact_id: UUID) -> str | None:
        """The comment a person left when they decided on this artifact."""
        ...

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
        """`sources` are the approved versions it was made from."""
        ...


@dataclass(frozen=True, slots=True)
class WorkflowContext:
    submission: ProjectBrief
    services: WorkflowServices
    llm: StructuredLLM
