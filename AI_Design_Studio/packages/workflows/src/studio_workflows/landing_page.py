"""Landing page workflow, first stage: brief -> human approval.

State holds ids and counters only. Client content stays in tenant tables protected by row level
security, and is loaded through `WorkflowServices` when a step needs it.
"""

from dataclasses import dataclass
from typing import Any, Literal, NotRequired, Protocol, TypedDict
from uuid import UUID

from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langgraph.types import interrupt
from studio_agents import BRIEF_ANALYST, BriefAnalystInput, StructuredLLM, execute
from studio_schemas import ArtifactKind, CreativeBrief, ProjectBrief

MAX_REVISIONS = 3

type Outcome = Literal["approved", "revisions_exhausted"]


class LandingPageState(TypedDict):
    revision: int
    artifact_id: NotRequired[str]
    outcome: NotRequired[Outcome]


class Resume(TypedDict):
    """Value the runner passes in after a person decides.

    LangGraph stores it, so it never carries the comment. The next step loads that itself.
    """

    decision: Literal["approved", "rejected"]


class WorkflowServices(Protocol):
    """Persistence as the workflow sees it, already bound to one run and one tenant."""

    async def find_artifact(self, step_key: str) -> UUID | None: ...

    async def load_brief(self, artifact_id: UUID) -> CreativeBrief: ...

    async def load_feedback(self, artifact_id: UUID) -> str | None:
        """The comment a person left when they decided on this artifact."""
        ...

    async def submit_for_approval(
        self,
        *,
        kind: ArtifactKind,
        step_key: str,
        content: CreativeBrief,
        model: str,
        prompt_ref: str,
    ) -> UUID: ...


@dataclass(frozen=True, slots=True)
class WorkflowContext:
    submission: ProjectBrief
    services: WorkflowServices
    llm: StructuredLLM


async def analyze_brief(
    state: LandingPageState, runtime: Runtime[WorkflowContext]
) -> dict[str, Any]:
    ctx = runtime.context
    step_key = f"brief:{state['revision']}"
    # A worker can die after saving but before the checkpoint. Do not pay for the call twice.
    artifact_id = await ctx.services.find_artifact(step_key)
    if artifact_id is None:
        previous = UUID(state["artifact_id"]) if "artifact_id" in state else None
        result = await execute(
            BRIEF_ANALYST,
            BriefAnalystInput(
                submission=ctx.submission,
                previous_brief=await ctx.services.load_brief(previous) if previous else None,
                reviewer_feedback=await ctx.services.load_feedback(previous) if previous else None,
            ),
            ctx.llm,
        )
        artifact_id = await ctx.services.submit_for_approval(
            kind=ArtifactKind.CREATIVE_BRIEF,
            step_key=step_key,
            content=result.output,
            model=result.model,
            prompt_ref=BRIEF_ANALYST.prompt.ref,
        )
    return {"artifact_id": str(artifact_id)}


async def approve_brief(state: LandingPageState) -> dict[str, Any]:
    """Pauses here, with state persisted, until a person decides."""
    resume: Resume = interrupt({"artifact_id": state.get("artifact_id")})
    if resume["decision"] == "approved":
        return {"outcome": "approved"}
    if state["revision"] >= MAX_REVISIONS:
        return {"outcome": "revisions_exhausted"}
    return {"revision": state["revision"] + 1}


def _after_approval(state: LandingPageState) -> str:
    return END if state.get("outcome") else "analyze_brief"


def build_landing_page_graph() -> StateGraph[LandingPageState, WorkflowContext]:
    graph = StateGraph(LandingPageState, context_schema=WorkflowContext)
    graph.add_node("analyze_brief", analyze_brief)
    graph.add_node("approve_brief", approve_brief)
    graph.add_edge(START, "analyze_brief")
    graph.add_edge("analyze_brief", "approve_brief")
    graph.add_conditional_edges("approve_brief", _after_approval, ["analyze_brief", END])
    return graph
