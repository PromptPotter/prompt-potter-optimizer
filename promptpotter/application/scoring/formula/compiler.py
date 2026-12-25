"""Restricted ``eval`` alone is bypassable: the AST allowlist is the actual boundary."""

import ast
import functools
import keyword
import math
import operator
import types
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
from contextlib import suppress
from typing import Any, Literal, NamedTuple, NoReturn, cast, get_args

from promptpotter.application.scoring.formula.functions import (
    ABSENT,
    FIELD_SCOPE_ROWS,
    AnswerContract,
    FieldArgs,
    FieldPair,
    Function,
    MemberReads,
    Range,
    bounded,
    either,
    letter_of,
    monotone,
    numeric,
    score_of,
    slots_of,
    two_valued,
)
from promptpotter.application.scoring.formula.matchers import (
    FUNCTIONS,
    as_text,
    backend_rank,
    closed_calls,
    contracts,
    reply_reader,
)
from promptpotter.application.scoring.replies import request_of
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cell_bindings import CELL_BINDINGS, CellBinding, bound, one_table
from promptpotter.domain.evaluator import (
    ROW_SELECTIONS,
    BoundValue,
    Evaluator,
    GraderAsk,
    GraderCall,
    PartReading,
    PartText,
    Pending,
    ReplyRead,
    closure_id,
    closure_said,
    evaluator_id,
)
from promptpotter.domain.fitness_fold import ROW_HEALTH, cell_channels_of, cell_record, filed_record, rows_folded
from promptpotter.domain.pipeline_schema import NodeRole, PipelineNode
from promptpotter.domain.scoring import (
    FOLD_OPS,
    NO_CELLS,
    PIPELINE_KEYS,
    SERIES_FOLDS,
    TURN_SCALAR_KEYS,
    BindingAbsentError,
    CellSheet,
    CombinedFold,
    EvaluatorFacts,
    Grade,
    GradedParts,
    MeasuredCell,
    NonFiniteError,
    PartFacts,
    PartValue,
    ReplyAbsentError,
    RoleWord,
    RowsFold,
    ScoringFormulaError,
    SeriesFold,
    carried_form,
)
from promptpotter.infrastructure.llm.reuse_cache import hash_call
from promptpotter.shared.answer_text import NO_SPAN
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.statistics import TWO_VALUES

# The eval's own helpers beside the rows; no formula writes one (the compiler's rewrite does).
_NUMERIC, _BOUNDED, _KEYED, _WIDEST = _OWN_HELPERS = ("__numeric__", "__bounded__", "__keyed__", "__widest__")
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
EVAL_BUILTIN_NAMES: frozenset[str] = frozenset(FUNCTIONS.table) | frozenset(_OWN_HELPERS)
assert not (EVAL_BUILTIN_NAMES & CELL_BINDINGS.keys()), "a cell binding is named like a function every formula calls"
# What the record binds off the cell itself (`cell_record`).
_CELL_NAMES = frozenset(name for name, row in CELL_BINDINGS.items() if row.source == "cell")
_PIPELINE_NAMES = frozenset(name for name, row in CELL_BINDINGS.items() if row.source == "pipeline")
_STATED = {name: row.contract for name, row in FUNCTIONS.table.items() if row.contract is not None}
# The contract rows reading one label of a closed set, and the truth's place in a ranking of their own.
_CLOSED_SET_ROWS = frozenset(name for name, c in _STATED.items() if c.equates is not None)
_RANKING_ROWS = frozenset(name for name, c in _STATED.items() if c.ranking is not None)


# No Attribute (kills ``().__class__...``), dict, lambda, walrus, subscript, starred or f-string; one generator.
_ALLOWED_AST_NODES: frozenset[type[ast.AST]] = frozenset(
    {ast.Expression, ast.Name, ast.Load, ast.Store, ast.Constant, ast.List, ast.Dict}
    | {ast.Call, ast.keyword, ast.IfExp, ast.GeneratorExp, ast.comprehension}
    | {ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow}
    | {ast.UnaryOp, ast.UAdd, ast.USub, ast.Not, ast.BoolOp, ast.And, ast.Or}
    | {ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE}
)


def _arguments(tree: ast.AST) -> set[int]:
    """Each direct argument of a call, each element of a list that is one and each key and value of a dict that is
    one, and a part's whole text where it is one string (a text part, J5): where a string may sit."""
    direct = [
        arg
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        for arg in (*node.args, *(k.value for k in node.keywords))
    ]
    held = {id(e) for arg in direct if isinstance(arg, ast.List) for e in arg.elts}
    held |= {id(e) for arg in direct if isinstance(arg, ast.Dict) for e in (*arg.keys, *arg.values)}
    whole = {id(tree.body)} if isinstance(tree, ast.Expression) else set()
    return {id(arg) for arg in direct} | held | whole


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


def validate_ast(tree: ast.AST, *, source: str, sends: bool = False) -> None:
    """The AST allowlist. A call of a row that sends is refused unless *sends*: only a campaign's map, compiled where
    a reply store is held, may ask a model (J19)."""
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
        if isinstance(node, ast.Dict) and (
            id(node) not in arguments or not all(isinstance(e, ast.Constant) for e in (*node.keys, *node.values))
        ):
            _refused(f"the dict {ast.unparse(node)!r} in {source}; a dict of constants only argues a function")
        if isinstance(node, ast.GeneratorExp):
            _refuse_generator(node, runs, source=source)
        if isinstance(node, ast.keyword) and node.arg is None:
            _refused(f"`**{ast.unparse(node.value)}` in {source}; a keyword is named")
        if isinstance(node, ast.keyword) and node.arg in _SELECTING:
            _refuse_selection(node, source)
        if isinstance(node, ast.Name) and node.id in _OWN_HELPERS:
            _refused(f"{node.id!r} in {source} is the evaluator's own")
        # Refused here: at eval a mistyped function reads as a term the record lacks.
        if isinstance(node, ast.Call) and (not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS.table):
            _refused(f"{ast.unparse(node.func)!r} in {source} is none of {sorted(FUNCTIONS.table)}")
        if isinstance(node, ast.Call):
            _refuse_pairing(node, source)
        if isinstance(node, ast.Call) and FUNCTIONS.get(ast.unparse(node.func)).sends and not sends:
            _refused(
                f"{source} calls {ast.unparse(node.func)!r}, which sends: only a campaign's evaluator asks a model"
            )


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


def _widest(*sides: Callable[[], object]) -> str:
    """The longest text of *sides*, one the record cannot say yet, or that is no text, left out."""
    held: list[str] = []
    for side in sides:
        with suppress(BindingAbsentError, NameError):
            if isinstance(said := side(), str):
                held.append(said)
    if not held:
        raise BindingAbsentError("no side of a condition says a text")
    return max(held, key=len)


