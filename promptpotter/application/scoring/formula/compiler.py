"""Restricted ``eval`` alone is bypassable: the AST allowlist is the actual boundary."""

import ast
import functools
import keyword
import math
import operator
import types
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any, NamedTuple, NoReturn, cast, get_args

from promptpotter.application.scoring.formula.functions import (
    FIELD_SCOPE_ROWS,
    FieldArgs,
    FieldPair,
    MemberReads,
    Range,
    bounded,
    either,
    monotone,
    numeric,
    two_valued,
)
from promptpotter.application.scoring.formula.matchers import FUNCTIONS, backend_rank, contracts, one_reading
from promptpotter.application.scoring.judges.registry import judge_bindings, judge_instrument
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.archive_row import Grading
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cell_bindings import CELL_BINDINGS, CellBinding, bound, one_table
from promptpotter.domain.evaluator import (
    ROW_SELECTIONS,
    BoundValue,
    Evaluator,
    PartReading,
    PartText,
    closure_id,
    closure_said,
    evaluator_id,
)
from promptpotter.domain.fitness_fold import ROW_HEALTH, cell_channels_of, cell_record, filed_record, rows_folded
from promptpotter.domain.pipeline_schema import NodeRole, PipelineNode
from promptpotter.domain.scoring import (
    PIPELINE_KEYS,
    ROWS_FOLD_ROWS,
    TURN_SCALAR_KEYS,
    BindingAbsentError,
    CellSheet,
    EvaluatorFacts,
    Grade,
    GradedParts,
    MeasuredCell,
    PartFacts,
    PartValue,
    RoleWord,
    RowsFold,
    RowsFoldRow,
    ScoringFormulaError,
    carried_form,
)
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.statistics import TWO_VALUES

# The eval's own helpers beside the rows; no formula writes one (the compiler's rewrite does).
_NUMERIC, _BOUNDED, _KEYED = "__numeric__", "__bounded__", "__keyed__"
# The keyword naming the selection an aggregate reads (B8), and the one naming the reference a pair row reads (E3).
_ROWS, _OVER = "rows", "over"
_SELECTING = (_ROWS, _OVER)
# A selection's rows as its reader hands them: one arm's sheet, or one sheet per arm where it spans several
# (`initial`), each read as its own (a cell key names a sample, never an arm).
type Selected = CellSheet | tuple[CellSheet, ...]
_PAIR_ROWS = frozenset(name for name, row in FUNCTIONS.table.items() if row.pair)
# The rows reading a field's members at once (`over=<field>`), each against the adopted pick (`read_field`).
_FIELD_ROWS = frozenset(row.name for row in FIELD_SCOPE_ROWS)
# Every name the eval binds beneath the namespace: a binding named like one is never read.
EVAL_BUILTIN_NAMES: frozenset[str] = frozenset(FUNCTIONS.table) | {_NUMERIC, _BOUNDED, _KEYED}
assert not (EVAL_BUILTIN_NAMES & CELL_BINDINGS.keys()), "a cell binding is named like a function every formula calls"
# What the record binds off the cell itself (`cell_record`).
_CELL_NAMES = frozenset(name for name, row in CELL_BINDINGS.items() if row.source == "cell")
_PIPELINE_NAMES = frozenset(name for name, row in CELL_BINDINGS.items() if row.source == "pipeline")
_STATED = {name: row.contract for name, row in FUNCTIONS.table.items() if row.contract is not None}
# The contract rows reading a span off a reply, and those placing the truth in a ranking of their own.
_SPAN_ROWS = frozenset(name for name, c in _STATED.items() if c.answer is not None)
_RANKING_ROWS = frozenset(name for name, c in _STATED.items() if c.ranking is not None)


# No Attribute (kills ``().__class__...``), dict, lambda, walrus, subscript, starred or f-string; one generator.
_ALLOWED_AST_NODES: frozenset[type[ast.AST]] = frozenset(
    {
        ast.Expression,
        ast.BinOp,
        ast.UnaryOp,
        ast.BoolOp,
        ast.Compare,
        ast.Name,
        ast.Load,
        ast.Constant,
        ast.Call,
        ast.IfExp,
        ast.keyword,
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div,
        ast.FloorDiv,
        ast.Mod,
        ast.Pow,
        ast.UAdd,
        ast.USub,
        ast.Not,
        ast.And,
        ast.Or,
        ast.Eq,
        ast.NotEq,
        ast.Lt,
        ast.LtE,
        ast.Gt,
        ast.GtE,
        ast.List,
        ast.GeneratorExp,
        ast.comprehension,
        ast.Store,
    }
)


def _arguments(tree: ast.AST) -> set[int]:
    """Each direct argument of a call, and each element of a list that is one: where a string may sit."""
    direct = [
        arg
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        for arg in (*node.args, *(k.value for k in node.keywords))
    ]
    return {id(arg) for arg in direct} | {id(e) for arg in direct if isinstance(arg, ast.List) for e in arg.elts}


def _series_runs(tree: ast.AST) -> set[int]:
    """Where a generator may sit: the sole argument of each call of a row that folds a run (`Function.series`), and
    a part's whole text (B14)."""
    whole = {id(tree.body)} if isinstance(tree, ast.Expression) else set()
    return whole | {
        id(node.args[0])
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1
        if (row := FUNCTIONS.table.get(node.func.id)) is not None and row.series
    }


def _refuse_generator(node: ast.GeneratorExp, runs: set[int], *, source: str) -> None:
    loop = node.generators[0]
    if id(node) not in runs:
        folds = sorted(name for name, row in FUNCTIONS.table.items() if row.series)
        _refused(f"the generator in {source} is neither its whole text nor the sole argument of {folds}")
    if len(node.generators) > 1 or loop.ifs or loop.is_async:
        _refused(f"the generator in {source} takes one plain `for`")
    if not isinstance(loop.target, ast.Name) or loop.target.id in EVAL_BUILTIN_NAMES | _CELL_NAMES:
        _refused(f"the generator in {source} loops over {ast.unparse(loop.target)!r}, a name already bound")


def _refused(said: str) -> NoReturn:
    raise ScoringFormulaError(f"Scoring formula rejected — {said}.")


def validate_ast(tree: ast.AST, *, source: str) -> None:
    runs = _series_runs(tree)
    # A list of constants argues a function, or is the run a generator loops over.
    runs_of = [loop.iter for loop in ast.walk(tree) if isinstance(loop, ast.comprehension)]
    looped = {id(run) for run in runs_of} | {id(e) for run in runs_of if isinstance(run, ast.List) for e in run.elts}
    arguments = _arguments(tree) | looped
    if sum(isinstance(node, ast.GeneratorExp) for node in ast.walk(tree)) > 1:
        _refused(f"{source} holds more than one generator")
    for node in ast.walk(tree):
        kind = type(node)
        if isinstance(node, ast.Constant) and not (
            node.value is None
            or isinstance(node.value, int | float)
            or (isinstance(node.value, str) and id(node) in arguments)
        ):
            _refused(f"the constant {node.value!r} in {source}; a string only argues a function")
        if kind not in _ALLOWED_AST_NODES:
            _refused(f"disallowed syntax {kind.__name__!r} in {source}; arithmetic and functions only")
        if isinstance(node, ast.List) and (
            id(node) not in arguments or not all(isinstance(e, ast.Constant) for e in node.elts)
        ):
            _refused(
                f"the list {ast.unparse(node)!r} in {source}; a list of constants only argues a function or is a "
                "generator's run"
            )
        if isinstance(node, ast.GeneratorExp):
            _refuse_generator(node, runs, source=source)
        if isinstance(node, ast.keyword) and node.arg is None:
            _refused(f"`**{ast.unparse(node.value)}` in {source}; a keyword is named")
        if isinstance(node, ast.keyword) and node.arg in _SELECTING:
            _refuse_selection(node, source)
        if isinstance(node, ast.Name) and node.id in (_NUMERIC, _BOUNDED, _KEYED):
            _refused(f"{node.id!r} in {source} is the evaluator's own")
        # Refused here: at eval a mistyped function reads as a term the record lacks.
        if isinstance(node, ast.Call) and (not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS.table):
            _refused(f"{ast.unparse(node.func)!r} in {source} is none of {sorted(FUNCTIONS.table)}")
        if isinstance(node, ast.Call):
            _refuse_pairing(node, source)


