"""A held cycle refuses every door that would take or destroy it (`promptpotter/infrastructure/holders.py`)."""

import argparse
import asyncio
import dataclasses
import functools
import json
import os
from collections.abc import Callable

import pytest
from factories import cycle_result, fact_root, workspace
from world import World

from edges.security_world import _attached_alike, _destroyed, _forked, _HeldCycle, _producer_died
from promptpotter.application.caller import Caller
from promptpotter.application.commands import cycle_acts, measuring
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_addressing import cycle_target, followed_cycle
from promptpotter.application.hierarchy_subtree import hierarchy_subtree
from promptpotter.application.jobs.launcher.admission import Asked, admitted, paid_pass, request_jobs
from promptpotter.application.jobs.launcher.opening import Opening, destroying, refuse_taken_cycle
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import HierarchySubtreeParams
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.application.views.render.primitives import said_text
from promptpotter.config import settings as settings_mod
from promptpotter.domain.bench import BenchScore, PassRefusal
from promptpotter.domain.campaign import CampaignRefusedError
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CleanupEmptyCyclesPayload,
    DeleteCyclePayload,
    PauseCyclePayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.hierarchy import HierarchyCampaign
from promptpotter.domain.job import CampaignLaunch, ScoringPass
from promptpotter.domain.phases import PauseCause, ProducerState, RunPhase, StopReason
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.refusal import RefusalError
from promptpotter.domain.said import Said
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.holders import BoxLog
from promptpotter.infrastructure.store.session_pointer import save_active_pointer
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.presentation.cli.commands.measure import cmd_held_out
from promptpotter.presentation.cli.commands.reads import cmd_read
from promptpotter.presentation.cli.commands.writes import cmd_command
from promptpotter.shared.errors import CycleBusyError
from promptpotter.shared.identity import UserId
from promptpotter.shared.measurement_context import MeasurementRole


