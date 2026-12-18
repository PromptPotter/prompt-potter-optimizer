"""Restricted ``eval`` alone is bypassable: the AST allowlist is the actual boundary."""

import ast
import functools
import itertools
import math
import statistics
from collections.abc import Callable, Iterable, Mapping
from typing import Any, NamedTuple, NoReturn

from promptpotter.application.scoring.formula.functions import bounded, numeric
from promptpotter.application.scoring.formula.matchers import (
    FUNCTIONS,
    backend_rank,
    contract_revisions,
    contract_rows,
    one_reading,
    parsed_formula,
)
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cell_bindings import CELL_BINDINGS, CellBinding, bound, one_table
from promptpotter.domain.fitness_fold import ROW_HEALTH, cell_channels_of
from promptpotter.domain.paired_reading import MeasurandUnit
from promptpotter.domain.scoring import (
    DEFAULT_SCORER_ID,
    PIPELINE_KEYS,
    TURN_SCALAR_KEYS,
    Grade,
    GradedCell,
    MeasuredCell,
    RowGrade,
    Scorer,
    ScoringFormulaError,
    ScoringTermMissingError,
    pending_objective,
)
from promptpotter.domain.scoring_spec import Dial, ScoringSpec, anchored_criterion
from promptpotter.domain.spend import TokenAccount
from promptpotter.shared.errors import OperatorInputError, PayloadInvalidError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.statistics import TWO_VALUES

# The eval's own helpers beside the rows; no formula writes one (the compiler's rewrite does).
_NUMERIC, _BOUNDED = "__numeric__", "__bounded__"
_HELPERS: dict[str, Any] = {_NUMERIC: numeric, _BOUNDED: bounded}
# Every name the eval binds beneath the namespace: a binding named like one is never read.
EVAL_BUILTIN_NAMES: frozenset[str] = frozenset(FUNCTIONS.table) | frozenset(_HELPERS)
assert not (EVAL_BUILTIN_NAMES & CELL_BINDINGS.keys()), "a cell binding is named like a function every formula calls"
# What the namespace binds off the cell itself (`cell_namespace`).
_CELL_NAMES = frozenset(name for name, row in CELL_BINDINGS.items() if row.source == "cell")
_PIPELINE_NAMES = frozenset(name for name, row in CELL_BINDINGS.items() if row.source == "pipeline")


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
    """The sole argument of each call of a row that folds a run (`Function.series`): where a generator may sit."""
    return {
        id(node.args[0])
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords
        if (row := FUNCTIONS.table.get(node.func.id)) is not None and row.series
    }


def _refuse_generator(node: ast.GeneratorExp, runs: set[int], *, source: str) -> None:
    loop = node.generators[0]
    if id(node) not in runs:
        folds = sorted(name for name, row in FUNCTIONS.table.items() if row.series)
        _refused(f"the generator in {source} is no sole argument of {folds}")
    if len(node.generators) > 1 or loop.ifs or loop.is_async:
        _refused(f"the generator in {source} takes one plain `for`")
    if not isinstance(loop.target, ast.Name) or loop.target.id in EVAL_BUILTIN_NAMES | _CELL_NAMES:
        _refused(f"the generator in {source} loops over {ast.unparse(loop.target)!r}, a name already bound")


def _refused(said: str) -> NoReturn:
    raise ScoringFormulaError(f"Scoring formula rejected — {said}.")


