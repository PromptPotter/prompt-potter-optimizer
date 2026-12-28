"""The Python tools' checks: ruff, deptry, mypy, pytest."""

import functools
import threading
from collections.abc import Callable, Sequence
from contextlib import ExitStack

from processes import MYPY_CACHE, REPO, Outcome, run, spawned, tree_cache

from gatehouse.import_closure import code
from gatehouse.kit import own_files, py
from gatehouse.selection import Selection

# This module and what it imports: what each check here runs.
CODE = code("scripts/gatehouse/python_tools.py")
# What each file's lint reads beside the file: moved, the whole tree is linted again.
PY_FILES = own_files("", (".py", ".ipynb"), ("pyproject.toml", *CODE))


def ruff(*argv: str) -> Callable[[Selection], Outcome]:
    def check(sel: Selection) -> Outcome:
        # Either way ruff's own discovery and `pyproject.toml`'s excludes are the one file set.
        paths = (".",) if sel.narrowed is None else sel.narrowed
        if not paths:
            return 0, ""
        return run(py("ruff", *argv, "--force-exclude", *paths), REPO)

    return check


def deptry(_: Selection) -> Outcome:
    return run(py("deptry", "."), REPO)


# `tests/journeys/` judges the legs: its check (`journeys`) runs after `offline-run`, on its keys.
JOURNEYS = "tests/journeys"


@functools.cache
def suite_code(*, journeys: bool) -> tuple[str, ...]:
    """What the suite runs, journeys' or the rest's: its modules, the scripts they import bare off
    pytest's `pythonpath`, and this module. Its check's key reads it, and its run compiles it."""
    files = sorted((REPO / "tests").rglob("*.py"))
    tests = (p.relative_to(REPO).as_posix() for p in files if p.is_relative_to(REPO / JOURNEYS) == journeys)
    return code("scripts/gatehouse/python_tools.py", *tests)


# The checks run as threads of one gate process, and two `compileall` runs over one tree race on Windows, where a
# `.pyc` the other is replacing cannot be replaced: one compiles at a time, and the next finds its bytecode current.
_COMPILING = threading.Lock()


def _bytecode(*paths: str) -> Outcome:
    with _COMPILING:
        return run(py("compileall", "-q", *paths), REPO, unmetered=True)


def pytest(*, journeys: bool) -> Callable[[Selection], Outcome]:
    # Bare, pyproject's `testpaths`: the rules and edges tiers.
    tier = (JOURNEYS,) if journeys else ()
    scripts = [rel for rel in suite_code(journeys=journeys) if rel.startswith("scripts/")]

    def check(sel: Selection) -> Outcome:
        if sel.narrowed == ():
            return 0, ""
        # The cap is the suite's, never the compiler's: whatever `__pycache__` a checkout starts with,
        # every module it imports is bytecode before the job meters it. The suite rewrites and collects
        # its own tests once, inside it.
        rc, out = _bytecode("promptpotter", *scripts)
        if rc:
            return rc, out
        asked = (*tier, "--windows") if journeys and sel.windows else tier
        return run(py("pytest", *(asked if sel.narrowed is None else sel.narrowed)), REPO)

    return check


# The tiers `pyproject.toml`'s `testpaths` names: what a bare `pytest` collects.
_TIERS = ("tests/rules/", "tests/edges/")


def moved_tests(changed: Sequence[str]) -> tuple[str, ...] | None:
    """The suite's narrowing: where only the suite's own files moved, the test files that read one
    (a test file itself, every test whose own imports or whose governing `conftest.py`'s hold a
    moved file); any other file moving, production code or a fixture's data, is the whole suite."""
    tests = sorted(p.relative_to(REPO).as_posix() for tier in _TIERS for p in (REPO / tier).rglob("test_*.py"))
    # No test imports a conftest: each one's code reaches every test under its directory.
    conftests = [p.relative_to(REPO).as_posix() for p in (REPO / "tests").rglob("conftest.py")]
    hit: set[str] = set()
    for path in changed:
        if not path.startswith("tests/") or not path.endswith((".py", ".md")):
            return None
        if path.endswith(".md"):  # prose: no test reads it
            continue
        name = path.rpartition("/")[2]
        dirs = tuple(c.removesuffix("conftest.py") for c in conftests if path in code(c))
        under = [t for t in tests if t.startswith(dirs) or path in code(t)]
        if not under and not (path.startswith(_TIERS) and name.startswith("test_")):
            return None  # a helper no test imports by name, or one deleted: its readers cannot be told
        hit.update(under)
    return tuple(sorted(hit))


_PLATFORMS = ("linux", "win32")


def mypy(_sel: Selection) -> Outcome:
    # Its files and search path are `pyproject.toml`'s, so a bare `mypy` checks what this does, into
    # mypy's default cache, which is no verdict's: the gate's cache is this tree's, one per platform,
    # as mypy checks only the `sys.platform` branch it is told and a shared cache would evict per pass.
    # The warm cache is TRUSTED: delete it only on a suspected false green against CI. Side by side, a core each.
    with ExitStack() as passes:
        argvs = (py("mypy", "--platform", p, "--cache-dir", str(tree_cache() / MYPY_CACHE / p)) for p in _PLATFORMS)
        running = [passes.enter_context(spawned(argv, REPO)) for argv in argvs]
        said = [f"as {p}:\n{proc.communicate()[0]}" for p, proc in zip(_PLATFORMS, running, strict=True)]
    red = [text for text, proc in zip(said, running, strict=True) if proc.returncode]
    return bool(red), "\n".join(red)
