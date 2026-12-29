import asyncio
from collections.abc import AsyncIterator, Callable, Coroutine
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from promptpotter.application.jobs.interlock import deploy_lock, deploying
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import BOX_LOG_FILE, DELETED_DIR, PRODUCERS_DIR
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.job import Job
from promptpotter.domain.phases import StopReason
from promptpotter.infrastructure.docker_host import reap_dead_producers
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.producer_lock import producer_path, this_producer
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.io import (
    STAMP_FILE,
    Listening,
    await_free,
    cancelled_out,
    refuse_on_event_loop,
    rmtree_robust,
    stamp,
)
from promptpotter.infrastructure.store.layout import (
    campaigns_root_dir_for,
    in_inner_tree,
    inner_tree_owner,
    inner_trees,
)
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.errors import FileUnreadableError, NotFoundError, fault_said, graceful
from promptpotter.shared.identity import default_identity

# The sweep's steps, each returning its faults to `recorded`, any process's.
SWEEP_STEP, ORPHANS_STEP, DELETED_STEP, DEATHS_STEP, WARM_STEP = "sweep", "orphans", "deleted", "deaths", "warm"


def reclaim_orphan_inner_trees(root: Root) -> list[str]:
    """Each account's part of an inner tree whose owner cycle is gone, the owner read off the tree's name; one it
    cannot delete is a fault it returns. A name that spells no owner is not provably an orphan, so KEPT. A part whose
    account does not stand is kept and returned as a fault: `accounts.py::claim_default` leaves the terminal's, which
    are the host's own runs."""
    undeleted: list[str] = []
    for tree, owner in inner_trees(root.projects_root):
        if owner is None:
            continue
        for workspace in sorted(tree.glob("*/")):
            if not (root.projects_root / workspace.name).is_dir():
                undeleted.append(
                    f"{workspace} holds inner runs and no account {workspace.name!r} stands: kept until deleted by hand"
                )
                continue
            account = build_stores(default_identity(workspace.name), root=root).campaigns
            holder = account.in_inner_tree(owner[:-1]) if len(owner) > 1 else account
            if holder.load(owner[-1]) is not None:
                continue
            try:
                account.delete_inner_tree(owner)
            except OSError as refusal:
                undeleted.append(fault_said(refusal)[0])
    return undeleted


def _campaigns_of(job: Job, root: Root) -> CampaignStore:
    """The store *job*'s hop names a cycle in: its account's, or the inner tree its workspace is the account's part of."""
    workspace = job.runs_under(root.home)
    account = build_stores(default_identity(workspace.name), root=root).campaigns
    if not in_inner_tree(workspace):
        return account
    if (owner := inner_tree_owner(workspace.parent)) is None:
        raise NotFoundError(f"{workspace.parent} names no cycle that owns it")
    return account.in_inner_tree(owner)


def _end_orphans(root: Root) -> list[str]:
    """Ends each job a dead producer left, its cycle first where the run is still owed (`ProducerState.SILENT`), so a
    comparison's exit code reads that stop. One whose cycle cannot be read is a fault it returns and stays the next
    sweep's; the rest are ended all the same."""
    unread, jobs = list[str](), JobRegistry.attach(root.jobs_dir)
    for job_id in jobs.orphans():
        # Asked again under the gate a launch claims its cycle under: an adoption since moved it to a live producer.
        with jobs.admission_gate():
            if (job := jobs.orphans().get(job_id)) is None:
                continue
            try:
                if job.hop is not None and (campaigns := _campaigns_of(job, root)).holder(job.hop) is None:
                    campaigns.declare_ended(job.hop, StopReason.PRODUCER_VANISHED)
            except FileUnreadableError as refusal:
                unread.append(fault_said(refusal)[0])
                continue
            except NotFoundError:
                pass  # Deleted since: only its job is left to end.
            jobs.end_orphan(job)
    return unread


def recorded(root: Root, step: str, run: Callable[[], list[str]]) -> None:
    """The one recorder of a step's pass, whoever runs it: the faults *run* returns, or the one it
    raises, which ends neither the loop nor a launch. A clean pass clears what an earlier left; one the box log cannot
    take is said in the process's log alone."""
    try:
        faults = run()
    except Exception as fault:  # noqa: BLE001
        faults = [fault_said(fault)[0]]
    with graceful(f"the {step} pass could not be filed, its faults: {faults}"):
        JobRegistry.attach(root.jobs_dir).record_pass(step, faults)


def tenants(root: Root) -> list[Path]:
    """Each account directory of *root* that holds campaigns."""
    return [
        tenant
        for tenant in sorted(root.projects_root.iterdir() if root.projects_root.is_dir() else ())
        if campaigns_root_dir_for(WorkspaceDir(tenant)).is_dir()
    ]


