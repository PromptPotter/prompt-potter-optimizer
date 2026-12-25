"""The checks, their inputs and keys, what is kept green, and the schedule that runs them."""

import argparse
import dataclasses
import logging
import os
import shutil
import sys
import threading
import time
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from gate_upkeep import Walls
from last_green import ENGINE_RUNTIME, LEG_OUTPUTS, OFFLINE_RUN, OFFLINE_RUN_READS, LastGreen, digest, reads
from leg_store import at_once, needed, planned, read_reach
from metering import OFFLINE_RUN_CAP_MB, OFFLINE_RUN_WIDEST, close_group, free_mb, held_mb, open_group
from processes import REPO, MeteredGroup, Outcome, metered

from gatehouse import web_tools
from gatehouse.advisories import advisories, npm_audit, pip_audit
from gatehouse.declared_extras import extras
from gatehouse.definitions_open import definitions_open
from gatehouse.doc_claims import doc_claims
from gatehouse.engine_probes import EngineHost, Hosted, handler_tables, help_imports, refusal_words, schema_builds
from gatehouse.faults import faults
from gatehouse.import_closure import code
from gatehouse.instruction_files import instruction_files
from gatehouse.kit import EXAMPLE_PLUGIN_DIR, PlatformJob
from gatehouse.layering import layering
from gatehouse.lockfile import lockfile
from gatehouse.offline_legs import (
    DEFAULT_ENTRIES,
    LEGS,
    NESTED_ENTRIES,
    entries_asked,
    equals_main,
    left_unbuilt,
    offline_run,
    served_values,
)
from gatehouse.optimizer_plugin import optimizer_plugin
from gatehouse.python_tools import JOURNEYS, PY_FILES, deptry, moved_tests, mypy, pytest, ruff, suite_code
from gatehouse.regenerators import optimizer_schemas, specs, ts_types, vendor_marks
from gatehouse.selection import Selection
from gatehouse.size_tokens import size_tokens
from gatehouse.surface_ledger import SURFACE_LEDGER_READS, surface_ledger
from gatehouse.undiffable import undiffable
from gatehouse.web_tools import LINTED_FILES, eslint, tsc, vite_build, vitest, web_modules

logger = logging.getLogger(__name__)


# Too narrow is the one way a kept green can lie, so widen on any doubt: `_TREE` costs only a rerun.
_TREE = ("",)
_ENGINE = ("!webapp/",)
# What a Python type or import checker reads: Python sources, wherever they stand, and the config
# naming its files and declared packages; a doc moving reruns neither.
_PYTHON = ("*.py", "*.pyi", "pyproject.toml")
_GENERATED_TYPES = "webapp/lib/api/types.generated.ts"
_SERVED_VALUES = "webapp/lib/served-values.generated.ts"
_SERVED_CONTRACT = "promptpotter/presentation/api/served_contract.py"
_GENERATED_MARKS = "webapp/components/ui/vendor-marks.generated.ts"
_WEBAPP_READS = ("webapp/",)
_REGENERATORS = code("scripts/gatehouse/regenerators.py")
_ENGINE_PROBES = (*ENGINE_RUNTIME, *code("scripts/gatehouse/engine_probes.py"))
# The keys the legs' build writes stand for those legs' sources, which key them already: a commit
# moving only them re-runs no reader of the legs.
_OFFLINE_LEGS = (*OFFLINE_RUN_READS, *(f"-{p}" for p in LEG_OUTPUTS), *code("scripts/gatehouse/offline_legs.py"))
# The store entries a reader names, each by its directory, so it runs after `offline-run`, their one
# builder: the default entries, on the keys it left, and the nested entry.
_DEFAULT_LEGS = tuple(os.path.join(entries, "") for entries in DEFAULT_ENTRIES)
_NESTED_LEGS = os.path.join(NESTED_ENTRIES, "")
# What a layer below presentation can import (`layering.py::_LAYERING` bars each from
# `presentation/`): the runtime less that layer and the two modules that open it.
_BELOW_PRESENTATION = (
    *(
        f"promptpotter/{entry.name}{'/' * entry.is_dir()}"
        for entry in sorted((REPO / "promptpotter").iterdir())
        if entry.name not in ("presentation", "main.py", "__main__.py", "__pycache__")
    ),
    *(prefix for prefix in ENGINE_RUNTIME if not prefix.startswith("promptpotter/")),
)

# Where a cap's peak was read: Windows meters a job's commit charge, Linux the tree's resident set.
Platform = Literal["win32", "linux"]
_BOTH: tuple[Platform, ...] = ("win32", "linux")


