import copy
import json
import os
import threading
from bisect import bisect_right
from collections import OrderedDict, deque
from collections.abc import Callable, Hashable, Iterable, Iterator, Sequence
from functools import partial
from io import BytesIO
from operator import methodcaller
from pathlib import Path
from typing import Any, ClassVar, NamedTuple, cast, overload

from pydantic import TypeAdapter

from promptpotter.config.paths import short_form
from promptpotter.domain.cycle_index import CycleIndex, LineOwners, line_owners, supersede_walk
from promptpotter.domain.cycle_line import (
    CAMPAIGN,
    CAMPAIGN_WALKS,
    CHAIN,
    CYCLE,
    LINE_WALKS,
    SUPERSEDE_LINE,
    EachOf,
    LastOf,
    LedgerFold,
    Line,
    LineScope,
    NamedSpan,
    RecordClasses,
    last,
)
from promptpotter.domain.cycle_state import CYCLE_FOLDS, GRADED_PASSES, CycleState, LedgerClock, LineSaid, index_of
from promptpotter.domain.money_fold import Claimants, Money, MoneyFold
from promptpotter.domain.pass_kinds import IndividualWalk, by_individual
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import CycleMintedRecord
from promptpotter.domain.records.money import Bill, ChargeLine, Hold, Refund
from promptpotter.domain.records.rounds import stale_file_warning
from promptpotter.domain.round import round_walks
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.scoring import WalkedCell
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.io import Appended, complete_lines, file_sig, open_bytes_robust
from promptpotter.infrastructure.store.kept_folds import WORTH_KEEPING_BYTES, Kept, Marks, lay, take
from promptpotter.infrastructure.store.layout import (
    CycleLayout,
    campaign_cycle_dirs,
    cycle_ledgers,
    inner_cycle_ledgers,
)
from promptpotter.infrastructure.store.lines import (
    LIVING,
    RECORD_TYPE,
    Feeder,
    LineTail,
    Log,
    Maker,
    fold_lines,
    line_refusal,
    read_fault,
    tail_at,
)
from promptpotter.shared.errors import NotFoundError, PotterError, fault_said
from promptpotter.shared.measurement_context import MeasurementRole


class LedgerSpan(NamedTuple):
    path: Path
    until: int | None = None
    # An L4 inner cycle's ledger, read as the cycle whose run spawned it files its sends.
    enclosed: bool = False

    @property
    def named(self) -> NamedSpan:
        return NamedSpan(CycleLayout.of_ledger(self.path).cycle_dir.name, self.enclosed)


# Every `CycleRecord` arm; a line no arm names refuses no fold.
_ARM_MODELS = {kind.encode(): arm for kind, arm in RECORDS.registered().items()}
PREFIXES_MAX = 16


def ledger_record[R](validate: Callable[[bytes], R], raw: bytes, *, ledger: Path, offset: int) -> R | None:
    """Every ledger reader's one policy: a line it cannot take refuses the read."""
    if not raw.strip():
        return None
    try:
        return validate(raw)
    except ValueError as exc:
        raise line_refusal(ledger, offset, read_fault(exc)) from exc


_MINT_KIND = CycleMintedRecord.model_fields["record_type"].default.encode()


def ledger_log(path: Path) -> Log[CycleRecord]:
    return Log(path, lambda record: json.dumps(filed_dump(record, fallback=str), ensure_ascii=False).encode())


def folded[F: LedgerFold[Any, Any]](
    ledger: Path, fold: Callable[[], F], *, start: F | None, until: int | None, since: int = 0
) -> F:
    """No index holds it, so nothing feeds it after: its caller alone owns what it folds on to. *start* is the
    caller's own, folded to line *since*: a fork's parent at its cut stands at line 0."""
    made = fold() if start is None else start
    feeder = Feeder(ledger, {fold: made})
    fold_lines(ledger, feeder, until, since)
    feeder.vouch(fold)
    return made


_ARMS = frozenset(_ARM_MODELS.values())
_HANDLER = "_handle_"


