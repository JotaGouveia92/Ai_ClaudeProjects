"""Answers agents on this computer, without a model, a key, a network or a cost.

It rearranges the text it is given, so it shows that a workflow and its rules work. It says
nothing about the quality real Claude would reach. See docs/adr/0010-local-provider.md.
"""

import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from studio_agents import (
    BRIEF_ANALYST,
    RESEARCH_SYNTHESIZER,
    SITE_STRATEGIST,
    AgentSpec,
    BriefAnalystInput,
    Effort,
    Generation,
    ResearchSynthesizerInput,
    SiteStrategistInput,
    has_placeholder,
)
from studio_prompts import Prompt
from studio_schemas import (
    SIMULATED_MODEL,
    AudienceSegment,
    Contract,
    CreativeBrief,
    EvidenceItem,
    JourneyStep,
    NavigationLink,
    PageSection,
    ResearchAssumption,
    ResearchDossier,
    ResearchFinding,
    StrategySection,
    TraceabilityKind,
    TraceabilityReference,
    UXStrategy,
    UXStrategyItem,
)

LOCAL_MODEL = SIMULATED_MODEL


class NoLocalAnswerError(LookupError):
    """The agent has no local answer. There is deliberately no fallback to a paid provider."""


class LocalProvider:
    """Implements `studio_agents.StructuredLLM`. The same input always gives the same output."""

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
        answer = _ANSWERS.get(agent)
        if answer is None:
            raise NoLocalAnswerError(f"No local answer for agent {agent}")
        # A correction request adds text after the JSON object, which is read past.
        payload, _ = json.JSONDecoder().raw_decode(user_content)
        output = output_model.model_validate(answer(payload).model_dump())
        return Generation(output=output, model=LOCAL_MODEL)


@dataclass(frozen=True, slots=True)
class _Phrases:
    no_description: str
    visitors: str
    visitor_needs: tuple[str, str]
    goal: str
    button: str
    tone: tuple[str, str]
    sections: tuple[tuple[str, str], ...]
    deadline: str
    out_of_scope: str
    ask_proof: str
    unread_material: str
    from_brief: str
    confirm: str
    missing_material: str
    pending_feedback: str
    serves: str
    copy_for: str
    steps: tuple[tuple[str, str], ...]
    access_title: str
    access: str


_EN = _Phrases(
    no_description="The client described the business.",
    visitors="Visitors",
    visitor_needs=("Understand quickly what is offered", "Know what the next step is"),
    goal="Get visitors to make contact",
    button="Get in touch",
    tone=("Clear", "Close"),
    sections=(
        ("Opening", "Say what is offered and lead to the button"),
        ("What we offer", "Explain the offer in plain words"),
        ("Why choose us", "Give reasons to trust the business"),
        ("Common questions", "Answer what stops people from deciding"),
        ("Contact", "Make the next step easy to take"),
    ),
    deadline="Deadline given by the client: ",
    out_of_scope="Out of scope for this project: ",
    ask_proof="What proof can the client supply, such as reviews or real photographs?",
    unread_material="The client supplied this passage as context.",
    from_brief="Recorded as an assumption in the approved brief.",
    confirm="Can the client confirm this?",
    missing_material="What research, interviews or usage data can the client share?",
    pending_feedback="Change requested and not handled by the local provider: ",
    serves="This part of the page answers it.",
    copy_for="Copy for this section",
    steps=(
        ("Understand", "See what is offered"),
        ("Evaluate", "Decide whether it fits"),
        ("Act", "Take the next step"),
    ),
    access_title="Readable by everyone",
    access="Keep one heading order, visible focus and a single column on small screens.",
)
_PT = _Phrases(
    no_description="O cliente descreveu o negócio.",
    visitors="Visitantes",
    visitor_needs=("Perceber depressa o que é oferecido", "Saber qual é o passo seguinte"),
    goal="Levar os visitantes a entrar em contacto",
    button="Entrar em contacto",
    tone=("Claro", "Próximo"),
    sections=(
        ("Abertura", "Dizer o que é oferecido e levar ao botão"),
        ("O que oferecemos", "Explicar a oferta em palavras simples"),
        ("Porquê escolher-nos", "Dar razões para confiar no negócio"),
        ("Perguntas frequentes", "Responder ao que impede a decisão"),
        ("Contacto", "Tornar fácil o passo seguinte"),
    ),
    deadline="Prazo indicado pelo cliente: ",
    out_of_scope="Fora do âmbito deste projeto: ",
    ask_proof="Que provas pode o cliente fornecer, como avaliações ou fotografias reais?",
    unread_material="O cliente forneceu este excerto como contexto.",
    from_brief="Registado como suposição no brief aprovado.",
    confirm="O cliente pode confirmar?",
    missing_material="Que entrevistas ou dados de utilização pode o cliente partilhar?",
    pending_feedback="Alteração pedida e não tratada pelo simulador local: ",
    serves="Esta parte da página responde-lhe.",
    copy_for="Texto para esta secção",
    steps=(
        ("Compreender", "Perceber o que é oferecido"),
        ("Avaliar", "Decidir se é adequado"),
        ("Agir", "Dar o passo seguinte"),
    ),
    access_title="Legível para todas as pessoas",
    access="Manter uma só ordem de títulos, foco visível e uma única coluna em ecrãs pequenos.",
)


def _phrases(language: str) -> _Phrases:
    return _PT if language.startswith("pt") else _EN


def _clean(texts: list[str]) -> list[str]:
    """The brief may carry `[brackets]` that the agents' own rules would refuse."""
    return [text for text in texts if not has_placeholder([text])]