def _refuse_selection(node: ast.keyword, source: str) -> None:
    """`rows=` names a selection whose cells an aggregate folds, `over=` the reference a pair row reads."""
    named = sorted(name for name, row in ROW_SELECTIONS.items() if row.keyword == node.arg)
    if not isinstance(node.value, ast.Name) or node.value.id not in named:
        _refused(f"`{node.arg}={ast.unparse(node.value)}` in {source}; `{node.arg}=` names one of {named}")


def _refuse_pairing(node: ast.Call, source: str) -> None:
    """A pair row reads one argument against one `over=` reference, a field row one argument over one `over=` field,
    and no other row takes `over=`."""
    over = [k for k in node.keywords if k.arg == _OVER]
    name = ast.unparse(node.func)
    scope = "pair" if name in _PAIR_ROWS else "field" if name in _FIELD_ROWS else None
    against = "one reference" if scope == "pair" else "one field"
    if scope is not None and (len(over) != 1 or len(node.args) != 1 or len(node.keywords) != 1):
        _refused(f"{ast.unparse(node)!r} in {source}: it reads one argument against {against}, `over=<selection>`")
    if over and scope is None:
        _refused(f"{ast.unparse(node)!r} in {source}: only {sorted(_PAIR_ROWS | _FIELD_ROWS)} read `over=`")
    held = over[0].value if over else None
    if isinstance(held, ast.Name) and (row := ROW_SELECTIONS.get(held.id)) is not None and row.scope != scope:
        named = sorted(n for n, r in ROW_SELECTIONS.items() if r.scope == scope)
        _refused(
            f"{ast.unparse(node)!r} in {source}: a {scope} row reads one of {named}, and {held.id!r} is a {row.scope}"
        )


def _through(operand: ast.expr, helper: str = _NUMERIC) -> ast.expr:
    """*operand* handed through one of the eval's helpers."""
    call = ast.Call(func=ast.Name(id=helper, ctx=ast.Load()), args=[operand], keywords=[])
    return ast.copy_location(call, operand)


class _NumericOperands(ast.NodeTransformer):
    def visit_BinOp(self, node: ast.BinOp) -> ast.BinOp:
        self.generic_visit(node)
        node.left, node.right = _through(node.left), _through(node.right)
        return node

    def visit_UnaryOp(self, node: ast.UnaryOp) -> ast.UnaryOp:
        self.generic_visit(node)
        if not isinstance(node.op, ast.Not):
            node.operand = _through(node.operand)
        return node

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> ast.GeneratorExp:
        self.generic_visit(node)
        node.generators[0].iter = _through(node.generators[0].iter, _BOUNDED)
        return node


def _terms(tree: ast.AST) -> tuple[frozenset[str], frozenset[str]]:
    """The names a formula reads off the record, and the rows it calls: a generator's loop name, read inside its
    body, is neither, and neither is the selection `rows=` or `over=` names."""
    loops = [(ast.unparse(g.generators[0].target), g.elt) for g in ast.walk(tree) if isinstance(g, ast.GeneratorExp)]
    looped = {id(n) for target, body in loops for n in ast.walk(body) if isinstance(n, ast.Name) and n.id == target}
    selections = {id(k.value) for k in ast.walk(tree) if isinstance(k, ast.keyword) and k.arg in _SELECTING}
    callees = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    read = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and id(n) not in looped | selections
    ]
    return frozenset(n.id for n in read if id(n) not in callees), frozenset(n.id for n in read if id(n) in callees)


def _aggregates(tree: ast.AST) -> dict[str, dict[str, ast.Call]]:
    """By the selection it names (`rows=<name>` or `over=<name>`), each call over it by its text: a closed one's value
    its close files, an open one's its reader hands."""
    out: dict[str, dict[str, ast.Call]] = {}
    for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
        for k in call.keywords:
            if k.arg in _SELECTING and isinstance(k.value, ast.Name):
                out.setdefault(k.value.id, {})[ast.unparse(call)] = call
    return out


def _terms_read(tree: ast.AST) -> dict[str, ast.Call]:
    """Each term a read over rows folds (`CompiledExpression.read`), outermost first, by its text: a pair row, and a
    series row handed one argument that is no run of the cell's own (a generator or a list), over its reader's rows
    or the selection `rows=` names; and, inside a pair row's argument, each aggregate over a named selection, one
    value under every cell the pair reads (a divisor), so a reading files it."""
    out: dict[str, ast.Call] = {}

    def visit(node: ast.AST) -> None:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1:
            row = FUNCTIONS.table.get(node.func.id)
            paired = row is not None and (row.pair or row.name in _FIELD_ROWS)
            if row is not None and (
                paired or (row.series and not isinstance(node.args[0], ast.GeneratorExp | ast.List))
            ):
                out[ast.unparse(node)] = node
                if paired:
                    inner = (n for n in ast.walk(node.args[0]) if isinstance(n, ast.Call))
                    out.update({ast.unparse(n): n for n in inner if any(k.arg == _ROWS for k in n.keywords)})
                return
        for child in ast.iter_child_nodes(node):
            visit(child)

    visit(tree)
    return out


class _Bound(ast.NodeTransformer):
    """Each term *values* holds replaced by its value: an aggregate over a closed selection by its filed (or live)
    value, a term of a read by the value its rows gave."""

    def __init__(self, values: Mapping[str, float]) -> None:
        self.values = values

    def visit_Call(self, node: ast.Call) -> ast.expr:
        if (value := self.values.get(ast.unparse(node))) is not None:
            return ast.copy_location(ast.Constant(value), node)
        self.generic_visit(node)
        return node


def _keyed(items: Iterable[object]) -> dict[str, object]:
    """A map-valued part's value: each loop key with its number."""
    return {str(k): v for k, v in cast("Iterable[tuple[object, object]]", bounded(items))}


_HELPERS: dict[str, Any] = {_NUMERIC: numeric, _BOUNDED: bounded, _KEYED: _keyed}


