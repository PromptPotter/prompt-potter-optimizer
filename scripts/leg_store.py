"""The leg store, keyed, planned and read without the engine: every reader asks it in process, and only
`offline_run.py` (the one builder) imports `promptpotter`. Stdlib only, as `last_green.py` is.

Which member packages an optimizer reaches is the one fact a key needs from the engine: the builder
computes it (`offline_run.py::unreached`) and files it here (`file_reach`), keyed by the engine's sources;
a reader whose tree has none filed refuses, named, never guessing it."""

import json
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from last_green import (
    CONTROLLED_KIND,
    ENGINE_RUNTIME,
    FULL,
    LEG_OUTPUTS,
    NESTED,
    OFFLINE_RUN,
    OFFLINE_RUN_READS,
    STRAIGHT,
    WALLS,
    LastGreen,
    digest,
)
from processes import LEG_STORE, REPO, clone_cache, exclusive, lock_name, long_path, replace_changed

# A leg store entry's last write, naming what it holds: an entry without it is a build cut short.
BUILT = "built.json"
# Per kind and owner, the newest built or read entries kept: a branch switched away and back finds its legs.
STORE_KEPT = 3
# Per kind and owner, its entries' names in the order they were last built or read, newest last.
KEPT = "kept.json"
# The controlled comparison's two workspaces and a head-to-head whose arm is refused at its mint,
# each reading every optimizer's sources.
CONTROLLED = ("controlled", "controlled-bare", "controlled-refused")
# The `promptpotter-self` members an L4 leg runs on: the served world's, and the pinned race.
L4_SMOKE, L4_PIN = "smoke", "pin"
# The run's own knobs, which key every entry it asks: `offline_run.py::parser`'s defaults.
ROUNDS, ROWS, BENCH_TRIGGER = 4, 200, "at_end"
# Per kind and owner, the one lock a build of any of its entries holds.
BUILD_LOCK = "build.lock"
# In the leg store: each filed reach fact, by the key of what decides it.
_REACH = "reach"
# In the leg store: the behaviour keys each build derived, by the entries it derived them from.
_KEYS = "keys"
# Every name the store's top level holds: each kind's directory and the facts filed beside them. The gate
# prunes the rest (`gate_upkeep.py::prune_caches`).
STORE_HOMES = (STRAIGHT, FULL, NESTED, CONTROLLED_KIND, _REACH, _KEYS, WALLS, lock_name(WALLS))


@dataclass(frozen=True)
class EntriesAsked:
    """What a run asks the store for: these optimizers (`None`, every installed one, and the
    controlled entries beside them), straight entries alone, and the nested entry on an L4 member."""

    optimizers: tuple[str, ...] | None = None
    straight: bool = False
    l4: str | None = None
    rounds: int = ROUNDS
    rows: int = ROWS
    bench_trigger: str = BENCH_TRIGGER

    @property
    def default(self) -> bool:
        return self == EntriesAsked()

    def flags(self) -> list[str]:
        """Itself as the builder's flags, which `offline_run.py::asked_of` reads back."""
        picked = [f"--optimizer={name}" for name in self.optimizers or ()]
        kind = ["--straight"] * self.straight + [f"--l4={self.l4}"] * bool(self.l4)
        knobs = [f"--rounds={self.rounds}", f"--rows={self.rows}", f"--bench-trigger={self.bench_trigger}"]
        return [*picked, *kind, *knobs]


# The nested entry and potter's straight entry it stands on, alone: what the nested entry's readers read.
NESTED_ASKED = EntriesAsked(optimizers=("potter",), straight=True, l4=L4_SMOKE)


@dataclass(frozen=True)
class Reach:
    """The engine's answer a key needs: the installed optimizers, in the engine's order, and per
    optimizer the member packages and manifest directories it neither imports nor resolves."""

    names: tuple[str, ...]
    unreached: dict[str, tuple[str, ...]]


def _reach_key(tree: LastGreen) -> str:
    # The engine's sources decide it: the builder's data root (`offline_run.py::main`) is the one every
    # reader in the gate reads, a journey's own home included, which installs no optimizer.
    return tree.key((*ENGINE_RUNTIME, *(f"-{p}" for p in LEG_OUTPUTS)))


def _reach_path(tree: LastGreen) -> Path:
    return clone_cache() / LEG_STORE / _REACH / f"{_reach_key(tree)[:24]}.json"


def read_reach(tree: LastGreen) -> Reach | None:
    """The fact the builder filed for this tree; `None` where it filed none: unknown, never guessed."""
    try:
        said = json.loads(_reach_path(tree).read_text(encoding="utf-8"))
    except OSError, ValueError:
        return None
    return Reach(tuple(said["names"]), {n: tuple(u) for n, u in said["unreached"].items()})


def file_reach(tree: LastGreen, reach: Reach) -> None:
    path = _reach_path(tree)
    path.parent.mkdir(parents=True, exist_ok=True)
    replace_changed(path, json.dumps({"names": reach.names, "unreached": reach.unreached}, indent=1) + "\n")


