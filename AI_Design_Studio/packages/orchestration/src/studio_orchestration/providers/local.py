"""Answers agents on this computer, without a model, a key, a network or a cost.

It rearranges the text it is given, so it shows that a workflow and its rules work. It says
nothing about the quality real Claude would reach. See docs/adr/0010-local-provider.md.
"""

import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from hashlib import sha256
from typing import Any

from studio_agents import (
    ART_DIRECTOR,
    BRIEF_ANALYST,
    COPYWRITER,
    RESEARCH_SYNTHESIZER,
    SITE_STRATEGIST,
    UI_DESIGNER,
    AgentSpec,
    ArtDirectorInput,
    BriefAnalystInput,
    CopywriterInput,
    Effort,
    Generation,
    ResearchSynthesizerInput,
    SiteStrategistInput,
    UIDesignerInput,
    has_placeholder,
)
from studio_prompts import Prompt
from studio_schemas import (
    SIMULATED_MODEL,
    AudienceSegment,
    Contract,
    CopyItem,
    CornerRadius,
    CreativeBrief,
    Density,
    DesignPrinciple,
    EvidenceItem,
    FontFamily,
    FooterBlock,
    HeaderBlock,
    JourneyStep,
    LayoutSection,
    NavigationLink,
    PageCopy,
    PageLayout,
    PageSection,
    ProjectTokens,
    ResearchAssumption,
    ResearchDossier,
    ResearchFinding,
    SectionBlock,
    SectionCopy,
    StrategySection,
    TextSizes,
    ThemeColors,
    TraceabilityKind,
    TraceabilityReference,
    UXStrategy,
    UXStrategyItem,
    VisualDirection,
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
    bodies: tuple[str, ...]
    other_body: str
    # For the section in the same place, or none.
    items: tuple[tuple[tuple[str, str], ...], ...]
    concept: str
    mood: tuple[str, ...]
    principles: tuple[tuple[str, str], ...]
    spacing: str
    imagery: tuple[str, ...]
    avoid: tuple[str, ...]
    ask_brand: str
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
    page_concept: str
    layout_reasons: Mapping[str, str]
    ask_destination: str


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
    bodies=(
        "You are in the right place. See what we do and take the next step when it suits you.",
        "Here is what you can expect from us, explained in plain words.",
        "We take care with every detail, and we say clearly what we can and cannot do.",
        "Before you decide, see the questions people ask most.",
        "Tell us what you need. We will take it from there.",
    ),
    other_body="Find out more about this part of our work.",
    items=(
        (),
        (
            ("Tell us what you need", "Say it in your own words. A few lines are enough."),
            ("See what fits", "We explain the options before you decide anything."),
            ("Choose when to start", "Go ahead when the timing is right for you."),
        ),
        (),
        (
            ("How do I get started?", "Use the button on this page and say what you need."),
            ("Do I have to decide now?", "No. Read everything first and come back when you like."),
            ("What should I have ready?", "A short description of what you are looking for."),
        ),
        (),
    ),
    concept="A calm page where one strong colour always means the same thing: act here.",
    mood=("Calm", "Direct", "Welcoming"),
    principles=(
        ("One colour for action", "Use the main colour only on buttons and links."),
        ("Room to read", "Keep one idea per screen and generous space around the text."),
        ("The same in the dark", "Keep every text readable in the light and the dark theme."),
    ),
    spacing="Wide margins between sections, and tighter space inside each group.",
    imagery=(
        "Real photographs of the business, its people and its work, in natural light.",
        "Close details of what is offered, with quiet backgrounds.",
    ),
    avoid=("Stock photographs of smiling teams.", "Text on top of busy images."),
    ask_brand="Is there a logo or a colour that must be kept?",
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
    page_concept="The page says what is offered, answers doubts and ends with one clear action.",
    layout_reasons={
        "hero": "It says who the business is and shows the button at once.",
        "offer": "It keeps the parts of the offer side by side, easy to compare.",
        "steps": "It shows in which order things happen.",
        "about": "It gives one idea room of its own, between busier sections.",
        "questions": "It lets visitors find their own question quickly.",
        "contact": "It closes the page with the same action it opened with.",
    },
    ask_destination="Where should the final button lead: a form, a phone number or an email?",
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
    bodies=(
        "Está no sítio certo. Veja o que fazemos e dê o passo seguinte quando lhe der jeito.",
        "Aqui está o que pode esperar de nós, explicado em palavras simples.",
        "Cuidamos de cada detalhe e dizemos com clareza o que podemos e não podemos fazer.",
        "Antes de decidir, veja as perguntas que mais nos fazem.",
        "Diga-nos do que precisa. Nós tratamos do resto.",
    ),
    other_body="Saiba mais sobre esta parte do nosso trabalho.",
    items=(
        (),
        (
            ("Diga-nos do que precisa", "Por palavras suas. Bastam algumas linhas."),
            ("Veja o que se adequa", "Explicamos as opções antes de qualquer decisão."),
            ("Escolha quando começar", "Avance quando for a altura certa para si."),
        ),
        (),
        (
            ("Como posso começar?", "Use o botão desta página e diga do que precisa."),
            ("Tenho de decidir já?", "Não. Leia tudo com calma e volte quando quiser."),
            ("O que devo ter preparado?", "Uma descrição breve do que procura."),
        ),
        (),
    ),
    concept="Uma página calma, onde uma só cor forte quer dizer sempre o mesmo: agir aqui.",
    mood=("Calmo", "Direto", "Acolhedor"),
    principles=(
        ("Uma cor para agir", "Usar a cor principal só em botões e ligações."),
        ("Espaço para ler", "Uma ideia por ecrã e espaço generoso à volta do texto."),
        ("Igual no escuro", "Manter todos os textos legíveis no tema claro e no escuro."),
    ),
    spacing="Margens largas entre secções e espaço mais curto dentro de cada grupo.",
    imagery=(
        "Fotografias reais do negócio, das pessoas e do trabalho, com luz natural.",
        "Pormenores próximos do que é oferecido, com fundos tranquilos.",
    ),
    avoid=("Fotografias de banco de imagens com equipas a sorrir.", "Texto sobre imagens cheias."),
    ask_brand="Existe um logótipo ou uma cor que tenha de ser mantida?",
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
    page_concept="A página diz o que é oferecido, responde às dúvidas e acaba numa só ação clara.",
    layout_reasons={
        "hero": "Diz logo quem é o negócio e mostra o botão.",
        "offer": "Mantém as partes da oferta lado a lado, fáceis de comparar.",
        "steps": "Mostra por que ordem as coisas acontecem.",
        "about": "Dá espaço próprio a uma só ideia, entre secções mais cheias.",
        "questions": "Deixa cada visitante encontrar depressa a sua pergunta.",
        "contact": "Fecha a página com a mesma ação com que abriu.",
    },
    ask_destination="Para onde deve levar o botão final: formulário, telefone ou email?",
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
            NavigationLink(label=section.name, section_id=section.id)
            for section in (sections[1:9] or sections)
        ],
        journey=[
            JourneyStep(name=name, visitor_goal=goal, section_ids=visited)
            for (name, goal), visited in zip(say.steps, (ids[:1], middle, ids[-1:]), strict=True)
        ],
        items=items,
    )


