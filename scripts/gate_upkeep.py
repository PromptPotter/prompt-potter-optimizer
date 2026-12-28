"""What the gate keeps between its runs, in the clone's cache: the homes a writer names (every other is pruned), and the heavy lock one gate per clone holds. Stdlib only."""

import os
import shutil
import time
from pathlib import Path

from leg_store import STORE_HOMES
from processes import (
    GATE_LOCK,
    GREENS,
    LEG_STORE,
    MYPY_CACHE,
    REPO,
    SURFACE_LEDGER,
    clone_cache,
    lock_name,
    locked,
    long_path,
    tree_cache,
)

#: Every entry a writer names in the clone's cache; `prune_caches` removes every other.
CLONE_CACHE_HOMES = (LEG_STORE, GREENS, lock_name(GREENS), GATE_LOCK, SURFACE_LEDGER)


#: Every entry a writer names in this worktree's cache.
TREE_CACHE_HOMES = (MYPY_CACHE,)


def prune_caches() -> None:
    """Every entry of the clone's cache and this tree's that no writer names removed, so a home whose
    writer was deleted stays on no clone (the leg store's top level included, `leg_store.py::STORE_HOMES`);
    a named entry's staged write (`replace_changed`) stands. Only the gate holding the heavy lock calls it, so
    no sibling heavy job writes meanwhile. An entry the platform refuses (Windows, while another handle holds
    it) is named and left."""
    named: dict[Path, set[str]] = {}
    named.setdefault(clone_cache().resolve(), set()).update(CLONE_CACHE_HOMES)
    named.setdefault(tree_cache().resolve(), set()).update(TREE_CACHE_HOMES)
    named.setdefault((clone_cache() / LEG_STORE).resolve(), set()).update(STORE_HOMES)
    for cache, homes in named.items():
        for entry in sorted(cache.iterdir() if cache.is_dir() else ()):
            if entry.name in homes or any(entry.name.startswith(f".{home}.") for home in homes):
                continue
            try:
                if entry.is_dir() and not entry.is_symlink():
                    shutil.rmtree(long_path(entry))  # a leg's home nests past MAX_PATH
                else:
                    entry.unlink()
            except OSError as exc:
                print(f"gate: left {entry}, which no writer names: {exc}", flush=True)
            else:
                print(f"gate: removed {entry}, which no writer names", flush=True)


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
