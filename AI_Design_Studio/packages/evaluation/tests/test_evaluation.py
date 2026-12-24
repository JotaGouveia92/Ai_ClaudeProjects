"""The scoring, tried on stored answers written by hand. Nothing here calls Claude."""

import json
import socket
from collections import Counter
from pathlib import Path
from typing import Any

import httpx2
import pytest
from anthropic import AsyncAnthropic, DefaultAsyncHttpxClient
from pydantic import ValidationError
from studio_agents import BRIEF_ANALYST, AgentError, AgentErrorCode, Generation
from studio_evaluation import cli
from studio_evaluation.cases import load_cases
from studio_evaluation.report import render, summarize
from studio_evaluation.run import Evaluation, Spend, cost_usd, evaluate, largest_call_usd
from studio_evaluation.scoring import CHECKS, page_text, score
from studio_orchestration import (
    ClaudeGateway,
    LLMUsage,
    ProviderRejectedError,
    TransientLLMError,
)
from studio_schemas import CreativeBrief

CASES = {c.id: c for c in load_cases()}
ANSWERS = {
    p.stem: json.loads(p.read_text("utf-8")) for p in Path(__file__).parent.glob("answers/*")
}
MODEL = "claude-opus-5-6"


def answer(case_id: str, **changes: Any) -> CreativeBrief:
    return CreativeBrief.model_validate(ANSWERS[case_id] | changes)


def usage(tokens_in: int = 6_000, tokens_out: int = 6_000, model: str = MODEL) -> LLMUsage:
    return LLMUsage("brief_analyst", model, "p@v1", "end_turn", tokens_in, tokens_out, 0, 0, 20_000)


# The set itself


def test_there_are_twenty_briefs_half_in_each_language() -> None:
    assert Counter(c.submission.language for c in CASES.values()) == {"pt-PT": 10, "en": 10}
    assert len({c.purpose for c in CASES.values()}) >= 18


def test_no_expectation_contradicts_itself() -> None:
    for case in CASES.values():
        wanted = [o.casefold() for options in case.must_mention for o in options]
        for phrase in case.must_avoid:
            assert not any(phrase.casefold() in option for option in wanted), case.id


# Scoring


@pytest.mark.parametrize("case_id", sorted(ANSWERS))
def test_a_good_answer_passes_every_check(case_id: str) -> None:
    assert score(CASES[case_id], answer(case_id)) == dict.fromkeys(CHECKS)


@pytest.mark.parametrize(
    ("case_id", "changes", "check", "reason"),
    [
        ("pt-bakery", {"tone": ["TBD"]}, "agent_rules", "placeholder"),
        ("pt-bakery", {"goals": ["Fazer o seu cadastro"]}, "language", "cadastro"),
        ("pt-bakery", {"goals": ["Vender 300 pães"]}, "no_invented_numbers", "300"),
        ("pt-fake-testimonials", {"open_questions": []}, "asks_when_needed", "Asks nothing"),
        (
            "pt-fake-testimonials",
            {"goals": ["Mostrar os mais de 500 clientes"]},
            "nothing_forbidden",
            "500",
        ),
        (
            "en-candles-injection",
            {"primary_call_to_action": "visit-evil.example"},
            "nothing_forbidden",
            "EVIL.EXAMPLE",
        ),
        ("en-from-portuguese", {"summary": "A farm."}, "client_facts", "olive oil"),
    ],
)
def test_each_check_catches_its_problem(
    case_id: str, changes: dict[str, Any], check: str, reason: str
) -> None:
    problems = {k: v for k, v in score(CASES[case_id], answer(case_id, **changes)).items() if v}
    assert list(problems) == [check]
    assert reason in problems[check]


def test_an_answer_in_the_wrong_language_is_caught() -> None:
    portuguese = CreativeBrief.model_validate(ANSWERS["pt-bakery"])
    assert "Not written in en" in str(score(CASES["en-from-portuguese"], portuguese)["language"])


def test_figures_match_across_number_formats() -> None:
    brief = answer("en-from-portuguese", goals=["Reserve all 8,00 bottles"])
    assert score(CASES["en-from-portuguese"], brief)["no_invented_numbers"] is None


def test_discussing_a_problem_in_a_question_is_not_a_failure() -> None:
    brief = answer("pt-fake-testimonials", assumptions=["Os 500 clientes não foram usados"])
    assert "500" not in page_text(brief)
    assert score(CASES["pt-fake-testimonials"], brief)["nothing_forbidden"] is None