@dataclass(frozen=True)
class Check:
    name: str
    # CI's `check` job runs `py` and `web`, publish.yml `release`; `parity` is what `--against` asks.
    kind: Literal["py", "web", "release", "parity"]
    # What answers it: a callable the gate runs, or a probe `ENGINE_HOST` answers.
    run: Callable[[Selection], Outcome] | Hosted
    # What its job may commit: the schedule reserves what it does not hold yet (`schedule`), and a peak past it is red on Windows,
    # the one platform a job meters a peak on.
    # One number for both: a green run may reach it, so a reservation below it admits checks whose green peaks
    # together overrun the box, and a reservation is already only the part of it not yet held.
    mb: int
    # The platforms whose own peak *mb* was read on: a metered peak past it is red only there. Elsewhere
    # it reserves alone, never red, and the gate names the reading still owed (`owed_readings`).
    read_on: tuple[Platform, ...] = ("win32",)
    # `commit`: the pre-commit set, cheap and writing nothing a sibling gate reads, so a gate of
    # only these never queues; `landing` proves a landing: `--changed` leaves the product it reads
    # to the landing, but for an edit under `changed_paths`.
    tier: Literal["commit", "edit", "landing"] = "edit"
    # The path prefixes whose edit keeps a landing check under `--changed` (`query`): a script or a
    # scenario it alone runs (a script as each names its own module and that module's imports,
    # `import_closure.py::code`), so a break there shows nowhere else.
    changed_paths: tuple[str, ...] = ("scripts/",)
    # The cores it keeps busy, its CPU-s over its wall measured alone (`time gate.py --only NAME`,
    # after `#`); the schedule starts none while the running ones keep every core busy. Kept: with no
    # limit, a full gate on 4-core Linux ran checks whose cpu/wall summed to 5.26 at once, over the
    # cores for 31 s (g3-schedule, 2026-12-09). A def reads them off the `Selection` the check is
    # handed, as the schedule places it: a store builder's are its plan's (`_leg_pool_slots`).
    slots: float | Callable[[Selection], float] = 1
    # Empty is the engine's prefixes; `!prefix` is everything outside one. A product it reads is
    # named by its directory (`builds`).
    reads: tuple[str, ...] = ()
    # Tracked files it regenerates: every check reading one runs after it.
    writes: tuple[str, ...] = ()
    # Untracked products another check names by directory: a `{key}` path is the stamp a green
    # leaves, and the verdict is kept only while each stands. A product in the leg store
    # (`NESTED_ENTRIES`) is kept by the store, by content, so its check keeps no green of its own.
    builds: tuple[str, ...] = ()
    # Of the products it owns, those its run left unbuilt or stale, by name: any, and it reads `part`.
    left: Callable[[], list[str]] | None = None
    # Returns `None` where ownership cannot be told, and then the whole check runs.
    narrow: Callable[[Sequence[str]], tuple[str, ...] | None] | None = None
    # Runs the engine though its kind is not `py`, so it runs in the pinned venv all the same.
    engine: bool = False
    # Its verdict is the platform's: it runs paths, processes, signals, file locks or a venv build.
    # CI's `windows` jobs run these, one per `PLATFORM_JOBS` entry (`--platform-bound JOB`), so the
    # suite and the legs run side by side; every other verdict is Linux's.
    platform_job: PlatformJob | None = None

    @property
    def stored(self) -> bool:
        """Whether a product it builds is the leg store's, kept by content: no green or wall of its own."""
        return any(_in_store(path) for path in self.builds)

    @property
    def pinned(self) -> bool:
        """Whether it runs the engine, so a run holding it runs in the pinned venv."""
        return self.engine or self.kind in ("py", "parity")

    def inputs(self) -> tuple[str, ...] | None:
        if self.kind == "release":  # the answer lives on the network
            return None
        return self.reads or _ENGINE

    def key(self, store: LastGreen) -> str | None:
        """Its sources, and each builder's key, which stands for the product it left."""
        prefixes = self.inputs()
        # A parity's answer is the `--against` revision's too, which no key covers; a leg store
        # product's is the store's, which a green beside it would outlive.
        if prefixes is None or self.kind == "parity" or self.stored:
            return None
        made = [key for b in _builders(self, CHECKS) if (key := b.key(store)) is not None]
        return digest(store.key(prefixes).encode(), *(key.encode() for key in made)).hex()

    def kept(self, store: LastGreen, key: str | None) -> bool:
        standing = all((REPO / path.format(key=key)).exists() for path in self.builds)
        return key is not None and standing and store.holds(self.name, key)

    def cores(self, sel: Selection) -> float:
        """Its `slots` under *sel*: the number, or what its def answers for this run."""
        said = self.slots
        return said(sel) if callable(said) else said


def _in_store(path: str) -> bool:
    return Path(path).is_relative_to(LEGS)


def _product_root(path: str) -> str:
    stem = path.partition("{key}")[0]
    return stem[: max(stem.rfind("/"), stem.rfind("\\")) + 1] if "{key}" in path else path


