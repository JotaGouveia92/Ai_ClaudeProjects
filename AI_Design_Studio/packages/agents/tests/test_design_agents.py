"""The rules of the copywriter and the art director, one broken answer at a time."""

import json
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError
from studio_agents import (
    ART_DIRECTOR,
    COPYWRITER,
    ArtDirectorInput,
    CopywriterInput,
    Generation,
    execute,
)
from studio_schemas import (
    CreativeBrief,
    PageCopy,
    ResearchDossier,
    ThemeColors,
    UXStrategy,
    VisualDirection,
)

ROOT = Path(__file__).parents[3]
GOAL = {"kind": "business_goal", "target_id": "goal-1", "rationale": "It answers this."}
BRIEF = CreativeBrief.model_validate(
    {
        "summary": "Bread, ordered online",
        "audience": [{"name": "Neighbours", "needs": ["Bread before work"]}],
        "goals": ["More online orders"],
        "primary_call_to_action": "Order your loaf",
        "tone": ["Warm"],
        "sections": [{"name": n, "purpose": "A job"} for n in ("Hero", "Breads", "Order")],
        "assumptions": [],
        "open_questions": [],
    }
)
DOSSIER = ResearchDossier.model_validate(
    {
        "language": "en",
        "project_context": "A bakery open since 1987.",
        "business_goals": ["More online orders"],
        "audience_needs": ["Bread before work"],
        "evidence": [
            {
                "id": "early",
                "material_id": "survey",
                "source_type": "user_provided",
                "source_label": "Survey",
                "captured_at": "2026-12-01T10:00:00Z",
                "claim": "Customers want to order early.",
                "excerpt": "I want my bread before 8.30 in the morning.",
                "confidence": 0.8,
            }
        ],
        "findings": [{"id": "habit", "statement": "Early.", "evidence_ids": ["early"]}],
    }
)
STRATEGY = UXStrategy.model_validate(
    {
        "sections": [
            {
                "id": f"part-{name.lower()}",
                "name": name,
                "purpose": "A job",
                "key_message": "A message",
                "content_needed": ["Photos"],
                "brief_section": name,
                "traceability": [GOAL],
            }
            for name in ("Hero", "Breads", "Order")
        ],
        "navigation": [{"label": "Breads", "section_id": "part-breads"}],
        "journey": [{"name": "Order", "visitor_goal": "Buy", "section_ids": ["part-order"]}],
        "items": [
            {
                "id": "small",
                "title": "Small screens",
                "recommendation": "Keep the button in reach.",
                "traceability": [GOAL],
            }
        ],
    }
)


def words(section: str, **changes: Any) -> dict[str, Any]:
    return {
        "section_id": f"part-{section}",
        "headline": "Bread, ready when you are",
        "body": "Baked by hand since 1987.",
    } | changes


HERO, BREADS = words("hero"), words("breads")
ORDER = words("order", button="Order your loaf")


def page_copy(**changes: Any) -> PageCopy:
    base = {
        "language": "en",
        "page_title": "Bread, ordered online",
        "page_description": "Order today, collect tomorrow.",
        "sections": [HERO, BREADS, ORDER],
    }
    return PageCopy.model_validate(base | changes)


LIGHT = {
    "background": "#ffffff",
    "foreground": "#111111",
    "surface": "#fafafa",
    "muted": "#eeeeee",
    "muted_foreground": "#444444",
    "border": "#cccccc",
    "input": "#777777",
    "primary": "#9c3d12",
    "primary_foreground": "#ffffff",
    "ring": "#9c3d12",
}
DARK = {
    "background": "#111111",
    "foreground": "#eeeeee",
    "surface": "#1a1a1a",
    "muted": "#222222",
    "muted_foreground": "#bbbbbb",
    "border": "#333333",
    "input": "#888888",
    "primary": "#f2a071",
    "primary_foreground": "#2a1206",
    "ring": "#f2a071",
}
TOKENS: dict[str, Any] = {
    "light": LIGHT,
    "dark": DARK,
    "heading_font": "system_serif",
    "body_font": "system_sans",
    "text": {"base": 1, "lg": 1.25, "xl": 1.75, "xxl": 2.75},
    "radius": {"sm": 2, "md": 4, "lg": 8},
}