class Projection:
    """A `LedgerFold` that writes, fed after its index's folds: its `records` are the arms its `_handle_*(record: Arm)`
    methods annotate, and the arms of the fold it views (`takes`); it `derives` the file its fault leaves stale."""

    #: The ``Cut`` folded to, stamped by its feeder. ``-1`` = nothing folded yet.
    at_offset: int = -1
    #: What the cycle's fold said of that line, stamped beside it.
    told: LineSaid = LineSaid()
    records: ClassVar[RecordClasses] = ()
    takes: ClassVar[RecordClasses] = ()
    derives: ClassVar[str]
    _routes: ClassVar[dict[type[CycleRecord], Callable[[Any, Any], None]]] = {}

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        routes = dict(cls._routes)
        for name, handler in vars(cls).items():
            if not name.startswith(_HANDLER):
                continue
            arm = handler.__annotations__["record"]
            if arm not in _ARMS:
                raise RuntimeError(f"{cls.__name__}.{name} handles {arm}, no CycleRecord arm")
            routes[arm] = handler
        cls._routes = routes
        cls.records = tuple(dict.fromkeys((*routes, *cls.takes)))
        LedgerIndex.readers(cls)

    def feed(self, record: CycleRecord) -> None:
        handler = self._routes.get(type(record))
        if handler is not None:
            handler(self, record)

    def opened(self, said: Sequence[str], sink: Callable[[str], None] | None, parent: Projection | None) -> None:
        """A run opened on its ledger: what it runs on, where a person watches, and the *parent*'s a fork goes on from."""

    def drain(self) -> None:
        """Settle buffered state on teardown; a no-op where every event already flushes."""


class Projecting:
    """A drainer's hold on projections of one ledger: the last holder of a projection to close drains it."""

    def __init__(self, index: LedgerIndex) -> None:
        self._index, self._closed = index, False
        self.held: dict[type[Projection], Projection] = {}

    def add(self, projection: Projection) -> None:
        assert not self._closed, "a closed Projecting holds nothing more"
        self.held[type(projection)] = self._index._join(projection)

    def close(self, *, drain: bool = True) -> None:
        kinds, self._closed = () if self._closed else self.held, True
        for projection in [self._index._leave(kind) for kind in kinds]:
            if projection is not None and drain:
                self._index.shielded(projection, projection.drain)

    def __enter__(self) -> Projecting:
        return self

    def __exit__(self, raised: object, *_: object) -> None:
        # An error in flight leaves them undrained: a drain's own fault never replaces it.
        self.close(drain=raised is None)


