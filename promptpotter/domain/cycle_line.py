"""A line: a fold read over the ledgers a scope NAMES, its composition stated once.

Pure: a scope is a name the store resolves to ledger spans (`read_model.py::read_line`), and a span
reaches a line's composition as its cycle's name, so every fold of a cycle reads in `domain`."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from operator import methodcaller
from typing import Any, NamedTuple, Protocol, cast

from promptpotter.domain.strict_model import StrictModel

RecordClasses = tuple[type[StrictModel], ...]


class LedgerFold[R: StrictModel, V](Protocol):
    """`feed` takes a line VALIDATED as one of `records`; `value` is a snapshot."""

    @property
    def records(self) -> RecordClasses: ...

    def feed(self, record: R) -> None: ...

    def value(self) -> V: ...


class _Last:
    def __init__(self, records: RecordClasses) -> None:
        self.records = records
        self._found: StrictModel | None = None

    def feed(self, record: StrictModel) -> None:
        self._found = record

    def value(self) -> StrictModel | None:
        return self._found


@dataclass(frozen=True)
class LastOf:
    """Makes the fold holding a ledger's last *record*: a value, so a fold snapshot pickles it by
    its record and the key it loads equals the one asked."""

    record: type[StrictModel]

    @property
    def records(self) -> RecordClasses:
        return (self.record,)

    def __call__(self) -> _Last:
        return _Last(self.records)


class _Each[R: StrictModel]:
    def __init__(self, records: RecordClasses) -> None:
        self.records = records
        self._each: list[R] = []

    def feed(self, record: R) -> None:
        self._each.append(record)

    def value(self) -> list[R]:
        return list(self._each)


@dataclass(frozen=True)
class EachOf[R: StrictModel]:
    """`LastOf`'s twin: makes the fold holding every *record* of a ledger, oldest first."""

    record: type[R]

    @property
    def records(self) -> RecordClasses:
        return (self.record,)

    def __call__(self) -> _Each[R]:
        return _Each(self.records)


@dataclass(frozen=True)
class LineScope:
    """Which ledgers answer for a subject, the earliest first, by name: a cycle directory's, or,
    where *of_campaign*, a campaign root's; *enclosing* follows each with its L4 inner cycles'."""

    name: str
    of_campaign: bool = False
    enclosing: bool = False


class NamedSpan(NamedTuple):
    """A span as a line's composition reads it: its cycle's name, and whether it is an L4 inner
    cycle's ledger read as the cycle whose run spawned it files its sends."""

    cycle_id: str
    enclosed: bool = False


@dataclass(frozen=True)
class Line[V, L]:
    """*fold* folds each span, *read* takes its value off the fold (its `value()`, unless a part of
    it is enough), *then* lays that onto what the spans before it held, from *start*."""

    fold: Callable[[], LedgerFold[Any, Any]]
    start: Callable[[], L]
    then: Callable[[L, V, NamedSpan], L]
    over: LineScope
    read: Callable[[Any], V] = methodcaller("value")


def last[R: StrictModel](record: type[R], over: LineScope) -> Line[R | None, R | None]:
    """The last *record* the spans hold, a later span's over an earlier one's."""
    return Line(
        cast("Callable[[], LedgerFold[Any, R | None]]", LastOf(record)),
        lambda: None,
        lambda held, own, _: held if own is None else own,
        over,
    )


def each_last[R: StrictModel](record: type[R], over: LineScope) -> Line[R | None, list[R | None]]:
    """Each span's own last *record*, ``None`` where it holds none, the earliest span's first."""
    return Line(
        cast("Callable[[], LedgerFold[Any, R | None]]", LastOf(record)),
        lambda: list[R | None](),
        lambda held, own, _: [*held, own],
        over,
    )


def line_concat[T](fold: Callable[[], LedgerFold[Any, list[T]]], over: LineScope) -> Line[list[T], list[T]]:
    """Every span's values, oldest first."""
    return Line(fold, lambda: list[T](), lambda held, own, _: [*held, *own], over)


def line_union[T](
    fold: Callable[[], LedgerFold[Any, frozenset[T]]], over: LineScope
) -> Line[frozenset[T], frozenset[T]]:
    return Line(fold, lambda: frozenset[T](), lambda held, own, _: held | own if held else own, over)


def enclosing(scope: LineScope) -> LineScope:
    """*scope*'s ledgers, each followed by its L4 inner cycles': an outer's spend is a fold of
    what its inner runs filed, once each, on their own ledgers."""
    return replace(scope, enclosing=True)


# A cycle's own ledger: what a fork never inherits.
CYCLE = LineScope("cycle")
# A cycle's chain: a fork reads its parent's ledger to its cut.
CHAIN = LineScope("chain")
# A cycle's chain since a person last cut it: what one ask ran, the forks its run cut itself included.
ASKED_CHAIN = LineScope("asked_chain")
# Every cycle ledger of a campaign, each read whole, so each cycle's own appends count once.
CAMPAIGN = LineScope("campaign", of_campaign=True)
# Each cycle's whole chain, widest per ledger: a cycle lifted from another tree remembers its prefix.
CAMPAIGN_WALKS = LineScope("campaign_walks", of_campaign=True)
# Each ledger of the line from a cycle, read whole: what a superseded cycle did past its cut is the line's too.
SUPERSEDE_LINE = LineScope("supersede_line")
# A cycle's own record, as the lineage tree reads it: a sibling fork's lifted rounds are its
# parent's, so it reads its own ledger; a cycle cut from ANOTHER tree reads its chain.
OWN_RECORD = LineScope("own_record")