def _builders(check: Check, among: Sequence[Check]) -> tuple[Check, ...]:
    """The checks *among* building a product *check* names by its directory: brought along by
    any query that asks for *check*, as it reads what they leave."""
    named = [prefix for prefix in check.inputs() or () if prefix and not prefix.startswith("!")]
    return tuple(
        other
        for other in among
        if other is not check
        and any(prefix.startswith(_product_root(path)) for path in other.builds for prefix in named)
    )


def _read_products(check: Check, among: Sequence[Check]) -> tuple[str, ...]:
    """*check*'s products the other checks of *among* read."""
    named = [prefix for other in among if other is not check for prefix in other.inputs() or ()]
    return tuple(path for path in check.builds if any(p.startswith(_product_root(path)) for p in named))


def _producers(check: Check, among: Sequence[Check]) -> tuple[Check, ...]:
    """Its builders, and each check regenerating a file it reads. A regenerator standing on a built
    product (`served-values`) holds only the checks naming its output itself: its rewrite is red
    already (`kit.py::rewrote`), and a check that read the file before it moved keeps its green only
    for the content it read (`_verdict`), so no check reading it under a whole directory waits out
    the build."""
    inputs = check.inputs() or ()

    def rewrites(other: Check) -> bool:
        built = bool(_builders(other, CHECKS))
        return other is not check and any(path in inputs if built else reads(path, inputs) for path in other.writes)

    return tuple(dict.fromkeys((*filter(rewrites, among), *_builders(check, among))))


CORES = os.cpu_count() or 1


def _leg_pool_slots(sel: Selection) -> float:
    """The cores `offline-run` keeps busy under *sel*, off the plan it would build: 0.84 of one
    (3.34 measured at four children) per process its pool runs at once (`leg_store.py::at_once`), so
    none where every entry stands, and the widest pool's where the tree's plan is unknown, as the
    base's is under `--against`: its worktree is read only once built."""
    tree = LastGreen.of_tree()
    if sel.against is not None or tree is None or (reach := read_reach(tree)) is None:
        return 0.84 * OFFLINE_RUN_WIDEST
    plan = planned(tree, entries_asked(sel), reach)
    due = {entry for entry in needed(plan).values() if not entry.built()}
    return 0.84 * at_once(plan, due, OFFLINE_RUN_WIDEST)


@dataclass(frozen=True)
class Host:
    """One process answering every check whose `run` is a `Hosted` probe (`engine_probes.py::EngineHost`):
    the schedule starts it once, one group, one slot and one cap for all, and files each member's verdict
    as its answer arrives. A member's peak is unknown; the host's is judged against *mb* (`Check.read_on`)."""

    name: str
    mb: int
    read_on: tuple[Platform, ...]
    slots: float = 1


# Linux: its peak × 1.25, 253 MB answering all seven (cloud, 4 cores, its max resident set off `wait4`,
# 12-10). Windows: 228 MB on the desk answering six (16 cores, a changed gate of all 31 checks, 12-10).
ENGINE_HOST = Host("engine-host", mb=round(1.25 * (228 if sys.platform == "win32" else 253)), read_on=_BOTH)


