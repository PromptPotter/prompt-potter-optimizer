"""Every job's own process, started with its job id alone: a job its spawner held past admission
(`held.py::spawn_job`) and a queued launch a freed slot promotes (`JobRegistry.promote`), its asker gone or not.
Its command (`Job.command`) names the act, who asked and by which door; it runs as its asker's account stands now
(`identity/accounts.py::identity_of_asker`), on the install's roots, its run held in this process."""

import asyncio
import sys

from promptpotter.application.commands.dispatcher import CommandDispatcher
from promptpotter.application.commands.launching import launched
from promptpotter.application.initialization.stages import Inline, job_cycle
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.jobs.spawning import tell_spawner
from promptpotter.application.runner.entry import run_job
from promptpotter.config.logging import setup_logging
from promptpotter.domain.job import Job
from promptpotter.domain.phases import StopOutcome, stop_reason_outcome
from promptpotter.infrastructure.identity.accounts import identity_of_asker
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import NotFoundError


async def work(job_id: str) -> StopOutcome | None:
    """The job's run, taken over by this process; ``None`` where it was released first. A raise before any exit
    holds the job (its word to its spawner refused, its asker's account refusing it) releases it with that raise,
    which files the refusal; from its hold on, each stretch's own exit does (`hold`, `job_cycle`, `run_job`)."""
    root = Root.from_env()
    job_registry = JobRegistry.attach(root.jobs_dir)
    if (job := await asyncio.to_thread(job_registry.adopt, job_id)) is None:
        return None
    try:
        try:
            tell_spawner()
            stores = await _asked(job, root, job_registry)
        except BaseException as exc:
            await asyncio.to_thread(job_registry.release, job_id, exc)
            raise
        async with job_cycle(stores, job_id) as session:
            _, result = await run_job(job_id, session, readout_sink=None)
    except KeyboardInterrupt, asyncio.CancelledError:
        return StopOutcome.PAUSED
    except Exception:  # noqa: BLE001
        # Filed where it raised: the job's refusal, or its cycle's stop.
        return StopOutcome.FAILED
    return stop_reason_outcome(result.end.reason)


async def _asked(job: Job, root: Root, job_registry: JobRegistry) -> Stores:
    """*job*'s stores as its asker's account stands now, the job held on its cycle: one its spawner admitted is, a
    queued one acts its command again on the claimed job, past the money admission, whose exits are its act's."""
    if (command := job.command) is None:
        raise RuntimeError(f"job {job.job_id} acts for no command, so no process of its own runs it")
    paths = IdentityPaths(root.projects_root)
    identity = await asyncio.to_thread(identity_of_asker, command.asker, command.door, paths)
    stores = build_stores(identity, root=root)
    if job.admitted:
        return stores
    book = await asyncio.to_thread(stores.commands.book)
    if (record := book.filing(command.command_id)) is None:
        raise NotFoundError(f"the command {command.command_id} job {job.job_id} acts for is gone")
    dispatcher = CommandDispatcher(stores, job_registry, inline=Inline(claimed=job))
    acted = await dispatcher.act_claimed(record, command.door)
    await launched(acted, record.payload, dispatcher, command.door)
    return stores


if __name__ == "__main__":
    from promptpotter.application.maintenance.landing import land_at_entry

    setup_logging()
    land_at_entry(every_treatment=False)
    if (_outcome := asyncio.run(work(sys.argv[1]))) is not None and (_code := _outcome.exit_code):
        sys.exit(_code)