def _brief(given: BriefAnalystInput) -> CreativeBrief:
    told = given.submission
    say = _phrases(told.language)
    summary = _clean([f"{told.business_name}: {told.description}"[:1_200]])
    limits = [say.deadline + told.deadline] if told.deadline else []
    limits += [(say.out_of_scope + told.out_of_scope)[:600]] if told.out_of_scope else []
    questions = [say.ask_proof]
    if given.reviewer_feedback:
        questions += _clean([say.pending_feedback + given.reviewer_feedback[:500]])
    return CreativeBrief(
        summary=(summary or [say.no_description])[0],
        audience=[
            AudienceSegment(
                name=say.visitors,
                needs=[*_clean([told.audience] if told.audience else []), *say.visitor_needs],
            )
        ],
        goals=_clean([told.goal]) or [say.goal],
        primary_call_to_action=say.button,
        tone=list(say.tone),
        sections=[PageSection(name=name, purpose=purpose) for name, purpose in say.sections],
        assumptions=limits,
        open_questions=questions,
    )


def _research(given: ResearchSynthesizerInput) -> ResearchDossier:
    say = _phrases(given.language)
    evidence, findings = [], []
    for index, material in enumerate(given.materials, 1):
        excerpt = re.split(r"(?<=[.!?])\s+", material.text, maxsplit=1)[0][:300].strip()
        claim = say.unread_material if has_placeholder([excerpt]) else excerpt
        evidence.append(
            EvidenceItem(
                id=f"evidence-{index}",
                material_id=material.id,
                source_type=material.source_type,
                source_label=material.source_label,
                source_reference=material.source_reference,
                captured_at=material.captured_at,
                claim=claim,
                excerpt=excerpt,
                confidence=0.5,
            )
        )
        findings.append(
            ResearchFinding(
                id=f"finding-{index}", statement=claim, evidence_ids=[f"evidence-{index}"]
            )
        )
    questions = _clean(given.brief.open_questions)
    if not given.materials:
        questions.append(say.missing_material)
    if given.reviewer_feedback:
        questions += _clean([say.pending_feedback + given.reviewer_feedback[:500]])
    context = _clean([given.brief.summary[:600]]) or [say.unread_material]
    return ResearchDossier(
        language=given.language,
        project_context=context[0],
        business_goals=given.brief.goals,
        audience_needs=[need for segment in given.brief.audience for need in segment.needs],
        evidence=evidence,
        findings=findings,
        assumptions=[
            ResearchAssumption(
                id=f"assumption-{index}",
                statement=text,
                reason=say.from_brief,
                validation_question=say.confirm,
            )
            for index, text in enumerate(_clean(given.brief.assumptions), 1)
        ],
        open_questions=questions,
    )


def _strategy(given: SiteStrategistInput) -> UXStrategy:
    dossier, wanted = given.dossier, given.brief.sections
    say = _phrases(dossier.language)

    def reference(kind: TraceabilityKind, target: str) -> TraceabilityReference:
        return TraceabilityReference(kind=kind, target_id=target, rationale=say.serves)

    purposes = [
        reference(TraceabilityKind.BUSINESS_GOAL, f"goal-{index}")
        for index, _ in enumerate(dossier.business_goals, 1)
    ] + [
        reference(TraceabilityKind.AUDIENCE_NEED, f"need-{index}")
        for index, _ in enumerate(dossier.audience_needs, 1)
    ]
    # Deal goals and needs out like cards, so each is covered and no section is left without one.
    dealt: list[list[TraceabilityReference]] = [[] for _ in wanted]
    for turn in range(max(len(wanted), len(purposes))):
        dealt[turn % len(wanted)].append(purposes[turn % len(purposes)])

    sections = [
        StrategySection(
            id=f"section-{index}",
            name=section.name,
            purpose=section.purpose,
            key_message=section.purpose,
            content_needed=[say.copy_for],
            brief_section=section.name,
            traceability=references,
        )
        for index, (section, references) in enumerate(zip(wanted, dealt, strict=True), 1)
    ]
    ids = [section.id for section in sections]
    middle = ids[1:-1] or ids
    research = [reference(TraceabilityKind.FINDING, item.id) for item in dossier.findings]
    research += [reference(TraceabilityKind.ASSUMPTION, item.id) for item in dossier.assumptions]
    items = [
        UXStrategyItem(
            id="accessible-page",
            title=say.access_title,
            recommendation=say.access,
            traceability=[purposes[0], *research][:20],
        )
    ]
    if given.reviewer_feedback:
        items += [
            UXStrategyItem(
                id="pending-feedback",
                title=say.confirm,
                recommendation=text,
                traceability=[purposes[0]],
            )
            for text in _clean([say.pending_feedback + given.reviewer_feedback[:500]])
        ]
    return UXStrategy(
        sections=sections,
        navigation=[
            NavigationLink(label=section.name, section_id=section.id) for section in sections[:8]
        ],
        journey=[
            JourneyStep(name=name, visitor_goal=goal, section_ids=visited)
            for (name, goal), visited in zip(say.steps, (ids[:1], middle, ids[-1:]), strict=True)
        ],
        items=items,
    )


def _answer[InT: Contract, OutT: Contract](
    spec: AgentSpec[InT, OutT], build: Callable[[InT], OutT]
) -> tuple[str, Callable[[Any], Contract]]:
    return spec.name, lambda payload: build(spec.input_model.model_validate(payload))


_ANSWERS: Mapping[str, Callable[[Any], Contract]] = dict(
    [
        _answer(BRIEF_ANALYST, _brief),
        _answer(RESEARCH_SYNTHESIZER, _research),
        _answer(SITE_STRATEGIST, _strategy),
    ]
)
