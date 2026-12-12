"""A fork of a line (`commands/` `fork_cycle`, `domain/fork.py`): what it carries, refuses and leaves."""

import asyncio
import dataclasses
from typing import Any

import httpx
import pytest
from world import Shared, World

from edges.factories import run_here
from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.commands import launching
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_cycle, fork_laid, job_act
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.launcher.opening import Opening, deletable_stubs, supersede_parent, untaken_fork
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, permitted_narrowing
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.domain.arms import Measured
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CycleConfig
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CYCLE_FACTS, CycleState
from promptpotter.domain.fork import ConfigOverrides, ForkTrigger
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord, CutRead, CycleStart, CycleSupersededRecord
from promptpotter.domain.records.passes import SampleScoredRecord
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.run_standing import lift_levels
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.session_pointer import read_active_pointer
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, PotterError


@pytest.mark.usefixtures("optimizing_memory")
def test_an_unmodified_fork_origin_inherits_the_branch_points_reading_and_an_edited_one_rescores(
    world: World, origin_forks: Shared
) -> None:
    stores, forks = world.adopt(origin_forks).stores, origin_forks.made

    def origin_answers(fork: CycleHop) -> set[str | None]:
        origin = closed_round(stores, fork, 0, forks.scorer, moment=None)
        assert origin is not None
        return {cell.facts.answer for cell in origin.rows(origin.election.ended_on)}

    assert forks.paid and origin_answers(forks.unmodified) == forks.paid, (
        "an unmodified fork origin rescored what its parent paid for"
    )
    assert origin_answers(forks.edited).isdisjoint(forks.paid), (
        "an edited fork origin inherited a measurement it never earned"
    )


def _operator_fork(stores: Stores, hop: CycleHop, steer: CycleStart, **asked: Any) -> CycleHop:
    """An operator's fork of *hop* at round 2 cut and taken, its *steer* parsed as the fork door
    parses it."""
    campaign = stores.campaigns.campaign(hop.campaign_id)
    payload = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=2, start=steer, **asked)
    fork = cut_operator_fork(stores, payload, fork_laid(stores, CampaignCycle(campaign, hop.cycle_id), payload)[0])
    supersede_parent(stores, fork)
    return fork


def _laid(stores: Stores, hop: CycleHop) -> CycleConfig:
    return cycle_config(stores, CampaignCycle(stores.campaigns.campaign(hop.campaign_id), hop.cycle_id))


def _measured_in(world: World, hop: CycleHop, rnd: int) -> tuple[ArmKey, Measured]:
    """The first arm round *rnd* measured, with the params its record ran."""
    return next(
        (r.arm, r.state)
        for r in world.records(hop)
        if isinstance(r, ArmRecord) and r.round == rnd and isinstance(r.state, Measured)
    )


# No supersede, no inbox void, no moved pointer, no stub; nor does a cut past the last close.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_rewind_its_launch_refuses_has_written_nothing_on_its_parent(world: World, line: Shared) -> None:
    ran = world.adopt(line)
    stores, store, (hop, _) = ran.stores, ran.stores.campaigns, line.made

    def parent_standing() -> tuple[object, ...]:
        index = store.load(hop, moment=None)
        assert index is not None
        cycles = sorted(d.name for d in store.campaign_cycle_dirs(hop.campaign_id))
        return (cycles, read_active_pointer(store.workspace), store.read(hop, CYCLE_FACTS, moment=None).final)

    standing = parent_standing()
    # The backend unreachable, so the launch at round 2 refuses as it opens.
    ran.net.backend.faults["/pipeline"] = [httpx.ConnectError("down")] * 8
    for refused_round in (2, 99):
        asked = ForkCyclePayload(
            campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=refused_round, keep_rounds=True
        )
        with pytest.raises(PotterError):
            asyncio.run(run_here(CommandDispatcher(stores), CommandCall(asked, door=Door.HOST)))
        assert store.last(hop, CycleSupersededRecord) is None, (
            f"a refused rewind at round {refused_round} superseded its parent"
        )
        assert parent_standing() == standing, (
            f"a refused rewind at round {refused_round} left a stub or moved its parent"
        )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_fork_that_raises_past_its_cut_before_its_take_leaves_no_stub(
    monkeypatch: pytest.MonkeyPatch, world: World, line: Shared
) -> None:
    ran = world.adopt(line)
    stores, store, (hop, _) = ran.stores, ran.stores.campaigns, line.made
    cycles = sorted(d.name for d in store.campaign_cycle_dirs(hop.campaign_id))

    def torn(*_args: object, **_kwargs: object) -> None:
        raise OSError("the write tore")

    # Its land (between the cut and the land), and its act on its parent (after its run is held).
    for owner, name in ((launching, "land_admitted"), (type(store), "act")):
        with monkeypatch.context() as tearing:
            tearing.setattr(owner, name, torn)
            asked = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=2)
            with pytest.raises(OSError, match="tore"):
                asyncio.run(run_here(CommandDispatcher(stores), CommandCall(asked, door=Door.HOST)))
        assert sorted(d.name for d in store.campaign_cycle_dirs(hop.campaign_id)) == cycles, (
            f"a fork whose {name} raised past its cut left its stub cycle"
        )