@pytest.mark.usefixtures("optimizing_memory")
def test_an_archived_campaigns_launch_and_pass_are_refused_at_the_slot_door_before_all_else(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, held_cycle: _HeldCycle
) -> None:
    # Under the admission gate, on a full box or a free one: nothing queues, claims its cycle,
    # writes a job or spends the asker's rate token.
    campaigns, hop = built_stores.campaigns, held_cycle.hop
    campaigns.archive_campaign(hop.campaign_id)
    asker = dataclasses.replace(
        built_stores, identity=dataclasses.replace(built_stores.identity, host=False, user_id=UserId("archived-asker"))
    )
    ledger = campaigns.ledger(hop)
    ledger_bytes = ledger.read_bytes() if ledger.exists() else b""
    known = JobRegistry.attach(fact_root().jobs_dir).list_all()
    with monkeypatch.context() as one_token:
        one_token.setattr(settings_mod.settings, "USER_RATE_BURST", 1)
        one_token.setattr(settings_mod.settings, "USER_RATE_PER_MIN", 1e-9)
        for room, capacity in ((0, lambda _live: 0), (1, lambda _live: 1)):
            refusing = JobRegistry(fact_root().jobs_dir, capacity=capacity)
            for holder in (CampaignLaunch("ds1", slot="machine"), ScoringPass(MeasurementRole.BENCH)):
                with pytest.raises(CampaignRefusedError) as archived:
                    request_jobs(stores=asker, job_registry=refusing, holder=holder, hop=hop)
                assert archived.value.refusal is PassRefusal.NOT_ACTIVE, (
                    f"an archived campaign's {holder} was admitted on room {room}"
                )
            assert refusing.list_all() == known, f"a refused act wrote a job on room {room}"
        assert (ledger.read_bytes() if ledger.exists() else b"") == ledger_bytes, (
            "a refused launch claimed and released its archived campaign's cycle"
        )
        # The asker's one token still admits a pass: no refused ask spent it.
        (spare,) = request_jobs(stores=asker, job_registry=refusing, holder=ScoringPass(MeasurementRole.BENCH)).jobs
        refusing.release(spare.job_id)


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_launch_holds_its_cycle_from_the_moment_it_is_accepted_and_a_full_box_queues_it(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    hop, _, attached_alike = held_cycle
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 0)
    launching = functools.partial(
        request_jobs, stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    )
    (job,) = (await asyncio.to_thread(launching)).jobs
    assert job.queued
    claimed = built_stores.campaigns.run_state(hop)
    attached_alike()
    assert (claimed.run_phase, claimed.producer.state) == (RunPhase.QUEUED, ProducerState.CLAIMED)
    assert claimed.producer.attached and not claimed.resumable
    assert not claimed.pause_refusal, "a claimed launch refused the pause its run will take"
    assert await asyncio.to_thread(registry.cancel_queued, job.job_id), "a queued launch stayed queued"
    assert not built_stores.campaigns.run_state(hop).producer.attached, "a withdrawn launch held its cycle"
    attached_alike()
    refuse_taken_cycle(built_stores, hop)


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_start_asked_of_a_queued_cycle_keeps_the_refusal_its_offer_serves(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    hop = held_cycle.hop
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 0)
    launching = functools.partial(
        request_jobs, stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    )
    (job,) = (await asyncio.to_thread(launching)).jobs
    run = built_stores.campaigns.run_state(hop)
    served = admitted(built_stores, built_stores.campaigns.campaign_cycle(hop), run).refusal
    assert run.run_phase is RunPhase.QUEUED and served is not None and served.code == "run_queued"
    call = CommandCall(StartRunPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id), door=Door.HOST)
    pressed = await CommandDispatcher(built_stores).open(call)
    with pytest.raises(RefusalError):
        await pressed.act
    end = built_stores.commands.book().end(pressed.accepted.command_id)
    assert end is not None and end.refusal == served, "a queued cycle's start kept other words than its offer serves"
    await asyncio.to_thread(registry.cancel_queued, job.job_id)


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_taken_cycle_refuses_every_door_that_would_take_or_destroy_it(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    # A row is a holder and the doors it refuses: a launch a full box queued holds its cycle from the
    # moment it is accepted; a pass holds its cycle, a stub's too, from its registration under the
    # gate, before it holds the cycle.
    hop, jobs = held_cycle.hop, fact_root().jobs_dir
    stub = _forked(built_stores, hop)
    queue = JobRegistry(jobs, capacity=lambda _live: 0)
    passes = JobRegistry(jobs, capacity=lambda _live: 1)
    launch = functools.partial(
        request_jobs, stores=built_stores, job_registry=queue, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    )

    def scored(on: CycleHop) -> Callable[[], Asked]:
        holder = ScoringPass(MeasurementRole.BENCH)
        return functools.partial(request_jobs, stores=built_stores, job_registry=passes, holder=holder, hop=on)

    def destroyed(registry: JobRegistry) -> None:
        with destroying(built_stores, registry, hop.campaign_id):
            pass

    async def paid() -> None:
        at = built_stores.campaigns.campaign_cycle(hop)
        async with paid_pass(stores=built_stores, pass_kind=MeasurementRole.BENCH, at=at, declared=Budget(), sends=()):
            pass

    async def deleted(on: CycleHop) -> object:
        delete = DeleteCyclePayload(campaign_id=hop.campaign_id, cycle_id=on.cycle_id)
        return await CommandDispatcher(built_stores, passes).dispatch(CommandCall(delete, door=Door.HOST))

    taken: tuple[tuple[Callable[[], Asked], Callable[[str], object], tuple[Callable[[], object], ...]], ...] = (
        (launch, queue.cancel_queued, (lambda: destroyed(queue), launch, paid)),
        (scored(hop), passes.release, (lambda: destroyed(passes),)),
        (scored(stub), passes.release, (lambda: deleted(stub),)),
    )  # fmt: skip
    for take, let_go, doors in taken:
        (job,) = await asyncio.to_thread(take)
        assert built_stores.campaigns.run_state(hop).producer.attached is (take is launch), "held unread"
        for door in doors:
            with pytest.raises(CycleBusyError):
                asked = await asyncio.to_thread(door)
                if asyncio.iscoroutine(asked):
                    await asked
        await asyncio.to_thread(let_go, job.job_id)
    assert built_stores.campaigns.cycle_dir(stub).is_dir(), "a stub a pass registered on was deleted"
    await deleted(stub)
    assert not built_stores.campaigns.cycle_dir(stub).is_dir(), "a stub no one holds survived it"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_held_cycle_refuses_a_delete_off_the_box_fold_and_its_book_claim_alone(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    # A hold is a lease: its job's open line in the box log and its producer's lock. The cycle's own
    # files are hidden from the reader, so no side file stands in for it; its holder killed, it ends.
    hop, registry = held_cycle.hop, JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    (job,) = request_jobs(
        stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    ).jobs
    hidden = held_cycle.cycle_dir.rename(held_cycle.cycle_dir.with_name("hidden"))
    try:
        with pytest.raises(CycleBusyError) as refused:
            refuse_taken_cycle(built_stores, hop)
        assert refused.value.details["job_id"] == job.job_id, "the refusal named no holder off the fold"
        _producer_died(registry, job.job_id)
        refuse_taken_cycle(built_stores, hop)
    finally:
        hidden.rename(held_cycle.cycle_dir)
    _destroyed(built_stores, registry, hop.campaign_id)


@pytest.mark.usefixtures("optimizing_memory")
async def test_an_unreadable_box_line_is_reported_and_counted_and_its_hold_ends_with_its_producer(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    # The line is never dropped: machine-status names it. Its job's hold is a lease like any other,
    # never held for good: the producer its line names gone, its slot and the pause it stood for go.
    hop, registry = held_cycle.hop, JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    (job,) = await asyncio.to_thread(
        request_jobs, stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    )
    pause = PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, reason="Ctrl+C")
    await CommandDispatcher(built_stores, registry).dispatch(CommandCall(pause, door=Door.HOST))
    assert built_stores.commands.book().controls(built_stores.campaigns.subject(hop)).pause is not None, (
        "a pause for a held cycle never stood"
    )
    _producer_died(registry, job.job_id)
    with BoxLog(registry.jobs_dir).path.open("ab") as log:
        log.write(json.dumps({"event": "admitted", "job_id": job.job_id}).encode() + b"\n")
    assert [job.job_id in said for said in registry.unloadable()] == [True], "the unreadable line went unnamed"
    assert registry.occupied() == 0, "a dead producer's unreadable line held a slot"
    assert built_stores.commands.book().controls(built_stores.campaigns.subject(hop)).pause is None, (
        "a dead producer's unreadable job held its pause for good"
    )
    assert built_stores.campaigns.holder(hop) is None, "a dead producer's unreadable job held its cycle"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_slotless_run_holds_its_cycle_by_its_claim_on_the_book(built_stores: Stores, held_cycle: _HeldCycle) -> None:
    # An embedded host's run takes no slot: its claim on the account's book, filed as a landing files
    # one, is what holds its cycle, so no launch or destroyer takes the cycle from under it.
    hop, registry = held_cycle.hop, JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    launch = functools.partial(
        request_jobs, stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    )
    (hosted,) = request_jobs(
        stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="host"), hop=hop
    ).jobs
    with Opening.of(built_stores, hosted.job_id) as opening:
        assert built_stores.campaigns.claimer(hop) == opening.job_id, "a slotless run filed no claim of its cycle"
        for door in (launch, lambda: _destroyed(built_stores, registry, hop.campaign_id)):
            with pytest.raises(CycleBusyError):
                door()
    refuse_taken_cycle(built_stores, hop)


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_silent_producer_holding_its_cycle_reads_wedged_and_only_the_dashboard_pins_it(world: World) -> None:
    built_stores = world.stores
    async with world.walking() as hop:
        os.utime(built_stores.campaigns.ledger(hop), (0, 0))
        quiet = built_stores.campaigns.run_state(hop).producer
        _attached_alike(built_stores, hop)
        assert (quiet.state, quiet.attached) == (ProducerState.WEDGED, True)
        # A wedge is read against the clock: the dashboard pins it, a 304's listing never does.
        dash = served_dashboard(built_stores, hop)
        said = dash.said if isinstance(dash, ServedDashboard) else None
        assert said is not None and (said.key, said.tone) == ("producer_wedged", "warn"), (
            "a wedged run pinned no warning"
        )
        listed = await cmd_read(argparse.Namespace(stores=workspace(), command="cycles", verbose=False, attached=False))
    assert listed.human is not None and listed.data is not None
    [cycle] = listed.data["entries"][0]["children"]
    assert cycle["said"] is None, "the listing pinned a line read against the clock"
    rows = [Said.model_validate(row) for row in [*cycle["figures"], *cycle["lines"]]]
    assert rows and all(said_text(row) in listed.human for row in rows), (
        "the terminal's cycle list did not say every figure and line the listing serves"
    )


@pytest.mark.usefixtures("optimizing_memory")
async def test_the_dashboard_offers_a_skip_while_its_walk_appends_and_refuses_it_once_it_died(world: World) -> None:
    built_stores = world.stores
    async with world.vanished() as hop:
        live = served_dashboard(built_stores, hop)
        assert isinstance(live, ServedDashboard) and live.skip_refusal == "", (
            "the dashboard refused a skip its walk was there to take"
        )
    died = served_dashboard(built_stores, hop)
    assert isinstance(died, ServedDashboard) and died.skip_refusal, "the dashboard offered a skip no walk would take"


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_terminals_act_by_an_id_prefix_reports_the_campaign_it_acted_on_never_the_prefix(
    monkeypatch: pytest.MonkeyPatch, held_cycle: _HeldCycle
) -> None:
    # A command it files, and a bench it grades.
    held = held_cycle.hop.campaign_id
    prefix = held.split("__")[0]
    renamed = await cmd_command(
        argparse.Namespace(stores=workspace(), command="rename-campaign", campaign_id=prefix, label="held")
    )
    assert renamed.data is not None and renamed.data["campaign_id"] == held, (
        "a terminal's act by an id prefix recorded the prefix as what it acted on"
    )
    score = cycle_result([0.4], 0.3, []).bench

    async def graded(_: object) -> BenchScore:
        return score

    monkeypatch.setattr(measuring, "held_out", graded)
    benched = await cmd_held_out(argparse.Namespace(stores=workspace(), campaign=prefix))
    for said in (renamed.human, benched.human):
        assert said is not None and said.startswith(held), "it said the prefix"


async def test_a_follower_shows_the_running_run_and_a_verb_naming_no_cycle_acts_on_the_paused_latest(
    world: World,
) -> None:
    # A runs while B, launched last, was paused by Ctrl+C; `resume` acts on B.
    built_stores = world.stores
    async with world.walking() as hop:
        launched_last = await world.minted()
        built_stores.campaigns.append(launched_last, RunPhaseRecord.stop(StopReason.PAUSED, cause=PauseCause.INTERRUPT))
        save_active_pointer(built_stores.base_dir, launched_last)
        assert followed_cycle(built_stores).hop == hop, "a door followed a later launch past a running run"
        assert cycle_target(built_stores, "", "") == launched_last, (
            "a resume naming no cycle targeted the running run, not the paused latest launch"
        )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_cycle_named_alone_is_the_active_campaigns_by_an_id_prefix(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    hop = held_cycle.hop
    save_active_pointer(built_stores.base_dir, hop)
    assert cycle_target(built_stores, "", hop.cycle_id[:3]) == hop, (
        "a cycle prefix named without its campaign was taken as a full id"
    )


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_fork_stub_a_pass_holds_is_neither_counted_nor_swept(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, held_cycle: _HeldCycle
) -> None:
    # The served count is the sweep's list.
    campaigns, hop = built_stores.campaigns, held_cycle.hop
    passes = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    fork = _forked(built_stores, hop)
    family = Subject(hop.campaign_id).address
    sweep = CleanupEmptyCyclesPayload(campaign_id=hop.campaign_id, cycle_id=fork.cycle_id)

    def counted() -> int | None:
        tree = hierarchy_subtree(built_stores, family, None, None, moment=None)
        assert isinstance(tree, HierarchyCampaign)
        assert tree.facts.deep is not None
        return tree.facts.deep.deletable_stubs

    assert counted() == 1
    (fork_pass,) = await asyncio.to_thread(
        request_jobs, stores=built_stores, job_registry=passes, holder=ScoringPass(MeasurementRole.BENCH), hop=fork
    )
    held_at = HierarchySubtreeParams(address=family).validated(Caller(built_stores)).version
    assert counted() == 0, "the tree counted a stub a pass holds as deletable"
    await CommandDispatcher(built_stores, passes).dispatch(CommandCall(sweep, door=Door.HOST))
    # The act asks again: a sweep whose list predates the pass. A refused fork's withdraw reaches
    # the same `destroying` guard, so this door stands for it.
    with monkeypatch.context() as patched:
        patched.setattr(cycle_acts, "deletable_stubs", lambda *_: [fork])
        await CommandDispatcher(built_stores, passes).dispatch(CommandCall(sweep, door=Door.HOST))
    assert campaigns.cycle_dir(fork).is_dir(), "a destroyer's act deleted a stub a pass holds"
    await asyncio.to_thread(passes.release, fork_pass.job_id)
    assert HierarchySubtreeParams(address=family).validated(Caller(built_stores)).version != held_at, (
        "a pass's release left the count it moves answered unread"
    )
    await CommandDispatcher(built_stores, passes).dispatch(CommandCall(sweep, door=Door.HOST))
    assert not campaigns.cycle_dir(fork).is_dir(), "the sweep kept a stub no one holds"