_HELPERS: dict[str, Any] = {_NUMERIC: numeric, _BOUNDED: bounded, _KEYED: _keyed, _WIDEST: _widest}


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
    def is_text(self) -> bool:
        """Its text is one string literal: a text part, read by name inside other parts (J5)."""
        return isinstance(self.tree.body, ast.Constant) and isinstance(self.tree.body.value, str)

    @property
    def sends(self) -> bool:
        """Its own text calls a row that sends (`Function.sends`)."""
        return any(FUNCTIONS.get(call).sends for call in self.calls)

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
        earlier: Mapping[K, Sequence[tuple[CellSheet, CellSheet]]] = types.MappingProxyType({}),
    ) -> dict[K, PartReading]:
        """Its number for each member of a field (*rows*, by arm), read once for the whole field: each field row over
        every member against `adopted` (*selections*), at the reader's *admission*; each pair row over the member
        against `adopted`. *turned* swaps each member's two sides (the adopted's cells read as the member's). A
        pair-scope text reads each member. *earlier* is a member's rows beside the adopted's in rounds before, which a confidence row alone counts."""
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
            text: _field_folded(call, sides, selections, admission, earlier)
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
        records = [filed_record(cell, rows.evaluator) for cell in rows.cells]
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

    def evaluate(
        self, record: Mapping[str, Any], subject: str, bound: Mapping[str, Callable[..., Any]] | None = None
    ) -> PartValue:
        """Its value on one *record* (`value`), a number or a number per key."""
        raw = self.value(record, subject, bound)
        if self.mapped:
            return {key: self._number(value, subject) for key, value in cast("dict[str, object]", raw).items()}
        return self._number(raw, subject)

    def value(
        self, record: Mapping[str, Any], subject: str, bound: Mapping[str, Callable[..., Any]] | None = None
    ) -> object:
        """What it answers on one *record*, a gold's or a reply's text among them, each row of *bound* called in its
        row's place (a grade's `model`, which reads a reply store): a name the record lacks raises
        `BindingAbsentError`, any other raise is loud."""
        try:
            # One globals dict, its rows read at each call, so a swapped row is the one called.
            rows = {name: row.call for name, row in FUNCTIONS.table.items()} | dict(bound or {})
            return eval(self.code, {**record, "__builtins__": rows | _HELPERS})
        except BindingAbsentError:
            raise
        except NameError as exc:
            said = f"names a term {subject} does not carry: {exc.name!r}"
            raise BindingAbsentError(f"The {self.source} {said}.", details=self._said) from exc
        except Exception as exc:
            said = f"raised on {subject}: {type(exc).__name__}: {exc}"
            raise ScoringFormulaError(f"The {self.source} {said}.", details=self._said) from exc

    def number(
        self, record: Mapping[str, Any], subject: str, bound: Mapping[str, Callable[..., Any]] | None = None
    ) -> float:
        """`evaluate` where one number is asked for: a map-valued text is refused."""
        if isinstance(value := self.evaluate(record, subject, bound), dict):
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
            record = cell.grade.parts if self.names <= cell.grade.parts.keys() else filed_record(cell, rows.evaluator)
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
            said = f"evaluated to {value!r} on {subject}: a non-finite result is missing data, not a perfect one"
            raise NonFiniteError(f"The {self.source} {said}.", details=self._said)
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
    span = _range(argument.tree.body, {} if sheet is None else _filed_ranges(sheet.evaluator))
    handed = len({cell.key for own, _ in sides.values() if own is not None for cell in own})
    read = cast("MemberReads", row.call(FieldArgs(values, blocks, handed, admission, span)))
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
def compile_expression(text: str, *, source: str, sends: bool = False) -> CompiledExpression:
    """THE parse of a formula: a part's, a measurand's, a metric's. A refusal names it by its *source*; its details
    carry the text. Only a campaign map's part may call a row that sends (*sends*, J19)."""
    said = {"formula": text, "source": source}
    try:
        tree = ast.parse(text, f"<{source}>", "eval")
        validate_ast(tree, source=source, sends=sends)
        return CompiledExpression(source, text, tree, _code(text, source, {}), *_terms(tree), _aggregates(tree))
    except (SyntaxError, ValueError) as exc:  # ValueError: a null byte
        raise ScoringFormulaError(
            f"Scoring formula rejected — the {source} does not parse: {exc}.", details=said
        ) from exc
    except (RecursionError, MemoryError) as exc:
        nests = f"Scoring formula rejected — the {source} nests past what this server parses."
        raise ScoringFormulaError(nests, details=said) from exc


def _compiled(texts: Mapping[str, str]) -> dict[str, CompiledExpression]:
    """Each part of a campaign's map, which alone may ask a model."""
    return {n: compile_expression(text, source=f"evaluator part {n!r}", sends=True) for n, text in texts.items()}


_FOLD_OPS: dict[type, Literal["+", "-", "*", "/"]] = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}
# A quotient is no corner's: its divisor may cross 0.
_OPERATORS = {kind: monotone(FOLD_OPS[sign]) for kind, sign in _FOLD_OPS.items() if sign != "/"}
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
    if isinstance(node, ast.Dict):
        return either(*(_range(v, ranges) for v in node.values))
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


# The most values `_exact` reads at both ends, each doubling its reads.
_ENDS_CAP = 12


def _linear(
    node: ast.expr, ranges: Mapping[str, Range]
) -> tuple[dict[str, Range], Callable[[Mapping[str, float]], float]] | None:
    """*node* as arithmetic linear in each value it reads: what each answers, by its text, and *node*'s number at one
    number of each; ``None`` where a value multiplies itself or divides."""
    if isinstance(node, ast.Constant) and isinstance(number := node.value, int | float):
        return {}, lambda _: float(number)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        node = ast.BinOp(ast.Constant(0.0), ast.Sub(), node.operand)
    if not isinstance(node, ast.BinOp) or (sign := _FOLD_OPS.get(type(node.op))) is None:
        return {(text := ast.unparse(node)): _range(node, ranges)}, lambda at: at[text]
    if (left := _linear(node.left, ranges)) is None or (right := _linear(node.right, ranges)) is None:
        return None
    if (left[0].keys() & right[0].keys()) if sign == "*" else sign == "/" and (right[0] or not right[1]({})):
        return None
    return left[0] | right[0], lambda at: FOLD_OPS[sign](left[1](at), right[1](at))


def _exact(node: ast.expr, ranges: Mapping[str, Range]) -> Range:
    """`_range`, a value that stands twice read as one: *node* at the ends of each value it is linear in."""
    values, number = _linear(node, ranges) or ({}, None)
    if number is None or len(values) > _ENDS_CAP or not all(math.isfinite(v.hi - v.lo) for v in values.values()):
        return _range(node, ranges)
    return monotone(lambda *at: number(dict(zip(values, at, strict=True))))(*values.values())


