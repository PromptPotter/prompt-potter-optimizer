import asyncio
import contextlib
import functools
from collections.abc import Callable

from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.release_notice import refresh_release
from promptpotter.config.paths import PRODUCERS_DIR
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.phases import StopReason
from promptpotter.infrastructure.docker_host import reap_dead_producers
from promptpotter.infrastructure.llm.pricing import refresh_rates, refresh_route_answers
from promptpotter.infrastructure.store.io import refuse_on_event_loop
from promptpotter.infrastructure.store.layout import campaigns_root_dir_for, inner_trees
from promptpotter.infrastructure.store.read_model import file_checkpoints
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.shared.errors import FileUnreadableError, NotFoundError, fault_said
from promptpotter.shared.identity import default_identity

# Scheduling only: what counts as dead has no clock in it.
SWEEP_EVERY_S = 900.0

# The periodic steps, each returning its faults to `_recorded`, any process's.
SWEEP_STEP, ORPHANS_STEP, CHECKPOINTS_STEP = "sweep", "orphans", "checkpoints"
ROUTE_ANSWERS_STEP, RATES_STEP, RELEASE_STEP = "route-answers", "rates", "release"
_PRICES = (
    (RATES_STEP, lambda: [f] if (f := refresh_rates().unfetched()) else []),
    (ROUTE_ANSWERS_STEP, refresh_route_answers),
    (RELEASE_STEP, refresh_release),
)


def reclaim_orphan_inner_trees(root: Root) -> list[str]:
    """Each account's part of an inner tree whose owner cycle is gone, the owner read off the tree's name; one it
    cannot delete is a fault it returns. A name that spells no owner is not provably an orphan, so KEPT."""
    undeleted: list[str] = []
    for tree, owner in inner_trees(root.projects_root):
        if owner is None:
            continue
        for workspace in sorted(tree.iterdir()):
            if not workspace.is_dir():
                continue
            account = build_stores(default_identity(workspace.name), root=root).campaigns
            holder = account.in_inner_tree(owner[:-1]) if len(owner) > 1 else account
            if holder.load(owner[-1], moment=None) is not None:
                continue
            try:
                account.delete_inner_tree(owner)
            except OSError as refusal:
                undeleted.append(fault_said(refusal)[0])
    return undeleted


def _reap(stores: Stores) -> list[str]:
    """Each cycle of *stores*, then each inner tree one of its cycles owns: none nests by path. A
    cycle it cannot read is a fault it returns, and the rest are reaped all the same."""
    unread: list[str] = []
    gate = JobRegistry.attach(stores.jobs_dir).admission_gate
    for campaign_id in stores.campaigns.list_campaign_ids():
        for hop in stores.campaigns.campaign_cycle_hops(campaign_id):
            try:
                # A cycle whose producer went with its run owed (`ProducerState.SILENT`) ends at its run boundary,
                # asked under the gate a launch claims its cycle under, so none is claimed between.
                with gate():
                    if stores.campaigns.holder(hop) is None:
                        stores.campaigns.declare_ended(hop, StopReason.PRODUCER_VANISHED)
            except FileUnreadableError as refusal:
                unread.append(fault_said(refusal)[0])
            except NotFoundError:
                continue
            # A cycle deleted since owns no tree: it went with it.
            with contextlib.suppress(NotFoundError):
                unread += _reap(inner_tree(stores, (hop,)))
    return unread


def _recorded(root: Root, step: str, run: Callable[[], list[str]]) -> None:
    """The one recorder of a step's pass, whoever runs it: the faults *run* returns, or the one it
    raises, which ends neither the loop nor a launch. A clean pass clears what an earlier left."""
    try:
        faults = run()
    except Exception as fault:  # noqa: BLE001
        faults = [fault_said(fault)[0]]
    JobRegistry.attach(root.jobs_dir).record_pass(step, faults)


def sweep_dead_cycles(root: Root) -> None:
    """Every launch's, and the server's tick: each cycle it could not read stands in `machine-status` until a pass reads
    it. Called on an event loop it raises: that is its door's fault, never a dead producer's leftover."""
    refuse_on_event_loop("the sweep")
    _recorded(
        root,
        SWEEP_STEP,
        lambda: [
            fault
            for tenant in sorted(root.projects_root.iterdir() if root.projects_root.is_dir() else ())
            if campaigns_root_dir_for(WorkspaceDir(tenant)).is_dir()
            for fault in _reap(build_stores(default_identity(tenant.name), root=root))
        ],
    )


def sweep(root: Root) -> None:
    """Every reclaim of what a dead producer left: no read stamps or deletes any of it, nor waits
    on it. Its runs' ends first (`JobRegistry.reap_orphans`), then its containers and its lock."""

    def orphans() -> list[str]:
        undeleted = reclaim_orphan_inner_trees(root)
        JobRegistry.attach(root.jobs_dir).reap_orphans()
        # Off every loop: each door offloads the sweep.
        asyncio.run(
            reap_dead_producers(
                root.jobs_dir / PRODUCERS_DIR,
                overlays=(c.compose_overlay for c in CONNECTORS.table.values() if c.compose_overlay),
            )
        )
        return undeleted

    def checkpoints() -> list[str]:
        file_checkpoints()  # no read files one: what this process read of a file nobody appends to is filed here
        return []

    sweep_dead_cycles(root)
    _recorded(root, ORPHANS_STEP, orphans)
    _recorded(root, CHECKPOINTS_STEP, checkpoints)


async def periodic_sweep(root: Root, *, interval_s: float = SWEEP_EVERY_S) -> None:
    """The reclaim, then the prices: the home's rates, so an API that launches nothing prices off a
    list at most a day old, the route answers, whose one refresher this loop is, and the release
    check `/me` reads. At boot the prices alone, so a restart serves no day-old one; the reclaim waits
    a tick: every read derives what a dead producer left, so no first page waits on it."""
    steps = prices = [functools.partial(_recorded, root, name, run) for name, run in _PRICES]
    while True:
        for step in steps:
            await asyncio.to_thread(step)
        await asyncio.sleep(interval_s)
        steps = [functools.partial(sweep, root), *prices]
