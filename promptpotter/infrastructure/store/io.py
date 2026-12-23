import asyncio
import contextlib
import ctypes
import glob
import gzip
import itertools
import json
import math
import os
import re
import shutil
import stat
import struct
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Coroutine, Hashable, Iterable, Iterator
from functools import partial
from pathlib import Path, PurePosixPath
from typing import IO, Any, ClassVar, NamedTuple, Self, cast

import yaml

from promptpotter.config.paths import FOLD_CHECKPOINTS_DIR, JOBS_DIR, MEASUREMENTS_DIR, long_form, short_form
from promptpotter.config.settings import LOCK_TIMEOUT
from promptpotter.domain.cycle_paths import INNER_TREES_DIR, PROJECTS_DIR
from promptpotter.shared.bounded_parse import parse_bounded
from promptpotter.shared.errors import ConflictError, NotFoundError
from promptpotter.shared.hashing import ADDRESS_HEX, stable_hash

if sys.platform == "win32":
    import msvcrt

    class _Overlapped(ctypes.Structure):
        _fields_ = (
            *(("internal", ctypes.c_void_p), ("internal_high", ctypes.c_void_p)),
            *(("offset", ctypes.c_uint32), ("offset_high", ctypes.c_uint32)),
            ("event", ctypes.c_void_p),
        )

    _LOCK_VIOLATION = 33

    def _lock_at(fd: int, at: int, *, block: bool = False, shared: bool = False) -> bool:
        """`LockFileEx`, whose wait blocks in the kernel until the holder lets go: the C runtime's
        blocking `_locking` retries once a second instead."""
        place = _Overlapped(offset=at & 0xFFFFFFFF, offset_high=at >> 32)
        exclusive, at_once = 0x2, 0x1
        flags = (0 if shared else exclusive) | (0 if block else at_once)
        if _kernel32.LockFileEx(msvcrt.get_osfhandle(fd), flags, 0, 1, 0, place):
            return True
        if block or ctypes.get_last_error() != _LOCK_VIOLATION:
            raise ctypes.WinError(ctypes.get_last_error())
        return False

    def _unlock_at(fd: int, at: int) -> None:
        place = _Overlapped(offset=at & 0xFFFFFFFF, offset_high=at >> 32)
        if not _kernel32.UnlockFileEx(msvcrt.get_osfhandle(fd), 0, 1, 0, place):
            raise ctypes.WinError(ctypes.get_last_error())

    def _waiting_handle(name: str) -> int | None:
        """A handle of its own for a key's wait in the kernel: a synchronous handle's waiting `LockFileEx` holds that
        handle's every seek, read and write until it is handed, so a wait on the book's would stall each other key
        of this process behind a holder that may be waiting on one of them. A lock is its handle's here."""
        return os.open(name, os.O_RDWR | os.O_BINARY)

    def _lock(fd: int, *, block: bool = False) -> bool:
        return _lock_at(fd, 0, block=block)

    def _unlock(fd: int) -> None:
        _unlock_at(fd, 0)

    def _excluded(fd: int) -> bool:
        # The holder's byte-0 lock refuses a read of it, and a read takes no lock.
        try:
            os.read(fd, 1)
        except PermissionError:
            return True
        return False

    def _retire(fd: int, name: str) -> None:
        _unlock(fd)
        os.close(fd)
        # Refused while another taker has it open, which keeps it for that taker.
        with contextlib.suppress(OSError):
            os.unlink(name)

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.CreateFileW.restype = ctypes.c_void_p
    _kernel32.CreateFileW.argtypes = (
        *(ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p),
        *(ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p),
    )
    _kernel32.LockFileEx.argtypes = (
        *(ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32),
        *(ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(_Overlapped)),
    )
    _kernel32.UnlockFileEx.argtypes = (
        *(ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32),
        *(ctypes.c_uint32, ctypes.POINTER(_Overlapped)),
    )

    def _open_stamp(name: str) -> int:
        """Shared for delete, so a stamp's open never blocks a delete of its subject (NTFS
        unlinks it at once); append-only, so each byte lands at the end however it was truncated."""
        append_and_stat, share_all, open_always, normal = 0x0004 | 0x0080, 0x7, 4, 0x80
        handle = _kernel32.CreateFileW(name, append_and_stat, share_all, None, open_always, normal, None)
        if handle is None or handle == ctypes.c_void_p(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        return msvcrt.open_osfhandle(handle, os.O_APPEND)

    def _names_its_file(_name: str, held: os.stat_result) -> bool:
        # A held handle refuses a move of every directory above it, so only a delete parts the two.
        return held.st_nlink > 0

    # A held handle refuses its file's delete; a reused NTFS file id carries a new sequence number.
    _HOLDS_IDLE_HANDLE = False

    def _sync_dir(path: Path) -> None:
        """Windows opens no directory to sync; NTFS journals the rename itself."""

    def _land(f: IO[bytes], tmp: str, path: Path) -> None:
        # Windows replaces only a closed file, so the lock lapses before the replace.
        f.close()
        _atomic_replace(tmp, path)

else:
    import fcntl

    def _lock(fd: int, *, block: bool = False) -> bool:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX if block else fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        return True

    def _unlock(fd: int) -> None:
        fcntl.flock(fd, fcntl.LOCK_UN)

    if sys.platform == "linux":

        def _byte(fd: int, how: int, at: int) -> None:
            """The open file's record lock (`F_OFD_SETLKW` 38, `F_OFD_SETLK` 37, numbered: a Python built on older
            headers names neither): the process's lock reads two threads of two processes waiting on each other as a
            cycle and refuses one (`EDEADLK`), and the open file's has no such refusal. Either excludes the other."""
            kind = fcntl.F_UNLCK if how == fcntl.LOCK_UN else fcntl.F_WRLCK
            fcntl.fcntl(fd, 38 if how == fcntl.LOCK_EX else 37, struct.pack("hhqqi4x", kind, os.SEEK_SET, at, 1, 0))

    else:

        def _byte(fd: int, how: int, at: int) -> None:
            fcntl.lockf(fd, how, 1, at)

    # Off Linux a byte's lock is a POSIX record lock, the process's: `KeyedLocks` keeps one handle a process.
    def _lock_at(fd: int, at: int, *, block: bool = False) -> bool:
        try:
            _byte(fd, fcntl.LOCK_EX if block else fcntl.LOCK_EX | fcntl.LOCK_NB, at)
        except BlockingIOError, PermissionError:
            return False
        return True

    def _unlock_at(fd: int, at: int) -> None:
        _byte(fd, fcntl.LOCK_UN, at)

    def _waiting_handle(_name: str) -> int | None:
        # A wait blocks no other call on the handle, and a second handle's close would drop every key the process holds.
        return None

    def _excluded(fd: int) -> bool:
        # Shared, so probes never exclude each other; it lasts until the probe closes the file.
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False

    def _retire(fd: int, name: str) -> None:
        # Unlinked while held, so a waiter on this inode finds it unlinked and reopens the name.
        with contextlib.suppress(FileNotFoundError):
            os.unlink(name)
        _unlock(fd)
        os.close(fd)

    def _open_stamp(name: str) -> int:
        return os.open(name, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)

    def _names_its_file(name: str, held: os.stat_result) -> bool:
        # Another process's move of the subject takes a held handle along; a delete unlinks it.
        try:
            at = os.stat(name)
        except FileNotFoundError, NotADirectoryError:
            return False
        return (at.st_dev, at.st_ino) == (held.st_dev, held.st_ino)

    # A freed inode's number is reused: a held one keeps a file remade at its path another inode.
    _HOLDS_IDLE_HANDLE = True

    def _sync_dir(path: Path) -> None:
        """The replace itself made durable: the directory entry a rename wrote."""
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def _land(f: IO[bytes], tmp: str, path: Path) -> None:
        # The file stays open, so its lock holds through the replace; flushed first, or a reader
        # after the replace reads the bytes still in its buffer as an empty file.
        f.flush()
        _atomic_replace(tmp, path)


# A subject's version is stamped by its writer, once, as it writes: every write here appends one
# byte to the `.stamp` of the nearest subject root above it, so a reader stats one file per subject
# and walks none. A root is matched by its PLACE from the data root (`_SUBJECT`), as a delete's
# anchor is, never by a segment's name: a workspace holds user-named dirs (`datasets/<name>`).
STAMP_FILE = ".stamp"


def _spelled(path: Path | str) -> str:
    return os.path.normcase(short_form(path))


# The data roots this process opened (`store/root.py::Root`), as spelled: a path is placed by its own
# parents, the deepest first, in the one it sits under, never in a root the environment names.
_HOMES: set[str] = set()


def open_home(home: Path) -> None:
    with _STAMP_LOCK:
        _HOMES.add(_spelled(home))


def _placed(at: str) -> tuple[str, str] | None:
    cut = len(at)
    while (cut := at.rfind(os.sep, 0, cut)) > 0:
        if (home := at[:cut]) in _HOMES:
            return home, at[cut + 1 :].replace(os.sep, "/")
    return None


def _from_root(path: Path | str) -> tuple[str, str] | None:
    """THE placer: the data root this process opened that *path* sits in, and *path* `/`-joined from it; ``None`` off
    them (a scratch file, a definition's tier). Spelled lexically (a realpath per write costs ~80 µs), resolved only
    where that lands off them: a link or an 8.3 name may still spell a place on one."""
    at = _spelled(path)
    return _placed(at) or _placed(_spelled(os.path.realpath(at)))


def homed(path: Path) -> tuple[Path, str] | None:
    """The home *path* sits in, and *path* under it (`_from_root`)."""
    return None if (placed := _from_root(path)) is None else (Path(long_form(placed[0])), placed[1])


def stamp(path: Path | str) -> None:
    """THE stamp of a write at *path*; a root gone with its tree stamps nothing, never re-made. A
    campaign is a subject of its own, and its writes stamp its workspace's `campaigns/` beside it,
    so a store's version still stats one file per subject."""
    if (placed := _from_root(path)) is None:
        return
    if campaign := _CAMPAIGN.match(placed[1]):
        subjects = [campaign[0], campaign[0].rpartition("/")[0]]
    elif subject := _SUBJECT.match(placed[1]):
        subjects = [subject[0]]
    else:
        return
    for subject_root in subjects:
        root = os.path.join(placed[0], subject_root)
        with _gone_with_root():
            if _stamped(long_form(os.path.join(root, STAMP_FILE))) >= _STAMP_COMPACTS_AT:
                _compact_stamp(root)


# One lock over a stamp's open-to-close and `move_tree`'s rename: this process holds no stamp open under its own move.
_STAMP_LOCK = threading.Lock()


def _stamped(name: str) -> int:
    """Opened and closed per write, so a listener hears it (rule one of `infrastructure/CLAUDE.md`'s wait); a subject
    deleted between the open and the write loses that one byte."""
    with _STAMP_LOCK:
        fd = _open_stamp(name)
        try:
            os.write(fd, b".")
            return os.fstat(fd).st_size
        finally:
            os.close(fd)


def move_tree(src: Path, dst: Path) -> None:
    """THE move of a directory a subject root may sit in, under the stamp's lock and retried: Windows moves no directory
    a handle is open below, and another process's stamp holds one for its write. Its fold checkpoints are filed at the
    path it left (`checkpoints_of`), so they go."""
    with _STAMP_LOCK:
        _retried(lambda: os.rename(long_form(src), long_form(dst)))
    drop_checkpoints(src)


# The stamp truncates at this length, its epoch one byte longer before and after (odd between), so
# a version is the epoch's and the stamp's lengths, the stamp only growing within an even epoch.
STAMP_EPOCH_FILE = ".stamp-epoch"
_STAMP_COMPACTS_AT = 2048
_UNSETTLED = itertools.count()
_gone_with_root = partial(contextlib.suppress, FileNotFoundError, NotADirectoryError)


def _appended(path: str) -> IO[bytes]:
    return open(long_form(path), "ab", buffering=0, opener=lambda p, f: os.open(p, f, 0o600))


def _compact_stamp(root: str) -> None:
    """By the writer that grew it past the length, if it takes the epoch's lock (a taker crashed
    in an odd epoch is completed); no write waits on it."""
    stamp_path = long_form(os.path.join(root, STAMP_FILE))
    with _gone_with_root(), _appended(os.path.join(root, STAMP_EPOCH_FILE)) as epoch:
        epoch.seek(0)  # Every taker locks byte 0; an append-mode open sits at the end.
        if not _lock(epoch.fileno()):
            return
        try:
            if os.stat(stamp_path).st_size >= _STAMP_COMPACTS_AT:
                if os.fstat(epoch.fileno()).st_size % 2 == 0:
                    epoch.write(b".")
                os.truncate(stamp_path, 0)
                epoch.write(b".")
        finally:
            epoch.seek(0)  # Windows unlocks the byte at the position.
            _unlock(epoch.fileno())


def stamp_files(root: Path) -> tuple[Path, Path]:
    """*root*'s epoch and stamp, which a wait on its version listens to: a compaction's last write is the epoch's."""
    return root / STAMP_EPOCH_FILE, root / STAMP_FILE


def stamp_of(root: Path) -> tuple[int, ...] | None:
    """A subject's version, which only its writers move (never a clock): read between two equal
    even epochs, else a compaction is under way and the version is one no read held before."""
    epoch_file, stamp_file = stamp_files(root)
    before, st, after = (stat_optional(p) for p in (epoch_file, stamp_file, epoch_file))
    if st is None:
        return None
    if (epoch := before.st_size if before else 0) % 2 or (after.st_size if after else 0) != epoch:
        return (-1, next(_UNSETTLED))
    return st.st_ino, epoch, st.st_size


def _retried[T](act: Callable[[], T], on: type[OSError] = PermissionError, mend: str = "") -> T:
    """THE retry: Windows refuses an open, replace or delete for the instant another handle, in this
    process or another, holds the file (a reader, or a writer's swap); *mend* is made writable first."""
    for attempt in range(1, 4):
        try:
            return act()
        except on:
            if mend:
                with contextlib.suppress(OSError):
                    os.chmod(mend, stat.S_IWRITE)
            time.sleep(0.05 * attempt)
    return act()


def _unlinked(path: Path) -> bool:
    try:
        os.unlink(long_form(path))
    except FileNotFoundError:
        return False
    return True


def unlink_robust(path: Path) -> None:
    if _retried(partial(_unlinked, path), mend=str(path)):
        stamp(path)
    drop_checkpoints(path)


def open_text_robust(path: Path) -> IO[str]:
    return _retried(lambda: open(long_form(path), encoding="utf-8"))


def open_bytes_robust(path: Path) -> IO[bytes]:
    return _retried(lambda: open(long_form(path), "rb"))


def _rmtree(path: Path) -> None:
    def _onexc(func: Callable[[str], object], target: str, exc: BaseException) -> None:
        # Gone already, as `unlink_robust` takes it: a move or a racing delete got there first.
        if isinstance(exc, FileNotFoundError):
            return
        if isinstance(exc, PermissionError):
            try:
                os.chmod(target, stat.S_IWRITE)
                func(target)
                return
            except OSError:
                pass
        raise exc

    _retried(partial(shutil.rmtree, long_form(path), onexc=_onexc), on=OSError)


def rmtree_robust(path: Path) -> None:
    _rmtree(path)
    drop_checkpoints(path)
    stamp(path)


def drop_checkpoints(subject: Path) -> None:
    """*subject*'s fold checkpoints gone, after it, so a checkpoint written since sees it gone: a directory's whole
    mirror, a file's every checkpoint with its write lock, then each mirror directory left bare up to the home's
    `FOLD_CHECKPOINTS_DIR`. A lock another handle holds, which Windows refuses to delete, is its holder's to take
    once it lets go (`read_model.py::_Frames.write`)."""
    if (placed := homed(subject)) is None:
        return
    kept, root = placed[0] / FOLD_CHECKPOINTS_DIR / placed[1], placed[0] / FOLD_CHECKPOINTS_DIR
    if os.path.isdir(long_form(kept)):
        _rmtree(kept)
    for checkpoint in kept.parent.glob(f"{glob.escape(kept.name)}.*.pickle"):
        _retried(partial(_unlinked, checkpoint), mend=str(checkpoint))
        with contextlib.suppress(OSError):
            os.unlink(long_form(checkpoint.with_name(write_lock_name(checkpoint.name))))
    for bare in kept.parents:
        if bare == root:
            break
        remove_bare_dir(bare)


def checkpoints_of(path: Path) -> Path | None:
    """Where the fold checkpoints of *path* and of every file under it are filed (`read_model.py::_CheckpointedTail`):
    its path under its home's `FOLD_CHECKPOINTS_DIR`, which a delete (`rmtree_robust`) or a move (`move_tree`) of it
    takes, so none outlives its subject. ``None`` off a home."""
    return None if (placed := homed(path)) is None else placed[0] / FOLD_CHECKPOINTS_DIR / placed[1]


def link_tree(source: Path, clone: Path) -> None:
    """*clone*, a directory directly under *source*, as a copy of the rest of it whose every file is a hard link to its
    original: a write that replaces a file whole (`write_bytes`) or unlinks it reaches no original; one in place
    would. So a subject's stamps, which every write there grows in place (`stamp`), are the clone's own copies, and so
    is a file its user may not write: the clone's removal makes it writable first (`rmtree_robust`), which through a
    link would move the original's mode. A file removed since the walk read it is passed over, as the walk passes one
    (`iter_files`); a link the filesystem refuses (another mount under *source*, a file this user may not link) raises."""
    for path, st in iter_files(source, skip=frozenset({clone.name})):
        to = clone / path.relative_to(source)
        os.makedirs(long_form(to.parent), exist_ok=True)
        with contextlib.suppress(FileNotFoundError):
            if path.name in (STAMP_FILE, STAMP_EPOCH_FILE) or not st.st_mode & stat.S_IWRITE:
                shutil.copyfile(long_form(path), long_form(to))
            else:
                os.link(long_form(path), long_form(to))


def iter_files(root: Path, *, skip: frozenset[str] = frozenset()) -> Iterator[tuple[Path, os.stat_result]]:
    """Every file under *root*, past `MAX_PATH` too; one removed mid-walk is passed over.

    No link is entered: a junction reads as a directory, and its target's files are not *root*'s to count or delete."""
    stack = [root]
    first = True
    while stack:
        current = stack.pop()
        try:
            with os.scandir(long_form(current)) as it:
                for entry in it:
                    path = current / entry.name
                    try:
                        if entry.is_junction():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            if not (first and entry.name in skip):
                                stack.append(path)
                        elif entry.is_file(follow_symlinks=False):
                            yield path, entry.stat(follow_symlinks=False)
                    except FileNotFoundError:
                        continue
        except FileNotFoundError:
            continue
        first = False


def prune_empty_dirs(root: Path) -> None:
    """Every empty directory under *root*, deepest first and past `MAX_PATH` too; *root* stays.

    Walked top-down so a junction is cut before it is entered: `os.walk` follows one."""
    top = long_form(root)
    below: list[str] = []
    for current, dirs, _files in os.walk(top):
        dirs[:] = [d for d in dirs if not os.path.isjunction(os.path.join(current, d))]
        if current != top:
            below.append(current)
    for current in reversed(below):
        remove_bare_dir(current)


def remove_bare_dir(path: Path | str) -> None:
    """*path* removed once nothing but its subject's stamp is left in it: a subject with no data has
    no version left to keep (`stamp`), so its stamp goes with it; a directory holding more stays."""
    at = long_form(path)
    with contextlib.suppress(OSError):
        if (left := set(os.listdir(at))) and left <= {STAMP_FILE, STAMP_EPOCH_FILE}:
            for name in left:
                os.unlink(os.path.join(at, name))
        os.rmdir(at)


def stat_optional(path: Path) -> os.stat_result | None:
    """A file's stat past `MAX_PATH` too; ``None`` where no file is."""
    try:
        held = os.stat(long_form(path))
    except FileNotFoundError:
        return None
    return held if stat.S_ISREG(held.st_mode) else None


def _atomic_replace(tmp: str, path: Path) -> None:
    _retried(lambda: os.replace(long_form(tmp), long_form(path)))


CAMPAIGNS_DIR = "campaigns"
CYCLES_DIR = "cycles"
DRAFTS_DIR = "drafts"
# Beside `projects/`, never in it: no tenant walk can take an install's home for an account.
ARCHIVE_HOMES_DIR = ".archives"
# Under a workspace: its own ledger, its command log, its head-to-heads.
WORKSPACE_STATE_DIR = ".workspace"
# A workspace, from the data root: an account's, or an inner tree's (`.inner/<owner path>/<tenant>`).
WORKSPACE_SHAPES = (f"{PROJECTS_DIR}/*", f"{INNER_TREES_DIR}/*/*")
# Every subject a write stamps (`stamp`), from the data root, the nearest first: an account's
# filings and drafts, a workspace, an install's archive home (a tenant's is its account), the jobs.
_SUBJECT = re.compile(
    rf"(?:{PROJECTS_DIR}/[^/]+(?:/(?:{re.escape(WORKSPACE_STATE_DIR)}|{DRAFTS_DIR}))?"
    rf"|{re.escape(INNER_TREES_DIR)}/[^/]+/[^/]+|{re.escape(ARCHIVE_HOMES_DIR)}/[^/]+"
    rf"|{JOBS_DIR})(?=/|$)"
)
_CAMPAIGN = re.compile(
    rf"(?:{PROJECTS_DIR}/[^/]+|{re.escape(INNER_TREES_DIR)}/[^/]+/[^/]+)/{CAMPAIGNS_DIR}/[^/]+(?=/|$)"
)
# What a delete removes, by its PLACE from the data root it sits in (`_from_root`, the one placer),
# never a segment's name: an account, an inner tree, a campaign, a cycle (`cleanup-empty-cycles`
# keeps its campaign), a draft. Each is made by its one opening, a workspace's `make_workspace`.
_ANCHORS = tuple(
    (f"{workspace}{below}", unit)
    for workspace, whole in zip(WORKSPACE_SHAPES, ("account", "inner tree"), strict=True)
    for below, unit in (
        ("", whole),
        (f"/{CAMPAIGNS_DIR}/*", "campaign"),
        (f"/{CAMPAIGNS_DIR}/*/{CYCLES_DIR}/*", "cycle"),
        (f"/{DRAFTS_DIR}/*", "draft"),
    )
)


def globbed(patterns: tuple[str, ...]) -> re.Pattern[str]:
    """`PurePath.full_match`'s semantics, compiled once: it recompiles per call."""
    return re.compile("|".join(glob.translate(p, recursive=True, include_hidden=True, seps="/") for p in patterns))


# The `file_kinds.py::Kind.durable` rows, laid by `landing.py::complete_registries` (they sit above
# this module): before then a write under the data root refuses, never guessing its fsync.
_DURABLE: list[re.Pattern[str]] = []


def complete_durable(patterns: tuple[str, ...]) -> None:
    _DURABLE[:] = [globbed(patterns)]


def _durable(path: Path) -> bool:
    """Placed as a stamp's subject is (`stamp`), asked before every write: one before this process
    opened its data root raises, since nothing could tell it whether the write sits in one."""
    if not _HOMES:
        raise RuntimeError(f"{path} was written before this process opened its data root (`Root`)")
    if (placed := _from_root(path)) is None:
        return False
    if not _DURABLE:
        raise RuntimeError(f"{path} was written before this process completed its registries")
    return _DURABLE[0].match(placed[1]) is not None


def refuse_off_workspace(workspace: Path) -> None:
    """A workspace stands at one of `WORKSPACE_SHAPES`, or no anchor binds under it."""
    placed = _from_root(workspace)
    if not (placed and any(PurePosixPath(placed[1]).full_match(s) for s in WORKSPACE_SHAPES)):
        raise ValueError(f"{workspace} is no workspace of a data root this process opened")


def claim_dir(directory: Path) -> None:
    """THE dir maker, by `_created`'s rule: exclusive, so a dir that stands raises `FileExistsError`."""
    _created(directory, lambda: os.mkdir(long_form(directory)))
    stamp(directory)


def make_dirs(directory: Path) -> None:
    with contextlib.suppress(FileExistsError):
        claim_dir(directory)


def make_workspace(workspace: Path) -> None:
    """THE opening of a workspace, absent or standing: the box's at a process's entry, a person's at
    their sign-in, an inner tree's at its launch. Every other write finds it or answers `NotFoundError`."""
    refuse_off_workspace(workspace)
    make_dirs(workspace)


def _created[T](path: Path, create: Callable[[], T]) -> T:
    """*create*, its missing parents made one `mkdir` per level, long-path, never an existence check
    first, and never its ANCHOR (`_ANCHORS`, what a delete removes): an absent one
    answers `NotFoundError` naming it, never a re-made unit; a fold checkpoint's dirs are made only while
    the subject they mirror stands (`checkpoints_of`). One climb, one retry: a level that stands but is no
    directory raises the create's own error."""
    try:
        return create()
    except FileNotFoundError as missing:
        # Matched whole from the data root, normalized first: a `..` reaches no anchor unseen.
        home, rel = _from_root(path) or ("", "")
        under = PurePosixPath(rel).parent
        if under.is_relative_to(FOLD_CHECKPOINTS_DIR):
            if not os.path.isdir(long_form(subject := Path(home) / under.relative_to(FOLD_CHECKPOINTS_DIR))):
                raise NotFoundError(f"{subject} is gone") from None
        elif unit := next((u for s, u in _ANCHORS if under.full_match(s)), None):
            if os.path.isdir(long_form(Path(home) / under)):
                raise  # The unit stands: what vanished is the create's own (a swept temporary).
            raise NotFoundError(f"{unit} {under.name!r} is gone") from None
        # The path as given, never its resolved spelling: a dangling link's target is made by no write.
        make_dirs(path.parent)
        try:
            return create()
        except FileNotFoundError:
            raise missing from None


def _synced(f: IO[Any]) -> None:
    f.flush()
    os.fsync(f.fileno())


def gzipped(text: str) -> bytes:
    """A line file's text as a gzip file holds it (the archive's cold tier): level 6, no mtime, so one text is one
    byte string whichever process writes it, and no reader reads a gzip's mtime."""
    return gzip.compress(text.encode("utf-8"), 6, mtime=0)


def write_bytes(path: Path, data: bytes) -> None:
    """A durable row's write (`_durable`) fsyncs the file before the replace and its directory
    after, so a power loss never brings it back empty; run data stays fast. The
    temporary's lock holds from its creation to the replace on POSIX, so a wipe reads it as a write in
    flight; on Windows it lapses at the close, and a reset in that gap unlinks the temporary."""
    # Dot-named, which the cycle file listing skips.
    temp = partial(tempfile.mkstemp, dir=long_form(path.parent), prefix=".", suffix=".tmp")
    durable = _durable(path)
    fd, tmp = _created(path, temp)
    _lock(fd)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            if durable:
                _synced(f)
            # A replace is a create: a temporary gone with its campaign or cycle answers as one.
            _created(path, lambda: _land(f, tmp, path))
    except Exception:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise
    if durable:
        _sync_dir(path)
    stamp(path)


@contextlib.contextmanager
def held_bytes(path: Path) -> Iterator[IO[bytes]]:
    """*path* open to read and to cut back and extend in place under its write lock, never replaced whole: a file its
    writers grow by frames (a fold checkpoint's, `read_model.py::_Frames`). Made absent; its subject gone refuses it
    (`_created`)."""
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0)
    with write_lock(path), os.fdopen(_created(path, lambda: os.open(long_form(path), flags, 0o600)), "r+b") as fh:
        yield fh
    stamp(path)


