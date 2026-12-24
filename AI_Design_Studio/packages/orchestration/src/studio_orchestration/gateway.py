"""The only module that talks to Anthropic."""

import json
import math
import re
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

import anthropic
from anthropic import AsyncAnthropic
from anthropic.lib.credentials import WorkloadIdentityError
from pydantic import ValidationError
from studio_agents import AgentError, AgentErrorCode, Effort, Generation, SchemaMismatchError
from studio_observability import get_logger, tracer
from studio_prompts import Prompt
from studio_schemas import Contract

log = get_logger(__name__)
_tracer = tracer(__name__)

FALLBACK_BETA = "server-side-fallback-2026-07-01"
_RETRYABLE_STATUS = {408, 409, 429}
# Anthropic's own limits come with a code.
_SPEND_LIMIT_CODES = {"enforced_spend_limit_reached", "contract_spend_limit_reached"}
# A limit the owner set comes as a 400 without a code, and only its message tells it apart.
# https://platform.claude.com/docs/en/api/rate-limits#setting-your-own-spend-limit
_OWN_SPEND_LIMIT = re.compile(r"You have reached your specified (workspace )?API usage limits")
_MAX_REPORTED_PROBLEMS = 20


class TransientLLMError(Exception):
    """Worth trying again later: rate limits, overload, network trouble."""

    def __init__(self, message: str = "", *, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after  # Seconds Anthropic asked us to wait, if it said.


class RejectionCode(StrEnum):
    KEY_MISSING = "ai_key_missing"
    SPEND_LIMIT = "ai_spend_limit_reached"
    REJECTED = "ai_provider_rejected"


class ProviderRejectedError(Exception):
    """The request or credentials were refused. Retrying cannot help."""

    def __init__(self, message: str = "", *, code: RejectionCode = RejectionCode.REJECTED) -> None:
        super().__init__(message)
        self.code = code


class BudgetExceededError(Exception):
    """The organization has used its monthly token allowance."""


class DraftLimitError(Exception):
    """This draft has already used every answer it may pay for."""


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


def create_client(*, api_key: str | None, base_url: str | None) -> AsyncAnthropic:
    """The run queue does the retrying: it waits without holding a worker, and is recorded.

    A sign-in from `ant auth login` keeps one SDK retry, which renews an expired token.
    """
    if api_key:
        return AsyncAnthropic(api_key=api_key, base_url=base_url, max_retries=0)
    return AsyncAnthropic(base_url=base_url, max_retries=1)


def has_credentials(client: AsyncAnthropic) -> bool:
    return bool(client.api_key or client.auth_token or client.credentials)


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
        if not has_credentials(self._client):
            raise ProviderRejectedError("no credentials", code=RejectionCode.KEY_MISSING)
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
                log.warning(
                    "claude_api_error",
                    status=exc.status_code,
                    error_code=exc.error_code,
                    request_id=exc.request_id,
                )
                if _is_spend_limit(exc):
                    raise ProviderRejectedError(
                        type(exc).__name__, code=RejectionCode.SPEND_LIMIT
                    ) from exc
                if exc.status_code in _RETRYABLE_STATUS or exc.status_code >= 500:
                    raise TransientLLMError(
                        type(exc).__name__,
                        retry_after=_seconds(exc.response.headers.get("retry-after")),
                    ) from exc
                raise ProviderRejectedError(type(exc).__name__) from exc
            except (anthropic.CredentialsError, WorkloadIdentityError) as exc:
                # A sign-in that expired or cannot be read.
                raise ProviderRejectedError(
                    type(exc).__name__, code=RejectionCode.KEY_MISSING
                ) from exc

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
                details = response.stop_details
                # The category only. The explanation could describe what the client wrote.
                category = details.category if details and details.type == "refusal" else None
                log.warning("agent_refused", agent=agent, category=category)
                raise AgentError(
                    AgentErrorCode.REFUSED,
                    "Declined by a safety classifier",
                    refusal_category=category,
                )
            case "max_tokens":
                raise AgentError(AgentErrorCode.TRUNCATED, "Output hit the token limit")
            case "schema_enforcement_failed":
                raise SchemaMismatchError(["The answer did not follow the required JSON schema."])
            case other:
                raise AgentError(AgentErrorCode.OUTPUT_INVALID, f"Unexpected stop reason {other}")

        text = next((b.text for b in reversed(response.content) if b.type == "text"), "")
        try:
            output = output_model.model_validate(json.loads(text))
        except json.JSONDecodeError as exc:
            raise SchemaMismatchError(["The answer was not one complete JSON object."]) from exc
        except ValidationError as exc:
            # Claude's API does not enforce text lengths or list maximums, so this is where an
            # answer over a limit is caught.
            raise SchemaMismatchError(_describe(exc)) from exc
        return Generation(output=output, model=response.model)


def _describe(error: ValidationError) -> list[str]:
    """Where each problem is and what the limit is, without quoting the answer."""
    problems = []
    for item in error.errors(include_url=False)[:_MAX_REPORTED_PROBLEMS]:
        where = ".".join(str(part) for part in item["loc"]) or "answer"
        actual = f", not {len(item['input'])}" if item["type"] == "string_too_long" else ""
        problems.append(f"{where}: {item['msg']}{actual}")
    return problems


def _is_spend_limit(error: anthropic.APIStatusError) -> bool:
    if error.error_code in _SPEND_LIMIT_CODES:
        return True
    if error.status_code != 400 or not isinstance(error.body, dict):
        return False
    detail = error.body.get("error")
    message = detail.get("message") if isinstance(detail, dict) else None
    return isinstance(message, str) and _OWN_SPEND_LIMIT.match(message) is not None


def _seconds(header: str | None) -> float | None:
    try:
        seconds = float(header or "")
    except ValueError:
        return None
    return seconds if math.isfinite(seconds) and seconds > 0 else None