def sweep_deleted(root: Root) -> None:
    """The files of each deleted account (`user_store.py::remove_account`), by its deletion once it holds no lock and by
    every sweep: the directory they were moved into stays, since another deletion may be moving one in."""

    def deleted() -> list[str]:
        undeleted: list[str] = []
        for left in sorted((root.projects_root / DELETED_DIR).glob("*/")):
            try:
                rmtree_robust(left)
            except OSError as refusal:
                undeleted.append(fault_said(refusal)[0])
        return undeleted

    recorded(root, DELETED_STEP, deleted)


def sweep(root: Root) -> None:
    """Every launch's, and the server's tick: every reclaim of what a dead producer or a deletion left, which no read
    stamps, deletes or waits on. Its runs' ends first, then its containers and its lock. What a pass could not do stands
    in `machine-status` until one does. Called on an event loop it raises: that is its door's fault, never a leftover."""
    refuse_on_event_loop("the sweep")

    def ended() -> list[str]:
        for tenant in tenants(root):
            build_stores(default_identity(tenant.name), root=root).drafts.sweep()
        unread, jobs = _end_orphans(root), JobRegistry.attach(root.jobs_dir)
        jobs.expire_waits()
        # A slot a dead producer held, or a landing reopened, is the queue's head's.
        jobs.promote()
        return unread

    def orphans() -> list[str]:
        undeleted = reclaim_orphan_inner_trees(root)
        # Off every loop: each door offloads the sweep.
        asyncio.run(
            reap_dead_producers(
                root.jobs_dir / PRODUCERS_DIR,
                overlays=(c.compose_overlay for c in CONNECTORS.table.values() if c.compose_overlay),
            )
        )
        return undeleted

    recorded(root, SWEEP_STEP, ended)
    recorded(root, ORPHANS_STEP, orphans)
    sweep_deleted(root)


async def sweep_deaths(root: Root) -> None:
    """Each hold whose end the kernel alone tells, turned into a write. At the death of a producer holding a job, the
    whole `sweep`: it ends the cycle before the job, and a comparison's exit code reads that stop. Each producer is
    waited out once, an adopter too (its box line names it), so a job its sweep leaves standing (a line nobody can read)
    is the next sweep's. At a deploy's end, the jobs subject's stamp and the queue's head. A fault stands in
    `machine-status` as the step's and ends only the wait it befell, asked again at the next write; a refused listen
    ends its watch."""
    jobs, faults, waited = root.jobs_dir, set[str](), {""}

    async def filed(wait: Coroutine[Any, Any, None]) -> None:
        try:
            await wait
        except Exception as fault:  # noqa: BLE001
            # Every fault of the span, each once: one filed again appends nothing, so a standing one wakes no watch.
            faults.add(fault_said(fault)[0])
            said = sorted(faults)
            await asyncio.to_thread(recorded, root, DEATHS_STEP, lambda: said)

    async def watch(act: Callable[[], Coroutine[Any, Any, None]], *subjects: Path) -> None:
        with Listening() as wait:
            while True:
                wait.listen(*subjects)
                await filed(act())
                await wait.rung()

    async def holding() -> set[str]:
        box = await asyncio.to_thread(read_box, jobs)
        # One in line waits for any process; one being planned is its promoter's until its own takes it.
        return {job.producer_id for job in box.jobs.values() if not (job.released or job.in_line)}

    async def outlive(producer_id: str) -> None:
        try:
            await await_free(producer_path(jobs, producer_id))
            if producer_id in await holding():
                await asyncio.to_thread(sweep, root)
        except Exception:
            waited.discard(producer_id)
            raise

    async def producers() -> None:
        waited.add(await asyncio.to_thread(this_producer, jobs))
        for producer_id in await holding() - waited:
            waited.add(producer_id)
            waits.create_task(filed(outlive(producer_id)))

    async def deploy() -> None:
        if await asyncio.to_thread(deploying, jobs):
            await await_free(deploy_lock(jobs))
            await asyncio.to_thread(stamp, jobs)
            await asyncio.to_thread(JobRegistry.attach(jobs).promote)

    await asyncio.to_thread(recorded, root, DEATHS_STEP, list)
    async with asyncio.TaskGroup() as waits:
        waits.create_task(filed(watch(producers, jobs / BOX_LOG_FILE)))
        waits.create_task(filed(watch(deploy, jobs / STAMP_FILE)))


@asynccontextmanager
async def deaths_swept(root: Root) -> AsyncIterator[None]:
    """`sweep_deaths` for the block's span: a job whose producer dies in it ends at that death, never a clock's tick."""
    deaths = asyncio.create_task(sweep_deaths(root))
    try:
        yield
    finally:
        if (fault := await cancelled_out(deaths)) is not None:
            raise fault