def write_json(path: Path, data: Any, *, default: Callable[[Any], Any] | None = None) -> None:
    text = json.dumps(data, indent=2, ensure_ascii=False, default=default)
    write_bytes(path, text.encode("utf-8"))


def write_text(path: Path, content: str) -> None:
    write_bytes(path, content.encode("utf-8"))


def file_stat(path: Path) -> os.stat_result:
    """THE stat of run data: through the long-path prefix, as every read here opens it."""
    return os.stat(long_form(path))


def read_bytes_optional(path: Path) -> bytes | None:
    try:
        with open_bytes_robust(path) as f:
            return f.read()
    except FileNotFoundError:
        return None


def read_json(path: Path) -> Any:
    with open_text_robust(path) as f:
        return json.load(f)


def read_json_tolerant(path: Path, default: Any = None) -> Any:
    try:
        return read_json(path)
    except OSError, json.JSONDecodeError:
        return default


def read_text_optional(path: Path, default: str = "") -> str:
    try:
        with open_text_robust(path) as f:
            return f.read()
    except FileNotFoundError:
        return default


_YAML_FOLD_OVER = 90


class _YamlDumper(yaml.SafeDumper):
    def increase_indent(self, flow: bool = False, indentless: bool = False) -> None:
        del indentless
        super().increase_indent(flow, False)