def campaign_bindings(
    connector: Connector, observation_keys: Iterable[str], two_valued_observations: frozenset[str]
) -> dict[str, CellBinding]:
    """Every name a campaign's cells bind: the core's rows, its connector's, its pipeline's observations.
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
    own = (*connector.cell_bindings, *observed)
    suffixed = [row for row in CELL_BINDINGS.values() if row.suffix]
    refused = [
        f"{row.name!r} ({row.source}) is a function a formula calls" for row in own if row.name in EVAL_BUILTIN_NAMES
    ]
    refused += [
        f"{row.name!r} ({row.source}) is a {held.source} binding" for row in own if (held := bound(suffixed, row.name))
    ]
    if refused:
        raise ValueError(f"connector {connector.name!r}: {'; '.join(refused)}.")
    # A seat's cell is a run, which its verifier grades: it carries no answer and no trace, so none reads as an empty one.
    unread = {"answer", "trace"} if connector.self_optimization else ()
    core = (row for row in CELL_BINDINGS.values() if row.name not in unread)
    return one_table((*core, *own))


# Maximal: a thinner probe would under-report and let a real collision through.
_PROBE_NODES = tuple(
    PipelineNode(name=role.value, role=role, tunes_llm=False) for role in (NodeRole.CACHE, NodeRole.RANKER)
)
_INTRINSIC_PROBE = MeasuredCell.from_wire(
    {
        "sample_key": "_",
        "ground_truth": "_",
        "predicted": "_",
        "pipeline_data": {"step_tokens": {"_": {}}, "question": "_", "reasoning_trace": "_"},
    }
)
_RECORD_PROBE = (
    set(cell_record(_INTRINSIC_PROBE, (None, 0), _PROBE_NODES, NO_CELLS.evaluator))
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
# A cell's reason names it so: its row holds its `sample_key`, so no dataset text is filed in a reason.
_CELL = "its cell"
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
    folds: Collection[str],
) -> bool:
    """B4: a part folding one number per cell over its reader's rows (a series row handed one, over no closed
    selection) is rows scope, and so is a part reading one (*folds*)."""
    return not part.names.isdisjoint(folds) or any(
        isinstance(node, ast.Call)
        and FUNCTIONS.get(ast.unparse(node.func)).series
        and not node.keywords
        and len(node.args) == 1
        and _holds(node.args[0], parts, bindings) == "number"
        for node in ast.walk(part.tree)
    )


def _inlined(body: ast.expr, parts: Mapping[str, CompiledExpression]) -> ast.expr:
    """*body* with every one of *parts* it reads replaced by that part's own body, through any chain."""

    class _Inline(ast.NodeTransformer):
        def visit_Name(self, node: ast.Name) -> ast.expr:
            return node if (held := parts.get(node.id)) is None else _inlined(held.tree.body, parts)

        def visit_keyword(self, node: ast.keyword) -> ast.keyword:
            # A selection is named, never read off a part.
            return node if node.arg in _SELECTING else cast("ast.keyword", self.generic_visit(node))

    return cast("ast.expr", _Inline().visit(ast.parse(ast.unparse(body), mode="eval").body))


def _reads_right(part: str, parts: Mapping[str, CompiledExpression], ranges: Mapping[str, Range]) -> bool:
    """B3a: two-valued, applying at least one contract row to ``(predicted, ground_truth)`` alone, and reading 1 where
    every such call reads 1 and 0 where every one reads 0. A contract row called on anything else stays."""
    body = _inlined(parts[part].tree.body, {name: held for name, held in parts.items() if not held.mapped})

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

    if not ranges[part].binary:
        return False
    for value in (1.0, 0.0):
        read = _range(_As(value).visit(ast.parse(ast.unparse(body), mode="eval").body), ranges)
        if not read.lo == read.hi == value:
            return False
    return True


class ContractCall(NamedTuple):
    """One contract row's call as its formula writes it: the text it reads and the gold it grades, each over its
    generator where it names the loop's item, ``None`` where it is handed none."""

    row: str
    contract: AnswerContract
    text: CompiledExpression | None
    gold: CompiledExpression | None


class _Called(NamedTuple):
    """One call a part writes, and what compiles an expression of it, over its generator where that names the loop's
    item."""

    row: Function
    node: ast.Call
    conditional: bool
    told: Callable[[ast.expr], CompiledExpression]


def _calls_of(parts: Iterable[CompiledExpression]) -> Iterator[_Called]:
    for part in parts:
        # A text holds one generator at most (`validate_ast`), whose item no other name spells.
        loop = next((n.generators for n in ast.walk(part.tree) if isinstance(n, ast.GeneratorExp)), None)
        chosen = {id(n) for c in ast.walk(part.tree) if isinstance(c, ast.IfExp | ast.BoolOp) for n in ast.walk(c)}

        def told(
            arg: ast.expr, loop: list[ast.comprehension] | None = loop, source: str = part.source
        ) -> CompiledExpression:
            if loop is not None and _terms(arg)[0] & {ast.unparse(loop[0].target)}:
                arg = ast.GeneratorExp(elt=arg, generators=loop)
            return compile_expression(ast.unparse(arg), source=source, sends=True)

        for node in (n for n in ast.walk(part.tree) if isinstance(n, ast.Call)):
            yield _Called(FUNCTIONS.get(ast.unparse(node.func)), node, id(node) in chosen, told)


def _contract_calls(parts: Iterable[CompiledExpression]) -> list[ContractCall]:
    """THE reading of what each contract row *parts* call is handed: the gold a bank is held to, the form asked of a
    reply and the span a cell files each read it."""
    out: list[ContractCall] = []
    for row, node, _, told in _calls_of(parts):
        if (contract := row.contract) is None:
            continue
        # A row answering many values reads a gold alone (`keys`).
        sides = ("ground_truth",) if row.many else ("predicted", "ground_truth")
        held = {k.arg: k.value for k in node.keywords} | dict(zip(sides, node.args, strict=False))
        text, gold = (None if arg is None else told(arg) for arg in (held.get("predicted"), held.get("ground_truth")))
        out.append(ContractCall(row.name, contract, text, gold))
    return out


def _whole(told: CompiledExpression | None, tells: Literal["answer", "label"]) -> bool:
    """Whether a call is handed the whole reply, or the whole label."""
    return told is not None and _tells(told.tree.body) == tells


def _reply_rows(parts: Iterable[CompiledExpression]) -> tuple[str, ...]:
    """The contract rows *parts* call on the whole reply, which alone ask it for a form: what it must be for them."""
    return tuple(sorted({c.row for c in _contract_calls(parts) if _whole(c.text, "answer")}))


