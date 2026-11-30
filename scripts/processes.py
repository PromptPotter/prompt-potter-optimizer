"""Stdlib only: the gate imports this before it has chosen its interpreter."""

from __future__ import annotations

import contextlib
import ctypes
import os
import re
import subprocess
import sys
import threading
import time
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

Outcome = tuple[int, str]

_KILL_ON_JOB_CLOSE = 0x2000
_EXTENDED_LIMIT_INFORMATION = 9
_BASIC_ACCOUNTING_INFORMATION = 1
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


class _Accounting(ctypes.Structure):  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION
    _fields_ = (
        ("total_user_time", ctypes.c_longlong),  # 100 ns ticks
        ("total_kernel_time", ctypes.c_longlong),
        ("this_period_user_time", ctypes.c_longlong),
        ("this_period_kernel_time", ctypes.c_longlong),
        *((f"count{i}", ctypes.c_ulong) for i in range(4)),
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
    _kernel32.SetInformationJobObject.argtypes = (
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_ulong,
    )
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
    _ntdll = ctypes.WinDLL("ntdll")
    _ntdll.NtResumeProcess.argtypes = (ctypes.c_void_p,)
    _ntdll.NtResumeProcess.restype = ctypes.c_long  # NTSTATUS


class _Metered(threading.local):
    """The job a running check spawns into: its peak is every process that check started.

    Off Windows there is no job, so `cpu` is the metering: the CPU-s of every child this check's
    `run` reaped, `None` outside a metered check."""

    job: int | None = None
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


def open_job() -> int | None:
    metered.cpu = None if sys.platform == "win32" else 0.0
    if sys.platform == "win32":
        job: int | None = _kernel32.CreateJobObjectW(None, None)
        if not job:
            raise ctypes.WinError(ctypes.get_last_error())
        return job
    else:
        return None


def close_job(job: int | None) -> tuple[int | None, float | None]:
    """The job's peak committed memory in MB and its processes' CPU-s, then the job is closed;
    off Windows, no peak and the CPU-s of the children `run` reaped."""
    if sys.platform == "win32" and job is not None:
        usage, accounting = _Extended(), _Accounting()
        queried = _kernel32.QueryInformationJobObject(
            job, _EXTENDED_LIMIT_INFORMATION, ctypes.byref(usage), ctypes.sizeof(usage), None
        ) and _kernel32.QueryInformationJobObject(
            job,
            _BASIC_ACCOUNTING_INFORMATION,
            ctypes.byref(accounting),
            ctypes.sizeof(accounting),
            None,
        )
        _kernel32.CloseHandle(job)
        if not queried:
            raise ctypes.WinError(ctypes.get_last_error())
        ticks = accounting.total_user_time + accounting.total_kernel_time
        return int(usage.peak_job_memory) >> 20, ticks / 1e7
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
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", **extra_env}
    job = metered.job
    spawn: type[subprocess.Popen[str]] = subprocess.Popen
    if sys.platform != "win32":
        spawn = _Child
    with spawn(
        list(argv),
        cwd=cwd,
        env=env,
        stdin=None if input is None else subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
        creationflags=0 if job is None else _CREATE_SUSPENDED,
    ) as proc:
        if job is not None:
            try:
                _join_job(job, proc.pid)
            except OSError:
                proc.kill()
                raise
        out, err = proc.communicate(input)
    if proc.returncode:
        return proc.returncode, (out + err).strip()
    return 0, out.strip()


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
            "for-each-ref",
            "--format=%(refname:short)",
            "refs/remotes/origin/land",
            "refs/remotes/origin/release",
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


# Exported by the process that holds (or is exempt from) the lock, so the heavy work it starts
# does not queue behind its own parent.
_HELD = "PROMPTPOTTER_HEAVY_LOCK_HELD"


def clone_root() -> Path:
    """The clone's main tree, which every worktree and every pushed tip shares; a tree in no clone
    (a `git archive` copy, a base for `--against`) shares it with nothing, so it is its own."""
    rc, common = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    return REPO if rc else Path(common.strip()).parent


def clone_cache() -> Path:
    """The clone's one `.gate_cache`, every worktree's and every pushed tip's."""
    cache = clone_root() / ".gate_cache"
    cache.mkdir(exist_ok=True)
    return cache


def long_path(p: Path) -> str:
    # A cycle tree nests past Windows MAX_PATH=260 under a deep home; the prefix lifts it. The gate's
    # own: it spells before the venv exists, so it imports no `config/paths.py::long_form`.
    s = str(p.resolve())
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\?\\") else s


def queue_behind_siblings(label: str, *, exempt: bool = False) -> None:
    """One heavy job per clone at a time, every worktree's included: an OS lock, dropped when we exit."""
    if os.environ.get(_HELD):
        return
    os.environ[_HELD] = label
    if exempt:
        return
    path = clone_cache() / "gate.lock"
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
            return next(
                int(line.split()[1]) >> 10 for line in info if line.startswith("MemAvailable:")
            )


# What one unit of each fan-out commits: the slope of its check's job peak across widths.
_OFFLINE_RUN_CHILD_MB = 171
# The offline run's peak less its children's: 1,022 MB at width 4, less four slopes.
_OFFLINE_RUN_BASE_MB = 338
# Past this, free memory is no reason to widen: the OS kills concurrent processes on low memory.
_OFFLINE_RUN_CHILDREN_MAX = 8
# The widest pool the run takes on this machine; free memory and its tasks only narrow it.
OFFLINE_RUN_WIDEST = max(2, min(os.cpu_count() or 2, _OFFLINE_RUN_CHILDREN_MAX))
# Its check's cap at that width (×1.25): a cap fixed at one width fails a wider machine's honest run.
OFFLINE_RUN_CAP_MB = round(
    1.25 * (_OFFLINE_RUN_BASE_MB + OFFLINE_RUN_WIDEST * _OFFLINE_RUN_CHILD_MB)
)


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
