"""The reaper takes a producer only once it no longer holds its cycle
(`promptpotter/application/jobs/reaper.py`)."""

import asyncio
import os

import pytest
from factories import fact_root
from world import World

from edges.factories import run_holding
from edges.security_world import _destroyed
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.jobs.launcher.opening import refuse_taken_cycle
from promptpotter.application.jobs.reaper import sweep_dead_cycles
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import PauseCyclePayload
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.phases import PauseCause, ProducerState, RunPhase, StopReason
from promptpotter.domain.records.run_phase import Paused, Running, RunPhaseRecord
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.producer_lock import this_producer
from promptpotter.shared.errors import CycleBusyError


# Each step reads the producer state the step before it left on the one cycle.
@pytest.mark.usefixtures("optimizing_memory")
async def test_the_reaper_takes_a_producer_only_once_it_no_longer_holds_its_cycle(world: World) -> None:
    built_stores = world.stores
    campaigns = built_stores.campaigns
    registry = JobRegistry(fact_root().jobs_dir, capacity=0)
    hop = await world.minted()
    await asyncio.to_thread(run_holding, built_stores, hop)
    campaigns.append(hop, RunPhaseRecord(state=Running()))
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
    pause = PauseCyclePayload(address=hop.address, reason="Ctrl+C")
    await CommandDispatcher(built_stores).dispatch(CommandCall(pause, door=Door.HOST))
    assert built_stores.commands.book().controls(built_stores.campaigns.subject(hop)).pause is not None
    # As a kill lets it go: the lock free, its file still there.
    producer_lock.release(producer_lock.producer_path(built_stores.jobs_dir, this_producer(built_stores.jobs_dir)))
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
    producer_lock.retire_producer(built_stores.jobs_dir)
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
