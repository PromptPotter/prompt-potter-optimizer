"""A held launch handed to its own process (`spawn_job`), whose ``JobSpec`` rides stdin
(`domain/job.py::LaunchedAs`); one held here runs at `runner/entry.py::run_held`."""

from __future__ import annotations

import asyncio
import contextlib
import subprocess
import threading
from pathlib import Path

from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.spawning import adopted, start
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import LaunchedAs
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import HeldBudget
from promptpotter.infrastructure.store.io import open_append
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.root import Root, SendPacings
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.identity import IdentityContext

# The module a detached run's process runs (`runner/entry.py::run_job`): a name, never an import,
# since the run sits above its launch.
RUN_PROCESS = "promptpotter.application.runner.entry"


class JobSpec(LaunchedAs):
    """Admitted, held and its cycle on disk: the run its process opens (`run_job`) at once, as
    who admitted it."""

    identity: IdentityContext
    hop: CycleHop
    mode: RunMode
    budget: HeldBudget


def launched_as(stores: Stores, jobs_dir: Path, job_id: str) -> LaunchedAs:
    """*job_id* as *stores* would act it in a process of its own."""
    return LaunchedAs(
        job_id=job_id,
        jobs_dir=jobs_dir,
        projects_root=stores.projects_root,
        shared_root=stores.shared_root,
        install_datasets_root=stores.install_datasets_root,
        research_datasets_root=stores.research_datasets_root,
    )


def stores_of(spec: LaunchedAs, identity: IdentityContext) -> Stores:
    """The stores *spec*'s admitting process addressed, rebuilt in the job's own for *identity*:
    its door, so its sends pace under the install's caps as the server's do."""
    return build_stores(
        identity,
        root=Root(spec.shared_root.parent, SendPacings(settings.RATE_LIMITS)),
        projects_root=spec.projects_root,
        install_datasets_root=spec.install_datasets_root,
        research_datasets_root=spec.research_datasets_root,
    )


async def spawn_job(opening: Opening, spec: JobSpec) -> asyncio.Task[None]:
    """*spec* run in its own process, returning only once that process holds the job (`run_job`):
    a spawner gone before that, its producer lock with it, would leave a job a reconciling read
    releases under its child. Answers the task that ends when the process exits."""
    log_path = CycleLayout(opening.stores.campaigns.cycle_dir(spec.hop)).job_log
    loop = asyncio.get_running_loop()
    with open_append(log_path) as log:
        child = start(RUN_PROCESS, spec.model_dump_json().encode(), log)
    if not await _adoption(loop, child, spec.job_id):
        raise RuntimeError(
            f"job {spec.job_id}'s process exited before taking the job over (log {log_path})"
        )
    opening.hand_off()

    exited = asyncio.Event()

    def _await_exit() -> None:
        child.wait()
        # A loop closed first is a server gone: its shutdown cancelled the exit's task.
        with contextlib.suppress(RuntimeError):
            loop.call_soon_threadsafe(exited.set)

    # A daemon thread, never `to_thread(child.wait)`: an executor thread holds the server's exit until the run ends.
    threading.Thread(target=_await_exit, name=f"job-{spec.job_id}-exit", daemon=True).start()

    async def watch() -> None:
        await exited.wait()

    exited_task = asyncio.create_task(watch(), name=f"job-{spec.job_id}")
    return exited_task


def _adoption(
    loop: asyncio.AbstractEventLoop, child: subprocess.Popen[bytes], job_id: str
) -> asyncio.Future[bool]:
    """`spawning.py::adopted`, read on a daemon thread for the reason `_await_exit` is."""
    said: asyncio.Future[bool] = loop.create_future()

    def settle(adopted: bool) -> None:
        if not said.done():
            said.set_result(adopted)

    def read() -> None:
        took = adopted(child)
        with contextlib.suppress(RuntimeError):
            loop.call_soon_threadsafe(settle, took)

    threading.Thread(target=read, name=f"job-{job_id}-adopt", daemon=True).start()
    return said
