"""The command state machine: what a command reads after its act returned, raised, or its filer died
(`promptpotter/infrastructure/store/command_log.py`)."""

import asyncio
import contextlib
import functools
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import replace
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import workspace
from offline_world import Router
from pydantic import SecretStr
from world import Shared, World, minted_plans

from edges.factories import declaration_of, minted_inner_tree, run_holding
from edges.identity_world import _DeclaredLaunch, _MintedRoot
from edges.security_world import _GONE_FILER, _forked
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands import campaign_acts, launching, measuring
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Handled, replay_of
from promptpotter.application.datasets.authored import effective_config
from promptpotter.application.datasets.draft_campaign import new_draft
from promptpotter.application.hierarchy_subtree import hierarchy_subtree
from promptpotter.application.host_surface import HostSession, TaskResultOf
from promptpotter.application.initialization.mint import fresh_campaign_id, resolve_cycle_plan
from promptpotter.application.initialization.open_cycle import EnteredCycle, enter_cycle
from promptpotter.application.initialization.wiring import declare_run_wiring
from promptpotter.application.jobs.launcher.admission import PassStoppedError, admitted, paid_pass, request_jobs
from promptpotter.application.jobs.reaper import sweep_dead_cycles
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.run_phase_control import RunBoundary, RunControl
from promptpotter.application.session import Session
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.checkin_draft import DatasetBasis
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedJob, StandingEffect
from promptpotter.domain.command_events import CommandAckRecord, CommandRecord
from promptpotter.domain.command_kinds import INNER_PAUSE_REFUSAL, INNER_TREE_REFUSAL, CommandKind, Door, filable
from promptpotter.domain.command_payloads import (
    UNARMED,
    AcceptTermsPayload,
    BlockEmailPayload,
    CancelPayload,
    CommandPayload,
    DeleteCampaignPayload,
    DeleteCyclePayload,
    DiscardDraftPayload,
    EditDraftCampaignPayload,
    ForkCyclePayload,
    LookaheadPress,
    LoopPayload,
    MintCampaignPayload,
    PauseCyclePayload,
    ResolveOriginPayload,
    SetApiKeyPayload,
    SetSampleLookaheadPayload,
    SetUserSettingsPayload,
    SkipSearchpointPayload,
    StartCheckinPayload,
    SubmitArmsPayload,
    SubmittedArm,
    VerifyCandidatePayload,
)
from promptpotter.domain.cycle_paths import CycleDir, CycleHop, Subject
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.hierarchy import HierarchyCampaign, RunAdmission
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.phases import LOOKAHEAD_NO_RUN, PAUSE_NO_RUN, RUN_PHASE_INFO, RunPhase, StopReason
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.records.run_phase import ArmsGate, Running, RunPhaseRecord
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.account_trail import workspace_lines
from promptpotter.infrastructure.store.command_log import CommandLog
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.infrastructure.store.user_store import UserStore
from promptpotter.shared.errors import ConflictError, NotFoundError, PayloadInvalidError, PotterError
from promptpotter.shared.identity import (
    CAMPAIGN_BABYSIT_CAP,
    CAMPAIGN_LOOKAHEAD_CAP,
    IdentityContext,
    acting_principal,
    default_identity,
)
from promptpotter.shared.measurement_context import MeasurementRole

type _Reading = tuple[str, str, str, str, int]


async def _returns() -> None:
    return None


async def _midway(started: asyncio.Event, release: asyncio.Event) -> None:
    started.set()
    await release.wait()


