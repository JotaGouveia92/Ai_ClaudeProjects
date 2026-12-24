"""Turns results into a page a person can read and score."""

from studio_evaluation.cases import EvaluationCase
from studio_evaluation.run import CaseResult, Evaluation
from studio_evaluation.scoring import CHECKS

QUALITY_QUESTIONS = (
    "Faithful: says only what the client said, and marks its guesses",
    "Useful: a designer could start from it without calling the client",
    "Audience: needs that matter on this page, not generic ones",
    "Page: one clear action, and sections in an order that makes sense",
    "Voice: natural in its language, and specific to this business",
)


def summarize(evaluation: Evaluation, total_cases: int) -> str:
    results = evaluation.results
    judged = [r for r in results if r.outcome not in ("service_unavailable", "not_finished")]
    answered = [r for r in judged if r.outcome == "answered"]
    clean = [r for r in answered if not any(r.checks.values())]
    spent, calls = sum(r.cost_usd for r in results), sum(r.calls for r in results)
    seconds = sorted(r.seconds for r in answered)
    lines = [
        f"- Model: {evaluation.model}, prompt {evaluation.prompt_ref}",
        f"- Briefs run: {len(results)} of {total_cases}",
        f"- Usable answers: {len(answered)} of {len(judged)}",
        f"- Passed every automatic check: {len(clean)} of {len(judged)}",
        f"- Needed a correction: {sum(r.calls > 1 for r in judged)}",
        f"- Cost: ${spent:.2f} for {calls} calls",
    ]
    if seconds:
        middle = seconds[len(seconds) // 2]
        lines.append(f"- Time per brief: {middle:.0f} s typical, {seconds[-1]:.0f} s slowest")
    for name in CHECKS:
        failed = [r.case_id for r in answered if r.checks.get(name)]
        lines.append(f"- {name}: {len(answered) - len(failed)} of {len(answered)}")
    if evaluation.stopped:
        lines.append(f"- **Stopped early:** {evaluation.stopped}")
    return "\n".join(lines)


def render(evaluation: Evaluation, cases: dict[str, EvaluationCase]) -> str:
    parts = [
        "# Brief analyst evaluation",
        summarize(evaluation, len(cases)),
        "Score each brief from 1 (unusable) to 5 (I would send it to a designer as it is).",
    ]
    parts += [_section(result, cases[result.case_id]) for result in evaluation.results]
    return "\n\n".join(parts) + "\n"


def _section(result: CaseResult, case: EvaluationCase) -> str:
    given = case.submission
    lines = [
        f"## {case.id}",
        f"*{case.purpose}*",
        "### What the client wrote",
        _quote(given.description),
        f"Goal: {given.goal}",
        f"Audience: {given.audience or 'not given'}",
        f"### Result: {result.outcome}",
        f"{result.calls} calls, ${result.cost_usd:.3f}, {result.seconds:.0f} s",
    ]
    problems = [f"- {name}: {reason}" for name, reason in result.checks.items() if reason]
    if problems:
        lines += ["Look at:", "\n".join(problems)]
    if (brief := result.brief) is None:
        return "\n\n".join(lines)
    lines += [
        "### The brief",
        brief.summary,
        f"Call to action: **{brief.primary_call_to_action}**",
        f"Tone: {', '.join(brief.tone)}",
        _list("Goals", brief.goals),
        _list("Audience", [f"{a.name}: {'; '.join(a.needs)}" for a in brief.audience]),
        _list("Sections", [f"{s.name}: {s.purpose}" for s in brief.sections]),
        _list("Assumptions", brief.assumptions),
        _list("Questions for the client", brief.open_questions),
        "### Your score",
        "| Question | 1 to 5 | Notes |\n| --- | --- | --- |\n"
        + "\n".join(f"| {question} | | |" for question in QUALITY_QUESTIONS),
    ]
    return "\n\n".join(lines)


def _list(title: str, items: list[str]) -> str:
    return f"{title}:\n\n" + ("\n".join(f"- {item}" for item in items) or "- none")


def _quote(text: str) -> str:
    return "\n".join(f"> {line}" for line in text.splitlines())
