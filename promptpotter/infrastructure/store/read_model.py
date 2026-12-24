import copy
import hashlib
import json
import logging
import os
import pickle
import threading
import weakref
import zlib
from bisect import bisect_right
from collections import OrderedDict, deque
from collections.abc import Callable, Hashable, Iterable, Iterator, Sequence
from dataclasses import is_dataclass
from fractions import Fraction
from functools import partial
from io import BytesIO
from itertools import islice
from operator import methodcaller
from pathlib import Path
from typing import IO, Any, ClassVar, NamedTuple, Protocol, cast, overload, runtime_checkable

from pydantic import BaseModel, TypeAdapter, ValidationError

from promptpotter.config.paths import short_form
from promptpotter.domain.cycle_index import LineOwners, line_owners, supersede_walk
from promptpotter.domain.cycle_line import (
    CAMPAIGN,
    CAMPAIGN_WALKS,
    CHAIN,
    CYCLE,
    OWN_RECORD,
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
from promptpotter.domain.cycle_state import (
    CYCLE_FACTS,
    CYCLE_INDEX,
    DECLARED,
    GRADED_PASSES,
    OWN_ROUNDS,
    SCREENED,
    STANDING_ROUNDS,
    CycleState,
    LedgerClock,
    LineSaid,
)
from promptpotter.domain.earned_rounds import EarnedRounds
from promptpotter.domain.money_fold import Claimants, Money, MoneyFold
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pass_kinds import IndividualWalk, by_individual
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import CycleMintedRecord
from promptpotter.domain.records.money import Bill, ChargeLine, Hold, Refund
from promptpotter.domain.records.rounds import RoundClosedRecord, stale_file_warning
from promptpotter.domain.round import round_walks
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.scoring import WalkedCell
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.file_kinds import RECORD_TYPE
from promptpotter.infrastructure.store.io import (
    ABSENT,
    Appended,
    FileMark,
    appending,
    checkpoints_of,
    complete_lines,
    drop_checkpoints,
    file_stat,
    held_bytes,
    holds_mark,
    open_bytes_robust,
    read_bytes_optional,
    read_tail,
    stat_optional,
)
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


def _reason(exc: Exception) -> str:
    if isinstance(exc, ValidationError):
        return validation_reason(exc, shown=1)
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
                reason = f"the line at byte {at}: {_reason(exc)}"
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
        raise FileUnreadableError(kind, path=str(path), reason=_reason(exc)) from exc


Signature = tuple[int, int, int]


def file_sig(path: Path) -> Signature | None:
    """THE validator of a file a read stands on: its size moves on every append, where its mtime can
    stand within one tick of a coarse clock (Windows') and serve a spurious 304."""
    try:
        st = file_stat(path)
    except FileNotFoundError:
        return None
    return st.st_ino, st.st_size, st.st_mtime_ns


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


def ledger_record[R](
    validate: Callable[[bytes], R], raw: bytes, *, ledger: Path, offset: int, kind: FileKind = FileKind.LEDGER
) -> R | None:
    """Every line-file reader's one policy: a line it cannot take refuses the read, as its *kind*."""
    if not raw.strip():
        return None
    try:
        return validate(raw)
    except ValueError as exc:
        raise _refusal(ledger, offset, _reason(exc), kind) from exc


def feed_fold[T](fold: _Feeds[T], record: T, *, ledger: Path, offset: int, kind: FileKind = FileKind.LEDGER) -> None:
    """A fold that cannot take a line refuses as a line no model takes does: a writer's checkout and a
    refold then fail at one offset, where folding past it would serve a value missing that line."""
    try:
        fold.feed(record)
    except Exception as exc:
        reason = f"{type(fold).__name__} cannot fold it: {_reason(exc)}"
        raise _refusal(ledger, offset, reason, kind) from exc


logger = logging.getLogger(__name__)

# What a process keeps of what it read: one weight over each line file's tail, by the bytes it read of it and never past
# `TAIL_MAX_BYTES`, so no one file's age empties the rest, and each answer, by its own bytes (`ANSWER_BYTES` where it does
# not pickle).
KEPT_MAX_BYTES = 64 << 20
TAIL_MAX_BYTES = KEPT_MAX_BYTES // 4
ANSWER_BYTES = 32 << 10
# How many lines a cold read folds at most past a file's checkpoint (`_CheckpointedTail`): so many, or in a longer file so
# small a share of it, since a fold's filing costs what the file's age made of it and an append must not pay for that.
CHECKPOINT_EVERY_LINES = 500
CHECKPOINT_EVERY_SHARE = 16
PREFIXES_MAX = 16
# How many of the reads a ledger was last asked its tail answers as it leaves (`LedgerIndex.asked`).
ASKS_MAX = 64


class _Answer(NamedTuple):
    """It stands while its files' signature does, whatever of their content is still held."""

    sig: Hashable
    # The reply store's signature it awaits a reply under; ``None`` where it awaits none.
    awaited: Hashable
    value: Any
    size: int


# Guards the three dicts below, only while one moves: never a file.
_KEPT_LOCK = threading.Lock()
# The last used last: a tail at its key, its path or (path, fold); an answer at its own (`read_fold`, `derived`).
_KEPT: OrderedDict[Hashable, _LineTail | _Answer] = OrderedDict()
# Every tail any holder still has, kept or not: a key has one tail while one lives, so what a holder joins to its tail
# (a projection) is on the tail the next append is given.
_LIVING: weakref.WeakValueDictionary[Hashable, _LineTail] = weakref.WeakValueDictionary()
# Each file's tails this process holds, which its appends feed (`Log.append`): a tuple replaced whole under the lock,
# so an append reads it with no lock; held weakly, so a tail its holder dropped is fed no more.
_FED: dict[Path, tuple[weakref.ref[_LineTail], ...]] = {}


def _tail_at[I: _LineTail](key: Hashable, make: Callable[[], I]) -> I:
    """The tail at *key*, a cold one made outside `_KEPT_LOCK` (its checkpoint's load, its code's hash) and the first
    made kept."""
    with _KEPT_LOCK:
        held = _LIVING.get(key)
    made = make() if held is None else held
    with _KEPT_LOCK:
        tail = _LIVING.setdefault(key, made)
        _KEPT[key] = tail
        _KEPT.move_to_end(key)
        if tail is made and held is None:
            _fed_on(made)
    if held is None:
        _lighten()
    return cast("I", tail)


def _lighten() -> None:
    """Past the weight the least used leave, a tail once it laid what it leaves behind (`_LineTail._parting`)."""
    while (tail := _leaving()) is not None:
        try:
            answers = tail._parting()
        except Exception:  # noqa: BLE001 -- another file's reader is waiting: this one is read again at its next ask
            logger.warning("%s left memory with no answer kept", tail._path, exc_info=True)
        else:
            with _KEPT_LOCK:
                _KEPT.update(answers)
        finally:
            tail._lock.__exit__()


def _leaving() -> _LineTail | None:
    """The least used tail past the weight, out of `_KEPT` and its lock taken; ``None`` once what is kept is within it.
    One in use (its lock held, a projection waiting on it) stays, never waited for: this thread may hold it."""
    with _KEPT_LOCK:
        weight = sum(held.size for held in _KEPT.values())
        if weight <= KEPT_MAX_BYTES:
            return None
        for path in [path for path, tails in _FED.items() if all(tail() is None for tail in tails)]:
            del _FED[path]
        for key, held in list(_KEPT.items())[:-1]:
            if isinstance(held, _LineTail) and (held.projects or not held._lock.taken()):
                continue
            del _KEPT[key]
            if isinstance(held, _LineTail):
                return held
            if (weight := weight - held.size) <= KEPT_MAX_BYTES:
                break
    return None


def _fed_on(tail: _LineTail) -> None:
    """Under `_KEPT_LOCK`: *tail* joins its file's fed tails, those gone with their holders leaving."""
    _FED[tail._path] = (*(held for held in _FED.get(tail._path, ()) if held() not in (None, tail)), weakref.ref(tail))


class _LineTail:
    """A line file's folds, its lines past the last byte read fed to its `_Feeder`. A fold's `offset` is the PHYSICAL
    0-based line index: what `CycleEventLog.append` assigns and an SSE `sequence` joins on."""

    def __init__(self, feeder: _Feeder) -> None:
        self._path = feeder.path
        self._lock = _TailLock(self)
        # What its checkpoints file once the lock is released (`_TailLock`).
        self._filing: list[Callable[[], None]] = []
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

    @property
    def projects(self) -> bool:
        """Whether a projection waits on each line it reads."""
        return False

    def _parting(self) -> dict[Hashable, _Answer]:
        """Under the lock, as it leaves memory: what stands in its place."""
        return {}

    def _feed(self, raw: bytes) -> None:
        self._feeder.line(self._lines, raw)

    def _hold_kept(self) -> None:
        """Under the lock, at this process's append (`Log.append`): every fold its checkpoints keep joins, so the
        writer files them all. A read joins only the fold it asks (`LedgerIndex._slot`)."""

    def _rests(self) -> bool:
        """Under the lock: whether no process appends to the file."""
        return False

    def _file(self, *, rested: bool = False) -> None:
        """Under the lock, by a WRITER (this process's append, `file_checkpoints`) or on a file that *rested* (`_rests`),
        never by a read of one another process may be appending to: what its checkpoint files once the lock is released.
        A tail that keeps none files nothing."""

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

    def _take(self, raw: bytes, at: range) -> bool:
        """Under the lock: whether *raw*, appended at *at*, was this tail's next line, now fed. A tail that met its
        file absent takes an append landing at byte 0, the file's first line, its folds restarted on the file as it now
        starts (a fork's mint names its parent), and the inode it landed in marks it: a mark with an inode is a file
        read up to its end, whatever the signature, so a batch's later lines are taken too."""
        sig = file_sig(self._path)
        if self._mark.inode is None and sig is not None and not at.start:
            self._reset()
            self._mark = FileMark(0, sig[0])
        elif self._mark.inode is None or self._mark.end != at.start:
            return False
        self._feed(raw)
        self._lines += 1
        self._mark = FileMark(at.stop, self._mark.inode, raw + b"\n")
        # Another process may have appended past ours already: a stale signature has the next view read it.
        if sig is not None and sig[0] == self._mark.inode and sig[1] == at.stop:
            self._sig = sig
        return True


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


type _Checkpoint = tuple[Any, FileUnreadableError | None, FileMark, int, object]
# One kept fold and its refusal at a round close, the line past it its key (`_CheckpointedTail._cut`).
type _Cut = tuple[Any, FileUnreadableError | None]


def _named(make: Callable[[], Any]) -> str:
    """A kept fold's checkpoint name: a class by its qualified name, a `LastOf` or `EachOf` by its kind and record."""
    if isinstance(make, type):
        return make.__qualname__
    return f"{type(make).__name__}.{cast('LastOf', make).record.__name__}"


_ATOMS = (str, int, float, Fraction, bytes, type(None))


_NAMED_TUPLE = 2
# By type: 1 a frozen model or dataclass, 0 neither, `_NAMED_TUPLE` one whose items decide.
_FROZEN_KIND: dict[type, int] = {}


def _frozen_kind(kind: type) -> int:
    if issubclass(kind, BaseModel):
        return int(bool(kind.model_config.get("frozen")))
    if is_dataclass(kind):
        return int(kind.__dataclass_params__.frozen)  # type: ignore[attr-defined]
    return _NAMED_TUPLE if issubclass(kind, tuple) and hasattr(kind, "_fields") else 0


def _interned(obj: object) -> bool:
    """A value a fold holds and never edits, written once a file and named by its number after: a frozen model or
    dataclass (a ledger record, a value built off one), or a named tuple of atoms and such values."""
    if (frozen := _FROZEN_KIND.get(kind := type(obj))) is None:
        frozen = _FROZEN_KIND[kind] = 0 if isinstance(obj, type) else _frozen_kind(kind)
    if frozen != _NAMED_TUPLE:
        return bool(frozen)
    return all(isinstance(item, _ATOMS) or _interned(item) for item in cast("tuple[object, ...]", obj))


def _intern(number: int, obj: object) -> object:  # noqa: ARG001 -- a name a frame carries, read as `_unpickled`'s
    """Named in an objects frame, resolved by `_unpickled`, which files *obj* under *number*."""
    raise AssertionError("a frame is read through `_unpickled` alone")


def _unpickled(raw: bytes, values: dict[int, object], numbers: dict[int, int], names: set[int]) -> Any:
    """*raw* read against the table *values*, each number it names added to *names*, each value it interns filed in
    *values* and *numbers*."""

    def interned(number: int, obj: object) -> object:
        values[number], numbers[id(obj)] = obj, number
        return obj

    class Reading(pickle.Unpickler):
        def persistent_load(self, number: object) -> object:
            names.add(cast("int", number))
            return values[cast("int", number)]

        def find_class(self, module: str, name: str) -> Any:
            if (module, name) == (__name__, "_intern"):
                return interned
            found = super().find_class(module, name)
            if isinstance(found, type) and issubclass(found, BaseModel) and not found.__pydantic_complete__:
                found.model_rebuild()  # a deferred model met only unpickled serializes by inference: build it here
            return found

    return Reading(BytesIO(raw)).load()


# A frame's kind, the byte before its length: the interned values first written there, a round close's cut, the head.
_OBJECTS, _CUT, _HEAD = b"O", b"C", b"H"


class _Trailer(NamedTuple):
    """The last frame, its length the file's last 8 bytes: what the file is (its epoch, made afresh by each writer that
    found it unreadable or another's, and the code that pickled it), where its head starts (all before it is only ever
    added to), and each cut's frame by its round close."""

    epoch: int
    code: str
    head: int
    cuts: dict[int, tuple[int, int]]


class _Pickled(NamedTuple):
    """A fold state as `_Frames.pickled` pickled it: its bytes, the numbers they name, and its place in this writer's
    order of pickles."""

    raw: bytes
    names: frozenset[int]
    serial: int


def _framed(fh: IO[bytes], kind: bytes, raw: bytes) -> int:
    """*raw* deflated at the fastest level: a fold's values repeat their field names and texts, a third the bytes."""
    packed = zlib.compress(raw, 1)
    fh.write(kind + len(packed).to_bytes(8, "little") + packed)
    return fh.tell()


def _unframed(fh: IO[bytes]) -> tuple[bytes, bytes]:
    kind, size = fh.read(1), int.from_bytes(fh.read(8), "little")
    return kind, zlib.decompress(fh.read(size))


def _read_objects(fh: IO[bytes], to: int, values: dict[int, object], numbers: dict[int, int]) -> None:
    """Every objects frame from *fh*'s place to *to* read into the table: a frame names only values written before it."""
    while fh.tell() < to:
        kind, raw = _unframed(fh)
        if kind == _OBJECTS:
            _unpickled(raw, values, numbers, set())


class _Frames:
    """A checkpoint file's frames, which a write adds to and never rewrites: an interned value (`_interned`) is pickled
    once into an objects frame under a number of this writer's own, and every frame after names it by that number, so a
    round close's cut costs what that close changed plus its folds' containers. The head alone is cut back and
    rewritten at each write. A writer adds only to the epoch it read, where its numbers name values written; one it
    finds unreadable or remade starts the file afresh, every value it holds written again.

    The writer holds the values its last landed head names and those of every state pickled since, no others
    (`_keep`): a value its folds dropped goes, and one met again is numbered and written again. A cut is read into a
    table of its own, gone with the read."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._numbers: dict[int, int] = {}
        self._values: dict[int, object] = {}
        # Numbered and not yet on disk: the next write's objects frame writes them first.
        self._unwritten: dict[int, None] = {}
        self._next = int.from_bytes(os.urandom(4), "little") << 32
        self._epoch: int | None = None
        # The numbers each state pickled since the last landed head names, by its serial; that head's serial.
        self._naming: dict[int, frozenset[int]] = {}
        self._serial = self._landed = 0
        # Guards the numbering, which a fold's pickle under its tail's lock and a write after it both move.
        self._held = threading.RLock()
        # Where this writer's read of the file's frames stopped: frames past it are another writer's.
        self._read = 0

    def _number(self, obj: object) -> int:
        """Under `_held`."""
        if (number := self._numbers.get(id(obj))) is None:
            number, self._next = self._next, self._next + 1
            self._numbers[id(obj)], self._values[number] = number, obj
            self._unwritten[number] = None
        return number

    def _keep(self, names: Iterable[int]) -> None:
        """Under `_held`: every value but those numbered *names* dropped, its number with it in one step, since a
        number keeps its value alive and so its id from naming another."""
        self._values = {number: self._values[number] for number in names if number in self._values}
        self._numbers = {id(obj): number for number, obj in self._values.items()}
        self._unwritten = {number: None for number in self._unwritten if number in self._values}

    def pickled(self, state: object) -> _Pickled:
        """*state* with every interned value in it named by its number."""
        out, names = BytesIO(), set[int]()

        def named(obj: object) -> int | None:
            if (number := self._numbers.get(id(obj))) is None:
                if not _interned(obj):
                    return None
                number = self._number(obj)
            names.add(number)
            return number

        pickler = pickle.Pickler(out, pickle.HIGHEST_PROTOCOL)
        pickler.persistent_id = named  # type: ignore[method-assign]
        with self._held:
            pickler.dump(state)
            self._serial += 1
            self._naming[self._serial] = frozen = frozenset(names)
            return _Pickled(out.getvalue(), frozen, self._serial)

    def _objects(self) -> tuple[bytes, set[int]]:
        """The unwritten values, each written whole where a frame first reaches it, its nested ones before it, and the
        numbers written."""
        frames, written, writing = self, set[int](), set[int]()

        class Writing(pickle.Pickler):
            def persistent_id(self, obj: object) -> int | None:
                # Only an interned value is numbered, and its number keeps it alive: its id names no other.
                if (number := frames._numbers.get(id(obj))) is None or id(obj) in writing:
                    return None
                return None if number in frames._unwritten and number not in written else number

            def reducer_override(self, obj: object) -> Any:
                if not _interned(obj) or id(obj) in writing:
                    return NotImplemented
                written.add(number := frames._number(obj))
                writing.add(id(obj))
                return _intern, (number, obj)

        out = BytesIO()
        with self._held:
            Writing(out, pickle.HIGHEST_PROTOCOL).dump([self._values[number] for number in list(self._unwritten)])
        return out.getvalue(), written

    def loaded(self, raw: bytes, names: set[int] | None = None) -> Any:
        """*raw* read against this writer's table, which its objects frames add to."""
        with self._held:
            return _unpickled(raw, self._values, self._numbers, set() if names is None else names)

    def _read_past(self, fh: IO[bytes], to: int) -> None:
        """Every value written in the frames before *to* past this writer's last read."""
        fh.seek(self._read)
        with self._held:
            _read_objects(fh, to, self._values, self._numbers)
        self._read = max(self._read, to)

    def _trailer(self, fh: IO[bytes]) -> _Trailer | None:
        try:
            fh.seek(-8, os.SEEK_END)
            size = int.from_bytes(fh.read(8), "little")
            fh.seek(-8 - size, os.SEEK_END)
            trailer = _Trailer(*pickle.loads(fh.read(size)))
        except OSError, pickle.UnpicklingError, EOFError, TypeError, ValueError:
            return None
        return trailer if trailer.code == _CODE else None

    def resumed(self) -> tuple[_Checkpoint, list[int]] | None:
        """The head and the cuts' round closes, every value written before them read and those the head names kept."""
        if stat_optional(self.path) is None:
            return None
        with held_bytes(self.path) as fh:
            if (trailer := self._trailer(fh)) is None:
                return None
            self._read_past(fh, trailer.head)
            fh.seek(trailer.head)
            head = self.loaded(_unframed(fh)[1], names := set[int]())
        with self._held:
            self._epoch = trailer.epoch
            self._keep(names)
        return cast("_Checkpoint", head), sorted(trailer.cuts)

    def cut(self, at: int) -> _Cut | None:
        """The cut at round close *at*, read with the objects frames before it into a table of its own; ``None`` once
        the file is remade."""
        if stat_optional(self.path) is None:
            return None
        with held_bytes(self.path) as fh:
            if (trailer := self._trailer(fh)) is None or trailer.epoch != self._epoch or at not in trailer.cuts:
                return None
            fh.seek(0)
            _read_objects(fh, trailer.cuts[at][0], values := dict[int, object](), {})
            return cast("_Cut", _unpickled(_unframed(fh)[1], values, {}, set()))

    def write(self, cuts: list[tuple[int, _Pickled]], head: _Pickled, subject: Path) -> None:
        """*cuts* and *head* after the values they name, whichever write lands first writing every value numbered by
        then; one whose head was pickled before the last landed head's is passed over, as that one stands for it. Only
        while *subject* stands: its dir gone refuses the write (`io.py::_created`), and one landed past its own delete
        goes with its lock, since that delete took its checkpoints before it landed (`io.py::drop_checkpoints`)."""
        try:
            with held_bytes(self.path) as fh:
                if head.serial < self._landed:
                    return
                if (trailer := self._trailer(fh)) is None or trailer.epoch != self._epoch:
                    trailer = _Trailer(int.from_bytes(os.urandom(8), "little"), _CODE, 0, {})
                    with self._held:
                        self._unwritten = dict.fromkeys(self._values)
                else:
                    self._read_past(fh, trailer.head)
                fh.seek(trailer.head)
                fh.truncate()
                kept, at, (objects, written) = dict(trailer.cuts), trailer.head, self._objects()
                if written:
                    at = _framed(fh, _OBJECTS, objects)
                for close, cut in cuts:
                    if close not in kept:
                        kept[close] = (at, at := _framed(fh, _CUT, cut.raw))
                _framed(fh, _HEAD, head.raw)
                tail = pickle.dumps(tuple(_Trailer(trailer.epoch, _CODE, at, kept)))
                fh.write(tail + len(tail).to_bytes(8, "little"))
                with self._held:
                    self._epoch, self._read, self._landed = trailer.epoch, at, head.serial
                    for number in written:
                        self._unwritten.pop(number, None)
                    self._naming = {serial: names for serial, names in self._naming.items() if serial > head.serial}
                    self._keep(head.names.union(*self._naming.values()))
        except OSError, NotFoundError:
            # A cache: its fault stops no append, and a home that takes no checkpoint is its probe's to report
            # (`application/health.py::probes`).
            return
        if not subject.exists():
            drop_checkpoints(subject)


class _Caught(NamedTuple):
    """Folds caught up with no lock held (`_CheckpointedTail._caught_up`): each standing at *lines*, *mark* the file's
    last line read, the checkpoints those resumed came from, and the round closes folded on the way, pickled."""

    folds: dict[_Maker, Any]
    refused: dict[_Maker, FileUnreadableError]
    mark: FileMark
    lines: int
    resumed: dict[_Maker, tuple[_Checkpoint, list[int]]]
    closes: list[tuple[_Maker, int, _Pickled]]


class _CheckpointedTail(_LineTail):
    """A line file's tail, each of whose *kept* folds a cold process resumes from that fold's OWN checkpoint when the
    fold is asked (`_open`), filed by the subject alone (its directory's path under its home, `io.py::checkpoints_of`,
    which its delete takes, its name and the fold's, `_named`): the fold at a `FileMark`, which the file proves it still
    holds at the read (`io.py::holds_mark`: the line ending at that offset, never an inode, which a copy of the home does
    not keep, or a clock), or it is read whole. A WRITER files it, never a read: the process that appends, as
    `CHECKPOINT_EVERY_LINES` says and at each round close, and the sweep and a tail's own leaving, for a file this
    process read and no process appends to (`file_checkpoints`, `_parting`). The next head replaces the last in place, so a
    cold read folds fewer lines than that past it; no line of the file is cut. Before the head, the file keeps the fold
    at each round close (`_cut`), read alone where a cut starts, each added once (`_Frames`). Only this process's code
    writes the home's cache, so its pickle is trusted; one that does not load or was folded by other code is refolded
    and overwritten."""

    def __init__(self, feeder: _Feeder, kept: Iterable[_Maker]) -> None:
        feeder.at_close = self._closed
        self._kept = frozenset(kept)
        # Beside the file's own name, never a directory spelled as the file: a glob for it finds no checkpoint.
        filed = checkpoints_of(feeder.path.parent)
        self._frames: dict[_Maker, _Frames] = (
            {}
            if filed is None
            else {make: _Frames(filed / f"{feeder.path.name}.{_named(make)}.pickle") for make in self._kept}
        )
        super().__init__(feeder)

    def _resumed(self, make: _Maker) -> tuple[_Checkpoint, list[int]] | None:
        if (frames := self._frames.get(make)) is None:
            return None
        try:
            return frames.resumed()
        except Exception:  # noqa: BLE001 -- a cache that does not load is refolded
            logger.warning("fold checkpoint %s does not load; refolding", frames.path, exc_info=True)
            return None

    def _start(self, make: _Maker) -> Any:  # noqa: ARG002 -- `LedgerIndex` starts `CycleState` at a fork's cut
        """What *make* starts from, which rides its checkpoint beside it."""
        return None

    def _resume(self, make: _Maker, start: object) -> None:
        """*make*'s start, read off its checkpoint."""

    def _reset(self) -> None:
        super()._reset()
        # The line each kept fold was last filed or resumed at.
        self._filed: dict[_Maker, int] = {}
        # The round closes each fold's file keeps, and those folded since it was written, pickled as they stood.
        self._cuts: dict[_Maker, list[int]] = {}
        self._pending: dict[_Maker, list[tuple[int, _Pickled]]] = {}

    def _open(self, makes: Iterable[_Maker]) -> None:
        """Under the lock: each of *makes* this tail does not hold caught up and joined at once (`_hold_kept`)."""
        self._seat(self._caught_up(makes))

    def _caught_up(self, makes: Iterable[_Maker]) -> list[_Caught]:
        """Each of *makes* this tail does not hold, folded to the file's end with no lock held: resumed from its own
        checkpoint and folded on from that mark, or folded from line 0. Folds resumed at one mark fold on together, and
        the fresh ones together from line 0, so a line is parsed once per group."""
        joining = [make for make in dict.fromkeys(makes) if make not in self._feeder.folds]
        at: dict[tuple[FileMark, int], dict[_Maker, tuple[_Checkpoint, list[int]]]] = {}
        for make in joining:
            if (resumed := self._resumed(make)) is not None:
                at.setdefault((resumed[0][2], resumed[0][3]), {})[make] = resumed
        caught = []
        for (mark, lines), resumed_at in at.items():
            folds = {make: value for make, ((value, *_), _) in resumed_at.items()}
            refused = {make: c[1] for make, (c, _) in resumed_at.items() if c[1] is not None}
            if (group := self._folded_on(_Caught(folds, refused, mark, lines, resumed_at, []))) is not None:
                caught.append(group)
        if fresh := [make for make in joining if not any(make in group.folds for group in caught)]:
            group = _Caught({make: self._started(make) for make in fresh}, {}, ABSENT, 0, {}, [])
            caught.append(cast("_Caught", self._folded_on(group)))
        return caught

    def _folded_on(self, group: _Caught) -> _Caught | None:
        """*group* fed every complete line past its mark, each round close it folds pickled as it stood (`_closed`);
        ``None`` where the file no longer holds its mark."""
        joiner = _Feeder(
            self._path, group.folds, self._feeder.kind, lambda f, at: group.closes.extend(self._cuts_at(f, at))
        )
        joiner.refused.update(group.refused)
        mark, lines = group.mark, group.lines
        try:
            with open_bytes_robust(self._path) as fh:
                if not holds_mark(fh, mark):
                    return None
                fh.seek(mark.end)
                for raw in complete_lines(fh):
                    joiner.line(lines, raw)
                    mark, lines = FileMark(mark.end + len(raw), None, raw), lines + 1
        except FileNotFoundError:
            if lines:
                return None
        return group._replace(refused=joiner.refused, mark=mark, lines=lines)

    def _seat(self, caught: list[_Caught]) -> None:
        """Under the lock: each caught-up group joins at the line this tail stands at, folding only the lines landed
        since its catch-up. A tail that has read nothing stands where the largest group stands."""
        held = self._feeder.folds
        caught = [group for group in caught if not group.folds.keys() & held.keys()]
        if caught and not held and self._mark == ABSENT and not self.projects:
            group = max(caught, key=lambda group: len(group.folds))
            caught.remove(group)
            self._mark, self._lines = group.mark, group.lines
            self._feeder = self._held_from(group)
        # A whole read restarts every held fold, adopted ones included: those held are read after it.
        self._refresh()
        held = self._feeder.folds
        for group in caught:
            if group.lines > self._lines or not self._fold_from(
                joiner := self._held_from(group), group.mark, group.lines
            ):
                # The file was rewritten under the catch-up: these folds read it whole.
                for make in group.folds:
                    self._pending.pop(make, None)
                started = {make: self._started(make) for make in group.folds}
                self._fold_from(joiner := self._held_from(_Caught(started, {}, ABSENT, 0, {}, [])), ABSENT, 0)
            self._feeder = _Feeder(
                self._path, held | joiner.folds, self._feeder.kind, self._closed, self._feeder.refused | joiner.refused
            )
            held = self._feeder.folds

    def _held_from(self, group: _Caught) -> _Feeder:
        """Under the lock: a feeder of *group*'s folds, each resumed one's filing and start as its checkpoint holds
        them and the closes its catch-up folded riding their next write."""
        for make in group.folds:
            if (resumed := group.resumed.get(make)) is None:
                self._filed.pop(make, None)
                self._cuts.pop(make, None)
                continue
            (*_, lines, start), self._cuts[make] = resumed
            self._filed[make] = lines
            self._resume(make, start)
        for make, offset, pickled in group.closes:
            self._pending.setdefault(make, []).append((offset, pickled))
        return _Feeder(self._path, dict(group.folds), self._feeder.kind, self._closed, dict(group.refused))

    def _hold_kept(self) -> None:
        if not self._kept <= self._feeder.folds.keys():
            self._open(self._kept)

    def ready(self) -> None:
        """For a WRITER about to append: every fold its append holds (`_hold_kept`) read up to now with no lock held, and
        what that append would file filed, so it takes the lines landed since alone."""
        caught = self._caught_up(self._kept)
        with self._lock:
            self._seat(caught)
            self._file()

    def _fold_from(self, joiner: _Feeder, mark: FileMark, since: int) -> bool:
        """*joiner* fed the file's lines from *mark*, line *since*, up to the line this tail stands at; ``False`` where
        the file no longer holds *mark*."""
        try:
            with open_bytes_robust(self._path) as fh:
                if not holds_mark(fh, mark):
                    return False
                fh.seek(mark.end)
                for offset, raw in enumerate(islice(complete_lines(fh), self._lines - since), start=since):
                    joiner.line(offset, raw)
        except FileNotFoundError:
            return not since
        return True

    def _closed(self, feeder: _Feeder, offset: int) -> None:
        """A round close fed to *feeder*: each kept fold it holds, pickled as it stands, rides that fold's next write."""
        for make, at, pickled in self._cuts_at(feeder, offset):
            self._pending.setdefault(make, []).append((at, pickled))

    def _cuts_at(self, feeder: _Feeder, offset: int) -> list[tuple[_Maker, int, _Pickled]]:
        """Each kept fold *feeder* holds at the round close it was fed at *offset*, pickled as it stands."""
        return [
            (make, offset + 1, frames.pickled((feeder.folds[make], feeder.refused.get(make))))
            for make in self._kept & feeder.folds.keys()
            if (frames := self._frames.get(make)) is not None
        ]

    def _due(self, *, rested: bool) -> list[tuple[_Maker, _Frames]]:
        every = 1 if rested else max(CHECKPOINT_EVERY_LINES, self._lines // CHECKPOINT_EVERY_SHARE)
        return [
            (make, frames)
            for make in self._kept & self._feeder.folds.keys()
            if (frames := self._frames.get(make)) is not None
            and (self._lines - self._filed.get(make, 0) >= every or self._pending.get(make))
        ]

    def _file(self, *, rested: bool = False) -> None:
        """Under the lock: each kept fold that took the lines a filing waits for since its last, any in a file that
        *rested*, or a round close, pickled as it stands with the closes pickled since, added to its file once the lock
        is released (`_TailLock`)."""
        for make, frames in self._due(rested=rested):
            # Its mark names no inode: a copy of the home keeps every byte and no inode (`io.py::holds_mark`).
            value, refusal = self._feeder.folds[make], self._feeder.refused.get(make)
            head: _Checkpoint = (value, refusal, self._mark._replace(inode=None), self._lines, self._start(make))
            try:
                data = frames.pickled(head)
            except (pickle.PicklingError, TypeError, AttributeError) as exc:
                logger.warning("fold checkpoint %s not pickled: %s", frames.path, exc)
            else:
                pending = self._pending.pop(make, [])
                self._filing.append(partial(frames.write, pending, data, self._path))
                self._cuts[make] = sorted({*self._cuts.get(make, ()), *(at for at, _ in pending)})
            self._filed[make] = self._lines

    def _cut(self, fold: _Maker, until: int) -> tuple[int, Any] | None:
        """*fold* at the nearest round close at or below *until* its checkpoint keeps, and the line past it."""
        pending = dict(self._pending.get(fold, ()))
        if (frames := self._frames.get(fold)) is None or (
            at := max((a for a in (*self._cuts.get(fold, ()), *pending) if a <= until), default=None)
        ) is None:
            return None
        try:
            cut = frames.cut(at) if at not in pending else frames.loaded(pending[at].raw)
        except KeyError, pickle.UnpicklingError, EOFError, OSError, zlib.error:
            logger.warning("fold checkpoint %s: the cut at %d does not read; folding below it", frames.path, at)
            return None
        if cut is None:
            return None
        value, refusal = cut
        if refusal is not None:
            raise refusal.with_traceback(None)
        return at, value


class _TailLock:
    """A tail's lock: the checkpoint its holder pickled is written once it is released, so no read or append of the
    file waits on that write."""

    def __init__(self, tail: _LineTail) -> None:
        self._held, self._tail = threading.Lock(), tail

    def __enter__(self) -> None:
        self._held.acquire()

    def taken(self) -> bool:
        """Entered if no one holds it."""
        return self._held.acquire(blocking=False)

    def __exit__(self, *_: object) -> None:
        filing, self._tail._filing = self._tail._filing, []
        self._held.release()
        for write in filing:
            write()


type _Make = Callable[[], LedgerFold[Any, Any]]
# What a `_Feeder` holds a fold by: a ledger fold's or a line fold's maker.
type _Maker = Callable[[], Any]


class _FoldRead(NamedTuple):
    """One read of a ledger as its readers repeat it."""

    fold: Callable[[], Any]
    until: int | None
    read: Callable[[Any], Any]


_MINT_KIND = CycleMintedRecord.model_fields["record_type"].default.encode()


class Log[R]:
    """The appender of each append-only file a decision is read off (`CycleEventLog`, `CommandLog`, `ChargeBook`,
    `BoxLog`, the archive, the ruler, bank labels and cuts, consent); one shown and decided on by nothing (notices,
    audits) or pruned by a rewrite (visits) keeps `io.py::append_jsonl`, whose spelling `model_line` is. *encode*
    is the row adapter, as the log's reader reads a line back. A batch is one locked write, landing past the torn tail
    `io.py::appending` cuts; *check* runs under that lock, so what it raises refuses the rows inside the write; and a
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
        with appending(self.path, durable=durable) as put:
            if not (lines := tuple(map(self._encode, make()))):
                return Appended((), range(0))
            appended = Appended(lines, put(b"\n".join(lines)))
        for held in _FED.get(self.path, ()):
            if (tail := held()) is None:
                continue
            with tail._lock:
                for raw, at in appended.each():
                    if not tail._take(raw, at):
                        break
                tail._hold_kept()
                tail._file()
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
        at_close: Callable[[_Feeder, int], None] | None = None,
        refused: dict[_Maker, FileUnreadableError] | None = None,
    ) -> None:
        self.path = path
        self.folds = folds
        self.kind = kind
        # Told each round close this feeder folded, once its folds took it (`_CheckpointedTail._closed`).
        self.at_close = at_close
        ledger_folds = folds.values() if kind is FileKind.LEDGER else ()
        self._models = {
            model.model_fields["record_type"].default.encode(): model for fold in ledger_folds for model in fold.records
        }
        self._placed = [fold for fold in folds.values() if isinstance(fold, Positioned)]
        # The refusal blocking each fold, by its maker: no line feeds that fold after it.
        self.refused: dict[_Maker, FileUnreadableError] = {} if refused is None else refused

    def restarted(self, started: Callable[[_Maker], Any]) -> _Feeder:
        """These folds, each as *started* makes it, no line read and none refused."""
        return _Feeder(self.path, {make: started(make) for make in self.folds}, self.kind, self.at_close)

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
            if self.at_close is not None and model is RoundClosedRecord:
                self.at_close(self, offset)

    def _feed(self, offset: int, raw: bytes, parse: Callable[[bytes], Any], readers: list[_Maker]) -> None:
        """*raw* parsed once for its *readers* no earlier line blocked, then fed to each."""
        if not (open_readers := [make for make in readers if make not in self.refused]):
            return
        try:
            record = parse(raw)
        except ValueError as exc:
            blocked = ", ".join(sorted({type(self.folds[make]).__name__ for make in open_readers}))
            refusal = _refusal(self.path, offset, f"{_reason(exc)}; it blocks {blocked}", self.kind)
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


class LedgerIndex(_CheckpointedTail):
    """ONE per ledger, holding each fold a read asks of it, and every screened fold the roster declares once this
    process appends to it (`_hold_kept`), so the writer files them all: a line is screened and validated once per
    fold held. A projection, or a fold the roster does not declare, holds a slot in its own ledger's index alone,
    seeded with a fork's parent at its cut. Its projections are fed outside its lock, so one may view this index
    while it is fed."""

    # Every fold a reader declares (`readers`), whichever index it is read on.
    _readers: ClassVar[list[type[Any] | LastOf | EachOf[Any]]] = []
    # The declared folds that write nothing: every index folds them together.
    _screened: ClassVar[list[_Make]] = []

    @classmethod
    def readers(cls, *folds: type[Any] | LastOf | EachOf[Any]) -> None:
        """The roster every reader of a ledger declares its folds on, a `Projection` by subclassing."""
        with _KEPT_LOCK:
            cls._readers.extend(fold for fold in folds if fold not in cls._readers)
            cls._screened.extend(fold for fold in folds if not hasattr(fold, "drain") and fold not in cls._screened)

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
        # Each fold's one catch-up in flight, by its maker (`_catch_up`).
        self._catching: dict[_Make, threading.Lock] = {}
        # What its readers ask, the last asked last, each answered as it leaves (`_parting`).
        self._asks: OrderedDict[_FoldRead, None] = OrderedDict()
        # Its checkpoints keep the screened folds alone: a projection or an undeclared fold is its reader's.
        super().__init__(_Feeder(path, {}), self._screened)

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
        *_, (raw, at) = appended.each()
        with self._lock:
            if not self._take(raw, at):
                self._refresh()
            self._file()
            offset = self._lines - 1
            if self._mark.end > at.stop:
                with open(self._path, "rb") as fh:
                    fh.seek(at.stop)
                    offset -= fh.read(self._mark.end - at.stop).count(b"\n")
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
        self._chain: CycleState | None | object = _UNREAD
        super()._reset()
        self._prefixes: OrderedDict[tuple[_Make, int], LedgerFold[Any, Any]] = OrderedDict()

    def _started(self, make: _Maker) -> Any:
        return _fresh(make, self._start(cast("_Make", make)))

    def _resume(self, make: _Maker, start: object) -> None:
        if make is CycleState:
            self._chain = start

    def _start(self, fold: _Maker) -> LedgerFold[Any, Any] | None:
        """`CycleState`'s start, its chain's state at a fork's cut; every other fold starts empty."""
        if fold is not CycleState:
            return None
        if self._chain is _UNREAD:
            self._chain = _parent_state(self._path)
        return cast("CycleState | None", self._chain)

    @overload
    def view[V](self, fold: Callable[[], LedgerFold[Any, V]], until: int | None = None) -> V: ...
    @overload
    def view[F, T](self, fold: Callable[[], F], until: int | None = None, *, read: Callable[[F], T]) -> T: ...
    def view(
        self, fold: Callable[[], Any], until: int | None = None, *, read: Callable[[Any], Any] = methodcaller("value")
    ) -> Any:
        self._catch_up(fold)
        with self._lock:
            return read(self._slot(fold, until))

    def asked(self, ask: _FoldRead) -> Any:
        """`view`, by a reader that asks the same again: answered off this ledger's signature once its tail left
        (`_parting`)."""
        self._catch_up(ask.fold)
        with self._lock:
            self._asks[ask] = None
            self._asks.move_to_end(ask)
            while len(self._asks) > ASKS_MAX:
                self._asks.popitem(last=False)
            return ask.read(self._slot(ask.fold, ask.until))

    def _rests(self) -> bool:
        """A cycle's ledger whose last declaration is its stop, read to its end."""
        if not self._due(rested=True) or self._sig is None or self._sig != file_sig(self._path):
            return False
        try:
            declared = folded(self._path, DECLARED.fold, start=None, until=self._lines).value()
        except FileUnreadableError:
            return False
        return declared.last is not None and declared.last.stop_reading(None) is not None

    def _parting(self) -> dict[Hashable, _Answer]:
        """A finished ledger has no writer left to file its checkpoints, so they are filed here; each read asked of it
        is answered as it stands, a prefix's while one is held."""
        if self._rests():
            self._file(rested=True)
        answers: dict[Hashable, _Answer] = {}
        for ask in self._asks if self._sig is not None else ():
            head = ask.until is None or ask.until >= self._lines
            held = self._feeder.folds.get(ask.fold) if head else self._prefixes.get((ask.fold, cast("int", ask.until)))
            if held is None or (head and ask.fold in self._feeder.refused):
                continue
            try:
                raw = pickle.dumps(ask.read(held), pickle.HIGHEST_PROTOCOL)
            except (pickle.PicklingError, TypeError, AttributeError) as exc:
                logger.warning("%s: an answer not pickled: %s", self._path, exc)
                continue
            answers[self._path, ask] = _Answer(self._sig, None, raw, len(raw))
        return answers

    def live[F: LedgerFold[Any, Any]](self, fold: Callable[[], F], until: int | None = None) -> F:
        """The fold itself, no snapshot taken: to the end, the slot fed on past this call (a field
        held off it reads each line as it lands); to *until*, a prefix never fed again."""
        self._catch_up(fold)
        with self._lock:
            return cast("F", self._slot(fold, until))

    def bank(self, until: int | None, book: Money) -> None:
        """The money fold to *until*: its usage lines *book* prices banked at their price (`MoneyFold.bank`): the
        checkpoint next due carries them priced, and none is due for them alone, since a cold read prices them off the
        book again."""
        self._catch_up(MoneyFold)
        with self._lock:
            cast("MoneyFold", self._slot(MoneyFold, until)).bank(book)

    def _slot(self, fold: _Make, until: int | None) -> LedgerFold[Any, Any]:
        self._open([fold])
        if until is None or until >= self._lines:
            self._feeder.vouch(fold)
            return cast("LedgerFold[Any, Any]", self._feeder.folds[fold])
        return self._prefix(fold, until)

    def _catch_up(self, fold: _Make) -> None:
        """A fold this index does not hold, caught up outside its lock, so no read of another fold waits on it, and
        joined under it; two asks of it share the one catch-up."""
        if fold in self._feeder.folds:
            return
        with _KEPT_LOCK:
            catching = self._catching.setdefault(fold, threading.Lock())
        with catching:
            if fold not in self._feeder.folds:
                caught = self._caught_up([fold])
                with self._lock:
                    self._seat(caught)

    def _seat(self, caught: list[_Caught]) -> None:
        held = set(self._feeder.folds)
        super()._seat(caught)
        for stale in [key for key in self._prefixes if key[0] not in held and key[0] in self._feeder.folds]:
            del self._prefixes[stale]

    def _prefix(self, fold: _Make, until: int) -> LedgerFold[Any, Any]:
        held = self._prefixes.pop((fold, until), None)
        if held is None:
            # The nearest prefix kept below *until*, or round close the checkpoint keeps, starts it: a cut folds only
            # the lines past that one.
            since = max((at for make, at in self._prefixes if make is fold and at < until), default=0)
            start = self._prefixes[fold, since] if since else self._start(fold)
            if (cut := self._cut(fold, until)) is not None and cut[0] > since:
                since, start = cut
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


def _code_key() -> str:
    """The code this process folds with: the package's source (the folds, the records they read, the feeder whose
    refusals a checkpoint pickles), hashed ONCE as this module imports, before any fold is filed, and never read off
    the disk again, which a checkout may have moved under the running process since."""
    package = Path(__file__).parents[2]
    return hashlib.sha256(b"".join(source.read_bytes() for source in sorted(package.rglob("*.py")))).hexdigest()


_CODE = _code_key()


_UNREAD = object()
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


def _parent_state(ledger: Path) -> CycleState | None:
    """The state a fork's ledger starts from: its parent's at the cut, `CycleState.forked`."""
    cycle_dir = CycleLayout.of_ledger(ledger).cycle_dir
    minted = _first_mint(ledger)
    parent = None if minted is None else minted.parent_cycle_dir(cycle_dir)
    if minted is None or parent is None:
        return None
    cut = minted.forked_at_offset
    assert cut is not None
    starting: set[str] = _STARTING.__dict__.setdefault("dirs", set())
    try:
        _on_chain(starting, cycle_dir, parent)
        index = LedgerIndex.of(CycleLayout(parent).ledger)
        return index.view(CycleState, cut, read=CycleState.forked)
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


def read_line[V, L](at: Path, line: Line[V, L], *, moment: Moment | None = None) -> L:
    """THE read of a line: *at* is its scope's subject, cut at *moment*."""
    held = line.start()
    for span, own in read_spans(at, line, moment=moment):
        held = line.then(held, own, span.named)
    return held


def read_spans[V](at: Path, line: Line[V, Any], *, moment: Moment | None = None) -> Iterator[tuple[LedgerSpan, V]]:
    """Each ledger *line* reads for *at*, cut at *moment*, and its own read, made as it is reached."""
    spans = scope_spans(line.over, at)
    if moment is not None:
        spans = moment.spans(spans)
    for span in spans:
        yield span, read_fold(span, line.fold, line.read)


def read_fold[F, T](span: LedgerSpan, fold: Callable[[], F], read: Callable[[F], T]) -> T:
    """THE read of a ledger's part, by a *fold* and a *read* that are the same objects at every ask: the answer its
    tail left while the file has not moved since, else its tail's."""
    ask = _FoldRead(fold, span.until, read)
    with _KEPT_LOCK:
        if (left := _KEPT.get(key := (span.path, ask))) is not None:
            _KEPT.move_to_end(key)
    if isinstance(left, _Answer) and left.sig == file_sig(span.path):
        return cast("T", pickle.loads(left.value))
    return cast("T", LedgerIndex.of(span.path).asked(ask))


_MINTED = last(CycleMintedRecord, CYCLE)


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
        for path, until, _ in fork_chain(cycle_dir):
            if path.is_file():
                held = widest.get(path, 0)
                widest[path] = None if until is None or held is None else max(held, until)
    return [LedgerSpan(path, until) for path, until in widest.items()]


def supersede_line(cycle_dir: Path, moment: Moment | None = None) -> list[Path]:
    """*cycle_dir*, then each fork its line moved to (`cycle_index.py::supersede_walk`), as of *moment*."""
    walk = supersede_walk(cycle_dir.name, lambda at: read_line(cycle_dir.parent / at, CYCLE_INDEX, moment=moment))
    return [cycle_dir.parent / cycle_id for cycle_id in (cycle_dir.name, *walk.ahead)]


def _own_record(cycle_dir: Path) -> list[LedgerSpan]:
    minted = read_line(cycle_dir, CYCLE_FACTS).minted
    return fork_chain(cycle_dir) if minted is not None and minted.cut_from_another_tree else _own_ledger(cycle_dir)


# Each scope's resolver, by the name a line carries.
_SCOPES: dict[str, Callable[[Path], list[LedgerSpan]]] = {
    CYCLE.name: _own_ledger,
    CHAIN.name: fork_chain,
    CAMPAIGN.name: lambda root: [LedgerSpan(p) for p in cycle_ledgers(root)],
    CAMPAIGN_WALKS.name: _widest_walks,
    SUPERSEDE_LINE.name: lambda d: [LedgerSpan(CycleLayout(p).ledger) for p in supersede_line(d)],
    OWN_RECORD.name: _own_record,
}


def enclosed_spans(span: LedgerSpan) -> list[LedgerSpan]:
    """The L4 inner cycles' ledgers of *span*'s cycle, each cut at the instant *span* is."""
    inner = inner_cycle_ledgers(span.path)
    if span.until is None or not inner:
        return [LedgerSpan(ledger, enclosed=True) for ledger in inner]
    if span.until == 0:
        return [LedgerSpan(ledger, 0, enclosed=True) for ledger in inner]
    cut = Moment(span.path, span.until - 1)
    return [cut.span(ledger)._replace(enclosed=True) for ledger in inner]


def scope_spans(scope: LineScope, at: Path) -> list[LedgerSpan]:
    """The ledgers *scope* names for its subject *at*, each followed by its L4 inner cycles' where it encloses."""
    spans = _SCOPES[scope.name](at)
    if not scope.enclosing:
        return spans
    return [one for span in spans for one in (span, *enclosed_spans(span))]


def line_walks(cycle_dir: Path, *, moment: Moment | None) -> dict[str, list[IndividualWalk[WalkedCell]]]:
    standing = read_line(cycle_dir, STANDING_ROUNDS, moment=moment)
    closed = standing.rounds
    walks = [walk for held in closed.values() for walk in held.walks()]
    # Per round: one individual walked in two open rounds is two walks.
    open_rounds: dict[int, dict[ArmKey, list[WalkedCell]]] = {}
    for (round_num, key), fold in standing.arms.items():
        if round_num not in closed and (cells := fold.rows.addresses()):
            open_rounds.setdefault(round_num, {})[key] = cells
    walks += [walk for arms in open_rounds.values() for walk in round_walks(arms)]
    # A close files its arms' rows alone: every pass beside them stands on its own records.
    walks += [
        IndividualWalk(individual_id, frozenset({role}), taken.addresses())
        for (_, individual_id, role), taken in standing.passes.items()
    ]
    # The whole chain: a fork inherits its parent's verify CELLS, though not its assurance.
    walks += [
        view.verification.walk()
        for view in read_line(cycle_dir, GRADED_PASSES, moment=moment)
        if view.verification.kind == MeasurementRole.VERIFY
    ]
    return by_individual(walks)


def money_on(subject: Path, until: int | None = None) -> Money:
    """*subject* is a ledger, or an account's charge book (`ChargeBook.path`)."""
    return LedgerIndex.of(subject).view(MoneyFold, until)


_CHARGE_LINE: TypeAdapter[ChargeLine] = TypeAdapter(ChargeLine)


def charge_book_fold(raw: bytes) -> Money:
    """A charge book's bytes, folded as `money_on` folds the file: what proves one at a landing
    (`data_root.py::Folded`). A settle another writer's line split refuses, which a book written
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
    """*path*'s *fold*, one tail per (file, fold) fed from the last byte it read, a cold one from its
    checkpoint (`_CheckpointedTail`): a line file is no ledger, so its folds share no screened index."""
    tail = _tail_at((path, fold), lambda: _CheckpointedTail(_Feeder(path, {}, fold.kind), {fold}))
    with tail._lock:
        tail._open([fold])
        tail._feeder.vouch(fold)
        return cast("LineFold[V]", tail._feeder.folds[fold]).value()


def file_checkpoints() -> None:
    """Each tail this process holds files what an append to it would file now, a finished run's ledger all it folded
    past its last filing: once the code that folded it moved, it has no other writer than the sweep's step
    (`reaper.py::sweep`) and its own leaving (`LedgerIndex._parting`)."""
    with _KEPT_LOCK:
        held = [tail for tail in _KEPT.values() if isinstance(tail, _LineTail)]
    for tail in held:
        with tail._lock:
            tail._file(rested=tail._rests())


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

    def spans(self, chain: Sequence[LedgerSpan]) -> list[LedgerSpan]:
        out: list[LedgerSpan] = []
        for held in chain:
            then = self.span(held.path).until
            assert then is not None
            out.append(held._replace(until=then if held.until is None else min(held.until, then)))
        return out


def derived[T](
    key: tuple[Hashable, ...],
    *,
    of: Iterable[Path],
    compute: Callable[[], T],
    sig: Hashable = None,
    awaits: Callable[[T], bool] = lambda _: False,
    replies: Callable[[], Hashable] = lambda: None,
) -> T:
    """The answer is shared between callers, so read-only; *compute* runs outside the lock and may run twice. It stands
    on the files *of*, signed by *sig*, else by the files themselves, and is kept by its own weight, none of their
    content with it. One that *awaits* a reply is kept under the reply store's signature too (*replies*), the one thing
    that moves when its reply lands."""
    of = tuple(of)
    signed = (of, *(map(file_sig, of) if sig is None else (sig,)))
    at = ("derived", key)
    with _KEPT_LOCK:
        if (hit := _KEPT.get(at)) is not None:
            _KEPT.move_to_end(at)
    if isinstance(hit, _Answer) and hit.sig == signed and (hit.awaited is None or hit.awaited == replies()):
        return cast("T", hit.value)
    asked = replies()
    value = compute()
    try:
        size = len(pickle.dumps(value, pickle.HIGHEST_PROTOCOL))
    except Exception:  # noqa: BLE001 -- whatever a value's own pickling raises
        size = ANSWER_BYTES
    with _KEPT_LOCK:
        _KEPT[at] = _Answer(signed, asked if awaits(value) else None, value, size)
        _KEPT.move_to_end(at)
    _lighten()
    return value


LedgerIndex.readers(*SCREENED, EarnedRounds, MoneyFold, Claimants)


def fork_line_owners(cycle_dir: Path, moment: Moment | None = None) -> LineOwners[LedgerSpan]:
    """`line_owners` over *cycle_dir*'s fork chain as its ledgers stand at *moment*: each parent
    as of its child's cut, so an owner is its ledger under that bound."""
    ledger = CycleLayout(cycle_dir).ledger
    own = read_line(cycle_dir, OWN_ROUNDS, moment=moment)
    minted = read_line(cycle_dir, CYCLE_FACTS, moment=moment).minted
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