def validate_ast(tree: ast.AST, *, source: str) -> None:
    arguments, runs = _arguments(tree), _series_runs(tree)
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
            _refused(f"the list {ast.unparse(node)!r} in {source}; a list of constants only argues a function")
        if isinstance(node, ast.GeneratorExp):
            _refuse_generator(node, runs, source=source)
        if isinstance(node, ast.keyword) and node.arg is None:
            _refused(f"`**{ast.unparse(node.value)}` in {source}; a keyword is named")
        if isinstance(node, ast.Name) and node.id in _HELPERS:
            _refused(f"{node.id!r} in {source} is the evaluator's own")
        # Refused here: at eval a mistyped function reads as a term the record lacks.
        if isinstance(node, ast.Call) and (not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS.table):
            _refused(f"{ast.unparse(node.func)!r} in {source} is none of {sorted(FUNCTIONS.table)}")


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
    body, is neither."""
    loops = [(ast.unparse(g.generators[0].target), g.elt) for g in ast.walk(tree) if isinstance(g, ast.GeneratorExp)]
    looped = {id(n) for target, body in loops for n in ast.walk(body) if isinstance(n, ast.Name) and n.id == target}
    callees = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    read = [
        n for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and id(n) not in looped
    ]
    return frozenset(n.id for n in read if id(n) not in callees), frozenset(n.id for n in read if id(n) in callees)


class CompiledExpression(NamedTuple):
    # The names it reads off the record.
    names: frozenset[str]
    # The rows it calls.
    calls: frozenset[str]
    evaluate: Callable[[dict[str, Any], str], float]


class Range(NamedTuple):
    """What an expression can evaluate to (`derived_range`): its closed value set, and its bounds; ``None`` where the
    walk cannot derive one."""

    value_set: frozenset[float] | None
    lo: float | None
    hi: float | None

    @classmethod
    def of(cls, values: frozenset[float] | None) -> Range:
        return cls(values, min(values), max(values)) if values else _UNKNOWN

    @property
    def two_valued(self) -> bool:
        return self.value_set is not None and self.value_set <= TWO_VALUES


_UNKNOWN = Range(None, None, None)
# The widest finite set the walk carries through an operator; past it, bounds alone.
_SET_CAP = 64
_OPERATORS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
}


def _combined(ranges: list[Range], op: Callable[..., float], *, interval: bool) -> Range:
    """*op* over *ranges*: their sets combined where each is closed and small, else their bounds where *op* is
    monotone over each (`interval`) and every bound is derived."""
    sets = [r.value_set for r in ranges]
    if all(sets) and math.prod(len(v) for v in sets if v) <= _SET_CAP:
        try:
            return Range.of(frozenset(op(*combo) for combo in itertools.product(*(sorted(v) for v in sets if v))))
        except ArithmeticError:
            return _UNKNOWN
    bounds = [(r.lo, r.hi) for r in ranges]
    if not interval or any(lo is None or hi is None for lo, hi in bounds):
        return _UNKNOWN
    corners = [op(*combo) for combo in itertools.product(*bounds)]
    return Range(None, min(corners), max(corners))


def _range(node: ast.expr, value_sets: Mapping[str, frozenset[float] | None]) -> Range:
    if isinstance(node, ast.Constant):
        return Range.of(frozenset({float(node.value)})) if isinstance(node.value, int | float) else _UNKNOWN
    if isinstance(node, ast.Name):
        return Range.of(value_sets.get(node.id))
    if isinstance(node, ast.Compare) or (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not)):
        return Range.of(TWO_VALUES)
    if isinstance(node, ast.UnaryOp):
        sign = -1.0 if isinstance(node.op, ast.USub) else 1.0
        return _combined([_range(node.operand, value_sets)], lambda a: sign * a, interval=True)
    if isinstance(node, ast.BinOp) and (op := _OPERATORS.get(type(node.op))) is not None:
        operands = [_range(node.left, value_sets), _range(node.right, value_sets)]
        return _combined(operands, op, interval=True)
    if isinstance(node, ast.IfExp | ast.BoolOp):
        branches = [node.body, node.orelse] if isinstance(node, ast.IfExp) else node.values
        return _either([_range(b, value_sets) for b in branches])
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)) or node.keywords:
        return _UNKNOWN
    if (row := FUNCTIONS.table.get(node.func.id)) is None:
        return _UNKNOWN
    if row.value_set is not None:
        return Range.of(row.value_set)
    args = [_range(a.elt if isinstance(a, ast.GeneratorExp) else a, value_sets) for a in node.args]
    if node.func.id in ("min", "max") and args:
        if len(args) == 1:
            return args[0]
        return _combined(args, min if node.func.id == "min" else max, interval=True)
    if node.func.id == "average" and args:
        mixed = _either(args)
        return Range(None, mixed.lo, mixed.hi)
    return _UNKNOWN


def _either(ranges: list[Range]) -> Range:
    """One of *ranges*' values."""
    sets = [r.value_set for r in ranges]
    if all(sets):
        return Range.of(frozenset().union(*(v for v in sets if v)))
    los, his = [r.lo for r in ranges], [r.hi for r in ranges]
    lo = None if None in los else min(v for v in los if v is not None)
    hi = None if None in his else max(v for v in his if v is not None)
    return Range(None, lo, hi)