def refuse_gold_outside_contract(config: CampaignConfig, bank: Bank | None) -> None:
    """RAISES where a role's part of *config* reads, on every row, a field of the gold some row of *bank* does not hold,
    or a contract row it calls is handed a gold it does not grade (`AnswerContract.grades`), named by bank row: asked
    where a run is bound and where a dataset is listed, so no such gold is ever compared. A gold read off more than the
    truth is its cell's to judge."""
    truths = [] if bank is None else [(s.id, s.ground_truth) for s in bank.samples if s.ground_truth is not None]
    parts = _role_closure(config, *get_args(RoleWord))
    for row, node, conditional, told in _calls_of(parts):
        # A condition may pick the field a row holds.
        if row.name != "field" or conditional or (field := told(node)).sends or not field.names <= {"ground_truth"}:
            continue
        if lacking := [r for r, truth in truths if None in map(as_text, _golds(field, truth))]:
            raise OperatorInputError(
                f"`{field.text}` reads a value {len(lacking)} of this bank's {len(truths)} answers do not hold (row ids "
                f"{lacking[:5]}), so none of those rows can be graded: name a field every answer holds, or fill it in "
                "on those rows.",
                code="gold_outside_contract",
                details={"reads": field.text, "rows": lacking[:5], "count": len(lacking)},
            )
    for call in _contract_calls(parts):
        gold, grades = call.gold, call.contract.grades
        if gold is None or grades is None or gold.sends or not gold.names <= {"ground_truth"}:
            continue
        read = {row: _golds(gold, truth) for row, truth in truths}
        if outside := [row for row, held in read.items() if not all(_graded(v, grades) for v in held)]:
            raise OperatorInputError(
                f"`{call.row}` grades {call.contract.gold}, and {len(outside)} of this bank's rows hold a gold it "
                f"cannot tell from another answer (row ids {outside[:5]}): score it by a function whose gold fits, or "
                "correct those rows.",
                code="gold_outside_contract",
                details={"matcher": call.row, "rows": outside[:5], "count": len(outside)},
            )


def gold_may_break(config: CampaignConfig) -> bool:
    """Whether a role's part of *config* reads the gold by more than `field`, `same` and the rows
    `refuse_gold_outside_contract` held it to, none of which raises on a gold that passed there."""

    def loose(node: ast.AST, held: bool) -> bool:
        if isinstance(node, ast.Name):
            return node.id == "ground_truth" and not held
        inside = isinstance(node, ast.keyword) and held
        if isinstance(node, ast.Call) and (name := ast.unparse(node.func)) in FUNCTIONS.table:
            contract = FUNCTIONS.get(name).contract
            inside = held if name == "field" else name == "same" or (contract is not None and bool(contract.grades))
        return any(loose(child, inside) for child in ast.iter_child_nodes(node))

    return any(loose(part.tree, False) for part in _role_closure(config, *get_args(RoleWord)))


def _golds(gold: CompiledExpression, truth: str) -> list[object]:
    """Each gold *gold* reads off *truth*: `ABSENT` where the row holds none, an object, which no row grades, where it
    breaks on it."""
    try:
        read = gold.value({"ground_truth": truth}, "a bank row")
    except ScoringFormulaError as exc:
        return [ABSENT if isinstance(exc, BindingAbsentError) else {}]
    return list(cast("dict[str, object]", read).values()) if gold.mapped else [read]


def _graded(value: object, grades: Callable[[str], bool]) -> bool:
    return (said := as_text(value)) is None or (not isinstance(value, list | dict) and grades(said))


def _shown(value: float) -> str:
    return str(int(value)) if value.is_integer() else repr(value)


def _ranges(
    order: Iterable[str],
    parts: Mapping[str, CompiledExpression],
    bindings: Mapping[str, CellBinding],
    graded_parts: GradedParts,
) -> dict[str, Range]:
    """What each binding, then each part of *order*, answers (B3): its bound, and for a role's part whose bound
    `_refuse_roles` would refuse, the range it takes (`_exact`), so no top a `hit` already reads moves."""
    out = {b: Range(unit=r.unit) if r.value_set is None else Range.of(r.value_set) for b, r in bindings.items()}
    exact = dict(out)
    for name in order:
        held, exact[name] = _range(parts[name].tree.body, out), _exact(parts[name].tree.body, exact)
        fits = _in_unit(held) if name == graded_parts.fitness else math.isfinite(held.hi - held.lo)
        out[name] = held if fits or name not in graded_parts.model_dump().values() else exact[name]
    return out


def _in_unit(held: Range) -> bool:
    """Rounded: a float sum of weights that make 1 leaves a residue past it."""
    return round(held.lo, 9) >= 0 and round(held.hi, 9) <= 1


def _filed_ranges(facts: EvaluatorFacts) -> dict[str, Range]:
    """What each name a knob's text reads off a filed cell answers, for the door that takes the text (`proven_text`)
    and the race that reads it (`_field_folded`) alike."""
    return {name: Range.of(values) for name, values in facts.value_sets.items()} | {
        n: Range(f.value_set, -math.inf if f.lo is None else f.lo, math.inf if f.hi is None else f.hi)
        for n, f in facts.parts.items()
    }


def own_parts(graded_parts: GradedParts) -> set[str]:
    """The parts a map need not write, where the knob names them: `_with_own_parts` does."""
    return ({"objective"} & {graded_parts.composite} | {"hit"} & {graded_parts.hit}) - {graded_parts.fitness}


def _with_own_parts(
    texts: Mapping[str, str], graded_parts: GradedParts, bindings: Mapping[str, CellBinding]
) -> dict[str, CompiledExpression]:
    """Each part of the map, and those it leaves unwritten (`own_parts`): `objective` reads the `fitness` role's part,
    and `hit` reads it at its derived top, so a moved role leaves no text behind."""
    parts = _compiled(texts)
    fitness = graded_parts.fitness
    if fitness not in parts:
        return parts
    unwritten = own_parts(graded_parts) - parts.keys()
    own = {"objective": fitness} if "objective" in unwritten else {}
    if "hit" in unwritten:
        top = _ranges(_closure(fitness, parts), parts, bindings, graded_parts)[fitness].hi
        own["hit"] = f"{fitness} >= {_shown(top)}" if math.isfinite(top) else fitness
    # Beside the part they read, before the parts no role names.
    return {fitness: parts[fitness], **_compiled(own)} | parts