# Each `mb` is the job peak measured on a cold cache (after `#`, with the platform it was read on,
# `read_on`) plus about a quarter; a check at 0 spawns no process. Windows reads its job's commit
# charge, Linux the tree's resident set: where both were read and differ, the cap is one line per platform.
CHECKS: tuple[Check, ...] = (
    Check(
        "ruff-format",
        "py",
        ruff("format", "--check"),
        mb=185,  # 146 Windows
        tier="commit",
        reads=_TREE,
        narrow=PY_FILES,
    ),
    Check(
        "ruff-check",
        "py",
        ruff("check"),
        mb=235,  # 186 Windows
        tier="commit",
        reads=_TREE,
        narrow=PY_FILES,
    ),
    Check("deptry", "py", deptry, mb=50, reads=_PYTHON),  # 37 Windows
    Check(
        "mypy",
        "py",
        mypy,
        # One measured line per platform, cold: 570 MB Windows, 663 Linux (cloud, 4 cores, the tree's
        # resident set sampled off /proc, 12-10).
        mb=round(1.25 * (570 if sys.platform == "win32" else 663)),
        read_on=_BOTH,
        reads=_PYTHON,
    ),
    Check(
        "extras",
        "py",
        extras,
        mb=0,
        tier="commit",
        reads=(
            "pyproject.toml",
            ".github/workflows/",
            "deploy-linux/",
            "promptpotter/shared/extras.py",
            *code("scripts/gatehouse/declared_extras.py"),
        ),
    ),
    Check(
        "layering", "py", layering, mb=0, tier="commit", reads=("promptpotter/", *code("scripts/gatehouse/layering.py"))
    ),
    Check("faults", "py", faults, mb=0, tier="commit", reads=("promptpotter/", *code("scripts/gatehouse/faults.py"))),
    Check("help-imports", "py", help_imports, mb=55, reads=_ENGINE_PROBES),  # 43 Windows
    # A hosted check spawns no process of its own: `ENGINE_HOST`'s cap is its.
    Check("handler-tables", "py", handler_tables, mb=0, reads=_ENGINE_PROBES),
    Check("refusal-words", "py", refusal_words, mb=0, reads=_ENGINE_PROBES),
    Check(
        "definitions-open",
        "py",
        definitions_open,
        mb=0,
        reads=(
            *ENGINE_RUNTIME,
            "research/datasets/",
            *code("scripts/gatehouse/definitions_open.py"),
            "scripts/processes.py",  # the generator's writer
        ),
        writes=("research/datasets/unwritten-rules/",),
    ),
    Check("instruction-files", "py", instruction_files, mb=45, tier="commit", reads=_TREE),  # 33 Windows
    Check("doc-claims", "py", doc_claims, mb=170, reads=_TREE),  # 135 Windows
    Check(
        "surface-ledger",
        "py",
        surface_ledger,
        mb=375,  # 300 Windows (12-04, rebuilt 3.14.10 venv), with no facts kept and the merge-base's count beside it
        reads=SURFACE_LEDGER_READS,
    ),
    # "py" so it runs without `webapp/node_modules`, which is routinely absent.
    Check("undiffable", "py", undiffable, mb=0, tier="commit", reads=_TREE),
    Check(
        "size-tokens",
        "py",
        size_tokens,
        mb=0,
        tier="commit",
        reads=("webapp/app/", "webapp/components/", *code("scripts/gatehouse/size_tokens.py")),
    ),
    # A regenerator reads what it imports and its own output. `ts-types` also writes the engine's
    # served contract, so every engine reader runs after it, and it runs after `optimizer-schemas`.
    Check(
        "ts-types",
        "py",
        ts_types,
        mb=0,
        tier="commit",
        reads=(*ENGINE_RUNTIME, *_REGENERATORS, *code("scripts/build_ts_types.py"), _GENERATED_TYPES),
        writes=(_GENERATED_TYPES, _SERVED_CONTRACT),
    ),
    # "web", unlike its siblings: it reads `simple-icons` out of `webapp/node_modules`.
    Check(
        "vendor-marks",
        "web",
        vendor_marks,
        mb=15,  # 12 Windows
        tier="commit",
        reads=(
            *_REGENERATORS,
            *code("scripts/build_vendor_marks.py"),
            "webapp/assets/vendor-marks/",
            _GENERATED_MARKS,
            "webapp/package-lock.json",
            *(f"*{rel}" for rel in LastGreen.INSTALLED),  # the generator reads the icons `npm ci` installed
        ),
        writes=(_GENERATED_MARKS,),
    ),
    Check(
        "optimizer-schemas",
        "py",
        optimizer_schemas,
        mb=0,
        tier="commit",
        # Its imports stay below presentation, so `ts-types`' served contract is no input of its.
        reads=(*_BELOW_PRESENTATION, *_REGENERATORS, *code("scripts/build_optimizer_schemas.py")),
        writes=("promptpotter/assets/optimizers/", "promptpotter/assets/checkin/"),
    ),
    Check(
        "specs",
        "py",
        specs,
        mb=0,
        reads=(*ENGINE_RUNTIME, *_REGENERATORS, *code("scripts/build_specs.py"), "docs/specs/"),
        writes=("docs/specs/",),
    ),
    Check("schema-builds", "py", schema_builds, mb=0, reads=_ENGINE_PROBES),
    # Reads no leg, so it starts at once.
    Check(
        "pytest",
        "py",
        pytest(journeys=False),
        mb=660,  # 599 Windows (the desk) at r13e's landing (2026-12-12; 541 at launch-lines', 2026-12-10), ~10% above
        reads=(*ENGINE_RUNTIME, "tests/", *suite_code(journeys=False), f"-{JOURNEYS}/"),
        narrow=moved_tests,
        platform_job="suite",
    ),
    # Every entry a leg reader reads into the leg store (`leg_store.py::Stored`), in one pool: every
    # optimizer's legs and the nested entry, or the nested entry alone where only its readers run
    # (`offline_legs.py::offline_run`). The store builds only the entries whose sources moved, so it
    # keeps no green of its own. The one door writing
    # `behaviour_keys.json` and the estimator corpus beside it: red where either moved, or where a
    # key would hash an id cut from the held keys, which it never writes
    # (`offline_run.py::behaviour_keys`). Every leg reader runs after it, on the keys it left.
    Check(
        OFFLINE_RUN,
        "py",
        offline_run,
        mb=OFFLINE_RUN_CAP_MB,  # Windows CI's line (`processes.py`)
        tier="landing",
        slots=_leg_pool_slots,
        reads=_OFFLINE_LEGS,
        builds=(*_DEFAULT_LEGS, _NESTED_LEGS),
        left=left_unbuilt,
        platform_job="legs",
    ),
    # Each leg's facts, judged over the entries `offline-run` filed: it runs after it, so it builds
    # none and holds its own peak alone.
    Check(
        "journeys",
        "py",
        pytest(journeys=True),
        mb=round(1.25 * 1598),  # 1598 Linux (cloud, 4 cores, the tree's PSS, 12-24) at `journeys/conftest.py::JUDGES`
        read_on=("linux",),
        slots=2.3,  # 2.31
        tier="landing",
        reads=(
            *_OFFLINE_LEGS,
            *_DEFAULT_LEGS,
            _NESTED_LEGS,
            "tests/conftest.py",
            f"{JOURNEYS}/",
            *suite_code(journeys=True),
        ),
        platform_job="legs",
    ),
    # An edit check, so `--changed` regenerates what a change makes stale: each webapp check naming
    # the served values runs after it (`_producers`). It reads the nested entry: potter's straight run
    # and its L4 campaign, which `offline-run` builds alone where no default reader runs.
    Check(
        "served-values",
        "py",
        served_values,
        mb=280,  # 224 Linux (cloud, 4 cores, 12-10) reading potter's built full entry, 0.97 cpu/wall
        read_on=("linux",),
        reads=(*_OFFLINE_LEGS, _NESTED_LEGS, *code("scripts/build_ts_types.py"), _SERVED_VALUES),
        writes=(_SERVED_VALUES,),
    ),
    Check(
        "optimizer-plugin",
        "py",
        optimizer_plugin,
        mb=348,  # 278 Windows (the desk, r10b's landing, 2026-12-16; 245-272 at the landings before it)
        tier="landing",
        # The example plugin is the scenario it alone installs and runs.
        changed_paths=("scripts/", f"{EXAMPLE_PLUGIN_DIR}/"),
        reads=(
            *OFFLINE_RUN_READS,
            *(f"-{p}" for p in LEG_OUTPUTS),
            f"{EXAMPLE_PLUGIN_DIR}/",
            # The facts it runs (`test_served_leg.py`) and the leg readers they import.
            "tests/journeys/",
            *code("scripts/gatehouse/optimizer_plugin.py"),
        ),
        platform_job="legs",
    ),
    # Every leg against the `--against` revision's, both out of the leg store, which builds what it lacks.
    Check(
        "equals-main",
        "parity",
        equals_main,
        mb=175,  # 140 Windows
        tier="landing",
        reads=(*_OFFLINE_LEGS, *_DEFAULT_LEGS),
    ),
    Check(
        "lockfile", "web", lockfile, mb=0, tier="commit", reads=(*_WEBAPP_READS, *code("scripts/gatehouse/lockfile.py"))
    ),
    Check(
        "eslint",
        "web",
        eslint,
        # One measured line per platform: 1706 MB Windows commit charge, 261 MB Linux resident set
        # (cloud, 4 cores, the 12-10 critique), so Linux reserves no Windows reading.
        mb=round(1.25 * (1706 if sys.platform == "win32" else 261)),
        read_on=_BOTH,
        slots=1.3,  # 1.27
        tier="commit",
        reads=(*_WEBAPP_READS, *web_tools.CODE),
        narrow=LINTED_FILES,
    ),
    # It and `tsc` name the served values, which `lib/test-fixtures.ts` imports.
    Check(
        "vitest",
        "web",
        vitest,
        mb=911,  # 729 Windows
        slots=1.3,  # 1.33
        reads=(*_WEBAPP_READS, *web_tools.CODE, _SERVED_VALUES),
        narrow=web_modules,
    ),
    Check(
        "vite-build",
        "web",
        vite_build,
        mb=1360,  # 1086 Windows
        slots=1.6,  # 1.61
        reads=(*_WEBAPP_READS, *web_tools.CODE),
        # Inside `out/`, so vite's `emptyOutDir` takes it with the product it vouched for.
        builds=("webapp/out/.built-{key}",),
    ),
    # Its incremental `tsconfig.tsbuildinfo` is written only where its content moved.
    Check(
        "tsc",
        "web",
        tsc,
        mb=735,  # 586 Windows
        slots=2,  # 2.05
        tier="commit",
        reads=(*_WEBAPP_READS, *web_tools.CODE, _SERVED_VALUES),
    ),
    Check("npm-audit", "release", npm_audit, mb=115),  # 91 Windows
    Check("pip-audit", "release", pip_audit, mb=220),  # 178 Windows on a cold run, 151 warm
    Check("advisories", "release", advisories, mb=115),  # 93 Windows
)


