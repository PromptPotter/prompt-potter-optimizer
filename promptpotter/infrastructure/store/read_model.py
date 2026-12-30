import copy
import json
import logging
import os
import pickle
import threading
import time
import weakref
from bisect import bisect_right
from collections import OrderedDict, deque
from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping, Sequence
from functools import partial
from io import BytesIO
from itertools import islice
from operator import methodcaller
from pathlib import Path
from typing import Any, ClassVar, NamedTuple, Protocol, cast, overload, runtime_checkable

from pydantic import BaseModel, TypeAdapter, ValidationError

from promptpotter.config.paths import short_form
from promptpotter.domain.cycle_index import CycleIndex, LineOwners, line_owners, supersede_walk
from promptpotter.domain.cycle_line import (
    CAMPAIGN,
    CAMPAIGN_WALKS,
    CHAIN,
    CYCLE,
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
from promptpotter.infrastructure.store.file_kinds import RECORD_TYPE
from promptpotter.infrastructure.store.io import (
    ABSENT,
    Appended,
    FileMark,
    Signature,
    append_lines,
    complete_lines,
    file_sig,
    open_bytes_robust,
    read_bytes_optional,
    read_tail,
)
from promptpotter.infrastructure.store.kept_folds import WORTH_KEEPING_BYTES, Kept, Marks, lay, take
from promptpotter.infrastructure.store.layout import (
    CycleLayout,
    campaign_cycle_dirs,
    cycle_ledgers,
    inner_cycle_ledgers,
)
from promptpotter.shared.errors import FileKind, FileUnreadableError, NotFoundError, fault_said, validation_reason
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


# What a line reader raises on a line it cannot take, a model's or a hand-built one's.
_ROW_ERRORS = (ValueError, KeyError, TypeError)


def read_fault(exc: Exception, *, shown: int = 1) -> str:
    """Why a file does not read, in one wording at a listing, a landing and a refusal."""
    if isinstance(exc, ValidationError):
        return validation_reason(exc, shown=shown)
    return " ".join(f"{type(exc).__name__}: {exc}".split())


class Rows[R](NamedTuple):
    rows: list[R]
    whole: bool


def parse_rows[R](path: Path, lines: Iterable[bytes], read: Callable[[bytes], R], *, at: int = 0) -> list[R]:
    """*path*'s lines from byte *at*, a file that is no ledger: a line *read* refuses refuses them, by name."""
    rows: list[R] = []
    for raw in lines:
        if raw.strip():
            try:
                rows.append(read(raw))
            except _ROW_ERRORS as exc:
                reason = f"the line at byte {at}: {read_fault(exc)}"
                raise FileUnreadableError(FileKind.STORE, path=str(path), reason=reason) from exc
        at += len(raw)
    return rows


def read_rows[R](path: Path, read: Callable[[bytes], R]) -> list[R]:
    return parse_rows(path, read_tail(path, ABSENT).lines, read)


def read_file[R](path: Path, read: Callable[[bytes], R], kind: FileKind = FileKind.STORE) -> R | None:
    """THE whole-file read of one that is no ledger: ``None`` where none is, and refused as a
    *kind* by its path where *read* refuses it."""
    raw = read_bytes_optional(path)
    if raw is None:
        return None
    try:
        return read(raw)
    except _ROW_ERRORS as exc:
        raise FileUnreadableError(kind, path=str(path), reason=read_fault(exc)) from exc


class LineFold[V](Protocol):
    """`feed` takes EVERY line as written, which is what reads an envelope alone; `value` is a
    snapshot; `kind` is what the file it folds IS, which a line it cannot take is refused as."""

    kind: ClassVar[FileKind]

    def feed(self, line: dict[str, Any]) -> None: ...

    def value(self) -> V: ...


@runtime_checkable
class Positioned(Protocol):
    """A fold that reads the line it stands at, its own or not: its feeder stamps every line before feeding one."""

    at_offset: int


class _Feeds[T](Protocol):
    def feed(self, record: T, /) -> None: ...


def line_dict(raw: bytes) -> dict[str, Any]:
    rec = json.loads(raw)
    if not isinstance(rec, dict):
        raise ValueError(f"a ledger line holds a record, not a {type(rec).__name__}")
    return rec


def _refusal(ledger: Path, offset: int, reason: str, kind: FileKind = FileKind.LEDGER) -> FileUnreadableError:
    return FileUnreadableError(kind, path=str(ledger), reason=f"line {offset}: {reason}")


def ledger_record[R](validate: Callable[[bytes], R], raw: bytes, *, ledger: Path, offset: int) -> R | None:
    """Every ledger reader's one policy: a line it cannot take refuses the read."""
    if not raw.strip():
        return None
    try:
        return validate(raw)
    except ValueError as exc:
        raise _refusal(ledger, offset, read_fault(exc)) from exc


def feed_fold[T](fold: _Feeds[T], record: T, *, ledger: Path, offset: int, kind: FileKind = FileKind.LEDGER) -> None:
    """A fold that cannot take a line refuses as a line no model takes does: a writer's checkout and a
    refold then fail at one offset, where folding past it would serve a value missing that line."""
    try:
        fold.feed(record)
    except Exception as exc:
        reason = f"{type(fold).__name__} cannot fold it: {read_fault(exc)}"
        raise _refusal(ledger, offset, reason, kind) from exc


logger = logging.getLogger(__name__)

# What a process keeps in memory of what it read: each line file's tail, by the bytes it read of it and never past
# `TAIL_MAX_BYTES`, so no one file's age empties the rest, and each `derived` answer, by its own bytes (`ANSWER_BYTES`
# where it does not pickle), on a shelf of its own. What is read off one ledger is on disk past its tail (`kept_folds.py`).
TAILS_MAX_BYTES = 48 << 20
TAIL_MAX_BYTES = ANSWERS_MAX_BYTES = 16 << 20
ANSWER_BYTES = 32 << 10
PREFIXES_MAX = 16


class _Answer(NamedTuple):
    """It stands while its signature does, whatever of its files' content is still held, and no file it awaits is there."""

    sig: Hashable
    value: Any
    size: int
    awaited: tuple[Path, ...] = ()

    def stands(self, sig: Hashable) -> bool:
        return self.sig == sig and not any(path.exists() for path in self.awaited)


# Guards what is below, only while one moves: never a file.
_KEPT_LOCK = threading.RLock()
# The last used last: each tail beside its weight, at its path or (path, fold); each answer at its own key.
_TAILS: OrderedDict[Hashable, tuple[_LineTail, int]] = OrderedDict()
_ANSWERS: OrderedDict[Hashable, _Answer] = OrderedDict()
_TAILS_BYTES = _ANSWERS_BYTES = 0
# Each `asked_at_once` answer's turn, while anyone waits on it.
_TURNS: weakref.WeakValueDictionary[Hashable, threading.RLock] = weakref.WeakValueDictionary()
# Every tail any holder still has, kept or not: a key has one tail while one lives, so what a holder joins to its tail
# (a projection) is on the tail the next append is given.
_LIVING: weakref.WeakValueDictionary[Hashable, _LineTail] = weakref.WeakValueDictionary()
# Each file's tails this process holds, which its appends feed (`Log.append`): a tuple replaced whole under the lock,
# so an append reads it with no lock; held weakly, so a tail its holder dropped is fed no more.
_FED: dict[Path, tuple[weakref.ref[_LineTail], ...]] = {}


def _tail_at[I: _LineTail](key: Hashable, make: Callable[[], I]) -> I:
    with _KEPT_LOCK:
        if (tail := _LIVING.get(key)) is None:
            tail = _LIVING[key] = make()
            tail.key = key
            _fed_on(tail)
        _keep(key, tail, tail.size)
    _lighten()
    return cast("I", tail)


def _keep(key: Hashable, tail: _LineTail, size: int) -> None:
    global _TAILS_BYTES
    with _KEPT_LOCK:
        _TAILS_BYTES += size - _TAILS.pop(key, (None, 0))[1]
        _TAILS[key] = tail, size


def _leave(key: Hashable, answer: _Answer) -> None:
    global _ANSWERS_BYTES
    with _KEPT_LOCK:
        _ANSWERS_BYTES += answer.size - (0 if (held := _ANSWERS.pop(key, None)) is None else held.size)
        _ANSWERS[key] = answer
        while _ANSWERS_BYTES > ANSWERS_MAX_BYTES and len(_ANSWERS) > 1:
            _ANSWERS_BYTES -= _ANSWERS.popitem(last=False)[1].size


def _answered(key: Hashable) -> _Answer | None:
    with _KEPT_LOCK:
        if key in _ANSWERS:
            _ANSWERS.move_to_end(key)
        return _ANSWERS.get(key)


def _lighten() -> None:
    """Past the weight the least used tails go; one a projection waits on counts as used now."""
    global _TAILS_BYTES
    with _KEPT_LOCK:
        for _ in range(len(_TAILS) - 1):
            if _TAILS_BYTES <= TAILS_MAX_BYTES:
                return
            key, (tail, size) = next(iter(_TAILS.items()))
            if tail.projects:
                _TAILS.move_to_end(key)
                continue
            del _TAILS[key]
            _TAILS_BYTES -= size


def _fed_on(tail: _LineTail) -> None:
    """Under `_KEPT_LOCK`: *tail* joins its file's fed tails; one its holders dropped leaves at the next join."""
    _FED[tail._path] = (*(ref for ref in _FED.get(tail._path, ()) if ref() not in (None, tail)), weakref.ref(tail))


class _LineTail:
    """A line file's folds, its lines past the last byte read fed to its `_Feeder`. A fold's `offset` is the PHYSICAL
    0-based line index: what `CycleEventLog.append` assigns and an SSE `sequence` joins on."""

    # Where it is kept (`_tail_at`); ``None`` for a tail its holder alone has.
    key: Hashable = None

    def __init__(self, feeder: _Feeder) -> None:
        self._path = feeder.path
        self._lock = threading.Lock()
        self._feeder = feeder
        self._reset()

    def _reset(self) -> None:
        self._sig: Signature | None = None
        # A refusal rides the fold, so the mark's identity rule is what keeps a re-created file from
        # being read as this one's tail, and served this one's refusal.
        self._mark = ABSENT
        self._lines = 0
        self._feeder = self._feeder.restarted(self._started)

    def _started(self, make: _Maker) -> Any:
        """The fold *make* reads a file from its first line."""
        return _fresh(make, None)

    @property
    def size(self) -> int:
        return min(self._mark.end, TAIL_MAX_BYTES)

    def _weigh(self) -> None:
        with _KEPT_LOCK:
            if self.key in _TAILS:
                _keep(self.key, self, self.size)

    @property
    def projects(self) -> bool:
        """Whether a projection waits on each line it reads."""
        return False

    def _feed(self, raw: bytes) -> None:
        self._feeder.line(self._lines, raw)

    def _refresh(self) -> None:
        sig = file_sig(self._path)
        if sig == self._sig:
            return
        tail = read_tail(self._path, self._mark)
        if tail.whole:
            self._reset()
        for raw in tail.lines:
            self._feed(raw)
            self._lines += 1
        self._mark = tail.mark
        self._sig = None if tail.mark.inode is None else sig
        self._weigh()

    def _take(self, appended: Appended) -> None:
        """Under the lock: this process's append fed, where it landed at this tail's end. A tail that met its file
        absent or empty takes one landing at byte 0, the file's first line, its folds restarted on the file as it now
        starts (a fork's mint names its parent). The signature is the append's, so no line and no fold asks the disk."""
        if (sig := appended.sig) is None:
            return
        if not appended.at.start and not self._mark.end:
            self._reset()
        elif self._mark.end != appended.at.start or self._mark.inode != sig[0]:
            return
        for raw, at in appended.each():
            self._feed(raw)
            self._lines += 1
            self._mark = FileMark.at(at.stop, sig[0], raw + b"\n")
        # Another process may have appended past ours already: a stale signature has the next view read it.
        if sig[1] == appended.at.stop:
            self._sig = sig
        self._weigh()


class RowTail[R](_LineTail):
    """A line file that is no ledger, its rows by *read* past those `past` last handed: an unchanged `file_sig` reads
    nothing, and this process's appends through `Log.append` are taken unread."""

    def __init__(self, path: Path, read: Callable[[bytes], R]) -> None:
        self._read = read
        super().__init__(_Feeder(path, {}, FileKind.STORE))
        self._whole = False
        with _KEPT_LOCK:
            _fed_on(self)

    def _reset(self) -> None:
        super()._reset()
        self._fresh: list[R] = []
        self._whole, self._at = True, 0

    def _feed(self, raw: bytes) -> None:
        self._fresh += parse_rows(self._path, [raw], self._read, at=self._at)
        self._at += len(raw)

    def past(self) -> Rows[R] | None:
        """``None`` while unchanged; a ``whole`` read is the file's every row, the rows held before gone."""
        with self._lock:
            try:
                self._refresh()
            except FileUnreadableError:
                self._reset()
                raise
            if not (self._fresh or self._whole):
                return None
            read, self._fresh, self._whole = Rows(self._fresh, self._whole), [], False
            return read


class KeptRows[R](RowTail[tuple[str, R]]):
    """The rows themselves by the key *read* names each by, a key's last line standing."""

    def __init__(self, path: Path, read: Callable[[bytes], tuple[str, R]]) -> None:
        super().__init__(path, read)
        self._held: dict[str, R] = {}
        self._holding = threading.Lock()

    @classmethod
    def of(cls, path: Path, read: Callable[[bytes], tuple[str, R]]) -> KeptRows[R]:
        return _tail_at(path, lambda: cls(path, read))

    def held(self) -> dict[str, R]:
        """A NEW dict per change: a reader still iterating the shared one must not see it grow."""
        with self._holding:
            if (read := self.past()) is not None:
                self._held = {**({} if read.whole else self._held), **dict(read.rows)}
            return self._held


type _Make = Callable[[], LedgerFold[Any, Any]]
# What a `_Feeder` holds a fold by: a ledger fold's or a line fold's maker.
type _Maker = Callable[[], Any]


_MINT_KIND = CycleMintedRecord.model_fields["record_type"].default.encode()


class Log[R]:
    """The appender of each append-only file a decision is read off (`CycleEventLog`, `CommandLog`, `ChargeBook`,
    `BoxLog`, the archive, the ruler, bank labels and cuts, consent); one shown and decided on by nothing (notices,
    audits) or pruned by a rewrite (visits) keeps `io.py::append_jsonl`, whose spelling `model_line` is. *encode*
    is the row adapter, as the log's reader reads a line back. A batch is one locked write, landing past the torn tail
    `io.py::append_lines` cuts; *check* runs under that lock, so what it raises refuses the rows inside the write; and a
    batch holding a row *durable* names is fsynced before it returns."""

    def __init__(
        self, path: Path, encode: Callable[[R], bytes], *, durable: Callable[[R], bool] = lambda _: False
    ) -> None:
        self.path, self._encode, self._durable = path, encode, durable

    def append(self, *rows: R, check: Callable[[], object] = lambda: None) -> Appended:
        """Each tail this process holds on the file takes its own lines, so none re-opens it for them; the kernel tells
        its waiters of the write as its handle closes (`io.py::Listening`)."""
        return self.append_made(lambda: (check(), rows)[1], durable=any(map(self._durable, rows)))

    def append_made(self, make: Callable[[], Sequence[R]], *, durable: bool = False) -> Appended:
        """`append` of the rows *make* reads off the file under its lock, so no other writer's land between."""
        appended = append_lines(self.path, lambda: map(self._encode, make()), durable=durable)
        for held in _FED.get(self.path, ()) if appended.lines else ():
            if (tail := held()) is None:
                continue
            with tail._lock:
                tail._take(appended)
        return appended


def ledger_log(path: Path) -> Log[CycleRecord]:
    return Log(path, _ledger_row)


def model_line(row: BaseModel) -> bytes:
    return json.dumps(filed_dump(row), ensure_ascii=False).encode()


def _ledger_row(record: CycleRecord) -> bytes:
    return json.dumps(filed_dump(record, fallback=str), ensure_ascii=False).encode()


class _Feeder:
    """Feeds each line to the folds that read it: a ledger's to those whose `records` name its record type, a line
    file's (any other *kind*) to every fold, as a dict. ONE refusal rule: a line a fold cannot take, unparsed or
    unfolded, is refused at its offset naming the folds it blocks, and blocks exactly those from that line on, each
    refused at its view (`vouch`). Every other fold reads on, so a reshape of one record kind leaves the spend bank
    readable and a delete can bank before it wipes."""

    def __init__(
        self,
        path: Path,
        folds: dict[_Maker, Any],
        kind: FileKind = FileKind.LEDGER,
        refused: dict[_Maker, FileUnreadableError] | None = None,
    ) -> None:
        self.path = path
        self.folds = folds
        self.kind = kind
        ledger_folds = folds.values() if kind is FileKind.LEDGER else ()
        self._models = {
            model.model_fields["record_type"].default.encode(): model for fold in ledger_folds for model in fold.records
        }
        self._placed = [fold for fold in folds.values() if isinstance(fold, Positioned)]
        # The refusal blocking each fold, by its maker: no line feeds that fold after it.
        self.refused: dict[_Maker, FileUnreadableError] = {} if refused is None else refused

    def restarted(self, started: Callable[[_Maker], Any]) -> _Feeder:
        """These folds, each as *started* makes it, no line read and none refused."""
        return _Feeder(self.path, {make: started(make) for make in self.folds}, self.kind)

    def line(self, offset: int, raw: bytes) -> None:
        for placed in self._placed:
            placed.at_offset = offset
        if not raw.strip():
            return
        if self.kind is not FileKind.LEDGER:
            self._feed(offset, raw, line_dict, list(self.folds))
            return
        kind = RECORD_TYPE.search(raw)
        if (model := None if kind is None else self._models.get(kind[1])) is not None:
            # The bytes go to pydantic's own parser: a `json.loads` first costs as much again.
            readers = [make for make, fold in self.folds.items() if model in fold.records]
            self._feed(offset, raw, model.model_validate_json, readers)

    def _feed(self, offset: int, raw: bytes, parse: Callable[[bytes], Any], readers: list[_Maker]) -> None:
        """*raw* parsed once for its *readers* no earlier line blocked, then fed to each."""
        if not (open_readers := [make for make in readers if make not in self.refused]):
            return
        try:
            record = parse(raw)
        except ValueError as exc:
            blocked = ", ".join(sorted({type(self.folds[make]).__name__ for make in open_readers}))
            refusal = _refusal(self.path, offset, f"{read_fault(exc)}; it blocks {blocked}", self.kind)
            self.refused.update(dict.fromkeys(open_readers, refusal))
            return
        for make in open_readers:
            try:
                feed_fold(self.folds[make], record, ledger=self.path, offset=offset, kind=self.kind)
            except FileUnreadableError as refusal:
                self.refused[make] = refusal

    def vouch(self, make: _Maker) -> None:
        if (refusal := self.refused.get(make)) is not None:
            raise refusal.with_traceback(None)


def _fresh[F](make: Callable[[], F], start: F | None) -> F:
    made = make() if start is None else copy.deepcopy(start)
    if isinstance(made, Positioned):
        made.at_offset = -1
    return made


def _fold_lines(ledger: Path, feeder: _Feeder, until: int | None, since: int = 0) -> None:
    try:
        with open_bytes_robust(ledger) as fh:
            for offset, raw in enumerate(islice(complete_lines(fh), since, until), start=since):
                feeder.line(offset, raw)
    except FileNotFoundError:
        return


def folded[F: LedgerFold[Any, Any]](
    ledger: Path, fold: Callable[[], F], *, start: F | None, until: int | None, since: int = 0
) -> F:
    """No index holds it, so nothing feeds it after: its caller alone owns what it folds on to. *start* is the fold
    at line *since*: a fork's parent at its cut stands at line 0."""
    made = _fresh(fold, start)
    feeder = _Feeder(ledger, {fold: made})
    _fold_lines(ledger, feeder, until, since)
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

    def drain(self) -> None:
        """Settle buffered state on teardown; a no-op where every event already flushes."""


class Projecting:
    """A drainer's hold on projections of one ledger: the last holder of a projection to close drains it."""

    def __init__(self, index: LedgerIndex) -> None:
        self._index = index
        self.kinds: list[type[Any]] | None = []

    def add[P: Projection](self, projection: P) -> P:
        assert self.kinds is not None, "a closed Projecting holds nothing more"
        held = self._index._join(projection)
        self.kinds.append(type(projection))
        return held

    def close(self, *, drain: bool = True) -> None:
        kinds, self.kinds = self.kinds or [], None
        for projection in [self._index._leave(kind) for kind in kinds]:
            if projection is not None and drain:
                self._index.shielded(projection, projection.drain)

    def __enter__(self) -> Projecting:
        return self

    def __exit__(self, raised: object, *_: object) -> None:
        # An error in flight leaves them undrained: a drain's own fault never replaces it.
        self.close(drain=raised is None)


class LedgerIndex(_LineTail):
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
        super().__init__(_Feeder(path, {}))

    @property
    def projects(self) -> bool:
        return bool(self._held)

    def projecting(self) -> Projecting:
        return Projecting(self)

    def _join[P: Projection](self, projection: P) -> P:
        """A type held already is the held instance; a new one is fed from the line the index stands at."""
        with self._lock:
            held, holders = self._held.get(type(projection), (projection, 0))
            if not holders:
                self._refresh()
                self._stale.discard(type(projection))
            self._held[type(projection)] = (held, holders + 1)
            return cast("P", held)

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
        except (OSError, NotFoundError, FileUnreadableError) as fault:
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
        return _tail_at(path, lambda: cls(path))

    def _reset(self) -> None:
        self._chain: dict[_Maker, LedgerFold[Any, Any] | None] = {}
        # What each fold was read from but this ledger: a fork's chain, the book that priced it; and the byte each fold
        # and answer was last kept at, by its cut.
        self._seeds: dict[_Maker, Marks] = {}
        self._laid: dict[tuple[Hashable, int | None], int] = {}
        super()._reset()
        self._prefixes: OrderedDict[tuple[_Make, int], LedgerFold[Any, Any]] = OrderedDict()

    def _started(self, make: _Maker) -> Any:
        return _fresh(make, self._start(cast("_Make", make)))

    def _start(self, fold: _Maker) -> LedgerFold[Any, Any] | None:
        """The start of a fold a fork carries on (`forked`), its parent's at the cut; every other starts empty."""
        if hasattr(fold, "forked") and fold not in self._chain:
            self._chain[fold], self._seeds[fold] = _parent_fold(self._path, fold)
        return self._chain.get(fold)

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
            held = self._slot(cast("_Make", fold), until)
            if prices is not None:
                cast("MoneyFold", held).bank(prices)
                self._seeds[fold] = priced
            answer = read(cast("F", held))
            cut = self._lines if until is None else min(until, self._lines)
            if cut < self._lines or self._laid.get((fold, None)) == self._mark.end:
                self._lay((fold, read), answer, fold, cut, until, past=0 if book is None else -1)
            return answer

    def _marks(self, fold: _Maker) -> Marks:
        return *self._seeds.get(fold, ()), (self._path, self._mark)

    def live[F: LedgerFold[Any, Any]](self, fold: Callable[[], F], until: int | None = None) -> F:
        """The fold itself, no snapshot taken: to the end, the slot fed on past this call (a field
        held off it reads each line as it lands); to *until*, a prefix never fed again."""
        with self._lock:
            return cast("F", self._slot(fold, until))

    def marked[F, T](self, fold: Callable[[], F], until: int | None, read: Callable[[F], T]) -> tuple[T, Marks]:
        """`view`, and what it was read from, for a fold of another ledger that rests on it."""
        with self._lock:
            return read(cast("F", self._slot(cast("_Make", fold), until))), self._marks(fold)

    def _slot(self, fold: _Make, until: int | None) -> LedgerFold[Any, Any]:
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

    def _join_fold(self, fold: _Make) -> None:
        """*fold* from where it is kept, then the lines this tail read past there; a tail that feeds none stands there too."""
        kept = take(self._path, fold)
        if self._feeder.folds or self._held:
            self._refresh()
            if kept is not None and kept.lines > self._lines:
                kept = None
        held, since = self._feeder, 0
        if kept is not None:
            *seeds, (_, mark) = kept.marks
            self._seeds[fold], self._laid[fold, None], since = tuple(seeds), mark.end, kept.lines
            if since > self._lines:
                self._mark, self._lines, self._sig = mark, since, None
        started = self._started(fold) if kept is None else kept.value
        joiner = _Feeder(self._path, {fold: started}, refused=dict(held.refused))
        _fold_lines(self._path, joiner, self._lines, since)
        self._feeder = _Feeder(self._path, held.folds | joiner.folds, refused=joiner.refused)

    def _lay(self, make: Hashable, value: Any, fold: _Maker, lines: int, until: int | None, *, past: int) -> None:
        """*value*, *fold* itself or read off it, kept once this tail read over *past* bytes on from where it last was."""
        if self._mark.end - self._laid.get((make, until), 0) > past:
            lay(self._path, make, Kept(value, lines, self._marks(fold)), until)
            self._laid[make, until] = self._mark.end

    def _prefix(self, fold: _Make, until: int) -> LedgerFold[Any, Any]:
        held = self._prefixes.pop((fold, until), None)
        if held is None:
            # The nearest prefix kept below *until* starts it: a cut folds only the lines past that one.
            since = max((at for make, at in self._prefixes if make is fold and at < until), default=0)
            start = self._prefixes[fold, since] if since else self._start(fold)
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


def _parent_fold(ledger: Path, fold: _Maker) -> tuple[LedgerFold[Any, Any] | None, Marks]:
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
    held = _LIVING.get(span.path)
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


def _widest_walks(campaign_root: Path) -> list[LedgerSpan]:
    widest: dict[Path, int | None] = {}
    for cycle_dir in campaign_cycle_dirs(campaign_root):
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
    CAMPAIGN_WALKS.name: _widest_walks,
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


def line_view[V](path: Path, fold: type[LineFold[V]]) -> V:
    """*path*'s *fold*, one tail per (file, fold) fed from the last byte it read: a line file is no ledger, so its folds
    share no index."""
    tail = _tail_at((path, fold), lambda: _LineTail(_Feeder(path, {fold: fold()}, fold.kind)))
    with tail._lock:
        tail._refresh()
        tail._feeder.vouch(fold)
        return cast("LineFold[V]", tail._feeder.folds[fold]).value()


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


def _answer[T](sig: Hashable, compute: Callable[[], T], awaits: Callable[[T], Iterable[Path]]) -> _Answer:
    value = compute()
    try:
        size = len(pickle.dumps(value, pickle.HIGHEST_PROTOCOL))
    except Exception:  # noqa: BLE001 -- whatever a value's own pickling raises
        size = ANSWER_BYTES
    return _Answer(sig, value, size, tuple(awaits(value)))


def derived[T](
    key: tuple[Hashable, ...],
    compute: Callable[[], T],
    *,
    of: Iterable[Path] = (),
    sig: object = None,
    awaits: Callable[[T], Iterable[Path]] = lambda _: (),
) -> T:
    """The answer is shared between callers, so read-only; *compute* runs outside the lock and may run twice. It stands
    on the files *of* and on *sig*, and until a file it *awaits* is there; none of their content is kept with it."""
    signed = (*((path, file_sig(path)) for path in of), sig)
    if (held := _answered(at := ("derived", key))) is None or not held.stands(signed):
        _leave(at, held := _answer(signed, compute, awaits))
    return cast("T", held.value)


def asked_at_once[T](key: tuple[Hashable, ...], make: Callable[[T | None], T]) -> T:
    """One answer for all who ask at once, the first begun after they asked, made off the last."""
    asked, at = time.monotonic(), ("asked", key)
    with _KEPT_LOCK:
        turn = _TURNS.setdefault(at, threading.RLock())
    with turn:
        if (held := _answered(at)) is None or cast("float", held.sig) <= asked:
            _leave(at, held := _answer(time.monotonic(), partial(make, held and held.value), lambda _: ()))
    return cast("T", held.value)


def derived_rows[K, V](
    key: tuple[Hashable, ...],
    signed: Mapping[K, object],
    compute: Callable[[K], V],
    awaits: Callable[[V], Iterable[Path]],
) -> dict[K, V]:
    """`derived`, of an answer that grows by the row: *signed* names each row asked and what it stands on, and only a row
    that stands no more is computed."""
    held = _answered(at := ("derived", key))
    rows: dict[K, _Answer] = {} if held is None else held.value
    if moved := {
        row: _answer(sig, partial(compute, row), awaits)
        for row, sig in signed.items()
        if row not in rows or not rows[row].stands(sig)
    }:
        rows = rows | moved
        _leave(at, _Answer(None, rows, sum(row.size for row in rows.values())))
    return {row: rows[row].value for row in signed}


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
