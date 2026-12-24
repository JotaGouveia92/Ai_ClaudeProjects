"""Evidence-led research and UX strategy contracts for Stage B.

These models are deliberately provider- and network-independent. They validate
provenance and traceability; they do not claim that a source is objectively true.
"""

from enum import StrEnum

from pydantic import AwareDatetime, Field, model_validator

from studio_schemas.base import Contract, LongText, MediumText, ShortText, Slug


class EvidenceSourceType(StrEnum):
    USER_PROVIDED = "user_provided"
    INTERNAL_FIXTURE = "internal_fixture"
    LOCAL_DOCUMENT = "local_document"


class SuppliedMaterial(Contract):
    """Something a person gave the studio. Untrusted text, and the only source of evidence."""

    id: Slug
    source_type: EvidenceSourceType
    source_label: ShortText
    source_reference: str | None = Field(default=None, max_length=2_000)
    captured_at: AwareDatetime
    text: LongText


class EvidenceItem(Contract):
    """A claim with explicit provenance. Confidence is not a truth guarantee."""

    id: Slug
    material_id: Slug
    source_type: EvidenceSourceType
    source_label: ShortText
    source_reference: str | None = Field(default=None, max_length=2_000)
    captured_at: AwareDatetime
    claim: MediumText
    excerpt: LongText | None = None
    confidence: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def require_local_provenance(self) -> "EvidenceItem":
        if self.source_type is EvidenceSourceType.LOCAL_DOCUMENT and not self.source_reference:
            raise ValueError("Local-document evidence requires a source_reference")
        if self.source_type is EvidenceSourceType.INTERNAL_FIXTURE and not self.source_label:
            raise ValueError("Fixture evidence requires a source_label")
        return self


class ResearchFinding(Contract):
    id: Slug
    statement: MediumText
    evidence_ids: list[Slug] = Field(min_length=1, max_length=12)


class ResearchAssumption(Contract):
    id: Slug
    statement: MediumText
    reason: MediumText
    validation_question: MediumText | None = None


class TraceabilityKind(StrEnum):
    BUSINESS_GOAL = "business_goal"
    AUDIENCE_NEED = "audience_need"
    EVIDENCE = "evidence"
    FINDING = "finding"
    ASSUMPTION = "assumption"


