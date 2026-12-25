"""The server's own tick: the prices, the boot warm, then the reclaim (`jobs/reaper.py::sweep`) each interval."""

import asyncio
import functools
from collections.abc import Callable
from pathlib import Path

from promptpotter.application.caller import Caller
from promptpotter.application.jobs.reaper import recorded, sweep, tenants
from promptpotter.application.read_params import HierarchyParams
from promptpotter.application.release_notice import refresh_release
from promptpotter.infrastructure.llm.pricing import refresh_rates, refresh_route_answers
from promptpotter.infrastructure.store.read_model import file_checkpoints
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.errors import fault_said
from promptpotter.shared.identity import default_identity

# Scheduling only: what counts as dead has no clock in it.
SWEEP_EVERY_S = 900.0

WARM_STEP = "warm"
ROUTE_ANSWERS_STEP, RATES_STEP, RELEASE_STEP = "route-answers", "rates", "release"
# Each price run reads the home it is handed (`periodic_sweep` binds it).
_PRICES: tuple[tuple[str, Callable[[Path], list[str]]], ...] = (
    (RATES_STEP, lambda home: [f] if (f := refresh_rates(home).unfetched()) else []),
    (ROUTE_ANSWERS_STEP, refresh_route_answers),
)


def warm(root: Root) -> list[str]:
    """The listing the webapp opens on and what a start surveys, answered once per account, then every checkpoint this
    process holds filed: what a code move voided is refolded here, off the first reader, who meanwhile joins the fold in
    flight.
    An account it cannot read is a fault it returns, as `reaper.py::_reap` does."""
    faults: list[str] = []
    for tenant in tenants(root):
        try:
            stores = build_stores(default_identity(tenant.name), root=root)
            HierarchyParams(depth=1, lifecycle="all").answer(Caller(stores))
            stores.campaigns.fold_surveyed()
        except Exception as fault:  # noqa: BLE001
            faults.append(fault_said(fault)[0])
    file_checkpoints()
    return faults


async def periodic_sweep(root: Root, *, interval_s: float = SWEEP_EVERY_S) -> None:
    """The reclaim, then the prices: the home's rates, so an API that launches nothing prices off a
    list at most a day old, the route answers, whose one refresher this loop is, and the release
    check `/me` reads. At boot the prices, so a restart serves no day-old one, then the warm, so the
    first listing waits on no refold; the reclaim waits a tick: a dead producer that left a job is swept at its
    death (`reaper.py::deaths_swept`), and every read derives what else it left, so no first page waits on it."""
    prices = [
        *(functools.partial(recorded, root, name, functools.partial(run, root.home)) for name, run in _PRICES),
        functools.partial(recorded, root, RELEASE_STEP, refresh_release),
    ]
    steps = [*prices, functools.partial(recorded, root, WARM_STEP, functools.partial(warm, root))]
    while True:
        for step in steps:
            await asyncio.to_thread(step)
        await asyncio.sleep(interval_s)
        steps = [functools.partial(sweep, root), *prices]