def reached_keys(tree: LastGreen, names: Sequence[str], reach: Reach | None) -> dict[str, str]:
    """Per workspace of *names*, the key of the sources its optimizer reaches (*reach* `None`: a
    controlled run's, which reads every one), less what a build writes (`LEG_OUTPUTS`), so a moved
    key rebuilds no leg."""
    cut = {name: (*LEG_OUTPUTS, *(reach.unreached[name] if reach else ())) for name in names}
    return {name: tree.key((*OFFLINE_RUN_READS, *(f"-{path}" for path in cut[name]))) for name in names}


@dataclass(frozen=True)
class Stored:
    """One entry of the leg store (`processes.py::LEG_STORE`, in the clone's cache): a home whose
    `<home>/<workspace>/` holds legs as one run lays them out, built by *kind* (`STRAIGHT`, `FULL`,
    `NESTED`, `CONTROLLED_KIND`) under *key*, the content its owner reaches and the knobs it ran on.
    Built once, under its lock, and read by every consumer; `BUILT`, written last, says it stands."""

    kind: str
    owner: str
    key: str

    @classmethod
    def of(cls, kind: str, owner: str, reached: str, knobs: Sequence[str]) -> Stored:
        return cls(kind, owner, digest(reached.encode(), kind.encode(), *(k.encode() for k in knobs)).hex())

    @property
    def home(self) -> Path:
        return Path(long_path(clone_cache() / LEG_STORE / self.kind / self.owner / self.key[:24]))

    @property
    def lock(self) -> Path:
        return self.home.parent / BUILD_LOCK

    def built(self) -> bool:
        return (self.home / BUILT).is_file()

    def file(self, workspaces: Sequence[str], note: str, building: Collection[Stored] = ()) -> list[Path]:
        """Filed as built, *note* naming what it holds; every name its owner's directory holds besides the
        entries it keeps, which the builder removes: a built entry past the keep, an entry cut short (the
        builder holds the owner's lock, so none is building but *building*, this build's own), and a lock
        the per-key layout left."""
        stamp = {"offline": True, "note": note, "kind": self.kind, "key": self.key, "workspaces": list(workspaces)}
        (self.home / BUILT).write_text(json.dumps(stamp, indent=1) + "\n", encoding="utf-8")
        owner = self.home.parent
        with exclusive(owner / lock_name(KEPT)):
            named = {*self._kept(owner), *(e.home.name for e in building), KEPT, lock_name(KEPT), BUILD_LOCK}
            return [p for p in owner.iterdir() if p.name not in named]

    def used(self) -> None:
        """Filed as its kind and owner's newest, as a build or a hit on it: the `STORE_KEPT` newest in
        that order (`KEPT`) stand, so a filing another tree or a copy left evicts no entry a run of this
        tree just read."""
        owner = self.home.parent
        with exclusive(owner / lock_name(KEPT)):
            self._kept(owner)

    def _kept(self, owner: Path) -> list[str]:
        try:
            order = list(json.loads((owner / KEPT).read_text(encoding="utf-8")))
        except OSError, ValueError, TypeError:
            order = []
        kept = [*(name for name in order if name != self.home.name), self.home.name][-STORE_KEPT:]
        replace_changed(owner / KEPT, json.dumps(kept) + "\n")
        return kept


@dataclass(frozen=True)
class Plan:
    """What a run asks the store for: per workspace its entry (*asked*), per workspace whose full
    entry stands on a straight one that straight entry (*stands*), and the nested entry (*nested*),
    potter's straight run with an L4 campaign nested in a copy of it. The default run asks every
    optimizer's full entry, the controlled ones and the nested one, so one pool builds every entry a
    gate's reader reads."""

    asked: dict[str, Stored]
    stands: dict[str, Stored]
    nested: Stored | None

    def entries(self) -> dict[str, Stored]:
        """Each entry a reader names, by the name `offline_run.py` prints it under (`leg <name> <home>`)."""
        return self.asked | ({NESTED: self.nested} if self.nested else {})


def planned(tree: LastGreen, asked: EntriesAsked, reach: Reach) -> Plan:
    names = asked.optimizers or reach.names
    kind = STRAIGHT if asked.straight else FULL
    knobs = (f"--rounds={asked.rounds}", f"--rows={asked.rows}", f"--bench-trigger={asked.bench_trigger}")
    reached = reached_keys(tree, names, reach)
    entries = {n: Stored.of(kind, n, reached[n], knobs) for n in names}
    full_default = kind == FULL and not asked.optimizers
    if full_default:
        arms = reached_keys(tree, CONTROLLED, None)
        entries |= {n: Stored.of(CONTROLLED_KIND, CONTROLLED_KIND, arms[n], knobs) for n in CONTROLLED}
    l4 = f"--l4={asked.l4 or L4_SMOKE}"
    nested = Stored.of(NESTED, "potter", reached["potter"], (*knobs, l4)) if full_default or asked.l4 else None
    stands = {n: Stored.of(STRAIGHT, n, reached[n], knobs) for n, e in entries.items() if e.kind == FULL}
    return Plan(entries, stands, nested)


