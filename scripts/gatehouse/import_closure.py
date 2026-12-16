"""What a check's code reads: each file and the import roots' modules it imports, transitively. The
schedule keys a check on it; no check calls it while it runs."""

import ast
import functools
from collections.abc import Iterator, Sequence

from processes import REPO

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
    """The import roots' files *rel* imports, read once per run: every check's `code` shares them. A
    file that does not parse is read as itself alone: each check reading it runs, and its tool names it."""
    try:
        tree = ast.parse((REPO / rel).read_text(encoding="utf-8"))
    except SyntaxError:
        return ()
    found: list[str] = []
    for node in _statements(tree.body):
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
