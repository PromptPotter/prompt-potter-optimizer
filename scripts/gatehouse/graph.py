"""The checks, their inputs, and the schedule that runs them in the table's order."""

import argparse
import dataclasses
import logging
import time
from collections.abc import Callable, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass
from typing import Literal

from last_green import ENGINE_RUNTIME, LEG_OUTPUTS, OFFLINE_RUN, OFFLINE_RUN_READS, LastGreen, reads
from processes import REPO, Outcome

from gatehouse import web_tools
from gatehouse.advisories import advisories, npm_audit, pip_audit
from gatehouse.declared_extras import extras
from gatehouse.definitions_open import definitions_open
from gatehouse.doc_claims import doc_claims
from gatehouse.engine_probes import EngineHost, Hosted, handler_tables, help_imports, refusal_words, schema_builds
from gatehouse.faults import faults
from gatehouse.import_closure import code
from gatehouse.instruction_files import instruction_files
from gatehouse.kit import EXAMPLE_PLUGIN_DIR, probe
from gatehouse.layering import layering
from gatehouse.lockfile import lockfile
from gatehouse.offline_legs import offline_run
from gatehouse.optimizer_plugin import optimizer_plugin
from gatehouse.python_tools import JOURNEYS, PY_FILES, deptry, moved_tests, mypy, pytest, ruff, suite_code
from gatehouse.regenerators import optimizer_schemas, specs, ts_types, vendor_marks
from gatehouse.selection import Selection
from gatehouse.size_tokens import size_tokens
from gatehouse.undiffable import undiffable
from gatehouse.web_tools import LINTED_FILES, eslint, tsc, vite_build, vitest, web_modules

logger = logging.getLogger(__name__)

# How many checks run at once: narrow, so their processes fit a small box's memory together.
WIDTH = 3

# Too narrow is the one way a kept green can lie, so widen on any doubt: `_TREE` costs only a rerun.
_TREE = ("",)
_ENGINE = ("!webapp/",)
# What a Python type or import checker reads: Python sources, wherever they stand, and the config
# naming its files and declared packages; a doc moving reruns neither.
_PYTHON = ("*.py", "*.pyi", "pyproject.toml")
_GENERATED_TYPES = "webapp/lib/api/types.generated.ts"
_SERVED_CONTRACT = "promptpotter/presentation/api/served_contract.py"
_GENERATED_MARKS = "webapp/components/ui/vendor-marks.generated.ts"
_WEBAPP_READS = ("webapp/",)
_REGENERATORS = code("scripts/gatehouse/regenerators.py")
_ENGINE_PROBES = (*ENGINE_RUNTIME, *code("scripts/gatehouse/engine_probes.py"))
# The keys the legs' build writes stand for those legs' sources: a commit moving only them re-runs no reader.
_OFFLINE_LEGS = (*OFFLINE_RUN_READS, *(f"-{p}" for p in LEG_OUTPUTS), *code("scripts/gatehouse/offline_legs.py"))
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


@dataclass(frozen=True)
class Check:
    name: str
    # CI's `check` job runs `py` and `web`, publish.yml `release`.
    kind: Literal["py", "web", "release"]
    # What answers it: a callable the gate runs, or a probe the engine host answers.
    run: Callable[[Selection], Outcome] | Hosted
    # `commit`: the pre-commit set, cheap and writing nothing a sibling gate reads, so a gate of
    # only these never queues; `landing` proves a landing: `--changed` leaves the product it reads
    # to the landing, but for an edit under `changed_paths`.
    tier: Literal["commit", "edit", "landing"] = "edit"
    # The path prefixes whose edit keeps a landing check under `--changed` (`query`): a script or a
    # scenario it alone runs, so a break there shows nowhere else.
    changed_paths: tuple[str, ...] = ("scripts/",)
    # Empty is the engine's prefixes; `!prefix` is everything outside one.
    reads: tuple[str, ...] = ()
    # Tracked files it regenerates: every check reading one runs after it.
    writes: tuple[str, ...] = ()
    # The check whose untracked product it reads: asked with it, and run before it.
    after: str | None = None
    # It leaves an untracked product, so it runs each time it is asked: a kept green vouches for no file.
    builds: bool = False
    # Returns `None` where ownership cannot be told, and then the whole check runs.
    narrow: Callable[[Sequence[str]], tuple[str, ...] | None] | None = None
    # Its verdict is the platform's: it runs paths, processes, signals, file locks or a venv build.
    # CI's `windows` job runs these (`--platform-bound`); every other verdict is Linux's.
    platform_bound: bool = False

    def inputs(self) -> tuple[str, ...]:
        return self.reads or _ENGINE

    def key(self, store: LastGreen) -> str | None:
        """Its sources' content; `None`, no green kept, where it builds or reads a product, or asks the network."""
        return None if self.kind == "release" or self.builds or self.after else store.key(self.inputs())