def workspace_of(name: str, entry: Stored) -> Path:
    """Where the entry asked as *name* lays its legs out: its own workspace of the entry's home, and
    the nested entry's its owner's, in whose copied straight run its L4 leg runs."""
    return entry.home / (entry.owner if entry.kind == NESTED else name)


def needed(plan: Plan) -> dict[str, Stored]:
    """Every entry a build of *plan* leaves built: each it asks, and each straight entry one stands on."""
    return {f"{STRAIGHT}:{name}": entry for name, entry in plan.stands.items()} | plan.entries()


def at_once(plan: Plan, due: Collection[Stored], widest: int) -> int:
    """The processes a build of *due*, entries *plan* needs, runs at once, *widest* at most: the
    schedule's reservation and the builder's pool both read it. A straight or controlled run is one
    process beside the others; the nested L4 leg starts once the straight runs ended; a full entry
    takes the whole width, its legs beside its straight run being the engine's table to count
    (`offline_run.py::leg_table`), seven or more each."""
    if any(entry.kind == FULL for entry in due):
        return widest
    first = len({entry for entry in due if entry.kind == STRAIGHT})
    beside = sum(entry.kind == CONTROLLED_KIND and entry in due for entry in plan.asked.values())
    return min(widest, max(first + beside, beside + (plan.nested in due)))


def unbuilt(entries: Mapping[str, Stored]) -> list[str]:
    """The names whose entry the store lacks; each it holds is filed as read (`Stored.used`), so a
    reader's entry outlives the builds that follow it. A reader never builds: the gate's
    `offline-run` does, before it."""
    missing = [name for name, entry in entries.items() if not entry.built()]
    for entry in (e for name, e in entries.items() if name not in missing):
        entry.used()
    return missing


def where(asked: EntriesAsked) -> dict[str, Stored]:
    """Each entry *asked* names, by its name, as this tree's store holds it: read in process, no
    engine started. Refused, named, where the store holds no reach fact or no entry for this tree."""
    if (tree := LastGreen.of_tree()) is None:
        raise LookupError("git lists no tree, so no leg has a key to stand under")
    if (reach := read_reach(tree)) is None:
        raise LookupError("the store holds no reach fact for this tree: the gate's offline-run files it")
    plan = planned(tree, asked, reach)
    if missing := unbuilt(plan.entries()):
        raise LookupError(f"the store holds no entry for {', '.join(missing)}: the gate's offline-run builds it")
    return plan.entries()


def _keys_path(plan: Plan) -> Path:
    keys = sorted(e.key for e in plan.entries().values())
    return clone_cache() / LEG_STORE / _KEYS / f"{digest(*(k.encode() for k in keys)).hex()[:24]}.json"


def file_keys(plan: Plan) -> None:
    """The keys files as the default build left them, filed under its entries (*plan*): a tree whose
    tracked files equal them would derive them again unchanged (`offline_run.py::behaviour_keys` is
    a fixpoint, or it refuses and files nothing)."""
    path = _keys_path(plan)
    path.parent.mkdir(parents=True, exist_ok=True)
    replace_changed(path, json.dumps({p: (REPO / p).read_text(encoding="utf-8") for p in LEG_OUTPUTS}, indent=1))


def stands(asked: EntriesAsked) -> bool:
    """Whether a build of *asked* would build nothing and write no key: each of its entries, and each
    straight entry one stands on, is built, and where it is the default build, the one that writes
    the keys, the tracked keys are those it filed for them. Read in process, no engine started; an
    entry, reach or key unknown is `False`, and the build runs."""
    if (tree := LastGreen.of_tree()) is None or (reach := read_reach(tree)) is None:
        return False
    plan = planned(tree, asked, reach)
    if unbuilt(needed(plan)):
        return False
    if not asked.default:
        return True
    try:
        filed = json.loads(_keys_path(plan).read_text(encoding="utf-8"))
    except OSError, ValueError:
        return False
    return all(filed.get(p) == (REPO / p).read_text(encoding="utf-8") for p in LEG_OUTPUTS)


def unvouched(tree: LastGreen) -> str:
    """One line naming each entry of the default plan that *tree*'s store lacks, whose behaviour no
    build of this tree vouches for; empty where every one stands. A report, never a read: it files
    no entry as used and starts no engine, and a tree whose reach fact the store lacks is said so."""
    until = f"unvouched until `python scripts/gate.py --only {OFFLINE_RUN}`"
    if (reach := read_reach(tree)) is None:
        return f"leg store: reach unknown for this tree, so its default entries are unnamed, and {until}"
    entries = planned(tree, EntriesAsked(), reach).entries()
    moved = [name for name, entry in entries.items() if not entry.built()]
    held = f"leg store: holds {len(entries) - len(moved)} of the default plan's {len(entries)} entries"
    return f"{held}; moved and unbuilt: {', '.join(moved)}: {until}" if moved else ""