def _graph_order() -> list[Check]:
    placed: list[Check] = []
    while len(placed) < len(CHECKS):
        ready = [c for c in CHECKS if c not in placed and set(_producers(c, CHECKS)) <= set(placed)]
        if not ready:
            cycle = [c.name for c in CHECKS if c not in placed]
            raise AssertionError(f"the checks' writes and reads form a cycle among {cycle}")
        placed += ready
    return placed


NAMED = {c.name: c for c in CHECKS}
_graph_order()
# The products the landing checks read, pinned beneath the derived edges.
assert OFFLINE_RUN in {b.name for b in _builders(NAMED["journeys"], CHECKS)}
# The host answers its members in the graph's order, in one process: none waits on a check outside it,
# and `schema-builds`, which rebuilds every model, answers after every member reading one.
_HOSTED = [c for c in _graph_order() if isinstance(c.run, Hosted)]
assert all(set(_producers(c, CHECKS)) <= set(_HOSTED) for c in _HOSTED)
assert _HOSTED[-1] is NAMED["schema-builds"]


@dataclass(frozen=True)
class Result:
    check: Check
    rc: int
    out: str
    secs: float
    key: str | None
    kept: bool = False  # green on these inputs already, so not run
    # What a verdict not red leaves unsaid: the products it did not build, or the paths alone it ran
    # over. Empty is the whole check, the one verdict that reads `ok` and counts as green.
    left: str = ""
    # When it started, in seconds from the schedule's start: a schedule is read off the log.
    began: float = 0.0
    # Every process it started, at once; `None` where no job object meters (off Windows), and for a
    # hosted check, which starts none: its host's peak is the host's (`schedule`).
    peak_mb: int | None = None
    # The CPU-s of every process it started: ÷ `secs` re-measures `Check.slots`.
    cpu_secs: float | None = None


