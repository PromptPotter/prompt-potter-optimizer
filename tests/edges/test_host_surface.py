"""A host over stdio acts in the terminal's account as the in-process door does, and a refusal reads
alike at every door (`promptpotter/application/host_surface.py`)."""

import argparse
import asyncio
import base64
import contextlib
import dataclasses
import io
import json
import subprocess
import sys
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from enum import StrEnum
from pathlib import Path
from typing import Any, cast

import pytest
from factories import fact_root, workspace
from fastapi import APIRouter
from fastapi.testclient import TestClient
from pydantic import SecretStr
from world import World

from edges.security_world import _host_tenant, _HostTenant, _tree
from promptpotter.application.bulletins import AccountBulletins, account_bulletins
from promptpotter.application.caller import Caller
from promptpotter.application.commands import launching
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.embedded_run import host_dispatcher
from promptpotter.application.host_surface import CallTool, HostSession, HostTool
from promptpotter.application.initialization.mint import CyclePlan, arm_plans
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import PARAMS_FOR_READ, ReadParams
from promptpotter.config import settings as settings_mod
from promptpotter.domain.command_kinds import CommandKind, Door, NextAct, ReadKind
from promptpotter.domain.command_payloads import (
    ArmRequest,
    EditDraftCampaignPayload,
    HeadToHeadRequest,
    MintCampaignPayload,
    SetApiKeyPayload,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
)
from promptpotter.domain.draft_edit import ConfigEdit, EditDraftPatch, OptimizationOverrides
from promptpotter.domain.job import Job
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.identity.accounts import build_identity_bundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.main import app
from promptpotter.presentation.admin_bot import relayed
from promptpotter.presentation.api.routers.reads import mount_read
from promptpotter.presentation.cli import main as cli_main
from promptpotter.presentation.cli.commands.reads import rendered
from promptpotter.presentation.cli.main import READ_VERBS, Arg, ReadVerb, build_parser, read_verb
from promptpotter.presentation.mcp.server import _refused
from promptpotter.shared.errors import (
    SERVED_STATUS,
    BadRequestError,
    ConflictError,
    NotFoundError,
    OperatorInputError,
    PayloadInvalidError,
    PotterError,
)

pytestmark = pytest.mark.usefixtures("served_home")


async def test_a_host_files_no_kind_its_press_keeps_from_hosts() -> None:
    stores = workspace()
    keyed = SetApiKeyPayload(provider="openrouter", secret=SecretStr("sk-host-aaaa"))
    with pytest.raises(BadRequestError):
        await (await host_dispatcher(stores)).dispatch(CommandCall(keyed, door=Door.HOST))
    assert not stores.api_keys.load(), "a host set the account's own key"


type _HostCall = Callable[[str, dict[str, Any]], dict[str, Any]]


