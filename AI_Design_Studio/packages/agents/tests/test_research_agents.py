"""The rules of the research synthesizer and the site strategist, one broken answer at a time."""

from typing import Any

import pytest
from studio_agents import (
    RESEARCH_SYNTHESIZER,
    SITE_STRATEGIST,
    AgentError,
    AgentErrorCode,
    Generation,
    ResearchSynthesizerInput,
    SiteStrategistInput,
    execute,
)
from studio_schemas import CreativeBrief, ResearchDossier, SuppliedMaterial, UXStrategy

BRIEF = CreativeBrief.model_validate(
    {
        "summary": "Bread, ordered online",
        "audience": [{"name": "Neighbours", "needs": ["Bread before work", "Know the price"]}],
        "goals": ["More online orders"],
        "primary_call_to_action": "Order your loaf",
        "tone": ["Warm"],
        "sections": [{"name": n, "purpose": f"{n} purpose"} for n in ("Hero", "Breads", "Order")],
        "assumptions": [],
        "open_questions": [],
    }
)
MATERIAL = SuppliedMaterial.model_validate(
    {
        "id": "survey",
        "source_type": "user_provided",
        "source_label": "Customer survey",
        "captured_at": "2026-12-01T10:00:00Z",
        "text": "We asked 40 customers.\nMost want to order\n  before 8.30 in the morning.",
    }
)
EVIDENCE = {
    "id": "early-orders",
    "material_id": "survey",
    "source_type": "user_provided",
    "source_label": "Customer survey",
    "captured_at": "2026-12-01T10:00:00Z",
    "claim": "Customers want to order before 8,30.",
    "excerpt": "Most want to order before 8.30 in the morning.",
    "confidence": 0.8,
}
FINDING = {"id": "early", "statement": "Ordering is early.", "evidence_ids": ["early-orders"]}
RESEARCH_INPUT = ResearchSynthesizerInput(language="en", brief=BRIEF, materials=[MATERIAL])


def dossier(**changes: Any) -> ResearchDossier:
    base: dict[str, Any] = {
        "language": "en",
        "project_context": "A bakery that wants online orders.",
        "business_goals": ["More online orders"],
        "audience_needs": ["Bread before work", "Know the price"],
        "evidence": [EVIDENCE],
        "findings": [FINDING],
    }
    return ResearchDossier.model_validate(base | changes)


def trace(kind: str, target: str) -> dict[str, str]:
    return {"kind": kind, "target_id": target, "rationale": "It answers this."}


def section(name: str, *references: dict[str, str], **changes: Any) -> dict[str, Any]:
    return {
        "id": f"part-{name.lower()}",
        "name": name,
        "purpose": "A job",
        "key_message": "A message",
        "content_needed": ["Photos"],
        "brief_section": name,
        "traceability": references or [trace("business_goal", "goal-1")],
    } | changes


HERO = section("Hero", trace("audience_need", "need-1"), trace("finding", "early"))
BREADS = section("Breads", trace("audience_need", "need-2"))
ORDER = section("Order")


def strategy(**changes: Any) -> UXStrategy:
    base: dict[str, Any] = {
        "sections": [HERO, BREADS, ORDER],
        "navigation": [{"label": "Breads", "section_id": "part-breads"}],
        "journey": [{"name": "Order", "visitor_goal": "Buy", "section_ids": ["part-order"]}],
        "items": [
            {
                "id": "small-screens",
                "title": "Small screens",
                "recommendation": "Keep the order button in reach.",
                "traceability": [trace("business_goal", "goal-1")],
            }
        ],
    }
    return UXStrategy.model_validate(base | changes)


STRATEGY_INPUT = SiteStrategistInput(brief=BRIEF, dossier=dossier())


class ScriptedLLM:
    def __init__(self, *outputs: Any) -> None:
        self.outputs = list(outputs)
        self.contents: list[str] = []

    async def generate(self, *, user_content: str, **_: Any) -> Any:
        self.contents.append(user_content)
        return Generation(output=self.outputs.pop(0), model="fake")


BROKEN_DOSSIERS = [
    ({"language": "pt-PT"}, "Set language to en"),
    ({"business_goals": ["Many more online orders"]}, "Copy the approved brief's goals"),
    ({"audience_needs": ["Know the price", "Bread before work"]}, "in the same order"),
    ({"evidence": [EVIDENCE | {"material_id": "market-report"}]}, "come from a supplied material"),
    ({"evidence": [EVIDENCE | {"source_label": "Market report"}]}, "come from a supplied material"),
    (
        {"evidence": [EVIDENCE | {"captured_at": "2026-12-02T10:00:00Z"}]},
        "come from a supplied material",
    ),
    ({"evidence": [EVIDENCE | {"excerpt": "Everyone orders early."}]}, "word for word"),
    ({"evidence": [EVIDENCE | {"excerpt": None}]}, "word for word"),
    ({"evidence": [EVIDENCE | {"claim": "9 in 10 order early."}]}, "Every number"),
    ({"findings": [FINDING | {"statement": "90% order early."}]}, "Every number"),
    ({"project_context": "TBD"}, "placeholder"),
]


