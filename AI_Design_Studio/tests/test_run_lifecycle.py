"""The whole path: HTTP request, queue, worker, checkpoint, approval, resume."""

import asyncio
import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Literal, Self
from uuid import UUID, uuid4

import httpx
import jwt
import psycopg
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg import sql
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
from studio_agents import AgentError, AgentErrorCode, Generation, SchemaMismatchError
from studio_api.app import create_app
from studio_api.auth import TokenVerifier
from studio_api.settings import ApiSettings
from studio_orchestration import (
    ClaudeGateway,
    LLMUsage,
    RunnerSettings,
    TransientLLMError,
    WorkflowRunner,
    create_client,
)
from studio_persistence import InvalidDataError
from studio_schemas import CreativeBrief

pytestmark = pytest.mark.db

ISSUER = "http://auth.test/auth/v1"
KEY = ec.generate_private_key(ec.SECP256R1())
SUBMISSION = {
    "business_name": "Padaria Sol",
    "description": "A family bakery in Porto that sells sourdough",
    "goal": "Get people to order online",
}


def brief(summary: str) -> CreativeBrief:
    return CreativeBrief.model_validate(
        {
            "summary": summary,
            "audience": [{"name": "Neighbours", "needs": ["Fresh bread before work"]}],
            "goals": ["Online orders"],
            "primary_call_to_action": "Order your loaf",
            "tone": ["Warm", "Plain-spoken"],
            "sections": [{"name": n, "purpose": "p"} for n in ("Hero", "Breads", "Order")],
            "assumptions": [],
            "open_questions": [],
        }
    )


class FakeLLM:
    """Stands in for Claude, and meters usage the way the real gateway does."""

    def __init__(self) -> None:
        self.requests: list[str] = []
        self.failures: list[Exception] = []
        self.script: list[Literal["good", "too_long", "outage"]] = []
        self.before_return: Callable[[], Any] | None = None
        self.meter: Any = None

    def bind(self, meter: Any) -> Self:
        self.meter = meter
        return self

    async def generate(self, *, user_content: str, prompt: Any, **_: Any) -> Any:
        await self.meter.check_budget()
        if self.failures:
            raise self.failures.pop(0)
        step = self.script.pop(0) if self.script else "good"
        if step == "outage":
            raise TransientLLMError("overloaded")
        self.requests.append(user_content)
        await self.meter.record(
            LLMUsage("brief_analyst", "fake", prompt.ref, "end_turn", 700, 300, 0, 0, 5)
        )
        if step == "too_long":
            raise SchemaMismatchError(["summary: at most 1200 characters, not 1300"])
        if self.before_return:
            await self.before_return()
        return Generation(output=brief(f"Draft {len(self.requests)}"), model="fake")


class Harness:
    def __init__(self, http: httpx.AsyncClient, runner: Any, llm: FakeLLM, test_db: Any) -> None:
        self.http, self.runner, self.llm, self.test_db = http, runner, llm, test_db
        self.user: UUID = test_db.add_user()
        self.org = self.project = ""

    def headers(self, user: UUID | None = None) -> dict[str, str]:
        now = int(time.time())
        claims = {
            "sub": str(user or self.user),
            "iss": ISSUER,
            "aud": "authenticated",
            "iat": now,
            "exp": now + 60,
        }
        return {"Authorization": f"Bearer {jwt.encode(claims, KEY, algorithm='ES256')}"}

    async def call(self, method: str, path: str, *, status: int = 200, **kw: Any) -> Any:
        headers = self.headers(kw.pop("user", None)) | kw.pop("headers", {})
        response = await self.http.request(method, path, headers=headers, **kw)
        assert response.status_code == status, response.text
        return response.json()

    async def setup(self) -> None:
        org = await self.call(
            "POST",
            "/v1/organizations",
            status=201,
            json={"name": "Studio", "slug": f"s-{uuid4().hex[:10]}"},
        )
        self.org = f"/v1/organizations/{org['id']}"
        project = await self.call("POST", f"{self.org}/projects", status=201, json={"name": "Site"})
        self.project = f"{self.org}/projects/{project['id']}"

    async def start(self, key: str | None = None, status: int = 202, **kw: Any) -> Any:
        return await self.call(
            "POST",
            f"{self.project}/runs",
            status=status,
            json={"brief": SUBMISSION},
            headers={"Idempotency-Key": key or uuid4().hex},
            **kw,
        )

    async def run_status(self, run_id: str) -> Any:
        return await self.call("GET", f"{self.org}/runs/{run_id}")

    async def decide(self, run_id: str, decision: str, comment: str = "", **kw: Any) -> Any:
        approvals = await self.call("GET", f"{self.org}/runs/{run_id}/approvals")
        return await self.call(
            "POST",
            f"{self.org}/approvals/{approvals[-1]['id']}/decision",
            json={"decision": decision, "comment": comment},
            **kw,
        )

    def sql(self, statement: str, *params: Any) -> None:
        with psycopg.connect(self.test_db.admin, autocommit=True) as conn:
            conn.execute(statement, params)  # type: ignore[call-overload]