def compile_evaluator(
    texts: Mapping[str, str],
    graded_parts: GradedParts,
    bindings: Mapping[str, CellBinding],
    *,
    verifier_graded: bool,
    labels: tuple[str, ...] | None,
    bound_values: Mapping[str, float],
    nodes: Sequence[PipelineNode],
    replies: ReplyRead | None = None,
    elects_on: str | None = None,
) -> Evaluator:
    """THE compile of a campaign's map (B16), once per run. *bindings* is its table (`campaign_bindings`), *bound_values*
    each aggregate over a selection with a value (filed, or live for a lens) by what it reads, the parts it names
    written out (`_inlined`), so one bound under another part's text is pending here; *nodes* the chain's running nodes
    a cell's record reads (`cell_record`). ``verifier_graded``
    and *labels*, its bank's closed set (`Bank.closed_labels`), have no default: a forgotten one would read as armed,
    or as an open bank."""
    _refuse_names(texts, bindings)
    parts = _with_own_parts(texts, graded_parts, bindings)
    knob = dict.fromkeys(graded_parts.model_dump().values())
    _refuse_shape(parts, knob, bindings)
    texts_held = frozenset(name for name, part in parts.items() if part.is_text)
    _refuse_texts(parts, texts_held, knob)
    order = _order(parts)
    ranges = _ranges(order, parts, bindings, graded_parts)
    folds: dict[str, RowsFold] = {}
    for name in order:
        if _rows_scoped(parts[name], parts, bindings, folds):
            folds[name] = _rows_fold(name, parts[name].tree.body, folds)
    closures = {name: _closure(name, parts) for name in order}
    reads = {n: frozenset().union(*(parts[p].names - parts.keys() for p in closures[n])) for n in order}
    if verifier_graded:
        for n in knob:
            _refuse_label_formula(parts[n], reads[n])
    _refuse_roles(graded_parts, parts, folds, ranges)
    # What each closed aggregate reads, by its text.
    written = {t: ast.unparse(_inlined(call, parts)) for part in parts.values() for t, call in part.closed.items()}
    values = {text: bound_values[key] for text, key in written.items() if key in bound_values}
    ranking = _ranking_row(parts)
    said = {
        name: _part_id(
            {p: parts[p] for p in closures[name]}, reads[name], bindings, ranking, values, labels, named=name in knob
        )
        for name in order
    }
    numbered = [name for name in order if name not in texts_held]
    # Each grader by the model its one `model` call names (J7): a reading of its part, scored or absent (J21).
    models = {call.part: call.model for call in _grader_calls({name: parts[name] for name in numbered})}
    sending = frozenset(models)
    elected = elects_on if elects_on in numbered and elects_on not in knob else None
    # A grader's absence is filed, and so is that of each part reading one, whether or not a role reads it (J10).
    filed = frozenset().union(
        *(closures[n] for n in {*knob, elected} - {None}), (n for n in numbered if sending & set(closures[n]))
    )
    part_facts = {
        name: PartFacts(
            id=closure_id(said[name]),
            rows_fold=folds.get(name),
            value_set=(span := ranges[name]).value_set,
            lo=span.lo if math.isfinite(span.lo) else None,
            hi=span.hi if math.isfinite(span.hi) else None,
            unit=span.unit or "score",
            reads_right=not parts[name].mapped and _reads_right(name, parts, ranges),
            reads=reads[name],
        )
        for name in numbered
    }
    facts = EvaluatorFacts(
        id=evaluator_id({n: f.id for n, f in part_facts.items()}, graded_parts),
        parts=part_facts,
        graded_parts=graded_parts,
        value_sets={name: row.value_set for name, row in bindings.items() if row.value_set is not None},
        units={name: row.unit or "rate" for name, row in bindings.items() if row.unit or row.value_set == TWO_VALUES},
        on_error=frozenset(name for name, row in bindings.items() if row.on_error),
        elected=elected,
    )
    graded = frozenset().union(*(closures[n] for n in knob))
    pending = {
        text: Pending(key, frozenset(n for n in order if any(text in parts[p].closed for p in closures[n])))
        for text, key in written.items()
        if text not in values
    }
    read_cell = _cell_reader(
        {n: parts[n].bound(values) for n in numbered if n not in folds},
        {n: cast("str", cast("ast.Constant", parts[n].tree.body).value) for n in texts_held},
        replies,
        models,
        facts,
        frozenset().union(*(p.parts for p in pending.values())),
        # A rank is a position against a LABEL: a labelless cell sits in no ranking.
        None
        if verifier_graded
        else functools.partial(backend_rank, nodes=tuple(nodes))
        if ranking is None
        else contracts((ranking,))[0].ranking,
        next((n for n in (graded_parts.fitness, *order) if ranking in parts[n].calls), graded_parts.fitness),
        filed,
        tuple(nodes),
        labels,
    )
    return Evaluator(
        facts=facts,
        labels=labels,
        texts={name: part.text for name, part in parts.items()},
        contract_rows=_reply_rows(parts[p] for p in graded),
        pending=pending,
        reads_cell=lambda cell, failed: read_cell(cell, failed).grade,
        binds_rows=_row_binder(parts, pending, read_cell, closed_calls(labels)),
        sending=sending,
        reads_cold=any(row.cold for name in frozenset().union(*reads.values()) if (row := bindings.get(name))),
        asks_cell=lambda cell, failed: read_cell(cell, failed).asks,
        may_ask_cell=_may_ask(parts, read_cell),
    )


def _ranking_row(parts: Mapping[str, CompiledExpression]) -> str | None:
    """The one row of the map placing the truth in a ranking of its own (B13)."""
    held = sorted(frozenset().union(*(part.calls for part in parts.values())) & _RANKING_ROWS)
    if len(held) > 1:
        _refused(f"the evaluator calls the ranking rows {held}: which one binds the truth's rank is unstated")
    return held[0] if held else None