# A withdraw whose delete fails or refuses keeps the rewind minted and untaken: its job's ended line names it, which
# `machine-status` serves beside its refusal, and so does its tree, where the sweep never takes it for an empty stub.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_rewind_whose_withdraw_fails_stands_untaken_named_by_its_jobs_end_and_its_tree(
    monkeypatch: pytest.MonkeyPatch, world: World, line: Shared
) -> None:
    ran = world.adopt(line)
    stores, store, (hop, _) = ran.stores, ran.stores.campaigns, line.made

    def taken(*_args: object, **_kwargs: object) -> None:
        raise ConflictError("the cycle is taken")

    def held(*_args: object, **_kwargs: object) -> None:
        raise OSError("the stub is held")

    monkeypatch.setattr(launching, "land_admitted", taken)
    asked = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=2, keep_rounds=True)
    for delete in (held, lambda *_args, **_kwargs: (False, "the stub holds a round")):
        cycles = {d.name for d in store.campaign_cycle_dirs(hop.campaign_id)}
        monkeypatch.setattr(CampaignStore, "cleanup_stub_fork_if_empty", delete)
        with pytest.raises(ConflictError, match="taken") as refused:
            asyncio.run(run_here(CommandDispatcher(stores), CommandCall(asked, door=Door.HOST)))
        (stub,) = {d.name for d in store.campaign_cycle_dirs(hop.campaign_id)} - cycles
        assert not getattr(refused.value, "__notes__", ()), "what the withdrawal kept rode its refusal as a note"
        status = machine_status(JobRegistry.attach(stores.jobs_dir), identity=stores.identity)
        assert stub in status.refused[0].reason and "taken" in status.refused[0].reason, (
            f"the launch's ended line does not name the stub its withdraw kept: {status.refused[0].reason}"
        )
        kept = CycleHop(campaign_id=hop.campaign_id, cycle_id=stub)
        assert untaken_fork(stores, kept) and kept not in deletable_stubs(stores, hop), (
            "a rewind its failed withdraw kept read as an empty stub the sweep deletes"
        )


def test_a_refused_offshoot_is_withdrawn_by_the_scope_that_cut_it(
    monkeypatch: pytest.MonkeyPatch, world: World, line: Shared
) -> None:
    ran = world.adopt(line)
    stores, store, (hop, scorer) = ran.stores, ran.stores.campaigns, line.made
    branch = closed_round(stores, hop, 1, scorer, moment=None)
    assert branch is not None

    def taken(*_args: object, **_kwargs: object) -> None:
        raise ConflictError("the cycle is taken")

    monkeypatch.setattr(launching, "land_admitted", taken)
    cycles = {d.name for d in store.campaign_cycle_dirs(hop.campaign_id)}
    steer = ForkCyclePayload(
        campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=1, candidate_id=str(branch.election.ended_on)
    )
    with pytest.raises(ConflictError, match="taken"):
        asyncio.run(run_here(CommandDispatcher(stores), CommandCall(steer, door=Door.HOST)))
    assert {d.name for d in store.campaign_cycle_dirs(hop.campaign_id)} == cycles, (
        "a refused offshoot's stub outlived the launch that cut it"
    )
    registry = JobRegistry.attach(stores.jobs_dir)
    (refused,) = [job for job in registry.list_all() if registry.refusal(job.job_id) is not None]
    assert refused.released and registry.undone(refused.job_id) is None, "a withdrawn offshoot was said kept"


