"""The server's own tick: the prices, the boot warm, then the reclaim (`jobs/reaper.py::sweep`) each interval."""

import asyncio
import dataclasses
import functools
import time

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
_PRICES = (
    (RATES_STEP, lambda: [f] if (f := refresh_rates().unfetched()) else []),
    (ROUTE_ANSWERS_STEP, refresh_route_answers),
    (RELEASE_STEP, refresh_release),
)


@dataclasses.dataclass
class Warming:
    """The boot warm's progress, the one value `/health` reads (`health.py::_warm`)."""

    done: int = 0
    of: int | None = None  # None until the warm has counted its accounts
    seconds: float | None = None  # None until it has finished
    faults: list[str] = dataclasses.field(default_factory=list)


WARMING = Warming()


def warm(root: Root) -> list[str]:
    """The listing the webapp opens on, answered once per account, then every checkpoint this process holds filed:
    what a code move voided is refolded here, off the first reader, who meanwhile joins the fold in flight.
    An account it cannot read is a fault it returns, as `reaper.py::_reap` does."""
    started = time.monotonic()
    accounts = tenants(root)
    WARMING.done, WARMING.of, WARMING.seconds, WARMING.faults = 0, len(accounts), None, []
    for tenant in accounts:
        try:
            HierarchyParams(depth=1, lifecycle="all").answer(
                Caller(build_stores(default_identity(tenant.name), root=root))
            )
        except Exception as fault:  # noqa: BLE001
            WARMING.faults.append(fault_said(fault)[0])
        WARMING.done += 1
    file_checkpoints()
    WARMING.seconds = time.monotonic() - started
    return WARMING.faults


async def periodic_sweep(root: Root, *, interval_s: float = SWEEP_EVERY_S) -> None:
    """The reclaim, then the prices: the home's rates, so an API that launches nothing prices off a
    list at most a day old, the route answers, whose one refresher this loop is, and the release
    check `/me` reads. At boot the prices, so a restart serves no day-old one, then the warm, so the
    first listing waits on no refold; the reclaim waits a tick: every read derives what a dead producer left,
    so no first page waits on it."""
    prices = [functools.partial(recorded, root, name, run) for name, run in _PRICES]
    steps = [*prices, functools.partial(recorded, root, WARM_STEP, functools.partial(warm, root))]
    while True:
        for step in steps:
            await asyncio.to_thread(step)
        await asyncio.sleep(interval_s)
        steps = [functools.partial(sweep, root), *prices]
