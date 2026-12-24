"""One stage per specialist, each with its own approval, on the free local provider."""

import json
from typing import Any
from uuid import UUID, uuid4

import psycopg
import pytest
from psycopg import errors, sql
from studio_orchestration import RunnerSettings, WorkflowRunner
from studio_orchestration.providers import LocalProvider
from studio_persistence import Database, UserScope, WorkerScope
from studio_persistence import repositories as repo
from studio_schemas import ApprovalDecision, ArtifactKind, MaterialCreate, ThemeColors
from test_run_lifecycle import SUBMISSION, Harness, studio  # noqa: F401

pytestmark = pytest.mark.db

STAGES = [
    "creative_brief",
    "research_dossier",
    "ux_strategy",
    "page_copy",
    "visual_direction",
    "page_layout",
]
AGENTS = [
    "brief_analyst",
    "research_synthesizer",
    "site_strategist",
    "copywriter",
    "art_director",
    "ui_designer",
]
INTERVIEW = "I waited 3 days for an answer. MARKER-MATERIAL."


class Counting(LocalProvider):
    """The free provider, noting which agent was asked and with what."""

    def __init__(self) -> None:
        self.asked: list[tuple[str, dict[str, Any]]] = []

    async def generate(self, **kw: Any) -> Any:
        self.asked.append((kw["agent"], json.JSONDecoder().raw_decode(kw["user_content"])[0]))
        return await super().generate(**kw)


class Guided:
    def __init__(self, harness: Harness) -> None:
        self.harness, self.llm = harness, Counting()
        harness.runner._llm_factory = lambda _: self.llm

    async def start(self, language: str = "en", **extra: str) -> Any:
        return await self.harness.call(
            "POST",
            f"{self.harness.project}/runs",
            status=202,
            json={
                "workflow": "site_design",
                "brief": SUBMISSION | {"language": language} | extra,
            },
            headers={"Idempotency-Key": uuid4().hex},
        )

    async def add_material(self, content: str = INTERVIEW, status: int = 201, **kw: Any) -> Any:
        body = {"source_label": "Interview", "content": content}
        path = f"{self.harness.project}/materials"
        return await self.harness.call("POST", path, status=status, json=body, **kw)

    async def work(self) -> None:
        assert await self.harness.runner.run_once()

    async def approve(self, run: Any) -> None:
        await self.harness.decide(run["id"], "approved")
        await self.work()

    async def artifacts(self) -> Any:
        return await self.harness.call("GET", f"{self.harness.project}/artifacts")

    async def one(self, kind: str) -> Any:
        """The newest version of one kind."""
        return next(a for a in await self.artifacts() if a["kind"] == kind)

    async def status(self, run: Any) -> tuple[str, str | None]:
        found = await self.harness.run_status(run["id"])
        return found["status"], found["error_code"]

    async def finish(self) -> Any:
        run = await self.start()
        await self.work()
        for _ in STAGES:
            await self.approve(run)
        return run


@pytest.fixture
def guided(studio: Harness) -> Guided:  # noqa: F811
    return Guided(studio)


@pytest.mark.parametrize("language", ["en", "pt-PT"])
async def test_every_stage_waits_for_its_own_approval(guided: Guided, language: str) -> None:
    material = await guided.add_material()
    run = await guided.start(language, deadline="March", out_of_scope="Online shop")
    await guided.work()
    for index, kind in enumerate(STAGES):
        artifacts = await guided.artifacts()
        assert {a["kind"] for a in artifacts} == set(STAGES[: index + 1]), "nothing runs ahead"
        assert await guided.status(run) == ("awaiting_approval", None)
        newest = await guided.one(kind)
        assert (newest["status"], newest["simulated"], newest["outdated"]) == ("draft", True, False)
        assert {(s["kind"], s["version"]) for s in newest["sources"]} == {
            (earlier, 1) for earlier in STAGES[:index]
        }
        assert not await guided.harness.runner.run_once(), "a paused run must not be claimed"
        await guided.approve(run)
    assert await guided.status(run) == ("succeeded", None)
    dossier = (await guided.one("research_dossier"))["content"]
    assert dossier["language"] == language
    assert dossier["evidence"][0]["material_id"] == material["id"]
    assert [agent for agent, _ in guided.llm.asked] == AGENTS


