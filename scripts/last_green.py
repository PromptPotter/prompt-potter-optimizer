"""Stdlib only: the gate imports this before it has chosen its interpreter."""

import hashlib
import importlib.metadata
import json
import os
import sys
import sysconfig
from collections.abc import Mapping, Sequence
from pathlib import Path
from stat import S_ISDIR, S_ISREG

from processes import GREENS, REPO, clone_cache, exclusive, git, lock_name, replace_changed

# No prose is among them, so a docs edit reruns nothing that only RUNS the engine.
ENGINE_RUNTIME = ("promptpotter/", "examples/", "pyproject.toml", "uv.lock")
OFFLINE_RUN = "offline-run"
OFFLINE_RUN_READS = (
    *ENGINE_RUNTIME,
    # The L4 leg's fixture (`offline_run.py::L4_FAMILY`).
    "research/datasets/promptpotter-self/",
    "scripts/offline_run.py",
    "scripts/offline_world.py",
    "scripts/last_green.py",
    "scripts/processes.py",
    # The pool's order and width (`gate_upkeep.py::Walls`, `metering.py::RamBudget`).
    "scripts/gate_upkeep.py",
    "scripts/leg_store.py",
    "scripts/metering.py",
)
# What building the legs writes (`offline_run.py::behaviour_keys`): no leg's source, so a moved key
# rebuilds none, and every engine reader runs after the check that writes them.
LEG_OUTPUTS = ("promptpotter/assets/behaviour_keys.json", "promptpotter/assets/estimator_corpus.json")
# In the leg store, so CI restores it with the legs: each check's and each leg's wall on its last
# green build (`gate_upkeep.py::Walls`), the gate's schedule and the leg pool's one order.
WALLS = "walls.json"
# Its kinds of entry, each a directory of it: a straight run alone; every leg beside it, standing on
# its straight entry; the L4 leg nested into a copy of potter's straight entry; a controlled
# comparison. The default run builds the last three beside every optimizer's straight entry, in its one pool.
STRAIGHT, FULL, NESTED, CONTROLLED_KIND = "straight", "full", "nested", "controlled"
# What each leg files beside its run: its behaviour (`offline_run.py::BehaviourTrace`), each derived
# file's digest, so `--against` reads either home as its run filed it, across a landing that moved a shape,
# and, gzipped, each derived file's canonical value the digest hashes, read only where a digest moved. A
# leg with no trace (a terminal's, a gated pair's) files `DERIVED` alone (`offline_run.py::file_derived`).
TRACE, DERIVED, DERIVED_VALUES = "trace.json", "derived.json", "derived-values.json.gz"
# Stamped by size and mtime, so a late reader is keyed on the file as it is when IT asks.
_DIGESTS: dict[Path, tuple[tuple[int, int], bytes]] = {}


def digest(*chunks: bytes) -> bytes:
    return hashlib.sha256(b"\0".join(chunks)).digest()


def file_digest(path: Path) -> bytes:
    try:
        stat = path.stat()
    except OSError:  # listed and since deleted: its absence is the content
        return b""
    if S_ISDIR(stat.st_mode) and (path / ".git").exists():  # a gitlink: its content is its commit
        code, head = git("-C", str(path), "rev-parse", "HEAD")
        if code:
            raise RuntimeError(f"{path}: a gitlink whose commit git cannot read: {head}")
        return digest(head.encode())
    if not S_ISREG(stat.st_mode):
        raise RuntimeError(f"{path}: git lists it, and it is neither a file nor a gitlink")
    stamp = (stat.st_size, stat.st_mtime_ns)
    held = _DIGESTS.get(path)
    if held is None or held[0] != stamp:
        held = _DIGESTS[path] = stamp, digest(path.read_bytes())
    return held[1]


def reads(rel: str, prefixes: Sequence[str]) -> bool:
    """`!prefix` reads everything outside it; `-prefix` reads nothing under it, whatever else names it;
    `*suffix` reads every file ending in it, wherever it stands."""
    inside = tuple(p for p in prefixes if not p.startswith(("!", "-", "*")))
    outside = tuple(p[1:] for p in prefixes if p.startswith("!"))
    cut = tuple(p[1:] for p in prefixes if p.startswith("-"))
    ending = tuple(p[1:] for p in prefixes if p.startswith("*"))
    named = rel.startswith(inside) or rel.endswith(ending)
    return not rel.startswith(cut) and (named or bool(outside and not rel.startswith(outside)))


class LastGreen:
    """One store per clone: a key is content, so a green any worktree recorded holds in every other."""

    # What `npm ci` leaves naming the tree it installed: whether the install still matches the lock.
    INSTALLED = ("webapp/node_modules/.package-lock.json",)
    # Per check, the newest greens kept: enough for main, a few worktrees and a pushed tip to stop
    # evicting each other.
    _KEPT = 8

    def __init__(self, listed: str, store: Path) -> None:
        self._store = store
        self._files = sorted(filter(None, listed.split("\0")))
        # The interpreter's own site dirs: a build product in the tree is on `sys.path`, never a tool.
        site = sorted({sysconfig.get_path("purelib"), sysconfig.get_path("platlib")})
        tools = sorted(f"{d.name}={d.version}" for d in importlib.metadata.distributions(path=site))
        tools.append(sys.version)  # the interpreter is a tool no distribution names
        self._tools = digest(*(tool.encode() for tool in tools))

    @classmethod
    def open(cls) -> LastGreen | None:
        """``None`` under ``CI``, which keeps no green, and where git cannot list the tree."""
        return None if os.environ.get("CI") else cls.of_tree()

    @classmethod
    def of_tree(cls) -> LastGreen | None:
        """The tree's keys, whether or not a green is kept: ``None`` where git cannot list the
        tree, as a key over no files matches every tree."""
        code, listed = git("ls-files", "-co", "--exclude-standard", "-z")
        return None if code else cls(listed, clone_cache() / GREENS)

    def key(self, prefixes: Sequence[str]) -> str:
        # The install is a source only of a check whose prefixes read it: no leg does, and a scratch worktree lacks it.
        sources = (rel for rel in (*self.INSTALLED, *self._files) if reads(rel, prefixes))
        return digest(self._tools, *(rel.encode() + b"\0" + file_digest(REPO / rel) for rel in sources)).hex()

    def _load(self) -> dict[str, list[str]]:
        try:
            return dict(json.loads(self._store.read_text(encoding="utf-8"))["green"])
        except OSError, ValueError, KeyError, TypeError:
            return {}

    def holds(self, name: str, key: str) -> bool:
        return key in self._load().get(name, ())

    def record(self, verdicts: Mapping[str, str | None]) -> None:
        """A key files a green beside the others; ``None`` drops every green the check holds."""
        # Load, merge and replace under one lock: a sibling gate finishing alongside keeps its greens.
        with exclusive(self._store.with_name(lock_name(self._store.name))):
            green = self._load()
            for name, key in verdicts.items():
                if key is None:
                    green.pop(name, None)
                else:
                    kept = [k for k in green.get(name, ()) if k != key]
                    green[name] = [*kept, key][-self._KEPT :]
            replace_changed(self._store, json.dumps({"green": green}, indent=1, sort_keys=True))
