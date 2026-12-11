"""A held job handed to its own process (`worker.py`), started with its job id alone: the worker reads all it
runs on off its job (`Job.command`, `Job.hop`, `Job.granted`) and the install's roots."""

import asyncio
import contextlib
import threading

from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.infrastructure.store.io import open_append
from promptpotter.infrastructure.store.layout import CycleLayout


async def spawn_job(opening: Opening, hop: CycleHop) -> asyncio.Task[None]:
    """*opening*'s job run in its own process on *hop*, returning only once that process holds the job:
    a spawner gone before that, its producer lock with it, would leave a job a reconciling read
    releases under its child. Until a process takes the job nothing else will ever hand its slot back or stamp its
    cycle: *opening*'s exit does, on a raise. Answers the task that ends when the process exits."""
    log_path = CycleLayout(opening.stores.campaigns.cycle_dir(hop)).job_log
    loop, job_id = asyncio.get_running_loop(), opening.job_id
    with open_append(log_path) as log:
        child = spawning.start(job_id, log=log)
    said: asyncio.Future[bool] = loop.create_future()

    def settle(took: bool) -> None:
        # A loop closed first is a server gone: its shutdown cancelled the wait.
        with contextlib.suppress(RuntimeError):
            loop.call_soon_threadsafe(lambda: None if said.done() else said.set_result(took))

    spawning.on_adoption(child, job_id, settle)
    if not await said:
        raise RuntimeError(f"job {job_id}'s process exited before taking the job over (log {log_path})")
    # Its adoption line names the child: *opening*'s exit ends nothing from here (`JobRegistry.holds`).

    exited = asyncio.Event()

    def _await_exit() -> None:
        child.wait()
        # A loop closed first is a server gone: its shutdown cancelled the exit's task.
        with contextlib.suppress(RuntimeError):
            loop.call_soon_threadsafe(exited.set)

    # A daemon thread, never `to_thread(child.wait)`: an executor thread holds the server's exit until the run ends.
    threading.Thread(target=_await_exit, name=f"job-{job_id}-exit", daemon=True).start()

    async def watch() -> None:
        await exited.wait()

    return asyncio.create_task(watch(), name=f"job-{job_id}")
