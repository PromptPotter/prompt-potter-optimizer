"""A check's door to a child: spawning it in its check's metered group, reading it, git, the cache homes
and the locks. Stdlib only: the gate imports this before it has chosen its interpreter. The schedule's
own halves are `metering.py` (peaks, CPU-s, free memory) and `gate_upkeep.py` (walls, pruning, the queue)."""

import contextlib
import ctypes
import os
import subprocess
import sys
import threading
import time
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

Outcome = tuple[int, str]

_KILL_ON_JOB_CLOSE = 0x2000
_EXTENDED_LIMIT_INFORMATION = 9
# A child starts suspended and joins its check's job before it can start a grandchild.
_CREATE_SUSPENDED = 0x4
_SET_QUOTA_TERMINATE_RESUME = 0x0100 | 0x0001 | 0x0800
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
    _kernel32.QueryInformationJobObject.argtypes = (
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.c_void_p,
    )
    _kernel32.OpenProcess.restype = ctypes.c_void_p
    _kernel32.OpenProcess.argtypes = (ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong)
    _kernel32.CloseHandle.argtypes = (ctypes.c_void_p,)
    _kernel32.GetExitCodeProcess.argtypes = (ctypes.c_void_p, ctypes.c_void_p)
    _kernel32.K32GetProcessMemoryInfo.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong)
    _ntdll = ctypes.WinDLL("ntdll")
    _ntdll.NtResumeProcess.argtypes = (ctypes.c_void_p,)
    _ntdll.NtResumeProcess.restype = ctypes.c_long  # NTSTATUS


@dataclass(frozen=True, eq=False)
class MeteredGroup:
    """Every process one check starts, metered as one. On Windows a job object holds them, so its
    peak and CPU-s are the whole tree's; off Windows, `roots` are the children its `run` has open."""

    handle: int | None = None
    roots: set[int] = field(default_factory=set)


class _Metered(threading.local):
    """The group a running check spawns into. Off Windows its CPU-s is `cpu`: the CPU-s of every
    child this check's `run` reaped, `None` outside a metered check."""

    group: MeteredGroup | None = None
    cpu: float | None = None


if sys.platform != "win32":

    class _Child(subprocess.Popen[str]):
        """A child whose reaping reads its rusage: its CPU-s, the descendants it waited on in."""

        def _try_wait(self, wait_flags: int) -> tuple[int, int]:
            pid, status, usage = os.wait4(self.pid, wait_flags)
            if pid and metered.cpu is not None:
                metered.cpu += usage.ru_utime + usage.ru_stime
            return pid, status


metered = _Metered()


def _join_job(job: int, pid: int) -> None:
    if sys.platform == "win32":
        process = _kernel32.OpenProcess(_SET_QUOTA_TERMINATE_RESUME, False, pid)
        try:
            if not (process and _kernel32.AssignProcessToJobObject(job, process)):
                raise ctypes.WinError(ctypes.get_last_error())
            # A child left suspended would hang `communicate()` with no error.
            if status := _ntdll.NtResumeProcess(process):
                raise OSError(f"NtResumeProcess: NTSTATUS {status & 0xFFFFFFFF:#010x}")
        finally:
            _kernel32.CloseHandle(process)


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


def run(
    argv: Sequence[str],
    cwd: Path,
    *,
    input: str | None = None,
    apart: bool = False,
    unmetered: bool = False,
    **extra_env: str,
) -> Outcome:
    """Its exit code and what it said; *apart* reads stdout alone where the caller parses it as data
    (a sha, a listing, a table), its stderr after it only on a failure; *unmetered* starts it outside
    its check's group, a step whose peak is not the check's to hold (`python_tools.py::pytest`)."""
    with spawned(argv, cwd, fed=input is not None, apart=apart, unmetered=unmetered, **extra_env) as proc:
        out, err = proc.communicate(input)
    return proc.returncode, (out + err if proc.returncode and err else out).strip()