def _represent_str(dumper: yaml.SafeDumper, data: str) -> yaml.ScalarNode:
    """Picks the scalar STYLE only and never rewrites the value: these strings hash into measurement identity."""
    lines = data.split("\n")
    if len([ln for ln in lines if ln.strip()]) <= 1:
        style = ">" if len(data) > _YAML_FOLD_OVER else None
    elif any(a.strip() and b.strip() for a, b in itertools.pairwise(lines)):
        style = "|"
    elif any(len(ln) > _YAML_FOLD_OVER for ln in lines):
        style = ">"
    else:
        style = "|"
    return dumper.represent_scalar("tag:yaml.org,2002:str", data, style=style)


_YamlDumper.add_representer(str, _represent_str)


def yaml_text(data: object) -> str:
    return yaml.dump(
        data,
        Dumper=_YamlDumper,
        # Load-bearing: declaration order is meaning (node order, schema field order).
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=100,
        indent=2,
    )


def write_yaml(path: Path, data: Any) -> None:
    write_text(path, yaml_text(data))


_YAML_LOADER: type = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

# Strings a YAML 1.1 loader reads as another type: written, each must read back as the string it was.
_YAML_1_1_HAZARDS = (
    *("TRUE", "FALSE", "True", "no", "No", "yes", "on", "off", "OFF", "y", "n", "null", "~"),
    *("1", "1.5", "0755", "1e5", "2026-07-26", "v1.0"),
)
_hazards = {h: h for h in _YAML_1_1_HAZARDS} | {"nested": {"labels": list(_YAML_1_1_HAZARDS)}}
if yaml.load(yaml_text(_hazards), Loader=_YAML_LOADER) != _hazards:
    raise RuntimeError("write_yaml leaves a YAML 1.1 scalar bare, so read_yaml reads another type")
