from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError
from studio_schemas.research import (
    EvidenceItem,
    EvidenceSourceType,
    ResearchAssumption,
    ResearchDossier,
    ResearchFinding,
    TraceabilityKind,
    TraceabilityReference,
    UXStrategy,
    UXStrategyItem,
)


def evidence(identifier: str = "interview-1") -> EvidenceItem:
    return EvidenceItem(
        id=identifier,
        source_type=EvidenceSourceType.USER_PROVIDED,
        source_label="Discovery interview notes",
        captured_at=datetime(2026, 12, 24, tzinfo=UTC),
        claim="Participants need a clear way to compare service plans.",
        excerpt="I cannot tell which plan includes support.",
        confidence=0.8,
    )


def dossier(language: str = "en") -> ResearchDossier:
    return ResearchDossier(
        language=language,
        project_context="A service website for comparing plans.",
        business_goals=["Increase qualified enquiries"],
        audience_needs=["Compare plans with confidence"],
        evidence=[evidence()],
        findings=[
            ResearchFinding(
                id="comparison-need",
                statement="People need clearer plan comparisons.",
                evidence_ids=["interview-1"],
            )
        ],
        assumptions=[
            ResearchAssumption(
                id="mobile-first",
                statement="Most visitors may arrive on mobile.",
                reason="The client expects mobile traffic, but supplied no analytics.",
                validation_question="Can analytics be supplied?",
            )
        ],
        open_questions=["Can the client share current conversion data?"],
    )


def test_dossier_accepts_referenced_evidence_and_separate_assumptions() -> None:
    result = dossier()
    assert result.findings[0].evidence_ids == ["interview-1"]
    assert result.assumptions[0].id == "mobile-first"


def test_local_document_requires_reference() -> None:
    with pytest.raises(ValidationError, match="source_reference"):
        EvidenceItem(
            id="doc-1",
            source_type=EvidenceSourceType.LOCAL_DOCUMENT,
            source_label="Research PDF",
            captured_at=datetime(2026, 12, 24, tzinfo=UTC),
            claim="The supplied document reports a preference.",
            confidence=0.5,
        )


def test_finding_cannot_reference_unknown_evidence() -> None:
    with pytest.raises(ValidationError, match="unknown evidence"):
        ResearchDossier(
            language="en",
            project_context="A project context with enough detail.",
            business_goals=["Increase enquiries"],
            audience_needs=["Understand the offer"],
            findings=[
                ResearchFinding(
                    id="finding-1",
                    statement="A claim without supplied evidence.",
                    evidence_ids=["not-present"],
                )
            ],
        )


def test_duplicate_evidence_ids_are_rejected() -> None:
    with pytest.raises(ValidationError, match="Evidence IDs must be unique"):
        ResearchDossier(
            language="en",
            project_context="A project context with enough detail.",
            business_goals=["Increase enquiries"],
            audience_needs=["Understand the offer"],
            evidence=[evidence(), evidence()],
        )


def test_strategy_must_cover_every_goal_and_need() -> None:
    strategy = UXStrategy(
        items=[
            UXStrategyItem(
                id="comparison-section",
                title="Plan comparison",
                recommendation="Show plan differences in a scannable comparison.",
                traceability=[
                    TraceabilityReference(
                        kind=TraceabilityKind.BUSINESS_GOAL,
                        target_id="goal-1",
                        rationale="A clearer comparison supports qualified enquiries.",
                    )
                ],
            )
        ]
    )
    with pytest.raises(ValueError, match="does not cover all goals"):
        strategy.validate_against(dossier())


def test_strategy_validates_traceability_and_full_coverage() -> None:
    strategy = UXStrategy(
        items=[
            UXStrategyItem(
                id="comparison-section",
                title="Plan comparison",
                recommendation="Show plan differences in a scannable comparison.",
                traceability=[
                    TraceabilityReference(
                        kind=TraceabilityKind.BUSINESS_GOAL,
                        target_id="goal-1",
                        rationale="Supports the primary business goal.",
                    ),
                    TraceabilityReference(
                        kind=TraceabilityKind.AUDIENCE_NEED,
                        target_id="need-1",
                        rationale="Directly addresses the comparison need.",
                    ),
                    TraceabilityReference(
                        kind=TraceabilityKind.EVIDENCE,
                        target_id="interview-1",
                        rationale="Grounded in supplied interview notes.",
                    ),
                    TraceabilityReference(
                        kind=TraceabilityKind.ASSUMPTION,
                        target_id="mobile-first",
                        rationale="Mobile layout is provisional pending analytics.",
                    ),
                ],
            )
        ]
    )
    strategy.validate_against(dossier())


def test_dossier_supports_portuguese_and_english_language_tags() -> None:
    assert dossier("pt-PT").language == "pt-PT"
    assert dossier("en").language == "en"


@pytest.mark.parametrize(
    ("name", "language"), [("research-pt.json", "pt-PT"), ("research-en.json", "en")]
)
def test_fixture_is_a_valid_dossier(name: str, language: str) -> None:
    text = (Path(__file__).parent / "fixtures" / name).read_text("utf-8")
    result = ResearchDossier.model_validate_json(text)
    assert result.language == language
    assert result.evidence and result.findings and result.assumptions and result.open_questions