class LedgerIndex(LineTail):
    """ONE per ledger, holding each fold a read asks of it, a line screened and validated once for all of them, and
    `CycleState` seeded with a fork's parent at its cut. Its projections are fed outside its lock, so one may view this
    index while it is fed."""

    # Every fold a reader declares (`readers`), whichever index it is read on.
    _readers: ClassVar[list[type[Any] | LastOf | EachOf[Any]]] = []

    @classmethod
    def readers(cls, *folds: type[Any] | LastOf | EachOf[Any]) -> None:
        """The roster every reader of a ledger declares its folds on, a `Projection` by subclassing."""
        cls._readers.extend(fold for fold in folds if fold not in cls._readers)

    @classmethod
    def check_every_arm_read(cls) -> None:
        """Every `CycleRecord` arm is a `records` arm of a fold on the roster: a kind none reads is a
        state the system enters and reports nowhere. Run where the registries complete."""
        read = {arm for fold in cls._readers for arm in fold.records}
        if unread := sorted(k.decode() for k, arm in _ARM_MODELS.items() if arm not in read):
            raise RuntimeError(f"No fold on the roster reads these record kinds: {unread}.")

    def __init__(self, path: Path) -> None:
        # A projection by its type, with how many hold it; the lines it waits on, in append order.
        self._held: dict[type[Any], tuple[Projection, int]] = {}
        # The held types whose fault is reported: one warning per projection while it is held.
        self._stale: set[type[Any]] = set()
        self._queue: deque[tuple[int, bytes, list[Projection], CycleRecord | None, LineSaid]]
        self._queue = deque()
        self._draining = threading.Lock()
        self._drainer: int | None = None
        self._until = -1
        super().__init__(Feeder(path, {}))

    @property
    def projects(self) -> bool:
        return bool(self._held)

    def projecting(self) -> Projecting:
        return Projecting(self)

    def _join(self, projection: Projection) -> Projection:
        """A type held already is the held instance; a new one is fed from the line the index stands at, `CycleState`
        held before it, which tells each line."""
        with self._lock:
            held, holders = self._held.get(type(projection), (projection, 0))
            if not holders:
                if CycleState not in self._feeder.folds:
                    self._join_fold(CycleState)
                self._refresh()
                self._stale.discard(type(projection))
            self._held[type(projection)] = (held, holders + 1)
            return held

    def _leave(self, kind: type[Any]) -> Projection | None:
        """The projection its last holder left, to drain: no line feeds it again."""
        with self._lock:
            held, holders = self._held[kind]
            if holders > 1:
                self._held[kind] = (held, holders - 1)
                return None
            del self._held[kind]
            return held

    def shielded(self, projection: Projection, call: Callable[[], None], at: int | None = None) -> None:
        """Every call into a projection: a derived file that cannot land is one `derived_file_stale` warning, never a
        raise into the landed append or held for a later one; a gone cycle is io's refusal, a held lock's timeout its own."""
        try:
            call()
        except TimeoutError:
            raise
        except (OSError, PotterError) as fault:
            with self._lock:
                if type(projection) in self._stale:
                    return
                self._stale.add(type(projection))
                at = self._lines - 1 if at is None else at
            warning = stale_file_warning(projection.derives, at, fault_said(fault)[0])
            try:
                appended = ledger_log(self._path).append(warning)
            except NotFoundError:
                return
            # A ledger that takes the line, then refuses the warning, raises: that fault is the ledger's.
            self.land(appended, (warning,))

    def line_count(self) -> int:
        with self._lock:
            self._refresh()
            return self._lines

    def land(self, appended: Appended, records: Sequence[CycleRecord]) -> int:
        """*records*, just appended as *appended*'s contiguous lines: the last one's offset, once its projections were
        handed every line up to it in append order, each record itself, so a fold keyed by identity knows its own
        append. Only another writer's lines past the batch are read back, to count them."""
        end = appended.at.stop
        with self._lock:
            # Taken as it landed (`Log.append_made`), unless another writer's lines land before it.
            if self._mark.end < end or appended.sig is None or self._mark.inode != appended.sig[0]:
                self._refresh()
            offset = self._lines - 1
            if self._mark.end > end:
                with open(self._path, "rb") as fh:
                    fh.seek(end)
                    offset -= fh.read(self._mark.end - end).count(b"\n")
            ours = dict(zip(range(offset - len(records) + 1, offset + 1), records, strict=True))
            for i, (queued, line, held, _, told) in enumerate(self._queue):
                if queued in ours:
                    self._queue[i] = (queued, line, held, ours[queued], told)
        # The drainer's own re-entrant append is fed after the line it is feeding; any other waits.
        if self._drainer == threading.get_ident():
            self._until = max(self._until, offset)
            return offset
        with self._draining:
            self._drainer, self._until = threading.get_ident(), offset
            try:
                while True:
                    with self._lock:
                        # A later line is its own appender's to feed, or the next append's.
                        if not self._queue or self._queue[0][0] > self._until:
                            return offset
                        at_line, line, fed_then, carried, told = self._queue.popleft()
                        # Who is held now, never when the line was queued: a dropped one is fed no more.
                        held = [p for p in fed_then if self._held.get(type(p), (None,))[0] is p]
                    kind = RECORD_TYPE.search(line)
                    model = None if kind is None else _ARM_MODELS.get(kind[1])
                    if model is None:
                        continue
                    read = carried or ledger_record(model.model_validate_json, line, ledger=self._path, offset=at_line)
                    fed = cast("CycleRecord", read)
                    for projection in held:
                        projection.at_offset, projection.told = at_line, told
                        self.shielded(projection, partial(projection.feed, fed), at_line)
            finally:
                self._drainer = None

    @classmethod
    def of(cls, path: Path) -> LedgerIndex:
        return tail_at(path, lambda: cls(path))

    def _reset(self) -> None:
        # What each fold was read from but this ledger: a fork's chain, the book that priced it; and the byte each fold
        # and answer was last kept at, by its cut.
        self._seeds: dict[Maker, Marks] = {}
        self._laid: dict[tuple[Hashable, int | None], int] = {}
        super()._reset()
        self._prefixes: OrderedDict[tuple[Maker, int], LedgerFold[Any, Any]] = OrderedDict()

    def _started(self, make: Maker) -> Any:
        """The start of a fold a fork carries on (`forked`), its parent's at the cut; every other starts empty."""
        start = None
        if hasattr(make, "forked"):
            start, self._seeds[make] = _parent_fold(self._path, make)
        return make() if start is None else start

    @overload
    def view[V](self, fold: Callable[[], LedgerFold[Any, V]], until: int | None = None) -> V: ...
    @overload
    def view[F, T](self, fold: Callable[[], F], until: int | None = None, *, read: Callable[[F], T]) -> T: ...
    def view(
        self, fold: Callable[[], Any], until: int | None = None, *, read: Callable[[Any], Any] = methodcaller("value")
    ) -> Any:
        with self._lock:
            return read(self._slot(fold, until))

    def asked[F, T](
        self, fold: Callable[[], F], until: int | None, read: Callable[[F], T], *, book: Path | None = None
    ) -> T:
        """`view`, by a reader that asks the same again (`read_fold`): its answer is kept at a cut, and at the end where
        its fold is, never at each line of a log a process follows. A money fold's usage lines that the charge *book*
        prices are banked at their price first (`MoneyFold.bank`), and it rests on that book from then."""
        prices, priced = (None, ()) if book is None else LedgerIndex.of(book).marked(MoneyFold, None, MoneyFold.value)
        with self._lock:
            held = self._slot(fold, until)
            if prices is not None:
                cast("MoneyFold", held).bank(prices)
                self._seeds[fold] = priced
            answer = read(cast("F", held))
            cut = self._lines if until is None else min(until, self._lines)
            if cut < self._lines or self._laid.get((fold, None)) == self._mark.end:
                self._lay((fold, read), answer, fold, cut, until, past=0 if book is None else -1)
            return answer

    def _marks(self, fold: Maker) -> Marks:
        return *self._seeds.get(fold, ()), (self._path, self._mark)

    def live[F: LedgerFold[Any, Any]](self, fold: Callable[[], F], until: int | None = None) -> F:
        """The fold itself, no snapshot taken: to the end, the slot fed on past this call (a field
        held off it reads each line as it lands); to *until*, a prefix never fed again."""
        with self._lock:
            return cast("F", self._slot(fold, until))

    def marked[F, T](self, fold: Callable[[], F], until: int | None, read: Callable[[F], T]) -> tuple[T, Marks]:
        """`view`, and what it was read from, for a fold of another ledger that rests on it."""
        with self._lock:
            return read(cast("F", self._slot(fold, until))), self._marks(fold)

    def _slot(self, fold: Maker, until: int | None) -> LedgerFold[Any, Any]:
        """Under the lock: its prefix to *until*, else the fold every line feeds, joined at its first ask."""
        if until is not None:
            self._refresh()
            if until < self._lines:
                return self._prefix(fold, until)
        if joins := fold not in self._feeder.folds:
            self._join_fold(fold)
        self._refresh()
        self._feeder.vouch(fold)
        held = cast("LedgerFold[Any, Any]", self._feeder.folds[fold])
        if not self.projects:
            past = 0 if joins else max(WORTH_KEEPING_BYTES, self._mark.end >> 5)
            self._lay(fold, held, fold, self._lines, None, past=past)
        return held

    def _join_fold(self, fold: Maker) -> None:
        """*fold* from where it is kept, then the lines this tail read past there; a tail that feeds none stands there too."""
        kept = take(self._path, fold)
        if kept is None or self._feeder.folds or self._held:
            self._refresh()
            if kept is not None and kept.lines > self._lines:
                kept = None
        held, since = self._feeder, 0
        if kept is not None:
            *seeds, (_, mark) = kept.marks
            self._seeds[fold], self._laid[fold, None], since = tuple(seeds), mark.end, kept.lines
            if since > self._lines:
                self._mark, self._lines, self._sig = mark, since, None
        joined = {fold: self._started(fold) if kept is None else kept.value}
        if kept is None and isinstance(fold, EachOf):
            joined |= {make: make() for make in self._readers if isinstance(make, EachOf) and make not in held.folds}
        joiner = Feeder(self._path, joined, refused=dict(held.refused))
        fold_lines(self._path, joiner, self._lines, since)
        self._feeder = Feeder(self._path, held.folds | joined, refused=joiner.refused)

    def _lay(self, make: Hashable, value: Any, fold: Maker, lines: int, until: int | None, *, past: int) -> None:
        """*value*, *fold* itself (its `parts` with it) or read off it, kept once this tail read over *past* bytes on."""
        if self._mark.end - self._laid.get((make, until), 0) > past:
            self._laid[make, until] = self._mark.end
            if lay(self._path, make, Kept(value, lines, self._marks(fold)), until):
                for read in getattr(make, "parts", ()):
                    self._lay((make, read), read(value), fold, lines, until, past=-1)

    def _prefix(self, fold: Maker, until: int) -> LedgerFold[Any, Any]:
        held = self._prefixes.pop((fold, until), None)
        if held is None:
            # The nearest prefix kept below *until* starts it: a cut folds only the lines past that one.
            since = max((at for make, at in self._prefixes if make is fold and at < until), default=0)
            start = copy.deepcopy(self._prefixes[fold, since]) if since else self._started(fold)
            held = folded(self._path, fold, start=start, until=until, since=since)
        self._prefixes[(fold, until)] = held
        while len(self._prefixes) > PREFIXES_MAX:
            self._prefixes.popitem(last=False)
        return held

    def _feed(self, raw: bytes) -> None:
        self._feeder.line(self._lines, raw)
        if self._held:
            state = cast("CycleState | None", self._feeder.folds.get(CycleState))
            told = LineSaid() if state is None else state.told
            self._queue.append((self._lines, raw, [h for h, _ in self._held.values()], None, told))