class CompiledExpression(NamedTuple):
    """One formula, parsed and compiled once (`compile_expression`): what it reads off a record, and its value on one."""

    source: str
    text: str
    tree: ast.Expression
    code: types.CodeType
    # The names it reads off the record, and the rows it calls.
    names: frozenset[str]
    calls: frozenset[str]
    # By the selection each names, its calls over it by text (`_aggregates`).
    aggregates: Mapping[str, Mapping[str, ast.Call]]

    @property
    def mapped(self) -> bool:
        """Its text is one parenthesized generator, so its value is a number per key (B14)."""
        return isinstance(self.tree.body, ast.GeneratorExp)

    @property
    def closed(self) -> dict[str, ast.Call]:
        """Each aggregate over a closed selection by its text: the ones its close files (`Evaluator.pending`)."""
        return {
            text: call
            for name, calls in self.aggregates.items()
            if ROW_SELECTIONS[name].closed
            for text, call in calls.items()
        }

    @property
    def at_admission(self) -> bool:
        """Whether a row it calls reads at its reader's admission (`Function.at_admission`)."""
        return any(FUNCTIONS.get(name).at_admission for name in self.calls)

    def bound(self, values: Mapping[str, float]) -> CompiledExpression:
        """Itself with each aggregate *values* holds read as its value."""
        return self._replace(code=_code(self.text, self.source, values)) if self.closed else self

    def reads_rows(self, rows: CellSheet) -> bool:
        """Whether it gives one number over *rows* (`read`) rather than one per cell (`cells`): a term a read folds
        (`_terms_read`), or a part of *rows*' evaluator it names that folds over rows."""
        folds = {name for name, facts in rows.evaluator.parts.items() if facts.rows_fold is not None}
        return bool(_terms_read(self.tree)) or bool(self.names & folds)

    def read(self, rows: CellSheet, **selections: Selected) -> PartReading:
        """Its one number over its reader's *rows* (a rows or pair scope text), each selection it names handed by name:
        every term (`_terms_read`) folded over the cells holding its argument, each rows-scope part it names folded as
        `arm_fold` folds it, the rest read as written. Absent (``value=None``) where any term it needs is; a selection
        not handed is absent."""
        if self.mapped:
            self._refuse("reads a number per key, where one number is asked for")
        if self.calls & _FIELD_ROWS:
            self._refuse("reads a field at once, which `read_field` reads")
        calls = _terms_read(self.tree)
        terms = {text: held for text, call in calls.items() if (held := _folded(call, rows, selections)) is not None}
        return self._reading(rows, calls, terms)

    def read_field[K: str](
        self,
        rows: Mapping[K, CellSheet],
        selections: Mapping[str, Selected],
        *,
        admission: float | None = None,
        turned: bool = False,
        counted: int | None = None,
        earlier: Mapping[K, Sequence[tuple[CellSheet, CellSheet]]] = types.MappingProxyType({}),
    ) -> dict[K, PartReading]:
        """Its number for each member of a field (*rows*, by arm), read once for the whole field: each field row over
        every member against `adopted` (*selections*), at the reader's *admission*, adjusting by *counted* members
        where the reader hands fewer than it counts; each pair row over the member against `adopted`. *turned* swaps
        each member's two sides (the adopted's cells read as the member's). A pair-scope text reads each member.
        *earlier* is a member's rows beside the adopted's in rounds before, which a confidence row alone counts."""
        if self.mapped:
            self._refuse("reads a number per key, where one number is asked for")
        if isinstance(adopted := selections.get("adopted"), tuple):
            self._refuse("reads `adopted` as one arm's rows, and its reader handed several")
        sides: dict[K, tuple[CellSheet | None, CellSheet | None]] = {
            key: (adopted, sheet) if turned else (sheet, adopted) for key, sheet in rows.items()
        }
        if turned:
            earlier = {key: [(over, own) for own, over in held] for key, held in earlier.items()}
        calls = _terms_read(self.tree)
        fields = {
            text: _field_folded(call, sides, selections, admission, counted, earlier)
            for text, call in calls.items()
            if ast.unparse(call.func) in _FIELD_ROWS
        }
        out: dict[K, PartReading] = {}
        for key, (own, reference) in sides.items():
            if own is None:
                out[key] = PartReading(value=None, terms={})
                continue
            held = {**selections, "adopted": reference} if reference is not None else dict(selections)
            terms = {
                text: value
                for text, call in calls.items()
                if (value := fields[text][key] if text in fields else _folded(call, own, held)) is not None
            }
            out[key] = self._reading(own, calls, terms)
        return out

    def _reading(self, rows: CellSheet, calls: Mapping[str, ast.Call], terms: Mapping[str, BoundValue]) -> PartReading:
        """The text over *rows* with each term of *calls* at its value in *terms*: absent where any is."""
        if len(terms) < len(calls):
            return PartReading(value=None, terms=dict(terms))
        records = [filed_record(cell, ()) for cell in rows.cells]
        folds = {name: facts.rows_fold for name, facts in rows.evaluator.parts.items() if facts.rows_fold is not None}
        record = {
            name: fold[0]
            for name in self.names & folds.keys()
            if (fold := rows_folded(folds[name], records)) is not None
        }
        read = self._replace(code=_code(self.text, self.source, {text: held.value for text, held in terms.items()}))
        try:
            value: float | None = read.number(record, "its rows")
        except ScoringFormulaError:
            value = None
        return PartReading(value=value, terms=dict(terms))

    def evaluate(self, record: Mapping[str, Any], subject: str) -> PartValue:
        """Its value on one *record*: a name the record lacks raises `BindingAbsentError`, any other raise is loud."""
        try:
            # One globals dict, its rows read at each call, so a swapped row is the one called.
            rows = {name: row.call for name, row in FUNCTIONS.table.items()}
            raw = eval(self.code, {**record, "__builtins__": rows | _HELPERS})
        except BindingAbsentError:
            raise
        except NameError as exc:
            said = f"names a term {subject} does not carry: {exc}. {subject} carries {sorted(record)}"
            raise BindingAbsentError(f"The {self.source} {said}.", details=self._said) from exc
        except Exception as exc:
            said = f"raised on {subject}: {type(exc).__name__}: {exc}"
            raise ScoringFormulaError(f"The {self.source} {said}.", details=self._said) from exc
        if self.mapped:
            return {key: self._number(value, subject) for key, value in cast("dict[str, object]", raw).items()}
        return self._number(raw, subject)

    def number(self, record: Mapping[str, Any], subject: str) -> float:
        """`evaluate` where one number is asked for: a map-valued text is refused."""
        if isinstance(value := self.evaluate(record, subject), dict):
            self._refuse("reads a number per key, where one number is asked for")
        return value

    def cells(self, rows: CellSheet, **selections: Selected) -> dict[str, float]:
        """Its number on each standing cell of *rows*, read off the cell's names as filed (`filed_record`): a part's
        filed value, never its text re-read. No chain is bound. Each aggregate over a selection (`rows=`) is folded
        over the sheet handed by its name. A cell lacking a name it reads, or on which it raises, is absent, never 0,
        and every cell is where an aggregate it needs is: a text answering a map is refused before any cell, so a
        raise on one is its data's."""
        if self.mapped:
            self._refuse("reads a number per key, where one number per cell is asked for")
        calls = {
            text: call
            for name, calls in self.aggregates.items()
            if ROW_SELECTIONS[name].scope == "rows"
            for text, call in calls.items()
        }
        terms = {text: held for text, call in calls.items() if (held := _folded(call, rows, selections)) is not None}
        if len(terms) < len(calls):
            return {}
        read = (
            self._replace(code=_code(self.text, self.source, {t: v.value for t, v in terms.items()})) if terms else self
        )
        out: dict[str, float] = {}
        for key, cell in rows.by_key().items():
            # A text of parts alone reads the grade; the record is built only for a binding.
            record = cell.grade.parts if self.names <= cell.grade.parts.keys() else filed_record(cell, ())
            try:
                out[key] = read.number(record, f"sample {key}")
            except ScoringFormulaError:
                continue
        return out

    def _number(self, raw: object, subject: str) -> float:
        try:
            value = float(cast("float", raw))
        except (TypeError, ValueError) as exc:
            self._refuse(f"returned non-numeric {raw!r} on {subject}: it must evaluate to a number", exc)
        if not math.isfinite(value):
            self._refuse(
                f"evaluated to {value!r} on {subject}: a non-finite result is missing data (a division by zero, or a "
                "term that was never measured), not a perfect one"
            )
        return value

    @property
    def _said(self) -> dict[str, str]:
        return {"formula": self.text, "source": self.source}

    def _refuse(self, said: str, exc: Exception | None = None) -> NoReturn:
        raise ScoringFormulaError(f"The {self.source} {said}.", details=self._said) from exc