class _Log:
    """The account's log, and the verify acts a fact sets: each command read as every door reads
    it, `(its status as the log folds it, its reading by id, that reading past its cancel, a
    retry's answer, its acks)`."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, hop: CycleHop) -> None:
        self.stores = stores = workspace()
        self.sender = CommandDispatcher(stores)
        self.hop = hop
        self.acts: dict[str, Callable[[], Awaitable[None]]] = {}
        # What the walk a pass's act stands for reads of its run control, by its row.
        self.controls: dict[str, str] = {}

        async def acting(dispatched: Any) -> None:
            await self.acts[getattr(dispatched.payload, "candidate_id", "settings")]()

        monkeypatch.setattr(measuring, "verify_candidate", acting)

    def verify(self, key: str, hop: CycleHop | None = None) -> CommandCall[Any]:
        at = hop or self.hop
        payload = VerifyCandidatePayload(campaign_id=at.campaign_id, cycle_id=at.cycle_id, candidate_id=key)
        return CommandCall(payload, key, door=Door.HOST)

    def first(self, key: str) -> str | None:
        book = self.stores.commands.book()
        return next((r.command_id for _, r in book.lines() if r.idempotency_key == key), None)

    def folded(self, key: str) -> tuple[str, int]:
        book, command_id = self.stores.commands.book(), self.first(key)
        filed = None if command_id is None else book.filing(command_id)
        if command_id is None or filed is None:
            return "-", 0
        acked = sum(
            isinstance(e, CommandAckRecord) and e.command_id == command_id for e in book.subject_events(filed.subject)
        )
        return str(book.status(command_id)), acked

    async def retried(self, key: str, call: CommandCall[Any] | None) -> str:
        if call is None:
            return "-"
        self.acts[key], filed = _returns, self.first(key)
        try:
            got = await self.sender.dispatch(call)
        except PotterError as refused:
            return type(refused).__name__
        return "replayed" if got.accepted.command_id == filed else "re-filed"

    async def reading(self, key: str, retry: CommandCall[Any] | None) -> _Reading:
        status, acked = self.folded(key)
        command_id = self.first(key)
        if command_id is None:
            return status, "-", "-", await self.retried(key, retry), acked

        def read() -> str:
            return read_command(self.stores, self.sender.job_registry, command_id).status

        before = read()
        try:
            cancel = CancelPayload(command_id=command_id)
            await self.sender.dispatch(CommandCall(cancel, door=Door.HOST))
            after = read()
        except PotterError as refused:
            after = refused.code
        return status, before, after, await self.retried(key, retry), acked

    def stays_ended(self, key: str) -> bool:
        """An ended command never moves again: a stray ack after its end folds to nothing."""
        command_id, (ended, _) = self.first(key), self.folded(key)
        assert command_id is not None
        stray = StandingEffect(hold=None)
        self.stores.commands.append(CommandAckRecord(command_id=command_id, status="accepted", effect=stray))
        self.stores.commands.ack(command_id, "applied")
        return self.stores.commands.book().status(command_id) == ended

    def cancel_outlived(self, key: str) -> bool:
        command_id = self.first(key)
        assert command_id is not None
        return self.stores.commands.book().stop(command_id) is not None

    def walking(
        self, call: CommandCall[Any], subject: Subject, row: str, *, cancel: bool
    ) -> Callable[[], Awaitable[None]]:
        """The act of a pass: its walk, cancelled first or not, reads its run control."""

        async def walked() -> None:
            if cancel:
                stop = CancelPayload(command_id=call.command_id)
                await self.sender.dispatch(CommandCall(stop, door=Door.HOST))
            walk = RunControl(commands=self.stores.commands, enclosing=(subject,), acting=(call.command_id,))
            self.controls[row] = "stopping" if walk.pause_requested() else "running"

        return walked

    def standing(self, key: str) -> tuple[object, ...]:
        book, command_id = self.stores.commands.book(), self.first(key)
        assert command_id is not None
        return book.filing(command_id), book.status(command_id), self.folded(key)


@pytest.fixture
def command_log(monkeypatch: pytest.MonkeyPatch, world: World, ran_24: Shared) -> _Log:
    world.adopt(ran_24)
    return _Log(monkeypatch, ran_24.made)


def _refusal_said(admission: RunAdmission) -> str:
    return "" if admission.refusal is None else admission.refusal.message


_DONE = ("applied", "completed", "completed", "replayed", 1)


_CANCELLED = ("cancelled", "cancelled", "cancelled", "re-filed", 1)


_UNFILED = ("-", "-", "-", "-", 0)


async def test_a_verify_whose_act_returned_reads_applied_and_its_retry_replays(command_log: _Log) -> None:
    # A command never sent reads unfiled beside it.
    log = command_log
    log.acts["done"] = _returns
    await log.sender.dispatch(log.verify("done"))
    assert await log.reading("done", log.verify("done")) == _DONE
    assert log.stays_ended("done"), "an ended command moved on a stray ack"
    assert await log.reading("never-sent", None) == _UNFILED


async def test_a_passs_cancel_is_its_pause_read_by_that_pass_alone(command_log: _Log) -> None:
    # It stands while the pass acts, and the pass ends on what it banked, so a retry answers that.
    log = command_log
    stopped = log.verify("stopped")
    row = f"{log.hop.cycle_id}, its pass cancelled"
    log.acts["stopped"] = log.walking(stopped, log.stores.campaigns.subject(log.hop), row, cancel=True)
    await log.sender.dispatch(stopped)
    assert await log.reading("stopped", log.verify("stopped")) == _DONE
    assert log.controls == {row: "stopping"}, "the pass did not read its cancel as its pause"
    assert not log.cancel_outlived("stopped"), "a cancel outlived its pass"


async def test_a_command_whose_act_still_runs_reads_filed_and_a_retry_answers_that_act(command_log: _Log) -> None:
    log = command_log
    started, release = asyncio.Event(), asyncio.Event()
    log.acts["alive"] = functools.partial(_midway, started, release)
    flight = asyncio.ensure_future(log.sender.dispatch(log.verify("alive")))
    await started.wait()
    assert await log.reading("alive", None) == ("filed", "working", "working", "-", 0)
    retry = asyncio.ensure_future(log.sender.dispatch(log.verify("alive")))
    release.set()
    first, again = await flight, await retry
    assert again.accepted.command_id == first.accepted.command_id, "a key acted twice"


# The next pass walks the dead pass's cycle, and the reused id is the dead command's.
async def test_a_command_whose_filer_died_reads_cancelled_and_its_id_stays_the_logs_own(command_log: _Log) -> None:
    # Every door reads it ended, and neither a run boundary nor the next pass on its cycle reads it.
    log, stores = command_log, command_log.stores
    dead = log.verify("dead")
    stores.commands.file(
        CommandRecord(
            command_id=dead.command_id,
            kind=dead.kind,
            payload=dead.payload,
            idempotency_key="dead",
            act_digest=dead.payload.act_digest(),
            issued_by=acting_principal(stores.identity),
            subject=stores.campaigns.subject(log.hop).key,
            filer=_GONE_FILER,
        )
    )
    cancelled = ("cancelled", "cancelled", "cancelled", "-", 0)
    assert await log.reading("dead", None) == cancelled
    stores.campaigns.void_inbox(log.hop)
    after_dead = log.verify("after-dead")
    row = "the next pass on a dead pass's cycle"
    log.acts["after-dead"] = log.walking(after_dead, stores.campaigns.subject(log.hop), row, cancel=False)
    await log.sender.dispatch(after_dead)
    assert log.controls == {row: "running"}, "the next pass read a dead pass's cancel"
    # An id is the log's own: a call under one already filed is refused inside the filing.
    reused = CommandCall(log.verify("reused").payload, "reused", command_id=dead.command_id, door=Door.HOST)
    assert await log.reading("reused", reused) == ("-", "-", "-", "ConflictError", 0)


async def test_a_command_whose_filing_raised_reads_unfiled_and_its_retry_files_it(
    monkeypatch: pytest.MonkeyPatch, command_log: _Log
) -> None:
    log = command_log
    real_file = CommandLog.file

    def record_cut(commands: CommandLog, record: CommandRecord) -> None:
        if record.idempotency_key == "cut":
            raise OSError("disk gone at the filing")
        real_file(commands, record)

    log.acts["cut"] = _returns
    with monkeypatch.context() as cut:
        cut.setattr(CommandLog, "file", record_cut)
        with pytest.raises(OSError):
            await log.sender.dispatch(log.verify("cut"))
    assert await log.reading("cut", log.verify("cut")) == ("-", "-", "-", "re-filed", 0)


async def test_a_call_or_a_process_ended_mid_act_ends_its_command_by_what_ended_it(command_log: _Log) -> None:
    # A call cancelled, an interrupt and an exit end it cancelled; any other raise, rejected.
    log = command_log
    started, release = asyncio.Event(), asyncio.Event()
    log.acts["cancelled"] = functools.partial(_midway, started, release)
    flight = asyncio.ensure_future(log.sender.dispatch(log.verify("cancelled")))
    await started.wait()
    flight.cancel()
    with pytest.raises(asyncio.CancelledError):
        await flight
    assert await log.reading("cancelled", log.verify("cancelled")) == _CANCELLED
    assert log.stays_ended("cancelled"), "an ended command moved on a stray ack"

    def raising(raised: BaseException) -> Callable[[], Awaitable[None]]:
        async def act() -> None:
            raise raised

        return act

    failed = ("rejected", "failed", "failed", "re-filed", 1)
    for raised, read in ((KeyboardInterrupt(), _CANCELLED), (SystemExit(1), _CANCELLED), (RuntimeError(), failed)):
        name = type(raised).__name__
        log.acts[name] = raising(raised)
        with pytest.raises(type(raised)):
            await log.sender.dispatch(log.verify(name))
        assert await log.reading(name, log.verify(name)) == read, f"{name} left its act misread"
    assert log.stays_ended("RuntimeError"), "an ended command moved on a stray ack"


async def test_deleting_its_campaign_its_cycle_or_its_draft_moves_nothing_of_a_command(
    monkeypatch: pytest.MonkeyPatch, command_log: _Log, offline: Router, tmp_path: Path
) -> None:
    # The log is the account's, so nothing of the command moves; its retry answers off its end,
    # never its target's checks: a verify keeps its answer, an edit reads its draft as it is now.
    log, stores = command_log, command_log.stores
    for name, keep in (("kept", True), ("dropped", False)):
        owner = await World(stores, offline, tmp_path / name).minted()
        log.acts[name] = _returns
        await log.sender.dispatch(log.verify(name, owner))
        before = log.standing(name)
        gone = DeleteCampaignPayload(campaign_id=owner.campaign_id, keep_results=keep)
        await log.sender.dispatch(CommandCall(gone, door=Door.HOST))
        assert log.standing(name) == before, f"deleting {name} moved its command"
        assert await log.reading(name, log.verify(name, owner)) == _DONE
    stub = _forked(stores, log.hop)
    log.acts["stub"] = _returns
    await log.sender.dispatch(log.verify("stub", stub))
    before = log.standing("stub")
    gone_cycle = DeleteCyclePayload(campaign_id=stub.campaign_id, cycle_id=stub.cycle_id)
    await log.sender.dispatch(CommandCall(gone_cycle, door=Door.HOST))
    assert log.standing("stub") == before, "deleting its cycle moved its command"
    assert await log.reading("stub", log.verify("stub", stub)) == _DONE
    discarded, edit = await _drafted(monkeypatch, log, "discarded")
    before = log.standing("discarded")
    await log.sender.dispatch(CommandCall(DiscardDraftPayload(draft_id=discarded), door=Door.HOST))
    assert log.standing("discarded") == before, "discarding its draft moved its command"
    discarded_reading = ("applied", "completed", "completed", "NotFoundError", 1)
    assert await log.reading("discarded", edit) == discarded_reading


async def _drafted(monkeypatch: pytest.MonkeyPatch, log: _Log, key: str) -> tuple[str, CommandCall[Any]]:
    """A draft written under *key* and its edit sent, the edit an act that returns."""

    async def edited(_: object) -> None:
        await _returns()

    monkeypatch.setattr(campaign_acts, "edit_draft_campaign", edited)
    draft = new_draft(slug=key, basis=DatasetBasis(dataset=key), n_samples=1, sample_preview=[], headers=[])
    log.stores.drafts.write_draft(draft)
    patch = EditDraftCampaignPayload(draft_id=draft.draft_id, patch=EditDraftPatch())
    edit = CommandCall(patch, key, door=Door.HOST)
    await log.sender.dispatch(edit)
    return draft.draft_id, edit


# The Start's retry and its draft's edit are read after the mint and close that consumed both.
async def test_a_starts_mint_lands_its_drafts_commands_on_the_cycle_and_its_retry_answers_it(
    monkeypatch: pytest.MonkeyPatch, command_log: _Log, world: World
) -> None:
    # A Start's mint of a real plan, its draft's ledger billed in.
    log, stores = command_log, command_log.stores
    async with world.opened(30) as starting:
        rows = list(starting.bank.samples)
        declared = declaration_of(starting, starting.bound_resolution.cycle.config, Optimize())
        plan = resolve_cycle_plan(starting, effective_config(declared.spec), declared.purpose, rows)
    moved, edit = await _drafted(monkeypatch, log, "moved")

    async def started(_: object) -> Handled[LaunchAnswer]:
        launches = [LaunchedJob(job_id="started", hop=None, what="the Start")]
        return Handled(LaunchAnswer(command_id="start", launches=launches), ack="accepted")

    monkeypatch.setattr(launching, "start_checkin", started)
    start = CommandCall(StartCheckinPayload(draft_id=moved), "start", door=Door.HOST)
    await log.sender.dispatch(start)
    before = log.standing("moved")
    campaign_id = fresh_campaign_id(starting)
    await minted_plans([plan], campaign_id=campaign_id, adopting=moved)
    # A Start's answer lost after its mint: its retry answers that launch, its draft gone.
    assert (*log.folded("start"), await log.retried("start", start)) == ("accepted", 1, "replayed")
    assert log.standing("moved") == before, "its draft's mint moved its command"
    adopted = stores.campaigns.subject(CycleHop(campaign_id=campaign_id, cycle_id=plan.cycle_id))
    assert log.first("moved") in {e.command_id for e in stores.commands.book().subject_events(adopted)}, (
        "a minted draft's command does not read as its cycle's"
    )
    assert await log.reading("moved", edit) == ("applied", "completed", "completed", "NotFoundError", 1)


async def _inner_leaf(log: _Log, world: World) -> tuple[Stores, CycleHop]:
    """A campaign minted in the inner tree *log*'s cycle owns, as an outer run's cell mints one: that tree's stores."""
    stores = log.stores
    inner_dir = minted_inner_tree(stores, log.hop.campaign_id, log.hop.cycle_id).projects_root
    (inner_dir / stores.tenant_id).mkdir(exist_ok=True)
    inner = inner_tree(stores, (log.hop,))
    return inner, await World(inner, world.net, world.scratch / "inner").minted()


