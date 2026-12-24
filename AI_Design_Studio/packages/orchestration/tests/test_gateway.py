"""Runs the real Anthropic SDK against a fake HTTP server. No network, no key, no cost."""

import json
import os
from pathlib import Path
from typing import Any

import httpx2
import pytest
from anthropic import AsyncAnthropic, DefaultAsyncHttpxClient
from studio_agents import BRIEF_ANALYST, AgentError, AgentErrorCode, SchemaMismatchError
from studio_orchestration import (
    BudgetExceededError,
    ClaudeGateway,
    LLMUsage,
    ProviderRejectedError,
    RejectionCode,
    TransientLLMError,
    UsageMeter,
    create_client,
    has_credentials,
)
from studio_schemas import CreativeBrief

BRIEF = {
    "summary": "s",
    "audience": [{"name": "a", "needs": ["n"]}],
    "goals": ["g"],
    "primary_call_to_action": "Go",
    "tone": ["warm"],
    "sections": [{"name": "Hero", "purpose": "p"}],
    "assumptions": [],
    "open_questions": [],
}


class Setup:
    def __init__(
        self, status: int = 200, response_headers: dict[str, str] | None = None, **message: Any
    ) -> None:
        self.sent: list[dict[str, Any]] = []
        self.headers: Any = None
        self.usage: list[LLMUsage] = []
        self.over_budget = False
        body = {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-6",
            "content": [{"type": "text", "text": json.dumps(BRIEF)}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 100, "output_tokens": 50, "cache_read_input_tokens": 900},
        } | message

        def respond(request: httpx2.Request) -> httpx2.Response:
            self.sent.append(json.loads(request.content))
            self.headers = request.headers
            return httpx2.Response(status, json=body, headers=response_headers)

        async def check() -> None:
            if self.over_budget:
                raise BudgetExceededError

        async def record(usage: LLMUsage) -> None:
            self.usage.append(usage)

        client = AsyncAnthropic(
            api_key="test",
            max_retries=0,
            http_client=DefaultAsyncHttpxClient(transport=httpx2.MockTransport(respond)),
        )
        self.meter = UsageMeter(check_budget=check, record=record)
        self.gateway = ClaudeGateway(client, model="claude-opus-5-6", meter=self.meter)

    async def call(self) -> CreativeBrief:
        result = await self.gateway.generate(
            agent="brief_analyst",
            prompt=BRIEF_ANALYST.prompt,
            user_content="{}",
            output_model=CreativeBrief,
            effort="medium",
            max_tokens=1000,
        )
        return result.output


async def test_request_shape_and_metering() -> None:
    setup = Setup()
    assert (await setup.call()).primary_call_to_action == "Go"
    sent = setup.sent[0]
    assert sent["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert sent["output_config"]["effort"] == "medium"
    assert sent["output_config"]["format"]["schema"]["additionalProperties"] is False
    assert sent["fallbacks"] == "default"
    assert "server-side-fallback" in setup.headers["anthropic-beta"]
    assert not {"temperature", "top_p", "tools"} & set(sent)
    usage = setup.usage[0]
    assert (usage.input_tokens, usage.output_tokens, usage.cache_read_tokens) == (100, 50, 900)


@pytest.mark.parametrize(
    ("message", "code"),
    [
        ({"stop_reason": "refusal", "content": []}, AgentErrorCode.REFUSED),
        ({"stop_reason": "max_tokens"}, AgentErrorCode.TRUNCATED),
        ({"content": [{"type": "text", "text": "{not json"}]}, AgentErrorCode.OUTPUT_INVALID),
        ({"content": [{"type": "text", "text": '{"summary": 1}'}]}, AgentErrorCode.OUTPUT_INVALID),
        ({"stop_reason": "schema_enforcement_failed"}, AgentErrorCode.OUTPUT_INVALID),
        ({"content": []}, AgentErrorCode.OUTPUT_INVALID),
        (
            {"content": [{"type": "text", "text": json.dumps(BRIEF | {"summary": "a\x00b"})}]},
            AgentErrorCode.OUTPUT_INVALID,
        ),
    ],
)
async def test_unusable_answers_are_refused_but_still_metered(
    message: dict[str, Any], code: AgentErrorCode
) -> None:
    setup = Setup(**message)
    with pytest.raises(AgentError) as caught:
        await setup.call()
    assert caught.value.code is code
    assert len(setup.usage) == 1


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (429, TransientLLMError),
        (529, TransientLLMError),
        (500, TransientLLMError),
        (400, ProviderRejectedError),
        (401, ProviderRejectedError),
    ],
)
async def test_provider_errors_are_classified(status: int, error: type[Exception]) -> None:
    setup = Setup(status, type="error", error={"type": "api_error", "message": "x"})
    with pytest.raises(error):
        await setup.call()


