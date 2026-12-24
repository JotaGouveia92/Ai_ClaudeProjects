"""Turns an approved brief and dossier into the plan of one page."""

from studio_schemas import Contract, CreativeBrief, ResearchDossier, TraceabilityKind, UXStrategy

from studio_agents.core import AgentSpec
from studio_agents.rules import PLACEHOLDER_PROBLEM, has_placeholder

_PURPOSES = {TraceabilityKind.BUSINESS_GOAL, TraceabilityKind.AUDIENCE_NEED}


class SiteStrategistInput(Contract):
    brief: CreativeBrief
    dossier: ResearchDossier
    previous_strategy: UXStrategy | None = None
    reviewer_feedback: str | None = None


def _traceable(given: SiteStrategistInput, out: UXStrategy) -> str | None:
    try:
        out.validate_against(given.dossier)
    except ValueError as exc:
        return f"{exc}."
    return None


def _section_count(_: SiteStrategistInput, out: UXStrategy) -> str | None:
    count = len(out.sections)
    return None if 3 <= count <= 12 else f"Plan 3 to 12 sections, not {count}."


def _unique_sections(_: SiteStrategistInput, out: UXStrategy) -> str | None:
    names = [section.name.casefold() for section in out.sections]
    return None if len(set(names)) == len(names) else "Every section needs a distinct name."


def _sections_have_a_job(_: SiteStrategistInput, out: UXStrategy) -> str | None:
    idle = [
        section.id
        for section in out.sections
        if not any(reference.kind in _PURPOSES for reference in section.traceability)
    ]
    if not idle:
        return None
    return f"Link each section to a business goal or audience need: {', '.join(idle)}."


def _brief_sections_accounted_for(given: SiteStrategistInput, out: UXStrategy) -> str | None:
    approved = {section.name for section in given.brief.sections}
    kept = {section.brief_section for section in out.sections if section.brief_section}
    removed = {section.brief_section for section in out.removed_sections}
    wrong = (approved ^ (kept | removed)) | (kept & removed)
    if not wrong:
        return None
    return (
        "Name every section of the approved brief once, exactly as written there: in "
        "brief_section when the page keeps it, or in removed_sections with a reason. "
        f"Check: {', '.join(sorted(wrong))}."
    )


def _no_placeholders(_: SiteStrategistInput, out: UXStrategy) -> str | None:
    texts = [text for item in out.items for text in (item.title, item.recommendation)]
    texts += [text for step in out.journey for text in (step.name, step.visitor_goal)]
    texts += [removed.reason for removed in out.removed_sections]
    for section in out.sections:
        texts += [section.name, section.purpose, section.key_message, *section.content_needed]
    texts += [link.label for link in out.navigation]
    for references in (part.traceability for part in out.sections):
        texts += [reference.rationale for reference in references]
    for references in (part.traceability for part in out.items):
        texts += [reference.rationale for reference in references]
    return PLACEHOLDER_PROBLEM if has_placeholder(texts) else None


SITE_STRATEGIST = AgentSpec(
    name="site_strategist",
    role="Plan the page's sections and visitor journey from the approved brief and research",
    input_model=SiteStrategistInput,
    output_model=UXStrategy,
    prompt_name="site_strategist",
    prompt_version=1,
    rules=(
        _traceable,
        _section_count,
        _unique_sections,
        _sections_have_a_job,
        _brief_sections_accounted_for,
        _no_placeholders,
    ),
)