@pytest.fixture
async def studio(test_db: Any, worker_db: Any) -> AsyncIterator[Harness]:
    # Runs left by other tests must not be claimed by this one.
    with psycopg.connect(test_db.admin, autocommit=True) as conn:
        conn.execute(
            "update studio.workflow_runs set status = 'failed' where status in ('queued','running')"
        )
    keys = SimpleNamespace(get_signing_key_from_jwt=lambda _: KEY.public_key())
    app = create_app(
        ApiSettings(api_database_url="postgresql://x@localhost/x", supabase_url="http://auth.test"),
        verifier=TokenVerifier(issuer=ISSUER, keys=keys),
    )
    from studio_persistence import Database

    db = Database(test_db.api, max_size=4)
    await db.open()
    app.state.db = db
    llm = FakeLLM()
    pool: Any = AsyncConnectionPool(
        test_db.worker,
        open=False,
        kwargs={
            "autocommit": True,
            "row_factory": dict_row,
            "options": "-c search_path=langgraph",
        },
    )
    async with pool:
        saver = AsyncPostgresSaver(pool)
        await saver.setup()
        runner = WorkflowRunner(worker_db, saver, llm.bind, RunnerSettings(worker_id="w1"))
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://api.test") as http:
            harness = Harness(http, runner, llm, test_db)
            await harness.setup()
            yield harness
    await db.close()


async def test_brief_is_drafted_revised_and_approved(studio: Harness) -> None:
    run = await studio.start()
    assert run["status"] == "queued"

    assert await studio.runner.run_once()
    assert (await studio.run_status(run["id"]))["status"] == "awaiting_approval"
    assert not await studio.runner.run_once(), "a paused run must not be claimed"

    await studio.decide(run["id"], "rejected", "Mention that it is family-run")
    assert await studio.runner.run_once()
    revision = studio.llm.requests[1]
    assert "family-run" in revision
    assert "Draft 1" in revision

    await studio.decide(run["id"], "approved")
    assert await studio.runner.run_once()
    assert (await studio.run_status(run["id"]))["status"] == "succeeded"
    assert len(studio.llm.requests) == 2

    artifacts = await studio.call("GET", f"{studio.project}/artifacts")
    assert [(a["version"], a["status"]) for a in artifacts] == [(2, "approved"), (1, "rejected")]
    assert artifacts[0]["prompt_ref"] == "brief_analyst@v1"
    events = await studio.call("GET", f"{studio.org}/runs/{run['id']}/events")
    assert [e["type"] for e in events] == [
        "run.queued",
        "run.started",
        "artifact.created",
        "approval.requested",
        "approval.decided",
        "artifact.created",
        "approval.requested",
        "approval.decided",
        "run.succeeded",
    ]


async def test_checkpoints_hold_no_client_content(studio: Harness) -> None:
    """They have no row level security, so they may hold ids and counters only."""
    run = await studio.start()
    await studio.runner.run_once()
    await studio.decide(run["id"], "rejected", "MARKER-FEEDBACK")
    await studio.runner.run_once()
    assert "MARKER-FEEDBACK" in studio.llm.requests[1]
    with psycopg.connect(studio.test_db.admin) as conn:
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
    # bytea columns print as hex inside a row, so look for both forms.
    for text in ("MARKER-FEEDBACK", SUBMISSION["business_name"], "Draft 1"):
        assert text not in dump
        assert text.encode().hex() not in dump