def _folded(call: ast.Call, rows: CellSheet, selections: Mapping[str, Selected]) -> BoundValue | None:
    """One term over the rows it reads: a pair row over the arm's *rows* and its reference's, on the cells both hold,
    in the arm's order; a series row over its argument on the cells of the selection it names (each of its sheets),
    else of *rows*. ``None`` is absent, never 0: its selection not handed, or fewer cells holding its argument than
    the row reads (`Function.least`)."""
    row, text = FUNCTIONS.get(ast.unparse(call.func)), ast.unparse(call)
    named = {k.arg: cast("ast.Name", k.value).id for k in call.keywords if k.arg in _SELECTING}
    argument = compile_expression(ast.unparse(call.args[0]), source=f"argument of {text!r}")
    if row.pair:
        if not isinstance(reference := selections.get(named[_OVER]), CellSheet):
            return None
        arm, ref = argument.cells(rows, **selections), argument.cells(reference, **selections)
        if len(shared := [key for key in arm if key in ref]) < row.least:
            return None
        return BoundValue(value=float(row.call([arm[k] for k in shared], [ref[k] for k in shared])), n=len(shared))
    over = rows if _ROWS not in named else selections.get(named[_ROWS])
    held = over if isinstance(over, tuple) else () if over is None else (over,)
    if not (read := [value for sheet in held for value in argument.cells(sheet, **selections).values()]):
        return None
    return BoundValue(value=float(row.call(read)), n=len(read))


def _field_folded[K: str](
    call: ast.Call,
    sides: Mapping[K, tuple[CellSheet | None, CellSheet | None]],
    selections: Mapping[str, Selected],
    admission: float | None,
    counted: int | None,
    earlier: Mapping[K, Sequence[tuple[CellSheet, CellSheet]]],
) -> dict[K, BoundValue | None]:
    """One field row over every member at once: its argument on each member's cells and its reference's, by key,
    read on the argument's derived bounds. ``None`` is absent, never 0: a member the row reads nothing of."""
    row, text = FUNCTIONS.get(ast.unparse(call.func)), ast.unparse(call)
    argument = compile_expression(ast.unparse(call.args[0]), source=f"argument of {text!r}")

    def valued(side: CellSheet | None) -> Mapping[str, float]:
        return {} if side is None else argument.cells(side, **selections)

    values: dict[str, FieldPair] = {key: (valued(own), valued(over)) for key, (own, over) in sides.items()}
    blocks: dict[str, list[FieldPair]] = {
        key: [(valued(own), valued(over)) for own, over in held] for key, held in earlier.items()
    }
    sheet = next((own for own, _ in sides.values() if own is not None), None)
    facts = {} if sheet is None else sheet.evaluator.parts
    span = _range(
        argument.tree.body,
        {
            n: Range(f.value_set, -math.inf if f.lo is None else f.lo, math.inf if f.hi is None else f.hi)
            for n, f in facts.items()
        },
    )
    handed = len({cell.key for own, _ in sides.values() if own is not None for cell in own})
    read = cast("MemberReads", row.call(FieldArgs(values, blocks, handed, admission, counted, span.lo, span.hi)))
    return {key: None if (held := read[key]) is None else BoundValue(value=held[0], n=held[1]) for key in sides}


def _code(text: str, source: str, values: Mapping[str, float]) -> types.CodeType:
    tree = _Bound(values).visit(ast.parse(text, mode="eval"))
    if isinstance(loop := tree.body, ast.GeneratorExp):
        key = ast.Name(id=cast("ast.Name", loop.generators[0].target).id, ctx=ast.Load())
        loop.elt = ast.Tuple(elts=[key, loop.elt], ctx=ast.Load())
        tree.body = ast.Call(func=ast.Name(id=_KEYED, ctx=ast.Load()), args=[loop], keywords=[])
    return compile(ast.fix_missing_locations(_NumericOperands().visit(tree)), f"<{source}>", "eval")


# Pure over its two strings, and every read of a campaign's bench or rows compiles its formulas.
@functools.lru_cache(maxsize=512)
def compile_expression(text: str, *, source: str) -> CompiledExpression:
    """THE parse of a formula: a part's, a measurand's, a metric's. A refusal names it by its *source*; its details
    carry the text."""
    said = {"formula": text, "source": source}
    try:
        tree = ast.parse(text, f"<{source}>", "eval")
        validate_ast(tree, source=source)
        return CompiledExpression(source, text, tree, _code(text, source, {}), *_terms(tree), _aggregates(tree))
    except (SyntaxError, ValueError) as exc:  # ValueError: a null byte
        raise ScoringFormulaError(
            f"Scoring formula rejected — the {source} does not parse: {exc}.", details=said
        ) from exc
    except (RecursionError, MemoryError) as exc:
        nests = f"Scoring formula rejected — the {source} nests past what this server parses."
        raise ScoringFormulaError(nests, details=said) from exc


_OPERATORS: dict[type, Callable[..., Range]] = {
    ast.Add: monotone(float.__add__),
    ast.Sub: monotone(float.__sub__),
    ast.Mult: monotone(float.__mul__),
}
_COMPARES: dict[type, Callable[[float, float], bool]] = {
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
}


def _compared(node: ast.Compare, ranges: Mapping[str, Range]) -> Range:
    """B3a: a comparison is its one value where its sides' bounds settle it, else either of 0 and 1."""
    if len(node.ops) != 1 or (test := _COMPARES.get(type(node.ops[0]))) is None:
        return two_valued()
    left, right = _range(node.left, ranges), _range(node.comparators[0], ranges)
    # Only an order test is monotone in its sides' bounds.
    if (left.settled is None or right.settled is None) and isinstance(node.ops[0], ast.Eq | ast.NotEq):
        return two_valued()
    return Range.of(frozenset(float(test(a, b)) for a in (left.lo, left.hi) for b in (right.lo, right.hi)))


def _range(node: ast.expr, ranges: Mapping[str, Range]) -> Range:
    """What *node* answers off what its names answer (*ranges*): arithmetic here, every call its row's `answers`."""
    if isinstance(node, ast.Constant):
        return Range.of(frozenset({float(node.value)})) if isinstance(node.value, int | float) else Range()
    if isinstance(node, ast.Name):
        return ranges.get(node.id, Range())
    if isinstance(node, ast.GeneratorExp):
        return _range(node.elt, ranges)
    if isinstance(node, ast.List):
        return either(*(_range(e, ranges) for e in node.elts))
    if isinstance(node, ast.Compare):
        return _compared(node, ranges)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return two_valued()
    if isinstance(node, ast.UnaryOp):
        return monotone(float.__neg__ if isinstance(node.op, ast.USub) else float)(_range(node.operand, ranges))
    if isinstance(node, ast.BinOp) and (op := _OPERATORS.get(type(node.op))) is not None:
        return op(_range(node.left, ranges), _range(node.right, ranges))
    if isinstance(node, ast.IfExp):
        if (test := _range(node.test, ranges)).settled is not None:
            return _range(node.body if test.settled else node.orelse, ranges)
        return either(_range(node.body, ranges), _range(node.orelse, ranges))
    if isinstance(node, ast.BoolOp):
        return either(*(_range(b, ranges) for b in node.values))
    if isinstance(node, ast.Call) and node.args:
        return FUNCTIONS.get(ast.unparse(node.func)).answers(*(_range(a, ranges) for a in node.args))
    return Range()