# The steered forks cut from the applied scenario's fork, and from each other.
@pytest.mark.usefixtures("optimizing_memory")
def test_an_applied_scenario_forks_at_its_round_keeps_the_holdout_and_carries_its_criterion(
    world: World, line: Shared
) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    store = stores.campaigns
    criterion = "0.9 * accuracy + 0.1 * (1 - mean_latency_s)"
    scenario = CycleStart(config_overrides=ConfigOverrides(scoring=criterion))
    applied = _operator_fork(stores, hop, scenario, keep_rounds=True)
    index = store.load(applied, moment=None)
    assert index is not None and index.fork is not None
    assert index.fork.issued_by.id == str(stores.identity.user_id), "the fork names no issuer"
    assert drawn_partition(store, applied) == drawn_partition(store, hop), (
        "a redrawn holdout reads the fork's bench lift on rows its parent never held out"
    )
    assert store.last(hop, RunPhaseRecord) is not None, "the parent ran no phase"
    assert store.last(applied, RunPhaseRecord) is None, "a fork read its parent's phase"
    assert store.claimer(hop) is not None and store.claimer(applied) is None, "a fork read its parent's share"
    # OPERATOR_REWIND is the rebase branch, the one that lifts rounds 0..N-1; it stands on the
    # pick the parent's line stood on into the cut.
    crowns = store.standing_rounds(hop, moment=None).crowns
    stood = crowns[max(r for r in crowns if r < 2)]
    assert (index.fork.trigger, index.cut_round, index.from_candidate) == (
        ForkTrigger.OPERATOR_REWIND,
        2,
        RoundArm(round=1, arm=ArmKey(stood)),
    ), "a rewind's record names another arm than the pick its parent's line stood on"
    scored = (_laid(stores, applied).config.scoring, _laid(stores, hop).config.scoring)
    assert scored[0] == criterion != scored[1], (
        "the scenario's criterion missed its fork, or wrote through to its parent"
    )
    # A steer outside what the campaign permits is the babysit act, and a fork of that fork lays
    # its start over its parent's: steering nothing more, it still runs babysat, and its mint
    # stamps the intervention every answer it files is graded by.
    permitted = permitted_narrowing(stores, store.campaign(hop.campaign_id).root_cycle)
    steer = CycleStart(pipeline_overlay={"llm_only": {"model": "x"}})
    babysat = _operator_fork(stores, applied, steer, keep_rounds=True)
    assert _laid(stores, babysat).steers_outside(permitted), "an unpermitted steer forked clean"
    back = _operator_fork(stores, babysat, CycleStart(), keep_rounds=True)
    onward = _laid(stores, back)
    assert (onward.start_overlay, onward.steers_outside(permitted), onward.config.scoring) == (
        {"llm_only": {"model": "x"}},
        True,
        criterion,
    ), "a fork of a babysat fork dropped what its line laid, or ran clean"
    for fork, babysit in ((applied, False), (babysat, True), (back, True)):
        index = store.load(fork, moment=None)
        assert index is not None and index.human_intervened is babysit, (
            f"{fork.cycle_id} runs {'babysat' if babysit else 'clean'}, its mint stamped otherwise"
        )


# With no edit it steers nothing and stamps no intervention; a field cleared in the panel drops
# the candidate's value, and the layer below shows.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_panel_fork_off_a_candidate_runs_its_record_and_sends_only_the_operators_edit(
    world: World, line: Shared
) -> None:
    ran = world.adopt(line)
    stores, (hop, _) = ran.stores, line.made
    permitted = permitted_narrowing(stores, stores.campaigns.campaign(hop.campaign_id).root_cycle)
    candidate, measured = _measured_in(ran, hop, 2)
    ran_on = {n: c for n, c in measured.resolved_params.items() if n != "steps"}
    cleared = CycleStart(pipeline_overlay={"llm_only": {"route_order": None}})
    for start, laid in (
        (CycleStart(), ran_on),
        (cleared, {"llm_only": {k: v for k, v in ran_on["llm_only"].items() if k != "route_order"}}),
    ):
        fork = _operator_fork(stores, hop, start, candidate_id=str(candidate))
        panel = _laid(stores, fork)
        index = stores.campaigns.load(fork, moment=None)
        assert (panel.start_overlay, panel.steers_outside(permitted)) == (laid, False), (
            "a panel fork laid other params than its candidate's record and its edit, or steered"
        )
        assert index is not None and not index.human_intervened, (
            "a panel fork steering inside the menu was stamped babysat"
        )


