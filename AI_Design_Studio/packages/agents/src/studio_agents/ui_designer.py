"""Arranges the approved words into a page, using only sections of the design system template."""

from pydantic import Field
from studio_schemas import (
    SECTION_CATALOG,
    Adjustment,
    Contract,
    CreativeBrief,
    Intensity,
    PageCopy,
    PageLayout,
    ResearchDossier,
    SectionOption,
    UXStrategy,
    VisualDirection,
)

from studio_agents.core import AgentSpec
from studio_agents.rules import PLACEHOLDER_PROBLEM, has_placeholder, same_words

_OPTIONS = {option.block: option for option in SECTION_CATALOG}
_QUOTE_MARKS = ' “”"«»'


class UIDesignerInput(Contract):
    brief: CreativeBrief
    dossier: ResearchDossier
    strategy: UXStrategy
    page_copy: PageCopy
    direction: VisualDirection
    blocks: list[SectionOption] = Field(default=list(SECTION_CATALOG), min_length=1)
    previous_layout: PageLayout | None = None
    reviewer_feedback: str | None = None


def _follows_the_copy(given: UIDesignerInput, out: PageLayout) -> str | None:
    planned = [section.section_id for section in given.page_copy.sections]
    if [section.section_id for section in out.sections] == planned:
        return None
    return f"Place exactly these sections, in this order: {', '.join(planned)}."


def _shows_every_word(given: UIDesignerInput, out: PageLayout) -> str | None:
    """A block without a list would drop approved items, and one with a list would look empty."""
    items = {section.section_id: section.items for section in given.page_copy.sections}
    problems = []
    for section in out.sections:
        has_items = bool(items.get(section.section_id))
        if has_items is not _OPTIONS[section.block].items:
            needed = "has items, so it needs" if has_items else "has no items, so it cannot use"
            problems.append(f"{section.section_id} {needed} a block with a list")
    return f"Choose blocks that fit the approved copy: {'; '.join(problems)}." if problems else None


def _right_pictures(given: UIDesignerInput, out: PageLayout) -> str | None:
    items = {section.section_id: section.items for section in given.page_copy.sections}
    problems = []
    for section in out.sections:
        option, count = _OPTIONS[section.block], len(section.pictures)
        low, high = option.min_pictures, option.max_pictures
        if option.items and high:
            low = high = min(len(items.get(section.section_id, [])), high)
        if not low <= count <= high:
            wanted = str(low) if low == high else f"{low} to {high}"
            problems.append(f"{section.section_id} needs {wanted}, not {count}")
    return f"Correct the number of pictures: {'; '.join(problems)}." if problems else None


def _possible_adjustments(_: UIDesignerInput, out: PageLayout) -> str | None:
    problems = [
        f"{section.section_id} cannot set {name.value}"
        for section in out.sections
        for name in Adjustment
        if getattr(section, name.value) is not None
        and name not in _OPTIONS[section.block].adjustments
    ]
    return f"Leave out what the block does not have: {'; '.join(problems)}." if problems else None


def _fits_the_direction(given: UIDesignerInput, out: PageLayout) -> str | None:
    tokens = given.direction.tokens
    problems = []
    if tokens.intensity is Intensity.CALM:
        problems += [
            f"{section.section_id} uses a block for bold pages only"
            for section in out.sections
            if _OPTIONS[section.block].bold
        ]
    if tokens.motif is None and any(section.band for section in out.sections):
        problems.append("the direction has no drawing, so no section can have a band")
    return f"Follow the approved direction: {'; '.join(problems)}." if problems else None


def _one_opening(given: UIDesignerInput, out: PageLayout) -> str | None:
    if any(section.block.section == "hero" for section in out.sections[1:]):
        return "Use a hero block only for the first section."
    # No hero shows a list, so an opening with one takes another block.
    if out.sections[0].block.section == "hero" or given.page_copy.sections[0].items:
        return None
    return "Use a hero block for the first section."


def _testimonials_are_real(given: UIDesignerInput, out: PageLayout) -> str | None:
    said = same_words(
        " ".join(f"{item.claim} {item.excerpt or ''}" for item in given.dossier.evidence)
    ).casefold()
    items = {section.section_id: section.items for section in given.page_copy.sections}
    wrong = [
        section.section_id
        for section in out.sections
        if section.block.section == "proof"
        and any(
            same_words(item.text).strip(_QUOTE_MARKS).casefold() not in said
            for item in items.get(section.section_id, [])
        )
    ]
    if not wrong:
        return None
    return f"Proof blocks are only for words found in the evidence. Change: {', '.join(wrong)}."


def _facts_are_figures(given: UIDesignerInput, out: PageLayout) -> str | None:
    items = {section.section_id: section.items for section in given.page_copy.sections}
    wrong = [
        section.section_id
        for section in out.sections
        if section.block.section == "facts"
        and any(
            not any(letter.isdigit() for letter in item.title)
            for item in items.get(section.section_id, [])
        )
    ]
    if not wrong:
        return None
    return f"Facts blocks need a figure in every item's title. Change: {', '.join(wrong)}."


def _real_name(given: UIDesignerInput, out: PageLayout) -> str | None:
    copy = given.page_copy
    texts = [given.brief.summary, given.dossier.project_context, copy.page_title]
    texts += [copy.page_description]
    texts += [text for section in copy.sections for text in (section.headline, section.body)]
    if same_words(out.brand).casefold() in same_words(" ".join(texts)).casefold():
        return None
    return "Write in brand the business's name exactly as the approved work has it."


def _no_placeholders(_: UIDesignerInput, out: PageLayout) -> str | None:
    texts = [out.concept, *out.open_questions]
    for section in out.sections:
        texts += [section.reason, *section.pictures]
    return PLACEHOLDER_PROBLEM if has_placeholder(texts) else None


UI_DESIGNER = AgentSpec(
    name="ui_designer",
    role="Arrange the approved words into a page, using only sections of the template",
    input_model=UIDesignerInput,
    output_model=PageLayout,
    prompt_name="ui_designer",
    prompt_version=2,
    rules=(
        _follows_the_copy,
        _shows_every_word,
        _right_pictures,
        _possible_adjustments,
        _fits_the_direction,
        _one_opening,
        _testimonials_are_real,
        _facts_are_figures,
        _real_name,
        _no_placeholders,
    ),
)
