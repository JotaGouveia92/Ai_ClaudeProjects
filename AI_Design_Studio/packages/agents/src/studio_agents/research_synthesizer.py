"""Organizes what the client supplied into a dossier. It never looks anything up."""

from pydantic import Field, model_validator
from studio_schemas import Contract, CreativeBrief, ResearchDossier, SuppliedMaterial

from studio_agents.core import AgentSpec
from studio_agents.rules import PLACEHOLDER_PROBLEM, has_placeholder, numbers, same_words


class ResearchSynthesizerInput(Contract):
    language: str = Field(pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    brief: CreativeBrief
    materials: list[SuppliedMaterial] = Field(default_factory=list, max_length=20)
    previous_dossier: ResearchDossier | None = None
    reviewer_feedback: str | None = None

    @model_validator(mode="after")
    def _distinct_materials(self) -> "ResearchSynthesizerInput":
        ids = [material.id for material in self.materials]
        if len(ids) != len(set(ids)):
            raise ValueError("Material IDs must be unique")
        return self


def _same_language(given: ResearchSynthesizerInput, out: ResearchDossier) -> str | None:
    if out.language == given.language:
        return None
    return f"Set language to {given.language} and write every text in it."


def _approved_brief_kept(given: ResearchSynthesizerInput, out: ResearchDossier) -> str | None:
    needs = [need for segment in given.brief.audience for need in segment.needs]
    if out.business_goals == given.brief.goals and out.audience_needs == needs:
        return None
    return (
        "Copy the approved brief's goals into business_goals, and every audience need into "
        "audience_needs, word for word and in the same order."
    )


def _evidence_from_materials(given: ResearchSynthesizerInput, out: ResearchDossier) -> str | None:
    materials = {material.id: material for material in given.materials}
    wrong = []
    for item in out.evidence:
        source = materials.get(item.material_id)
        if source is None or (
            item.source_type,
            item.source_label,
            item.source_reference,
            item.captured_at,
        ) != (source.source_type, source.source_label, source.source_reference, source.captured_at):
            wrong.append(item.id)
    if not wrong:
        return None
    return (
        "Evidence must come from a supplied material, with its id, source_type, source_label, "
        f"source_reference and captured_at copied exactly. Fix or remove: {', '.join(wrong)}."
    )


def _quotes_are_real(given: ResearchSynthesizerInput, out: ResearchDossier) -> str | None:
    texts = {material.id: same_words(material.text) for material in given.materials}
    wrong = [
        item.id
        for item in out.evidence
        if not item.excerpt or same_words(item.excerpt) not in texts.get(item.material_id, "")
    ]
    if not wrong:
        return None
    return f"Quote the material word for word in excerpt. Fix or remove: {', '.join(wrong)}."


def _numbers_are_supported(_: ResearchSynthesizerInput, out: ResearchDossier) -> str | None:
    quotes = {item.id: item.excerpt or "" for item in out.evidence}
    wrong = [
        item.id for item in out.evidence if not numbers(item.claim) <= numbers(quotes[item.id])
    ]
    for finding in out.findings:
        cited = numbers(*(quotes[evidence_id] for evidence_id in finding.evidence_ids))
        if not numbers(finding.statement) <= cited:
            wrong.append(finding.id)
    if not wrong:
        return None
    return (
        "Every number in a claim or finding must appear in the excerpts it relies on. "
        f"Fix or remove: {', '.join(wrong)}."
    )


def _gaps_are_admitted(given: ResearchSynthesizerInput, out: ResearchDossier) -> str | None:
    if given.materials or out.open_questions:
        return None
    return "No material was supplied, so list in open_questions what the client should provide."


def _no_placeholders(_: ResearchSynthesizerInput, out: ResearchDossier) -> str | None:
    # Excerpts and the approved brief's own words are quoted, so they are not judged here.
    texts = [out.project_context, *out.open_questions]
    texts += [item.claim for item in out.evidence]
    texts += [finding.statement for finding in out.findings]
    for item in out.assumptions:
        texts += [item.statement, item.reason, item.validation_question or ""]
    return PLACEHOLDER_PROBLEM if has_placeholder(texts) else None


RESEARCH_SYNTHESIZER = AgentSpec(
    name="research_synthesizer",
    role="Organize the client's material into evidence, findings, assumptions and open questions",
    input_model=ResearchSynthesizerInput,
    output_model=ResearchDossier,
    prompt_name="research_synthesizer",
    prompt_version=1,
    rules=(
        _same_language,
        _approved_brief_kept,
        _evidence_from_materials,
        _quotes_are_real,
        _numbers_are_supported,
        _gaps_are_admitted,
        _no_placeholders,
    ),
)