# A human act stands at the round it landed in: a fork that lifts that round keeps it, one that
# re-runs it starts clean.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_fork_inherits_the_lines_human_act_it_lifts_and_starts_clean_where_it_reruns_it(
    world: World, line: Shared
) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    store = stores.campaigns
    # What a walk holds over its pass (`walk.py::open_walk`), taken before the act lands.
    walking = LedgerIndex.of(store.ledger(hop)).live(CycleState)
    store.act(hop, ArmAct.SKIP)
    acted = store.load(hop, moment=None)
    assert acted is not None and acted.intervened_at == walking.intervened_at == 2, (
        "the act stood off the line's round, or a pass's held fold never read it"
    )
    held = {}
    for cut in (1, 2, 3):
        asked = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=cut, keep_rounds=True)
        index = store.load(cut_operator_fork(stores, asked, CutRead(candidate=None, rows={}, rounds=None)), moment=None)
        assert index is not None
        held[cut] = (index.intervened_at, index.human_intervened)
    assert held == {1: (None, False), 2: (None, False), 3: (2, True)}, (
        "a fork inherited an act its cut displaced, or dropped one its cut keeps"
    )


# Graded once, as filed: the line's cells filed before its act keep their grade, and a fork
# keeping the act caps at B what it files past it: replayed anywhere, never on a ruler.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_cell_filed_before_the_lines_human_act_keeps_its_grade_and_one_past_it_caps_at_b(
    world: World, line: Shared
) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    stores = adopted.stores
    stores.campaigns.act(hop, ArmAct.SKIP)
    acted = stores.campaigns.last(hop, ArmActRecord)
    assert acted is not None
    fork = asyncio.run(adopted.fork(hop, 3, keep_rounds=True, budget=Budget(rounds=3))).hop
    graded = {
        (answer.created_at >= acted.timestamp, answer.provenance)
        for at in (hop, fork)
        for r in adopted.records(at)
        if isinstance(r, SampleScoredRecord)
        and r.result.facts.answer
        and (answer := stores.archive.answer(r.result.facts.answer)) is not None
    }
    assert (False, "A") in graded and {grade for past, grade in graded if past} == {"B"}, (
        "a cell was graded by its cycle, not by where it was filed against the line's act, or one past "
        "the act stopped replaying or reached the ruler"
    )


# It goes ahead on its own authority over the parent (bl1.B5).
@pytest.mark.usefixtures("optimizing_memory")
def test_a_fork_by_another_issuer_withdraws_the_launch_queued_on_its_parent(world: World, line: Shared) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    room = [0]
    queue = JobRegistry(stores.jobs_dir, capacity=lambda _live: room[0])
    (parents_launch,) = request_jobs(
        stores=stores, job_registry=queue, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    ).jobs
    assert parents_launch.queued, "guard: the parent's launch holds a place in line"
    room[0] = 1
    other = dataclasses.replace(stores, identity=dataclasses.replace(stores.identity, claims={"principal": "sub-1"}))
    asked = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=2, keep_rounds=True)

    async def forked() -> None:
        dispatched = await CommandDispatcher(other, job_registry=queue).answer(
            fork_cycle, CommandCall(asked, door=Door.HOST, here=True)
        )
        (held,) = dispatched.result.launches
        # The journey asks what the fork's act does to its parent, not what its run does next.
        async with job_act()(Opening(other, queue, held.job_id)):
            pass
        await asyncio.to_thread(queue.release, held.job_id)

    asyncio.run(forked())
    withdrawn = queue.get(parents_launch.job_id)
    assert withdrawn is not None and withdrawn.released and withdrawn.queued is False, (
        "a fork left its parent's queued launch to run beside it"
    )
    assert stores.campaigns.holder(hop) is None, "a withdrawn launch still claims the parent"
    assert stores.campaigns.last(hop, CycleSupersededRecord) is not None, "the fork never took"