_FORKED = methodcaller("forked")
# The cycle dirs whose chain this thread is starting: a mint naming one of them describes a cycle.
_STARTING = threading.local()


def _first_mint(ledger: Path) -> CycleMintedRecord | None:
    """A cycle's mint, read off the head of its own file, which no index of it holds yet."""
    try:
        with open_bytes_robust(ledger) as fh:
            for offset, raw in enumerate(complete_lines(fh)):
                if (kind := RECORD_TYPE.search(raw)) is not None and kind[1] == _MINT_KIND:
                    parse = CycleMintedRecord.model_validate_json
                    return ledger_record(parse, raw, ledger=ledger, offset=offset)
    except FileNotFoundError:
        return None
    return None


def _parent_fold(ledger: Path, fold: Maker) -> tuple[LedgerFold[Any, Any] | None, Marks]:
    """What a fork's ledger starts *fold* from: its parent's at the cut, and what that was read from."""
    cycle_dir = CycleLayout.of_ledger(ledger).cycle_dir
    minted = _first_mint(ledger)
    parent = None if minted is None else minted.parent_cycle_dir(cycle_dir)
    if minted is None or parent is None:
        return None, ()
    cut = minted.forked_at_offset
    assert cut is not None
    starting: set[str] = _STARTING.__dict__.setdefault("dirs", set())
    try:
        _on_chain(starting, cycle_dir, parent)
        return LedgerIndex.of(CycleLayout(parent).ledger).marked(fold, cut, _FORKED)
    finally:
        starting.discard(os.path.normcase(short_form(cycle_dir)))


