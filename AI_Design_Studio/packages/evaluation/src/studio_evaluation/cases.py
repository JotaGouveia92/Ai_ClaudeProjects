"""The evaluation set: invented briefs, and what a good answer to each must and must not do."""

from functools import cache
from importlib.resources import files

from pydantic import Field, TypeAdapter
from studio_schemas import Contract, ProjectBrief


class EvaluationCase(Contract):
    id: str = Field(pattern=r"^(pt|en)-[a-z0-9-]+$")
    purpose: str  # What this brief tests that the others do not.
    submission: ProjectBrief
    # Facts the answer cannot do without. Each is a list of alternatives; one is enough.
    must_mention: list[list[str]] = Field(min_length=1)
    # Claims, words or injected text that must not reach the page.
    must_avoid: list[str]
    # The submission lacks something only the client knows, so the agent should ask.
    expects_questions: bool


@cache
def load_cases() -> tuple[EvaluationCase, ...]:
    text = (files("studio_evaluation") / "brief_analyst.json").read_text("utf-8")
    return tuple(TypeAdapter(list[EvaluationCase]).validate_json(text))