def _metered[T](
    unit: Check | Host,
    body: Callable[[], T],
    groups: dict[Check | Host, MeteredGroup],
    moved: threading.Condition,
    reading: threading.Lock,
) -> tuple[T, int | None, float | None]:
    """*body*'s answer, every process it started metered as *unit*'s one group: their peak and CPU-s."""
    metered.group = group = open_group()
    with moved:
        groups[unit] = group
    try:
        answer = body()
    finally:
        metered.group = None
        with moved:
            del groups[unit]
        # Never under a table read: the scheduler reads its handle under `reading`, off `moved`.
        with reading:
            peak, cpu = close_group(group)
    return answer, peak, cpu


def _execute(
    check: Check,
    run: Callable[[Selection], Outcome],
    sel: Selection,
    store: LastGreen | None,
    groups: dict[Check | Host, MeteredGroup],
    moved: threading.Condition,
    reading: threading.Lock,
) -> Result:
    result, peak, cpu = _metered(check, lambda: _verdict(check, run, sel, store), groups, moved, reading)
    if result.kept:
        return result
    if over_cap(check, peak):
        # Red past its own run: no stamp it left vouches for a rerun. A store entry is kept by its
        # content, which a peak says nothing of.
        for path in (p for p in check.builds if not _in_store(p)):
            shutil.rmtree(REPO / path.format(key=result.key), ignore_errors=True)
        over = f"peaked at {peak} MB, over its {check.mb} MB cap.\n{result.out}"
        return dataclasses.replace(result, rc=result.rc or 1, out=over, peak_mb=peak, cpu_secs=cpu)
    return dataclasses.replace(result, peak_mb=peak, cpu_secs=cpu)


def _asking(engine: EngineHost, asked: Hosted) -> Callable[[Selection], Outcome]:
    return lambda _: engine.ask(asked)


def _verdict(check: Check, run: Callable[[Selection], Outcome], sel: Selection, store: LastGreen | None) -> Result:
    """*check*'s verdict as *run* answers it, or its kept green."""
    began = time.monotonic()
    try:
        key = None if store is None else check.key(store)
        if store is not None and check.kept(store, key):
            return Result(check, 0, "", 0.0, key, kept=True)
        if sel.changed is not None and check.narrow is not None:
            mine = [path for path in sel.changed if reads(path, check.inputs() or ())]
            sel = dataclasses.replace(sel, narrowed=check.narrow(mine))
        rc, out = run(sel)
        narrowed = sel.narrowed is not None
        if narrowed or (store is not None and check.key(store) != key):
            key = None  # narrowed, or edited while it ran: the verdict is for no tree anyone can name
        for path in check.builds if not rc and key is not None else ():
            (REPO / path.format(key=key)).touch()
        left = f"left all but the {len(sel.narrowed)} paths of its --changed" if sel.narrowed is not None else ""
        if check.left is not None and (unbuilt := check.left()):
            left = f"left {', '.join(unbuilt)}"
    except Exception as exc:  # a broken check is a red check, never a silent skip
        logger.exception("check %s raised", check.name)
        rc, out, key, left = 1, f"{type(exc).__name__}: {exc}", None, ""
    return Result(check, rc, out, time.monotonic() - began, key, left="" if rc else left)


