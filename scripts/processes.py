"""A check's door to a child: spawning it, reading it, git, the cache homes and the locks. Stdlib only: the
gate imports this before it has chosen its interpreter."""

import contextlib
import ctypes
import os
import subprocess
import sys
import threading
import time
from collections.abc import Iterator, Sequence
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

Outcome = tuple[int, str]

_KILL_ON_JOB_CLOSE = 0x2000
_EXTENDED_LIMIT_INFORMATION = 9
_QUERY_LIMITED_INFORMATION = 0x1000
_ERROR_ACCESS_DENIED = 5
_STILL_ACTIVE = 259


class _Basic(ctypes.Structure):
    _fields_ = (
        ("per_process_user_time", ctypes.c_longlong),
        ("per_job_user_time", ctypes.c_longlong),
        ("limit_flags", ctypes.c_ulong),
        ("minimum_working_set", ctypes.c_size_t),
        ("maximum_working_set", ctypes.c_size_t),
        ("active_process_limit", ctypes.c_ulong),
        ("affinity", ctypes.c_size_t),
        ("priority_class", ctypes.c_ulong),
        ("scheduling_class", ctypes.c_ulong),
    )


class _Extended(ctypes.Structure):
    _fields_ = (
        ("basic", _Basic),
        ("io_counters", ctypes.c_ulonglong * 6),
        ("process_memory_limit", ctypes.c_size_t),
        ("job_memory_limit", ctypes.c_size_t),
        ("peak_process_memory", ctypes.c_size_t),
        ("peak_job_memory", ctypes.c_size_t),
    )


if sys.platform == "win32":
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.CreateJobObjectW.restype = ctypes.c_void_p
    _kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    _kernel32.SetInformationJobObject.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong)
    _kernel32.AssignProcessToJobObject.argtypes = (ctypes.c_void_p, ctypes.c_void_p)
    _kernel32.OpenProcess.restype = ctypes.c_void_p
    _kernel32.OpenProcess.argtypes = (ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong)
    _kernel32.CloseHandle.argtypes = (ctypes.c_void_p,)
    _kernel32.GetExitCodeProcess.argtypes = (ctypes.c_void_p, ctypes.c_void_p)


def alive(pid: int) -> bool:
    if sys.platform == "win32":
        process = _kernel32.OpenProcess(_QUERY_LIMITED_INFORMATION, False, pid)
        if not process:
            # Denied is a process this user may not query; any other refusal is no process.
            return ctypes.get_last_error() == _ERROR_ACCESS_DENIED
        try:
            code = ctypes.c_ulong()
            if not _kernel32.GetExitCodeProcess(process, ctypes.byref(code)):
                raise ctypes.WinError(ctypes.get_last_error())
            return code.value == _STILL_ACTIVE
        finally:
            _kernel32.CloseHandle(process)
    else:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass
        return True


def end_children_with_this_process() -> None:
    """Windows only: POSIX reaps a foreground tree through its process group."""
    if sys.platform == "win32":
        limits = _Extended()
        limits.basic.limit_flags = _KILL_ON_JOB_CLOSE
        job = _kernel32.CreateJobObjectW(None, None)
        if not (
            job
            and _kernel32.SetInformationJobObject(
                job, _EXTENDED_LIMIT_INFORMATION, ctypes.byref(limits), ctypes.sizeof(limits)
            )
            and _kernel32.AssignProcessToJobObject(job, _kernel32.GetCurrentProcess())
        ):
            raise ctypes.WinError(ctypes.get_last_error())


def run(argv: Sequence[str], cwd: Path, *, input: str | None = None, apart: bool = False, **extra_env: str) -> Outcome:
    """Its exit code and what it said; *apart* reads stdout alone where the caller parses it as data
    (a sha, a listing, a table), its stderr after it only on a failure."""
    with spawned(argv, cwd, fed=input is not None, apart=apart, **extra_env) as proc:
        out, err = proc.communicate(input)
    return proc.returncode, (out + err if proc.returncode and err else out).strip()


def spawned(
    argv: Sequence[str], cwd: Path, *, fed: bool = False, apart: bool = False, **extra_env: str
) -> subprocess.Popen[str]:
    """A child, its output piped and its input too where *fed*. Its stderr is its stdout's pipe, so each
    line reads where it was said; *apart* pipes it alone for a caller whose stdout is data or a protocol
    (`git`, `engine_probes.py::EngineHost`). The one door every gate child opens by."""
    return subprocess.Popen(
        list(argv),
        cwd=cwd,
        env={**os.environ, "PYTHONIOENCODING": "utf-8", **extra_env},
        stdin=subprocess.PIPE if fed else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE if apart else subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    )


def git(*args: str, input: str | None = None, cwd: Path = REPO) -> Outcome:
    """Long paths on: a data home's tracked fixture passes Windows' 260 characters in a checkout under the temp dir."""
    return run(["git", "-c", "core.longpaths=true", *args], cwd, input=input, apart=True)


