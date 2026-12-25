"""The schedule's meter: what a check's processes hold and spend (its group's peak and CPU-s), and the
memory free to admit the next. Stdlib only, as `processes.py` is; no check's own code reads it."""

import ctypes
import os
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from processes import (
    _EXTENDED_LIMIT_INFORMATION,
    _QUERY_LIMITED_INFORMATION,
    REPO,
    MeteredGroup,
    _Extended,
    metered,
    run,
)

if sys.platform == "win32":
    from processes import _kernel32

_BASIC_ACCOUNTING_INFORMATION = 1


_BASIC_PROCESS_ID_LIST = 3


_VM_READ = 0x0010


_ERROR_INVALID_PARAMETER = 87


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


class _PowerStatus(ctypes.Structure):  # SYSTEM_POWER_STATUS
    _fields_ = (
        ("ac_line", ctypes.c_ubyte),  # 0 off the mains, 1 on it, 255 unknown
        *((f"flag{i}", ctypes.c_ubyte) for i in range(3)),
        *((f"seconds{i}", ctypes.c_ulong) for i in range(2)),
    )


def on_battery() -> bool | None:
    """Whether the box runs off its battery, where the OS slows its cores: the same facts read 75 s on
    the mains and 187-390 s off them (desk, 2026-12-11). `None` where the box does not say."""
    if sys.platform == "win32":
        status = _PowerStatus()
        if not _kernel32.GetSystemPowerStatus(ctypes.byref(status)):
            raise ctypes.WinError(ctypes.get_last_error())
        return None if status.ac_line == 255 else status.ac_line == 0
    else:
        supplies = Path("/sys/class/power_supply").glob("*")
        mains = [supply for supply in supplies if _one_line(supply / "type") == "Mains"]
        return not any(_one_line(supply / "online") == "1" for supply in mains) if mains else None


def _one_line(path: Path) -> str | None:
    try:
        return path.read_text(encoding="ascii").strip()
    except OSError:
        return None


# What one unit of each fan-out commits: the slope of its check's job peak across widths, Windows CI's
# commit charge on every platform (Linux's resident set unread). It also sizes how many workers start.
_OFFLINE_RUN_CHILD_MB = 228


# The offline run's peak less its children's, Windows CI's: 1,819 MB at width 4 (2026-12-18), less four
# slopes, read while a worker kept what its legs held. Each leg's process now ends with it: on Linux the
# same width fell from 1,813 to 1,101 MB (12-24), so Windows CI's next reading lowers this.
_OFFLINE_RUN_BASE_MB = 907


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
