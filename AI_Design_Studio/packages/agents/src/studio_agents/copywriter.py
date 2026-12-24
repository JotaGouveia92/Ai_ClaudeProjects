"""Writes the page's words from the approved plan, without adding facts to it."""

import re
from collections.abc import Iterator
from typing import Any

from studio_schemas import Contract, CreativeBrief, PageCopy, ResearchDossier, UXStrategy

from studio_agents.core import AgentSpec
from studio_agents.rules import PLACEHOLDER_PROBLEM, has_placeholder, numbers, same_words

# Long enough to be a testimonial or a claim, not a word set in quotation marks.
_QUOTE = re.compile(r"[“\"«]([^“”\"«»]{12,})[”\"»]")


class CopywriterInput(Contract):
    brief: CreativeBrief
    dossier: ResearchDossier
    strategy: UXStrategy
    previous_copy: PageCopy | None = None
    reviewer_feedback: str | None = None


def _texts(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _texts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _texts(item)


def _approved_texts(given: CopywriterInput) -> list[str]:
    evidence = [
        text for item in given.dossier.evidence for text in (item.claim, item.excerpt or "")
    ]
    dossier = given.dossier.model_dump(mode="json", exclude={"evidence"})
    # Evidence is read apart from its dates and ids, whose digits support no claim.
    return [
        *evidence,
        *_texts(dossier),
        *_texts(given.brief.model_dump(mode="json")),
        *(text for s in given.strategy.sections for text in (s.purpose, s.key_message)),
    ]


def _visitor_texts(out: PageCopy) -> Iterator[tuple[str, str]]:
    """Every text a visitor can see, with where it is."""
    yield "page_title", out.page_title
    yield "page_description", out.page_description
    for section in out.sections:
        yield section.section_id, section.headline
        yield section.section_id, section.body
        yield section.section_id, section.button or ""
        for item in section.items:
            yield section.section_id, item.title
            yield section.section_id, item.text


def _same_language(given: CopywriterInput, out: PageCopy) -> str | None:
    if out.language == given.dossier.language:
        return None
    return f"Set language to {given.dossier.language} and write every text in it."


def _follows_the_plan(given: CopywriterInput, out: PageCopy) -> str | None:
    planned = [section.id for section in given.strategy.sections]
    if [section.section_id for section in out.sections] == planned:
        return None
    return f"Write exactly these sections, in this order: {', '.join(planned)}."


def _approved_button_used(given: CopywriterInput, out: PageCopy) -> str | None:
    wanted = given.brief.primary_call_to_action
    if any(section.button == wanted for section in out.sections):
        return None
    return f"Use the approved call to action, word for word, as a button: {wanted}"


def _numbers_are_approved(given: CopywriterInput, out: PageCopy) -> str | None:
    known = numbers(*_approved_texts(given))
    wrong = {where for where, text in _visitor_texts(out) if not numbers(text) <= known}
    if not wrong:
        return None
    return (
        "Use only numbers that appear in the approved work, and ask for others in missing_facts. "
        f"Fix: {', '.join(sorted(wrong))}."
    )


def _quotes_are_real(given: CopywriterInput, out: PageCopy) -> str | None:
    known = same_words(" ".join(_approved_texts(given))).casefold()
    wrong = {
        where
        for where, text in _visitor_texts(out)
        for quote in _QUOTE.findall(text)
        if same_words(quote).casefold() not in known
    }
    if not wrong:
        return None
    return (
        "Quote only words that appear in the evidence, never an invented review. "
        f"Fix: {', '.join(sorted(wrong))}."
    )


def _no_placeholders(_: CopywriterInput, out: PageCopy) -> str | None:
    texts = [text for _, text in _visitor_texts(out)] + out.open_questions
    texts += [fact for section in out.sections for fact in section.missing_facts]
    return PLACEHOLDER_PROBLEM if has_placeholder(texts) else None


COPYWRITER = AgentSpec(
    name="copywriter",
    role="Write every section of the approved page plan, using only facts the client supplied",
    input_model=CopywriterInput,
    output_model=PageCopy,
    prompt_name="copywriter",
    prompt_version=1,
    rules=(
        _same_language,
        _follows_the_plan,
        _approved_button_used,
        _numbers_are_approved,
        _quotes_are_real,
        _no_placeholders,
    ),
)