def _copy(given: CopywriterInput) -> PageCopy:
    say = _phrases(given.dossier.language)
    button = given.brief.primary_call_to_action
    names = [name for name, _ in say.sections]
    known = dict(zip(names, say.bodies, strict=True))
    lists = dict(zip(names, say.items, strict=True))
    planned = given.strategy.sections
    summary = _clean([given.brief.summary])
    title, _, about = (summary or [given.brief.goals[0]])[0].partition(": ")
    questions = [say.ask_proof]
    if given.reviewer_feedback:
        questions += _clean([say.pending_feedback + given.reviewer_feedback[:500]])
    return PageCopy(
        language=given.dossier.language,
        page_title=title[:70],
        page_description=(about or title)[:170],
        sections=[
            SectionCopy(
                section_id=section.id,
                # The opening introduces the business. The others keep the plan's own names.
                headline=title[:120] if index == 0 else section.name,
                body=known.get(section.brief_section or section.name, say.other_body),
                items=[
                    CopyItem(title=title, text=text)
                    for title, text in lists.get(section.brief_section or section.name, ())
                ],
                button=button if index in (0, len(planned) - 1) else None,
                missing_facts=[need for need in section.content_needed if need != say.copy_for],
            )
            for index, section in enumerate(planned)
        ],
        open_questions=questions,
    )


