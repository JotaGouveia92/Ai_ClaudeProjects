"""Runs the real Anthropic SDK against a fake HTTP server. No network, no key, no cost."""

import json
from typing import Any

import httpx2
import pytest
from anthropic import AsyncAnthropic, DefaultAsyncHttpxClient
from studio_agents import BRIEF_ANALYST, AgentError, AgentErrorCode
from studio_orchestration import (
    BudgetExceededError,
    ClaudeGateway,
    LLMUsage,
    ProviderRejectedError,
    TransientLLMError,
    UsageMeter,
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
    def __init__(self, status: int = 200, **message: Any) -> None:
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
            return httpx2.Response(status, json=body)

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
        self.gateway = ClaudeGateway(
            client, model="claude-opus-5-6", meter=UsageMeter(check_budget=check, record=record)
        )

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


async def test_no_request_is_made_over_budget() -> None:
    setup = Setup()
    setup.over_budget = True
    with pytest.raises(BudgetExceededError):
        await setup.call()
    assert setup.sent == []