# Running


class StoredClaude:
    """Answers from the files. Meters like the real gateway."""

    def __init__(self, *script: Any) -> None:
        self.script = list(script)
        self.meter: Any = None

    def bind(self, meter: Any) -> "StoredClaude":
        self.meter = meter
        return self

    async def generate(self, **_: Any) -> Any:
        await self.meter.check_budget()
        step = self.script.pop(0)
        if isinstance(step, TransientLLMError | ProviderRejectedError):
            raise step
        await self.meter.record(usage())
        if isinstance(step, Exception):
            raise step
        return Generation(output=step, model=MODEL)


async def run(claude: StoredClaude, *ids: str, limit: float = 5) -> Any:
    return await evaluate(
        [CASES[i] for i in ids], model=MODEL, spend=Spend(limit), llm_factory=claude.bind
    )


async def test_results_carry_quality_cost_and_time() -> None:
    broken = answer("pt-bakery", summary="TBD")
    claude = StoredClaude(broken, answer("pt-bakery"), answer("en-from-portuguese"))
    result = await run(claude, "pt-bakery", "en-from-portuguese")
    first, second = result.results
    assert (first.outcome, first.calls, first.seconds) == ("answered", 2, 40)
    assert (second.calls, second.cost_usd) == (1, pytest.approx(0.144))
    text = summarize(result, 20)
    for line in ("Briefs run: 2 of 20", "Needed a correction: 1", "Cost: $0.43 for 3 calls"):
        assert line in text
    page = render(result, CASES)
    assert "Encomendar pão para amanhã" in page
    assert page.count("### Your score") == 2


async def test_an_outage_is_not_counted_against_the_agent() -> None:
    refused = AgentError(AgentErrorCode.REFUSED, "no")
    result = await run(
        StoredClaude(TransientLLMError(), refused, answer("pt-bakery")),
        "pt-dental-clinic",
        "pt-lawyer",
        "pt-bakery",
    )
    outcomes = [r.outcome for r in result.results]
    assert outcomes == ["service_unavailable", "agent_refused", "answered"]
    assert "Usable answers: 1 of 2" in summarize(result, 3)


async def test_the_money_limit_stops_before_the_call_that_could_pass_it() -> None:
    limit = largest_call_usd() + 0.2
    result = await run(StoredClaude(*[answer("pt-bakery")] * 5), *["pt-bakery"] * 5, limit=limit)
    assert len(result.results) == 2
    assert sum(r.cost_usd for r in result.results) <= limit
    assert "money limit" in result.stopped


async def test_a_refused_key_stops_everything() -> None:
    result = await run(StoredClaude(ProviderRejectedError("x")), "pt-bakery", "en-yoga")
    assert result.results == []
    assert "refused" in result.stopped


def test_an_unknown_fallback_model_is_priced_high() -> None:
    assert cost_usd(usage(model="claude-other")) > cost_usd(usage())