def _colors(*values: str) -> ThemeColors:
    # The accent pair comes last and is left out: these palettes use their primary colour for it.
    return ThemeColors.model_validate(dict(zip(ThemeColors.model_fields, values, strict=False)))


# Light and dark values in the order of `ThemeColors`: background, foreground, surface, muted,
# muted_foreground, border, input, primary, primary_foreground, ring.
_PALETTES = (
    (
        _colors(
            "#f6f1e7",
            "#2b2118",
            "#fffdf8",
            "#ece3d3",
            "#62543f",
            "#d9ccb6",
            "#8a7a62",
            "#9c3d12",
            "#ffffff",
            "#9c3d12",
        ),
        _colors(
            "#1c1611",
            "#f3eadc",
            "#272019",
            "#332a20",
            "#c2b196",
            "#47392b",
            "#8c7a63",
            "#f2a071",
            "#2a1206",
            "#f2a071",
        ),
    ),
    (
        _colors(
            "#eef4ef",
            "#14241b",
            "#fbfefc",
            "#dde9e0",
            "#45594d",
            "#c5d6ca",
            "#6f8577",
            "#17643f",
            "#ffffff",
            "#17643f",
        ),
        _colors(
            "#0f1813",
            "#e4efe8",
            "#18231d",
            "#213029",
            "#a3b8ac",
            "#2f4238",
            "#6b8376",
            "#7fd3a5",
            "#08200f",
            "#7fd3a5",
        ),
    ),
    (
        _colors(
            "#f3f1f7",
            "#211a33",
            "#fdfcff",
            "#e6e1f0",
            "#564c6e",
            "#d2cae2",
            "#80759a",
            "#5b2fa8",
            "#ffffff",
            "#5b2fa8",
        ),
        _colors(
            "#15111f",
            "#ebe6f6",
            "#1f192d",
            "#2b233d",
            "#b3a7cc",
            "#3b3152",
            "#7d7198",
            "#c3a6ff",
            "#1f0b45",
            "#c3a6ff",
        ),
    ),
    (
        _colors(
            "#eef3f6",
            "#12232d",
            "#fbfdfe",
            "#dce6ec",
            "#435965",
            "#c3d2db",
            "#6b828f",
            "#0b5a78",
            "#ffffff",
            "#0b5a78",
        ),
        _colors(
            "#0e161b",
            "#e2edf2",
            "#162127",
            "#1f2d35",
            "#9fb5c0",
            "#2d3f49",
            "#698190",
            "#79cbea",
            "#04202c",
            "#79cbea",
        ),
    ),
)
_SHAPES = (
    (FontFamily.SYSTEM_SERIF, FontFamily.SYSTEM_SANS, (2, 4, 8)),
    (FontFamily.INSTRUMENT_SANS, FontFamily.INSTRUMENT_SANS, (6, 12, 20)),
)


