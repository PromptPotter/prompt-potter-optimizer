from collections.abc import Iterable, Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path

from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import jobs_dir
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.job import CampaignLaunch, Job
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.data_root import LIVE_LOCKS, classify, run_owner
from promptpotter.infrastructure.store.draft_store import DraftStore
from promptpotter.infrastructure.store.file_kinds import Fate, Kind
from promptpotter.infrastructure.store.io import (
    iter_files,
    probe_lock,
    prune_empty_dirs,
    remove_bare_dir,
    unlink_robust,
)
from promptpotter.infrastructure.store.layout import (
    campaign_root_dir_for,
    campaigns_root_dir_for,
    draft_claim_path,
    draft_dir_for,
    draft_dirs,
    drafts_root_dir_for,
    in_inner_tree,
    inner_parts,
    tenant_workspace,
)
from promptpotter.shared.errors import ConflictError


@dataclass(frozen=True, slots=True)
class Drop:
    path: Path
    size: int
    # ``None``: no row names the file.
    kind: Kind | None
    # Run data: a row files it so, or it lies in a campaign or a draft (`run_owner`), which goes whole, its stamp and a
    # file an older release named with it: a stamp left behind reads as a torn mint, refunded. One no row names
    # elsewhere may be a survivor at a path a pending step moves, so a landing's reset keeps it for the plan.
    runs: bool


@dataclass(frozen=True, slots=True)
class ResetPlan:
    projects_root: Path
    roots: tuple[Path, ...]
    # Whose draft claims the reset takes before anything goes.
    workspaces: tuple[WorkspaceDir, ...]
    drops: tuple[Drop, ...]
    kept: int
    # Why the reset may not go now; asked again under the claims, since a run may start after the plan.
    refusal: str | None


def _drop(path: Path, size: int, data_root: Path) -> Drop | None:
    found = classify(rel := path.relative_to(data_root))
    runs = run_owner(rel) is not None or (found is not None and found.kind.fate is Fate.RUN)
    if found is None or runs:
        return Drop(path, size, None if found is None else found.kind, runs=runs)
    return None


def live_jobs(registry: JobRegistry) -> tuple[Job, ...]:
    """Every job whose run may yet write: each that holds spend, and each queued on its claim."""
    return (*registry.list_holding_spend(), *registry.list_queued())


def _reaches(job: Job, home: Path, root: Path) -> bool:
    """What a live job's run may write under *root*, its workspace read under *home*: its workspace's own files (the
    account's log, its ledger) and its campaign, its draft too; a mint in flight names no campaign yet, so all of its
    workspace."""
    workspace = job.runs_under(home)
    if not root.is_relative_to(workspace):
        return workspace.is_relative_to(root)
    if job.hop is None or workspace.is_relative_to(root):
        return True
    owned = [campaign_root_dir_for(workspace, job.hop.campaign_id)]
    if isinstance(job.holder, CampaignLaunch) and job.holder.draft_id is not None:
        owned.append(draft_dir_for(workspace, job.holder.draft_id))
    if any(root.is_relative_to(one) or one.is_relative_to(root) for one in owned):
        return True
    others = (campaigns_root_dir_for(workspace), drafts_root_dir_for(workspace))
    return not any(root.is_relative_to(one) for one in others)


def holder_in_reach(jobs: Iterable[Job], home: Path, roots: Iterable[Path], locks: Iterable[Path]) -> str | None:
    """THE guard of the wipes that read no ledger (a reset's drops, a landing's run wipe), asked at the plan and again
    at the act under the admission gate: who holds one of *locks* (`data_root.py::LIVE_LOCKS`, a process's token), or a
    live job of the box at *home* whose run reaches a root (`_reaches`)."""
    for lock in locks:
        if producer_lock.held(lock):
            return f"the live writer holding {lock}"
    home, resolved = home.resolve(), [root.resolve() for root in roots]
    for job in jobs:
        if any(_reaches(job, home, root) for root in resolved):
            return f"{job.what} ({job.job_id})"
    return None


def _live(home: Path, roots: tuple[Path, ...], drops: tuple[Drop, ...], registry: JobRegistry) -> str | None:
    # A process serving this home with no job in flight still writes any tenant's tree.
    locks = [drop.path for drop in drops if drop.kind in LIVE_LOCKS]
    locks += producer_lock.other_producers(registry.jobs_dir)
    held = holder_in_reach(live_jobs(registry), home, roots, locks)
    return None if held is None else f"{held} is live in reach — pause or stop it first"


def _claimed(workspaces: tuple[WorkspaceDir, ...]) -> str | None:
    for workspace in workspaces:
        for draft in draft_dirs(workspace):
            with probe_lock(draft_claim_path(workspace, draft.name)) as held:
                if held:
                    return f"draft {draft.name} is held by a Start or a command on it"
    return None


def plan_reset(projects_root: Path, *, tenant_id: str | None) -> ResetPlan:
    """A named tenant is the caller's resolved identity, never a literal `default`: the first web sign-in renames it."""
    data_root = projects_root.parent
    if tenant_id is None:
        roots: tuple[Path, ...] = (data_root,)
        workspaces = tuple(
            WorkspaceDir(p) for p in (sorted(projects_root.iterdir()) if projects_root.is_dir() else ()) if p.is_dir()
        )
    else:
        workspace = tenant_workspace(projects_root, tenant_id)
        roots = (workspace, *(part for part, _ in inner_parts(projects_root, tenant_id)))
        workspaces = (workspace,)
    drops: list[Drop] = []
    kept = 0
    for root in roots:
        for path, st in iter_files(root):
            if (drop := _drop(path, st.st_size, data_root)) is None:
                kept += 1
            else:
                drops.append(drop)
    held = tuple(sorted(drops, key=lambda d: d.path))
    registry = JobRegistry.attach(jobs_dir(projects_root))
    live = _claimed(workspaces) or _live(data_root, roots, held, registry)
    return ResetPlan(projects_root, roots, workspaces, held, kept, live)


@contextmanager
def resetting(plan: ResetPlan, registry: JobRegistry) -> Iterator[None]:
    """The plan's drops go as the block ends, once every draft's claim is held and, under
    *registry*'s admission gate, no run is live in reach; a refusal or a raise inside the block drops
    nothing."""
    if plan.refusal is not None:
        raise ConflictError(f"refusing to reset: {plan.refusal}")
    with ExitStack() as held:
        claims: set[Path] = set()
        for workspace in plan.workspaces:
            for draft in draft_dirs(workspace):
                held.enter_context(DraftStore(workspace).hold(draft.name))
                claims.add(draft_claim_path(workspace, draft.name))
        # After the claims, as a Start takes them: its draft's claim, then the gate.
        held.enter_context(registry.admission_gate())
        if (live := _live(plan.projects_root.parent, plan.roots, plan.drops, registry)) is not None:
            raise ConflictError(f"refusing to reset: {live}")
        yield
        for drop in plan.drops:
            # A held claim goes as its hold retires: Windows refuses to delete a file held open.
            if drop.path not in claims:
                unlink_robust(drop.path)
    for root in plan.roots:
        prune_empty_dirs(root)
        # An inner tree's part goes whole, its tree once no account's part is left; a tenant's own directory stays.
        if in_inner_tree(root):
            remove_bare_dir(root)
            remove_bare_dir(root.parent)


def apply_reset(plan: ResetPlan) -> None:
    """Reads no ledger: a reset follows a reshape this build cannot read."""
    with resetting(plan, JobRegistry.attach(jobs_dir(plan.projects_root))):
        return