@pytest.mark.parametrize(("changes", "problem"), BROKEN_DOSSIERS)
async def test_a_broken_dossier_is_sent_back_once(changes: dict[str, Any], problem: str) -> None:
    llm = ScriptedLLM(dossier(**changes), dossier())
    result = await execute(RESEARCH_SYNTHESIZER, RESEARCH_INPUT, llm)
    assert result.output == dossier()
    assert problem in llm.contents[1]


BROKEN_STRATEGIES = [
    ({"sections": [HERO, section("Breads"), ORDER]}, "need-2"),
    (
        {"sections": [HERO, BREADS, section("Order", trace("evidence", "invented"))]},
        "unknown evidence reference",
    ),
    (
        {
            "sections": [HERO, BREADS],
            "journey": [{"name": "Buy", "visitor_goal": "Buy", "section_ids": ["part-hero"]}],
            "removed_sections": [{"brief_section": "Order", "reason": "Not needed"}],
        },
        "3 to 12 sections",
    ),
    ({"sections": [HERO, BREADS, ORDER | {"name": "hero"}]}, "distinct name"),
    (
        {"sections": [HERO, BREADS, section("Order", trace("finding", "early"))]},
        "Link each section",
    ),
    ({"sections": [HERO, BREADS, ORDER | {"brief_section": None}]}, "Check: Order"),
    ({"sections": [HERO, BREADS, ORDER | {"brief_section": "Shop"}]}, "Check: Order, Shop"),
    (
        {"removed_sections": [{"brief_section": "Order", "reason": "Not needed"}]},
        "Check: Order",
    ),
    ({"sections": [HERO, BREADS, ORDER | {"key_message": "[message]"}]}, "placeholder"),
    ({"navigation": [{"label": "TODO", "section_id": "part-hero"}]}, "placeholder"),
]


@pytest.mark.parametrize(("changes", "problem"), BROKEN_STRATEGIES)
async def test_a_broken_strategy_is_sent_back_once(changes: dict[str, Any], problem: str) -> None:
    llm = ScriptedLLM(strategy(**changes), strategy())
    result = await execute(SITE_STRATEGIST, STRATEGY_INPUT, llm)
    assert result.output == strategy()
    assert problem in llm.contents[1]


async def test_a_second_broken_answer_is_refused() -> None:
    bad_dossier = dossier(project_context="TBD")
    with pytest.raises(AgentError) as caught:
        await execute(RESEARCH_SYNTHESIZER, RESEARCH_INPUT, ScriptedLLM(bad_dossier, bad_dossier))
    assert caught.value.code is AgentErrorCode.OUTPUT_INVALID
    bad_strategy = strategy(sections=[HERO, section("Breads"), ORDER])
    with pytest.raises(AgentError) as caught:
        await execute(SITE_STRATEGIST, STRATEGY_INPUT, ScriptedLLM(bad_strategy, bad_strategy))
    assert caught.value.code is AgentErrorCode.OUTPUT_INVALID


async def test_without_material_the_gaps_must_be_admitted() -> None:
    given = ResearchSynthesizerInput(language="en", brief=BRIEF)
    silent = dossier(evidence=[], findings=[])
    honest = dossier(evidence=[], findings=[], open_questions=["Can you share order data?"])
    llm = ScriptedLLM(silent, honest)
    assert (await execute(RESEARCH_SYNTHESIZER, given, llm)).output == honest
    assert "open_questions" in llm.contents[1]


async def test_a_brief_section_can_be_renamed_or_removed_with_a_reason() -> None:
    changed = strategy(
        sections=[
            HERO,
            BREADS | {"name": "Our breads"},
            section("Delivery", brief_section=None),
        ],
        journey=[{"name": "Buy", "visitor_goal": "Buy", "section_ids": ["part-delivery"]}],
        removed_sections=[{"brief_section": "Order", "reason": "The hero already orders."}],
    )
    llm = ScriptedLLM(changed)
    assert (await execute(SITE_STRATEGIST, STRATEGY_INPUT, llm)).output == changed


def test_materials_need_distinct_ids() -> None:
    with pytest.raises(ValueError, match="Material IDs must be unique"):
        ResearchSynthesizerInput(language="en", brief=BRIEF, materials=[MATERIAL, MATERIAL])
