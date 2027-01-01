"""One file read whole or line by line, and the tails and answers a process keeps of what it read; it names no record
type: a ledger's folds hand theirs in (`Feeder`), a line file's reader its own."""

import copy
import json
import pickle
import re
import threading
import time
import weakref
from collections import OrderedDict
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from functools import partial
from itertools import islice
from pathlib import Path
from typing import Any, ClassVar, NamedTuple, Protocol, cast, runtime_checkable

from pydantic import BaseModel, ValidationError

from promptpotter.domain.strict_model import filed_dump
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
from promptpotter.shared.errors import FileKind, FileUnreadableError, validation_reason

# What a line reader raises on a line it cannot take, a model's or a hand-built one's.
_ROW_ERRORS = (ValueError, KeyError, TypeError)
# Any JSON spacing: a line rewritten through `io.write_jsonl` is as readable as the appender's compact one.
RECORD_TYPE = re.compile(rb'"record_type"\s*:\s*"([^"]+)"')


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


def line_dict(raw: bytes) -> dict[str, Any]:
    rec = json.loads(raw)
    if not isinstance(rec, dict):
        raise ValueError(f"a ledger line holds a record, not a {type(rec).__name__}")
    return rec


def line_refusal(ledger: Path, offset: int, reason: str, kind: FileKind = FileKind.LEDGER) -> FileUnreadableError:
    return FileUnreadableError(kind, path=str(ledger), reason=f"line {offset}: {reason}")


# What a process keeps in memory of what it read: each line file's tail, by the bytes it read of it and never past
# `TAIL_MAX_BYTES`, so no one file's age empties the rest, and each `derived` answer, by its own bytes (`ANSWER_BYTES`
# where it does not pickle), on a shelf of its own. What is read off one ledger is on disk past its tail (`kept_folds.py`).
TAILS_MAX_BYTES = 48 << 20
TAIL_MAX_BYTES = ANSWERS_MAX_BYTES = 16 << 20
ANSWER_BYTES = 32 << 10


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
_TAILS: OrderedDict[Hashable, tuple[LineTail, int]] = OrderedDict()
_ANSWERS: OrderedDict[Hashable, _Answer] = OrderedDict()
_TAILS_BYTES = _ANSWERS_BYTES = 0
# Each `asked_at_once` answer's turn, while anyone waits on it.
_TURNS: weakref.WeakValueDictionary[Hashable, threading.RLock] = weakref.WeakValueDictionary()
# Every tail any holder still has, kept or not: a key has one tail while one lives, so what a holder joins to its tail
# (a projection) is on the tail the next append is given.
LIVING: weakref.WeakValueDictionary[Hashable, LineTail] = weakref.WeakValueDictionary()
# Each file's tails this process holds, which its appends feed (`Log.append`): a tuple replaced whole under the lock,
# so an append reads it with no lock; held weakly, so a tail its holder dropped is fed no more.
_FED: dict[Path, tuple[weakref.ref[LineTail], ...]] = {}


def tail_at[I: LineTail](key: Hashable, make: Callable[[], I]) -> I:
    with _KEPT_LOCK:
        if (tail := LIVING.get(key)) is None:
            tail = LIVING[key] = make()
            tail.key = key
            _fed_on(tail)
        _keep(key, tail, tail.size)
    _lighten()
    return cast("I", tail)


def _keep(key: Hashable, tail: LineTail, size: int) -> None:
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


def _fed_on(tail: LineTail) -> None:
    """Under `_KEPT_LOCK`: *tail* joins its file's fed tails; one its holders dropped leaves at the next join."""
    _FED[tail._path] = (*(ref for ref in _FED.get(tail._path, ()) if ref() not in (None, tail)), weakref.ref(tail))


class LineTail:
    """A line file's folds, its lines past the last byte read fed to its `Feeder`. A fold's `offset` is the PHYSICAL
    0-based line index: what `CycleEventLog.append` assigns and an SSE `sequence` joins on."""

    # Where it is kept (`tail_at`); ``None`` for a tail its holder alone has.
    key: Hashable = None

    def __init__(self, feeder: Feeder) -> None:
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

    def _started(self, make: Maker) -> Any:
        """The fold *make* reads a file from its first line."""
        return fresh(make, None)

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