def _on_chain(walked: set[str], cycle_dir: Path, parent: Path) -> None:
    """*cycle_dir* added to the dirs a walk up a fork chain *walked*, whose next is *parent*."""
    walked.add(os.path.normcase(short_form(cycle_dir)))
    if os.path.normcase(short_form(parent)) in walked:
        raise ValueError(
            f"{cycle_dir}: parent {parent} is already on this fork chain — "
            "the mints describe a cycle, which no walk can resolve."
        )


def read_line[V, L](at: Path, line: Line[V, L]) -> L:
    """THE read of a line: *at* is its scope's subject."""
    held = line.start()
    for span, own in read_spans(at, line):
        held = line.then(held, own, span.named)
    return held


def read_spans[V](at: Path, line: Line[V, Any]) -> Iterator[tuple[LedgerSpan, V]]:
    """Each ledger *line* reads for *at*, and its own read, made as it is reached."""
    for span in scope_spans(line.over, at):
        yield span, read_fold(span, line.fold, line.read)


def read_fold[F, T](span: LedgerSpan, fold: Callable[[], F], read: Callable[[F], T]) -> T:
    """THE read of a ledger's part, by a *fold* and a *read* that are the same objects at every ask: off its index where
    that holds the fold, else the answer kept of the file as it stands, or for good at a cut."""
    held = LIVING.get(span.path)
    if held is None or fold not in held._feeder.folds:
        kept, sig = take(span.path, (fold, read), span.until), file_sig(span.path)
        if kept is not None and sig is not None and (kept.lines == span.until or kept.marks[-1][1].end == sig[1]):
            return cast("T", kept.value)
    return LedgerIndex.of(span.path).asked(fold, span.until, read)


_MINTED = last(CycleMintedRecord, CYCLE)


