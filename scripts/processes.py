"""Stdlib only: the gate imports this before it has chosen its interpreter."""

import contextlib
import ctypes
import json
import os
import re
import shutil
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
_BASIC_ACCOUNTING_INFORMATION = 1
_BASIC_PROCESS_ID_LIST = 3
# A child starts suspended and joins its check's job before it can start a grandchild.
_CREATE_SUSPENDED = 0x4
_SET_QUOTA_TERMINATE_RESUME = 0x0100 | 0x0001 | 0x0800
_QUERY_LIMITED_INFORMATION = 0x1000
_VM_READ = 0x0010
_ERROR_INVALID_PARAMETER = 87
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


class _Accounting(ctypes.Structure):  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION
    _fields_ = (
        ("total_user_time", ctypes.c_longlong),  # 100 ns ticks
        ("total_kernel_time", ctypes.c_longlong),
        ("this_period_user_time", ctypes.c_longlong),
        ("this_period_kernel_time", ctypes.c_longlong),
        *((f"count{i}", ctypes.c_ulong) for i in range(4)),
    )


class _ProcessIds(ctypes.Structure):  # JOBOBJECT_BASIC_PROCESS_ID_LIST, room for a check's processes
    _fields_ = (("assigned", ctypes.c_ulong), ("listed", ctypes.c_ulong), ("ids", ctypes.c_size_t * 1024))


class _MemoryCounters(ctypes.Structure):  # PROCESS_MEMORY_COUNTERS
    _fields_ = (
        ("cb", ctypes.c_ulong),
        ("page_faults", ctypes.c_ulong),
        *((f"field{i}", ctypes.c_size_t) for i in range(6)),
        ("pagefile_usage", ctypes.c_size_t),  # the commit charge a job's peak counts
        ("peak_pagefile_usage", ctypes.c_size_t),
    )


