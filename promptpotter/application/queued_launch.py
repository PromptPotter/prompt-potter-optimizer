"""A queued launch's own process, started by the slot that freed for it (`JobRegistry.promote`), its
asker gone or not: its ask (`command_events.py::QueuedLaunch`) rides stdin, and its command's act
runs here on the claimed job, past the money admission, as its asker's account stands now, its run
held in this process."""

from __future__ import annotations

import asyncio
import sys

from promptpotter.application.commands.dispatcher import CommandDispatcher
from promptpotter.application.commands.launching import launched
from promptpotter.application.initialization.stages import Inline
from promptpotter.application.jobs.launcher.held import stores_of
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.jobs.spawning import tell_spawner
from promptpotter.application.runner.entry import run_held
from promptpotter.config.logging import setup_logging
from promptpotter.domain.command_events import QUEUED_LAUNCH, QueuedLaunch
from promptpotter.domain.phases import StopOutcome, stop_reason_outcome
from promptpotter.infrastructure.identity.accounts import identity_of_asker
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.shared.errors import NotFoundError


async def act_queued(ask: QueuedLaunch) -> StopOutcome | None:
    """Its command's act and its run, on its job, taken over by this process; ``None`` where that
    was released first. A raise before its opening holds the job (its word to its spawner refused,
    or its asker's account refusing it) releases it with that raise, which files the refusal."""
    job_registry = JobRegistry.attach(ask.jobs_dir)
    if (job := await asyncio.to_thread(job_registry.adopt, ask.job_id)) is None:
        return None
    try:
        tell_spawner()
        paths = IdentityPaths(ask.projects_root)
        identity = await asyncio.to_thread(identity_of_asker, ask.asker, ask.door, paths)
        stores = await asyncio.to_thread(stores_of, ask, identity)
        dispatcher = CommandDispatcher(stores, job_registry, inline=Inline(claimed=job))
        book = await asyncio.to_thread(stores.commands.book)
        if (record := book.filing(ask.command_id)) is None:
            raise NotFoundError(f"the command {ask.command_id} this launch queued for is gone")
        acted = await dispatcher.act_claimed(record, ask.door)
        launch = await launched(acted, record.payload, dispatcher, ask.door)
        (held,) = launch.held  # held here, alone
        _, result = await run_held(held, readout_sink=None)
    except BaseException as exc:
        await asyncio.to_thread(job_registry.release, ask.job_id, exc)
        if isinstance(exc, KeyboardInterrupt | asyncio.CancelledError):
            return StopOutcome.PAUSED
        if isinstance(exc, Exception):
            return StopOutcome.FAILED
        raise
    return stop_reason_outcome(result.end.reason)


if __name__ == "__main__":
    from promptpotter.application.maintenance.landing import land_at_entry

    setup_logging()
    _ask = QUEUED_LAUNCH.validate_json(sys.stdin.buffer.read())
    land_at_entry(every_treatment=False)
    if (_outcome := asyncio.run(act_queued(_ask))) is not None and (_code := _outcome.exit_code):
        sys.exit(_code)