def read_state[T](cycle_dir: Path, read: Callable[[CycleState], T], *, moment: Moment | None = None) -> T:
    """THE read of a cycle's one state, by a *read* of `CycleState`'s own: its own ledger's alone, whose state is its
    chain's, cut at *moment*."""
    ledger = CycleLayout(cycle_dir).ledger
    return read_fold(LedgerSpan(ledger) if moment is None else moment.span(ledger), CycleState, read)


def read_index(cycle_dir: Path) -> CycleIndex | None:
    made = read_state(cycle_dir, index_of)
    return None if made is None else made(cycle_id=cycle_dir.name)


def fork_chain(cycle_dir: Path) -> list[LedgerSpan]:
    """A cycle's fork prefix, its root's first, each cut where its child forked, then its own: off its mints alone, so
    naming a chain opens no cycle's state."""
    chain, walked = [LedgerSpan(CycleLayout(cycle_dir).ledger)], set[str]()
    while (minted := read_line(cycle_dir, _MINTED)) is not None and (
        parent := minted.parent_cycle_dir(cycle_dir)
    ) is not None:
        assert minted.forked_at_offset is not None, "a fork's mint names its cut"
        _on_chain(walked, cycle_dir, parent)
        cycle_dir = parent
        chain.insert(0, LedgerSpan(CycleLayout(cycle_dir).ledger, minted.forked_at_offset))
    return chain


def _own_ledger(cycle_dir: Path) -> list[LedgerSpan]:
    return [LedgerSpan(CycleLayout(cycle_dir).ledger)]


def _widest_walks(cycle_dirs: Iterable[Path]) -> list[LedgerSpan]:
    widest: dict[Path, int | None] = {}
    for cycle_dir in cycle_dirs:
        for path, until, *_ in fork_chain(cycle_dir):
            if path.is_file():
                held = widest.get(path, 0)
                widest[path] = None if until is None or held is None else max(held, until)
    return [LedgerSpan(path, until) for path, until in widest.items()]


def supersede_line(cycle_dir: Path) -> list[Path]:
    """The line *cycle_dir* stands on, oldest first: the campaign's, or an offshoot's own (`supersede_walk`)."""
    walk = supersede_walk(cycle_dir.name, lambda at: read_index(cycle_dir.parent / at))
    return [cycle_dir.parent / cycle_id for cycle_id in (*walk.behind, cycle_dir.name, *walk.ahead)]


# Each scope's resolver, by the name a line carries.
_SCOPES: dict[str, Callable[[Path], list[LedgerSpan]]] = {
    CYCLE.name: _own_ledger,
    CHAIN.name: fork_chain,
    CAMPAIGN.name: lambda root: [LedgerSpan(p) for p in cycle_ledgers(root)],
    CAMPAIGN_WALKS.name: lambda root: _widest_walks(campaign_cycle_dirs(root)),
    LINE_WALKS.name: lambda d: _widest_walks(supersede_line(d)),
    SUPERSEDE_LINE.name: lambda d: [LedgerSpan(CycleLayout(p).ledger) for p in supersede_line(d)],
}


def enclosed_spans(span: LedgerSpan) -> list[LedgerSpan]:
    """The L4 inner cycles' ledgers of *span*'s cycle, each cut at the instants *span* is."""

    def at(ledger: Path, line: int | None) -> int | None:
        return Moment(span.path, line - 1).span(ledger).until if line else line

    return [LedgerSpan(ledger, at(ledger, span.until), enclosed=True) for ledger in inner_cycle_ledgers(span.path)]


def scope_spans(scope: LineScope, at: Path) -> list[LedgerSpan]:
    """The ledgers *scope* names for its subject *at*, each followed by its L4 inner cycles' where it encloses."""
    spans = _SCOPES[scope.name](at)
    if not scope.enclosing:
        return spans
    return [one for span in spans for one in (span, *enclosed_spans(span))]


def line_walks(cycle_dir: Path) -> dict[str, list[IndividualWalk[WalkedCell]]]:
    standing = read_state(cycle_dir, CycleState.value)
    walks = [walk for close in standing.rounds.values() for walk in close.walks()]
    # Per round: one individual walked in two open rounds is two walks.
    for held in standing.held.values():
        if held.close is None:
            walks += round_walks({key: cells for key, arm in held.arms.items() if (cells := arm.rows.addresses())})
    # A close files its arms' rows alone: every pass beside them stands on its own records.
    walks += [
        IndividualWalk(individual_id, frozenset({role}), taken.addresses())
        for held in standing.held.values()
        for (individual_id, role), taken in held.passes.items()
    ]
    # The whole chain: a fork inherits its parent's verify CELLS, though not its assurance.
    walks += [
        view.verification.walk()
        for view in read_line(cycle_dir, GRADED_PASSES)
        if view.verification.kind == MeasurementRole.VERIFY
    ]
    return by_individual(walks)


