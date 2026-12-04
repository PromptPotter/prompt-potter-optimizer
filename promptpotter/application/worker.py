"""Every job's own process, started with its job id alone: a run its spawner held past admission
(`held.py::spawn_job`) and a queued launch a freed slot promotes (`JobRegistry.promote`), its asker gone or not.
Its command (`Job.command`) names the act, who asked and by which door; it runs as its asker's account stands now
(`identity/accounts.py::identity_of_asker`), on the install's roots, its run held in this process."""

import asyncio
import sys
from contextlib import ExitStack

from promptpotter.application.commands.dispatcher import CommandDispatcher
from promptpotter.application.commands.launching import launched
from promptpotter.application.datasets.startability import campaign_dataset
from promptpotter.application.initialization.stages import HeldLaunch, Inline, LaunchRequest
from promptpotter.application.jobs.launcher.admission import refuse_campaign
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.jobs.spawning import tell_spawner
from promptpotter.application.runner.entry import run_held
from promptpotter.config.logging import setup_logging
from promptpotter.domain.command_events import CommandRecord
from promptpotter.domain.command_payloads import ForkCyclePayload, StartRunPayload
from promptpotter.domain.job import Job
from promptpotter.domain.phases import StopOutcome, stop_reason_outcome
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.identity.accounts import identity_of_asker
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import NotFoundError


async def work(job_id: str) -> StopOutcome | None:
    """The job's run, taken over by this process; ``None`` where it was released first. A raise
    before its opening holds the job (its word to its spawner refused, its asker's account
    refusing it) releases it with that raise, which files the refusal."""
    root = Root.from_env()
    job_registry = JobRegistry.attach(root.jobs_dir)
    if (job := await asyncio.to_thread(job_registry.adopt, job_id)) is None:
        return None
    try:
        tell_spawner()
        held = await _held(job, root, job_registry)
        _, result = await run_held(held, readout_sink=None)
    except BaseException as exc:
        await asyncio.to_thread(job_registry.release, job_id, exc)
        if isinstance(exc, KeyboardInterrupt | asyncio.CancelledError):
            return StopOutcome.PAUSED
        if isinstance(exc, Exception):
            return StopOutcome.FAILED
        raise
    return stop_reason_outcome(result.end.reason)


async def _held(job: Job, root: Root, job_registry: JobRegistry) -> HeldLaunch:
    """*job*'s launch held here: one admitted opens its cycle under its grant; a queued one acts its
    command again on the claimed job, past the money admission."""
    if (command := job.command) is None:
        raise RuntimeError(f"job {job.job_id} acts for no command, so no process of its own runs it")
    paths = IdentityPaths(root.projects_root)
    identity = await asyncio.to_thread(identity_of_asker, command.asker, command.door, paths)
    stores = build_stores(identity, root=root)
    book = await asyncio.to_thread(stores.commands.book)
    if (record := book.filing(command.command_id)) is None:
        raise NotFoundError(f"the command {command.command_id} job {job.job_id} acts for is gone")
    if job.admitted:
        return await _handed(job, stores, job_registry, record)
    dispatcher = CommandDispatcher(stores, job_registry, inline=Inline(claimed=job))
    acted = await dispatcher.act_claimed(record, command.door)
    (held,) = (await launched(acted, record.payload, dispatcher, command.door)).held  # held here, alone
    return held


async def _handed(job: Job, stores: Stores, job_registry: JobRegistry, record: CommandRecord) -> HeldLaunch:
    """A run its spawner admitted and handed off: its cycle, asked again here alone under its claim
    (the admitting process opened nothing of it), opened at the run mode its command asked."""
    assert job.hop is not None, "a run is handed off on the cycle it holds"
    opening = Opening(stores, job_registry, job, held=job.granted)
    with ExitStack() as refused:
        refused.push(opening)
        # A refusal is the job's, never the cycle's stop: the cycle keeps the one it had.
        refuse_campaign(stores, (at := stores.campaigns.campaign_cycle(job.hop)).campaign)
        dataset = campaign_dataset(stores, at.campaign)
        refused.pop_all()
    payload = record.payload
    mode = payload.mode if isinstance(payload, StartRunPayload | ForkCyclePayload) else RunMode()
    (held,) = await LaunchRequest(dataset, Budget(), at, mode=mode, openings=(opening,)).held()
    return held


if __name__ == "__main__":
    from promptpotter.application.maintenance.landing import land_at_entry

    setup_logging()
    land_at_entry(every_treatment=False)
    if (_outcome := asyncio.run(work(sys.argv[1]))) is not None and (_code := _outcome.exit_code):
        sys.exit(_code)