async def test_changes_to_one_stage_leave_the_approved_one_alone(guided: Guided) -> None:
    run = await guided.start()
    await guided.work()
    await guided.approve(run)
    brief = await guided.one("creative_brief")
    await guided.harness.decide(run["id"], "rejected", "Look at mornings")
    await guided.add_material()  # Supplied after the first version, and used by the second.
    await guided.work()

    asked = guided.llm.asked[-1][1]
    assert asked["reviewer_feedback"] == "Look at mornings"
    assert asked["previous_dossier"] and len(asked["materials"]) == 1
    dossiers = [a for a in await guided.artifacts() if a["kind"] == "research_dossier"]
    assert [(d["version"], d["status"]) for d in dossiers] == [(2, "draft"), (1, "rejected")]
    assert await guided.one("creative_brief") == brief

    # The next stage counts its own versions and starts without the last one's feedback.
    await guided.approve(run)
    agent, asked = guided.llm.asked[-1]
    assert agent == "site_strategist"
    assert "reviewer_feedback" not in asked or asked["reviewer_feedback"] is None


async def test_a_new_direction_starts_from_the_last_one_and_the_approved_copy(
    guided: Guided,
) -> None:
    run = await guided.start()
    await guided.work()
    for _ in STAGES[1:5]:
        await guided.approve(run)
    copy = await guided.one("page_copy")
    await guided.harness.decide(run["id"], "rejected", "Less orange")
    await guided.work()
    agent, asked = guided.llm.asked[-1]
    assert (agent, asked["reviewer_feedback"]) == ("art_director", "Less orange")
    assert asked["previous_direction"] and asked["page_copy"] == copy["content"]
    direction = await guided.one("visual_direction")
    assert (direction["version"], direction["status"]) == (2, "draft")
    assert await guided.one("page_copy") == copy


async def test_a_new_layout_starts_from_the_last_one_and_the_approved_look(guided: Guided) -> None:
    run = await guided.start()
    await guided.work()
    for _ in STAGES[1:]:
        await guided.approve(run)
    direction, first = await guided.one("visual_direction"), await guided.one("page_layout")
    await guided.harness.decide(run["id"], "rejected", "Prices first")
    await guided.work()
    agent, asked = guided.llm.asked[-1]
    assert (agent, asked["reviewer_feedback"]) == ("ui_designer", "Prices first")
    assert asked["previous_layout"] == first["content"]
    assert asked["direction"] == direction["content"]
    layout = await guided.one("page_layout")
    assert (layout["version"], layout["status"]) == (2, "draft")
    assert await guided.one("visual_direction") == direction


async def test_each_stage_has_three_versions_at_most(guided: Guided) -> None:
    run = await guided.start()
    await guided.work()
    for _ in range(2):
        await guided.harness.decide(run["id"], "rejected", "Again")
        await guided.work()
    await guided.approve(run)
    for _ in range(3):
        assert await guided.status(run) == ("awaiting_approval", None)
        await guided.harness.decide(run["id"], "rejected", "Again")
        await guided.work()
    assert await guided.status(run) == ("failed", "revisions_exhausted")
    assert (await guided.one("creative_brief"))["status"] == "approved"


@pytest.mark.parametrize("approved", range(len(STAGES)))
async def test_a_worker_that_dies_in_any_stage_is_replaced_without_repeating_work(
    guided: Guided,
    worker_db: Database,
    approved: int,
) -> None:
    harness = guided.harness
    run = await guided.start()
    if approved:
        await guided.work()
        for _ in range(approved - 1):
            await guided.approve(run)
        await harness.decide(run["id"], "approved")

    async def die(*_: Any) -> None:
        raise SystemError("killed")

    harness.runner._settle = die
    with pytest.raises(SystemError):
        await harness.runner.run_once()
    harness.sql(
        "update studio.workflow_runs set lease_expires_at = now() - interval '1s' where id = %s",
        run["id"],
    )
    saver = harness.runner._graphs["site_design"].checkpointer
    harness.runner = WorkflowRunner(
        worker_db, saver, lambda _: guided.llm, RunnerSettings(worker_id="w2")
    )
    await guided.work()
    assert await guided.status(run) == ("awaiting_approval", None)
    assert len(guided.llm.asked) == approved + 1
    for _ in range(len(STAGES) - approved):
        await guided.approve(run)
    assert await guided.status(run) == ("succeeded", None)
    assert [a["version"] for a in await guided.artifacts()] == [1] * len(STAGES)
    assert len(guided.llm.asked) == len(STAGES)


