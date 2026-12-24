from typing import Any

import pytest
from studio_agents import (
    BRIEF_ANALYST,
    AgentError,
    AgentErrorCode,
    AgentSpec,
    BriefAnalystInput,
    Generation,
    SchemaMismatchError,
    execute,
)
from studio_schemas import CreativeBrief, ProjectBrief

INPUT = BriefAnalystInput(
    submission=ProjectBrief(
        business_name="Sol", description="A family bakery in Porto", goal="Online orders"
    )
)


def brief(**changes: Any) -> CreativeBrief:
    base: dict[str, Any] = {
        "summary": "Bread, ordered online",
        "audience": [{"name": "Neighbours", "needs": ["Bread before work"]}],
        "goals": ["Orders"],
        "primary_call_to_action": "Order your loaf",
        "tone": ["Warm"],
        "sections": [{"name": n, "purpose": "p"} for n in ("Hero", "Breads", "Order")],
        "assumptions": [],
        "open_questions": [],
    }
    return CreativeBrief.model_validate(base | changes)


class ScriptedLLM:
    def __init__(self, *outputs: CreativeBrief | Exception) -> None:
        self.outputs = list(outputs)
        self.contents: list[str] = []

    async def generate(self, *, user_content: str, **_: Any) -> Any:
        self.contents.append(user_content)
        output = self.outputs.pop(0)
        if isinstance(output, Exception):
            raise output
        return Generation(output=output, model="fake")


BROKEN = [
    ({"sections": [{"name": "Hero", "purpose": "p"}]}, "3 to 12 sections"),
    ({"sections": [{"name": n, "purpose": "p"} for n in ("Hero", "hero", "Order")]}, "distinct"),
    ({"primary_call_to_action": "Order your fresh loaf online today and save"}, "button"),
    ({"summary": "Welcome to [business name]"}, "placeholder"),
    ({"goals": ["<script>alert(1)</script>"]}, "placeholder"),
]


@pytest.mark.parametrize(("changes", "problem"), BROKEN)
async def test_broken_rule_is_reported_back_and_corrected(
    changes: dict[str, Any], problem: str
) -> None:
    llm = ScriptedLLM(brief(**changes), brief())
    result = await execute(BRIEF_ANALYST, INPUT, llm)
    assert result.output == brief()
    assert problem in llm.contents[1]


async def test_output_that_stays_invalid_is_never_returned() -> None:
    bad = brief(summary="TBD")
    with pytest.raises(AgentError) as caught:
        await execute(BRIEF_ANALYST, INPUT, ScriptedLLM(bad, bad))
    assert caught.value.code is AgentErrorCode.OUTPUT_INVALID


TOO_LONG = SchemaMismatchError(["summary: String should have at most 1200 characters, not 1300"])


async def test_an_answer_over_a_limit_is_corrected_once() -> None:
    llm = ScriptedLLM(TOO_LONG, brief())
    result = await execute(BRIEF_ANALYST, INPUT, llm)
    assert result.output == brief()
    assert "at most 1200 characters, not 1300" in llm.contents[1]
    assert len(llm.contents) == 2


@pytest.mark.parametrize(
    "answers",
    [(TOO_LONG, TOO_LONG), (TOO_LONG, brief(summary="TBD")), (brief(summary="TBD"), TOO_LONG)],
)
async def test_schema_and_rule_problems_share_one_correction(answers: Any) -> None:
    llm = ScriptedLLM(*answers, brief())
    with pytest.raises(AgentError) as caught:
        await execute(BRIEF_ANALYST, INPUT, llm)
    assert caught.value.code is AgentErrorCode.OUTPUT_INVALID
    assert len(llm.contents) == 2


async def test_a_refusal_is_not_tried_again() -> None:
    llm = ScriptedLLM(AgentError(AgentErrorCode.REFUSED, "no"), brief())
    with pytest.raises(AgentError):
        await execute(BRIEF_ANALYST, INPUT, llm)
    assert len(llm.contents) == 1


def test_an_agent_without_rules_cannot_be_defined() -> None:
    with pytest.raises(ValueError, match="validation rule"):
        AgentSpec(
            name="x",
            role="x",
            input_model=BriefAnalystInput,
            output_model=CreativeBrief,
            prompt_name="brief_analyst",
            prompt_version=1,
            rules=(),
        )