def campaign_bindings(
    connector: Connector,
    observation_keys: Iterable[str],
    judged: Iterable[CellBinding],
    two_valued_observations: frozenset[str],
) -> dict[str, CellBinding]:
    """Every name a campaign's cells bind: the core's rows, its connector's, its pipeline's observations, its judges'.
    Refuses (``ValueError``) a name declared twice and one a suffix row or a function holds. An observation named
    like a `pipeline` row lands on that `PipelineData` field (`_observations`): that row binds it."""
    observed = tuple(
        CellBinding(
            name=key,
            source="observation",
            description="An observation the pipeline's schema maps.",
            value_set=TWO_VALUES if key in two_valued_observations else None,
        )
        for key in observation_keys
        if key not in _PIPELINE_NAMES
    )
    own = (*connector.cell_bindings, *observed, *judged)
    suffixed = [row for row in CELL_BINDINGS.values() if row.suffix]
    refused = [
        f"{row.name!r} ({row.source}) is a function a formula calls" for row in own if row.name in EVAL_BUILTIN_NAMES
    ]
    refused += [
        f"{row.name!r} ({row.source}) is a {held.source} binding" for row in own if (held := bound(suffixed, row.name))
    ]
    if refused:
        raise ValueError(f"connector {connector.name!r}: {'; '.join(refused)}.")
    return one_table((*CELL_BINDINGS.values(), *own))


# Maximal: a thinner probe would under-report and let a real collision through.
_PROBE_NODES = tuple(
    PipelineNode(name=role.value, role=role, tunes_llm=False) for role in (NodeRole.CACHE, NodeRole.RANKER)
)
_INTRINSIC_PROBE = MeasuredCell.from_wire(
    {"sample_key": "_", "ground_truth": "_", "pipeline_data": {"step_tokens": {"_": {}}}}
)
_RECORD_PROBE = (
    set(cell_record(_INTRINSIC_PROBE, (None, 0), _PROBE_NODES))
    - set(ROW_HEALTH)
    - set(cell_channels_of(_INTRINSIC_PROBE))
)
assert _RECORD_PROBE - set(_INTRINSIC_PROBE.pipeline.terms()) == _CELL_NAMES, (
    "the `cell` rows drifted from what cell_record binds: a `pipeline_data` key colliding is dropped silently"
)
# `error` is the cell's message; the backend's `PipelineData.error` reaches no formula.
assert _PIPELINE_NAMES == PIPELINE_KEYS - _CELL_NAMES, "the `pipeline` rows drifted from `PipelineData`'s keys"
assert {n for n, row in CELL_BINDINGS.items() if row.source == "turn" and not row.suffix} == TURN_SCALAR_KEYS, (
    "the `turn` rows drifted from the projected turn scalars"
)

# The two bindings a ranking binds, in the order a ranking states them (B13).
_RANK_NAMES = tuple(name for name, row in CELL_BINDINGS.items() if row.tells == "rank")
_OF_LABEL = frozenset(name for name, row in CELL_BINDINGS.items() if row.tells in ("label", "rank"))


def _tells(node: ast.expr) -> str | None:
    row = CELL_BINDINGS.get(node.id) if isinstance(node, ast.Name) else None
    return None if row is None else row.tells


def _refuse_label_formula(part: CompiledExpression, names: frozenset[str]) -> None:
    """``label_match`` scores an empty prediction against the empty label as a PERFECT 1.0."""
    if not (of_label := sorted(names & _OF_LABEL)):
        return
    said = f"the {part.source} {part.text!r} reads {of_label}, but these cells carry no label"
    fix = "score an observation the connector declares, clamped as `clamp(<key>)`"
    details = {"formula": part.text, "source": part.source}
    raise OperatorInputError(f"{said}; {fix}.", code="pipeline_config_invalid", details=details)


def _order(parts: Mapping[str, CompiledExpression]) -> list[str]:
    """Each part after every part its text reads; a part reading itself, through any chain, is refused."""
    done: dict[str, None] = {}
    walking: list[str] = []

    def visit(name: str) -> None:
        if name in done:
            return
        if name in walking:
            _refused(f"the evaluator's parts read each other in a ring: {' -> '.join([*walking, name])}")
        walking.append(name)
        for read in sorted(parts[name].names & parts.keys()):
            visit(read)
        walking.pop()
        done[name] = None

    for name in parts:
        visit(name)
    return list(done)


def _closure(name: str, parts: Mapping[str, CompiledExpression]) -> list[str]:
    """*name* and every part its text reads, through any chain, in the evaluator's order."""
    held: dict[str, None] = {}
    todo = [name]
    while todo:
        if (part := todo.pop()) not in held:
            held[part] = None
            todo += sorted(parts[part].names & parts.keys())
    return [p for p in _order(parts) if p in held]


def _holds(node: ast.expr, parts: Mapping[str, CompiledExpression], bindings: Mapping[str, CellBinding]) -> str:
    """Whether *node* is one ``number`` a cell, or its ``text`` or ``many`` values."""
    if isinstance(node, ast.Name) and node.id in parts:
        return "many" if parts[node.id].mapped else "number"
    if isinstance(node, ast.Name):
        return "number" if (row := bound(bindings.values(), node.id)) is None else row.kind
    if isinstance(node, ast.Call) and FUNCTIONS.get(ast.unparse(node.func)).many:
        return "many"
    return "many" if isinstance(node, ast.GeneratorExp | ast.List) else "number"


def _rows_scoped(
    part: CompiledExpression,
    parts: Mapping[str, CompiledExpression],
    bindings: Mapping[str, CellBinding],
    scoped: Mapping[str, bool],
) -> bool:
    """B4: a part folding one number per cell over its reader's rows (a series row handed one, over no closed
    selection) is rows scope, and so is a part reading one."""
    return any(scoped.get(read, False) for read in part.names) or any(
        isinstance(node, ast.Call)
        and FUNCTIONS.get(ast.unparse(node.func)).series
        and not node.keywords
        and len(node.args) == 1
        and _holds(node.args[0], parts, bindings) == "number"
        for node in ast.walk(part.tree)
    )


def _inlined(part: str, parts: Mapping[str, CompiledExpression]) -> ast.expr:
    """*part*'s body with every scalar part it reads replaced by that part's own body, through any chain."""

    class _Inline(ast.NodeTransformer):
        def visit_Name(self, node: ast.Name) -> ast.expr:
            held = parts.get(node.id)
            return node if held is None or held.mapped else _inlined(node.id, parts)

    return cast("ast.expr", _Inline().visit(ast.parse(ast.unparse(parts[part].tree.body), mode="eval").body))


