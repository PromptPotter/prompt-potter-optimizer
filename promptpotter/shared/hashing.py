import ast
import functools
import hashlib
import json
from collections.abc import Iterable
from typing import Any

ID_HEX = 16
# 16 hex collides at archive scale (cells = configurations x samples); 64 strains Windows paths.
ADDRESS_HEX = 32


def _import_bindings(stmt: ast.stmt) -> list[tuple[str, str]] | None:
    if isinstance(stmt, ast.If):
        nested = [_import_bindings(s) for s in (*stmt.body, *stmt.orelse)]
        if not nested or any(n is None for n in nested):
            return None
        return [pair for n in nested if n is not None for pair in n]
    if isinstance(stmt, ast.ImportFrom):
        return [(a.asname or a.name, a.name) for a in stmt.names]
    if isinstance(stmt, ast.Import):
        return [
            (a.asname, a.name.rsplit(".", 1)[-1]) if a.asname else (a.name.split(".")[0], a.name) for a in stmt.names
        ]
    return None


def _is_prose(stmt: ast.stmt) -> bool:
    return isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str)


def normalized_tree(tree: ast.AST) -> str:
    """Documenting, reformatting or relocating a name is free; rebinding one moves the digest."""
    bindings: set[tuple[str, str]] = set()
    for node in ast.walk(tree):
        for field in ("body", "orelse", "finalbody"):
            stmts = getattr(node, field, None)
            if isinstance(stmts, list):
                kept = []
                for s in stmts:
                    if (pairs := _import_bindings(s)) is not None:
                        bindings.update(pairs)
                    elif not _is_prose(s):
                        kept.append(s)
                stmts[:] = kept
        body = getattr(node, "body", None)
        if isinstance(body, list) and not body:
            body.append(ast.Pass())
    return f"{sorted(bindings)}\n{ast.unparse(tree)}"


@functools.cache
def normalized_module(text: str) -> str:
    """Memoized on the text, never the module: an edit on disk is never answered by an older read."""
    return normalized_tree(ast.parse(text))


@functools.cache
def normalized_defs(text: str) -> dict[str, str]:
    """Each top-level def, class and assignment of a module's text, by the name it binds, to its
    `normalized_tree`; memoized on the text, as `normalized_module` is."""
    defs: dict[str, str] = {}
    for node in ast.parse(text).body:
        if names := _bound(node):
            defs.update(dict.fromkeys(names, normalized_tree(node)))
    return defs


def _bound(node: ast.stmt) -> list[str]:
    """The names a top-level statement binds as a def, class or assignment, through the branches
    of an `if` / `try` (a platform's own `def`s), whose whole statement is each name's def."""
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [n.id for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    if isinstance(node, ast.If | ast.Try):
        inner = [*node.body, *node.orelse, *(s for h in getattr(node, "handlers", ()) for s in h.body)]
        return [name for stmt in inner for name in _bound(stmt)]
    return []


def stable_hash(value: Any, *, length: int = ID_HEX) -> str:
    blob = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()[:length]


CANONICAL_PIN: dict[str, Any] = {"b": 0.1, "a": {"ü": [1.5, None], "A": "Zürich 東京"}}
assert stable_hash(CANONICAL_PIN, length=ADDRESS_HEX) == "bff2239dc003d203bdf1154c1e7222c6", (
    "every stored key is cut from this canonical form: a change here re-keys the archive"
)


def dataset_hash(dataset: Iterable[Any]) -> str:
    """Over each row as its bank file stores it, IN ORDER: one hash is one bank, every slot included."""
    return stable_hash({"rows": [row.banked() for row in dataset]}, length=ADDRESS_HEX)


def content_hash(dataset: Iterable[Any], pipeline_params: dict[str, Any] | None, *, answer_terms: Iterable[str]) -> str:
    """Each node's rendered ``prompt`` rides its config, so *pipeline_params* covers every prompt."""
    blob_dict: dict[str, Any] = {"dataset": dataset_hash(dataset)}
    if pipeline_params:
        blob_dict["pipeline_params"] = pipeline_params
    if library := sorted(set(answer_terms)):
        blob_dict["answer_terms"] = library
    return stable_hash(blob_dict, length=ADDRESS_HEX)