async def test_an_over_long_answer_says_what_to_fix_without_quoting_it() -> None:
    answer = BRIEF | {
        "summary": "SECRET" * 250,
        "tone": ["warm"] * 6,
        "sections": [{"name": "SECRET" * 25, "purpose": "p"}],
    }
    setup = Setup(content=[{"type": "text", "text": json.dumps(answer)}])
    with pytest.raises(SchemaMismatchError) as caught:
        await setup.call()
    assert caught.value.problems == (
        "summary: String should have at most 1200 characters, not 1500",
        "tone: List should have at most 5 items after validation, not 6",
        "sections.0.name: String should have at most 120 characters, not 150",
    )
    assert repr(caught.value) == "SchemaMismatchError('Output does not match its schema')"


async def test_a_very_broken_answer_gives_a_short_list() -> None:
    answer = BRIEF | {"sections": [{"name": "", "purpose": ""}] * 14}
    setup = Setup(content=[{"type": "text", "text": json.dumps(answer)}])
    with pytest.raises(SchemaMismatchError) as caught:
        await setup.call()
    assert len(caught.value.problems) == 20


async def test_a_refusal_keeps_its_category_and_drops_the_explanation() -> None:
    details = {"type": "refusal", "category": "cyber", "explanation": "about the client"}
    setup = Setup(stop_reason="refusal", content=[], stop_details=details)
    with pytest.raises(AgentError) as caught:
        await setup.call()
    assert caught.value.refusal_category == "cyber"
    assert "client" not in repr(caught.value)


@pytest.mark.parametrize(
    ("header", "seconds"),
    [("120", 120), ("0.5", 0.5), ("0", None), ("-1", None), ("nan", None), ("soon", None)],
)
async def test_the_wait_anthropic_asks_for_is_kept(header: str, seconds: float | None) -> None:
    setup = Setup(429, {"retry-after": header})
    with pytest.raises(TransientLLMError) as caught:
        await setup.call()
    assert caught.value.retry_after == seconds


@pytest.mark.parametrize(
    ("status", "kind", "message", "code"),
    [
        (429, "rate_limit_error", "x", "enforced_spend_limit_reached"),
        (429, "rate_limit_error", "x", "contract_spend_limit_reached"),
        (400, "invalid_request_error", "You have reached your specified API usage limits.", None),
        (
            400,
            "invalid_request_error",
            "You have reached your specified workspace API usage limits. Access resumes later.",
            None,
        ),
    ],
)
async def test_every_spending_limit_is_reported_as_one(
    status: int, kind: str, message: str, code: str | None
) -> None:
    error = {"type": kind, "message": message, "details": {"error_code": code} if code else None}
    setup = Setup(status, type="error", error=error)
    with pytest.raises(ProviderRejectedError) as caught:
        await setup.call()
    assert caught.value.code is RejectionCode.SPEND_LIMIT


@pytest.mark.parametrize(
    "body",
    [
        {"error": {"type": "invalid_request_error", "message": "max_tokens: too large"}},
        {"error": {"type": "invalid_request_error", "message": None}},
        {"error": "You have reached your specified API usage limits"},
    ],
)
async def test_any_other_bad_request_is_a_plain_rejection(body: dict[str, Any]) -> None:
    setup = Setup(400, **body)
    with pytest.raises(ProviderRejectedError) as caught:
        await setup.call()
    assert caught.value.code is RejectionCode.REJECTED


@pytest.fixture
def no_sign_in(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in [n for n in os.environ if n.startswith("ANTHROPIC_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("HOME", str(tmp_path))  # Where `ant auth login` keeps its sign-in.
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)


@pytest.mark.usefixtures("no_sign_in")
async def test_without_a_key_nothing_is_sent() -> None:
    client = create_client(api_key=None, base_url=None)
    assert not has_credentials(client)
    setup = Setup()
    setup.gateway = ClaudeGateway(client, model="claude-opus-5-6", meter=setup.meter)
    with pytest.raises(ProviderRejectedError) as caught:
        await setup.call()
    assert caught.value.code is RejectionCode.KEY_MISSING


@pytest.mark.usefixtures("no_sign_in")
def test_only_the_run_queue_retries() -> None:
    client = create_client(api_key="test", base_url=None)
    assert has_credentials(client)
    assert client.max_retries == 0
    assert str(client.base_url) == "https://api.anthropic.com"


async def test_no_request_is_made_over_budget() -> None:
    setup = Setup()
    setup.over_budget = True
    with pytest.raises(BudgetExceededError):
        await setup.call()
    assert setup.sent == []
