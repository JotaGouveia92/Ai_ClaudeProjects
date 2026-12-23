"""Turns a client's submission into a creative brief. The reference for every later agent."""

import re

from studio_schemas import Contract, CreativeBrief, ProjectBrief

from studio_agents.core import AgentSpec


class BriefAnalystInput(Contract):
    submission: ProjectBrief
    previous_brief: CreativeBrief | None = None
    reviewer_feedback: str | None = None


_PLACEHOLDER = re.compile(r"lorem ipsum|\bTBD\b|\bTODO\b|\[[^\]]*\]|<[^>]+>", re.IGNORECASE)


def _section_count(_: BriefAnalystInput, out: CreativeBrief) -> str | None:
    count = len(out.sections)
    return None if 3 <= count <= 12 else f"List 3 to 12 sections, not {count}."


def _unique_sections(_: BriefAnalystInput, out: CreativeBrief) -> str | None:
    names = [s.name.casefold() for s in out.sections]
    return None if len(set(names)) == len(names) else "Every section needs a distinct name."


def _button_sized_cta(_: BriefAnalystInput, out: CreativeBrief) -> str | None:
    if len(out.primary_call_to_action) <= 40:
        return None
    return "Shorten primary_call_to_action to fit on a button (40 characters or fewer)."


def _no_placeholders(_: BriefAnalystInput, out: CreativeBrief) -> str | None:
    texts = [out.summary, out.primary_call_to_action, *out.goals, *out.tone]
    texts += [t for s in out.sections for t in (s.name, s.purpose)]
    texts += [t for a in out.audience for t in (a.name, *a.needs)]
    if any(_PLACEHOLDER.search(t) for t in texts):
        return "Replace placeholder text and markup with real content."
    return None


BRIEF_ANALYST = AgentSpec(
    name="brief_analyst",
    role="Turn a client submission into a creative brief the studio can design from",
    input_model=BriefAnalystInput,
    output_model=CreativeBrief,
    prompt_name="brief_analyst",
    prompt_version=1,
    rules=(_section_count, _unique_sections, _button_sized_cta, _no_placeholders),
)
