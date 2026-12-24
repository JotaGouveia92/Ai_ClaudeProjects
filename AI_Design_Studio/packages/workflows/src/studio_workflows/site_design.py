"""Guided steps, one per specialist, with a person's approval after each.

Every stage is the same three steps: check that the work it builds on is approved, generate, and
wait for a person. State holds ids and counters only, as in the landing page workflow.
"""

from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import Any, NotRequired, TypedDict
from uuid import UUID

from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langgraph.types import interrupt
from studio_agents import (
    ART_DIRECTOR,
    BRIEF_ANALYST,
    COPYWRITER,
    RESEARCH_SYNTHESIZER,
    SITE_STRATEGIST,
    UI_DESIGNER,
    AgentSpec,
    ArtDirectorInput,
    BriefAnalystInput,
    CopywriterInput,
    ResearchSynthesizerInput,
    SiteStrategistInput,
    UIDesignerInput,
    execute,
)
from studio_schemas import (
    ArtifactKind,
    Contract,
    CreativeBrief,
    PageCopy,
    PageLayout,
    ResearchDossier,
    UXStrategy,
    VisualDirection,
)

from studio_workflows.services import (
    MAX_REVISIONS,
    Outcome,
    Resume,
    StageContent,
    WorkflowContext,
)

BRIEF = ArtifactKind.CREATIVE_BRIEF
DOSSIER = ArtifactKind.RESEARCH_DOSSIER
STRATEGY = ArtifactKind.UX_STRATEGY
COPY = ArtifactKind.PAGE_COPY
DIRECTION = ArtifactKind.VISUAL_DIRECTION
LAYOUT = ArtifactKind.PAGE_LAYOUT


class MissingApprovalError(Exception):
    """A stage was about to start from work nobody approved."""


class SiteDesignState(TypedDict):
    # Counts versions within the current stage, starting at 1.
    revision: int
    artifact_id: NotRequired[str]
    # Kind of deliverable to the id of the version approved in this run.
    approved: NotRequired[dict[str, str]]
    outcome: NotRequired[Outcome]


@dataclass(frozen=True, slots=True)
class _Request:
    """What one generation works from."""

    ctx: WorkflowContext
    approved: Mapping[ArtifactKind, UUID]
    previous: UUID | None
    feedback: str | None


@dataclass(frozen=True, slots=True)
class _Draft:
    content: StageContent
    model: str
    prompt_ref: str


async def _run[
    InT: Contract,
    OutT: (CreativeBrief, ResearchDossier, UXStrategy, PageCopy, VisualDirection, PageLayout),
](spec: AgentSpec[InT, OutT], given: InT, ctx: WorkflowContext) -> _Draft:
    result = await execute(spec, given, ctx.llm)
    return _Draft(result.output, result.model, spec.prompt.ref)


async def _write_brief(req: _Request) -> _Draft:
    load = req.ctx.services
    given = BriefAnalystInput(
        submission=req.ctx.submission,
        previous_brief=await load.load_brief(req.previous) if req.previous else None,
        reviewer_feedback=req.feedback,
    )
    return await _run(BRIEF_ANALYST, given, req.ctx)


async def _write_dossier(req: _Request) -> _Draft:
    load = req.ctx.services
    given = ResearchSynthesizerInput(
        language=req.ctx.submission.language,
        brief=await load.load_brief(req.approved[BRIEF]),
        materials=await load.load_materials(),
        previous_dossier=await load.load_dossier(req.previous) if req.previous else None,
        reviewer_feedback=req.feedback,
    )
    return await _run(RESEARCH_SYNTHESIZER, given, req.ctx)


async def _write_strategy(req: _Request) -> _Draft:
    load = req.ctx.services
    given = SiteStrategistInput(
        brief=await load.load_brief(req.approved[BRIEF]),
        dossier=await load.load_dossier(req.approved[DOSSIER]),
        previous_strategy=await load.load_strategy(req.previous) if req.previous else None,
        reviewer_feedback=req.feedback,
    )
    return await _run(SITE_STRATEGIST, given, req.ctx)


async def _write_copy(req: _Request) -> _Draft:
    load = req.ctx.services
    given = CopywriterInput(
        brief=await load.load_brief(req.approved[BRIEF]),
        dossier=await load.load_dossier(req.approved[DOSSIER]),
        strategy=await load.load_strategy(req.approved[STRATEGY]),
        previous_copy=await load.load_copy(req.previous) if req.previous else None,
        reviewer_feedback=req.feedback,
    )
    return await _run(COPYWRITER, given, req.ctx)


async def _write_direction(req: _Request) -> _Draft:
    load = req.ctx.services
    given = ArtDirectorInput(
        language=req.ctx.submission.language,
        brief=await load.load_brief(req.approved[BRIEF]),
        dossier=await load.load_dossier(req.approved[DOSSIER]),
        strategy=await load.load_strategy(req.approved[STRATEGY]),
        page_copy=await load.load_copy(req.approved[COPY]),
        intensity=req.ctx.submission.intensity,
        previous_direction=await load.load_direction(req.previous) if req.previous else None,
        reviewer_feedback=req.feedback,
    )
    return await _run(ART_DIRECTOR, given, req.ctx)


