"""A held cycle refuses every door that would take or destroy it (`promptpotter/infrastructure/holders.py`)."""

import asyncio
import contextlib
import functools
from collections.abc import Callable

import pytest
from factories import fact_root

from edges.security_world import _HeldCycle
from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.commands import cycle_acts
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.jobs.launcher.admission import Asked, paid_pass, request_jobs
from promptpotter.application.jobs.launcher.opening import Opening, destroying, refuse_taken_cycle
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import CleanupEmptyCyclesPayload, DeleteCyclePayload, ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import CampaignLaunch, ScoringPass
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.records.lineage import CutRead
from promptpotter.domain.refusal import RefusalError
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import CycleBusyError
from promptpotter.shared.measurement_context import MeasurementRole


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_taken_cycle_refuses_every_door_that_would_take_or_destroy_it(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    # A row is a holder and the doors it refuses: a launch a full box queued holds its cycle from the
    # moment it is accepted; a pass holds its cycle, a stub's too, from its registration under the
    # gate, before it holds the cycle.
    hop, jobs = held_cycle.hop, fact_root().jobs_dir
    # An offshoot, so its parent stands and is launched.
    asked = ForkCyclePayload(address=hop.address)
    stub = cut_operator_fork(built_stores, asked, CutRead(candidate=None, rounds=None))
    at = built_stores.campaigns.campaign_cycle(hop)
    queue = JobRegistry(jobs, capacity=0)
    passes = JobRegistry(jobs, capacity=1)
    ask = functools.partial(request_jobs, stores=built_stores, asks=(LaunchAsk(at, at.campaign, Budget(), ()),))
    launch = functools.partial(
        ask, job_registry=queue, holder=CampaignLaunch("ds1", slot="machine"), hop=hop, waits=True
    )

    def scored(on: CycleHop) -> Callable[[], Asked]:
        holder = ScoringPass(MeasurementRole.BENCH)
        asks = (LaunchAsk(at._replace(cycle_id=on.cycle_id), at.campaign, Budget(), ()),)
        return functools.partial(ask, job_registry=passes, holder=holder, hop=on, asks=asks)

    def destroyed(registry: JobRegistry) -> None:
        with destroying(built_stores, registry, hop.campaign_id):
            pass

    async def paid() -> None:
        at = built_stores.campaigns.campaign_cycle(hop)
        async with paid_pass(stores=built_stores, pass_kind=MeasurementRole.BENCH, at=at, declared=Budget(), sends=()):
            pass

    async def deleted(on: CycleHop) -> object:
        delete = DeleteCyclePayload(address=on.address)
        return await CommandDispatcher(built_stores, passes).dispatch(CommandCall(delete, door=Door.HOST))

    def hidden() -> None:
        # The hold is read off the box fold: the cycle's own files hidden, no side file stands in for it.
        moved = held_cycle.cycle_dir.rename(held_cycle.cycle_dir.with_name("hidden"))
        try:
            refuse_taken_cycle(built_stores, hop)
        finally:
            moved.rename(held_cycle.cycle_dir)

    # An embedded host's run takes no slot: its claim on the account's book holds its cycle.
    opened = contextlib.ExitStack()

    def hosted() -> Asked:
        holder = CampaignLaunch("ds1", slot="host")
        asked = ask(job_registry=passes, holder=holder, hop=hop)
        opened.enter_context(Opening.of(built_stores, asked.jobs[0].job_id))
        return asked

    taken: tuple[tuple[Callable[[], Asked], Callable[[str], object], tuple[Callable[[], object], ...]], ...] = (
        (launch, queue.cancel_queued, (lambda: destroyed(queue), launch, paid, hidden)),
        (scored(hop), passes.release, (lambda: destroyed(passes),)),
        (scored(stub), passes.release, (lambda: deleted(stub),)),
        (hosted, lambda _: opened.close(), (launch, lambda: destroyed(passes))),
    )  # fmt: skip
    for take, let_go, doors in taken:
        (job,) = await asyncio.to_thread(take)
        assert built_stores.campaigns.run_state(hop).producer.attached is (take in (launch, hosted)), "held unread"
        for door in doors:
            with pytest.raises((CycleBusyError, RefusalError)):
                answered = await asyncio.to_thread(door)
                if asyncio.iscoroutine(answered):
                    await answered
        await asyncio.to_thread(let_go, job.job_id)
    # A sweep whose list predates a pass's hold asks again at its act, and leaves the stub.
    (stub_pass,) = await asyncio.to_thread(scored(stub))
    sweep = CleanupEmptyCyclesPayload(address=stub.address)
    with pytest.MonkeyPatch.context() as stale:
        stale.setattr(cycle_acts, "deletable_stubs", lambda *_: [stub])
        await CommandDispatcher(built_stores, passes).dispatch(CommandCall(sweep, door=Door.HOST))
    await asyncio.to_thread(passes.release, stub_pass.job_id)
    assert built_stores.campaigns.cycle_dir(stub).is_dir(), "a stub a pass registered on was deleted"
    await deleted(stub)
    assert not built_stores.campaigns.cycle_dir(stub).is_dir(), "a stub no one holds survived it"