del _hazards


# The deepest shipped YAML nests 9 (`justlogic/family.yaml`).
YAML_MAX_DEPTH = 64
_Composer = yaml.composer.Composer


class _BoundedLoader(_YAML_LOADER):  # type: ignore[misc]
    """The C loader composes in C, where a few thousand levels end the interpreter with no
    exception; this one composes in Python and refuses past `YAML_MAX_DEPTH`, in one pass."""

    get_single_node = _Composer.get_single_node
    compose_document = _Composer.compose_document
    compose_node = _Composer.compose_node
    compose_scalar_node = _Composer.compose_scalar_node

    def __init__(self, stream: str | bytes) -> None:
        super().__init__(stream)
        self.anchors: dict[str, yaml.Node] = {}
        self.depth = 0

    def _nested(self, compose: Callable[..., yaml.Node], anchor: str | None) -> yaml.Node:
        self.depth += 1
        if self.depth > YAML_MAX_DEPTH:
            raise ValueError(f"nested past {YAML_MAX_DEPTH} levels")
        try:
            return compose(self, anchor)
        finally:
            self.depth -= 1

    def compose_sequence_node(self, anchor: str | None) -> yaml.Node:
        return self._nested(_Composer.compose_sequence_node, anchor)

    def compose_mapping_node(self, anchor: str | None) -> yaml.Node:
        return self._nested(_Composer.compose_mapping_node, anchor)


def parse_yaml(text: str | bytes) -> Any:
    return parse_bounded(lambda t: yaml.load(t, Loader=_BoundedLoader), text)


def read_yaml(path: Path) -> Any:
    with open_text_robust(path) as f:
        text = f.read()
    try:
        return parse_yaml(text)
    except ValueError as exc:
        raise ValueError(f"{path} is {exc}") from exc


def read_yaml_optional(path: Path) -> Any | None:
    try:
        return read_yaml(path)
    except FileNotFoundError:
        return None


class HeldLock:
    """An OS lock on a file: the kernel drops it with its holder, and it shuts out every other handle,
    this process's included. Released from any thread; never reentrant."""

    def __init__(self, name: str, fd: int) -> None:
        self._name = name
        self._fd: int | None = fd

    @property
    def held(self) -> bool:
        return self._fd is not None

    def __enter__(self) -> None:
        return None

    def __exit__(self, *_: object) -> None:
        self.release()

    def release(self) -> None:
        if self._fd is not None:
            fd, self._fd = self._fd, None
            _unlock(fd)
            os.close(fd)

    def retire(self) -> None:
        """`release`, and the file goes too: for a name taken once, whose files would pile up."""
        if self._fd is not None:
            fd, self._fd = self._fd, None
            _retire(fd, self._name)


def refuse_on_event_loop(what: str) -> None:
    """A blocking wait stalls every request the loop serves: its async door offloads it once."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return
    raise RuntimeError(f"{what} blocks the event loop; the async door offloads it (asyncio.to_thread)")


def take_lock(path: Path, *, wait_s: float) -> HeldLock | None:
    """Handed over by the kernel as its holder lets go, for up to *wait_s*, so ``0`` is one try;
    ``None`` is another holder's. A wait refuses on the event loop: its waiter stalls every request
    the loop serves."""
    if wait_s > 0:
        refuse_on_event_loop(f"waiting on {path.name}")
    return _taken(path, wait_s)


def _take(path: Path, *, block: bool) -> HeldLock | None:
    name = long_form(path)
    while True:
        fd = _created(path, lambda: os.open(name, os.O_RDWR | os.O_CREAT))
        if not _lock(fd, block=block):
            os.close(fd)
            return None
        # A retired file's waiter holds an unlinked inode: the name is reopened instead.
        if os.fstat(fd).st_nlink:
            return HeldLock(name, fd)
        _unlock(fd)
        os.close(fd)


def _taken(path: Path, wait_s: float) -> HeldLock | None:
    if (lock := _take(path, block=False)) is not None or wait_s <= 0:
        return lock
    if math.isinf(wait_s):
        return _held_once_free(path)
    return _waited(path.name, partial(_held_once_free, path), HeldLock.release, wait_s)


def _held_once_free(path: Path) -> HeldLock:
    lock = _take(path, block=True)
    assert lock is not None, "a blocking take returns its lock"
    return lock


def _waited[T](what: str, take: Callable[[], T], drop: Callable[[T], object], wait_s: float) -> T | None:
    """*take*'s kernel wait, given up past *wait_s*: ``None``, and *drop* releases what it is handed later."""
    handed, given = list[T | OSError](), threading.Event()

    def hand(outcome: T | OSError) -> None:
        handed.append(outcome)
        given.set()

    give_up = _handing(what, take, drop, hand)
    if not given.wait(wait_s) and give_up():
        return None
    if isinstance(outcome := handed[0], OSError):
        raise outcome
    return outcome