def test_a_fork_off_a_parent_no_job_holds_files_no_pause_on_it(displaced: Shared) -> None:
    # No run would take it, so a pause filed there reads `pause refused` on a trail whose asker never asked one.
    with displaced.reading() as stores:
        kinds = [record.kind for _, record in stores.commands.book().lines()]
    assert CommandKind.FORK_CYCLE in kinds, kinds
    assert CommandKind.PAUSE not in kinds, "a fork asked a pause of a parent no run held"


def test_a_forks_lift_levels_stand_on_its_parents_ladder_as_it_stood_at_its_cut(
    displaced: Shared, origin_forks: Shared
) -> None:
    # A level is its individual's LATEST reading: a parent round past the cut moves none the fork saw.
    rewind, steers = displaced.made, origin_forks.made
    worlds = ((displaced, rewind.parent, [rewind.fork]), (origin_forks, steers.hop, [steers.unmodified, steers.edited]))
    for shared, parent, forks in worlds:
        with shared.reading() as stores:
            closes = stores.campaigns.standing_rounds(parent, moment=None).rounds
            for fork in forks:
                index = stores.campaigns.load(fork, moment=None)
                assert index is not None
                cut = index.cut_round
                assert cut is not None
                below = lift_levels(closes[n] for n in sorted(closes) if n < cut).fitness_lift
                own = stores.campaigns.standing_rounds(fork, moment=None).rounds
                assert stores.campaigns.lift_levels(fork) == lift_levels((own[n] for n in sorted(own)), on=below), fork


def test_a_forks_mint_files_the_start_its_command_filed_field_for_field(
    displaced: Shared, origin_forks: Shared
) -> None:
    # The root's invariant (`records/lineage.py::CycleStart`): nothing converts an ask before its filing, so a
    # steer's and a rewind's mint hold what their command's payload held.
    rewind, steers = displaced.made, origin_forks.made
    for shared, forks in ((displaced, [rewind.fork]), (origin_forks, [steers.unmodified, steers.edited])):
        with shared.reading() as stores:
            asked = {job.hop: job.command for job in read_box(stores.jobs_dir).jobs.values()}
            for fork in forks:
                command, minted = asked[fork], stores.campaigns.read(fork, CYCLE_FACTS, moment=None).minted
                assert command is not None and minted is not None
                filed = stores.commands.book().filing(command.command_id)
                payload = filed.payload if filed is not None else None
                assert isinstance(payload, ForkCyclePayload)
                assert minted.start == payload.start, f"{fork}: a mint filed a start its ask never sent"


@pytest.mark.usefixtures("optimizing_memory")
async def test_every_door_that_cuts_a_fork_mints_the_start_and_cut_its_command_filed(
    world: World, line: Shared
) -> None:
    # A steer off round 1's crown setting one value, asked the same at each door the command log files (`Door`): its
    # mint is its ask, its cut the crown and rounds it read, and the lay types the value alike at every door.
    adopted, (hop, scorer) = world.adopt(line), line.made
    branch = closed_round(adopted.stores, hop, 1, scorer, moment=None)
    assert branch is not None and branch.election.ended_on is not None, "vacuous: round 1 crowned nothing"
    crown, steer = str(branch.election.ended_on), CycleStart(pipeline_overlay={"llm_only": {"temperature": 0.3}})
    read = {}
    for door in Door:
        fork = (await adopted.fork(hop, 1, door=door, candidate_id=crown, start=steer, budget=Budget(rounds=0))).hop
        minted = adopted.stores.campaigns.read(fork, CYCLE_FACTS, moment=None).minted
        assert minted is not None and minted.start == steer, f"{door}: a start its ask never sent"
        assert minted.cut is not None and minted.cut.candidate is not None, f"{door}: its cut read no candidate"
        read[door] = (minted.cut, _laid(adopted.stores, fork).start_overlay)
    assert read[Door.TERMINAL][1]["llm_only"]["temperature"] == 0.3, "the set value never reached the lay"
    assert all(cut == read[Door.TERMINAL] for cut in read.values()), f"the doors' mints read their cuts apart: {read}"
