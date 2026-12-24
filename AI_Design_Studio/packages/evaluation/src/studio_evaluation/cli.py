"""`uv run studio-eval` shows the plan. Only `--live` calls Claude, and that costs money."""

import argparse
import asyncio
import os
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from anthropic import AsyncAnthropic
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from studio_agents import BRIEF_ANALYST
from studio_orchestration import ClaudeGateway

from studio_evaluation.cases import EvaluationCase, load_cases
from studio_evaluation.report import render, summarize
from studio_evaluation.run import PRICES, Evaluation, Spend, evaluate, largest_call_usd

RESULTS = Path("evaluation-results")
# A guess until the first live run: 6,000 tokens in and 6,000 out.
_ASSUMED_TOKENS = 6_000
_DEFAULT_LIMIT_USD = 5.0


class EvaluationSettings(BaseSettings):
    """The worker's own file, so the key stays in one place."""

    model_config = SettingsConfigDict(
        env_file="apps/worker/.env",
        env_ignore_empty=True,
        extra="ignore",
        hide_input_in_errors=True,
    )

    anthropic_api_key: SecretStr = SecretStr("")
    anthropic_model: str = "claude-opus-5-6"
    # The owner's statement of the limit set at Anthropic. Our code cannot look it up.
    anthropic_spend_limit_usd: float | None = Field(default=None, gt=0, allow_inf_nan=False)


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="studio-eval", description=__doc__)
    parser.add_argument("--live", action="store_true", help="call Claude and spend money")
    parser.add_argument(
        "--max-usd", type=float, help="money limit for this run (default: 5, or less)"
    )
    parser.add_argument("--case", action="append", metavar="ID", help="run only this brief")
    options = parser.parse_args(arguments)

    cases = {c.id: c for c in load_cases()}
    if unknown := set(options.case or ()) - set(cases):
        sys.exit(f"Unknown brief: {', '.join(sorted(unknown))}. Known: {', '.join(cases)}")
    if options.case:
        cases = {name: cases[name] for name in dict.fromkeys(options.case)}
    settings = EvaluationSettings()
    if (price := PRICES.get(settings.anthropic_model)) is None:
        sys.exit(f"No price known for {settings.anthropic_model}. Add it to PRICES in run.py.")

    account_limit = settings.anthropic_spend_limit_usd
    limit = options.max_usd
    if limit is None:
        limit = min(_DEFAULT_LIMIT_USD, account_limit or _DEFAULT_LIMIT_USD)

    expected = len(cases) * _ASSUMED_TOKENS * (price.input + price.output) / 1_000_000
    print(
        f"{len(cases)} briefs, {settings.anthropic_model}, prompt {BRIEF_ANALYST.prompt.ref}.\n"
        f"Estimated cost: ${expected:.2f}, or up to twice that if every answer needs a "
        f"correction.\nLimit: ${limit:.2f}."
    )
    if not options.live:
        print("Nothing was sent. Add --live to call Claude.")
        return
    if os.environ.get("CI"):
        sys.exit("Live runs cost money and never run in CI.")
    key = settings.anthropic_api_key.get_secret_value().strip()
    if not key:
        sys.exit("Set ANTHROPIC_API_KEY in apps/worker/.env first.")
    if account_limit is None:
        sys.exit(
            "Set a spending limit at Anthropic, then write the same amount in "
            "ANTHROPIC_SPEND_LIMIT_USD in apps/worker/.env."
        )
    # Written so that "nan", which is never less than anything, is refused too.
    if not largest_call_usd() <= limit <= account_limit:
        sys.exit(
            f"The limit for this run must be at least ${largest_call_usd():.2f}, the most one "
            f"call can cost, and at most ${account_limit:.2f}, your limit at Anthropic."
        )
    evaluation = asyncio.run(_run_live(cases, settings.anthropic_model, key, limit))
    if evaluation.stopped:
        sys.exit(1)


async def _run_live(
    cases: dict[str, EvaluationCase], model: str, key: str, limit_usd: float
) -> Evaluation:
    folder = RESULTS / datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)

    def save(evaluation: Evaluation) -> None:
        (folder / "results.json").write_text(evaluation.model_dump_json(indent=2), "utf-8")
        (folder / "review.md").write_text(render(evaluation, cases), "utf-8")
        last = evaluation.results[-1]
        print(f"{last.case_id}: {last.outcome}, ${last.cost_usd:.3f}")

    # Always Anthropic's own address, whatever ANTHROPIC_BASE_URL says.
    async with AsyncAnthropic(
        api_key=key, base_url="https://api.anthropic.com", max_retries=1
    ) as client:
        evaluation = await evaluate(
            cases.values(),
            model=model,
            spend=Spend(limit_usd),
            llm_factory=lambda meter: ClaudeGateway(client, model=model, meter=meter),
            on_result=save,
        )
    print(f"\n{summarize(evaluation, len(cases))}\n\nRead and score: {folder / 'review.md'}")
    return evaluation