async def test_a_newer_brief_marks_later_work_out_of_date_and_changes_nothing(
    guided: Guided,
) -> None:
    first = await guided.finish()
    before = {a["id"]: a for a in await guided.artifacts()}
    second = await guided.start(goal="Sell gift cards")
    await guided.work()
    assert not any(a["outdated"] for a in await guided.artifacts()), "a draft changes nothing"
    await guided.approve(second)

    after = {a["id"]: a for a in await guided.artifacts()}
    for kind in STAGES[1:]:
        old = next(a for a in before.values() if a["kind"] == kind)
        assert after[old["id"]] == old | {"outdated": True}
    assert not (await guided.one("research_dossier"))["outdated"]
    assert await guided.status(first) == ("succeeded", None)


async def test_a_restored_plan_keeps_the_record_of_what_it_was_made_from(guided: Guided) -> None:
    await guided.finish()
    original = await guided.one("ux_strategy")
    second = await guided.start(audience="Tourists")  # One more need, so a different plan.
    await guided.work()
    for _ in STAGES:
        await guided.approve(second)
    restored = await guided.harness.call(
        "POST",
        f"{guided.harness.org}/artifacts/{original['id']}/restore",
        status=201,
        json={"reason": "Back to the first"},
    )
    assert restored["sources"] == original["sources"]
    assert restored["outdated"], "it was made from the earlier brief"


async def test_checkpoints_hold_no_client_content_in_any_stage(guided: Guided) -> None:
    await guided.add_material()
    run = await guided.start()
    await guided.work()
    for _ in STAGES[1:]:
        await guided.approve(run)
    await guided.harness.decide(run["id"], "rejected", "MARKER-FEEDBACK")
    await guided.work()
    with psycopg.connect(guided.harness.test_db.admin) as conn:
        dump = " ".join(
            str(row[0])
            for table in ("checkpoints", "checkpoint_blobs", "checkpoint_writes")
            for row in conn.execute(
                sql.SQL("select encode(convert_to(t::text, 'UTF8'), 'escape') from {} t").format(
                    sql.Identifier("langgraph", table)
                )
            )
        )
    assert run["id"] in dump
    for text in ("MARKER-FEEDBACK", "MARKER-MATERIAL", SUBMISSION["business_name"]):
        assert text not in dump
        assert text.encode().hex() not in dump


# Material


async def test_material_belongs_to_one_organization_and_its_writers(guided: Guided) -> None:
    added = await guided.add_material()
    path = f"{guided.harness.project}/materials"
    assert await guided.harness.call("GET", path) == [added]
    test_db = guided.harness.test_db
    outsider, viewer = test_db.add_user(), test_db.add_user()
    guided.harness.sql(
        "insert into studio.memberships (organization_id, user_id, role) values (%s, %s, 'viewer')",
        guided.harness.org.rsplit("/", 1)[1],
        viewer,
    )
    await guided.harness.call("GET", path, user=outsider, status=404)
    await guided.add_material(user=outsider, status=404)
    assert await guided.harness.call("GET", path, user=viewer) == [added]
    await guided.add_material(user=viewer, status=403)


async def test_a_project_holds_twenty_pieces_of_material(guided: Guided) -> None:
    for text in ("  ", "x" * 8_001, "null\x00"):
        await guided.add_material(text, status=422)
    for _ in range(20):
        await guided.add_material()
    assert (await guided.add_material(status=409))["code"] == "too_many_materials"
    run = await guided.start()
    await guided.work()
    await guided.approve(run)
    assert len((await guided.one("research_dossier"))["content"]["evidence"]) == 20


# The database on its own, as if the code above it were broken


async def add(
    db: Database,
    tenant: Any,
    kind: ArtifactKind,
    sources: list[UUID],
    content: dict[str, object] | None = None,
) -> None:
    async with db.transaction(WorkerScope(tenant.org)) as conn:
        await repo.add_artifact_for_approval(
            conn,
            org_id=tenant.org,
            project_id=tenant.project,
            run_id=tenant.run,
            kind=kind,
            step_key=uuid4().hex,
            content=content or DOSSIER,
            model="m",
            prompt_ref="p@v1",
            sources=sources,
        )