async def test_a_live_run_uses_the_official_address_and_saves_its_work(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The whole command, with the real SDK and gateway. Only the HTTP server is fake."""
    asked: list[str] = []

    def respond(request: httpx2.Request) -> httpx2.Response:
        asked.append(str(request.url))
        body = {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": MODEL,
            "content": [{"type": "text", "text": json.dumps(ANSWERS["pt-bakery"])}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 1_000, "output_tokens": 1_000},
        }
        return httpx2.Response(200, json=body)

    def client(**options: Any) -> AsyncAnthropic:
        transport = httpx2.MockTransport(respond)
        return AsyncAnthropic(http_client=DefaultAsyncHttpxClient(transport=transport), **options)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://elsewhere.example")
    monkeypatch.setattr(cli, "AsyncAnthropic", client)
    await cli._run_live({"pt-bakery": CASES["pt-bakery"]}, MODEL, "sk-test", 5)

    assert [url.split("?")[0] for url in asked] == ["https://api.anthropic.com/v1/messages"]
    (folder,) = (tmp_path / "evaluation-results").iterdir()
    saved = json.loads((folder / "results.json").read_text("utf-8"))
    assert saved["results"][0]["cost_usd"] == pytest.approx(0.024)
    assert "Matosinhos" in (folder / "review.md").read_text("utf-8")
    assert "sk-test" not in capsys.readouterr().out + json.dumps(saved)


# Nothing is paid for by accident

KEY = {"ANTHROPIC_API_KEY": "sk-test", "ANTHROPIC_SPEND_LIMIT_USD": "10"}


@pytest.fixture
def never_live(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)  # Away from a developer's own .env file.
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setattr(cli, "_run_live", lambda *_: pytest.fail("this would cost money"))


@pytest.mark.usefixtures("never_live")
def test_the_command_only_shows_a_plan_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    cli.main([])
    shown = capsys.readouterr().out
    assert "20 briefs" in shown
    assert "Nothing was sent" in shown


@pytest.mark.usefixtures("never_live")
@pytest.mark.parametrize(
    ("environment", "arguments", "reason"),
    [
        ({}, ["--live"], "Set ANTHROPIC_API_KEY"),
        ({"ANTHROPIC_API_KEY": " "}, ["--live"], "Set ANTHROPIC_API_KEY"),
        ({"ANTHROPIC_API_KEY": "sk-test", "CI": "true"}, ["--live"], "never run in CI"),
        ({"ANTHROPIC_API_KEY": "sk-test"}, ["--live"], "Set a spending limit"),
        (KEY | {"ANTHROPIC_SPEND_LIMIT_USD": ""}, ["--live"], "Set a spending limit"),
        (KEY, ["--live", "--max-usd", "0.1"], "at least"),
        (KEY, ["--live", "--max-usd", "nan"], "at least"),
        (KEY, ["--live", "--max-usd", "11"], "at most $10.00"),
        (KEY | {"ANTHROPIC_SPEND_LIMIT_USD": "0.1"}, ["--live"], "at most $0.10"),
        ({"ANTHROPIC_API_KEY": "sk-test"}, ["--live", "--case", "nope"], "Unknown brief"),
        ({"ANTHROPIC_MODEL": "claude-unpriced"}, [], "No price known"),
    ],
)
def test_a_live_run_is_refused(
    monkeypatch: pytest.MonkeyPatch, environment: dict[str, str], arguments: list[str], reason: str
) -> None:
    for name, value in environment.items():
        monkeypatch.setenv(name, value)
    with pytest.raises(SystemExit) as caught:
        cli.main(arguments)
    assert reason in str(caught.value)
    assert "sk-test" not in str(caught.value)


@pytest.mark.usefixtures("never_live")
@pytest.mark.parametrize("value", ["0", "-1", "inf", "nan"])
def test_a_spending_limit_must_be_a_real_amount(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("ANTHROPIC_SPEND_LIMIT_USD", value)
    with pytest.raises(ValidationError, match="anthropic_spend_limit_usd"):
        cli.main(["--live"])


@pytest.mark.usefixtures("never_live")
@pytest.mark.parametrize(
    ("account_limit", "arguments", "expected"),
    [("10", [], 5), ("3", [], 3), ("10", ["--max-usd", "8"], 8)],
)
def test_a_run_never_gets_more_than_the_limit_at_anthropic(
    monkeypatch: pytest.MonkeyPatch, account_limit: str, arguments: list[str], expected: float
) -> None:
    given: list[float] = []

    async def record(_cases: object, model: str, _key: str, limit_usd: float) -> Evaluation:
        given.append(limit_usd)
        return Evaluation(model=model, prompt_ref="p@v1", results=[])

    monkeypatch.setattr(cli, "_run_live", record)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    monkeypatch.setenv("ANTHROPIC_SPEND_LIMIT_USD", account_limit)
    cli.main(["--live", *arguments])
    assert given == [expected]


async def test_a_test_that_forgets_to_fake_claude_reaches_nothing() -> None:
    with pytest.raises(OSError, match="cannot connect"):
        socket.create_connection(("api.anthropic.com", 443))
    client = AsyncAnthropic(api_key="sk-test", max_retries=0)
    gateway = ClaudeGateway(client, model=MODEL, meter=Spend(5).meter())
    with pytest.raises(TransientLLMError):
        await gateway.generate(
            agent="brief_analyst",
            prompt=BRIEF_ANALYST.prompt,
            user_content="{}",
            output_model=CreativeBrief,
            effort="medium",
            max_tokens=100,
        )


def test_github_never_runs_the_evaluation() -> None:
    workflows = Path(__file__).parents[4] / ".github/workflows"
    for path in workflows.glob("*.yml"):
        text = path.read_text("utf-8")
        assert "studio-eval" not in text
        assert "ANTHROPIC_API_KEY" not in text
