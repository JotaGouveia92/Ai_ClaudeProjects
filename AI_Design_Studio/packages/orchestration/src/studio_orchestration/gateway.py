"""The only module that talks to Anthropic."""

import json
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from typing import Protocol

import anthropic
from anthropic import AsyncAnthropic
from pydantic import ValidationError
from studio_agents import AgentError, AgentErrorCode, Effort, Generation
from studio_observability import get_logger, tracer
from studio_prompts import Prompt
from studio_schemas import Contract

log = get_logger(__name__)
_tracer = tracer(__name__)

FALLBACK_BETA = "server-side-fallback-2026-07-01"
_RETRYABLE_STATUS = {408, 409, 429}


class TransientLLMError(Exception):
    """Worth trying again later: rate limits, overload, network trouble."""


class ProviderRejectedError(Exception):
    """The request or credentials were refused. Retrying cannot help."""


class BudgetExceededError(Exception):
    """The organization has used its monthly token allowance."""


class _TokenCounts(Protocol):
    @property
    def input_tokens(self) -> int: ...
    @property
    def output_tokens(self) -> int: ...
    @property
    def cache_read_input_tokens(self) -> int | None: ...
    @property
    def cache_creation_input_tokens(self) -> int | None: ...


@dataclass(frozen=True, slots=True)
class LLMUsage:
    agent: str
    model: str
    prompt_ref: str
    stop_reason: str | None
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_write_tokens: int
    duration_ms: int


@dataclass(frozen=True, slots=True)
class UsageMeter:
    """Bound to one run, so the gateway never handles tenant ids."""

    check_budget: Callable[[], Awaitable[None]]
    record: Callable[[LLMUsage], Awaitable[None]]


class ClaudeGateway:
    """Implements `studio_agents.StructuredLLM`."""

    def __init__(self, client: AsyncAnthropic, *, model: str, meter: UsageMeter) -> None:
        self._client = client
        self._model = model
        self._meter = meter

    async def generate[OutT: Contract](
        self,
        *,
        agent: str,
        prompt: Prompt,
        user_content: str,
        output_model: type[OutT],
        effort: Effort,
        max_tokens: int,
    ) -> Generation[OutT]:
        await self._meter.check_budget()
        with _tracer.start_as_current_span(f"agent {agent}") as span:
            # Metadata only. Prompts and outputs are client content and stay out of traces.
            span.set_attribute("gen_ai.request.model", self._model)
            span.set_attribute("studio.prompt_ref", prompt.ref)
            started = time.monotonic()
            try:
                response = await self._client.beta.messages.create(
                    model=self._model,
                    max_tokens=max_tokens,
                    # The system prompt is the stable prefix, so it is what gets cached.
                    system=[
                        {
                            "type": "text",
                            "text": prompt.text,
                            "cache_control": {"type": "ephemeral"},
                        }
                    ],
                    messages=[{"role": "user", "content": user_content}],
                    output_config={
                        "effort": effort,
                        "format": {
                            "type": "json_schema",
                            "schema": anthropic.transform_schema(output_model),
                        },
                    },
                    # If a safety classifier declines, Anthropic retries on a permitted model.
                    fallbacks="default",
                    betas=[FALLBACK_BETA],
                )
            except anthropic.APIConnectionError as exc:
                raise TransientLLMError(type(exc).__name__) from exc
            except anthropic.APIStatusError as exc:
                log.warning("claude_api_error", status=exc.status_code, request_id=exc.request_id)
                if exc.status_code in _RETRYABLE_STATUS or exc.status_code >= 500:
                    raise TransientLLMError(type(exc).__name__) from exc
                raise ProviderRejectedError(type(exc).__name__) from exc

            # After a fallback, top-level usage covers only the attempt that answered.
            attempts: Sequence[_TokenCounts] = response.usage.iterations or [response.usage]
            usage = LLMUsage(
                agent=agent,
                model=response.model,
                prompt_ref=prompt.ref,
                stop_reason=response.stop_reason,
                input_tokens=sum(a.input_tokens for a in attempts),
                output_tokens=sum(a.output_tokens for a in attempts),
                cache_read_tokens=sum(a.cache_read_input_tokens or 0 for a in attempts),
                cache_write_tokens=sum(a.cache_creation_input_tokens or 0 for a in attempts),
                duration_ms=round((time.monotonic() - started) * 1000),
            )
            # Recorded before the output is judged: an unusable answer was still paid for.
            await self._meter.record(usage)
            span.set_attribute("gen_ai.response.model", usage.model)
            span.set_attribute("gen_ai.usage.input_tokens", usage.input_tokens)
            span.set_attribute("gen_ai.usage.output_tokens", usage.output_tokens)
            log.info(
                "agent_call",
                agent=agent,
                model=usage.model,
                stop_reason=usage.stop_reason,
                duration_ms=usage.duration_ms,
            )

        match response.stop_reason:
            case "end_turn":
                pass
            case "refusal":
                raise AgentError(AgentErrorCode.REFUSED, "Declined by a safety classifier")
            case "max_tokens":
                raise AgentError(AgentErrorCode.TRUNCATED, "Output hit the token limit")
            case "schema_enforcement_failed":
                raise TransientLLMError("schema_enforcement_failed")
            case other:
                raise AgentError(AgentErrorCode.OUTPUT_INVALID, f"Unexpected stop reason {other}")

        text = next((b.text for b in reversed(response.content) if b.type == "text"), "")
        try:
            output = output_model.model_validate(json.loads(text))
        except (json.JSONDecodeError, ValidationError) as exc:
            # The exception text can quote client content, so it is not passed on.
            raise AgentError(
                AgentErrorCode.OUTPUT_INVALID, "Output does not match its schema"
            ) from exc
        return Generation(output=output, model=response.model)