def derived_range(formula: str, value_sets: Mapping[str, frozenset[float] | None]) -> Range:
    """THE walk of what *formula* evaluates to, over each name's declared *value_sets* (a binding's, a judge's) and
    each row's (`Function.value_set`): it carries a closed set through arithmetic and bounds by intervals otherwise."""
    return _range(parsed_formula(formula).body, value_sets)


def unit_of(formula: str, value_sets: Mapping[str, frozenset[float] | None]) -> MeasurandUnit:
    """THE unit rule for every expression's mean: a ``rate`` where its value set is within 0 and 1, or where it is an
    `average` of a value whose set is; else a ``score``."""
    body = parsed_formula(formula).body
    if _range(body, value_sets).two_valued:
        return "rate"
    averaged = isinstance(body, ast.Call) and isinstance(body.func, ast.Name) and body.func.id == "average"
    return (
        "rate"
        if averaged and len(args := body.args) == 1 and _range(_run_of(args[0]), value_sets).two_valued
        else "score"
    )


def _run_of(arg: ast.expr) -> ast.expr:
    return arg.elt if isinstance(arg, ast.GeneratorExp) else arg


# Pure over its two strings, and every read of a campaign's bench or rows compiles its formula.
@functools.lru_cache(maxsize=256)
def compile_expression(formula: str, *, source: str) -> CompiledExpression:
    """A term the record lacks raises ``ScoringTermMissingError``, which a read side reports as *unscorable*.
    A refusal's sentence names the formula by its *source*; its details carry the text."""
    said = {"formula": formula}
    try:
        tree = ast.parse(formula, f"<{source}>", "eval")
        validate_ast(tree, source=source)
        names, calls = _terms(tree)
        numeric = ast.fix_missing_locations(_NumericOperands().visit(tree))
        code = compile(numeric, f"<{source}>", "eval")
    except (SyntaxError, ValueError) as exc:  # ValueError: a null byte
        raise ScoringFormulaError(
            f"Scoring formula rejected — the {source} does not parse: {exc}.", details=said
        ) from exc
    except (RecursionError, MemoryError) as exc:
        nests = f"Scoring formula rejected — the one in {source} nests past what this server parses."
        raise ScoringFormulaError(nests, details=said) from exc

    def _evaluate(namespace: dict[str, Any], subject: str) -> float:
        try:
            # One globals dict, its rows read at each call, so a swapped row is the one called.
            rows = {name: row.call for name, row in FUNCTIONS.table.items()}
            raw = eval(code, {**namespace, "__builtins__": rows | _HELPERS})
        except ScoringTermMissingError:
            raise
        except NameError as exc:
            carried = sorted(namespace)
            raise ScoringTermMissingError(
                f"The {source} names a term {subject} does not carry: {exc}. {subject} carries {carried}.", details=said
            ) from exc
        except Exception as exc:
            raise ScoringFormulaError(
                f"The {source} raised on {subject}: {type(exc).__name__}: {exc}.", details=said
            ) from exc
        try:
            value = float(raw)
        except (TypeError, ValueError) as exc:
            raise ScoringFormulaError(
                f"The {source} returned non-numeric {raw!r} on {subject} — it must evaluate to a number.", details=said
            ) from exc
        if not math.isfinite(value):
            raise ScoringFormulaError(
                f"The {source} evaluated to {value!r} on {subject} — a non-finite "
                "result is missing data (a division by zero, or a term that was never measured), "
                "not a perfect one. Fix the formula or exclude the measurement.",
                details=said,
            )
        return value

    return CompiledExpression(names=names, calls=calls, evaluate=_evaluate)


def _unit(value: float) -> float:
    """Of an evaluation, finite by `compile_expression`: ``min(1.0, nan)`` is 1.0, scoring a ``0/0`` as PERFECT."""
    return max(0.0, min(1.0, value))


_TWO_VALUED = frozenset({0.0, 1.0})