def _handing[T](
    what: str, take: Callable[[], T], drop: Callable[[T], object], handed: Callable[[T | OSError], object]
) -> Callable[[], bool]:
    """A blocking take on a daemon thread of its own, so an exit never waits on it. Its give-up
    answers whether it stopped the take before it was handed, which drops what it takes later."""
    gate, given_up, done = threading.Lock(), threading.Event(), threading.Event()

    def taking() -> None:
        try:
            outcome: T | OSError = take()
        except OSError as exc:
            outcome = exc
        with gate:
            if not given_up.is_set():
                done.set()
                handed(outcome)
                return
        if not isinstance(outcome, OSError):
            drop(outcome)

    def give_up() -> bool:
        with gate:
            if not done.is_set():
                given_up.set()
            return given_up.is_set()

    threading.Thread(target=taking, name=f"lock {what}", daemon=True).start()
    return give_up


async def await_lock(*paths: Path) -> HeldLock:
    """The first of *paths* the kernel hands this process, waited on off the loop; a wait given up
    (cancelled, or another path handed first) releases what it is handed later."""
    for path in paths:
        if (lock := _take(path, block=False)) is not None:
            return lock
    return await _first_handed({path.name: partial(_held_once_free, path) for path in paths}, HeldLock.release)


async def _first_handed[T](takes: dict[str, Callable[[], T]], drop: Callable[[T], object]) -> T:
    """What the first of *takes* is handed, each waited on in the kernel off the loop. A hold nobody took would stand
    for its process's life, so *drop* gets it where the first is already handed, where its loop is closed, and where
    the wait is cancelled in the turn that handed it."""
    loop = asyncio.get_running_loop()
    first: asyncio.Future[T] = loop.create_future()

    def hand(outcome: T | OSError) -> None:
        if first.done():
            if not isinstance(outcome, OSError):
                drop(outcome)
        elif isinstance(outcome, OSError):
            first.set_exception(outcome)
        else:
            first.set_result(outcome)

    def handed(outcome: T | OSError) -> None:
        try:
            loop.call_soon_threadsafe(hand, outcome)
        except RuntimeError:
            if not isinstance(outcome, OSError):
                drop(outcome)

    give_ups = [_handing(what, take, drop, handed) for what, take in takes.items()]
    try:
        return await first
    except asyncio.CancelledError:
        if first.done() and not first.cancelled() and first.exception() is None:
            drop(first.result())
        raise
    finally:
        for give_up in give_ups:
            give_up()


async def await_free(path: Path) -> None:
    """Once nobody holds *path*, a lock taken by `take_lock`: its thread waits on it SHARED and closes it. Never `_take`,
    which makes a retired producer's file again, and whose exclusive hold `probe_lock` reads as a producer alive."""

    def freed() -> None:
        try:
            fd = os.open(long_form(path), os.O_RDONLY)
        except FileNotFoundError:
            return
        try:
            if sys.platform == "win32":
                _lock_at(fd, 0, block=True, shared=True)
                _unlock(fd)
            else:
                fcntl.flock(fd, fcntl.LOCK_SH)
        finally:
            os.close(fd)

    await _first_handed({path.name: freed}, lambda _: None)


async def handed_unless[T: HeldLock | KeyHold](
    handed: Coroutine[Any, Any, T], stopped: Callable[[], object], *subjects: Path
) -> T | None:
    """What *handed* is handed, or ``None`` where *stopped* answers first, heard by a write to one of *subjects*; with
    no subject, *handed* alone. Cancelled, it releases what *handed* got; a refused listen raises, never a stop."""
    if not subjects:
        return await handed
    got = asyncio.ensure_future(handed)
    stop = asyncio.ensure_future(Listening().until(lambda: stopped() or None, *subjects))
    try:
        await asyncio.wait((got, stop), return_when=asyncio.FIRST_COMPLETED)
    except asyncio.CancelledError:
        if got.done() and not got.cancelled() and got.exception() is None:
            got.result().release()
        raise
    finally:
        got.cancel()
        stop.cancel()
    if got.done() and not got.cancelled():
        return got.result()
    if stop.exception() is not None:
        raise cast(BaseException, stop.exception())
    return None


# What a wait (`Listening`) listens to (a platform's place: a watch, a directory, an open file), mapped onto its waits:
# the name each waits on and what wakes it. The kernel tells the place of a write or a delete, never its writer: one in
# any unit, user or release wakes it, and a wait writes nothing, a directory least, so a killed waiter leaves nothing
# behind.
_WAITS: dict[Hashable, set[tuple[str, Callable[[], object]]]] = {}
_WAITS_LOCK = threading.Lock()


def _wake(at: Hashable | None, name: str = "") -> None:
    """Every wait at *at* on *name*: an empty name wakes every wait there, and ``None`` every wait there is."""
    with _WAITS_LOCK:
        woken = [
            wake
            for place, waits in _WAITS.items()
            if at is None or place == at
            for waited, wake in waits
            if not name or waited == name
        ]
    for wake in woken:
        wake()


if sys.platform == "win32":
    _kernel32.FindFirstChangeNotificationW.restype = _kernel32.CreateEventW.restype = ctypes.c_void_p
    _kernel32.FindFirstChangeNotificationW.argtypes = (ctypes.c_wchar_p, ctypes.c_int, ctypes.c_uint32)
    _kernel32.CreateEventW.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p)
    _by_handles = (ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p), ctypes.c_int, ctypes.c_uint32)
    _kernel32.WaitForMultipleObjects.argtypes = _by_handles
    for _by_handle in ("FindNextChangeNotification", "FindCloseChangeNotification", "SetEvent", "CloseHandle"):
        getattr(_kernel32, _by_handle).argtypes = (ctypes.c_void_p,)
    # Each directory this process listens to, and the event that ends it.
    _LISTENING: dict[str, int] = {}

    def _listen(subject: Path) -> str:
        """Its directory, told of each file or directory named, sized or written there and never which: a write is
        told as its handle closes. Its handle lets the directory be deleted or moved, never one above it moved."""
        at = os.path.normcase(directory := long_form(subject.parent))
        if at in _LISTENING:
            return at
        named, dir_named, sized, written, forever = 0x1, 0x2, 0x8, 0x10, 0xFFFFFFFF
        told = _kernel32.FindFirstChangeNotificationW(directory, False, named | dir_named | sized | written)
        if told in (None, ctypes.c_void_p(-1).value):
            raise ctypes.WinError(ctypes.get_last_error())
        ended = _LISTENING[at] = _kernel32.CreateEventW(None, True, False, None)

        def hear() -> None:
            both = (ctypes.c_void_p * 2)(ended, told)
            waited = partial(_kernel32.WaitForMultipleObjects, 2, both, False, forever)
            while waited() == 1 and _kernel32.FindNextChangeNotification(told):
                _wake(at)
            # Ended, or refused by the kernel: each wait still here listens anew or raises.
            with _WAITS_LOCK:
                if _LISTENING.get(at) == ended:
                    del _LISTENING[at]
            _wake(at)
            _kernel32.FindCloseChangeNotification(told)
            _kernel32.CloseHandle(ended)

        threading.Thread(target=hear, name="listening", daemon=True).start()
        return at

    def _unlisten(at: Hashable) -> None:
        if (ended := _LISTENING.pop(str(at), None)) is not None:
            _kernel32.SetEvent(ended)