def _rows_fold(name: str, node: ast.expr, folds: Mapping[str, RowsFold]) -> RowsFold:
    """What *node* of the rows-scope part *name* folds (B20): arithmetic over numbers, series rows of one name each cell
    holds, and the rows-scope parts it reads (*folds*); any other shape is refused."""
    if isinstance(node, ast.Constant) and isinstance(node.value, int | float):
        return float(node.value)
    if isinstance(node, ast.Name) and node.id in folds:
        return folds[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return CombinedFold(op="*", left=-1.0, right=_rows_fold(name, node.operand, folds))
    if isinstance(node, ast.BinOp) and (op := _FOLD_OPS.get(type(node.op))) is not None:
        return CombinedFold(op=op, left=_rows_fold(name, node.left, folds), right=_rows_fold(name, node.right, folds))
    if (
        isinstance(node, ast.Call)
        and (row := ast.unparse(node.func)) in SERIES_FOLDS
        and not node.keywords
        and len(node.args) == 1
        and isinstance(arg := node.args[0], ast.Name)
        and arg.id not in folds
    ):
        return SeriesFold(row=cast("Any", row), of=arg.id)
    _refused(
        f"the part {name!r} folds an arm's rows, and {ast.unparse(node)!r} in it is no arithmetic over "
        f"{sorted(SERIES_FOLDS)} of one name each cell holds: write what it folds as a part of its own and fold that "
        "part, or fold a cell's own run as `average(x for x in <binding>)`"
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


def refuse_reply_read(compiled: CompiledExpression, evaluator: Evaluator) -> None:
    """Over a closed label set, a text read off filed cells reads no reply of its own: its grade alone knows the set."""
    if evaluator.labels is not None and (called := sorted(compiled.calls & _CLOSED_SET_ROWS)):
        _refused(f"the {compiled.source} calls {called} over a closed label set: name an evaluator part that reads it")


def proven_text(
    text: str, marker: PartText, evaluator: Evaluator, bindings: Mapping[str, CellBinding], *, subject: str
) -> CompiledExpression:
    """E8: a knob's *text* over the campaign's *evaluator* and table, refused (`ScoringFormulaError`, naming *subject*)
    where it does not compile, names what no cell of the campaign files, or does not fit its knob's *marker*."""
    compiled = compile_expression(text, source=subject)
    refuse_reply_read(compiled, evaluator)
    parts = _compiled(evaluator.texts)
    if texts := sorted(name for name in compiled.names if name in parts and parts[name].is_text):
        _refused(f"the {subject} names the text part(s) {texts}, which grade no cell: a rubric is read inside a part")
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
    folds = {name for name, facts in evaluator.facts.parts.items() if facts.rows_fold is not None}
    called, rows = compiled.calls, _rows_scoped(compiled, parts, bindings, folds)
    scope = "field" if called & _FIELD_ROWS else "pair" if called & _PAIR_ROWS else "rows" if rows else "cell"
    if scope not in marker.scopes:
        _refused(f"the {subject} reads at {scope} scope; this knob reads {sorted(marker.scopes)}")
    around = _Bound(dict.fromkeys(_terms_read(compiled.tree), 0.0)).visit(ast.parse(text, mode="eval"))
    loose = {n.id for n in ast.walk(around) if isinstance(n, ast.Name)} & compiled.names - folds
    if loose and scope != "cell":
        _refused(f"the {subject} names a cell's {sorted(loose)} beside its terms: fold it, as `average({min(loose)})`")
    ranges = _filed_ranges(evaluator.facts)
    for call in (n for n in ast.walk(compiled.tree) if isinstance(n, ast.Call)):
        if FUNCTIONS.get(ast.unparse(call.func)).on_span and _range(call.args[0], ranges).span is None:
            _refused(
                f"the {subject} reads {ast.unparse(call.args[0])!r} on its range, whose bounds are not finite and "
                "apart, so every arm would read absent: write `clamp(...)` around a value that varies"
            )
    answered = _range(compiled.tree.body, ranges)
    fits = {
        "flag": answered.binary,
        "probability": answered.lo >= 0.0 and answered.hi <= 1.0,
        "number": not compiled.mapped,
    }
    if not fits[marker.answers]:
        _refused(f"the {subject} does not answer a {marker.answers}, which this knob reads")
    return compiled


def _refuse_texts(parts: Mapping[str, CompiledExpression], texts: frozenset[str], knob: Iterable[str]) -> None:
    """A text part is read by name as the template `render` fills and nowhere else, never a role's part (J5); a
    template's slots are its keywords, each stated once; a part asks one model, its name, gateway, temperature and
    reply cap stated as constants, and reads its reply by at most one `score_of` (J7)."""
    if roled := sorted(texts & set(knob)):
        _refused(f"the text part(s) {roled} are no role's part: a text is read inside a part, never graded")
    for name, part in parts.items():
        calls = [(ast.unparse(n.func), n) for n in ast.walk(part.tree) if isinstance(n, ast.Call)]
        templates = {id(c.args[0]) for row, c in calls if FUNCTIONS.get(row).takes_text and c.args}
        for node in ast.walk(part.tree):
            if isinstance(node, ast.Name) and node.id in texts and id(node) not in templates:
                _refused(f"part {name!r} reads the text part {node.id!r} outside a template `render` fills")
        for row, call in calls:
            if FUNCTIONS.get(row).takes_text:
                _refuse_render(name, call, parts, texts)
            stated = {k.arg: k.value for k in call.keywords}
            held = [*call.args[:1], *(stated.get(k) for k in ("provider", "temperature", "max_tokens"))]
            if FUNCTIONS.get(row).sends and (
                len(call.args) != 2 or len(stated) != 3 or not all(isinstance(v, ast.Constant) for v in held)
            ):
                _refused(
                    f"`{row}` in part {name!r} takes its model and prompt, and states `provider`, `temperature` and "
                    "`max_tokens` (None: no cap), each a constant"
                )
        for once in ("model", "score_of"):
            if sum(row == once for row, _ in calls) > 1:
                _refused(f"part {name!r} calls {once!r} twice: one reply, one reading, per part")


def _refuse_render(name: str, call: ast.Call, parts: Mapping[str, CompiledExpression], texts: frozenset[str]) -> None:
    template = call.args[0] if len(call.args) == 1 else None
    if not isinstance(template, ast.Name) or template.id not in texts:
        _refused(f"`{ast.unparse(call)}` in part {name!r} renders no text part")
    slots = slots_of(cast("str", cast("ast.Constant", parts[template.id].tree.body).value))
    said = [str(k.arg) for k in call.keywords]
    if set(said) != slots or len(said) != len(set(said)):
        _refused(f"part {name!r} fills {sorted(said)} into {template.id!r}, whose slots are {sorted(slots)}")


def _refuse_roles(
    graded_parts: GradedParts,
    parts: Mapping[str, CompiledExpression],
    folds: Collection[str],
    ranges: Mapping[str, Range],
) -> None:
    for word in ("fitness", "composite", "hit"):
        name, held = graded_parts.part(word), ranges[graded_parts.part(word)]
        if name in folds or parts[name].mapped:
            _refused(f"the {word} role's part {name!r} is not one number per cell")
        if not math.isfinite(held.lo) or not math.isfinite(held.hi):
            end = "top" if math.isfinite(held.lo) else "bottom"
            fix = "write `clamp(...)` around its text, rescaled first where it leaves 0 to 1"
            _refused(f"the {word} role's part {name!r} has no derived {end}: {fix}")
        if word == "fitness" and not _in_unit(held):
            runs = f"runs from {_shown(held.lo)} to {_shown(held.hi)}, and a fitness is 0 to 1"
            fix = f"`clamp((text - {_shown(held.lo)}) / {_shown(round(held.hi - held.lo, 9))})`"
            bare = "or a bare `clamp(text)` only where a penalty or a bonus leaves 0 to 1"
            _refused(f"the fitness role's part {name!r} {runs}: write {fix} for its text, {bare}")
        if word != "hit" and held.settled is not None:
            _refused(f"the {word} role's part {name!r} reads {_shown(held.lo)} on every cell")
    if not ranges[graded_parts.hit].binary:
        _refused(f"the hit role's part {graded_parts.hit!r} takes values outside 0 and 1")


def _part_id(
    closure: Mapping[str, CompiledExpression],
    read: frozenset[str],
    bindings: Mapping[str, CellBinding],
    ranking: str | None,
    bound_values: Mapping[str, float],
    labels: tuple[str, ...] | None,
    *,
    named: bool,
) -> dict[str, object]:
    """What a part's closure id hashes (`closure_said`): its closure's texts as Python spells them, its rows'
    revisions, where each binding it reads is bound from (the rank pair, by the row placing it), and the closed set a
    row of it reads replies by."""
    ranked = "backend_rank/2" if ranking is None else f"{ranking}/{FUNCTIONS.get(ranking).revision}"
    held = {b: "unbound" if (row := bound(bindings.values(), b)) is None else row.source for b in read}
    return closure_said(
        {name: ast.unparse(part.tree.body) for name, part in closure.items()},
        {c: FUNCTIONS.get(c).revision for part in closure.values() for c in part.calls},
        {b: ranked if b in _RANK_NAMES else source for b, source in held.items()},
        {a: bound_values.get(a) for part in closure.values() for a in part.closed},
        labels if any(part.calls & _CLOSED_SET_ROWS for part in closure.values()) else None,
        named=named,
    )


def _grader_rows(
    part: str, replies: ReplyRead | None, failed: Mapping[str, str], said: dict[str, object], asks: list[GraderAsk]
) -> dict[str, Callable[..., Any]]:
    """`model` and `score_of` as a grade calls them: `model` reads the reply its request is filed under, never sends
    (J10), and names the request in *asks* (J15); each files its reading under *part* (J21)."""

    def model(name: str, prompt: object, *, provider: str, temperature: float, max_tokens: int | None) -> str:
        request = request_of(name, _text_of(prompt), temperature=temperature, max_tokens=max_tokens)
        key = hash_call(request, provider=provider)
        said["model"] = name
        asks.append(GraderAsk(part, key, request, provider))
        if key in failed or replies is None or (reply := replies(key)) is None:
            raise ReplyAbsentError(failed.get(key) or f"no reply is filed for {part}'s request {key}", key)
        return reply

    def scored(
        reply: object, table: Mapping[str, float], *, pick: str = "first", labels: Mapping[str, str] | None = None
    ) -> float:
        value = score_of(reply, table, pick=pick, labels=labels)
        letter = cast("str", letter_of(cast("str", reply), table, pick))
        said["label"] = (labels or {}).get(letter, letter)
        return value

    return {"model": model, "score_of": scored}


def _model_call(part: CompiledExpression) -> ast.Call:
    """A grader's one `model` call (J7)."""
    return next(
        node
        for node in ast.walk(part.tree)
        if isinstance(node, ast.Call) and FUNCTIONS.get(ast.unparse(node.func)).sends
    )


def _grader_calls(parts: Mapping[str, CompiledExpression]) -> tuple[GraderCall, ...]:
    calls = {name: _model_call(part) for name, part in parts.items() if part.sends}
    return tuple(
        GraderCall(
            part=name,
            model=ast.literal_eval(call.args[0]),
            **{kw.arg: ast.literal_eval(kw.value) for kw in call.keywords if kw.arg is not None},
        )
        for name, call in calls.items()
    )


def grader_calls(texts: Mapping[str, str]) -> tuple[GraderCall, ...]:
    """Each grader's call, by its part, off the map's texts alone (J18): asked before any pipeline resolves (a mint's
    ask, its routes, admission and the free tier), its constants stated (J7)."""
    return _grader_calls(_compiled(texts))


class _Widest(ast.NodeTransformer):
    """A prompt as its widest text: a condition is read as the longest of its sides, and a `tail` whose cut is not
    written as a number as the text whole."""

    def _longest(self, *sides: ast.expr) -> ast.expr:
        none = ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[])
        held: list[ast.expr] = [ast.Lambda(args=none, body=self.visit(side)) for side in sides]
        return ast.Call(func=ast.Name(id=_WIDEST, ctx=ast.Load()), args=held, keywords=[])

    def visit_IfExp(self, node: ast.IfExp) -> ast.expr:
        return self._longest(node.body, node.orelse)

    def visit_BoolOp(self, node: ast.BoolOp) -> ast.expr:
        return self._longest(*node.values)

    def visit_Call(self, node: ast.Call) -> ast.expr:
        self.generic_visit(node)
        cut = [*node.args[1:], *(k.value for k in node.keywords)]
        whole = ast.unparse(node.func) == "tail" and node.args and not all(isinstance(n, ast.Constant) for n in cut)
        return node.args[0] if whole else node


def _prompts(part: CompiledExpression) -> CompiledExpression:
    """The widest text of each prompt a grader's *part* may ask: its call's own, one per item where a generator makes
    it, whatever condition it stands behind."""
    call = _model_call(part)
    prompt, loops = ast.unparse(call.args[1]), (n for n in ast.walk(part.tree) if isinstance(n, ast.GeneratorExp))
    text = f"[{prompt}]"
    if loop := next((g.generators[0] for g in loops if any(n is call for n in ast.walk(g.elt))), None):
        text = f"{_BOUNDED}({prompt} for {ast.unparse(loop.target)} in {ast.unparse(loop.iter)})"
    tree = _NumericOperands().visit(_Widest().visit(ast.parse(text, mode="eval")))
    return part._replace(code=compile(ast.fix_missing_locations(tree), f"<{part.source}>", "eval"))


def _may_ask(
    parts: Mapping[str, CompiledExpression], read_cell: Callable[[MeasuredCell, Mapping[str, str]], _CellRead]
) -> Callable[[MeasuredCell], tuple[GraderAsk, ...]]:
    prompts = {call.part: (call, _prompts(parts[call.part])) for call in _grader_calls(parts)}

    def may_ask(cell: MeasuredCell) -> tuple[GraderAsk, ...]:
        """Each request a part of *cell* still awaiting a reply may send; one no record can state yet is left out."""
        read = read_cell(cell, {})
        out: list[GraderAsk] = []
        for name in prompts.keys() & read.grade.awaits.keys():
            call, stated = prompts[name]
            with suppress(ScoringFormulaError):
                for prompt in cast("list[object]", stated.value(read.record, _CELL)):
                    said = request_of(
                        call.model, _text_of(prompt), temperature=call.temperature, max_tokens=call.max_tokens
                    )
                    out.append(GraderAsk(name, hash_call(said, provider=call.provider), said, call.provider))
        return tuple(sorted(out, key=lambda one: one.part))

    return may_ask


def _text_of(value: object) -> str:
    if not isinstance(value, str):
        raise BindingAbsentError("a model is asked a text")
    return value


type _SpanFiler = Callable[[MeasuredCell, Mapping[str, object]], dict[str, object]]


def _span_filer(part: CompiledExpression, labels: tuple[str, ...] | None) -> _SpanFiler | None:
    """The span a cell files for *part*, of the text its contract rows are handed: the whole reply where one reads it,
    else the one text they read; ``None`` where they read several, or a model's reply."""
    texts: dict[str, tuple[CompiledExpression, list[ContractCall]]] = {}
    for call in _contract_calls((part,)):
        if call.contract.answer is not None and call.text is not None:
            texts.setdefault(call.text.text, (call.text, []))[1].append(call)
    # A closed set is of the bank's golds whole (`closed_calls`).
    reads = [
        (text, reply_reader(sorted({c.row for c in calls}), labels if _whole(calls[0].gold, "label") else None))
        for text, calls in texts.values()
    ]
    text, read = next((r for r in reads if _whole(r[0], "answer")), reads[0] if len(reads) == 1 else (None, None))
    if text is None or read is None or text.sends or text.mapped:
        return None

    def filed(cell: MeasuredCell, record: Mapping[str, object]) -> dict[str, object]:
        if _whole(text, "answer"):
            return {"span": (span := read(cell.predicted)).text, "answer_form": carried_form(cell, span)}
        try:
            span = NO_SPAN if (said := as_text(text.value(record, _CELL))) is None else read(said)
        except ScoringFormulaError:
            span = NO_SPAN
        # One field of a reply is asked no form, so it departs from none.
        return {"span": span.text, "answer_form": "in_form" if span.form == "fell_back" else span.form}

    return filed


class _CellRead(NamedTuple):
    grade: Grade
    record: dict[str, Any]
    asks: tuple[GraderAsk, ...]


def _cell_reader(
    parts: Mapping[str, CompiledExpression],
    texts: Mapping[str, str],
    replies: ReplyRead | None,
    models: Mapping[str, str],
    facts: EvaluatorFacts,
    awaited: frozenset[str],
    rank_of: Callable[[MeasuredCell], tuple[int | None, int] | None] | None,
    rank_under: str,
    filed: frozenset[str],
    nodes: tuple[PipelineNode, ...],
    labels: tuple[str, ...] | None,
) -> Callable[[MeasuredCell, Mapping[str, str]], _CellRead]:
    """Each cell-scope part on one cell, the record its parts were read off, and the calls its graders made. *awaited*
    are the parts over a selection not yet closed, *filed* every part a decision's part reads, every grader and every part
    reading one: a binding a cell lacks leaves such a part unscored there, and any other part absent, a cell it does not
    read. A grader reads its reply off *replies*, or the words its provider failed with (*failed*, by request)."""
    spans = {n: span for n, part in parts.items() if (span := _span_filer(part, labels)) is not None}
    closed = closed_calls(labels)

    def read_cell(cell: MeasuredCell, failed: Mapping[str, str]) -> _CellRead:
        rank = None if cell.errored or rank_of is None else rank_of(cell)
        record = {**cell_record(cell, rank, nodes, facts), **texts}
        values: dict[str, PartValue] = {}
        unscored: dict[str, str] = {}
        readings: dict[str, dict[str, object]] = {}
        awaits: dict[str, str] = {}
        ungraded: set[str] = set()
        asks: list[GraderAsk] = []
        for name, part in parts.items():
            if name in awaited:
                continue
            if cell.errored and not facts.parts[name].reads <= record.keys():
                # A charged error is the configuration's answer: a role's part reads its bottom.
                if cell.charged and name in facts.graded_parts.model_dump().values():
                    values[name] = cast("float", facts.parts[name].lo)
                continue
            if (lost := next((r for r in sorted(part.names & unscored.keys())), None)) is not None:
                unscored[name] = unscored[lost]
                if lost in awaits:
                    awaits[name] = awaits[lost]
                if lost in ungraded:
                    ungraded.add(name)
                continue
            # A grader's part names its model where that model graded the cell, or left the part absent (J21).
            said: dict[str, object] = {}
            bound = closed if name not in models else closed | _grader_rows(name, replies, failed, said, asks)
            try:
                values[name] = part.evaluate({**record, **values}, _CELL, bound)
            except BindingAbsentError as exc:
                if name in filed or isinstance(exc, NonFiniteError):
                    unscored[name] = str(exc)
                    if isinstance(exc, ReplyAbsentError):
                        awaits[name] = exc.key
                    elif "model" in said:
                        ungraded.add(name)
                if name in models and not cell.errored:
                    readings[name] = {"model": models[name]}
                continue
            except ScoringFormulaError as exc:
                if name in filed:
                    raise
                unscored[name] = str(exc)
                continue
            if said:
                readings[name] = said
            if cell.errored:
                continue
            if (span := spans.get(name)) is not None:
                readings.setdefault(name, {}).update(span(cell, {**record, **values}))
            if name == rank_under and rank is not None:
                readings.setdefault(name, {}).update(zip(_RANK_NAMES, rank, strict=True))
        return _CellRead(
            Grade(values, unscored, readings, awaits, frozenset(ungraded)), {**record, **values}, tuple(asks)
        )

    return read_cell


def _row_binder(
    parts: Mapping[str, CompiledExpression],
    pending: Mapping[str, Pending],
    read_cell: Callable[[MeasuredCell, Mapping[str, str]], _CellRead],
    closed: Mapping[str, Callable[..., float]],
) -> Callable[[Sequence[MeasuredCell]], dict[str, tuple[float, int]]]:
    calls = {text: call for part in parts.values() for text, call in part.closed.items() if text in pending}

    def bind_rows(cells: Sequence[MeasuredCell]) -> dict[str, tuple[float, int]]:
        """Each *pending* aggregate over *cells*, the selection's rows, by what it reads: its row's fold of its argument
        on every unerrored cell that carries it. An aggregate no row carries stays pending."""
        records = [read_cell(cell, {}).record for cell in cells if not cell.errored]
        out: dict[str, tuple[float, int]] = {}
        for text, call in calls.items():
            folded = compile_expression(ast.unparse(call.args[0]), source=f"argument of {text!r}")
            read: list[float] = []
            for record in records:
                try:
                    read.append(folded.number(record, "an origin row", closed))
                except BindingAbsentError:
                    continue
            if read:
                out[pending[text].reads] = (float(FUNCTIONS.get(ast.unparse(call.func)).call(read)), len(read))
        return out

    return bind_rows


def _role_closure(config: CampaignConfig, *roles: RoleWord) -> list[CompiledExpression]:
    """Each written part of *roles* and every part it reads, asked before the chain a full compile reads is known."""
    parts = _compiled(config.evaluator)
    named = {config.graded_parts.part(role) for role in roles} & parts.keys()
    return [parts[p] for p in dict.fromkeys(p for name in sorted(named) for p in _closure(name, parts))]


def fitness_rows(config: CampaignConfig) -> tuple[str, ...]:
    """The contract rows the `fitness` role's part and its closure call on the whole reply (`_reply_rows`)."""
    return _reply_rows(_role_closure(config, "fitness"))


def reads_closed_set(config: CampaignConfig) -> bool:
    """Whether the `fitness` role's part or its closure hands a row that reads a closed set (`AnswerContract.equates`)
    the whole reply and the whole label: the set is of the bank's golds whole, none of one field of theirs."""
    calls = _contract_calls(_role_closure(config, "fitness"))
    return any(c.contract.equates and _whole(c.text, "answer") and _whole(c.gold, "label") for c in calls)


def _unbound(texts: Mapping[str, str], graded_parts: GradedParts, bindings: Iterable[CellBinding] = ()) -> Evaluator:
    """*texts* compiled unbound over the core's and *bindings*' table: no bank is held, so the compile is a labelled,
    open one's."""
    table = one_table((*CELL_BINDINGS.values(), *bindings))
    return compile_evaluator(texts, graded_parts, table, verifier_graded=False, labels=None, bound_values={}, nodes=())


def knob_text_reads(texts: Iterable[str], cfg: CampaignConfig) -> dict[str, dict[str, Any]]:
    """E9: what each knob text reads past its own words, by text: the revision past 1 of each row it calls, and the
    closure id, read unbound, of each campaign part it names that no role names (a role's is the campaign's own). A
    text with neither is left out."""
    evaluator = _unbound(cfg.evaluator, cfg.graded_parts)
    roled = frozenset(cfg.graded_parts.model_dump().values())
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


def knob_part_ids(cfg: CampaignConfig) -> dict[str, str]:
    """Each part the knob names, by its closure id read unbound: what an L4 cell's key reads (`cells.py::cell_key`),
    minted before any origin of the cell binds."""
    evaluator = _unbound(cfg.evaluator, cfg.graded_parts)
    return {evaluator.part(role): evaluator.role(role).id for role in get_args(RoleWord)}