def campaign_bindings(
    connector: Connector,
    observation_keys: Iterable[str],
    judged: Iterable[CellBinding],
    two_valued_observations: frozenset[str],
) -> dict[str, CellBinding]:
    """Every name a campaign's cells bind: the core's rows, its connector's, its pipeline's observations, its judges'.
    A dial reader with no chain passes its connector alone: only the core and a connector declare a dial. Refuses
    (``ValueError``) a name declared twice, one a suffix row or a function holds, and an anchored dial not low. An
    observation named like a `pipeline` row lands on that `PipelineData` field (`_observations`): that row binds it."""
    observed = tuple(
        CellBinding(
            name=key,
            source="observation",
            description="An observation the pipeline's schema maps.",
            value_set=_TWO_VALUED if key in two_valued_observations else None,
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
    refused += [
        f"{row.name!r} is anchored but not lower-is-better: a dial reads it against its origin level"
        for row in own
        if row.dial == "anchored" and row.direction != "low"
    ]
    if refused:
        raise ValueError(f"connector {connector.name!r}: {'; '.join(refused)}.")
    return one_table((*CELL_BINDINGS.values(), *own))


def cell_namespace(facts: MeasuredCell, grade: Grade) -> dict[str, Any]:
    """An absent term stays unbound: a bound 0 would score a measurement nobody took."""
    ns: dict[str, Any] = {"error": facts.error, "predicted": facts.predicted, "ground_truth": facts.ground_truth}
    # Inside a ranking the rank is bound even at ``None``, which ``rr`` scores as a miss.
    if grade.n_candidates is not None:
        ns["ground_truth_rank"] = grade.ground_truth_rank
        ns["n_candidates"] = grade.n_candidates
    if account := TokenAccount.from_step_tokens(facts.pipeline.step_tokens):
        ns["input_tokens"] = account.input
        ns["output_tokens"] = account.output

    terms = facts.pipeline.terms()
    terms.pop("cell_report", None)
    # The connector's report is bound key by key.
    for key, val in {**facts.pipeline.cell_report, **terms}.items():
        if isinstance(val, Mapping) or key not in ns:
            ns[key] = val

    return ns


# Maximal: a thinner probe would under-report and let a real collision through.
_INTRINSIC_PROBE = MeasuredCell.from_wire({"sample_key": "_", "pipeline_data": {"step_tokens": {"_": {}}}})
_RANKED_PROBE = Grade(None, None, None, None, None, None, 0)

assert set(cell_namespace(_INTRINSIC_PROBE, _RANKED_PROBE)) - set(_INTRINSIC_PROBE.pipeline.terms()) == _CELL_NAMES, (
    "the `cell` rows drifted from what cell_namespace binds: a `pipeline_data` key colliding is dropped silently"
)
# `error` is the cell's message; the backend's `PipelineData.error` reaches no formula.
assert _PIPELINE_NAMES == PIPELINE_KEYS - _CELL_NAMES, "the `pipeline` rows drifted from `PipelineData`'s keys"
assert {n for n, row in CELL_BINDINGS.items() if row.source == "turn" and not row.suffix} == TURN_SCALAR_KEYS, (
    "the `turn` rows drifted from the projected turn scalars"
)


def objective_namespace(facts: MeasuredCell, grade: Grade) -> dict[str, Any]:
    """The per-sample side wins every collision: one term never means two things across formulas."""
    health = {name: read(facts) for name, read in ROW_HEALTH.items()}
    return {**cell_channels_of(facts, grade), **health, **cell_namespace(facts, grade)}


_LABEL_TERM = "ground_truth"

# The share of its SOLVED composite a missed cell keeps; `auto_scorer_id` hashes it.
MISS_COST_SHARE = 0.2


def _refuse_label_formula(formula: str, names: frozenset[str], *, source: str) -> None:
    """``label_match`` scores an empty prediction against the empty label as a PERFECT 1.0."""
    if _LABEL_TERM not in names:
        return
    said = f"the {source} {formula!r} compares against {_LABEL_TERM}, but these cells carry no label"
    fix = "score an observation the connector declares, clamped as `max(0.0, min(1.0, <key>))`"
    details = {"formula": formula, "source": source}
    raise OperatorInputError(f"{said}; {fix}.", code="pipeline_config_invalid", details=details)


def compile_scorer(
    per_sample: str | None,
    per_cell: str | None = None,
    *,
    verifier_graded: bool,
    judge_instrument: str | None = None,
    two_valued_names: frozenset[str],
    pending_dials: str | None,
) -> Scorer:
    """``verifier_graded`` has no default: ``False`` would read as armed wherever a caller forgot it.
    ``two_valued_names``: the bindings that take 0 and 1 alone (`derived_range`). Over *pending_dials* (a criterion
    the origin's read has not locked) no cell grades an ``objective``: the criterion is absent, never its base."""
    if not per_sample:
        said = "a scoring formula is required: set ``campaign_config.scoring``"
        raise ScoringFormulaError(f"compile_scorer: {said}; the formula IS the verdict.")

    compiled = compile_expression(per_sample, source="per_sample scoring formula")
    if verifier_graded:
        _refuse_label_formula(per_sample, compiled.names, source="per_sample scoring formula")

    scorer_id = auto_scorer_id(per_sample, per_cell, judge_instrument=judge_instrument)
    rows = contract_rows(per_sample)
    span = one_reading(rows, lambda c: c.answer, "answer span")
    own = one_reading(rows, lambda c: c.ranking, "ranking")
    fields = one_reading(rows, lambda c: c.fields, "field grading")
    # A rank is a position against a LABEL: a labelless cell sits in no ranking.
    ranking = None if verifier_graded else backend_rank if own is None else own

    def _fitness(facts: MeasuredCell, grade: Grade) -> float:
        query = facts.query[:80]
        value = compiled.evaluate(cell_namespace(facts, grade), f"query {query!r}")
        return _unit(value)

    value_sets = dict.fromkeys(two_valued_names, TWO_VALUES)
    unit, two_valued = unit_of(per_sample, value_sets), derived_range(per_sample, value_sets).two_valued
    declared: frozenset[RowGrade] = frozenset({"hit", "fitness"} if two_valued else {"hit"})
    composite = None
    if per_cell:
        composite = compile_expression(per_cell, source="per_cell scoring formula")
        if verifier_graded:
            _refuse_label_formula(per_cell, composite.names, source="per_cell scoring formula")

    def _objective(facts: MeasuredCell, grade: Grade) -> float:
        assert composite is not None
        subject = f"query {facts.query[:80]!r}"
        namespace = objective_namespace(facts, grade)
        charged = _unit(composite.evaluate(namespace, subject))
        solved = _unit(composite.evaluate({**namespace, "fitness": 1.0}, subject))
        # Written as a step from `charged`, so a solved cell returns its composite bit-for-bit.
        return charged + MISS_COST_SHARE * (solved - charged)

    return Scorer(
        id=scorer_id,
        per_cell=per_cell or None,
        fitness_unit=unit,
        # A composite charges a hit its costs: the objective is graded whatever the matcher.
        two_valued=declared | {"objective"} if two_valued and composite is None and not pending_dials else declared,
        terms=frozenset().union(*(c.names | c.calls for c in (compiled, composite) if c is not None)),
        contract_rows=rows,
        span=span,
        ranking=ranking,
        fields=fields,
        fitness=_fitness,
        objective=pending_objective if pending_dials else None if composite is None else _objective,
    )


def auto_scorer_id(per_sample: str | None, per_cell: str | None, *, judge_instrument: str | None) -> str:
    """``per_cell``, the judges and each called matcher's changed contract (`contract_revisions`) are in
    the id: a δ ruler is fit on the grades cached under it."""
    if not per_sample:
        return DEFAULT_SCORER_ID
    formula: dict[str, object] = {
        "per_sample": per_sample,
        "per_cell": per_cell or None,
        "miss_cost_share": MISS_COST_SHARE if per_cell else None,
        "judge": judge_instrument,
    }
    if revisions := contract_revisions(per_sample):
        formula["matchers"] = revisions
    return f"auto_{stable_hash(formula, length=8)}"


# Becomes ``per_cell`` on the read that closes the origin (`application/bench/node_context.py::measure_reference`).
DIALS_KEY = "dials"
# The pick a check-in makes: the per-sample formula is that matcher on the answer and its label.
MATCHER_KEY = "matcher"
SCORING_BLOCK_KEYS = frozenset({"per_sample", "per_cell", DIALS_KEY, MATCHER_KEY})


def _refuse_dials(text: str, why: str, terms: Mapping[str, CellBinding]) -> PayloadInvalidError:
    dialable = sorted(name for name, term in terms.items() if term.dial is not None)
    return OperatorInputError(
        f"the dials {text!r} cannot be read: {why}. Dials are spelled 'term=weight' joined by "
        f"commas, each weight between 0 and 1, over {dialable}.",
        code="pipeline_config_invalid",
        details={"dials": text},
    )


def parse_dials(text: str, terms: Mapping[str, CellBinding]) -> dict[str, float]:
    """Refuses a term no dial can weigh: read as weight 0 it would score an undeclared criterion."""
    weights: dict[str, float] = {}
    for part in filter(None, (p.strip() for p in text.split(","))):
        name, sep, raw = (piece.strip() for piece in part.partition("="))
        term = terms.get(name)
        if not sep or term is None or term.dial is None:
            raise _refuse_dials(text, f"{name!r} is not a term a dial weighs", terms)
        if name in weights:
            raise _refuse_dials(text, f"{name!r} is weighed twice", terms)
        try:
            weight = float(raw)
        except ValueError:
            raise _refuse_dials(text, f"{raw!r} is not a number", terms) from None
        if not 0.0 <= weight <= 1.0:
            raise _refuse_dials(text, f"the weight {weight} on {name!r} is outside 0..1", terms)
        weights[name] = weight
    return weights


def spell_dials(weights: Mapping[str, float], terms: Mapping[str, CellBinding]) -> str:
    """Vocabulary order, a zero dial dropped: two declarations of one criterion are one string."""
    return ",".join(f"{name}={weights[name]}" for name in terms if weights.get(name))


def origin_anchors(rows: Iterable[GradedCell], terms: Mapping[str, CellBinding]) -> dict[str, float]:
    """The MEDIAN, so one runaway cell cannot lift the anchor out of reach of every other."""
    carried: dict[str, list[float]] = {}
    for cell in rows:
        if cell.facts.errored:
            continue
        for name, value in cell_channels_of(cell.facts, cell.grade).items():
            if (term := terms.get(name)) is not None and term.dial == "anchored":
                carried.setdefault(name, []).append(value)
    levels = {name: statistics.median(values) for name, values in carried.items()}
    return {name: round(level, 6) for name, level in levels.items() if level > 0.0}


def realize_dials(weights: Mapping[str, float], anchors: Mapping[str, float], terms: Mapping[str, CellBinding]) -> str:
    dials: dict[str, Dial] = {}
    for name, weight in weights.items():
        if not weight:
            continue
        term = terms[name]
        if term.dial != "anchored":
            dials[name] = Dial(weight, rewards=term.direction == "high")
            continue
        if name not in anchors:
            said = f"the dial on {name!r} reads against nothing: the origin measured none above 0"
            raise OperatorInputError(said, code="pipeline_config_invalid", details={"term": name})
        dials[name] = Dial(weight, anchors[name])
    return anchored_criterion(dials)


def split_scoring_block(block: str | dict[str, str] | None, *, judge_instrument: str | None) -> ScoringSpec:
    if isinstance(block, dict):
        if unknown := sorted(set(block) - SCORING_BLOCK_KEYS):
            said = f"the scoring block names {unknown}; it carries {sorted(SCORING_BLOCK_KEYS)}"
            raise ScoringFormulaError(f"{said}, and 'id' is derived.")
        if DIALS_KEY in block and "per_cell" in block:
            said = f"the scoring block carries both '{DIALS_KEY}' and 'per_cell'"
            raise ScoringFormulaError(f"{said}: dials declare the composite, so two criteria.")
        if (matcher := block.get(MATCHER_KEY)) is not None:
            stated = sorted(name for name, row in FUNCTIONS.table.items() if row.contract is not None)
            if "per_sample" in block or matcher not in stated:
                said = f"campaign scoring block's matcher {matcher!r} is none of {stated}"
                raise ScoringFormulaError(f"{said}, beside no 'per_sample'.")
            block = {**block, "per_sample": f"{matcher}(predicted, ground_truth)"}
        per_sample = block.get("per_sample")
        # Dials not yet locked grade correctness alone, which is all an unmeasured origin has, and no objective.
        per_cell = block.get("per_cell")
        scorer_id = auto_scorer_id(per_sample, per_cell, judge_instrument=judge_instrument)
        return ScoringSpec(per_sample, per_cell, scorer_id, block.get(DIALS_KEY))
    if isinstance(block, str) and block:
        return ScoringSpec(block, None, auto_scorer_id(block, None, judge_instrument=judge_instrument), None)
    return ScoringSpec(None, None, DEFAULT_SCORER_ID, None)


def scoring_contract_rows(cfg: CampaignConfig) -> tuple[str, ...]:
    """The contract rows *cfg*'s per-sample formula calls (`contract_rows`)."""
    return contract_rows(split_scoring_block(cfg.scoring, judge_instrument=None).per_sample)


def scoring_revisions(cfg: CampaignConfig) -> dict[str, int]:
    return contract_revisions(split_scoring_block(cfg.scoring, judge_instrument=None).per_sample)