@contextmanager
def _stdio_host(host: subprocess.Popen[str], stderr: Path) -> Iterator[_HostCall]:
    """The real stdio server as a host spawns it (`conftest.py::stdio_host`), spoken to in its own
    wire: one JSON-RPC message per line. A call answers its response, a refusal as an error or an
    ``isError`` result alike."""
    assert host.stdin is not None and host.stdout is not None
    stdin, stdout = host.stdin, host.stdout
    asked = 0

    def send(message: dict[str, Any]) -> None:
        stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        stdin.flush()

    def ask(method: str, params: dict[str, Any]) -> dict[str, Any]:
        nonlocal asked
        asked += 1
        send({"id": asked, "method": method, "params": params})
        while True:
            line = stdout.readline()
            assert line, f"the server exited before answering {method}"
            said = json.loads(line)
            if said.get("id") == asked and "method" not in said:
                return cast(dict[str, Any], said)

    def call(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        said = ask("tools/call", {"name": name, "arguments": arguments})
        return said.get("result") or {"isError": True, "content": said.get("error")}

    try:
        hello = {"name": "test-host", "version": "0"}
        opened = ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": hello})
        assert "result" in opened, opened
        send({"method": "notifications/initialized"})
        yield call
    finally:
        # A closed stdin ends the server; its world then names any send no route answered. What
        # it still says is drained: a wait on an unread pipe leaves the host blocked writing.
        host.communicate()
        said = stderr.read_text(encoding="utf-8", errors="replace")[-4000:]
        assert host.returncode == 0, f"the host exited unclean or sent past the world: {said}"


@pytest.fixture
def stdio_tenant(stdio_host: tuple[Any, Path, str | None], monkeypatch: pytest.MonkeyPatch) -> _HostTenant:
    """`host_tenant` on the account the stdio host acts in: its tenant, in its home."""
    _, home, tenant = stdio_host
    assert tenant is not None
    monkeypatch.setenv("PROMPTPOTTER_HOME", str(home))
    return _host_tenant(tenant)


# One spawned host answers every act; the edits run on the draft its upload opened.
@pytest.mark.usefixtures("offline")
async def test_a_host_over_stdio_acts_in_the_terminals_account_as_the_in_process_door_does(
    stdio_tenant: _HostTenant, stdio_host: tuple[Any, Path, str | None]
) -> None:
    _, _, _, answered, keyed, upload = stdio_tenant
    was = await answered("user-settings", {})
    beside = await answered("ingest-upload", keyed(upload))
    with _stdio_host(stdio_host[0], stdio_host[1].parent / "stderr") as host:
        # A command lands in the terminal principal's account, which a read then answers alike.
        flipped = not was["demo_mode_enabled"]
        sent = host("set-user-settings", keyed({"demo_mode_enabled": flipped}))
        assert not sent.get("isError"), sent["content"]
        here = await answered("user-settings", {})
        there = host("user-settings", {})
        assert here == there.get("structuredContent") == {"demo_mode_enabled": flipped}, (
            "a command over stdio landed in another account than the terminal's"
        )

        # The bytes arrive base64 and open the draft the in-process door opens from them.
        opened = host("ingest-upload", keyed(upload))
        assert not opened.get("isError"), opened["content"]
        draft = opened["structuredContent"]
        reopened = await answered("draft", {"draft_id": draft["draft_id"]})
        assert reopened["draft"] == draft, "the stdio draft is not the one a read reopens"
        # The pipeline answers for its subject, the draft, by its id.
        for opened_draft in (draft, beside):
            assert opened_draft["pipeline"].pop("campaign_id") == opened_draft["draft_id"]
        moved = {key for key in draft if draft[key] != beside[key]}
        assert moved == {"draft_id", "created_at"}, f"the two doors parsed one file apart: {moved}"

        # A payload nesting a model is digested in a process that built none of it before.
        patched = {"draft_id": draft["draft_id"], "patch": {"slug": "sums-host"}}
        edited = host("edit-draft-campaign", keyed(patched))
        assert not edited.get("isError"), edited["content"]


@pytest.mark.usefixtures("offline")
async def test_a_key_names_one_act_its_bytes_included_a_corrected_file_under_it_is_refused(
    host_tenant: _HostTenant,
) -> None:
    _, _, _, answered, keyed, upload = host_tenant
    reused = keyed(upload)
    first = await answered("ingest-upload", reused)
    assert await answered("ingest-upload", reused) == first, "a retried act was not answered as it was first"
    corrected = base64.b64encode(b"question,answer\n2+2,4\n3+3,6\n1+1,2\n4+4,8\n").decode()
    with pytest.raises(PotterError) as raised:
        await answered("ingest-upload", {**reused, "blob": corrected})
    assert "idempotency_key_reused" in json.dumps(Refusal.of(raised.value).model_dump(mode="json")), (
        "a reused key on other bytes replayed the first act's answer"
    )


@pytest.mark.usefixtures("offline")
async def test_a_null_edit_drops_the_drafts_own_override_so_start_never_launches_a_value_taken_back(
    host_tenant: _HostTenant,
) -> None:
    _, _, _, answered, keyed, upload = host_tenant
    draft = await answered("ingest-upload", keyed(upload))
    laid = []
    for value in (None, 7, None):
        edit = {"config": {"optimization": {"nodes": {"adaptive_queue": {"config": {"sp_budget_round": value}}}}}}
        sent = await answered("edit-draft-campaign", keyed({"draft_id": draft["draft_id"], "patch": edit}))
        laid.append(sent["config"])
    assert laid[0] != laid[1] and laid[2] == laid[0], "a reset left the draft's own override in what Start launches"


@pytest.mark.usefixtures("offline")
async def test_a_reopen_of_a_draft_its_queued_start_holds_serves_that_starts_stage_and_command(
    monkeypatch: pytest.MonkeyPatch, host_tenant: _HostTenant
) -> None:
    # Never a Start refused before it: the reopened page follows it.
    _, caller, _, answered, keyed, upload = host_tenant
    draft = await answered("ingest-upload", keyed(upload))
    full = JobRegistry(caller.stores.jobs_dir, capacity=lambda _live: 0)

    async def started() -> tuple[CommandCall[Any], Job]:
        call = CommandCall(StartCheckinPayload(draft_id=draft["draft_id"]), uuid.uuid4().hex, door=Door.HOST)
        sent = await CommandDispatcher(caller.stores, job_registry=full).answer(launching.start_checkin, call)
        (asked,) = sent.result.launches
        return call, full.known(asked.job_id)

    with pytest.raises(PayloadInvalidError):
        await started()
    monkeypatch.setattr(launching, "assert_origin_ready", lambda _draft, _pipeline: None)
    start, queued_start = await started()
    assert queued_start.queued, "guard: the Start was not queued"
    reopened = await answered("draft", {"draft_id": draft["draft_id"]})
    assert reopened["start"] == {"stage": "queued", "command_id": start.command_id}, (
        "a reopen served another Start than the one holding its draft"
    )
    withdrawn = await asyncio.to_thread(full.cancel_queued, queued_start.job_id)
    assert withdrawn is not None, "guard: its place in line was not withdrawn"
    assert (await answered("draft", {"draft_id": draft["draft_id"]}))["start"] is None, (
        "a withdrawn Start still held its reopened draft"
    )


@pytest.mark.usefixtures("offline")
async def test_a_start_queued_and_handed_on_still_holds_its_draft_against_a_second_start(
    monkeypatch: pytest.MonkeyPatch, host_tenant: _HostTenant
) -> None:
    _, caller, _, answered, keyed, upload = host_tenant
    draft = await answered("ingest-upload", keyed(upload))
    full = JobRegistry(caller.stores.jobs_dir, capacity=lambda _live: 0)
    monkeypatch.setattr(launching, "assert_origin_ready", lambda _draft, _pipeline: None)
    start = StartCheckinPayload(draft_id=draft["draft_id"])
    sender = CommandDispatcher(caller.stores, job_registry=full)
    first = await sender.answer(launching.start_checkin, CommandCall(start, "first", door=Door.HOST))
    assert full.known(first.result.launches[0].job_id).queued, "guard"
    with pytest.raises(ConflictError) as held:
        await sender.dispatch(CommandCall(start, "second", door=Door.HOST))
    assert held.value.code == "draft_held", "a second Start landed beside a queued one"


@pytest.mark.usefixtures("offline")
async def test_a_head_to_head_start_closes_the_client_its_arms_were_planned_on(
    monkeypatch: pytest.MonkeyPatch, host_tenant: _HostTenant
) -> None:
    _, caller, _, answered, keyed, upload = host_tenant
    draft = await answered("ingest-upload", keyed(upload))
    resolved = EditDraftPatch(
        raw_task_description="Answer it.",
        column_query="question",
        column_ground_truth="answer",
        config=ConfigEdit.model_validate({"dataset_split": {"bench": 1}}),
    )
    dispatcher = CommandDispatcher(caller.stores)
    edit = EditDraftCampaignPayload(draft_id=draft["draft_id"], patch=resolved)
    await dispatcher.dispatch(CommandCall(edit, "edit", door=Door.HOST))
    monkeypatch.setattr(launching, "assert_origin_ready", lambda _draft, _pipeline: None)
    arms = HeadToHeadRequest(
        head_to_head_id="duel",
        arms=[
            ArmRequest(arm_key=key, optimization=OptimizationOverrides(optimizer=opt))
            for key, opt in (("a", "potter"), ("b", "potter"))
        ],
        budget=Budget(usd=50.0, rounds=1),
    )
    start = StartCheckinPayload(draft_id=draft["draft_id"], head_to_head=arms)
    call = CommandCall(start, "k", door=Door.HOST, here=True, slot="host")
    planned: list[CyclePlan] = []

    async def plans(*args: Any, **kwargs: Any) -> list[CyclePlan]:
        planned.extend(made := await arm_plans(*args, **kwargs))
        return made

    monkeypatch.setattr(launching, "arm_plans", plans)
    # Its arms are left to this process, which runs none: each job's own act plans its seat again.
    answer = await dispatcher.answer(launching.start_checkin, call)
    for arm in answer.result.launches:
        await asyncio.to_thread(dispatcher.job_registry.release, arm.job_id, RuntimeError("left unrun"))
    client = planned[0].session.backend_client
    assert client.http.is_closed, "a head-to-head's ask left the backend client its arms planned on open"


async def test_a_knob_sent_at_its_default_is_another_act_than_the_knob_unsent(host_tenant: _HostTenant) -> None:
    # One key names one of them.
    caller = host_tenant.caller
    halting = {"dataset_name": "no-such-dataset", "optimization": {"halt_at_fitness": 0.9}}
    pair = [halting, {**halting, "optimization": {"halt_at_fitness": 0.9, "optimizer": "potter"}}]
    dispatcher = CommandDispatcher(caller.stores)
    with pytest.raises(PotterError) as first_refusal:
        await dispatcher.dispatch(CommandCall(MintCampaignPayload.model_validate(pair[0]), "k", door=Door.HOST))
    assert first_refusal.value.code != "idempotency_key_reused"
    with pytest.raises(PotterError) as reused:
        await dispatcher.dispatch(CommandCall(MintCampaignPayload.model_validate(pair[1]), "k", door=Door.HOST))
    assert reused.value.code == "idempotency_key_reused"


async def test_a_caller_without_the_rung_is_refused_at_the_dispatchers_gate_whatever_the_door(
    host_tenant: _HostTenant,
) -> None:
    # A host session serves the stdio door and the HTTP one alike; nothing of its upload is kept.
    _, caller, _, _, keyed, upload = host_tenant
    stores = caller.stores
    unranked = dataclasses.replace(stores.identity, capabilities=frozenset())
    session = HostSession(Caller.holding(dataclasses.replace(stores, identity=unranked)))
    before = await asyncio.to_thread(_tree, stores)
    with pytest.raises(NotFoundError):
        await session.answer(CallTool("ingest-upload", keyed(upload)))
    assert await asyncio.to_thread(_tree, stores) == before, "a refused upload was kept"


# An act a refusal serves is pressed as served: its value is the field's own JSON type.
def test_a_served_from_round_act_pressed_through_the_api_is_admitted_by_its_payload(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    act = NextAct(kind=CommandKind.START_RUN, field="mode.from_round", value=2)
    served = Refusal(code="command_rejected", message="m", details={}, next_acts=(act,)).model_dump(mode="json")
    pressed = NextAct.model_validate_json(json.dumps(served["next_acts"][0]))
    monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", "off")
    monkeypatch.setattr(
        app.state, "job_registry", JobRegistry(tmp_path / "queue" / "jobs", capacity=lambda _live: 0), raising=False
    )
    signed_in = build_identity_bundle(IdentityPaths(fact_root().projects_root))
    monkeypatch.setattr(app.state, "identity_bundle", signed_in, raising=False)
    posted = TestClient(app).post(
        f"/api/v1/commands/{CommandKind.START_RUN}",
        json={"campaign_id": "c1", "cycle_id": "k1", **pressed.payload},
        headers={"Idempotency-Key": uuid.uuid4().hex},
    )
    # Past the payload, the address answers: no such campaign.
    assert posted.status_code == SERVED_STATUS[NotFoundError.code], (
        f"the served act's own value was refused by the payload it fills: {posted.json()}"
    )


# The flags refuse in the sentence the refused start-run's value carries.
async def test_one_refused_start_run_asked_in_process_is_the_value_every_door_renders(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], host_tenant: _HostTenant
) -> None:
    _, _, session, _, keyed, _ = host_tenant
    queuing = JobRegistry(tmp_path / "queue" / "jobs", capacity=lambda _live: 0)
    run = {"campaign_id": "c1", "cycle_id": "k1", "budget": {"usd": "abc"}}
    with pytest.raises(PotterError) as raised:
        await session.answer(CallTool("start-run", keyed(run)))
    value = Refusal.of(raised.value).model_dump(mode="json")
    assert value["details"]["errors"], "guard: the refused start-run named no field"
    monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", "off")
    monkeypatch.setattr(app.state, "job_registry", queuing, raising=False)
    signed_in = build_identity_bundle(IdentityPaths(fact_root().projects_root))
    monkeypatch.setattr(app.state, "identity_bundle", signed_in, raising=False)
    posted = TestClient(app).post(
        f"/api/v1/commands/{CommandKind.START_RUN}", json=run, headers={"Idempotency-Key": uuid.uuid4().hex}
    )
    served = posted.json()
    assert served.pop("error_id"), "the envelope named no log line"
    assert served == value, "REST served the refusal another way"
    assert _refused(raised.value).error.data == value, "an MCP request served it another way"

    async def raising(_args: argparse.Namespace) -> Any:
        raise raised.value

    monkeypatch.setattr(cli_main, "verb_handler", lambda _verb: raising)
    monkeypatch.setattr(sys, "argv", ["promptpotter", "--json", "reindex"])
    with pytest.raises(SystemExit):
        # The terminal runs its own loop, so off this test's.
        await asyncio.to_thread(cli_main.main)
    said = capsys.readouterr()
    assert json.loads(said.out) == value, "the terminal's --json served it another way"
    assert not said.err, "the terminal's --json said the refusal on a second stream"
    monkeypatch.setattr(sys, "argv", ["promptpotter", "reindex"])
    with pytest.raises(SystemExit):
        await asyncio.to_thread(cli_main.main)
    assert capsys.readouterr().err.startswith(f"Error: {value['message']}"), "the terminal reworded it"
    # A flag accepts the text it always did, and refuses in the sentence the model refuses with.
    flags = cli_main._PARSER.parse_args(["new", "x", "--max-tokens", "1_000"])
    assert flags.max_tokens.tokens == 1000, "a flag refused a count it always accepted"
    for argv, sentence in (
        (["new", "x", "--max-usd", "null"], "usd: "),
        (["new", "x", "--max-usd", "abc"], value["message"].removeprefix("budget.")),
    ):
        monkeypatch.setattr(sys, "argv", ["promptpotter", *argv])
        with pytest.raises(SystemExit):
            cli_main.main()
        assert sentence in capsys.readouterr().err, f"`{' '.join(argv)}` was not refused in it"


def test_a_union_field_refused_at_every_door_is_one_entry_naming_its_bound(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    queuing = JobRegistry(tmp_path / "queue" / "jobs", capacity=lambda _live: 0)
    monkeypatch.setattr(app.state, "job_registry", queuing, raising=False)
    pressed = {"campaign_id": "c", "cycle_id": "y", "cells": "bogus"}
    with pytest.raises(PayloadInvalidError) as raised:
        OperatorInputError.validating(SetSampleLookaheadPayload, pressed)
    entries = raised.value.details["errors"]
    assert [entry["loc"] for entry in entries] == [["cells"]], f"a branch per entry: {entries}"
    assert "1" in entries[0]["msg"], f"the count's bound went unsaid: {entries}"
    monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", "off")
    signed_in = build_identity_bundle(IdentityPaths(fact_root().projects_root))
    monkeypatch.setattr(app.state, "identity_bundle", signed_in, raising=False)
    posted = TestClient(app).post(
        f"/api/v1/commands/{CommandKind.SET_SAMPLE_LOOKAHEAD}",
        json=pressed,
        headers={"Idempotency-Key": uuid.uuid4().hex},
    )
    assert posted.json()["details"]["errors"] == entries, "REST refused the same field another way"


def test_a_read_declared_by_its_row_alone_reaches_every_door(world: World) -> None:
    """The route, the host tool, the terminal's verb and text and the bot's relay read one row."""

    class _Probe(StrEnum):
        READ = "probe-bulletins"

    probe = cast(ReadKind, _Probe.READ)

    class _ProbeParams(
        ReadParams,
        read=probe,
        route="/probe/bulletins",
        render="application.views.render.answers:bulletins",
        relayed=True,
    ):
        """A read no catalogue names."""

        def answer(self, caller: Caller) -> AccountBulletins:
            return account_bulletins(caller.stores)

    READ_VERBS[probe] = ReadVerb("probe", "What the host posted.", (Arg("--seen"),))
    try:
        route = mount_read(APIRouter(), _ProbeParams)
        assert (route.path, route.name, vars(route)["response_model"]) == (
            "/probe/bulletins",
            "probe-bulletins",
            AccountBulletins,
        ), "the mount read another route off the row"
        tool = HostTool(probe)
        assert tool.read_only and tool.model is _ProbeParams, "the host offered another tool"
        caller = Caller(world.stores)
        render = rendered(_ProbeParams)
        assert render is not None, "the row's renderer went unread"
        said = render(_ProbeParams(), _ProbeParams().answer(caller), caller)
        assert said.human == "none", f"the terminal said another answer: {said.human}"
        verb, helped = read_verb(probe), io.StringIO()
        with contextlib.redirect_stdout(helped), pytest.raises(SystemExit):
            build_parser([verb]).parse_args(["probe", "--help"])
        text = helped.getvalue()
        assert "What the host posted." in text and "--seen" in text, f"--help said: {text}"
        assert "probe" in relayed([verb]), "the bot dropped a read its row relays"
    finally:
        del PARAMS_FOR_READ[probe], READ_VERBS[probe]