async def _write_layout(req: _Request) -> _Draft:
    load = req.ctx.services
    given = UIDesignerInput(
        brief=await load.load_brief(req.approved[BRIEF]),
        dossier=await load.load_dossier(req.approved[DOSSIER]),
        strategy=await load.load_strategy(req.approved[STRATEGY]),
        page_copy=await load.load_copy(req.approved[COPY]),
        direction=await load.load_direction(req.approved[DIRECTION]),
        previous_layout=await load.load_layout(req.previous) if req.previous else None,
        reviewer_feedback=req.feedback,
    )
    return await _run(UI_DESIGNER, given, req.ctx)


@dataclass(frozen=True, slots=True)
class _Stage:
    name: str
    kind: ArtifactKind
    needs: tuple[ArtifactKind, ...]
    write: Callable[[_Request], Awaitable[_Draft]]


# The order of the studio's team. A later specialist is one more line here.
_STAGES = (
    _Stage("brief", BRIEF, (), _write_brief),
    _Stage("research", DOSSIER, (BRIEF,), _write_dossier),
    _Stage("strategy", STRATEGY, (BRIEF, DOSSIER), _write_strategy),
    _Stage("copy", COPY, (BRIEF, DOSSIER, STRATEGY), _write_copy),
    _Stage("direction", DIRECTION, (BRIEF, DOSSIER, STRATEGY, COPY), _write_direction),
    _Stage("layout", LAYOUT, (BRIEF, DOSSIER, STRATEGY, COPY, DIRECTION), _write_layout),
)


def _approved(stage: _Stage, state: SiteDesignState) -> dict[ArtifactKind, UUID]:
    ids = state.get("approved", {})
    return {kind: UUID(ids[kind]) for kind in stage.needs if kind in ids}


def _check(stage: _Stage) -> Any:
    async def check(state: SiteDesignState, runtime: Runtime[WorkflowContext]) -> dict[str, Any]:
        approved = _approved(stage, state)
        for kind in stage.needs:
            if kind not in approved or not await runtime.context.services.is_approved(
                approved[kind]
            ):
                raise MissingApprovalError(f"{stage.name} needs an approved {kind}")
        return {"revision": 1}

    return check


def _generate(stage: _Stage) -> Any:
    async def generate(state: SiteDesignState, runtime: Runtime[WorkflowContext]) -> dict[str, Any]:
        ctx = runtime.context
        step_key = f"{stage.name}:{state['revision']}"
        # A worker can die after saving but before the checkpoint. Do not do the work twice.
        artifact_id = await ctx.services.find_artifact(step_key)
        if artifact_id is None:
            # At revision 1, `artifact_id` still names the stage before.
            previous = UUID(state["artifact_id"]) if state["revision"] > 1 else None
            approved = _approved(stage, state)
            draft = await stage.write(
                _Request(
                    ctx=ctx,
                    approved=approved,
                    previous=previous,
                    feedback=await ctx.services.load_feedback(previous) if previous else None,
                )
            )
            artifact_id = await ctx.services.submit_for_approval(
                kind=stage.kind,
                step_key=step_key,
                content=draft.content,
                model=draft.model,
                prompt_ref=draft.prompt_ref,
                sources=list(approved.values()),
            )
        return {"artifact_id": str(artifact_id)}

    return generate


def _await_decision(stage: _Stage, *, last: bool) -> Any:
    async def await_decision(state: SiteDesignState) -> dict[str, Any]:
        """Pauses here, with state persisted, until a person decides."""
        resume: Resume = interrupt({"artifact_id": state.get("artifact_id")})
        if resume["decision"] == "approved":
            approved = state.get("approved", {}) | {stage.kind.value: state["artifact_id"]}
            return {"approved": approved, **({"outcome": "approved"} if last else {})}
        if state["revision"] >= MAX_REVISIONS:
            return {"outcome": "revisions_exhausted"}
        return {"revision": state["revision"] + 1}

    return await_decision


def _after_decision(stage: _Stage, following: str) -> Callable[[SiteDesignState], str]:
    def route(state: SiteDesignState) -> str:
        if state.get("outcome"):
            return END
        return following if stage.kind in state.get("approved", {}) else f"{stage.name}_generate"

    return route


def build_site_design_graph() -> StateGraph[SiteDesignState, WorkflowContext]:
    graph = StateGraph(SiteDesignState, context_schema=WorkflowContext)
    graph.add_edge(START, f"{_STAGES[0].name}_check")
    for index, stage in enumerate(_STAGES):
        last = index == len(_STAGES) - 1
        following = END if last else f"{_STAGES[index + 1].name}_check"
        check, generate, decision = (
            f"{stage.name}_{step}" for step in ("check", "generate", "decision")
        )
        graph.add_node(check, _check(stage))
        graph.add_node(generate, _generate(stage))
        graph.add_node(decision, _await_decision(stage, last=last))
        graph.add_edge(check, generate)
        graph.add_edge(generate, decision)
        graph.add_conditional_edges(
            decision, _after_decision(stage, following), list({generate, following, END})
        )
    return graph