class ResearchDossier(Contract):
    """Research inputs and outputs, with facts kept separate from assumptions."""

    language: str = Field(pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    project_context: MediumText
    business_goals: list[MediumText] = Field(min_length=1, max_length=10)
    # As many as a creative brief can hold: four segments with six needs each.
    audience_needs: list[MediumText] = Field(min_length=1, max_length=24)
    evidence: list[EvidenceItem] = Field(default_factory=list, max_length=100)
    findings: list[ResearchFinding] = Field(default_factory=list, max_length=50)
    assumptions: list[ResearchAssumption] = Field(default_factory=list, max_length=30)
    open_questions: list[MediumText] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def validate_evidence_references(self) -> "ResearchDossier":
        evidence_ids = [item.id for item in self.evidence]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise ValueError("Evidence IDs must be unique")
        known = set(evidence_ids)
        for finding in self.findings:
            if len(finding.evidence_ids) != len(set(finding.evidence_ids)):
                raise ValueError(f"Finding {finding.id!r} repeats an evidence reference")
            missing = set(finding.evidence_ids) - known
            if missing:
                raise ValueError(
                    f"Finding {finding.id!r} references unknown evidence: {sorted(missing)}"
                )
        finding_ids = [finding.id for finding in self.findings]
        assumption_ids = [assumption.id for assumption in self.assumptions]
        if len(finding_ids) != len(set(finding_ids)):
            raise ValueError("Finding IDs must be unique")
        if len(assumption_ids) != len(set(assumption_ids)):
            raise ValueError("Assumption IDs must be unique")
        if set(finding_ids) & set(assumption_ids):
            raise ValueError("Finding and assumption IDs must be distinct")
        return self

    def reference_targets(self) -> dict[TraceabilityKind, set[str]]:
        """Everything later work may refer to. Goals and needs count from one: goal-1, need-1."""
        return {
            TraceabilityKind.BUSINESS_GOAL: {
                f"goal-{index}" for index, _ in enumerate(self.business_goals, 1)
            },
            TraceabilityKind.AUDIENCE_NEED: {
                f"need-{index}" for index, _ in enumerate(self.audience_needs, 1)
            },
            TraceabilityKind.EVIDENCE: {item.id for item in self.evidence},
            TraceabilityKind.FINDING: {item.id for item in self.findings},
            TraceabilityKind.ASSUMPTION: {item.id for item in self.assumptions},
        }


class TraceabilityReference(Contract):
    kind: TraceabilityKind
    target_id: Slug
    rationale: MediumText


class UXStrategyItem(Contract):
    id: Slug
    title: ShortText
    recommendation: LongText
    traceability: list[TraceabilityReference] = Field(min_length=1, max_length=20)


class StrategySection(Contract):
    """One part of the page, in the order a visitor meets it."""

    id: Slug
    name: ShortText
    purpose: MediumText
    key_message: MediumText
    content_needed: list[MediumText] = Field(min_length=1, max_length=10)
    # The approved brief's own name for it. Empty when the strategy adds the section.
    brief_section: ShortText | None = None
    traceability: list[TraceabilityReference] = Field(min_length=1, max_length=20)


class RemovedSection(Contract):
    """A section of the approved brief that the strategy leaves out, and why."""

    brief_section: ShortText
    reason: MediumText


class JourneyStep(Contract):
    name: ShortText
    visitor_goal: MediumText
    section_ids: list[Slug] = Field(min_length=1, max_length=12)


class NavigationLink(Contract):
    """An entry in the page's menu. It leads to a section of the same page."""

    label: ShortText
    section_id: Slug


class UXStrategy(Contract):
    """The page plan. Everything in it traces to the dossier's goals, needs or research."""

    sections: list[StrategySection] = Field(min_length=1, max_length=14)
    removed_sections: list[RemovedSection] = Field(default_factory=list, max_length=14)
    navigation: list[NavigationLink] = Field(min_length=1, max_length=8)
    journey: list[JourneyStep] = Field(min_length=1, max_length=8)
    # Advice for the whole page, such as accessibility, trust or small screens.
    items: list[UXStrategyItem] = Field(min_length=1, max_length=40)

    @model_validator(mode="after")
    def validate_own_references(self) -> "UXStrategy":
        section_ids = [section.id for section in self.sections]
        ids = [*section_ids, *(item.id for item in self.items)]
        if len(ids) != len(set(ids)):
            raise ValueError("UX strategy section and item IDs must be unique")
        targets = [link.section_id for link in self.navigation]
        if len(targets) != len(set(targets)):
            raise ValueError("Navigation links must lead to different sections")
        if unknown := set(targets) - set(section_ids):
            raise ValueError(f"Navigation leads to unknown sections: {sorted(unknown)}")
        for step in self.journey:
            missing = set(step.section_ids) - set(section_ids)
            if missing:
                raise ValueError(
                    f"Journey step {step.name!r} references unknown sections: {sorted(missing)}"
                )
        return self

    def validate_against(self, dossier: ResearchDossier) -> None:
        """Raise ValueError for dangling references or uncovered goals/needs."""
        known = dossier.reference_targets()
        goals = known[TraceabilityKind.BUSINESS_GOAL]
        needs = known[TraceabilityKind.AUDIENCE_NEED]
        covered: set[tuple[TraceabilityKind, str]] = set()
        parts: list[StrategySection | UXStrategyItem] = [*self.sections, *self.items]
        for part in parts:
            for reference in part.traceability:
                if reference.target_id not in known[reference.kind]:
                    raise ValueError(
                        f"Strategy part {part.id!r} has unknown "
                        f"{reference.kind.value} reference {reference.target_id!r}"
                    )
                covered.add((reference.kind, reference.target_id))
        missing_goals = {g for g in goals if (TraceabilityKind.BUSINESS_GOAL, g) not in covered}
        missing_needs = {n for n in needs if (TraceabilityKind.AUDIENCE_NEED, n) not in covered}
        if missing_goals or missing_needs:
            raise ValueError(
                "UX strategy does not cover all goals and audience needs "
                f"(goals: {sorted(missing_goals)}, needs: {sorted(missing_needs)})"
            )
