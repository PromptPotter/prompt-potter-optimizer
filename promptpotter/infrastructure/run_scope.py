"""The run's scope: ONE frozen value on ONE ``ContextVar``, bound where a run opens
(`runner/entry.py::run_optimization`) and where a verb outside one opens its own; a reader takes a
field, never a variable of its own. A field holds what a send or a record reads and no argument
reaches; a value its caller holds (a node's `NodeContext.round_num`) rides the caller. A handle is
typed by `domain/run_handles.py`, so nothing this module types imports it back."""

from __future__ import annotations

import contextvars
import enum
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Literal

from promptpotter.domain.campaign import DeterminismClamp
from promptpotter.domain.run_handles import (
    AccountHandle,
    LedgerHandle,
    MemoryHandle,
    SendBudgetHandle,
    SpendHandle,
)
from promptpotter.domain.spend import TokenUsageKind
from promptpotter.shared.measurement_context import MeasuredPass


class Unbound(enum.Enum):
    """Nobody bound the field, which a bound ``None`` is not."""

    UNBOUND = "unbound"


UNBOUND: Literal[Unbound.UNBOUND] = Unbound.UNBOUND


@dataclass(frozen=True)
class InstrumentMode:
    """An L4 inner cell's: ``root_round`` is its root's round, ``kind`` what the spawner files the
    cell's sends as (its connector's cell, as the spawning pass files it), which the cell's job hold
    and its sends' `RootFiling` name, and ``enclosing`` the spawner's book; the cell's own ledger
    files each call as itself (L4 is one level deep, `docs/concepts/l4.md` § Depth)."""

    root_round: int | None
    kind: TokenUsageKind
    enclosing: SpendHandle


@dataclass(frozen=True)
class RunScope:
    # The ledger `ledger.py::append_record` lands on, lent to it on its own cycle; a bound ``None``
    # is the declared mute of a probe render, every cycle's.
    ledger: LedgerHandle | None | Literal[Unbound.UNBOUND] = UNBOUND
    # The round a record is measured in: a run binds 0 for its whole span, each round its own inside it.
    round: int | None = None
    # The bucket a send's bill lands in, where a bench pass files it apart from the search's.
    filed_as: TokenUsageKind | None = None
    # The campaign whose cycles' ledgers name the cells (`ReplayFeed.cell_key`) and calls
    # (`call:{reuse key}`) it priced: a re-read of one prices nothing, per CAMPAIGN.
    priced: Path | None = None
    determinism: DeterminismClamp | None = None
    # What the archive remembers for the run; ``None`` is a scope nobody named, which a reader refuses.
    memory: MemoryHandle | None = None
    # The sender: whose keys, coupon, charges, rate share and grader cache a send draws; its book.
    account: AccountHandle | None = None
    book: SpendHandle | None = None
    # The run's pause flag, polled by every wait a send can sit in.
    abort_check: Callable[[], bool] | None = None
    # Per unit of work (a cell, an optimizer call, a grading): its resends, its stall and its hold.
    send_budget: SendBudgetHandle | None = None
    stall_sink: Callable[[float], None] | None = None
    # The open cell's hold on the account, which its sends draw on.
    reservation: str | None = None
    # An L4 inner cell's mode, laid at the cell's entry inside its own task and never undone
    # there, so it covers FINALIZE: a late bill names its root's round too.
    instrument: InstrumentMode | None = None
    # The scoring pass a walk's cells measure, laid at its INGRESS (`scope_context`), or a
    # re-entering asker inherits it stale; ``None`` is an origin pass.
    measured: MeasuredPass | None = None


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
        raise TypeError(
            f"the run scope holds a {type(handle).__name__} where a {kind.__name__} is read"
        )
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