class _MemoryStatus(ctypes.Structure):  # MEMORYSTATUSEX
    _fields_ = (
        ("length", ctypes.c_ulong),
        ("load", ctypes.c_ulong),
        ("total_phys", ctypes.c_ulonglong),
        ("avail_phys", ctypes.c_ulonglong),
        *((f"field{i}", ctypes.c_ulonglong) for i in range(5)),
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


def held_mb(groups: Sequence[MeteredGroup]) -> list[int | None]:
    """What each group's processes hold now: their commit charge on Windows, as its peak counts; their
    resident set off it, each open child and its descendants off ONE read of `ps`. ``None`` where the
    read failed: that group's use is unknown, never 0."""
    if sys.platform == "win32":
        return [_committed_mb(group.handle) for group in groups]
    else:
        return _resident_mb(groups)


def _resident_mb(groups: Sequence[MeteredGroup]) -> list[int | None]:
    try:
        code, table = run(["ps", "-A", "-o", "pid=,ppid=,rss="], REPO)
        rows = None if code else [tuple(map(int, line.split())) for line in table.splitlines()]
    except OSError, ValueError:
        rows = None
    if rows is None:
        return [None] * len(groups)
    children: dict[int, list[int]] = {}
    for pid, ppid, _rss in rows:
        children.setdefault(ppid, []).append(pid)
    rss = {pid: kb for pid, _, kb in rows}
    held: list[int | None] = []
    for group in groups:
        tree, todo = set[int](), list(set(group.roots))
        while todo:
            if (pid := todo.pop()) not in tree:
                tree.add(pid)
                todo.extend(children.get(pid, ()))
        held.append(sum(rss.get(pid, 0) for pid in tree) >> 10)
    return held


if sys.platform == "win32":

    def _committed_mb(handle: int | None) -> int | None:
        listed = _ProcessIds()
        if not _kernel32.QueryInformationJobObject(
            handle, _BASIC_PROCESS_ID_LIST, ctypes.byref(listed), ctypes.sizeof(listed), None
        ):
            return None
        held = 0
        for pid in listed.ids[: listed.listed]:
            process = _kernel32.OpenProcess(_QUERY_LIMITED_INFORMATION | _VM_READ, False, pid)
            if not process:
                if ctypes.get_last_error() == _ERROR_INVALID_PARAMETER:  # it exited since the list
                    continue
                return None
            try:
                counters = _MemoryCounters(cb=ctypes.sizeof(_MemoryCounters))
                if not _kernel32.K32GetProcessMemoryInfo(process, ctypes.byref(counters), counters.cb):
                    return None
                held += counters.pagefile_usage
            finally:
                _kernel32.CloseHandle(process)
        return held >> 20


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


def open_group() -> MeteredGroup:
    metered.cpu = None if sys.platform == "win32" else 0.0
    if sys.platform == "win32":
        handle = _kernel32.CreateJobObjectW(None, None)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        return MeteredGroup(handle)
    else:
        return MeteredGroup()


def close_group(group: MeteredGroup) -> tuple[int | None, float | None]:
    """The group's peak committed memory in MB and its processes' CPU-s, then its job object is closed;
    off Windows, no peak and the CPU-s of the children `run` reaped."""
    if sys.platform == "win32":
        usage, accounting = _Extended(), _Accounting()
        queried = _kernel32.QueryInformationJobObject(
            group.handle, _EXTENDED_LIMIT_INFORMATION, ctypes.byref(usage), ctypes.sizeof(usage), None
        ) and _kernel32.QueryInformationJobObject(
            group.handle, _BASIC_ACCOUNTING_INFORMATION, ctypes.byref(accounting), ctypes.sizeof(accounting), None
        )
        _kernel32.CloseHandle(group.handle)
        if not queried:
            raise ctypes.WinError(ctypes.get_last_error())
        ticks = accounting.total_user_time + accounting.total_kernel_time
        return int(usage.peak_job_memory) >> 20, ticks / 1e7
    else:
        cpu, metered.cpu = metered.cpu, None
        return None, cpu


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


def run(argv: Sequence[str], cwd: Path, *, input: str | None = None, **extra_env: str) -> Outcome:
    with spawned(argv, cwd, fed=input is not None, **extra_env) as proc:
        out, err = proc.communicate(input)
    if proc.returncode:
        return proc.returncode, (out + err).strip()
    return 0, out.strip()


@contextlib.contextmanager
def spawned(argv: Sequence[str], cwd: Path, *, fed: bool = False, **extra_env: str) -> Iterator[subprocess.Popen[str]]:
    """A child in this thread's metered group, its output piped and its input too where *fed*: in the
    group's job on Windows, among its roots off it, where its reaping counts its CPU-s (`_Child`).
    The one door every gate child opens by; the caller reads it while it runs."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", **extra_env}
    group = metered.group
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
        stderr=subprocess.PIPE,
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
    return run(["git", *args], REPO, input=input)


def branch_base() -> tuple[str, str]:
    """The line the branch was cut from and its merge-base with HEAD: its upstream when set, else
    the `origin/land/*`, `origin/release/*` or `origin/main` whose merge-base is the fewest commits
    behind HEAD. What `gate.py --changed` and the surface ledger both read a branch against."""
    code, upstream = git("rev-parse", "--abbrev-ref", "@{upstream}")
    if code == 0 and upstream.strip():
        candidates = [upstream.strip()]
    else:
        _, refs = git(
            "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/land", "refs/remotes/origin/release"
        )
        candidates = [*filter(None, refs.split("\n")), "origin/main"]
    found: list[tuple[int, str, str]] = []
    for ref in candidates:
        code, base = git("merge-base", "HEAD", ref)
        if code == 0:
            _, ahead = git("rev-list", "--count", f"{base.strip()}..HEAD")
            found.append((int(ahead), ref, base.strip()))
    _, ref, base = min(found)
    return ref, base


def _locked(fd: int) -> bool:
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
        while not _locked(fd):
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


@dataclass
class Walls:
    """Each named job's wall, in seconds, on the run that last ran it, filed at *path* in the clone's
    cache: an order for a scheduler, never a fact, so no key or verdict reads it. A job never timed
    is unknown, never a zero (`of`)."""

    path: Path
    secs: dict[str, float]
    fresh: dict[str, float] = field(default_factory=dict)

    @classmethod
    def read(cls, path: Path) -> Walls:
        try:
            return cls(path, dict(json.loads(path.read_text(encoding="utf-8"))))
        except OSError, ValueError, TypeError:
            return cls(path, {})

    def of(self, name: str) -> float:
        """Its last wall; `inf` where none was timed, so a longest-first order starts it first."""
        return self.secs.get(name, float("inf"))

    def ran(self, name: str, secs: float) -> None:
        self.fresh[name] = round(secs, 1)

    def file(self) -> None:
        """This run's walls, merged under the file's lock into what a sibling run filed meanwhile."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with exclusive(self.path.with_name(lock_name(self.path.name))):
            merged = Walls.read(self.path).secs | self.fresh
            replace_changed(self.path, json.dumps(merged, indent=1, sort_keys=True) + "\n")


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


def lock_name(name: str) -> str:
    """The lock beside the file *name*, held by each writer merging into it."""
    return f"{name}.lock"


#: Every entry a writer names in the clone's cache: the leg store (`last_green.py::LEG_STORE`), the kept
#: greens and their lock, the heavy lock and the surface ledger's counts (`complexity_ledger.py::_FACTS`).
#: `prune_caches` removes every other.
CLONE_CACHE_HOMES = ("legs", GREENS, lock_name(GREENS), GATE_LOCK, "surface-ledger")
#: Every entry a writer names in this worktree's cache.
TREE_CACHE_HOMES = (MYPY_CACHE,)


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


def prune_caches() -> None:
    """Every entry of the clone's cache and this tree's that no writer names removed, so a home whose
    writer was deleted stays on no clone; a named entry's staged write (`replace_changed`) stands. Only
    the gate holding the heavy lock calls it, so no sibling heavy job writes meanwhile. An entry the
    platform refuses (Windows, while another handle holds it) is named and left."""
    named: dict[Path, set[str]] = {}
    named.setdefault(clone_cache().resolve(), set()).update(CLONE_CACHE_HOMES)
    named.setdefault(tree_cache().resolve(), set()).update(TREE_CACHE_HOMES)
    for cache, homes in named.items():
        for entry in sorted(cache.iterdir()):
            if entry.name in homes or any(entry.name.startswith(f".{home}.") for home in homes):
                continue
            try:
                if entry.is_dir() and not entry.is_symlink():
                    shutil.rmtree(entry)
                else:
                    entry.unlink()
            except OSError as exc:
                print(f"gate: left {entry}, which no writer names: {exc}", flush=True)
            else:
                print(f"gate: removed {entry}, which no writer names", flush=True)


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
    while not _locked(fd):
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


def free_mb() -> int:
    if sys.platform == "win32":
        status = _MemoryStatus(length=ctypes.sizeof(_MemoryStatus))
        if not _kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise ctypes.WinError(ctypes.get_last_error())
        return int(status.avail_phys) >> 20
    elif sys.platform == "darwin":
        # What Linux names MemAvailable: free pages plus the ones the kernel reclaims on demand.
        _, stat = run(["vm_stat"], REPO)
        page = re.search(r"page size of (\d+) bytes", stat)
        pages = dict(re.findall(r"^Pages (free|inactive|speculative):\s+(\d+)\.$", stat, re.M))
        if page is None or len(pages) != 3:
            raise RuntimeError(f"vm_stat said what it is not read for:\n{stat}")
        return sum(map(int, pages.values())) * int(page[1]) >> 20
    else:
        with open("/proc/meminfo", encoding="ascii") as info:
            return next(int(line.split()[1]) >> 10 for line in info if line.startswith("MemAvailable:"))


# What one unit of each fan-out commits: the slope of its check's job peak across widths, Windows CI's
# commit charge on every platform (Linux's resident set unread). 171 under 3.13, scaled by 1.07
# (1228/1152) for 3.14, then by 1.25 (1532/1228): Windows CI's offline-run peak at width 4 once each
# ledger keeps a fold checkpoint (2026-12-10).
_OFFLINE_RUN_CHILD_MB = 228
# The offline run's peak less its children's, Windows CI's: 1,022 MB at width 4, less four slopes; 338
# under 3.13, scaled as the slope is.
_OFFLINE_RUN_BASE_MB = 452
# Past this, free memory is no reason to widen: the OS kills concurrent processes on low memory.
_OFFLINE_RUN_CHILDREN_MAX = 8
# The widest pool the run takes on this machine; free memory and its tasks only narrow it.
OFFLINE_RUN_WIDEST = max(2, min(os.cpu_count() or 2, _OFFLINE_RUN_CHILDREN_MAX))
# Its check's cap at that width (×1.25): a cap fixed at one width fails a wider machine's honest run.
OFFLINE_RUN_CAP_MB = round(1.25 * (_OFFLINE_RUN_BASE_MB + OFFLINE_RUN_WIDEST * _OFFLINE_RUN_CHILD_MB))


@dataclass(frozen=True)
class RamBudget:
    """Free memory, read off the box when a fan-out starts: what that fan-out is sized by."""

    free_mb: int

    @classmethod
    def read(cls) -> RamBudget:
        return cls(free_mb())

    def offline_run_children(self, tasks: int) -> int:
        fit = self.free_mb // _OFFLINE_RUN_CHILD_MB
        return max(2, min(fit, tasks, OFFLINE_RUN_WIDEST))