async def test_null_characters_are_refused_before_a_run_starts(studio: Harness) -> None:
    error = await studio.call(
        "POST",
        f"{studio.project}/runs",
        status=422,
        json={"brief": SUBMISSION | {"goal": "Sell\x00bread"}},
        headers={"Idempotency-Key": uuid4().hex},
    )
    assert error["code"] == "validation_error"


async def test_unstorable_data_is_not_paid_for_again(studio: Harness) -> None:
    run = await studio.start()
    studio.llm.failures = [InvalidDataError("unsupported Unicode escape sequence")]
    await studio.runner.run_once()
    final = await studio.run_status(run["id"])
    assert (final["status"], final["error_code"]) == ("failed", "internal_error")


async def test_pending_approvals_cover_every_run_in_the_project(studio: Harness) -> None:
    first, second = await studio.start(), await studio.start()
    await studio.runner.run_once()
    await studio.runner.run_once()
    await studio.decide(first["id"], "rejected", "Again")
    await studio.runner.run_once()
    pending = await studio.call("GET", f"{studio.project}/approvals")
    artifacts = await studio.call("GET", f"{studio.project}/artifacts")
    versions = {a["id"]: (a["run_id"], a["version"]) for a in artifacts}
    assert [versions[p["artifact_id"]] for p in pending] == [(first["id"], 3), (second["id"], 2)]


async def test_a_person_can_own_three_organizations(studio: Harness) -> None:
    async def attempt() -> int:
        response = await studio.http.post(
            "/v1/organizations",
            json={"name": "More", "slug": f"m-{uuid4().hex[:10]}"},
            headers=studio.headers(),
        )
        return response.status_code

    codes = await asyncio.gather(*(attempt() for _ in range(5)))  # The harness already made one.
    assert sorted(codes) == [201, 201, 403, 403, 403]


async def test_decision_is_final(studio: Harness) -> None:
    run = await studio.start()
    await studio.runner.run_once()
    await studio.decide(run["id"], "approved")
    error = await studio.decide(run["id"], "rejected", "Changed my mind", status=409)
    assert error["code"] == "already_decided"


async def approve_new_version(studio: Harness) -> dict[str, Any]:
    run = await studio.start()
    await studio.runner.run_once()
    await studio.decide(run["id"], "approved")
    await studio.runner.run_once()
    artifacts = await studio.call("GET", f"{studio.project}/artifacts")
    newest: dict[str, Any] = artifacts[0]
    return newest


async def restore(studio: Harness, artifact: dict[str, Any], **kw: Any) -> Any:
    return await studio.call(
        "POST",
        f"{studio.org}/artifacts/{artifact['id']}/restore",
        **({"status": 201, "json": {"reason": "Client prefers the first one"}} | kw),
    )


async def test_an_earlier_approved_version_can_be_restored(studio: Harness) -> None:
    first, second = await approve_new_version(studio), await approve_new_version(studio)
    restored = await restore(studio, first)
    assert (restored["version"], restored["status"]) == (3, "approved")
    assert restored["content"] == first["content"] != second["content"]

    kept = await studio.call("GET", f"{studio.project}/artifacts")
    assert kept == [restored, second, first], "earlier versions stay exactly as they were"

    (record,) = await studio.call("GET", f"{studio.project}/recoveries")
    assert record["performed_by"] == str(studio.user)
    assert record["reason"] == "Client prefers the first one"
    assert (record["source_artifact_id"], record["artifact_id"]) == (first["id"], restored["id"])
    approval = (await studio.call("GET", f"{studio.org}/runs/{first['run_id']}/approvals"))[-1]
    assert (approval["artifact_id"], approval["status"]) == (restored["id"], "approved")
    assert approval["decided_by"] == str(studio.user)
    events = await studio.call("GET", f"{studio.org}/runs/{first['run_id']}/events")
    assert events[-1]["type"] == "artifact.restored"
    assert (await studio.run_status(first["run_id"]))["status"] == "succeeded"

    assert (await restore(studio, first, status=409))["code"] == "already_current"