def direction(**changes: Any) -> VisualDirection:
    base: dict[str, Any] = {
        "concept": "The warmth of an oven before sunrise.",
        "mood": ["Warm"],
        "principles": [{"title": "One act", "rule": "One button.", "traceability": [GOAL]}],
        "spacing": "Generous.",
        "imagery": ["Hands and flour."],
        "tokens": TOKENS,
    }
    return VisualDirection.model_validate(base | changes)


class ScriptedLLM:
    def __init__(self, *outputs: Any) -> None:
        self.outputs = list(outputs)
        self.contents: list[str] = []

    async def generate(self, *, user_content: str, **_: Any) -> Any:
        self.contents.append(user_content)
        return Generation(output=self.outputs.pop(0), model="fake")


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        ({"language": "pt-PT"}, "Set language to en"),
        ({"sections": [HERO, ORDER]}, "exactly these sections"),
        ({"sections": [BREADS, HERO, ORDER]}, "exactly these sections"),
        ({"sections": [HERO, BREADS, words("order", button="Buy")]}, "Order your loaf"),
        ({"page_description": "Loved by 500 families."}, "page_description"),
        ({"sections": [HERO, words("breads", body="Only 3 euros."), ORDER]}, "part-breads"),
        (
            {"sections": [HERO, words("breads", body="“The best bread in town!”"), ORDER]},
            "never an invented review",
        ),
        ({"sections": [words("hero", body="Lorem ipsum"), BREADS, ORDER]}, "placeholder"),
    ],
)
async def test_broken_copy_is_sent_back_once(changes: dict[str, Any], problem: str) -> None:
    llm = ScriptedLLM(page_copy(**changes), page_copy())
    given = CopywriterInput(brief=BRIEF, dossier=DOSSIER, strategy=STRATEGY)
    assert (await execute(COPYWRITER, given, llm)).output == page_copy()
    assert problem in llm.contents[1]


async def test_copy_may_quote_and_count_what_the_evidence_says() -> None:
    quote = words("breads", body="“I want my bread before 8.30 in the morning.”")
    answer = page_copy(sections=[HERO, quote, ORDER])
    given = CopywriterInput(brief=BRIEF, dossier=DOSSIER, strategy=STRATEGY)
    assert (await execute(COPYWRITER, given, ScriptedLLM(answer))).output == answer


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        (
            {"tokens": TOKENS | {"light": LIGHT | {"foreground": "#999999"}}},
            "light: foreground on background is 2.85, needs at least 4.5",
        ),
        ({"tokens": TOKENS | {"dark": DARK | {"primary": "#333333"}}}, "dark: primary on"),
        ({"tokens": TOKENS | {"dark": LIGHT}}, "cannot share one background"),
        (
            {
                "principles": [
                    {
                        "title": "One act",
                        "rule": "One button.",
                        "traceability": [GOAL | {"target_id": "goal-9"}],
                    }
                ]
            },
            "Unknown: business_goal goal-9",
        ),
        ({"spacing": "TODO"}, "placeholder"),
    ],
)
async def test_a_broken_direction_is_sent_back_once(changes: dict[str, Any], problem: str) -> None:
    llm = ScriptedLLM(direction(**changes), direction())
    given = ArtDirectorInput(
        language="en", brief=BRIEF, dossier=DOSSIER, strategy=STRATEGY, page_copy=page_copy()
    )
    assert (await execute(ART_DIRECTOR, given, llm)).output == direction()
    assert problem in llm.contents[1]


@pytest.mark.parametrize(
    "tokens",
    [
        {"light": LIGHT | {"accent": "#ffffff"}},
        {"light": LIGHT | {"primary": "red"}},
        {"body_font": "comic_sans"},
        {"text": {"base": 1.25, "lg": 1.25, "xl": 1.75, "xxl": 2.75}},
        {"radius": {"sm": 9, "md": 4, "lg": 8}},
        {"radius": {"sm": 2, "md": 4, "lg": 99}},
    ],
)
def test_only_known_names_and_allowed_values_are_accepted(tokens: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        direction(tokens=TOKENS | tokens)


def test_every_project_colour_is_a_name_the_design_system_has() -> None:
    source = json.loads((ROOT / "packages/design-system/tokens/tokens.json").read_text("utf-8"))
    assert {name.replace("_", "-") for name in ThemeColors.model_fields} <= set(source["color"])