def _reads_right(part: str, parts: Mapping[str, CompiledExpression], ranges: Mapping[str, Range]) -> bool:
    """B3a: two-valued, applying at least one contract row to ``(predicted, ground_truth)`` alone, and reading 1 where
    every such call reads 1 and 0 where every one reads 0. A contract row called on anything else stays."""
    body = _inlined(part, parts)

    def judged(node: ast.AST) -> bool:
        return (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and (row := FUNCTIONS.table.get(node.func.id)) is not None
            and row.contract is not None
            and not node.keywords
            and [_tells(a) for a in node.args] == ["answer", "label"]
        )

    if not any(judged(node) for node in ast.walk(body)):
        return False

    class _As(ast.NodeTransformer):
        def __init__(self, value: float) -> None:
            self.value = value

        def visit_Call(self, node: ast.Call) -> ast.expr:
            if judged(node):
                return ast.copy_location(ast.Constant(self.value), node)
            self.generic_visit(node)
            return node

    if not _range(body, ranges).binary:
        return False
    for value in (1.0, 0.0):
        read = _range(_As(value).visit(ast.parse(ast.unparse(body), mode="eval").body), ranges)
        if not read.lo == read.hi == value:
            return False
    return True


def _target_rows(tree: ast.AST) -> set[str]:
    """The contract rows *tree* applies to `predicted`: what a reply must be for it."""
    return {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        if (row := FUNCTIONS.table.get(node.func.id)) is not None and row.contract is not None
        if any(_tells(a) == "answer" for a in node.args)
    }


def _shown(value: float) -> str:
    return str(int(value)) if value.is_integer() else repr(value)


def _ranges(
    order: Iterable[str], parts: Mapping[str, CompiledExpression], bindings: Mapping[str, CellBinding]
) -> dict[str, Range]:
    """What each binding, then each part of *order*, answers (B3)."""
    out = {b: Range(unit=r.unit) if r.value_set is None else Range.of(r.value_set) for b, r in bindings.items()}
    for name in order:
        out[name] = _range(parts[name].tree.body, out)
    return out


def _with_own_parts(
    texts: Mapping[str, str], graded_parts: GradedParts, bindings: Mapping[str, CellBinding]
) -> dict[str, CompiledExpression]:
    """Each part of the map, and the two it need not write, where the knob names them: `objective` reads the `fitness`
    role's part, and `hit` reads it at its derived top, so a moved role leaves no text behind."""
    parts = {name: compile_expression(text, source=f"evaluator part {name!r}") for name, text in texts.items()}
    fitness = graded_parts.fitness
    if fitness not in parts:
        return parts
    own: dict[str, str] = {}
    if graded_parts.composite == "objective" and "objective" not in parts:
        own["objective"] = fitness
    if graded_parts.hit == "hit" and "hit" not in parts:
        closure = _closure(fitness, parts)
        top = _ranges(closure, parts, bindings)[fitness].hi
        own["hit"] = f"{fitness} >= {_shown(top)}" if math.isfinite(top) else fitness
    # Beside the part they read, before the parts no role names.
    held = {name: compile_expression(text, source=f"evaluator part {name!r}") for name, text in own.items()}
    return {fitness: parts[fitness], **held} | parts


def compile_evaluator(
    texts: Mapping[str, str],
    graded_parts: GradedParts,
    bindings: Mapping[str, CellBinding],
    *,
    verifier_graded: bool,
    judges: Mapping[str, str],
    bound_values: Mapping[str, float],
    nodes: Sequence[PipelineNode],
) -> Evaluator:
    """THE compile of a campaign's map (B16), once per run. *bindings* is its table (`campaign_bindings`), *judges*
    each judge binding's fingerprint, *bound_values* each aggregate over a selection with a value (filed, or live for
    a lens), *nodes* the chain's running nodes a cell's record reads (`cell_record`). ``verifier_graded`` has no
    default: ``False`` would read as armed wherever a caller forgot it."""
    _refuse_names(texts, bindings)
    parts = _with_own_parts(texts, graded_parts, bindings)
    knob = dict.fromkeys(graded_parts.model_dump().values())
    _refuse_shape(parts, knob, bindings)
    order = _order(parts)
    ranges = _ranges(order, parts, bindings)
    scoped: dict[str, bool] = {}
    for name in order:
        scoped[name] = _rows_scoped(parts[name], parts, bindings, scoped)
    closures = {name: _closure(name, parts) for name in order}
    reads = {n: frozenset().union(*(parts[p].names - parts.keys() for p in closures[n])) for n in order}
    if verifier_graded:
        for n in knob:
            _refuse_label_formula(parts[n], reads[n])
    _refuse_roles(graded_parts, parts, scoped, ranges)
    ranking = _ranking_row(parts)
    said = {
        name: _part_id(
            {p: parts[p] for p in closures[name]},
            reads[name],
            bindings,
            ranking,
            judges,
            bound_values,
            named=name in knob,
        )
        for name in order
    }
    facts = {
        name: PartFacts(
            id=closure_id(said[name]),
            rows_fold=_rows_fold(name, parts[name]) if scoped[name] else None,
            value_set=(span := ranges[name]).value_set,
            lo=span.lo if math.isfinite(span.lo) else None,
            hi=span.hi if math.isfinite(span.hi) else None,
            unit=span.unit or "score",
            reads_right=not parts[name].mapped and _reads_right(name, parts, ranges),
            reads=reads[name],
        )
        for name in order
    }
    graded = frozenset().union(*(closures[n] for n in knob))
    pending = {
        text: frozenset(n for n in order if any(text in parts[p].closed for p in closures[n]))
        for part in parts.values()
        for text in part.closed
        if text not in bound_values
    }
    read_cell = _cell_reader(
        {n: parts[n].bound(bound_values) for n in order if not scoped[n]},
        facts,
        frozenset().union(*pending.values()),
        # A rank is a position against a LABEL: a labelless cell sits in no ranking.
        None if verifier_graded else backend_rank if ranking is None else contracts((ranking,))[0].ranking,
        next((n for n in (graded_parts.fitness, *order) if ranking in parts[n].calls), graded_parts.fitness),
        graded,
        frozenset(knob),
        tuple(nodes),
    )
    return Evaluator(
        facts=EvaluatorFacts(
            id=evaluator_id({n: f.id for n, f in facts.items()}, graded_parts), parts=facts, graded_parts=graded_parts
        ),
        texts={name: part.text for name, part in parts.items()},
        said=said,
        contract_rows=tuple(sorted(frozenset().union(*(_target_rows(parts[p].tree) for p in graded)))),
        pending=pending,
        reads_cell=lambda cell: read_cell(cell)[0],
        binds_rows=_row_binder(parts, pending, read_cell),
    )


def _ranking_row(parts: Mapping[str, CompiledExpression]) -> str | None:
    """The one row of the map placing the truth in a ranking of its own (B13)."""
    held = sorted(frozenset().union(*(part.calls for part in parts.values())) & _RANKING_ROWS)
    if len(held) > 1:
        _refused(f"the evaluator calls the ranking rows {held}: which one binds the truth's rank is unstated")
    return held[0] if held else None


