"""The package's import walk: which of its files a module imports, read off the source. Stdlib only and importing
nothing of the package but its hashing, so a gate script reads it beside the landing key."""

import ast
from collections.abc import Iterable
from functools import cache
from pathlib import Path

from promptpotter.shared.hashing import normalized_module

_PACKAGE = Path(__file__).resolve().parents[1]


def _tree(path: Path) -> Path:
    """The tree *path* sits in, its files named from there (`promptpotter/x/y.py`): a script walks
    its own checkout, never the one the interpreter imported the package from."""
    return next(p.parent for p in path.resolve().parents if not (p.parent / "__init__.py").exists())


def module_name(rel: str) -> str:
    parts = Path(rel).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


@cache
def package_modules(tree: Path) -> dict[str, str]:
    """Each module of the package in *tree*: its dotted name, to its file."""
    rels = (p.relative_to(tree).as_posix() for p in (tree / _PACKAGE.name).rglob("*.py"))
    return {module_name(rel): rel for rel in rels}


def package_imports(path: Path) -> set[str]:
    """The package modules a file outside the package (a plugin's) imports by name, function
    bodies and `TYPE_CHECKING` included."""
    return _named_in(path) & package_modules(_PACKAGE.parent).keys()


def _named_in(path: Path) -> set[str]:
    return imported_names(path.resolve().relative_to(_tree(path)).as_posix(), path.read_text(encoding="utf-8"))


@cache
def imported_names(rel: str, text: str) -> set[str]:
    """The dotted names the import statements of *text*, the file *rel* of its tree, spell, a relative one read from
    its package."""
    home = Path(rel).parent.parts  # its package, `__init__` or not
    names: set[str] = set()
    # An import is a statement, so no expression is walked; a function body is.
    todo: list[ast.AST] = [ast.parse(text)]
    while todo:
        sub = todo.pop()
        if isinstance(sub, ast.Import):
            names.update(a.name for a in sub.names)
        elif isinstance(sub, ast.ImportFrom):
            base = sub.module or ""
            if sub.level:
                up = home[: len(home) - (sub.level - 1)]
                base = ".".join([*up, base] if base else up)
            names.update((base, *(f"{base}.{a.name}" for a in sub.names)))
        for _, value in ast.iter_fields(sub):
            if isinstance(value, list):
                todo.extend(c for c in value if isinstance(c, ast.stmt | ast.excepthandler | ast.match_case))
    return names


def imported_files(path: Path) -> set[str]:
    """The package's files *path* imports, function bodies and `TYPE_CHECKING` included: a layer a
    type crosses is crossed."""
    modules = package_modules(_tree(path))
    return {modules[n] for n in _named_in(path) if n in modules}


def import_closure(modules: Iterable[str]) -> dict[str, str]:
    """Every package module *modules* reach through imports, to its code less its prose
    (`hashing.py::normalized_module`, read once per text), themselves and each one's
    enclosing packages included (an import runs their `__init__`): the code a call into one can
    run, a function body's import included, so a module named may not be loaded yet."""
    root = _PACKAGE.parent
    files = package_modules(root)
    names = {rel: name for name, rel in files.items()}
    seen: dict[str, str] = {}
    todo = [files[m] for m in modules if m in files]
    while todo:
        if (rel := todo.pop()) in seen:
            continue
        text = (root / rel).read_text(encoding="utf-8")
        name = names[rel]
        parents = (name.rpartition(".")[0],) if "." in name else ()
        imported = {files[n] for n in imported_names(rel, text) if n in files}
        seen[rel] = normalized_module(text)
        todo.extend({*imported, *(files[p] for p in parents)} - seen.keys())
    return {names[rel]: seen[rel] for rel in sorted(seen)}
