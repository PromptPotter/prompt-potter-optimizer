"""What more than one check calls: a tool's argv, the tree walk, a regenerator's verdict, a probe."""

import ast
import functools
import shutil
import sys
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import Literal, get_args

from processes import REPO, Outcome, run

from gatehouse.selection import Selection

WEBAPP = REPO / "webapp"
# The plug point's one out-of-package optimizer.
EXAMPLE_PLUGIN_DIR = "examples/optimizer-plugin"
# CI's Windows jobs (`ci.yml`'s matrix, which the `extras` check holds to it): the suite, and the
# legs with what reads them.
PlatformJob = Literal["suite", "legs"]
PLATFORM_JOBS: tuple[PlatformJob, ...] = get_args(PlatformJob)
# Where a bare import resolves: the scripts, and the suite's own modules (pytest's `pythonpath`).
_IMPORT_ROOTS = ("scripts", "tests")


def code(*files: str) -> tuple[str, ...]:
    """Each file and every module of the import roots it imports, transitively: what a check
    running that code reads, so an edit elsewhere in the gate keeps its green."""
    held: dict[str, None] = {}
    todo = list(files)
    while todo:
        if (rel := todo.pop()) in held:
            continue
        held[rel] = None
        todo += _imported(rel)
    return tuple(held)


@functools.cache
def _imported(rel: str) -> tuple[str, ...]:
    """The import roots' files *rel* imports, read once per run: every check's `code` shares them."""
    found: list[str] = []
    for node in _statements(ast.parse((REPO / rel).read_text(encoding="utf-8")).body):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names = [node.module, *(f"{node.module}.{alias.name}" for alias in node.names)]
        else:
            continue
        found += [hit for name in names for hit in _module_files(name)]
    return tuple(found)


def _statements(nodes: Sequence[ast.AST]) -> Iterator[ast.AST]:
    """Every statement, nested ones included: an import is one, so no expression is walked."""
    for node in nodes:
        yield node
        for field in ("body", "orelse", "finalbody", "handlers", "cases"):
            if isinstance(inner := getattr(node, field, None), list):
                yield from _statements(inner)


@functools.cache
def _rooted() -> frozenset[str]:
    """Every module file under the import roots, listed once: a lookup never probes the disk."""
    return frozenset(p.relative_to(REPO).as_posix() for root in _IMPORT_ROOTS for p in (REPO / root).rglob("*.py"))


def _module_files(name: str) -> list[str]:
    """The file *name* imports from an import root, and each package `__init__.py` above it."""
    parts = name.split(".")
    stems = ("/".join((root, *parts[:depth])) for root in _IMPORT_ROOTS for depth in range(1, len(parts) + 1))
    return [rel for stem in stems for rel in (f"{stem}.py", f"{stem}/__init__.py") if rel in _rooted()]


def own_files(
    root: str, suffixes: tuple[str, ...], config: tuple[str, ...]
) -> Callable[[Sequence[str]], tuple[str, ...] | None]:
    """A per-file linter's narrowing: the changed files it lints that stand on disk, relative to
    *root*, where it runs; only its config or its own code moving is the whole tree."""

    def narrow(changed: Sequence[str]) -> tuple[str, ...] | None:
        if any(path in config for path in changed):
            return None
        mine = (p for p in changed if p.startswith(root) and p.endswith(suffixes))
        return tuple(p[len(root) :] for p in mine if (REPO / p).is_file())

    return narrow


def py(*args: str) -> list[str]:
    return [sys.executable, "-m", *args]


def node(exe: str, *args: str) -> list[str]:
    # Windows ships npm/npx as .cmd shims, which subprocess will not find bare.
    return [shutil.which(exe) or exe, *args]


def rewrote(out: str) -> Outcome:
    # Every regenerator writes through `processes.py::replace_changed` and names each output on a
    # line, `wrote` where it moved and `unchanged` where it did not: a run naming none is unjudged.
    lines = out.splitlines()
    if not any(line.startswith(("wrote ", "unchanged ")) for line in lines):
        return 1, "named no output on a `wrote|unchanged` line, so nothing judged what it wrote."
    stale = [line[len("wrote ") :] for line in lines if line.startswith("wrote ")]
    return (1, f"{', '.join(stale)} stale — regenerated in {REPO}; re-run to confirm.") if stale else (0, "")


def sources(root: Path, *patterns: str) -> list[Path]:
    return sorted(p for pattern in patterns for p in root.rglob(pattern))


def probe(source: str, judge: Callable[[str], Outcome]) -> Callable[[Selection], Outcome]:
    argv = [source] if source.endswith(".py") else ["-c", source]

    def check(_: Selection) -> Outcome:
        rc, out = run([sys.executable, "-X", "utf8", *argv], REPO)
        return (rc, out) if rc else judge(out)

    return check