# In the order they start: the regenerators whose files the rest read, then the longest first.
CHECKS: tuple[Check, ...] = (
    Check(
        "optimizer-schemas",
        "py",
        optimizer_schemas,
        tier="commit",
        # Its imports stay below presentation, so `ts-types`' served contract is no input of its.
        reads=(*_BELOW_PRESENTATION, *_REGENERATORS, *code("scripts/build_optimizer_schemas.py")),
        writes=("promptpotter/assets/optimizers/", "promptpotter/assets/checkin/"),
    ),
    # It also writes the engine's served contract, so every engine reader runs after it.
    Check(
        "ts-types",
        "py",
        ts_types,
        tier="commit",
        reads=(*ENGINE_RUNTIME, *_REGENERATORS, *code("scripts/build_ts_types.py"), _GENERATED_TYPES),
        writes=(_GENERATED_TYPES, _SERVED_CONTRACT),
    ),
    # "web", unlike its siblings: it reads `simple-icons` out of `webapp/node_modules`.
    Check(
        "vendor-marks",
        "web",
        vendor_marks,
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
    # Every leg, built fresh, and the one door writing `behaviour_keys.json` and the estimator corpus
    # beside it: red where either moved (`offline_run.py::behaviour_keys`).
    Check(OFFLINE_RUN, "py", offline_run, tier="landing", reads=_OFFLINE_LEGS, builds=True, platform_bound=True),
    Check(
        "specs",
        "py",
        specs,
        reads=(*ENGINE_RUNTIME, *_REGENERATORS, *code("scripts/build_specs.py"), "docs/specs/"),
        writes=("docs/specs/",),
    ),
    Check(
        "journeys",
        "py",
        pytest(journeys=True),
        tier="landing",
        reads=(*_OFFLINE_LEGS, "tests/conftest.py", f"{JOURNEYS}/", *suite_code(journeys=True)),
        after=OFFLINE_RUN,
        platform_bound=True,
    ),
    Check("eslint", "web", eslint, tier="commit", reads=(*_WEBAPP_READS, *web_tools.CODE), narrow=LINTED_FILES),
    Check(
        "pytest",
        "py",
        pytest(journeys=False),
        reads=(*ENGINE_RUNTIME, "tests/", *suite_code(journeys=False), f"-{JOURNEYS}/"),
        narrow=moved_tests,
        platform_bound=True,
    ),
    Check("mypy", "py", mypy, reads=_PYTHON),
    Check(
        "optimizer-plugin",
        "py",
        optimizer_plugin,
        tier="landing",
        # The example plugin is the scenario it alone installs and runs.
        changed_paths=("scripts/", f"{EXAMPLE_PLUGIN_DIR}/"),
        reads=(
            *OFFLINE_RUN_READS,
            *(f"-{p}" for p in LEG_OUTPUTS),
            f"{EXAMPLE_PLUGIN_DIR}/",
            # The facts it runs (`test_served_leg.py`) and the leg readers they import.
            f"{JOURNEYS}/",
            *code("scripts/gatehouse/optimizer_plugin.py"),
        ),
    ),
    Check(
        "surface-ledger",
        "py",
        probe("scripts/complexity_ledger.py", lambda _: (0, "")),
        reads=(
            *("promptpotter/", "scripts/", "tests/", f"{EXAMPLE_PLUGIN_DIR}/"),
            *(f"webapp/{root}/" for root in ("app", "components", "lib")),
        ),
    ),
    Check("handler-tables", "py", handler_tables, reads=_ENGINE_PROBES),
    Check("refusal-words", "py", refusal_words, reads=_ENGINE_PROBES),
    # The host's last: it rebuilds every model a probe before it reads.
    Check("schema-builds", "py", schema_builds, reads=_ENGINE_PROBES),
    Check("help-imports", "py", help_imports, reads=_ENGINE_PROBES),
    Check(
        "definitions-open",
        "py",
        definitions_open,
        reads=(*ENGINE_RUNTIME, "research/datasets/", *code("scripts/gatehouse/definitions_open.py")),
    ),
    Check("tsc", "web", tsc, tier="commit", reads=(*_WEBAPP_READS, *web_tools.CODE)),
    Check("vitest", "web", vitest, reads=(*_WEBAPP_READS, *web_tools.CODE), narrow=web_modules),
    Check("vite-build", "web", vite_build, reads=(*_WEBAPP_READS, *web_tools.CODE), builds=True),
    Check("doc-claims", "py", doc_claims, reads=_TREE, writes=("*.md",)),
    Check("ruff-format", "py", ruff("format", "--check"), tier="commit", reads=_TREE, narrow=PY_FILES),
    Check("ruff-check", "py", ruff("check"), tier="commit", reads=_TREE, narrow=PY_FILES),
    Check("deptry", "py", deptry, reads=_PYTHON),
    Check("instruction-files", "py", instruction_files, tier="commit", reads=_TREE),
    Check(
        "extras",
        "py",
        extras,
        tier="commit",
        reads=(
            "pyproject.toml",
            ".github/workflows/",
            "deploy-linux/",
            "promptpotter/shared/extras.py",
            *code("scripts/gatehouse/declared_extras.py"),
        ),
    ),
    Check("layering", "py", layering, tier="commit", reads=("promptpotter/", *code("scripts/gatehouse/layering.py"))),
    Check("faults", "py", faults, tier="commit", reads=("promptpotter/", *code("scripts/gatehouse/faults.py"))),
    # "py" so it runs without `webapp/node_modules`, which is routinely absent.
    Check("undiffable", "py", undiffable, tier="commit", reads=_TREE),
    Check(
        "size-tokens",
        "py",
        size_tokens,
        tier="commit",
        reads=("webapp/app/", "webapp/components/", *code("scripts/gatehouse/size_tokens.py")),
    ),
    Check("lockfile", "web", lockfile, tier="commit", reads=(*_WEBAPP_READS, *code("scripts/gatehouse/lockfile.py"))),
    Check("npm-audit", "release", npm_audit),
    Check("pip-audit", "release", pip_audit),
    Check("advisories", "release", advisories),
)
NAMED = {c.name: c for c in CHECKS}


def _producers(check: Check, among: Sequence[Check]) -> list[Check]:
    """What of *among* ends before *check* starts: the check it runs `after`, each one regenerating a file it reads,
    and the probe the one engine host answers before its."""
    rewriters = [c for c in among if any(reads(path, check.inputs()) for path in c.writes)]
    hosted = [c for c in among if isinstance(c.run, Hosted)]
    before = hosted[: hosted.index(check)][-1:] if check in hosted else []
    return [c for c in among if c is not check and (c.name == check.after or c in before or c in rewriters)]


# The order is a schedule: none waits on a check below it.
assert all(CHECKS.index(p) < at for at, c in enumerate(CHECKS) for p in _producers(c, CHECKS))


@dataclass(frozen=True)
class Result:
    check: Check
    rc: int
    out: str
    secs: float
    key: str | None
    kept: bool = False  # green on these inputs already, so not run
    # How many paths alone it ran over; `None` is the whole check, the one verdict that reads `ok` and counts as green.
    part: int | None = None


def _verdict(check: Check, engine: EngineHost, sel: Selection, store: LastGreen | None) -> Result:
    """*check*'s verdict, or its kept green."""
    began = time.monotonic()
    try:
        key = None if store is None else check.key(store)
        if store is not None and key is not None and store.holds(check.name, key):
            return Result(check, 0, "", 0.0, key, kept=True)
        if sel.changed is not None and check.narrow is not None:
            mine = [path for path in sel.changed if reads(path, check.inputs())]
            sel = dataclasses.replace(sel, narrowed=check.narrow(mine))
        rc, out = engine.ask(check.run) if isinstance(check.run, Hosted) else check.run(sel)
        if sel.narrowed is not None or (store is not None and check.key(store) != key):
            key = None  # narrowed, or edited while it ran: the verdict is for no tree anyone can name
        part = None if sel.narrowed is None else len(sel.narrowed)
    except Exception as exc:  # a broken check is a red check, never a silent skip
        logger.exception("check %s raised", check.name)
        rc, out, key, part = 1, f"{type(exc).__name__}: {exc}", None, None
    return Result(check, rc, out, time.monotonic() - began, key, part=None if rc else part)


def schedule(checks: Sequence[Check], sel: Selection, store: LastGreen | None) -> list[Result]:
    """Each check's verdict: the first `WIDTH` whose producers ended run at once, in the table's order. A verdict
    prints as it ends, so a long gate is watched; failures print at the end."""
    done: dict[Check, Result] = {}
    waiting, running = list(checks), dict[Future[Result], Check]()
    pool = ThreadPoolExecutor(WIDTH)
    try:
        with EngineHost() as engine:
            while waiting or running:
                ready = [c for c in waiting if done.keys() >= {*_producers(c, checks)}]
                for check in ready[: WIDTH - len(running)]:
                    waiting.remove(check)
                    running[pool.submit(_verdict, check, engine, sel, store)] = check
                for ended in wait(running, return_when=FIRST_COMPLETED).done:
                    check = running.pop(ended)
                    done[check] = result = ended.result()
                    if not result.kept:
                        word = "FAIL" if result.rc else "ok" if result.part is None else "part"
                        over = "" if result.part is None else f"  over the {result.part} paths of its --changed"
                        print(f"{check.name:<24}{check.kind:<8}{word:>5}{result.secs:>8.1f}s{over}", flush=True)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    return [done[check] for check in checks]


def with_builders(checks: list[Check]) -> list[Check]:
    """*checks* and the check each runs `after`, in the table's order."""
    named = {c.name for c in checks} | {c.after for c in checks}
    return [c for c in CHECKS if c.name in named]


def asked_kinds(args: argparse.Namespace) -> set[str]:
    selected = (("py", args.py), ("web", args.web), ("release", args.release))
    return {kind for kind, on in selected if on} or {"py", "web"}


def asked_checks(args: argparse.Namespace) -> set[str]:
    return {name for value in args.only for name in value.split(",") if name}


def query(args: argparse.Namespace, sel: Selection) -> list[Check]:
    """The checks this run asks, by name, by platform or by kind; the builders they read, `with_builders` adds."""
    asked = asked_checks(args)
    if asked:
        return [c for c in CHECKS if c.name in asked]
    if args.platform_bound:
        return [c for c in CHECKS if c.platform_bound]
    checks = [c for c in CHECKS if c.kind in asked_kinds(args) and (c.tier == "commit" or not args.staged)]
    if sel.changed is None:
        return checks
    # A changed path a check reads keeps it; a landing check only one under its `Check.changed_paths`.
    return [
        c
        for c in checks
        if any(reads(p, c.inputs()) and (c.tier != "landing" or p.startswith(c.changed_paths)) for p in sel.changed)
    ]
