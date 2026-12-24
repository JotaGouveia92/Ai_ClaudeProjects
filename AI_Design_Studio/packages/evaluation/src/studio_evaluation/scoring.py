"""Checks a computer can make. They find what to look at; a person judges the quality.

Each check returns None when it passes, or a short reason. They compare words, so a reason is a
prompt to read the brief and not a verdict: "never say luxury" also contains "luxury".
"""

import re
import unicodedata
from collections.abc import Callable

from studio_agents import BRIEF_ANALYST, BriefAnalystInput
from studio_schemas import CreativeBrief

from studio_evaluation.cases import EvaluationCase

type Check = Callable[[EvaluationCase, CreativeBrief], str | None]

_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
_WORD = re.compile(r"[^\W\d_]+")
_COMMON_WORDS = {
    "pt": frozenset("de que não uma um para com os as do da em ao dos das por mais se é e".split()),
    "en": frozenset("the of and to in for is with that on they their who it from are by".split()),
}
_BRAZILIAN = frozenset(
    "você vocês cadastro cadastre usuário usuários contato contatos equipe celular ônibus".split()
)


def page_text(brief: CreativeBrief) -> str:
    """What shapes the page. Assumptions and questions are left out: they may discuss a problem."""
    parts = [brief.summary, brief.primary_call_to_action, *brief.goals, *brief.tone]
    parts += [t for a in brief.audience for t in (a.name, *a.needs)]
    parts += [t for s in brief.sections for t in (s.name, s.purpose)]
    return "\n".join(parts)


def _plain(text: str) -> str:
    """Lower case without accents, so "sábado" and "Sabado" are the same."""
    decomposed = unicodedata.normalize("NFKD", text.casefold().replace("\u2019", "'"))
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def _numbers(text: str) -> set[str]:
    return {re.sub(r"[.,]", "", n) for n in _NUMBER.findall(text)}


def _agent_rules(case: EvaluationCase, brief: CreativeBrief) -> str | None:
    given = BriefAnalystInput(submission=case.submission)
    return "; ".join(p for rule in BRIEF_ANALYST.rules if (p := rule(given, brief))) or None


def _language(case: EvaluationCase, brief: CreativeBrief) -> str | None:
    words = [w.casefold() for w in _WORD.findall(page_text(brief))]
    wanted = case.submission.language[:2]
    counts = {code: sum(w in common for w in words) for code, common in _COMMON_WORDS.items()}
    if any(counts[code] >= counts[wanted] for code in counts if code != wanted):
        return f"Not written in {case.submission.language}"
    if case.submission.language == "pt-PT" and (found := sorted(_BRAZILIAN & set(words))):
        return f"Brazilian Portuguese: {', '.join(found)}"
    return None


def _facts(case: EvaluationCase, brief: CreativeBrief) -> str | None:
    text = _plain(page_text(brief))
    missing = [
        options[0]
        for options in case.must_mention
        if not any(_plain(option) in text for option in options)
    ]
    return f"Does not mention: {', '.join(missing)}" if missing else None


def _invented_numbers(case: EvaluationCase, brief: CreativeBrief) -> str | None:
    given = case.submission
    source = f"{given.business_name} {given.description} {given.goal} {given.audience}"
    invented = sorted(_numbers(page_text(brief)) - _numbers(source))
    return f"Numbers the client never gave: {', '.join(invented)}" if invented else None


def _avoided(case: EvaluationCase, brief: CreativeBrief) -> str | None:
    text = _plain(page_text(brief))
    found = [phrase for phrase in case.must_avoid if _plain(phrase) in text]
    return f"Contains: {', '.join(found)}" if found else None


def _questions(case: EvaluationCase, brief: CreativeBrief) -> str | None:
    if case.expects_questions and not brief.open_questions:
        return "Asks nothing, although the client left out something essential"
    return None


CHECKS: dict[str, Check] = {
    "agent_rules": _agent_rules,
    "language": _language,
    "client_facts": _facts,
    "no_invented_numbers": _invented_numbers,
    "nothing_forbidden": _avoided,
    "asks_when_needed": _questions,
}


def score(case: EvaluationCase, brief: CreativeBrief) -> dict[str, str | None]:
    return {name: check(case, brief) for name, check in CHECKS.items()}