def _rows_fold(name: str, part: CompiledExpression) -> RowsFold:
    """A rows-scope part's fold (B20): one series row over one name; any other shape is refused."""
    body = part.tree.body
    if (
        isinstance(body, ast.Call)
        and (row := ast.unparse(body.func)) in ROWS_FOLD_ROWS
        and not body.keywords
        and len(body.args) == 1
        and isinstance(arg := body.args[0], ast.Name)
    ):
        return RowsFold(row=cast("RowsFoldRow", row), of=arg.id)
    _refused(
        f"the part {name!r} folds one number per cell over an arm's rows, which only {sorted(ROWS_FOLD_ROWS)} of one "
        "name does: write what it folds as a part of its own and fold that part, or fold a cell's own run as "
        "`average(x for x in <binding>)`"
    )


def _refuse_names(texts: Mapping[str, str], bindings: Mapping[str, CellBinding]) -> None:
    if unreadable := sorted(
        name for name in texts if not name.isidentifier() or keyword.iskeyword(name) or name in EVAL_BUILTIN_NAMES
    ):
        _refused(f"a part's name is one word a formula reads and no function's, not {unreadable}")
    if both := sorted(name for name in texts if bound(bindings.values(), name) is not None):
        _refused(f"{both} is both a part of the evaluator and a binding of its cells; a name is one or the other")


def _refuse_shape(
    parts: Mapping[str, CompiledExpression], knob: Iterable[str], bindings: Mapping[str, CellBinding]
) -> None:
    if missing := sorted(set(knob) - parts.keys()):
        _refused(f"the evaluator names no part {missing}, which `graded_parts` names")
    for name, part in parts.items():
        for loop in (n for n in ast.walk(part.tree) if isinstance(n, ast.comprehension)):
            if (looped := ast.unparse(loop.target)) in parts or bound(bindings.values(), looped) is not None:
                _refused(f"the generator in part {name!r} loops over {looped!r}, a name already bound")
        _refuse_selections(part, parts, bindings, closed=True, subject=f"part {name!r}")


def _refuse_selections(
    text: CompiledExpression,
    parts: Mapping[str, CompiledExpression],
    bindings: Mapping[str, CellBinding],
    *,
    closed: bool,
    subject: str,
) -> None:
    """A campaign part reads closed selections and a knob's text open ones (`RowSelection.closed`); a selection's rows
    are read by a series row of one number per cell."""
    for selection, calls in text.aggregates.items():
        held = ROW_SELECTIONS[selection]
        if held.closed != closed:
            reader = "a campaign part" if held.closed else "a knob's text"
            _refused(f"{sorted(calls)} in {subject} reads {selection!r}, which only {reader} reads")
        for said, call in calls.items():
            if held.scope != "rows":
                continue
            one = len(call.keywords) == len(call.args) == 1 and _holds(call.args[0], parts, bindings) == "number"
            if not (FUNCTIONS.get(ast.unparse(call.func)).series and one):
                folds = sorted(name for name, row in FUNCTIONS.table.items() if row.series)
                _refused(f"{said!r} in {subject}: only {folds} of one number per cell reads a selection's rows")


# Bound only by a chain's running nodes (`cell_record`), which a knob's text is read without.
_NODE_BOUND = frozenset({"cache_hit", "node_rankings"})


def proven_text(
    text: str, marker: PartText, evaluator: Evaluator, bindings: Mapping[str, CellBinding], *, subject: str
) -> CompiledExpression:
    """E8: a knob's *text* over the campaign's *evaluator* and table, refused (`ScoringFormulaError`, naming *subject*)
    where it does not compile, names what no cell of the campaign files, or does not fit its knob's *marker*."""
    compiled = compile_expression(text, source=subject)
    parts = {name: compile_expression(t, source=f"evaluator part {name!r}") for name, t in evaluator.texts.items()}
    if marker.bare:
        if text not in parts:
            _refused(f"the {subject} names {text!r}, which is no part of the campaign's evaluator {sorted(parts)}")
        return compiled
    unheld = sorted(
        name
        for name in compiled.names
        if name not in parts and (name in _NODE_BOUND or bound(bindings.values(), name) is None)
    )
    if unheld:
        _refused(f"the {subject} names {unheld}, which no cell of this campaign files: name a part that reads it")
    _refuse_selections(compiled, parts, bindings, closed=False, subject=f"the {subject}")
    if unread := sorted(compiled.aggregates.keys() - marker.references):
        _refused(f"the {subject} reads {unread}; this knob reads only {sorted(marker.references) or 'its own rows'}")
    order = _order(parts)
    scoped: dict[str, bool] = {}
    for name in order:
        scoped[name] = _rows_scoped(parts[name], parts, bindings, scoped)
    field = bool(compiled.calls & _FIELD_ROWS)
    pair = any(isinstance(n, ast.Call) and ast.unparse(n.func) in _PAIR_ROWS for n in ast.walk(compiled.tree))
    scope = (
        "field" if field else "pair" if pair else "rows" if _rows_scoped(compiled, parts, bindings, scoped) else "cell"
    )
    if scope not in marker.scopes:
        _refused(f"the {subject} reads at {scope} scope; this knob reads {sorted(marker.scopes)}")
    answered = _range(compiled.tree.body, _ranges(order, parts, bindings))
    fits = {
        "flag": answered.binary,
        "probability": answered.lo >= 0.0 and answered.hi <= 1.0,
        "number": not compiled.mapped,
    }
    if not fits[marker.answers]:
        _refused(f"the {subject} does not answer a {marker.answers}, which this knob reads")
    return compiled


def _refuse_roles(
    graded_parts: GradedParts,
    parts: Mapping[str, CompiledExpression],
    scoped: Mapping[str, bool],
    ranges: Mapping[str, Range],
) -> None:
    for word in ("fitness", "composite", "hit"):
        name, held = graded_parts.part(word), ranges[graded_parts.part(word)]
        if scoped[name] or parts[name].mapped:
            _refused(f"the {word} role's part {name!r} is not one number per cell")
        if not math.isfinite(held.lo) or not math.isfinite(held.hi):
            end = "top" if math.isfinite(held.lo) else "bottom"
            _refused(f"the {word} role's part {name!r} has no derived {end}: write `clamp(...)` around its text")
        if word != "hit" and held.settled is not None:
            _refused(f"the {word} role's part {name!r} reads {_shown(held.lo)} on every cell")
    if not ranges[graded_parts.hit].binary:
        _refused(f"the hit role's part {graded_parts.hit!r} takes values outside 0 and 1")


def _part_id(
    closure: Mapping[str, CompiledExpression],
    read: frozenset[str],
    bindings: Mapping[str, CellBinding],
    ranking: str | None,
    judges: Mapping[str, str],
    bound_values: Mapping[str, float],
    *,
    named: bool,
) -> dict[str, object]:
    """What a part's closure id hashes (`closure_said`): its closure's texts as Python spells them, its rows'
    revisions, where each binding it reads is bound from: the rank pair, by the row placing it."""
    ranked = "backend_rank" if ranking is None else f"{ranking}/{FUNCTIONS.get(ranking).revision}"
    held = {b: "unbound" if (row := bound(bindings.values(), b)) is None else row.source for b in read}
    return closure_said(
        {name: ast.unparse(part.tree.body) for name, part in closure.items()},
        {c: FUNCTIONS.get(c).revision for part in closure.values() for c in part.calls},
        {b: ranked if b in _RANK_NAMES else source for b, source in held.items()},
        {b: judges[b] for b in read if b in judges},
        {a: bound_values.get(a) for part in closure.values() for a in part.closed},
        named=named,
    )


