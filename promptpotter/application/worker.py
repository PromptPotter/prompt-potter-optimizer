"""Every job's own process, started with its job id alone (`JobRegistry.start`): a job that took its slot at its ask
and a queued launch a freed slot promotes, its asker gone or not. Its command (`Job.command`) names the act, who asked
and by which door; it runs as its asker's account stands now (`identity/accounts.py::identity_of_asker`), on the
install's roots, through the one run def (`runner/entry.py::run_job`)."""

import asyncio
import gc
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from promptpotter.application.commands.launching import job_act
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.jobs.spawning import say_into, tell_spawner
from promptpotter.application.runner.entry import run_job
from promptpotter.application.session import Session
from promptpotter.config.logging import setup_logging
from promptpotter.domain.phases import StopOutcome, stop_reason_outcome
from promptpotter.infrastructure.identity.accounts import identity_of_asker
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.store.io import open_append
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores


@asynccontextmanager
async def _logged(opening: Opening) -> AsyncIterator[Session]:
    """The job's act, its process's words its cycle's once its run is open (`CycleLayout.job_log`): until then they are its
    refusal's last words (`JobRegistry.start`)."""
    async with job_act()(opening) as session:
        with open_append(CycleLayout(session.store.campaigns.cycle_dir(session.hop)).job_log) as log:
            say_into(log)
        yield session


async def work(job_id: str, root: Root) -> StopOutcome | None:
    """The job's run, taken over by this process; ``None`` where it is not this process's to take (`JobRegistry.adopt`):
    released first, taken by another, or left queued for a slot. A raise before it takes the job escapes to its
    entry, which ends the job with it (`JobRegistry.untaken`). A raise before its run's exit
    holds the job (its word to its spawner refused, its asker's account refusing it) releases it with that raise,
    which files the refusal; from there the run's exit does (`run_job`)."""
    job_registry = JobRegistry.attach(root.jobs_dir)
    if (job := await asyncio.to_thread(job_registry.adopt, job_id)) is None:
        return None
    try:
        try:
            tell_spawner()
            if (command := job.command) is None:
                raise RuntimeError(f"job {job_id} acts for no command, so no process of its own runs it")
            paths = IdentityPaths(root.projects_root)
            identity = await asyncio.to_thread(identity_of_asker, command.asker, command.door, paths)
            stores = build_stores(identity, root=root)
        except BaseException as exc:
            await asyncio.to_thread(job_registry.release, job_id, exc)
            raise
        _, result = await run_job(job_id, stores, _logged)
    except KeyboardInterrupt, asyncio.CancelledError:
        return StopOutcome.PAUSED
    except Exception:  # noqa: BLE001
        # Filed where it raised: the job's refusal on its END line, or its cycle's stop.
        return StopOutcome.FAILED
    return stop_reason_outcome(result.end.reason)


if __name__ == "__main__":
    from promptpotter.application.maintenance.landing import entry_root, land_at_entry

    gc.freeze()  # as `cli/main.py::main`
    setup_logging()
    _root = entry_root()
    try:
        land_at_entry(_root, every_treatment=False)
        _outcome = asyncio.run(work(sys.argv[1], _root))
    except Exception as _refused:
        # Before it took its job: it ends the job itself with why, whether or not its spawner lives.
        JobRegistry.attach(_root.jobs_dir).untaken(sys.argv[1], _refused)
        raise
    if _outcome is not None and (_code := _outcome.exit_code):
        sys.exit(_code)