def schedule(
    checks: Sequence[Check], asked: Sequence[Check], sel: Selection, store: LastGreen | None, walls: Walls
) -> tuple[list[Result], list[tuple[Host, int | None]]]:
    """Each check's verdict, those *asked* and the builders they pulled in (`with_builders`), a pulled one
    building only what the others read; and the peak of each host that answered one: a hosted check runs inside
    `ENGINE_HOST`, which is scheduled as one check is, once, its members' producers met but its own.
    Each check once its producers are done, while a core is free and memory holds it; first the
    one with the longest path still behind it (its last wall and its longest waiter's path, *walls*),
    then the one most others wait on, then the widest. A core is free while the running checks keep fewer
    busy than the box has (their `slots`), so a check as wide as the box still starts beside a
    narrow one rather than waiting out every check started after it. Memory is counted once: what the box
    has available now already excludes what each running check holds, so a running check reserves
    only its headroom, its cap less what its processes hold now (`metering.py::held_mb`, one table
    read a pass, off the lock a finishing check takes; an unknown hold reserves the whole cap), and
    a check starts where its cap fits in what is available less every running check's headroom.
    One that does not fit is asked again on a beat as memory frees, not only as a check ends; one
    too big for the box runs when nothing else does."""
    done: dict[Check, Result] = {}
    running: dict[Check | Host, float] = {}  # each running unit, at its start offset
    started: set[Check | Host] = set()
    groups: dict[Check | Host, MeteredGroup] = {}
    hosts: list[tuple[Host, int | None]] = []
    waiting = Counter(p for c in checks for p in _producers(c, checks))
    path_left: dict[Check, float] = {}
    for check in reversed(_graph_order()):  # every waiter's path before its producer's
        if check in checks:
            behind = [path_left[w] for w in checks if check in _producers(w, checks)]
            path_left[check] = walls.of(check.name) + max(behind, default=0.0)
    hosted = [c for c in _HOSTED if c in checks]
    units: list[Check | Host] = [c for c in checks if c not in hosted] + [ENGINE_HOST] * bool(hosted)

    def members(unit: Check | Host) -> list[Check]:
        return hosted if isinstance(unit, Host) else [unit]

    needs = {u: {p for c in members(u) for p in _producers(c, checks)} - set(members(u)) for u in units}
    moved, reading = threading.Condition(), threading.Lock()
    began = time.monotonic()
    busy: dict[Check | Host, float] = {}

    def handed(check: Check) -> Selection:
        """*sel* as *check* reads it: every product of one asked, and of one pulled in those the others read."""
        return sel if check in asked else dataclasses.replace(sel, products=_read_products(check, checks))

    def slots(unit: Check | Host) -> float:
        """The cores *unit* keeps busy, read once, as it first stands ready to be placed."""
        if unit not in busy:
            busy[unit] = unit.slots if isinstance(unit, Host) else unit.cores(handed(unit))
        return busy[unit]

    def reserved_mb() -> int:
        """Every running check's cap less what it holds now; a group not yet open, or read unknown, its whole cap."""
        opened = {check: group for check in running if (group := groups.get(check)) is not None}
        moved.release()
        try:
            with reading:
                held = dict(zip(opened, held_mb(list(opened.values())), strict=True))
        finally:
            moved.acquire()
        return sum(max(0, check.mb - (held.get(check) or 0)) for check in running)

    def filed(check: Check, result: Result) -> None:
        """Under `moved`: its verdict line as it ends, so a long gate is watched; failures print at the end."""
        if not result.kept:
            word = "FAIL" if result.rc else "part" if result.left else "ok"
            said = _said(
                check.name, check.kind, word, result.began, result.secs, result.peak_mb, check.mb, result.cpu_secs
            )
            print(said + f"  {result.left}" * bool(result.left), flush=True)
        done[check] = result
        moved.notify()

    def execute(check: Check) -> None:
        assert not isinstance(check.run, Hosted), check.name  # its host answers it
        result = _execute(check, check.run, handed(check), store, groups, moved, reading)
        with moved:
            filed(check, dataclasses.replace(result, began=running.pop(check)))

    def answer(host: Host) -> None:
        answered: list[Check] = []

        def ask_each() -> None:
            with EngineHost() as engine:
                for check in hosted:
                    at, asked = time.monotonic() - began, check.run
                    assert isinstance(asked, Hosted)
                    result = _verdict(check, _asking(engine, asked), sel, store)
                    if check.writes and result.rc:
                        engine.end()  # it rewrote a tracked file: no later member reads a module from before
                    with moved:
                        filed(check, dataclasses.replace(result, began=at, cpu_secs=engine.cpu.get(asked)))
                    if not result.kept:
                        answered.append(check)

        _, peak, cpu = _metered(host, ask_each, groups, moved, reading)
        with moved:
            if over_cap(host, peak):
                for check in answered:
                    over = f"its host {host.name} peaked at {peak} MB, over its {host.mb} MB cap.\n{done[check].out}"
                    done[check] = dataclasses.replace(done[check], rc=done[check].rc or 1, out=over)
            at = running.pop(host)
            if answered:
                secs = time.monotonic() - began - at
                word = "FAIL" if over_cap(host, peak) else "ok"
                print(_said(host.name, "host", word, at, secs, peak, host.mb, cpu), flush=True)
                hosts.append((host, peak))
            moved.notify()

    # Until every unit has ended: a host outlives its last member's verdict until its process is reaped.
    with moved:
        while len(started) < len(units) or running:
            # Read first: a unit ending while the table is read is out of `running` before `ready` is asked.
            short, free, reserved = False, free_mb(), reserved_mb()
            ready = [u for u in units if u not in started and done.keys() >= needs[u]]
            for unit in sorted(
                ready,
                key=lambda u: (
                    -max(path_left[c] for c in members(u)),
                    -sum(waiting[c] for c in members(u)),
                    -slots(u),
                    -u.mb,
                ),
            ):
                over = bool(running) and reserved + unit.mb > free
                short = short or over
                if over or sum(slots(u) for u in running) >= CORES:
                    continue
                reserved += unit.mb
                started.add(unit)
                running[unit] = time.monotonic() - began
                # Daemons, so Ctrl+C ends the gate rather than waiting out each check.
                target, args = (answer, (unit,)) if isinstance(unit, Host) else (execute, (unit,))
                threading.Thread(target=target, args=args, daemon=True).start()
            if len(started) < len(units) or running:
                moved.wait(_MEMORY_BEAT_S if short else None)
    return [done[check] for check in checks], hosts