def _cell_reader(
    parts: Mapping[str, CompiledExpression],
    facts: Mapping[str, PartFacts],
    awaited: frozenset[str],
    rank_of: Callable[[MeasuredCell], tuple[int | None, int] | None] | None,
    rank_under: str,
    graded: frozenset[str],
    knob: frozenset[str],
    nodes: tuple[PipelineNode, ...],
) -> Callable[[MeasuredCell], tuple[Grade, dict[str, Any]]]:
    """Each cell-scope part on one cell, and the record its parts were read off. *awaited* are the parts over a
    selection not yet closed, *graded* every part a role's part reads: a binding a cell lacks leaves such a part
    unscored there, and any other part absent, a cell it does not read."""
    span_rows = {n: tuple(sorted(part.calls & _SPAN_ROWS)) for n, part in parts.items()}
    spans = {n: one_reading(rows, lambda c: c.answer, "answer span") for n, rows in span_rows.items() if rows}

    def read_cell(cell: MeasuredCell) -> tuple[Grade, dict[str, Any]]:
        subject = f"query {cell.query[:80]!r}"
        rank = None if cell.errored or rank_of is None else rank_of(cell)
        record = cell_record(cell, rank, nodes)
        values: dict[str, PartValue] = {}
        unscored: dict[str, str] = {}
        readings: dict[str, dict[str, object]] = {}
        for name, part in parts.items():
            if name in awaited:
                continue
            if cell.errored and not facts[name].reads <= record.keys():
                # A charged error is the configuration's answer: a role's part reads its bottom.
                if cell.charged and name in knob:
                    values[name] = cast("float", facts[name].lo)
                continue
            if (lost := next((unscored[r] for r in sorted(part.names & unscored.keys())), None)) is not None:
                unscored[name] = lost
                continue
            try:
                values[name] = part.evaluate({**record, **values}, subject)
            except BindingAbsentError as exc:
                if name in graded:
                    unscored[name] = str(exc)
                continue
            except ScoringFormulaError as exc:
                if name in graded:
                    raise
                unscored[name] = str(exc)
                continue
            if cell.errored:
                continue
            if (reader := spans.get(name)) is not None:
                said = reader(cell.predicted)
                readings.setdefault(name, {}).update(span=said.text, answer_form=carried_form(cell, said))
            if name == rank_under and rank is not None:
                readings.setdefault(name, {}).update(zip(_RANK_NAMES, rank, strict=True))
        return Grade(values, unscored, readings), {**record, **values}

    return read_cell


def _row_binder(
    parts: Mapping[str, CompiledExpression],
    pending: Iterable[str],
    read_cell: Callable[[MeasuredCell], tuple[Grade, dict[str, Any]]],
) -> Callable[[Sequence[MeasuredCell]], dict[str, tuple[float, int]]]:
    calls = {text: call for part in parts.values() for text, call in part.closed.items() if text in pending}

    def bind_rows(cells: Sequence[MeasuredCell]) -> dict[str, tuple[float, int]]:
        """Each pending aggregate over *cells*, the selection's rows: its row's fold of its argument on every unerrored
        cell that carries it. An aggregate no row carries stays pending."""
        records = [read_cell(cell)[1] for cell in cells if not cell.errored]
        out: dict[str, tuple[float, int]] = {}
        for text, call in calls.items():
            folded = compile_expression(ast.unparse(call.args[0]), source=f"argument of {text!r}")
            read: list[float] = []
            for record in records:
                try:
                    read.append(folded.number(record, "an origin row"))
                except BindingAbsentError:
                    continue
            if read:
                out[text] = (float(FUNCTIONS.get(ast.unparse(call.func)).call(read)), len(read))
        return out

    return bind_rows


def evaluator_of(
    grading: Grading, bindings: Mapping[str, CellBinding], *, verifier_graded: bool, nodes: Sequence[PipelineNode]
) -> Evaluator:
    """*grading*'s map compiled over its campaign's *bindings* and its chain's running *nodes*: its judges'
    fingerprints read off its own `judges`, each value its line bound read in."""
    return compile_evaluator(
        grading.evaluator,
        grading.graded_parts,
        bindings,
        verifier_graded=verifier_graded,
        judges={term: judge_instrument({term: spec}) or "" for term, spec in grading.judges.items()},
        bound_values=grading.bound,
        nodes=nodes,
    )


def _fitness_closure(config: CampaignConfig) -> list[CompiledExpression]:
    """The `fitness` role's part and every part it reads, asked before the chain a full compile reads is known."""
    parts = {
        name: compile_expression(text, source=f"evaluator part {name!r}") for name, text in config.evaluator.items()
    }
    name = config.graded_parts.fitness
    return [parts[p] for p in _closure(name, parts)] if name in parts else []


def fitness_rows(config: CampaignConfig) -> tuple[str, ...]:
    """The contract rows the `fitness` role's part and its closure apply to `predicted`: what a reply must be for the
    campaign's grade to read it."""
    return tuple(sorted(frozenset().union(*(_target_rows(part.tree) for part in _fitness_closure(config)))))


def _unbound(grading: Grading) -> Evaluator:
    """*grading*'s map compiled unbound over the core's and its judges' bindings. An id reads no bank, so the compile
    is the labelled one."""
    table = one_table((*CELL_BINDINGS.values(), *judge_bindings(grading.judges)))
    return evaluator_of(grading, table, verifier_graded=False, nodes=())


def knob_text_reads(texts: Iterable[str], grading: Grading) -> dict[str, dict[str, Any]]:
    """E9: what each knob text reads past its own words, by text: the revision past 1 of each row it calls, and the
    closure id, read unbound, of each campaign part it names that no role names (a role's is the campaign's own). A
    text with neither is left out."""
    evaluator = _unbound(grading)
    roled = frozenset(grading.graded_parts.model_dump().values())
    out: dict[str, dict[str, Any]] = {}
    for text in texts:
        compiled = compile_expression(text, source="knob text")
        revisions = {c: row.revision for c in sorted(compiled.calls) if (row := FUNCTIONS.get(c)).revision > 1}
        parts = {
            name: evaluator.facts.parts[name].id
            for name in sorted(compiled.names - roled)
            if name in evaluator.facts.parts
        }
        if revisions or parts:
            out[text] = {"revisions": revisions, "parts": parts}
    return out


def unbound_grading(cfg: CampaignConfig) -> Grading:
    """*cfg*'s grading before any line binds a value: what a read with no run's line reads."""
    return Grading(evaluator=cfg.evaluator, graded_parts=cfg.graded_parts, judges=cfg.judges, bound={})


def knob_part_ids(cfg: CampaignConfig) -> dict[str, str]:
    """Each part the knob names, by its closure id read unbound: what an L4 cell's key reads (`cells.py::cell_key`),
    minted before any origin of the cell binds."""
    evaluator = _unbound(unbound_grading(cfg))
    return {evaluator.part(role): evaluator.role(role).id for role in get_args(RoleWord)}


def part_closures(grading: Grading, bindings: Iterable[CellBinding] = ()) -> dict[str, dict[str, Any]]:
    """Each part's closure id over the core's, *bindings*' and its judges' table, beside everything it hashes (its
    `closure_said`, its texts by digest): `build_specs.py`'s freeze check."""
    table = one_table((*CELL_BINDINGS.values(), *bindings, *judge_bindings(grading.judges)))
    evaluator = evaluator_of(grading, table, verifier_graded=False, nodes=())
    return {
        name: {"id": facts.id, **evaluator.said[name], "texts": stable_hash(evaluator.said[name]["texts"], length=8)}
        for name, facts in evaluator.facts.parts.items()
    }