elif sys.platform == "linux":
    _libc = ctypes.CDLL(None, use_errno=True)
    # The process's one `inotify` handle, made by its first wait, and the one thread that reads it.
    _INOTIFY: list[int] = []

    def _refused(what: str, path: str) -> OSError:
        """Its errno's own class: a missing directory is a `FileNotFoundError` (the wait climbs past it,
        `_listened`), and a full watch table is no full disk."""
        told = ctypes.get_errno()
        return OSError(told, f"inotify: {what}: {os.strerror(told)}", path)

    def _listen(subject: Path) -> tuple[int, int]:
        """Its directory's watch, told by name of a file closed after a write there, and of a file or directory made,
        deleted, moved in or moved out: one mask for every watch, as a second ask replaces it, and asked again the
        kernel answers the same watch. The place names its handle too: a watch outlives no handle."""
        if not _INOTIFY:
            if (fd := _libc.inotify_init1(0o2000000)) < 0:
                raise _refused("init", "")
            _INOTIFY.append(fd)
            threading.Thread(target=_hear, args=(fd,), name="listening", daemon=True).start()
        told = 0x8 | 0x40 | 0x80 | 0x100 | 0x200  # Closed after a write, moved out, moved in, made, deleted.
        if (wd := _libc.inotify_add_watch(_INOTIFY[0], os.fsencode(at := str(subject.parent)), told)) < 0:
            raise _refused("watch", at)
        return _INOTIFY[0], wd

    def _unlisten(at: Hashable) -> None:
        # A watch the kernel dropped (its directory gone) answers EINVAL, which is no error.
        fd, wd = cast(tuple[int, int], at)
        if _INOTIFY[:1] == [fd]:
            _libc.inotify_rm_watch(fd, wd)

    def _hear(fd: int) -> None:
        """Each event wakes its watch's waits on its name; a lost one (`wd` -1, a full queue) wakes every wait. Ended
        on any error, it empties its handle and wakes every wait, so each listens anew or raises."""
        try:
            while told := os.read(fd, 1 << 16):
                at = 0
                while at < len(told):
                    wd, _, _, size = struct.unpack_from("iIII", told, at)
                    name, at = told[at + 16 : at + 16 + size].split(b"\0", 1)[0], at + 16 + size
                    _wake(None if wd == -1 else (fd, wd), os.fsdecode(name))
        finally:
            with _WAITS_LOCK:
                _INOTIFY.remove(fd)
            os.close(fd)
            _wake(None)

else:
    import select

    # Each file or directory this process listens to, by its open descriptor, which the one `kqueue` names.
    _KQUEUE: list[select.kqueue] = []
    _OPENED: dict[str, int] = {}

    def _listen(subject: Path) -> str:
        """The subject itself, or its directory until it is there (an absent one is climbed past, `_listened`): one
        deleted or renamed is opened anew at the next read. Untested: nobody runs a macOS desk."""
        at = str(subject if os.path.exists(subject) else subject.parent)
        if at not in _OPENED:
            if not _KQUEUE:
                _KQUEUE.append(select.kqueue())
                threading.Thread(target=_hear, args=(_KQUEUE[0],), name="listening", daemon=True).start()
            fd = _OPENED[at] = os.open(at, 0x8000)  # O_EVTONLY
            told = select.KQ_NOTE_WRITE | select.KQ_NOTE_EXTEND | select.KQ_NOTE_DELETE | select.KQ_NOTE_RENAME
            _KQUEUE[0].control(
                [select.kevent(fd, select.KQ_FILTER_VNODE, select.KQ_EV_ADD | select.KQ_EV_CLEAR, told)], 0
            )
        return at

    def _unlisten(at: Hashable) -> None:
        if (fd := _OPENED.pop(str(at), None)) is not None:
            os.close(fd)

    def _hear(queue: select.kqueue) -> None:
        while True:
            for event in queue.control(None, 16):
                with _WAITS_LOCK:
                    at = next((at for at, fd in _OPENED.items() if fd == event.ident), None)
                    if at is not None and event.fflags & (select.KQ_NOTE_DELETE | select.KQ_NOTE_RENAME):
                        os.close(_OPENED.pop(at))
                _wake(at)


def _listened(subject: Path) -> tuple[Hashable, str]:
    """Where a wait on *subject* listens and the name it waits on there: the nearest level that stands, within its data
    root (an absent home raises the listen's `FileNotFoundError`). A level made between the listen and the look after
    it starts the climb over, its listen dropped where no wait is filed. Held under `_WAITS_LOCK`."""
    level = subject
    while True:
        try:
            place = _listen(level)
        except FileNotFoundError:
            if _from_root(level.parent) is None:
                raise
            level = level.parent
            continue
        if level == subject or not os.path.isdir(long_form(level)):
            return place, level.name
        if place not in _WAITS:
            _unlisten(place)
        level = subject


class Listening:
    """A wait on writes for its block's span, its loop's alone: what it listens to moves with each `listen`, and a wake
    since `rung` last returned is kept for the next, so no write falls between a read and the wait after it."""

    def __init__(self) -> None:
        self._loop, self._rung = asyncio.get_running_loop(), asyncio.Event()
        self._filed: set[tuple[Hashable, str]] = set()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        with _WAITS_LOCK:
            self._unfile(self._filed)

    def _woken(self) -> None:
        # Suppressed: one closed loop would kill the one thread that wakes every wait of the process.
        with contextlib.suppress(RuntimeError):
            self._loop.call_soon_threadsafe(self._rung.set)

    def _unfile(self, gone: set[tuple[Hashable, str]]) -> None:
        for at, name in gone:
            if (waits := _WAITS.get(at)) is not None:
                waits.discard((name, self._woken))
                if not waits:
                    del _WAITS[at]
                    _unlisten(at)

    def listen(self, *subjects: Path) -> None:
        """Listens to each of *subjects* and to nothing else, asked anew before each read, so a directory made anew is
        heard; it makes none, and a subject not there yet is heard where it would appear (`_listened`)."""
        with _WAITS_LOCK:
            # Filed as each is listened, so a raise past one leaves none listened unfiled.
            now: set[tuple[Hashable, str]] = set()
            for subject in subjects:
                place, name = heard = _listened(subject)
                _WAITS.setdefault(place, set()).add((name, self._woken))
                now.add(heard)
                self._filed.add(heard)
            self._unfile(self._filed - now)
            self._filed = now

    async def rung(self, until: float | None = None) -> None:
        """Returns at the next wake, or at the wall-clock instant *until*, when what no write marks is known to move."""
        with contextlib.suppress(TimeoutError):
            async with asyncio.timeout(None if until is None else max(0.0, until - time.time())):
                await self._rung.wait()
        self._rung.clear()

    async def until[T](self, take: Callable[[], T | None], *subjects: Path) -> T:
        """What *take* first answers, read once it listens to each of *subjects* and again at each write to one, its
        whole span: no clock, so a loaded desk reads as an idle one. What a gone subject means is *take*'s. *take*
        writes nothing in a subject's directory, or it wakes itself (Windows hears every write there)."""
        assert subjects, "a wait no write wakes never ends"
        with self:
            while True:
                self.listen(*subjects)
                if (got := take()) is not None:
                    return got
                await self.rung()


# Line i of a keyed lock file names key i, and key i's lock is the byte at `_KEYED_AT + i`, past
# every line: no two keys share a byte, and Windows' mandatory lock never refuses a read of a name.
_KEYED_AT = 1 << 30


class KeyHold:
    """A `KeyedLocks` key's lock, on its wait's own handle where it waited for one (`_waiting_handle`); a second
    release frees nothing."""

    def __init__(self, book: KeyedLocks, slot: int, own: int | None = None) -> None:
        self._book: KeyedLocks | None = book
        self._slot, self._own = slot, own

    def __enter__(self) -> None:
        return None

    def __exit__(self, *_: object) -> None:
        self.release()

    def release(self) -> None:
        if self._book is not None:
            book, self._book = self._book, None
            book.free(self._slot, self._own)


