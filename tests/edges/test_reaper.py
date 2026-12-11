"""The reaper takes a producer only once it no longer holds its cycle, and reclaim spares an owned
inner tree (`promptpotter/application/jobs/reaper.py`)."""

import asyncio
import os
import shutil
import sys
from pathlib import Path

import pytest
from factories import fact_root
from offline_world import Router
from world import World

from edges.factories import minted_inner_tree, run_holding
from edges.security_world import _destroyed, _HeldCycle
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.jobs.launcher.opening import refuse_taken_cycle
from promptpotter.application.jobs.reaper import SWEEP_STEP, reclaim_orphan_inner_trees, sweep, sweep_dead_cycles
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import jobs_dir
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import PauseCyclePayload
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.phases import PauseCause, ProducerState, RunPhase, StopReason
from promptpotter.domain.records.run_phase import Ended, Paused, RunPhaseRecord
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.layout import inner_trees_dir
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import CycleBusyError

pytestmark = pytest.mark.usefixtures("served_home")


# Each step reads the producer state the step before it left on the one cycle.
@pytest.mark.usefixtures("optimizing_memory")
async def test_the_reaper_takes_a_producer_only_once_it_no_longer_holds_its_cycle(world: World) -> None:
    built_stores = world.stores
    campaigns = built_stores.campaigns
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 0)
    async with world.vanished() as hop:
        cycle_dir, ledger = campaigns.cycle_dir(hop), campaigns.ledger(hop)
        os.utime(ledger, (0, 0))
        await asyncio.to_thread(sweep_dead_cycles, built_stores.root)
        quiet = campaigns.read(hop, CYCLE_FACTS, moment=None)
        assert quiet.stop_reason is None, "a quiet held producer was reaped"
        assert campaigns.run_state(hop).producer.state is not ProducerState.SILENT
        with pytest.raises(CycleBusyError):
            refuse_taken_cycle(built_stores, hop)
        with pytest.raises(CycleBusyError):
            await asyncio.to_thread(_destroyed, built_stores, registry, hop.campaign_id)
        assert campaigns.read(hop, CYCLE_FACTS, moment=None).ended_at is None
        # A fresh heartbeat with no lock held is still dead, and a pause it accepted before it died
        # stands for no producer: the crash reads vanished, never a clean pause (bl1.B12).
        pause = PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, reason="Ctrl+C")
        await CommandDispatcher(built_stores).dispatch(CommandCall(pause, door=Door.HOST))
        assert built_stores.commands.book().controls(built_stores.campaigns.subject(hop)).pause is not None
    os.utime(ledger)
    gone = built_stores.campaigns.run_state(hop)
    assert (gone.run_phase, gone.producer.state, gone.producer.attached) == (
        RunPhase.DETACHED,
        ProducerState.SILENT,
        False,
    ), "a dead producer's accepted pause read as a clean pause"
    await asyncio.to_thread(sweep_dead_cycles, built_stores.root)
    swept = campaigns.read(hop, CYCLE_FACTS, moment=None)
    assert swept.stop_reason is StopReason.PRODUCER_VANISHED
    assert built_stores.commands.book().controls(built_stores.campaigns.subject(hop)).pause is None, (
        "a reaped cycle's pause still stood"
    )
    ended_ledger = campaigns.ledger(hop).read_bytes()
    await asyncio.to_thread(sweep_dead_cycles, built_stores.root)
    assert campaigns.ledger(hop).read_bytes() == ended_ledger, "one dead producer was swept twice"
    # A finished run still writing its last files holds the cycle against a delete.
    producer = await asyncio.to_thread(run_holding, built_stores, hop)
    finishing = built_stores.campaigns.run_state(hop)
    assert (finishing.run_phase, finishing.producer.attached) == (RunPhase.TERMINAL, True)
    with pytest.raises(CycleBusyError) as unseen:
        await asyncio.to_thread(_destroyed, built_stores, registry, hop.campaign_id)
    # The refusal names the hold off the book's claim, never a lock file.
    assert unseen.value.details["job_id"] == producer, "a delete's refusal named no holder"
    assert not (cycle_dir / ".runtime" / "producer.lock").exists()
    await asyncio.to_thread(JobRegistry.attach(built_stores.jobs_dir).release, producer)
    ended = built_stores.campaigns.run_state(hop)
    assert (ended.run_phase, ended.producer.state) == (RunPhase.TERMINAL, ProducerState.ABSENT)
    # A pause landed between the reaper's read (the dead producer's) and its lock stands.
    campaigns.append(hop, RunPhaseRecord.stop(StopReason.PAUSED, cause=PauseCause.COMMAND))
    assert campaigns.declare_ended(hop, StopReason.PRODUCER_VANISHED) is False
    raced = campaigns.last(hop, RunPhaseRecord)
    assert raced is not None and isinstance(raced.state, Paused), (
        "a pause landed after the reaper's read was ended vanished"
    )