async def test_an_inner_trees_deep_read_says_a_kind_an_inner_run_refuses_in_its_own_words(
    command_log: _Log, world: World
) -> None:
    # Never "not yours to set": its reader holds the kind, and the inner run is what refuses it.
    log, stores = command_log, command_log.stores
    _, leaf = await _inner_leaf(log, world)
    address = Subject(leaf.campaign_id, inside=(log.hop,)).address
    entry = hierarchy_subtree(stores, address, None, None, moment=None)
    assert isinstance(entry, HierarchyCampaign) and entry.facts.deep is not None
    deep = entry.facts.deep
    assert CommandKind.DELETE_CYCLE in filable(stores.identity) and CommandKind.DELETE_CYCLE not in deep.filable
    # A control reads the first group holding its kind (`useFiles.ts`): one group holds it, the inner run's.
    said = [group.said.label for group in deep.filable_refusals if CommandKind.DELETE_CYCLE in group.kinds]
    assert said == [INNER_TREE_REFUSAL], "an inner run's refusal read as its reader's rung"


async def test_an_inner_cycle_takes_its_own_pass_and_refuses_a_kind_never_addressing_it(
    command_log: _Log, world: World
) -> None:
    # Its own loop's run refuses a pause sent into it.
    log = command_log
    inner, leaf = await _inner_leaf(log, world)
    leaf_dir = inner.campaigns.cycle_dir(leaf)
    into_leaf = Subject.of((log.hop, leaf)).command_fields
    CycleEventLog.open(CycleDir(leaf_dir)).append(RunPhaseRecord(state=Running()))
    producer = await asyncio.to_thread(run_holding, inner, leaf)
    running = admitted(inner, inner.campaigns.campaign_cycle(leaf), inner.campaigns.run_state(leaf))
    assert _refusal_said(running) == INNER_PAUSE_REFUSAL, "its own loop's run took a pause"
    unfiled = ("-", "-", "-", "OperatorInputError", 0)
    paused = CommandCall(PauseCyclePayload(**into_leaf, reason="stop"), "inner-run", door=Door.HOST)
    with pytest.raises(PayloadInvalidError):
        await log.sender.dispatch(paused)
    assert await log.reading("inner-run", paused) == unfiled
    await asyncio.to_thread(JobRegistry.attach(inner.jobs_dir).release, producer)
    stopped = CommandCall(
        VerifyCandidatePayload.model_validate({**into_leaf, "candidate_id": "inner-stopped"}),
        "inner-stopped",
        door=Door.HOST,
    )
    row = f"{leaf.cycle_id}, its pass cancelled"
    log.acts["inner-stopped"] = log.walking(stopped, inner.campaigns.subject(leaf), row, cancel=True)
    await log.sender.dispatch(stopped)
    assert await log.reading("inner-stopped", stopped) == _DONE
    assert log.controls == {row: "stopping"} and not log.cancel_outlived("inner-stopped")
    unaddressed = CommandCall(DeleteCyclePayload(**into_leaf), "inner-422", door=Door.HOST)
    with pytest.raises(PayloadInvalidError) as static:
        await log.sender.dispatch(unaddressed)
    assert static.value.code == "inner_cycle_unaddressed"
    assert await log.reading("inner-422", unaddressed) == unfiled