class RowTail[R](LineTail):
    """A line file that is no ledger, its rows by *read* past those `past` last handed: an unchanged `file_sig` reads
    nothing, and this process's appends through `Log.append` are taken unread."""

    def __init__(self, path: Path, read: Callable[[bytes], R]) -> None:
        self._read = read
        super().__init__(Feeder(path, {}, FileKind.STORE))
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
        return tail_at(path, lambda: cls(path, read))

    def held(self) -> dict[str, R]:
        """A NEW dict per change: a reader still iterating the shared one must not see it grow."""
        with self._holding:
            if (read := self.past()) is not None:
                self._held = {**({} if read.whole else self._held), **dict(read.rows)}
            return self._held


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


def model_line(row: BaseModel) -> bytes:
    return json.dumps(filed_dump(row), ensure_ascii=False).encode()


# What a `Feeder` holds a fold by.
type Maker = Callable[[], Any]


class Feeder:
    """Feeds each line to the folds that read it: a ledger's to those whose `records` name its record type, a line
    file's (any other *kind*) to every fold, as a dict. ONE refusal rule: a line a fold cannot take, unparsed or
    unfolded, is refused at its offset naming the folds it blocks, and blocks exactly those from that line on, each
    refused at its view (`vouch`). Every other fold reads on, so a reshape of one record kind leaves the spend bank
    readable and a delete can bank before it wipes."""

    def __init__(
        self,
        path: Path,
        folds: dict[Maker, Any],
        kind: FileKind = FileKind.LEDGER,
        refused: dict[Maker, FileUnreadableError] | None = None,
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
        self.refused: dict[Maker, FileUnreadableError] = {} if refused is None else refused

    def restarted(self, started: Callable[[Maker], Any]) -> Feeder:
        """These folds, each as *started* makes it, no line read and none refused."""
        return Feeder(self.path, {make: started(make) for make in self.folds}, self.kind)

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

    def _feed(self, offset: int, raw: bytes, parse: Callable[[bytes], Any], readers: list[Maker]) -> None:
        """*raw* parsed once for its *readers* no earlier line blocked, then fed to each. A fold that cannot take it
        refuses as a line no model takes does: folding past it would serve a value missing that line."""
        if not (open_readers := [make for make in readers if make not in self.refused]):
            return
        try:
            record = parse(raw)
        except ValueError as exc:
            blocked = ", ".join(sorted({type(self.folds[make]).__name__ for make in open_readers}))
            refusal = line_refusal(self.path, offset, f"{read_fault(exc)}; it blocks {blocked}", self.kind)
            self.refused.update(dict.fromkeys(open_readers, refusal))
            return
        for make in open_readers:
            try:
                self.folds[make].feed(record)
            except Exception as exc:  # noqa: BLE001 -- whatever a fold raises is its refusal, at its view
                reason = f"{type(self.folds[make]).__name__} cannot fold it: {read_fault(exc)}"
                self.refused[make] = line_refusal(self.path, offset, reason, self.kind)
                self.refused[make].__cause__ = exc

    def vouch(self, make: Maker) -> None:
        if (refusal := self.refused.get(make)) is not None:
            raise refusal.with_traceback(None)


def fresh[F](make: Callable[[], F], start: F | None) -> F:
    made = make() if start is None else copy.deepcopy(start)
    if isinstance(made, Positioned):
        made.at_offset = -1
    return made


def fold_lines(ledger: Path, feeder: Feeder, until: int | None, since: int = 0) -> None:
    try:
        with open_bytes_robust(ledger) as fh:
            for offset, raw in enumerate(islice(complete_lines(fh), since, until), start=since):
                feeder.line(offset, raw)
    except FileNotFoundError:
        return


def line_view[V](path: Path, fold: type[LineFold[V]]) -> V:
    """*path*'s *fold*, one tail per (file, fold) fed from the last byte it read: a line file is no ledger, so its folds
    share no index."""
    tail = tail_at((path, fold), lambda: LineTail(Feeder(path, {fold: fold()}, fold.kind)))
    with tail._lock:
        tail._refresh()
        tail._feeder.vouch(fold)
        return cast("LineFold[V]", tail._feeder.folds[fold]).value()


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
