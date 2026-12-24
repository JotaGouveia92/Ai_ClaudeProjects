"""Runs the cases through the same agent and gateway the product uses, within a money limit."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from pydantic import BaseModel
from studio_agents import BRIEF_ANALYST, AgentError, BriefAnalystInput, StructuredLLM, execute
from studio_orchestration import (
    BudgetExceededError,
    LLMUsage,
    ProviderRejectedError,
    TransientLLMError,
    UsageMeter,
)
from studio_schemas import CreativeBrief

from studio_evaluation.cases import EvaluationCase
from studio_evaluation.scoring import score


@dataclass(frozen=True, slots=True)
class Price:
    """Dollars per million tokens: https://platform.claude.com/docs/en/about-claude/pricing"""

    input: float
    output: float
    cache_read: float
    cache_write: float


PRICES = {
    "claude-opus-5-6": Price(4, 20, 0.20, 5),
    "claude-sonnet-5-6": Price(2, 10, 0.10, 2.50),
}
# For a fallback model missing above. As dear as any model Anthropic falls back to.
_UNKNOWN = Price(5, 25, 0.50, 6.25)
_LARGEST_INPUT_TOKENS = 10_000


def cost_usd(usage: LLMUsage) -> float:
    price = PRICES.get(usage.model, _UNKNOWN)
    return (
        usage.input_tokens * price.input
        + usage.output_tokens * price.output
        + usage.cache_read_tokens * price.cache_read
        + usage.cache_write_tokens * price.cache_write
    ) / 1_000_000


def largest_call_usd() -> float:
    """One call that fills its whole output limit, at the dearest price."""
    tokens = _LARGEST_INPUT_TOKENS * _UNKNOWN.cache_write
    return (tokens + BRIEF_ANALYST.max_tokens * _UNKNOWN.output) / 1_000_000


@dataclass(slots=True)
class Spend:
    limit_usd: float
    calls: list[LLMUsage] = field(default_factory=list)

    @property
    def total_usd(self) -> float:
        return sum(cost_usd(u) for u in self.calls)

    def meter(self) -> UsageMeter:
        async def check() -> None:
            if self.total_usd + largest_call_usd() > self.limit_usd:
                raise BudgetExceededError

        async def record(usage: LLMUsage) -> None:
            self.calls.append(usage)

        return UsageMeter(check_budget=check, record=record)


class CaseResult(BaseModel):
    case_id: str
    # "answered", an agent error code, or "service_unavailable", which says nothing about quality.
    outcome: str
    model: str | None = None
    brief: CreativeBrief | None = None
    checks: dict[str, str | None] = {}
    calls: int
    cost_usd: float
    seconds: float


class Evaluation(BaseModel):
    model: str
    prompt_ref: str
    results: list[CaseResult]
    # Why the run ended before the last case, if it did.
    stopped: str | None = None


async def evaluate(
    cases: Iterable[EvaluationCase],
    *,
    model: str,
    spend: Spend,
    llm_factory: Callable[[UsageMeter], StructuredLLM],
    on_result: Callable[[Evaluation], None] = lambda _: None,
) -> Evaluation:
    """One case at a time, so the limit is exact. `on_result` can save the work so far."""
    evaluation = Evaluation(model=model, prompt_ref=BRIEF_ANALYST.prompt.ref, results=[])
    llm = llm_factory(spend.meter())
    for case in cases:
        first = len(spend.calls)
        brief, answered_by = None, None
        try:
            answer = await execute(
                BRIEF_ANALYST, BriefAnalystInput(submission=case.submission), llm
            )
            outcome, brief, answered_by = "answered", answer.output, answer.model
        except AgentError as exc:
            outcome = exc.code.value
        except TransientLLMError:
            outcome = "service_unavailable"
        except BudgetExceededError:
            evaluation.stopped = "The next call could pass the money limit"
            outcome = "not_finished"
        except ProviderRejectedError as exc:
            evaluation.stopped = f"Anthropic refused the request ({exc})"
            outcome = "not_finished"
        calls = spend.calls[first:]
        if evaluation.stopped is None or calls:
            evaluation.results.append(
                CaseResult(
                    case_id=case.id,
                    outcome=outcome,
                    model=answered_by,
                    brief=brief,
                    checks=score(case, brief) if brief else {},
                    calls=len(calls),
                    cost_usd=sum(cost_usd(u) for u in calls),
                    seconds=sum(u.duration_ms for u in calls) / 1000,
                )
            )
            on_result(evaluation)
        if evaluation.stopped:
            break
    return evaluation