async def test_restoring_the_same_version_twice_at_once_adds_one(studio: Harness) -> None:
    first = await approve_new_version(studio)
    await approve_new_version(studio)

    async def attempt() -> int:
        response = await studio.http.post(
            f"{studio.org}/artifacts/{first['id']}/restore",
            json={"reason": "Back to the first"},
            headers=studio.headers(),
        )
        return response.status_code

    assert sorted(await asyncio.gather(*(attempt() for _ in range(3)))) == [201, 409, 409]


async def test_restore_is_refused_without_a_reason_or_while_a_draft_waits(studio: Harness) -> None:
    first = await approve_new_version(studio)
    await approve_new_version(studio)
    for body in ({}, {"reason": "  "}, {"reason": None}):
        await restore(studio, first, status=422, json=body)
    run = await studio.start()
    await studio.runner.run_once()
    assert (await restore(studio, first, status=409))["code"] == "decision_pending"
    draft = (await studio.call("GET", f"{studio.project}/artifacts"))[0]
    assert (await restore(studio, draft, status=409))["code"] == "not_approved"
    await studio.decide(run["id"], "rejected", "No")
    await restore(studio, first)


async def test_only_owners_and_admins_restore(studio: Harness) -> None:
    first = await approve_new_version(studio)
    await approve_new_version(studio)
    for role, status in (("viewer", 403), ("editor", 403), ("admin", 201)):
        member = studio.test_db.add_user()
        studio.sql(
            "insert into studio.memberships (organization_id, user_id, role) values (%s, %s, %s)",
            studio.org.rsplit("/", 1)[1],
            member,
            role,
        )
        await restore(studio, first, user=member, status=status)
    outsider = studio.test_db.add_user()
    await restore(studio, first, user=outsider, status=404)
    await studio.call("GET", f"{studio.project}/recoveries", user=outsider, status=404)


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"comment": "Looks good"},
        {"decision": None},
        {"decision": ""},
        {"decision": "pending"},
        {"decision": "APPROVED"},
        {"decision": True},
        {"decision": "rejected"},
        {"decision": "approved", "decided_by": str(uuid4())},
    ],
)
async def test_a_decision_must_be_explicit_and_valid(studio: Harness, body: Any) -> None:
    run = await studio.start()
    await studio.runner.run_once()
    path = f"{studio.org}/runs/{run['id']}/approvals"
    (approval,) = await studio.call("GET", path)
    error = await studio.call(
        "POST", f"{studio.org}/approvals/{approval['id']}/decision", status=422, json=body
    )
    assert error["code"] == "validation_error"
    assert await studio.call("GET", path) == [approval], "it still waits for a decision"


async def test_revisions_are_limited(studio: Harness) -> None:
    run = await studio.start()
    for _ in range(3):
        await studio.runner.run_once()
        await studio.decide(run["id"], "rejected", "Again")
    await studio.runner.run_once()
    final = await studio.run_status(run["id"])
    assert (final["status"], final["error_code"]) == ("failed", "revisions_exhausted")


async def test_decision_made_before_the_worker_pauses_is_not_lost(studio: Harness) -> None:
    run = await studio.start()
    original = studio.runner._settle

    async def approve_first(*args: Any) -> None:
        await studio.decide(run["id"], "approved")
        await original(*args)

    studio.runner._settle = approve_first
    await studio.runner.run_once()
    studio.runner._settle = original
    assert (await studio.run_status(run["id"]))["status"] == "queued"
    await studio.runner.run_once()
    assert (await studio.run_status(run["id"]))["status"] == "succeeded"


async def test_crash_after_saving_does_not_pay_twice(studio: Harness) -> None:
    run = await studio.start()
    original = studio.runner._settle

    async def crash(*_: Any) -> None:
        raise SystemError("killed")

    studio.runner._settle = crash
    with pytest.raises(SystemError):
        await studio.runner.run_once()
    studio.runner._settle = original
    # Lose the checkpoints as well: the worst case, dying between the save and the checkpoint.
    studio.sql("delete from langgraph.checkpoints where thread_id = %s", run["id"])
    studio.sql(
        "update studio.workflow_runs set lease_expires_at = now() - interval '1s' where id = %s",
        run["id"],
    )
    await studio.runner.run_once()
    assert (await studio.run_status(run["id"]))["status"] == "awaiting_approval"
    assert len(studio.llm.requests) == 1