@pytest.mark.skipif(sys.platform == "win32", reason="Windows deletes no cycle under a held lock")
async def test_a_cycle_deleted_between_a_reap_writes_temporary_and_its_replace_leaves_the_sweep_whole(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    built_stores = world.stores
    campaigns = built_stores.campaigns
    # One after the other: a second run would wait on the first's claim of the same cell.
    async with world.vanished() as first:
        pass
    async with world.vanished() as second:
        hops = (first, second)
    deleted: list[CycleHop] = []
    replace = os.replace

    def deleting_first(src: str, dst: str, *args: object, **kwargs: object) -> None:
        if not deleted:
            deleted.append(next(h for h in hops if str(campaigns.cycle_dir(h)) in dst))
            shutil.rmtree(campaigns.cycle_dir(deleted[0]))
        replace(src, dst, *args, **kwargs)  # type: ignore[arg-type]

    with monkeypatch.context() as patched:
        patched.setattr(os, "replace", deleting_first)
        await asyncio.to_thread(sweep_dead_cycles, built_stores.root)
    # The first replace is a projection's, past the ending's append: that cycle was reaped, then deleted.
    assert deleted, "the sweep reaped no cycle"
    unswept = JobRegistry.attach(jobs_dir(built_stores.projects_root)).unswept()
    # The second run's own launch swept the first's dead producer: its orphans step is not this.
    swept_faults = [fault for fault in unswept if fault.startswith(f"{SWEEP_STEP}:")]
    assert swept_faults == [], f"a cycle deleted under the sweep aborted it: {swept_faults}"
    assert not campaigns.cycle_dir(deleted[0]).exists(), "the reap re-made the deleted cycle"
    (kept,) = set(hops) - set(deleted)
    swept = campaigns.read(kept, CYCLE_FACTS, moment=None)
    assert swept.stop_reason is StopReason.PRODUCER_VANISHED


@pytest.mark.usefixtures("optimizing_memory")
def test_reclaim_spares_an_inner_tree_whose_owner_cycle_exists_and_one_whose_name_spells_no_owner(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    # Terminal or not; a name of one id spells no (campaign, cycle) pair, so no owner derives from it.
    hop = held_cycle.hop
    owned = minted_inner_tree(built_stores, hop.campaign_id, hop.cycle_id).projects_root
    unprovable = inner_trees_dir(built_stores.shared_root) / "c__aaaaaa"
    (unprovable / "tenant").mkdir(parents=True)
    reclaim_orphan_inner_trees(built_stores.root)
    assert (owned / built_stores.tenant_id).is_dir() and unprovable.is_dir(), "an inner tree with an owner was reaped"


@pytest.mark.usefixtures("optimizing_memory")
def test_an_orphan_inner_tree_the_sweep_cannot_delete_stands_in_machine_status(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    orphan = minted_inner_tree(built_stores, "ppself__aaaaaa", "orphaned-outer-cycle").projects_root

    def refused(*_: object, **__: object) -> None:
        raise PermissionError(13, "Permission denied", str(orphan))

    with monkeypatch.context() as patched:
        patched.setattr(CampaignStore, "delete_inner_tree", refused)
        sweep(built_stores.root)
    unswept = JobRegistry.attach(jobs_dir(built_stores.projects_root)).unswept()
    assert orphan.is_dir() and any(f.startswith("orphans: ") and orphan.name in f for f in unswept), (
        f"an undeletable orphan inner tree was swallowed: {unswept}"
    )
    sweep(built_stores.root)
    assert not orphan.exists(), "a deletable orphan inner tree survived the sweep"
    assert not JobRegistry.attach(jobs_dir(built_stores.projects_root)).unswept(), (
        "a clean pass left the refusal standing"
    )


@pytest.mark.usefixtures("optimizing_memory", "offline")
def test_two_campaigns_on_one_origin_share_no_inner_tree_so_deleting_one_spares_the_others(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    campaigns = built_stores.campaigns
    finished = asyncio.run(World(built_stores, offline, tmp_path / "a").minted())
    other = asyncio.run(World(built_stores, offline, tmp_path / "b").minted())
    a = minted_inner_tree(built_stores, finished.campaign_id, finished.cycle_id).projects_root
    b = minted_inner_tree(built_stores, other.campaign_id, finished.cycle_id).projects_root
    assert a != b
    # Finished, so the delete guard is about the inner tree key and not about liveness.
    CycleEventLog.open(CycleDir(campaigns.cycle_dir(finished))).append(
        RunPhaseRecord(state=Ended(stop_reason=StopReason.ROUNDS_BUDGET))
    )
    assert campaigns.delete_campaign(finished.campaign_id, keep_results=False)
    assert not a.exists() and (b / built_stores.tenant_id).is_dir(), "one campaign's delete took another's inner tree"