@contextlib.asynccontextmanager
async def _in_a_paid_pass(stores: Stores, net: Router, scratch: Path) -> AsyncIterator[CycleHop]:
    """A campaign minted, inside a bench pass paid on its cycle: the pass a pause sent under it parks."""
    held = await World(stores, net, scratch).minted()
    at = stores.campaigns.campaign_cycle(held)
    async with paid_pass(stores=stores, pass_kind=MeasurementRole.BENCH, at=at, declared=Budget(), sends=()):
        yield held


async def test_a_pause_sent_under_a_pass_parks_its_outer_cycle(
    command_log: _Log, offline: Router, tmp_path: Path
) -> None:
    stores = command_log.stores
    said: list[str] = []
    with pytest.raises(PassStoppedError):
        async with _in_a_paid_pass(stores, offline, tmp_path) as held:
            pause = PauseCyclePayload(campaign_id=held.campaign_id, cycle_id=held.cycle_id, reason="stop")
            await command_log.sender.dispatch(CommandCall(pause, door=Door.HOST))
            seat = stores.campaigns.campaign_cycle(held)
            said.append(_refusal_said(admitted(stores, seat, stores.campaigns.run_state(held))))
            raise asyncio.CancelledError("aborted")
    parked = RUN_PHASE_INFO[RunPhase.PAUSED].refusal
    assert parked is not None and said == [parked.message], "a pause under a pass left it startable"