class KeyedLocks:
    """`take_lock` for many fixed-width keys in one file, made once: the kernel drops a key's lock
    with its holder. Off Linux, POSIX's record lock is the process's (a second handle takes a held byte again,
    and its close drops every one), so a process asks its own holds first and keeps one handle, on
    Windows open only while it holds a key, and a key's wait there on a handle of its own (`_waiting_handle`).
    A key is appended once, under the byte before the locks."""

    _books: ClassVar[dict[str, KeyedLocks]] = {}
    _books_lock: ClassVar[threading.Lock] = threading.Lock()

    @classmethod
    def at(cls, path: Path, width: int) -> KeyedLocks:
        with cls._books_lock:
            return cls._books.setdefault(long_form(path), cls(path, width))

    def __init__(self, path: Path, width: int) -> None:
        self._path, self._width = path, width
        self._lock = threading.Lock()
        self._freed = threading.Condition(self._lock)
        self._fd: int | None = None
        self._slots: dict[bytes, int] = {}
        self._read_off: tuple[int, int] | None = None
        # This process's keys, each held or being waited on in the kernel by one thread.
        self._held: set[int] = set()

    def take(self, key: str, *, wait_s: float = 0) -> KeyHold | None:
        """Handed over as its holder lets go, this process's first, then the kernel's, for up to *wait_s*, so ``0`` is
        one try; ``None`` is another holder's, this process's included. A wedged holder refuses its waiter at the
        deadline; a wait given up frees the key it is handed later."""
        if len(name := key.encode("ascii")) != self._width or b"\n" in name:
            raise ValueError(f"{key!r} is no {self._width}-character key")
        deadline = time.monotonic() + wait_s
        with self._lock:
            while (slot := self._slot(self._opened(), name)) in self._held:
                if (left := deadline - time.monotonic()) <= 0 or not self._freed.wait(
                    None if math.isinf(left) else left
                ):
                    self._close_idle()
                    return None
            self._held.add(slot)
            fd = self._opened()
        # Outside the book's lock: another process's holder is waited on, this process's other keys are not.
        at, left = _KEYED_AT + slot, deadline - time.monotonic()

        def held_once_free() -> KeyHold:
            own = _waiting_handle(long_form(self._path))
            try:
                _lock_at(fd if own is None else own, at, block=True)
            except BaseException:
                if own is not None:
                    os.close(own)
                self._let_go(slot)
                raise
            return KeyHold(self, slot, own)

        try:
            if _lock_at(fd, at):
                return KeyHold(self, slot)
            if math.isinf(left):
                return held_once_free()
        except BaseException:
            self._let_go(slot)
            raise
        if left > 0 and (hold := _waited(self._path.name, held_once_free, KeyHold.release, left)) is not None:
            return hold
        # A wait given up keeps its slot this process's until its kernel take is handed and dropped.
        if left <= 0:
            self._let_go(slot)
        return None

    def _opened(self) -> int:
        """Under the lock: the book's one handle. A file remade at the path (its archive deleted) names none of the
        slots read."""
        fd, at = self._fd, long_form(self._path)
        if fd is not None and not self._held and not _names_its_file(at, os.fstat(fd)):
            os.close(fd)
            self._fd, self._read_off = None, None
        if self._fd is None:
            flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0)
            self._fd = _created(self._path, lambda: os.open(at, flags, 0o600))
            st = os.fstat(self._fd)
            if (st.st_dev, st.st_ino) != self._read_off:
                self._slots, self._read_off = {}, (st.st_dev, st.st_ino)
        return self._fd

    def free(self, slot: int, own: int | None = None) -> None:
        if own is not None:
            _unlock_at(own, _KEYED_AT + slot)
            os.close(own)
        else:
            with self._lock:
                assert self._fd is not None, "a key held on no handle"
                _unlock_at(self._fd, _KEYED_AT + slot)
        self._let_go(slot)

    async def once_free(self, key: str) -> KeyHold:
        """*key*, handed over as its holder lets go or dies, this process's or the kernel's, waited on off the loop."""

        def taken() -> KeyHold:
            hold = self.take(key, wait_s=math.inf)
            assert hold is not None, "an endless take returns its hold"
            return hold

        return await _first_handed({key: taken}, KeyHold.release)

    def _let_go(self, slot: int) -> None:
        with self._lock:
            self._held.discard(slot)
            self._freed.notify_all()
            self._close_idle()

    def _close_idle(self) -> None:
        if not self._held and self._fd is not None and not _HOLDS_IDLE_HANDLE:
            fd, self._fd = self._fd, None
            os.close(fd)

    def _slot(self, fd: int, name: bytes) -> int:
        """Under the byte before the locks, waited on in the kernel with no deadline: its holder holds
        it for one read and one line, and dies with it. A key read off the lines (each named once),
        else appended at the last whole one, so a crashed append's torn tail is written over."""
        line = self._width + 1
        _lock_at(fd, _KEYED_AT - 1, block=True)
        try:
            os.lseek(fd, len(self._slots) * line, os.SEEK_SET)
            tail = b""
            while chunk := os.read(fd, 1 << 16):
                tail += chunk
            for at in range(0, len(tail) - line + 1, line):
                self._slots[tail[at : at + line - 1]] = len(self._slots)
            if (slot := self._slots.get(name)) is None:
                if (slot := len(self._slots)) * line + line >= _KEYED_AT - 1:
                    raise RuntimeError(f"{self._path} holds no room for another key")
                os.lseek(fd, slot * line, os.SEEK_SET)
                os.write(fd, name + b"\n")
                self._slots[name] = slot
            return slot
        finally:
            _unlock_at(fd, _KEYED_AT - 1)


def held_lock(path: Path, *, wait_s: float) -> HeldLock:
    if (lock := take_lock(path, wait_s=wait_s)) is None:
        raise TimeoutError(f"{path} stayed locked past {wait_s} s")
    return lock


@contextlib.contextmanager
def probe_lock(path: Path) -> Iterator[bool]:
    """Whether *path* is held, asked without an exclusive hold another probe would read as one."""
    try:
        fd = os.open(long_form(path), os.O_RDONLY)
    except FileNotFoundError:
        yield False
        return
    try:
        yield _excluded(fd)
    finally:
        os.close(fd)


def write_lock_name(name: str) -> str:
    """Dot-named, which the cycle file listing skips; a ledger's is never retired, since making it per line is the
    cost, and a fold checkpoint's goes with it (`drop_checkpoints`)."""
    return f".{name}.lock"


# An archive's every key, one byte each: its walks' claims and its files' write locks, so no lock file piles up per
# archive file (thousands on a desk) and none is ever retired under a second writer.
ARCHIVE_LOCKS_FILE = "keys.lock"
_ARCHIVE_FILE = re.compile(rf"((?:{PROJECTS_DIR}|{re.escape(ARCHIVE_HOMES_DIR)})/[^/]+/{MEASUREMENTS_DIR})/(.+)")


def archive_locks(measurements: Path) -> KeyedLocks:
    return KeyedLocks.at(measurements / ARCHIVE_LOCKS_FILE, ADDRESS_HEX)


def keyed_hold(rel: str) -> bool:
    """Whether the file at *rel* from the data root (a path or a glob) writes under its archive's `keys.lock`, never a
    lock file of its own."""
    return _ARCHIVE_FILE.fullmatch(rel) is not None


def _archive_hold(path: Path) -> KeyHold | None:
    """An archive file's write lock, its key its path under the archive (`archive_locks`); ``None`` off an archive."""
    if (placed := homed(path)) is None or (filed := _ARCHIVE_FILE.fullmatch(placed[1])) is None:
        return None
    key = stable_hash(filed[2], length=ADDRESS_HEX)
    if (hold := archive_locks(placed[0] / filed[1]).take(key, wait_s=LOCK_TIMEOUT)) is None:
        raise TimeoutError(f"{path}'s write lock, key {key} of {ARCHIVE_LOCKS_FILE}, stayed held past {LOCK_TIMEOUT} s")
    return hold


@contextlib.contextmanager
def write_lock(path: Path) -> Iterator[None]:
    """The file's one write lock. Windows runs `O_APPEND` as seek-then-write, so two unlocked appends overwrite one
    record; a read-and-rewrite holds it too, so two edits never both read the file the other is about to replace. Held
    for that one write, so its wait is that write's, never a gate's: the loop may take it."""
    lock: KeyHold | HeldLock | None
    if (lock := _archive_hold(path)) is None:
        lock_path = path.with_name(write_lock_name(path.name))
        if (lock := _taken(lock_path, LOCK_TIMEOUT)) is None:
            raise TimeoutError(f"{lock_path} stayed locked past {LOCK_TIMEOUT} s")
    with lock:
        yield


# Name → (inode, end, mtime) after this process's last append there, which landed whole: an inode
# number outlives its file, the write time of a re-created one does not. Only a speed-up: a miss
# costs one read-access open, which Windows' scanner answers by reading the whole file.
_APPENDED: dict[str, tuple[int, int, int]] = {}
_APPENDED_HELD = 4096


def append_line(path: Path, line: bytes, *, durable: bool = False) -> range:
    """Reopened per call, never held: a held handle blocks a stub fork's delete on Windows.

    Under the lock no append is in flight, so an unterminated last line is a crashed one: it is cut back to the last
    newline before this line lands. No reader counted those bytes (`complete_lines`, `FileMark.end`), and the append
    that wrote them never returned. A file still ending where this process's last append left it is opened append-only:
    it ends on a line written whole. A durable row's line, or one its writer calls *durable*, is fsynced before it
    returns (`write_bytes`); any other is flushed."""
    with appending(path, durable=durable) as put:
        return put(line)


@contextlib.contextmanager
def appending(path: Path, *, durable: bool = False) -> Iterator[Callable[[bytes], range]]:
    """`append_line` held: what is read of *path* under it is what the line lands after, so a
    writer refusing a line the file already holds refuses it inside the write."""
    name, durable = long_form(path), _durable(path) or durable
    with write_lock(path):
        try:
            yield lambda line: _append_held(name, line + b"\n", durable=durable)
        finally:
            stamp(path)