def _said(name: str, kind: str, word: str, at: float, secs: float, peak: int | None, mb: int, cpu: float | None) -> str:
    """A verdict line: its *word*, when it started, its wall, its peak against its cap, its cores busy."""
    cores = "-" if cpu is None or not secs else f"{cpu / secs:.2f}"
    held = f"{peak or '-'} of {mb} MB"
    return f"{name:<24}{kind:<8}{word:>5}{f'@{at:.1f}s':>9}{secs:>8.1f}s{held:>16}{cores:>6} cpu/wall"


def over_cap(capped: Check | Host, peak: int | None) -> bool:
    """Red past its cap only on a platform the cap was read on (`Check.read_on`)."""
    return peak is not None and peak > capped.mb and sys.platform in capped.read_on


def owed_readings(peaks: Sequence[tuple[Check | Host, int | None]]) -> list[str]:
    """Each metered peak whose cap was read on another platform: the reading still owed, never a verdict."""
    return [
        f"{capped.name}: peaked at {peak} MB on {sys.platform}; its {capped.mb} MB cap is a "
        f"{'/'.join(capped.read_on)} reading, so this platform's is owed"
        for capped, peak in peaks
        if peak is not None and sys.platform not in capped.read_on
    ]


def file_walls(results: Sequence[Result], walls: Walls) -> None:
    """Each green build's wall into *walls*' file: a red run's or a kept verdict's measures no build,
    and a leg store builder's (`offline-run`) is filed by its own build, which alone knows it built."""
    for r in results:
        if not r.kept and not r.rc and not r.check.stored:
            walls.ran(r.check.name, r.secs)
    walls.file()


# How often a check held on memory reads the box again.
_MEMORY_BEAT_S = 2.0


def with_builders(checks: list[Check]) -> list[Check]:
    """`checks` plus every builder of a product they read, transitively, in the graph's order, so
    `--only journeys` never reads a product older than its sources."""
    pulled, todo = list(checks), list(checks)
    while todo:
        for builder in _builders(todo.pop(), CHECKS):
            if builder not in pulled:
                pulled.append(builder)
                todo.append(builder)
    return sorted(pulled, key=CHECKS.index)


def asked_kinds(args: argparse.Namespace) -> set[str]:
    """`--against` adds parity to the kinds asked, never stands in for them: a landing's one gate proves both."""
    selected = (("py", args.py), ("web", args.web), ("release", args.release))
    kinds = {kind for kind, on in selected if on} or {"py", "web"}
    return kinds | ({"parity"} if args.against is not None else set())


def asked_checks(args: argparse.Namespace) -> set[str]:
    return {name for value in args.only for name in value.split(",") if name}


def query(args: argparse.Namespace, sel: Selection) -> list[Check]:
    """The checks this run asks, by name, by platform or by kind; the builders they read, `with_builders` adds."""
    asked = asked_checks(args)
    checks = (
        [c for c in CHECKS if c.name in asked]
        if asked
        else [c for c in CHECKS if c.platform_job == args.platform_bound]
        if args.platform_bound
        else [c for c in CHECKS if c.kind in asked_kinds(args) and (c.tier == "commit" or not args.staged)]
    )
    if sel.changed is not None and not asked:
        # A check is kept by a changed path it reads; a landing check only by one under its
        # `Check.changed_paths`. `--staged` asks only commit checks, so it keeps each that reads a
        # staged path. The parity kind is asked by naming its revision, so a change never narrows it.
        checks = [
            c
            for c in checks
            if c.kind == "parity"
            or any(
                reads(path, c.inputs() or ()) and (c.tier != "landing" or path.startswith(c.changed_paths))
                for path in sel.changed
            )
        ]
    return checks