async def test_a_reasoned_pause_reaches_its_run_stop_and_its_take_in_its_askers_words(
    command_log: _Log, offline: Router, tmp_path: Path
) -> None:
    # Both readers of a filed pause read its reason and its author: the stop it parks and the take that acks it.
    stores = command_log.stores
    said = f"x (pause by {acting_principal(stores.identity).display})"
    async with _in_a_paid_pass(stores, offline, tmp_path) as held:
        pause = PauseCyclePayload(campaign_id=held.campaign_id, cycle_id=held.cycle_id, reason="x")
        await command_log.sender.dispatch(CommandCall(pause, door=Door.HOST))
        stop = stores.campaigns.run_state(held).stop
        assert stop is not None and stop.detail == said, "a parked run's stop lost its pause's words"
        # Last: the take acks the pause applied, which un-parks the cycle.
        taken = RunBoundary(stores, held).control.take_pause()
        assert taken is not None and taken[1] == said, "the run took its pause in other words"


def test_a_loop_press_asked_of_no_run_is_refused_at_its_act_though_a_run_took_the_cycle(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # Asked while no job held the cycle, a press no run would take ends rejected in its words; a mode stands.
    stores = built_stores
    opened, held_campaign = minted_root
    launched = effective_config(declared_launch.declared.spec)
    CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held_campaign.root_hop)))
    declare_run_wiring(opened, launched.optimization.budget)
    queue = JobRegistry(stores.jobs_dir, capacity=lambda _live: 0)
    campaign_id, cycle_id = opened.hop.campaign_id, opened.hop.cycle_id
    asked: list[tuple[CommandPayload, Refusal | None]] = [
        (PauseCyclePayload(campaign_id=campaign_id, cycle_id=cycle_id), PAUSE_NO_RUN),
        (SetSampleLookaheadPayload(campaign_id=campaign_id, cycle_id=cycle_id, cells=2), LOOKAHEAD_NO_RUN),
        (SetSampleLookaheadPayload(campaign_id=campaign_id, cycle_id=cycle_id, cells=2, auto=True), None),
    ]
    opens = [asyncio.run(CommandDispatcher(stores).open(CommandCall(p, door=Door.HOST))) for p, _ in asked]
    request_jobs(stores=stores, job_registry=queue, holder=CampaignLaunch("ds1", slot="machine"), hop=opened.hop)
    enter_cycle(opened)
    run = RunBoundary(stores, opened.hop)
    for (payload, refusal), pressed in zip(asked, opens, strict=True):
        if refusal is not None:
            with pytest.raises(RefusalError):
                asyncio.run(pressed.act)
        else:
            assert run.control.sample_lookahead() == UNARMED, "a refused one-round press armed the run"
            asyncio.run(pressed.act)
        end = stores.commands.book().end(pressed.accepted.command_id)
        assert end is not None, payload.kind
        if refusal is not None:
            assert end.status == "rejected" and end.refusal == refusal, (
                f"{payload.kind} asked of no run was taken by the run that came after"
            )
        else:
            assert (end.status, end.effect) == ("accepted", StandingEffect(hold=None)), "a mode asked unheld fell"
    assert not run.control.pause_requested(), "a run took a pause asked before it held the cycle"
    assert run.control.sample_lookahead().auto, "an `auto` look-ahead asked of no run did not stand"
    run.release()


