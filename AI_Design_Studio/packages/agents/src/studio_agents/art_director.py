"""Sets a project's look as values for the design system's token names."""

from pydantic import Field
from studio_schemas import (
    DESIGN_LIBRARY,
    Contract,
    CreativeBrief,
    DesignLibrary,
    Intensity,
    PageCopy,
    ResearchDossier,
    UXStrategy,
    VisualDirection,
)

from studio_agents.core import AgentSpec
from studio_agents.rules import PLACEHOLDER_PROBLEM, has_placeholder


class ArtDirectorInput(Contract):
    language: str = Field(pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    brief: CreativeBrief
    dossier: ResearchDossier
    strategy: UXStrategy
    page_copy: PageCopy
    # What the client asked for, if they did.
    intensity: Intensity | None = None
    library: DesignLibrary = DESIGN_LIBRARY
    previous_direction: VisualDirection | None = None
    reviewer_feedback: str | None = None


def _readable(_: ArtDirectorInput, out: VisualDirection) -> str | None:
    problems = out.tokens.contrast_problems()
    return f"Raise the contrast. {'; '.join(problems)}." if problems else None


def _themes_differ(_: ArtDirectorInput, out: VisualDirection) -> str | None:
    if out.tokens.light.background != out.tokens.dark.background:
        return None
    return "Design a light and a dark theme: they cannot share one background."


def _asked_intensity(given: ArtDirectorInput, out: VisualDirection) -> str | None:
    if given.intensity in (None, out.tokens.intensity):
        return None
    return f"The client asked for a {given.intensity} page. Set tokens.intensity to it."


def _known_start(given: ArtDirectorInput, out: VisualDirection) -> str | None:
    known = [point.id for point in given.library.starting_points]
    if out.starting_point is None or out.starting_point in known:
        return None
    return f"Name in starting_point one of the library's own, or none: {', '.join(known)}."


def _traceable(given: ArtDirectorInput, out: VisualDirection) -> str | None:
    known = given.dossier.reference_targets()
    wrong = [
        f"{reference.kind.value} {reference.target_id}"
        for principle in out.principles
        for reference in principle.traceability
        if reference.target_id not in known[reference.kind]
    ]
    if not wrong:
        return None
    return f"Link principles only to what the dossier contains. Unknown: {', '.join(wrong)}."


def _no_placeholders(_: ArtDirectorInput, out: VisualDirection) -> str | None:
    texts = [out.concept, out.spacing, *out.mood, *out.imagery, *out.avoid, *out.open_questions]
    for principle in out.principles:
        texts += [principle.title, principle.rule]
        texts += [reference.rationale for reference in principle.traceability]
    return PLACEHOLDER_PROBLEM if has_placeholder(texts) else None


ART_DIRECTOR = AgentSpec(
    name="art_director",
    role="Set the page's visual concept and its token values, readable in light and dark",
    input_model=ArtDirectorInput,
    output_model=VisualDirection,
    prompt_name="art_director",
    prompt_version=3,
    rules=(_readable, _themes_differ, _asked_intensity, _known_start, _traceable, _no_placeholders),
)
