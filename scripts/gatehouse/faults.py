"""The `faults` check: an `except` in `application/` or `domain/` that answers nothing is a declared row."""

import ast
from collections.abc import Iterator

from processes import REPO, Outcome

from gatehouse.kit import sources
from gatehouse.selection import Selection

# A fault in `application/` and `domain/` is a value: raised, a run's typed record, or a field of the
# row it failed; never a log line. An except that answers nothing (`pass`, `continue`, `break`, a bare
# `return`) and neither raises nor reads its fault is a swallow, declared here with its reason.
_FAULT_LAYERS = ("application", "domain")
_DECLARED_SWALLOWS: dict[str, str] = {
    "application/account_holdings.py::_dataset_of::FileUnreadableError": (
        "a trail line names its campaign's dataset; an unreadable manifest refuses its own reads"
    ),
    "application/datasets/loaders.py::version_of::PotterError": (
        "a campaign or a list names its dataset's version; edits that do not read refuse the dataset's own reads"
    ),
    "application/evidence/read.py::_at::(BadRequestError, NotFoundError, ValueError)": (
        "an address that names nothing answers None, by contract"
    ),
    "application/jobs/launcher/admission.py::_on_other_keys::PotterError": (
        "keys its launch refuses are not offered: the refusal it stood under is served"
    ),
    "application/jobs/launcher/opening.py::deletable_stubs::CycleBusyError": ("a held stub is no deletable one"),
    "application/jobs/reaper.py::_end_orphans::NotFoundError": (
        "a cycle deleted under the sweep has no producer to declare ended; its inner tree is an orphan's"
    ),
    "application/optimizers/rewrite.py::listed::ValueError": (
        "a reply out of form answers None, by contract; the call's record keeps it"
    ),
    "application/scoring/formula/matchers.py::_bbeh_equates::ValueError": (
        "a non-numeric label falls through to the exact match"
    ),
    "application/scoring/formula/matchers.py::_json::json.JSONDecodeError": (
        "a reply or gold that spells no JSON is read as none, by contract: it grades a miss or fits no object gold"
    ),
    "application/scoring/formula/matchers.py::_meetings_met::(KeyError, IndexError, ValueError)": (
        "a schedule's first unreadable step ends the walk it grades"
    ),
    "application/scoring/formula/compiler.py::CompiledExpression.cells::ScoringFormulaError": (
        "a cell its measurand cannot read pairs with nothing"
    ),
    "domain/cycle_paths.py::Subject.parse_address::ValueError": (
        "a step that is no round number parses as the next form"
    ),
    "domain/pipeline_parsing.py::_node_kind::ValueError": (
        "a string no NodeKind names is refused below it, as a non-string is"
    ),
    "application/scoring/formula/compiler.py::_row_binder.bind_rows::BindingAbsentError": (
        "a cell that does not carry an aggregate's argument is no row of it; the binding files its count"
    ),
}


def _quiet(stmt: ast.stmt) -> bool:
    if isinstance(stmt, ast.Return):
        return stmt.value is None or (isinstance(stmt.value, ast.Constant) and stmt.value.value is None)
    return isinstance(stmt, ast.Pass | ast.Continue | ast.Break)


def _swallows(handler: ast.ExceptHandler) -> bool:
    walked = [node for stmt in handler.body for node in ast.walk(stmt)]
    if any(isinstance(node, ast.Raise) for node in walked):
        return False
    if handler.name and any(isinstance(n, ast.Name) and n.id == handler.name for n in walked):
        return False
    return all(_quiet(stmt) for stmt in handler.body)


def _handlers(node: ast.AST, scope: tuple[str, ...] = ()) -> Iterator[tuple[str, ast.ExceptHandler]]:
    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            yield from _handlers(child, (*scope, child.name))
            continue
        if isinstance(child, ast.ExceptHandler):
            yield ".".join(scope) or "<module>", child
        yield from _handlers(child, scope)


def faults(_: Selection) -> Outcome:
    hits: list[str] = []
    swallowed: set[str] = set()
    package = REPO / "promptpotter"
    for layer in _FAULT_LAYERS:
        for path in sources(package / layer, "*.py"):
            rel = path.relative_to(package).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"))
            hits += [
                f"{rel}:{node.lineno} imports logging: a fault is raised, recorded or served"
                for node in ast.walk(tree)
                if (isinstance(node, ast.Import) and any(a.name == "logging" for a in node.names))
                or (isinstance(node, ast.ImportFrom) and node.module == "logging")
            ]
            for scope, handler in _handlers(tree):
                if not _swallows(handler):
                    continue
                caught = ast.unparse(handler.type) if handler.type else "bare"
                key = f"{rel}::{scope}::{caught}"
                swallowed.add(key)
                if key not in _DECLARED_SWALLOWS:
                    hits.append(f"{rel}:{handler.lineno} swallows {caught}: undeclared ({key})")
    hits += [f"{key} is declared but swallows nothing" for key in _DECLARED_SWALLOWS if key not in swallowed]
    return (1, "\n".join(hits)) if hits else (0, "")