class _Runs(NamedTuple):
    """A cycle wired for its runs, asked presses before any R1: *r0* is the job of the run R0 walking it (its claim,
    its `Running` declared), ``None`` where no run does."""

    stores: Stores
    opened: Session
    r0: str | None = None

    def press(self, kind: type[LoopPayload], **asked: Any) -> str:
        payload = kind(campaign_id=self.opened.hop.campaign_id, cycle_id=self.opened.hop.cycle_id, **asked)
        call = CommandCall(payload, door=Door.HOST)
        return asyncio.run(CommandDispatcher(self.stores).dispatch(call)).accepted.command_id

    def statuses(self, *command_ids: str) -> list[str | None]:
        return [self.stores.commands.book().status(c) for c in command_ids]

    def release(self) -> None:
        """R0's hold released untaken."""
        assert self.r0 is not None, "no run R0 holds the cycle"
        JobRegistry.attach(self.stores.jobs_dir).release(self.r0)

    def r1(self) -> tuple[EnteredCycle, RunControl]:
        """R0's hold released untaken, R1 claims the cycle and enters it."""
        self.release()
        run_holding(self.stores, self.opened.hop)
        return enter_cycle(self.opened), RunBoundary(self.stores, self.opened.hop).control


@pytest.fixture
def wired(built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot) -> _Runs:
    opened, held_campaign = minted_root
    CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(held_campaign.root_hop)))
    declare_run_wiring(opened, effective_config(declared_launch.declared.spec).optimization.budget)
    return _Runs(built_stores, opened)


@pytest.fixture
def runs(wired: _Runs) -> _Runs:
    r0 = run_holding(wired.stores, wired.opened.hop)
    wired.stores.campaigns.append(wired.opened.hop, RunPhaseRecord(state=Running()))
    return wired._replace(r0=r0)


def test_a_skip_and_a_one_round_press_stand_for_their_run_alone(runs: _Runs) -> None:
    # Read before R1 enters: nothing at R0's release voids them by record, so only their hold can.
    stores, subject = runs.stores, runs.stores.campaigns.subject(runs.opened.hop)
    skip, one = runs.press(SkipSearchpointPayload), runs.press(SetSampleLookaheadPayload, cells=3)
    runs.release()
    assert runs.statuses(skip, one) == ["voided"] * 2, "a press of a released run reads as standing"
    held = stores.commands.book().controls(subject)
    assert (held.skips, held.lookahead) == ((), None), "the inbox kept a press whose run released"
    read = read_command(stores, JobRegistry.attach(stores.jobs_dir), skip)
    assert read.status == "cancelled", "a door read a released run's skip as working"
    assert read.said.endswith(": its run released the cycle untaken"), f"a released skip, misworded: {read.said}"
    with pytest.raises(ConflictError) as ended:
        asyncio.run(HostSession(Caller(stores)).answer(TaskResultOf(skip)))
    assert ended.value.code == "command_voided", "a host's task read a released run's skip as answered"
    entered, r1 = runs.r1()
    assert not r1.skip_requested() and r1.sample_lookahead() == UNARMED, "R1 took a press asked of R0"
    entered.release()