DOSSIER: dict[str, object] = {
    "language": "en",
    "project_context": "c",
    "business_goals": ["g"],
    "audience_needs": ["n"],
}
PAGE_COPY: dict[str, object] = {
    "language": "en",
    "page_title": "t",
    "page_description": "d",
    "sections": [{"section_id": "hero", "headline": "h", "body": "b"}],
}
COLORS = dict.fromkeys(ThemeColors.model_fields, "#000000")
DIRECTION: dict[str, object] = {
    "concept": "c",
    "mood": ["m"],
    "principles": [
        {
            "title": "t",
            "rule": "r",
            "traceability": [{"kind": "business_goal", "target_id": "goal-1", "rationale": "r"}],
        }
    ],
    "spacing": "s",
    "imagery": ["i"],
    "tokens": {
        "light": COLORS,
        "dark": COLORS,
        "heading_font": "system_sans",
        "body_font": "system_sans",
        "text": {"base": 1, "lg": 1.25, "xl": 1.75, "xxl": 2.75},
        "radius": {"sm": 0, "md": 0, "lg": 0},
    },
}
LAYOUT: dict[str, object] = {
    "concept": "c",
    "brand": "b",
    "header": "header.inline",
    "sections": [{"section_id": "hero", "block": "hero.centred", "reason": "r"}],
    "footer": "footer.line",
    "action_section_id": "hero",
}


async def test_no_stage_is_stored_without_the_approval_before_it(
    worker_db: Database, api_db: Database, new_tenant: Any
) -> None:
    tenant, other = await new_tenant(), await new_tenant()
    with pytest.raises(errors.CheckViolation, match="needs the approved work"):
        await add(worker_db, tenant, ArtifactKind.RESEARCH_DOSSIER, [])
    with pytest.raises(errors.CheckViolation, match="only be made from approved work"):
        await add(worker_db, tenant, ArtifactKind.RESEARCH_DOSSIER, [tenant.artifact])
    for who in (tenant, other):
        async with api_db.transaction(UserScope(who.user)) as conn:
            approval = await repo.get_approval_for_artifact(conn, who.artifact)
            assert approval
            await repo.record_decision(conn, approval, ApprovalDecision(decision="approved"))
    with pytest.raises(errors.IntegrityError):
        await add(worker_db, tenant, ArtifactKind.RESEARCH_DOSSIER, [other.artifact])
    await add(worker_db, tenant, ArtifactKind.RESEARCH_DOSSIER, [tenant.artifact])
    with pytest.raises(errors.CheckViolation, match="needs the approved work"):
        await add(worker_db, tenant, ArtifactKind.PAGE_COPY, [tenant.artifact], PAGE_COPY)
    with pytest.raises(errors.CheckViolation, match="needs the approved work"):
        await add(worker_db, tenant, ArtifactKind.VISUAL_DIRECTION, [tenant.artifact], DIRECTION)
    with pytest.raises(errors.CheckViolation, match="needs the approved work"):
        await add(worker_db, tenant, ArtifactKind.PAGE_LAYOUT, [tenant.artifact], LAYOUT)


async def test_the_worker_cannot_approve_anything(worker_db: Database, new_tenant: Any) -> None:
    tenant = await new_tenant()
    with pytest.raises(errors.InsufficientPrivilege):
        async with worker_db.transaction(WorkerScope(tenant.org)) as conn:
            await conn.execute("update studio.approvals set status = 'approved'")


async def test_material_and_sources_are_permanent_and_stay_in_their_tenant(
    test_db: Any, api_db: Database, worker_db: Database, new_tenant: Any
) -> None:
    mine, theirs = await new_tenant(), await new_tenant()
    material = MaterialCreate(source_label="Notes", content="Text")
    async with api_db.transaction(UserScope(mine.user)) as conn:
        await repo.add_material(conn, mine.org, mine.project, mine.user, material)
    with pytest.raises(errors.InsufficientPrivilege):
        async with api_db.transaction(UserScope(mine.user)) as conn:
            await repo.add_material(conn, theirs.org, theirs.project, mine.user, material)
    with pytest.raises(errors.ForeignKeyViolation):
        async with api_db.transaction(UserScope(mine.user)) as conn:
            await repo.add_material(conn, mine.org, theirs.project, mine.user, material)
    async with worker_db.transaction(WorkerScope(theirs.org)) as conn:
        assert await repo.list_materials(conn, mine.org, mine.project) == []
    for role in ("origin", "replica"):
        for statement in (
            "update studio.project_materials set content = 'x'",
            "delete from studio.project_materials",
            "truncate studio.project_materials",
            "truncate studio.artifact_sources",
        ):
            with (
                psycopg.connect(test_db.admin, options=f"-c session_replication_role={role}") as c,
                pytest.raises(errors.RestrictViolation),
            ):
                c.execute(statement)  # type: ignore[call-overload]
