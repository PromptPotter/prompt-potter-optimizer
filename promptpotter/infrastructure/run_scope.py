"""The run's scope: ONE frozen value on ONE ``ContextVar``, bound where a run opens
(`runner/entry.py::launch_scope`) and where a verb outside one opens its own; a reader takes a
field, never a variable of its own. A run's process handles ride it, never its session. A field holds what a send or a record reads and no argument
reaches; a value its caller holds (a node's `NodeContext.round_num`) rides the caller. A handle is
typed by `domain/run_handles.py`, so nothing this module types imports it back."""

import contextvars
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType
from typing import Any

from promptpotter.domain.paired_reading import MeasuredPass
from promptpotter.domain.run_handles import (
    AccountHandle,
    CellLineHandle,
    FlightHandle,
    LaunchClock,
    LedgerHandle,
    MemoryHandle,
    PauseHandle,
    PressWait,
    SendBudgetHandle,
    Spawner,
    SpendHandle,
)
from promptpotter.domain.spend import TokenUsageKind


@dataclass(frozen=True)
class RunScope:
    # The ledger `ledger.py::append_record` lands on, lent to it on its own cycle; ``None`` is one
    # nobody bound.
    ledger: LedgerHandle | None = None
    # The round a record is measured in: a run binds 0 for its whole span, each round its own inside it.
    round: int | None = None
    # The bucket a send's bill lands in, where a bench pass files it apart from the search's.
    filed_as: TokenUsageKind | None = None
    # The campaign whose cycles' ledgers name the cells (`ReplayFeed.cell_key`) and calls
    # (`call:{reuse key}`) it priced: a re-read of one prices nothing, per CAMPAIGN.
    priced: Path | None = None
    # What the archive remembers for the run; ``None`` is a scope nobody named, which a reader refuses.
    memory: MemoryHandle | None = None
    # The sender: whose keys, coupon, charges, rate share and grader cache a send draws; its book.
    account: AccountHandle | None = None
    # Which of its keys pays which call (`CampaignConfig.keys`), read with it at each send.
    keys: Mapping[str, str] = MappingProxyType({})
    book: SpendHandle | None = None
    # The run's pause, read by every wait a send can sit in, and rung by the log it is filed on.
    pause: PauseHandle | None = None
    # Per unit of work (a cell, an optimizer call, a grading): its resends, its stall and its hold.
    send_budget: SendBudgetHandle | None = None
    # The open cell's hold on the account, which its sends draw on.
    reservation: str | None = None
    # The scoring pass a walk's cells measure, laid at its INGRESS (`scope_context`), or a
    # re-entering asker inherits it stale; ``None`` outside a pass, or in one that names no arm
    # (`search_point_scorer.py`, which sends nothing).
    measured: MeasuredPass | None = None
    # The call its sends and replays bill (`TokenUsageRecord.call_id`): an optimizer call's or a cell's.
    call_id: str | None = None
    # The launch's instant, laid where its scope opens (`entry.py::launch_scope`); a fork keeps it.
    launch_clock: LaunchClock | None = None
    # An L4 inner run's spawner, bound by its seat's task: its book arms nested in the spawner's.
    spawner: Spawner | None = None
    # Where a press plans what it asks, its one wait for its backends; a job's own plan keeps their patience.
    press: PressWait | None = None
    # The run's flight gauge, bound where its book arms; a pass outside a run has none.
    flight: FlightHandle | None = None
    # The inner campaign an in-process cell runs, laid by its seat's door once resolved; its beat
    # names that campaign's live cycle.
    cell_line: CellLineHandle | None = None


_EMPTY = RunScope()
_SCOPE: contextvars.ContextVar[RunScope] = contextvars.ContextVar("run_scope")


def run_scope() -> RunScope:
    return _SCOPE.get(_EMPTY)


def bound_account(what: str) -> AccountHandle:
    if (account := run_scope().account) is None:
        raise RuntimeError(
            f"{what}: no account is bound, so no wallet would draw this send. Every entry that "
            "sends lays its `RunScope.account` where it lays its spend book."
        )
    return account


def held[H](handle: object, kind: type[H]) -> H:
    """*handle*, a field's, as the class its own module binds there: another is a misbinding."""
    if not isinstance(handle, kind):
        raise TypeError(f"the run scope holds a {type(handle).__name__} where a {kind.__name__} is read")
    return handle


@contextmanager
def scoped(**fields: Any) -> Iterator[RunScope]:
    """*fields*, `RunScope`'s, laid over the scope standing for the block alone: its token resets
    it on every exit."""
    scope = replace(run_scope(), **fields)
    token = _SCOPE.set(scope)
    try:
        yield scope
    finally:
        _SCOPE.reset(token)


def rescope(**fields: Any) -> None:
    """*fields* laid over the scope standing for the rest of its binding, whose token resets this
    too: a fork's ledger. Refused where no binding stands to bound it."""
    if (scope := _SCOPE.get(None)) is None:
        raise RuntimeError(
            f"rescoping {sorted(fields)} outside every run scope: nothing would reset it, so it "
            "would outlive its run in this task"
        )
    _SCOPE.set(replace(scope, **fields))


def scope_context(**fields: Any) -> contextvars.Context:
    """A copy of this context with *fields* laid over its scope, for a task to run in: one loop
    launches every walk's cells, so a block's binding would cover them all."""
    context = contextvars.copy_context()
    context.run(_SCOPE.set, replace(run_scope(), **fields))
    return context