def test_every_round_turned_off_stays_off_across_its_runs_death(runs: _Runs) -> None:
    # The switch's press ends the `auto` mode at its ack; its own depth stood for its run alone.
    stores, subject = runs.stores, runs.stores.campaigns.subject(runs.opened.hop)
    mode = runs.press(SetSampleLookaheadPayload, cells=2, auto=True)
    off = runs.press(SetSampleLookaheadPayload, cells=3)
    assert runs.statuses(mode, off) == ["voided", "accepted"], "a mode its slot no longer holds reads as standing"
    read = read_command(stores, JobRegistry.attach(stores.jobs_dir), mode)
    assert read.said.endswith(": a later look-ahead press ended it"), f"a replaced mode read as its run's: {read.said}"
    with pytest.raises(ConflictError, match="a later look-ahead press ended it"):
        asyncio.run(HostSession(Caller(stores)).answer(TaskResultOf(mode)))
    runs.release()
    assert runs.statuses(off) == ["voided"], "a released run's one-round press reads as standing"
    assert stores.commands.book().lookahead(subject).press == UNARMED, "a dead run brought `auto` back"
    entered, r1 = runs.r1()
    assert r1.sample_lookahead() == UNARMED, "the next run walked at a mode turned off"
    entered.release()


def test_an_auto_asked_under_a_run_stands_for_the_next(runs: _Runs) -> None:
    mode = runs.press(SetSampleLookaheadPayload, cells=2, auto=True)
    runs.release()
    assert runs.statuses(mode) == ["accepted"], "a mode fell with the run it was asked under"
    entered, r1 = runs.r1()
    assert r1.sample_lookahead().auto, "a mode asked under R0 did not stand for R1"
    entered.release()


def test_a_gates_close_voids_every_other_answer_it_held(runs: _Runs) -> None:
    # A third answer lands after the take while the ledger still reads the gate.
    runs.stores.campaigns.append(runs.opened.hop, gate := RunPhaseRecord(state=ArmsGate()))
    arm = SubmittedArm(prompt_fields={"solve": {"instruction": "Held."}}, changes_description="mine")
    first, second = (runs.press(SubmitArmsPayload, arms=[arm]) for _ in range(2))
    control = RunBoundary(runs.stores, runs.opened.hop).control
    control.take_submission(first)
    third = runs.press(SubmitArmsPayload, arms=[arm])
    control.void_submissions()
    assert runs.statuses(first, second, third) == ["applied", "voided", "voided"], "an answer outlived its gate"
    assert control.standing_submission(gate.timestamp) is None, "a closed gate's answer stands for the next gate"


def test_turning_every_round_off_needs_no_run(wired: _Runs) -> None:
    # No boundary comes to void the mode it ends: the mode reads ended off its slot.
    mode = wired.press(SetSampleLookaheadPayload, cells=2, auto=True)
    off = wired.press(SetSampleLookaheadPayload, cells=3)
    assert wired.statuses(off) == ["applied"], "a press turning `auto` off was refused for want of a run"
    assert wired.statuses(mode) == ["voided"], "a mode a press turned off reads as standing"
    slot = wired.stores.commands.book().lookahead(wired.stores.campaigns.subject(wired.opened.hop))
    assert slot.press == UNARMED, "`auto` stood after a press turned it off with no run"


# Taken and voided are the next states of the one loop's two commands.
async def test_a_loop_command_accepted_by_its_act_is_taken_by_its_loop_or_voided_as_it_ends(
    command_log: _Log, world: World
) -> None:
    log, stores = command_log, command_log.stores
    async with world.walking() as looped:
        asked = CommandCall(
            PauseCyclePayload(campaign_id=looped.campaign_id, cycle_id=looped.cycle_id, reason="stop"),
            "loop-pause",
            door=Door.HOST,
        )
        await log.sender.dispatch(asked)
        standing = ("accepted", "working", "task_uncancellable", "replayed", 1)
        assert await log.reading("loop-pause", asked) == standing
    taken = ("applied", "completed", "completed", "replayed", 2)
    assert await log.reading("loop-pause", asked) == taken, "its loop never took a standing pause"
    # The dead loop the sweep reaps.
    async with world.vanished() as dead:
        skipped = SkipSearchpointPayload(campaign_id=dead.campaign_id, cycle_id=dead.cycle_id)
        await log.sender.dispatch(CommandCall(skipped, "loop-left", door=Door.HOST))
    await asyncio.to_thread(sweep_dead_cycles, stores.root)
    reaped = stores.campaigns.read(dead, CYCLE_FACTS, moment=None)
    assert reaped.stop_reason is StopReason.PRODUCER_VANISHED, "a dead loop's cycle was not reaped"
    voided = ("voided", "cancelled", "cancelled", "-", 2)
    assert await log.reading("loop-left", None) == voided
    assert log.stays_ended("loop-left"), "an ended command moved on a stray ack"