@contextlib.contextmanager
def spawned(
    argv: Sequence[str], cwd: Path, *, fed: bool = False, apart: bool = False, unmetered: bool = False, **extra_env: str
) -> Iterator[subprocess.Popen[str]]:
    """A child in this thread's metered group (none where *unmetered*), its output piped and its input
    too where *fed*: in the group's job on Windows, among its roots off it, where its reaping counts
    its CPU-s (`_Child`).
    Its stderr is its stdout's pipe, so each line reads where it was said; *apart* pipes it alone for
    a caller whose stdout is data or a protocol (`git`, `engine_probes.py::EngineHost`).
    The one door every gate child opens by; the caller reads it while it runs."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", **extra_env}
    group = None if unmetered else metered.group
    handle = None if group is None else group.handle
    spawn: type[subprocess.Popen[str]] = subprocess.Popen
    if sys.platform != "win32":
        spawn = _Child
    with spawn(
        list(argv),
        cwd=cwd,
        env=env,
        stdin=subprocess.PIPE if fed else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE if apart else subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        creationflags=0 if handle is None else _CREATE_SUSPENDED,
    ) as proc:
        if handle is not None:
            try:
                _join_job(handle, proc.pid)
            except OSError:
                proc.kill()
                raise
        elif group is not None:
            group.roots.add(proc.pid)
        try:
            yield proc
        finally:
            if group is not None:
                group.roots.discard(proc.pid)


def git(*args: str, input: str | None = None) -> Outcome:
    return run(["git", *args], REPO, input=input, apart=True)


def branch_base() -> tuple[str, str]:
    """The line the branch was cut from and its merge-base with HEAD: its upstream when set, else
    the `origin/land/*`, `origin/release/*` or `origin/main` whose merge-base is the fewest commits
    behind HEAD. What `gate.py --changed` and the surface ledger both read a branch against. A line that
    already holds HEAD (the branch's own pushed remote, a detached tip's) is never the one it left: read
    against it, the tip moved nothing; where every line holds it, HEAD is its own base."""
    _, head = git("rev-parse", "HEAD")

    def left(ref: str) -> tuple[int, str, str] | None:
        code, base = git("merge-base", "HEAD", ref)
        if code != 0 or base.strip() == head.strip():
            return None
        _, ahead = git("rev-list", "--count", f"{base.strip()}..HEAD")
        return int(ahead), ref, base.strip()

    code, upstream = git("rev-parse", "--abbrev-ref", "@{upstream}")
    if code == 0 and upstream.strip() and (cut := left(upstream.strip())):
        return cut[1], cut[2]
    _, refs = git(
        "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/land", "refs/remotes/origin/release"
    )
    found = [cut for ref in (*filter(None, refs.split("\n")), "origin/main") if (cut := left(ref))]
    if not found:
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
#: The leg store: each leg by the content it reaches (`leg_store.py::Stored`).
LEG_STORE = "legs"
#: The surface ledger's kept facts and counts (`complexity_ledger.py::_FACTS`).
SURFACE_LEDGER = "surface-ledger"


def lock_name(name: str) -> str:
    """The lock beside the file *name*, held by each writer merging into it."""
    return f"{name}.lock"


def clone_cache() -> Path:
    """The clone's `.gate_cache`, every worktree's and every pushed tip's: only what is keyed by
    content (a blob's facts, a tree's green, a sha's count) and the heavy lock (`CLONE_CACHE_HOMES`)."""
    cache = clone_root() / GATE_CACHE
    cache.mkdir(exist_ok=True)
    return cache


def tree_cache() -> Path:
    """This worktree's own `.gate_cache`: every home a check of this tree writes (`TREE_CACHE_HOMES`), so
    no sibling worktree's check deletes or holds a file of this one's."""
    cache = REPO / GATE_CACHE
    cache.mkdir(exist_ok=True)
    return cache


def long_path(p: Path) -> str:
    # A cycle tree nests past Windows MAX_PATH=260 under a deep home; the prefix lifts it. The gate's
    # own: it spells before the venv exists, so it imports no `config/paths.py::long_form`.
    s = str(p.resolve())
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\?\\") else s
