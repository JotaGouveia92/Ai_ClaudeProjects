from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError
from studio_schemas.research import (
    EvidenceItem,
    EvidenceSourceType,
    ResearchAssumption,
    ResearchDossier,
    ResearchFinding,
    TraceabilityKind,
    UXStrategy,
)


def evidence(identifier: str = "interview-1") -> EvidenceItem:
    return EvidenceItem(
        id=identifier,
        material_id="interview-notes",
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
            material_id="research-pdf",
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


GOAL = {"kind": "business_goal", "target_id": "goal-1", "rationale": "Supports the main goal."}
NEED = {"kind": "audience_need", "target_id": "need-1", "rationale": "Answers the main need."}


def strategy(*references: dict[str, str], **changes: Any) -> UXStrategy:
    base: dict[str, Any] = {
        "sections": [
            {
                "id": "plans",
                "name": "Plans",
                "purpose": "Compare the plans side by side.",
                "key_message": "See what each plan includes.",
                "content_needed": ["What each plan includes"],
                "brief_section": "Plans",
                "traceability": references or [GOAL, NEED],
            }
        ],
        "navigation": [{"label": "Plans", "section_id": "plans"}],
        "journey": [{"name": "Choose", "visitor_goal": "Pick a plan", "section_ids": ["plans"]}],
        "items": [
            {
                "id": "small-screens",
                "title": "Small screens",
                "recommendation": "Stack the plans on a phone.",
                "traceability": [
                    {
                        "kind": "assumption",
                        "target_id": "mobile-first",
                        "rationale": "Provisional until analytics arrive.",
                    }
                ],
            }
        ],
    }
    return UXStrategy.model_validate(base | changes)


def test_strategy_with_full_coverage_is_accepted() -> None:
    sources = [
        {"kind": "evidence", "target_id": "interview-1", "rationale": "The client's interview."},
        {"kind": "finding", "target_id": "comparison-need", "rationale": "What it tells us."},
    ]
    strategy(GOAL, NEED, *sources).validate_against(dossier())


@pytest.mark.parametrize("only", [GOAL, NEED])
def test_strategy_must_cover_every_goal_and_need(only: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="does not cover all goals"):
        strategy(only).validate_against(dossier())


@pytest.mark.parametrize("kind", list(TraceabilityKind))
def test_strategy_cannot_reference_what_the_dossier_does_not_have(kind: TraceabilityKind) -> None:
    unknown = {"kind": kind.value, "target_id": "not-there", "rationale": "Invented."}
    with pytest.raises(ValueError, match=f"unknown {kind.value} reference"):
        strategy(GOAL, NEED, unknown).validate_against(dossier())


def test_journey_can_only_visit_sections_of_the_page() -> None:
    step = {"name": "Choose", "visitor_goal": "Pick a plan", "section_ids": ["prices"]}
    with pytest.raises(ValidationError, match="unknown sections"):
        strategy(journey=[step])


@pytest.mark.parametrize(
    ("targets", "problem"),
    [(["prices"], "unknown sections"), (["plans"] * 2, "different sections")],
)
def test_menu_links_lead_to_different_sections_of_the_page(
    targets: list[str], problem: str
) -> None:
    links = [{"label": "Plans", "section_id": target} for target in targets]
    with pytest.raises(ValidationError, match=problem):
        strategy(navigation=links)


def test_sections_and_items_cannot_share_an_id() -> None:
    item = strategy().items[0].model_dump() | {"id": "plans"}
    with pytest.raises(ValidationError, match="must be unique"):
        strategy(items=[item])


def test_dates_need_a_time_zone() -> None:
    naive = evidence().model_dump() | {"captured_at": "2026-12-24T10:00:00"}
    with pytest.raises(ValidationError, match="timezone"):
        EvidenceItem.model_validate(naive)


def test_dossier_holds_every_need_a_brief_can_have() -> None:
    needs = [f"Need {index}" for index in range(24)]
    full = dossier().model_dump() | {"audience_needs": needs}
    assert ResearchDossier.model_validate(full).audience_needs == needs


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