async def test_every_kind_replays_off_the_log_but_a_payload_holding_a_secret() -> None:
    # No key matches a payload holding a secret.
    stores = workspace()
    sender = CommandDispatcher(stores)

    def consents() -> int:
        return len(UserStore(stores.campaigns.workspace).consent_trail())

    def keyed_secret(secret: str) -> CommandCall[Any]:
        keyed = SetApiKeyPayload(provider="openrouter", secret=SecretStr(secret))
        return CommandCall(keyed, "key", door=Door.API)

    terms = AcceptTermsPayload(version=TERMS_VERSION)
    settings = SetUserSettingsPayload(demo_mode_enabled=True)
    for kind, calls, acted in (
        ("accept-terms", [CommandCall(terms, "terms", door=Door.API)] * 2, 1),
        ("set-user-settings", [CommandCall(settings, "settings", door=Door.API)] * 2, 1),
        ("set-api-key", [keyed_secret("sk-first-aaaa"), keyed_secret("sk-second-bbbb")], 2),
    ):
        answers, lines = [], []
        for call in calls:
            answers.append(await sender.dispatch(call))
            lines.append(consents())
        assert len({a.accepted.command_id for a in answers}) == acted, f"a retried {kind} misread"
        assert len(set(lines)) == 1, f"a retried {kind} wrote consent lines of its own"
    assert getattr(answers[1].result, "last4", None) == "bbbb", (
        "a retried set-api-key under one key with another secret was answered as the first"
    )
    # A retry of any other kind answers by its row alone: one naming no replay it needs refuses.
    assert all(replay_of(k) for k in CommandKind if k.retry_keyed)


def _log_bytes(stores: Stores) -> bytes:
    path = stores.commands.path
    return path.read_bytes() if path.exists() else b""


def _without(stores: Stores, capability: str) -> IdentityContext:
    return replace(stores.identity, capabilities=stores.identity.capabilities - {capability})


def _turned_draft(stores: Stores) -> str:
    """A draft of *stores*' account a turn already set up, so it owes none."""
    turned = new_draft(slug="turned", basis=DatasetBasis(dataset="turned"), n_samples=1, sample_preview=[], headers=[])
    stores.drafts.write_draft(turned.patch(resolver_ran=True))
    return turned.draft_id


async def test_a_refusal_past_its_address_is_filed_rejected_its_refusal_kept_and_pays_nothing(
    command_log: _Log, world: World
) -> None:
    # A handler's refusal ends its filing `rejected`, its refusal kept; a turn no draft owes is refused unpaid.
    log, stores, hop = command_log, command_log.stores, command_log.hop
    turned = _turned_draft(stores)
    cycles = stores.campaigns.campaign_cycle_hops(hop.campaign_id)
    unbabysat = CommandDispatcher(workspace(_without(stores, CAMPAIGN_BABYSIT_CAP)))
    steered = CycleStart(pipeline_overlay={"llm_only": {"model": '"z"'}})
    lay_refused = CycleStart(pipeline_overlay={"llm_only": {"temperature": '"warm"'}})
    for sender, payload, door, code in (
        (log.sender, ResolveOriginPayload(draft_id=turned), Door.HOST, campaign_acts.RESOLVER_NOT_OWED),
        (log.sender, BlockEmailPayload(email="x@example.com"), Door.API, "administered_by_host"),
        (unbabysat, ForkCyclePayload(**dict(hop), start=steered), Door.HOST, "not_found"),
        (log.sender, ForkCyclePayload(**dict(hop), start=lay_refused), Door.HOST, "payload_invalid"),
    ):
        call: CommandCall[Any] = CommandCall(payload, door=door)
        with pytest.raises(PotterError) as refused:
            await sender.dispatch(call)
        assert refused.value.code == code, payload.kind
        end = stores.commands.book().end(call.command_id)
        assert end is not None and end.status == "rejected", f"a refused {payload.kind} was not filed rejected"
        assert end.refusal is not None and end.refusal.code == code, f"a refused {payload.kind} kept no refusal"
    assert stores.campaigns.campaign_cycle_hops(hop.campaign_id) == cycles, "a refused fork cut a cycle"
    assert world.net.llm.sent == [], "a refused act, the turn no draft owes among them, paid a call"


async def test_the_trail_reads_a_refused_host_act_refused_beside_its_applied_one() -> None:
    stores = workspace()
    sender = CommandDispatcher(stores)
    with pytest.raises(PotterError):
        await sender.dispatch(CommandCall(BlockEmailPayload(email="x@example.com"), door=Door.API))
    await sender.dispatch(CommandCall(BlockEmailPayload(email="y@example.com"), door=Door.TERMINAL))
    said = {line.what for line in workspace_lines(stores)}
    assert {"block-email", "block-email refused"} <= said, "the trail read a refused host act as applied, or none"


async def test_a_refusal_at_its_address_leaves_the_log_unfiled() -> None:
    # What the row and the address say stays unfiled: a launch past its asker's depth rung, another's draft.
    stores = workspace()
    turned = _turned_draft(stores)
    deep = MintCampaignPayload(dataset_name="anything", lookahead=LookaheadPress(cells=2))
    for sender, asked in (
        (CommandDispatcher(workspace(_without(stores, CAMPAIGN_LOOKAHEAD_CAP))), deep),
        (CommandDispatcher(workspace(default_identity("other"))), DiscardDraftPayload(draft_id=turned)),
    ):
        unfiled = _log_bytes(sender.stores)
        with pytest.raises(NotFoundError):
            await sender.dispatch(CommandCall(asked, door=Door.HOST))
        assert _log_bytes(sender.stores) == unfiled, f"{asked.kind} refused at its address was filed"