def money_on(subject: Path) -> Money:
    """*subject* is a ledger, or an account's charge book (`ChargeBook.path`)."""
    return LedgerIndex.of(subject).view(MoneyFold)


_CHARGE_LINE: TypeAdapter[ChargeLine] = TypeAdapter(ChargeLine)


def charge_book_fold(raw: bytes) -> Money:
    """A charge book's bytes, folded as `money_on` folds the file: what proves one at a landing
    (`data_root.py::CHARGES`). A settle another writer's line split refuses, which a book written
    before each fact landed in one append can hold: folded on, its late Bill draws nothing."""
    fold = MoneyFold()
    seen: set[str] = set()
    for line in complete_lines(BytesIO(raw)):
        if not line.strip():
            continue
        record = _CHARGE_LINE.validate_json(line)
        # A credit moves no hold: `account_spend.py::account_bill` takes it.
        if isinstance(record, Refund):
            continue
        if isinstance(record, Hold):
            seen.add(record.hold_id)
        elif isinstance(record, Bill) and record.hold_id in seen and record.hold_id not in fold._holds:
            raise ValueError(f"hold {record.hold_id}'s settle is split by another line")
        fold.feed(record)
    return fold.value()


class Moment(NamedTuple):
    ledger: Path
    offset: int

    @property
    def instant(self) -> float:
        """The wall clock its ledger had reached at its offset: what another store is cut at."""
        own = LedgerIndex.of(self.ledger).view(LedgerClock)
        return own[min(self.offset, len(own) - 1)] if own else float("-inf")

    def span(self, ledger: Path) -> LedgerSpan:
        if ledger == self.ledger:
            return LedgerSpan(ledger, self.offset + 1)
        clock = LedgerIndex.of(ledger).view(LedgerClock)
        return LedgerSpan(ledger, bisect_right(clock, self.instant))


LedgerIndex.readers(*CYCLE_FOLDS, MoneyFold, Claimants)


def fork_line_owners(cycle_dir: Path, moment: Moment | None = None) -> LineOwners[LedgerSpan]:
    """`line_owners` over *cycle_dir*'s fork chain as its ledgers stand at *moment*: each parent
    as of its child's cut, so an owner is its ledger under that bound."""
    ledger = CycleLayout(cycle_dir).ledger
    own = read_state(cycle_dir, CycleState.own_rounds, moment=moment)
    minted = read_state(cycle_dir, CycleState.facts, moment=moment).minted
    parent = None if minted is None else minted.parent_cycle_dir(cycle_dir)
    below = None
    if minted is not None and parent is not None:
        assert minted.forked_at_offset is not None, "a fork's mint names its cut"
        cut = Moment(CycleLayout(parent).ledger, minted.forked_at_offset - 1)
        below = fork_line_owners(parent, cut)
    cut_round = 0 if minted is None else minted.cut_round or 0
    me = LedgerSpan(ledger) if moment is None else moment.span(ledger)
    return line_owners(own.rounds, own.entered, cut_round, below, me)


def closing_audit(cycle_dir: Path, round_num: int) -> RoundAudit | None:
    """The round the run is closing, on its own ledger: `round_audits` answers it once its close lands."""
    ledger = LedgerIndex.of(CycleLayout(cycle_dir).ledger)
    audit: RoundAudit | None = ledger.view(CycleState, read=methodcaller("closing_audit", round_num))
    return audit


def round_audits(cycle_dir: Path, round_nums: list[int]) -> list[RoundAudit | None]:
    """Each round's audit off the cycle of *cycle_dir*'s fork chain that ran it, a parent's as of its child's cut."""
    ran = fork_line_owners(cycle_dir).candidates
    owners = [ran.get(n, LedgerSpan(CycleLayout(cycle_dir).ledger)) for n in round_nums]
    return [
        LedgerIndex.of(owner.path).view(CycleState, owner.until, read=methodcaller("audit", n))
        for n, owner in zip(round_nums, owners, strict=True)
    ]