async def test_worker_that_lost_its_lease_cannot_write(studio: Harness) -> None:
    run = await studio.start()

    async def steal() -> None:
        studio.sql("update studio.workflow_runs set claimed_by = 'w2' where id = %s", run["id"])

    studio.llm.before_return = steal
    await studio.runner.run_once()
    assert await studio.call("GET", f"{studio.project}/artifacts") == []
    assert (await studio.run_status(run["id"]))["status"] == "running"


async def test_outage_is_retried_with_a_delay_then_recovers(studio: Harness) -> None:
    run = await studio.start()
    studio.llm.failures = [TransientLLMError("overloaded")]
    await studio.runner.run_once()
    assert (await studio.run_status(run["id"]))["status"] == "queued"
    assert not await studio.runner.run_once(), "the retry must wait"
    studio.sql("update studio.workflow_runs set available_at = now() where id = %s", run["id"])
    await studio.runner.run_once()
    assert (await studio.run_status(run["id"]))["status"] == "awaiting_approval"


async def last_event(studio: Harness, run: Any) -> tuple[str, dict[str, Any]]:
    event = (await studio.call("GET", f"{studio.org}/runs/{run['id']}/events"))[-1]
    return event["type"], event["detail"]


@pytest.mark.parametrize(("asked", "waited"), [(None, 15), (5, 15), (120.2, 121), (90_000, 3600)])
async def test_a_retry_waits_as_long_as_anthropic_asks(
    studio: Harness, asked: float | None, waited: int
) -> None:
    run = await studio.start()
    studio.llm.failures = [TransientLLMError("rate limited", retry_after=asked)]
    await studio.runner.run_once()
    kind, detail = await last_event(studio, run)
    assert (kind, detail) == ("run.retry_scheduled", {"attempt": 1, "delay_seconds": waited})


async def test_an_outage_ends_after_four_attempts(studio: Harness) -> None:
    run = await studio.start()
    studio.llm.failures = [TransientLLMError("overloaded") for _ in range(9)]
    for _ in range(6):
        await studio.runner.run_once()
        studio.sql("update studio.workflow_runs set available_at = now() where id = %s", run["id"])
    assert len(studio.llm.failures) == 5
    final = await studio.run_status(run["id"])
    assert (final["status"], final["error_code"]) == ("failed", "ai_provider_unavailable")


async def test_an_over_long_answer_is_corrected_within_the_run(studio: Harness) -> None:
    run = await studio.start()
    studio.llm.failures = [SchemaMismatchError(["summary: at most 1200 characters, not 1300"])]
    await studio.runner.run_once()
    assert (await studio.run_status(run["id"]))["status"] == "awaiting_approval"
    assert "at most 1200 characters, not 1300" in studio.llm.requests[0]


async def test_answers_that_stay_too_long_stop_the_run_and_leave_no_trace(studio: Harness) -> None:
    run = await studio.start()
    studio.llm.failures = [SchemaMismatchError(["MARKER-PROBLEM"]) for _ in range(2)]
    await studio.runner.run_once()
    final = await studio.run_status(run["id"])
    assert (final["status"], final["error_code"]) == ("failed", "agent_output_invalid")
    assert await studio.call("GET", f"{studio.project}/artifacts") == []
    with psycopg.connect(studio.test_db.admin) as conn:
        rows = conn.execute("select blob from langgraph.checkpoint_writes").fetchall()
    assert rows
    assert not any(b"MARKER-PROBLEM" in bytes(row[0]) for row in rows)


async def attempt_now(studio: Harness, run: Any) -> None:
    studio.sql("update studio.workflow_runs set available_at = now() where id = %s", run["id"])
    await studio.runner.run_once()


def paid_answers(studio: Harness, run: Any) -> int:
    with psycopg.connect(studio.test_db.admin) as conn:
        row = conn.execute(
            "select count(*) from studio.llm_usage where run_id = %s", (run["id"],)
        ).fetchone()
    assert row
    return int(row[0])