def _append_held(name: str, data: bytes, *, durable: bool) -> range:
    with open_append(name) as f:
        st = os.fstat(f.fileno())
        if not st.st_size or _APPENDED.get(name) == (st.st_ino, st.st_size, st.st_mtime_ns):
            return _landed(name, f, data, durable=durable)
    with _created(Path(name), lambda: open(name, "r+b")) as f:
        if size := f.seek(0, os.SEEK_END):
            f.seek(size - 1)
            if f.read(1) != b"\n":
                f.truncate(size - len(_last_line(f, size)))
    with open_append(name) as f:
        return _landed(name, f, data, durable=durable)


def open_append(path: Path | str) -> IO[bytes]:
    """Created 0600, as the atomic writer's `mkstemp` is; `O_BINARY` keeps Windows from translating `\\n`."""
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0)
    return os.fdopen(_created(Path(path), lambda: os.open(long_form(path), flags, 0o600)), "ab")


def _landed(name: str, f: IO[bytes], data: bytes, *, durable: bool) -> range:
    f.write(data)
    if durable:
        _synced(f)
    else:
        f.flush()
    end = f.tell()
    if len(_APPENDED) >= _APPENDED_HELD:
        _APPENDED.clear()
    st = os.fstat(f.fileno())
    _APPENDED[name] = (st.st_ino, end, st.st_mtime_ns)
    return range(end - len(data), end)


class Appended(NamedTuple):
    """The lines a batch wrote, as written, and the bytes they landed at, each newline included."""

    lines: tuple[bytes, ...]
    at: range

    def each(self) -> Iterator[tuple[bytes, range]]:
        start = self.at.start
        for line in self.lines:
            yield line, range(start, start := start + len(line) + 1)


def append_jsonl(path: Path, *rows: dict[str, Any]) -> Appended:
    """A shown-only or prune-rewritten file's appender (`read_model.py::Log` takes the rest): one locked write."""
    lines = tuple(json.dumps(row, ensure_ascii=False).encode("utf-8") for row in rows)
    return Appended(lines, append_line(path, b"\n".join(lines)))


class FileMark(NamedTuple):
    """How far a line file was read, and what says a later handle is still that file."""

    end: int
    # The handle's, which a read stamps; `None` where none is known: the file was absent (`ABSENT`), so whatever an
    # append has put there since is all tail, or a fold checkpoint carries the mark across processes.
    inode: int | None
    # The last line read, ending at `end`: an inode outlives its file, so a delete and a re-mint
    # pass every stat test, and only the bytes say the file is the one read.
    last: bytes = b""


ABSENT = FileMark(0, None)


def holds_mark(fh: IO[bytes], mark: FileMark) -> bool:
    """The one identity rule: *fh* is the file *mark* read, grown by appends alone, which only its bytes prove (`last`
    at its offset). A mark naming an inode refuses any other before a read; one naming none, a fold checkpoint's, is
    proved by the bytes alone, since a copy keeps every byte and no inode, and the read adopts the handle's
    (`read_tail`)."""
    st = os.fstat(fh.fileno())
    if mark.inode not in (None, st.st_ino) or st.st_size < mark.end:
        return False
    fh.seek(mark.end - len(mark.last))
    return fh.read(len(mark.last)) == mark.last


def complete_lines(fh: IO[bytes]) -> Iterator[bytes]:
    """Every line reader's one rule: an unterminated last line is an append in flight, and is not read."""
    for raw in fh:
        if not raw.endswith(b"\n"):
            return
        yield raw


class Tail(NamedTuple):
    lines: list[bytes]
    mark: FileMark
    # Read from the start: nothing was read before, or the file read is gone or was rewritten.
    whole: bool


def read_tail(path: Path, mark: FileMark) -> Tail:
    """Every line past *mark* while the file is the one *mark* read; every line otherwise."""
    try:
        with open_bytes_robust(path) as f:
            whole, inode = mark == ABSENT or not holds_mark(f, mark), os.fstat(f.fileno()).st_ino
            at = FileMark(0, inode) if whole else mark._replace(inode=inode)
            f.seek(at.end)
            lines: list[bytes] = []
            for raw in complete_lines(f):
                lines.append(raw)
                at = FileMark(at.end + len(raw), at.inode, raw)
    except FileNotFoundError:
        return Tail([], ABSENT, whole=True)
    return Tail(lines, at, whole)


def _read_marked(path: Path) -> tuple[list[str], FileMark]:
    tail = read_tail(path, ABSENT)
    return [raw.decode("utf-8") for raw in tail.lines], tail.mark


def read_lines(path: Path) -> list[str]:
    return _read_marked(path)[0]


_TAIL_STEP = 4096


def _last_line(f: IO[bytes], end: int) -> bytes:
    start = max(0, end - _TAIL_STEP)
    while True:
        f.seek(start)
        held = f.read(end - start)
        cut = held.rfind(b"\n", 0, len(held) - 1)
        if cut != -1 or start == 0:
            return held[cut + 1 :]
        start = max(0, start - _TAIL_STEP)


class PairWrite(NamedTuple):
    """A line file and its companion rewritten together; ``None`` is an absent companion."""

    lines: Iterable[str]
    # What the companion holds while the lines swap, so it must carry every fact either line state leans on.
    bridge: bytes | None
    companion: bytes | None


class _Companion(NamedTuple):
    path: Path
    held: bytes | None
    write: PairWrite


def _put(path: Path, data: bytes | None, *, held: bytes | None) -> None:
    if data == held:
        return
    if data is None:
        unlink_robust(path)
    else:
        write_bytes(path, data)


def _swap(path: Path, mark: FileMark, lines: Iterable[str], companion: _Companion | None) -> bool:
    data = "".join(lines).encode("utf-8")
    # Only the swap is locked: a big rewrite outlasts `LOCK_TIMEOUT`, where an appender gives up.
    with write_lock(path):
        try:
            with open_bytes_robust(path) as f:
                if not holds_mark(f, mark):
                    return False
                f.seek(mark.end)
                tail = f.read()
        except FileNotFoundError:
            if mark.inode is not None:
                return False
            tail = b""
        if companion is not None:
            if read_bytes_optional(companion.path) != companion.held:
                return False
            _put(companion.path, companion.write.bridge, held=companion.held)
        # Rewritten to nothing is no file, as an absent line file reads empty.
        if body := data + tail:
            write_bytes(path, body)
        else:
            unlink_robust(path)
        if companion is not None:
            _put(companion.path, companion.write.companion, held=companion.write.bridge)
    return True


_REWRITE_ATTEMPTS = 3
# What one rewrite attempt read and would write; ``None`` lines write nothing.
type _Attempt[T] = tuple[FileMark, Iterable[str] | None, _Companion | None, T]


def _rewritten[T](path: Path, attempt: Callable[[], _Attempt[T]]) -> T:
    for _ in range(_REWRITE_ATTEMPTS):
        mark, lines, companion, result = attempt()
        if lines is None or _swap(path, mark, lines, companion):
            return result
    raise ConflictError(
        f"{path.name} was rewritten by another writer during each of {_REWRITE_ATTEMPTS} "
        "attempts, so this rewrite was not applied. Try again."
    )


def rewrite_lines[T](path: Path, transform: Callable[[list[str]], tuple[Iterable[str] | None, T]]) -> T:
    """*transform* reruns on a lost race, so it returns its result and never accumulates one;
    ``None`` lines write nothing."""

    def attempt() -> _Attempt[T]:
        held, mark = _read_marked(path)
        lines, result = transform(held)
        return mark, lines, None, result

    return _rewritten(path, attempt)


def rewrite_pair[T](
    path: Path, companion: Path, transform: Callable[[list[str], bytes | None], tuple[PairWrite | None, T]]
) -> T:
    """`rewrite_lines` with a companion no appender touches, swapped under the same lock and refused if
    it changed since read: bridge, then lines, then its final bytes, so no instant holds a fact in neither."""

    def attempt() -> _Attempt[T]:
        held, mark = _read_marked(path)
        beside = read_bytes_optional(companion)
        write, result = transform(held, beside)
        if write is None:
            return mark, None, None, result
        return mark, write.lines, _Companion(companion, beside, write), result

    return _rewritten(path, attempt)


def replace_lines[T](path: Path, build: Callable[[], tuple[Iterable[str], T]]) -> T:
    """`rewrite_lines` for lines built elsewhere: only what lands past the end mark is read, and carried."""

    def attempt() -> _Attempt[T]:
        # Locked, so no append is in flight: a torn fragment a crashed append left is counted in
        # the mark, so it drops, and only what lands past the mark is carried.
        mark = ABSENT
        with write_lock(path), contextlib.suppress(FileNotFoundError), open_bytes_robust(path) as f:
            st = os.fstat(f.fileno())
            mark = FileMark(st.st_size, st.st_ino, _last_line(f, st.st_size))
        lines, result = build()
        return mark, lines, None, result

    return _rewritten(path, attempt)


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    write_bytes(path, text.encode("utf-8"))