def _direction(given: ArtDirectorInput) -> VisualDirection:
    say = _phrases(given.language)
    # The same project always gets the same look, and different projects tend to differ.
    pick = sha256(given.brief.summary.encode()).digest()
    light, dark = _PALETTES[pick[0] % len(_PALETTES)]
    heading, body, (small, medium, large) = _SHAPES[pick[1] % len(_SHAPES)]
    targets = [
        (TraceabilityKind.BUSINESS_GOAL, "goal-1"),
        *(
            (TraceabilityKind.AUDIENCE_NEED, f"need-{index}")
            for index, _ in enumerate(given.dossier.audience_needs, 1)
        ),
    ]
    questions = [say.ask_brand]
    if given.reviewer_feedback:
        questions += _clean([say.pending_feedback + given.reviewer_feedback[:500]])
    return VisualDirection(
        concept=say.concept,
        mood=list(say.mood),
        principles=[
            DesignPrinciple(
                title=title,
                rule=rule,
                traceability=[
                    TraceabilityReference(
                        kind=targets[index % len(targets)][0],
                        target_id=targets[index % len(targets)][1],
                        rationale=say.serves,
                    )
                ],
            )
            for index, (title, rule) in enumerate(say.principles)
        ],
        spacing=say.spacing,
        imagery=list(say.imagery),
        avoid=list(say.avoid),
        tokens=ProjectTokens(
            light=light,
            dark=dark,
            heading_font=heading,
            body_font=body,
            text=TextSizes(base=1, lg=1.25, xl=1.75, xxl=2.75),
            radius=CornerRadius(sm=small, md=medium, lg=large),
            density=list(Density)[pick[2] % len(Density)],
        ),
        open_questions=questions,
    )


def _layout(given: UIDesignerInput) -> PageLayout:
    copy, imagery = given.page_copy, given.direction.imagery
    say = _phrases(copy.language)
    names = {
        section.id: section.brief_section or section.name for section in given.strategy.sections
    }
    pick = sha256(copy.page_title.encode()).digest()
    opening = (SectionBlock.HERO_SPLIT, SectionBlock.HERO_CENTRED, SectionBlock.HERO_BOLD)
    lists = (SectionBlock.OFFER_CARDS, SectionBlock.STEPS_PATH, SectionBlock.OFFER_ROWS)
    texts = (SectionBlock.ABOUT_PORTRAIT, SectionBlock.ABOUT_STATEMENT)
    questions_name = say.sections[3][0]
    sections: list[LayoutSection] = []
    pictured = 0
    for index, section in enumerate(copy.sections):
        turn = pick[1] + index
        if section.items:
            is_questions = names.get(section.section_id) == questions_name
            block = SectionBlock.QUESTIONS_FOLDED if is_questions else lists[turn % len(lists)]
        elif index == 0:
            block = opening[pick[0] % len(opening)]
        elif index == len(copy.sections) - 1:
            block = SectionBlock.CONTACT_BOLD
        else:
            block = texts[turn % len(texts)]
        shows_picture = block in (SectionBlock.HERO_SPLIT, SectionBlock.ABOUT_PORTRAIT)
        sections.append(
            LayoutSection(
                section_id=section.section_id,
                block=block,
                pictures=[imagery[pictured % len(imagery)][:120]] if shows_picture else [],
                reason=say.layout_reasons[block.section],
            )
        )
        pictured += shows_picture
    questions = [say.ask_destination]
    if given.reviewer_feedback:
        questions += _clean([say.pending_feedback + given.reviewer_feedback[:500]])
    return PageLayout(
        concept=say.page_concept,
        brand=copy.sections[0].headline,
        header=HeaderBlock.INLINE,
        sections=sections,
        footer=FooterBlock.COLUMNS if pick[2] % 2 else FooterBlock.LINE,
        action_section_id=copy.sections[-1].section_id,
        open_questions=questions,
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
        _answer(COPYWRITER, _copy),
        _answer(ART_DIRECTOR, _direction),
        _answer(UI_DESIGNER, _layout),
    ]
)