async def test_an_outage_during_the_correction_never_pays_for_a_third_answer(
    studio: Harness,
) -> None:
    """Every first answer is too long, and the service is down for every correction."""
    studio.llm.script = ["too_long", "outage"] * 4
    run = await studio.start()
    for _ in range(4):
        await attempt_now(studio, run)
    assert paid_answers(studio, run) == 2
    final = await studio.run_status(run["id"])
    assert (final["status"], final["error_code"]) == ("failed", "draft_answer_limit_reached")


async def test_a_good_answer_after_that_outage_is_kept(studio: Harness) -> None:
    studio.llm.script = ["too_long", "outage"]
    run = await studio.start()
    for _ in range(2):
        await attempt_now(studio, run)
    assert (await studio.run_status(run["id"]))["status"] == "awaiting_approval"
    assert paid_answers(studio, run) == 2


async def test_each_revision_may_be_corrected(studio: Harness) -> None:
    studio.llm.script = ["too_long", "good"] * 3
    run = await studio.start()
    for paid in (2, 4, 6):
        await studio.runner.run_once()
        assert (await studio.run_status(run["id"]))["status"] == "awaiting_approval"
        assert paid_answers(studio, run) == paid
        await studio.decide(run["id"], "rejected", "Again")


async def test_a_missing_key_stops_the_run_at_once_with_a_reason(
    studio: Harness, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("ANTHROPIC_CONFIG_DIR", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    client = create_client(api_key=None, base_url=None)
    studio.runner._llm_factory = lambda meter: ClaudeGateway(client, model="m", meter=meter)
    run = await studio.start()
    await studio.runner.run_once()
    final = await studio.run_status(run["id"])
    assert (final["status"], final["error_code"]) == ("failed", "ai_key_missing")
    assert await last_event(studio, run) == ("run.failed", {"error_code": "ai_key_missing"})


async def test_a_refusal_records_its_category(studio: Harness) -> None:
    run = await studio.start()
    studio.llm.failures = [AgentError(AgentErrorCode.REFUSED, "no", refusal_category="cyber")]
    await studio.runner.run_once()
    expected = {"error_code": "agent_refused", "refusal_category": "cyber"}
    assert await last_event(studio, run) == ("run.failed", expected)


async def test_monthly_token_limit_stops_the_call(studio: Harness) -> None:
    first = await studio.start()
    await studio.runner.run_once()
    studio.sql("update studio.organizations set monthly_token_limit = 1000")
    second = await studio.start()
    await studio.runner.run_once()
    assert (await studio.run_status(first["id"]))["status"] == "awaiting_approval"
    final = await studio.run_status(second["id"])
    assert (final["status"], final["error_code"]) == ("failed", "monthly_token_limit_reached")
    assert len(studio.llm.requests) == 1


async def test_repeated_request_returns_the_same_run(studio: Harness) -> None:
    key = uuid4().hex
    runs = await asyncio.gather(*(studio.start(key) for _ in range(3)))
    assert len({r["id"] for r in runs}) == 1


async def test_active_run_limit_holds_under_concurrency(studio: Harness) -> None:
    async def attempt() -> int:
        response = await studio.http.post(
            f"{studio.project}/runs",
            json={"brief": SUBMISSION},
            headers=studio.headers() | {"Idempotency-Key": uuid4().hex},
        )
        return response.status_code

    codes = await asyncio.gather(*(attempt() for _ in range(6)))
    assert sorted(codes) == [202, 202, 202, 429, 429, 429]


async def test_outsiders_get_404_everywhere(studio: Harness) -> None:
    run = await studio.start()
    await studio.runner.run_once()
    outsider = studio.test_db.add_user()
    for path in (
        f"{studio.org}/projects",
        studio.project,
        f"{studio.project}/artifacts",
        f"{studio.project}/runs",
        f"{studio.project}/approvals",
        f"{studio.org}/runs/{run['id']}",
        f"{studio.org}/runs/{run['id']}/events",
        f"{studio.org}/runs/{run['id']}/approvals",
    ):
        await studio.call("GET", path, user=outsider, status=404)
    approvals = await studio.call("GET", f"{studio.org}/runs/{run['id']}/approvals")
    await studio.call(
        "POST",
        f"{studio.org}/approvals/{approvals[0]['id']}/decision",
        user=outsider,
        status=404,
        json={"decision": "approved"},
    )
