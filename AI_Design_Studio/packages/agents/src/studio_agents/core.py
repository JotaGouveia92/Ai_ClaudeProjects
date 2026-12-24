"""What an agent is, and the one way to run it.

An agent is data: a role, a typed input, a typed output, a versioned prompt and validation
rules. It has no access to a database, network or provider SDK. `execute` gives every agent the
same guarantees, so adding one never means re-implementing validation.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal, Protocol

from studio_prompts import Prompt, load_prompt
from studio_schemas import Contract

type Rule[InT: Contract, OutT: Contract] = Callable[[InT, OutT], str | None]
"""Checks what a JSON schema cannot. Returns a problem written for the agent to act on."""

type Effort = Literal["low", "medium", "high"]


@dataclass(frozen=True, slots=True)
class AgentSpec[InT: Contract, OutT: Contract]:
    name: str
    role: str
    input_model: type[InT]
    output_model: type[OutT]
    prompt_name: str
    prompt_version: int
    rules: tuple[Rule[InT, OutT], ...]
    effort: Effort = "medium"
    max_tokens: int = 16_000

    def __post_init__(self) -> None:
        if not self.rules:
            raise ValueError(f"Agent {self.name} needs at least one validation rule")

    @property
    def prompt(self) -> Prompt:
        return load_prompt(self.prompt_name, self.prompt_version)


@dataclass(frozen=True, slots=True)
class Generation[OutT: Contract]:
    output: OutT
    model: str


class StructuredLLM(Protocol):
    """The only thing an agent needs from the outside world."""

    async def generate[OutT: Contract](
        self,
        *,
        agent: str,
        prompt: Prompt,
        user_content: str,
        output_model: type[OutT],
        effort: Effort,
        max_tokens: int,
    ) -> Generation[OutT]: ...


class AgentErrorCode(StrEnum):
    OUTPUT_INVALID = "agent_output_invalid"
    REFUSED = "agent_refused"
    TRUNCATED = "agent_output_truncated"


class AgentError(Exception):
    """A result that must not be used. Retrying the same request is not expected to help."""

    def __init__(
        self, code: AgentErrorCode, message: str, *, refusal_category: str | None = None
    ) -> None:
        super().__init__(message)
        self.code = code
        self.refusal_category = refusal_category


class SchemaMismatchError(AgentError):
    """An answer that is not valid JSON or breaks its schema, such as a text over its limit.

    `problems` is written for the agent to act on. It stays out of the message, which LangGraph
    may store in checkpoints that have no row level security.
    """

    def __init__(self, problems: Sequence[str]) -> None:
        super().__init__(AgentErrorCode.OUTPUT_INVALID, "Output does not match its schema")
        self.problems = tuple(problems)


async def execute[InT: Contract, OutT: Contract](
    spec: AgentSpec[InT, OutT], payload: InT, llm: StructuredLLM
) -> Generation[OutT]:
    """Run an agent. It gets one chance to correct an answer that breaks its schema or a rule."""
    checked = spec.input_model.model_validate(payload.model_dump())
    request = checked.model_dump_json()
    problems: Sequence[str] = ()
    failure: AgentError
    for _attempt in range(2):
        content = request
        if problems:
            listed = "\n".join(f"- {p}" for p in problems)
            content = (
                f"{request}\n\nYour previous output was rejected by automatic checks. "
                f"Produce a complete new one that fixes these problems:\n{listed}"
            )
        try:
            result = await llm.generate(
                agent=spec.name,
                prompt=spec.prompt,
                user_content=content,
                output_model=spec.output_model,
                effort=spec.effort,
                max_tokens=spec.max_tokens,
            )
        except SchemaMismatchError as exc:
            problems, failure = exc.problems, exc
            continue
        problems = [p for rule in spec.rules if (p := rule(checked, result.output))]
        if not problems:
            return result
        failure = AgentError(AgentErrorCode.OUTPUT_INVALID, "; ".join(problems))
    raise failure