def branch_base() -> tuple[str, str]:
    """The line HEAD left and their merge-base: of the lines (`origin/land/*`, `origin/release/*`,
    `origin/main`), the one whose merge-base is the fewest commits behind HEAD. Where a line holds HEAD,
    nothing is committed past the lines and HEAD is its own base. A branch's own pushed remote is no
    line. What `gate.py --changed` reads the tree against."""
    _, head = git("rev-parse", "HEAD")
    _, refs = git(
        "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/land", "refs/remotes/origin/release"
    )
    found: list[tuple[int, str, str]] = []
    for ref in (*filter(None, refs.split("\n")), "origin/main"):
        code, base = git("merge-base", "HEAD", ref)
        if code == 0:
            _, ahead = git("rev-list", "--count", f"{base.strip()}..HEAD")
            found.append((int(ahead), ref, base.strip()))
    if not found or min(found)[0] == 0:
        return "HEAD", head.strip()
    _, ref, base = min(found)
    return ref, base


def locked(fd: int) -> bool:
    # Byte 0 is the lock; the holder's name is written after it, where a waiter can read it.
    os.lseek(fd, 0, os.SEEK_SET)
    try:
        if sys.platform == "win32":
            import msvcrt

            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    return True


@contextlib.contextmanager
def exclusive(path: Path) -> Iterator[None]:
    """Blocks until this process holds *path*'s lock, for a span of seconds: never the gate's own."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT)
    try:
        while not locked(fd):
            time.sleep(0.05)
    except BaseException:  # an interrupted wait holds nothing to release
        os.close(fd)
        raise
    try:
        yield
    finally:
        if sys.platform == "win32":
            import msvcrt

            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        os.close(fd)  # POSIX drops the flock with its last descriptor


def replace_changed(path: Path, content: str) -> bool:
    """*content* swapped in whole, and only where it differs: an unchanged file is never written."""
    data = content.encode("utf-8")
    with contextlib.suppress(FileNotFoundError):
        if path.read_bytes() == data:
            return False
    staged = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    try:
        staged.write_bytes(data)
        # Retried as `store/io.py::_atomic_replace` is: Windows fails with WinError 5 while a reader
        # holds the destination.
        for attempt in range(3):
            try:
                os.replace(staged, path)
                break
            except PermissionError:
                if attempt == 2:
                    raise
                time.sleep(0.1)
    finally:
        staged.unlink(missing_ok=True)
    return True


def clone_root() -> Path:
    """The clone's main tree, which every worktree and every pushed tip shares; a tree in no clone
    (a `git archive` copy) shares it with nothing, so it is its own."""
    rc, common = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    return REPO if rc else Path(common.strip()).parent


#: The gate's cache directory's name, in the clone's main tree and in each worktree.
GATE_CACHE = ".gate_cache"
#: mypy's cache, one directory per platform (`gatehouse/python_tools.py::mypy`).
MYPY_CACHE = "mypy"
#: The kept greens (`last_green.py::LastGreen`).
GREENS = "greens.json"
#: The heavy lock (`queue_behind_siblings`).
GATE_LOCK = "gate.lock"
#: The legs the last offline run of a tree built (`legs_home`).
LEGS = "legs"


def lock_name(name: str) -> str:
    """The lock beside the file *name*, held by each writer merging into it."""
    return f"{name}.lock"


def clone_cache() -> Path:
    """The clone's `.gate_cache`, every worktree's and every pushed tip's: only what is keyed by
    content (a tree's green) and the heavy lock."""
    cache = clone_root() / GATE_CACHE
    cache.mkdir(exist_ok=True)
    return cache


def tree_cache() -> Path:
    """This worktree's own `.gate_cache`: every home a check of this tree writes, so
    no sibling worktree's check deletes or holds a file of this one's."""
    cache = REPO / GATE_CACHE
    cache.mkdir(exist_ok=True)
    return cache


def legs_home() -> Path:
    """Where this tree's offline run lays its legs, `<workspace>/<leg>/`, each build over the last."""
    return Path(long_path(tree_cache() / LEGS))


def long_path(p: Path) -> str:
    # A cycle tree nests past Windows MAX_PATH=260 under a deep home; the prefix lifts it. The gate's
    # own: it spells before the venv exists, so it imports no `config/paths.py::long_form`.
    s = str(p.resolve())
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\?\\") else s


def queue_behind_siblings(label: str) -> None:
    """One heavy job per clone at a time, every worktree's included: an OS lock, dropped when we exit.
    It guards the box's memory only, since each worktree's homes are its own (`tree_cache`), and an
    entry point alone takes it (the gate, `queue_then.py`), never the heavy work a holder starts."""
    path = clone_cache() / GATE_LOCK
    # Never closed: the process holds the lock to its end, whichever way it ends.
    fd = os.open(path, os.O_RDWR | os.O_CREAT)
    # No timeout: a whole gate legitimately holds it for many minutes, and a dead holder's lock
    # is gone with its process, so only a hung live holder blocks — re-named on a beat until killed.
    began = time.monotonic()
    said: tuple[str | None, float] = (None, 0.0)
    while not locked(fd):
        with path.open("rb") as held:
            held.seek(1)
            holder = held.read().decode(errors="replace") or "a sibling"
        waited = time.monotonic() - began
        if holder != said[0] or waited - said[1] >= 60:
            print(f"{label}: waiting on {holder} ({waited / 60:.0f} min so far)", flush=True)
            said = holder, waited
        time.sleep(2)
    os.ftruncate(fd, 1)
    os.lseek(fd, 1, os.SEEK_SET)
    since = time.strftime("%H:%M:%S")
    os.write(fd, f"{label} in {REPO}, pid {os.getpid()}, since {since}".encode())
