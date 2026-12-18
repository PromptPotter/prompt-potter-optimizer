"""ev0: a throwaway staged compile of the evaluator plan's § 2 language, run over banked offline legs.

Read-only over the tree: it imports today's engine to READ (matchers, builtins, the cell's fields, today's
scorer for comparison, the judge's rubric and cache key) and never writes outside stdout. No send: `model`
reads the leg's filed reply cache and nothing else.

    .venv/bin/python ev0/proof.py <legs root, e.g. .gate_cache/legs/full>
"""

import ast
import glob
import hashlib
import json
import math
import operator
import re
import statistics
import sys
import traceback
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from promptpotter.application.scoring.formula.compiler import (
    _ALLOWED_AST_NODES,
    MISS_COST_SHARE,
    SAFE_BUILTINS,
    _numeric,
    compile_scorer,
    objective_namespace,
)
from promptpotter.application.scoring.formula.matchers import MATCHERS
from promptpotter.application.scoring.judges import simpleqa
from promptpotter.application.scoring.judges.call import judge_answer, judge_question
from promptpotter.domain.crowning_bar import BarSubject, CrowningBar
from promptpotter.domain.judges import JudgeStage
from promptpotter.domain.scoring import Grade, MeasuredCell
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.reuse_cache import hash_call
from promptpotter.shared.statistics import discordant_counts, holm_adjusted, paired_mean_t, sign_test_p

OUT: list[str] = []


def say(*parts: object) -> None:
    line = " ".join(str(p) for p in parts)
    OUT.append(line)
    print(line)


# ---------------------------------------------------------------------------------------------------------------
# The language: today's allowlist plus exactly the plan's § 2 list.
# ---------------------------------------------------------------------------------------------------------------

# Lists and dicts (constant-only), one bounded generator (GeneratorExp + its comprehension + the Store its
# target binds). No Lambda, Attribute, Subscript, Starred, JoinedStr, comprehension `if`.
ADDED_NODES: tuple[type[ast.AST], ...] = (ast.List, ast.Dict, ast.GeneratorExp, ast.comprehension, ast.Store)
ALLOWED = _ALLOWED_AST_NODES | frozenset(ADDED_NODES)
GENERATOR_CAP = 64


class Absent:
    """The one sentinel: a field its row lacks, a failed model call, an unbound `at`."""

    def __repr__(self) -> str:
        return "ABSENT"


ABSENT = Absent()


class TermMissing(Exception):
    pass


@dataclass(frozen=True)
class Function:
    """A row of the function table. `time` places the call: cell (pure, per cell), rows (an aggregate at
    decide time, its column arguments passed as names), call (a model), bind (`at`)."""

    name: str
    run: Callable[..., Any]
    time: str = "cell"
    origin: str = "plan"  # plan | builtin | matcher | added


FUNCTIONS: dict[str, Function] = {}


def row(name: str, time: str = "cell", origin: str = "plan") -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def put(fn: Callable[..., Any]) -> Callable[..., Any]:
        FUNCTIONS[name] = Function(name, fn, time, origin)
        return fn

    return put


# Today's arithmetic builtins, as they are.
for _name, _fn in SAFE_BUILTINS["__builtins__"].items():
    FUNCTIONS[_name] = Function(_name, _fn, "cell", "builtin")
# Today's matcher rows, as they are (read, never copied).
for _name, _m in MATCHERS.table.items():
    FUNCTIONS[_name] = Function(_name, _m.score, "cell", "matcher")


@row("clamp")
def _clamp(value: object) -> float:
    """`compile_expression`'s refusal of a non-finite value, then `_unit`, in that order."""
    v = float(value)  # type: ignore[arg-type]
    if not math.isfinite(v):
        raise ValueError(f"clamp of non-finite {v!r}")
    return max(0.0, min(1.0, v))


_RENDER_SLOT = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


@row("render")
def _render(template: str, **values: object) -> str:
    """Substitutes `{name}` and nothing else, never `str.format`; a slot it is not handed refuses."""

    def put(m: re.Match[str]) -> str:
        if m.group(1) not in values:
            raise ValueError(f"render: no value for {{{m.group(1)}}}")
        return str(values[m.group(1)])

    return _RENDER_SLOT.sub(put, template)


@row("score_of")
def _score_of(text: object, table: Mapping[str, float]) -> object:
    """The number of the first key standing as a word of its own in the upper-cased reply; absent where none does."""
    if text is ABSENT:
        return ABSENT
    keys = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    found = re.search(rf"\b({keys})\b", str(text).upper())
    return ABSENT if found is None else table[found.group(1)]


# ---- rows-time aggregates: generic over columns, row sets, references and numbers --------------------------


@dataclass
class RowSet:
    """An arm's rows as `{sample key: column reader}` in walk order, or a banked column for a bound reference."""

    cells: dict[str, Callable[[str], object]] = field(default_factory=dict)
    banked: dict[str, dict[str, float]] = field(default_factory=dict)

    def column(self, name: str, keys: list[str] | None = None) -> dict[str, float]:
        if name in self.banked:
            col = self.banked[name]
            return {k: col[k] for k in (col if keys is None else [k for k in col if k in keys])}
        out: dict[str, float] = {}
        for key, read in self.cells.items():
            if keys is not None and key not in keys:
                continue
            v = read(name)
            if v is not ABSENT:  # aggregates skip the absent
                out[key] = v  # type: ignore[assignment]
        return out


def _shared(a: Mapping[str, float], b: Mapping[str, float]) -> list[str]:
    return [k for k in a if k in b]


def _mean_on(col: Mapping[str, float], keys: list[str]) -> float:
    return sum(col[k] for k in keys) / len(keys)


@row("lift", "rows")
def _lift(scope: "DecideScope", column: str, over: str, rows: str | None = None) -> object:
    """Mean of *column* on this arm minus on *over*, over the cells both hold (in *over*'s order, as
    `minibatch_improves` reads), within the named row set where one is named."""
    keys = None if rows is None else scope.rowset(rows)
    ref = scope.ref(over).column(column, keys)
    own = scope.own.column(column, keys)
    shared = _shared(ref, own)
    if not shared:
        return ABSENT
    return _mean_on(own, shared) - _mean_on(ref, shared)


@row("wins", "rows")
def _wins(scope: "DecideScope", column: str, over: str) -> int:
    """Cells where this arm's *column* stands above *over*'s, on the cells both hold."""
    own, ref = scope.own.column(column), scope.ref(over).column(column)
    shared = _shared(own, ref)
    return discordant_counts([own[k] for k in shared], [ref[k] for k in shared])[0]


@row("losses", "rows", origin="added")
def _losses(scope: "DecideScope", column: str, over: str) -> int:
    own, ref = scope.own.column(column), scope.ref(over).column(column)
    shared = _shared(own, ref)
    return discordant_counts([own[k] for k in shared], [ref[k] for k in shared])[1]


def _sign_p(own: Mapping[str, float], ref: Mapping[str, float]) -> tuple[float, int, int]:
    shared = _shared(own, ref)
    w, l = discordant_counts([own[k] for k in shared], [ref[k] for k in shared])
    return sign_test_p(w, l), w, l


@row("sign_test", "rows")
def _sign_test(scope: "DecideScope", column: str, over: str, among: str, alpha: float) -> bool:
    """This arm's exact one-sided sign test over *over* on the cells both hold, Holm-corrected across itself
    and *among* (its family), passing at or under *alpha*, and only on more wins than losses."""
    family = {scope.arm: scope.own, **scope.field(among)}
    ref = scope.ref(over).column(column)
    readings = {k: _sign_p(rs.column(column), ref) for k, rs in family.items()}
    adjusted = dict(zip(readings, holm_adjusted([p for p, _, _ in readings.values()]), strict=True))
    _, w, l = readings[scope.arm]
    return adjusted[scope.arm] <= alpha and w > l


@row("outscored", "rows", origin="added")
def _outscored(scope: "DecideScope", column: str, by: str, alpha: float) -> int:
    """How many of *by* score above this arm on *column* by a one-sided paired t over the cells both hold
    (in this arm's order), at p < *alpha*; a member sharing under two cells is not tested."""
    own = scope.own.column(column)
    n = 0
    for rival in scope.field(by).values():
        col = rival.column(column)
        shared = _shared(own, col)
        p = paired_mean_t([col[k] for k in shared], [own[k] for k in shared], tail="greater")[3]
        if p is not None and p < alpha:
            n += 1
    return n


# Aggregates a bind reads over a moment's rows (`at(start, max(target_prompt_chars))`): inside `at`, a
# one-column call of these names is the aggregate, outside it the builtin.
AGGREGATES: dict[str, Callable[[list[float]], float]] = {
    "max": max,
    "min": min,
    "mean": statistics.fmean,
    "median": statistics.median,
}
for _agg in ("mean", "median"):
    FUNCTIONS[_agg] = Function(_agg, AGGREGATES[_agg], "rows", "plan")


# ---- call time: `model`, reading filed replies only --------------------------------------------------------


@dataclass
class ReplyBank:
    root: Path
    reads: int = 0
    misses: int = 0
    sends: int = 0  # never moves: there is no send path in this file

    def read(self, model: str, prompt: str, provider: str, temperature: float, max_tokens: int) -> object:
        """The key `call.py::ask` builds (`_request` + `hash_call`), read off the leg's `judge_reuse`."""
        stage = JudgeStage(role="grade", provider=provider, model=model, temperature=temperature, max_tokens=max_tokens)
        request = ChatRequest(
            messages=[{"role": "user", "content": prompt}],
            model=stage.model,
            temperature=stage.temperature,
            max_tokens=stage.max_tokens,
        )
        key = hash_call(request, provider=provider)
        path = self.root / f"{key}.json"
        self.reads += 1
        if not path.is_file():
            self.misses += 1
            return ABSENT
        return json.loads(path.read_text(encoding="utf-8")).get("content") or ""


BANK: ReplyBank | None = None


@row("model", "call")
def _model(name: str, prompt: str, *, provider: str, temperature: float, max_tokens: int) -> object:
    assert BANK is not None, "no reply bank bound: this proof never sends"
    return BANK.read(name, prompt, provider, temperature, max_tokens)


# ---------------------------------------------------------------------------------------------------------------
# Compile: parse, validate against the grammar, place each call by its function's time.
# ---------------------------------------------------------------------------------------------------------------


class Refused(Exception):
    pass


def _string_ok(node: ast.Constant, parents: dict[int, ast.AST]) -> bool:
    """A string argues a table function: directly, or as a key or value of a constant dict / list that does."""
    up = parents.get(id(node))
    while isinstance(up, ast.Dict | ast.List):
        up = parents.get(id(up))
    if isinstance(up, ast.keyword):
        up = parents.get(id(up))
    return isinstance(up, ast.Call)


def _constant_only(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub | ast.UAdd):
        return isinstance(node.operand, ast.Constant)
    return False


def validate(text: str, source: str) -> ast.Expression:
    tree = ast.parse(text, f"<{source}>", "eval")
    parents = {id(child): node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    generators = 0
    for node in ast.walk(tree):
        if type(node) not in ALLOWED:
            raise Refused(f"{source}: disallowed syntax {type(node).__name__}")
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and not _string_ok(node, parents):
            raise Refused(f"{source}: the string {node.value!r} argues no function")
        if isinstance(node, ast.Constant) and not (node.value is None or isinstance(node.value, int | float | str)):
            raise Refused(f"{source}: constant {node.value!r}")
        if isinstance(node, ast.List) and not all(_constant_only(e) for e in node.elts):
            raise Refused(f"{source}: a list holds only constants")
        if isinstance(node, ast.Dict) and not all(
            k is not None and _constant_only(k) and _constant_only(v) for k, v in zip(node.keys, node.values)
        ):
            raise Refused(f"{source}: a dict holds only constants")
        if isinstance(node, ast.GeneratorExp):
            generators += 1
            (gen,) = node.generators if len(node.generators) == 1 else (None,)
            if gen is None or gen.ifs or gen.is_async or not isinstance(gen.target, ast.Name):
                raise Refused(f"{source}: a generator is one plain `for name in f(...)`")
            if not (isinstance(gen.iter, ast.Call) and isinstance(gen.iter.func, ast.Name) and gen.iter.func.id in FUNCTIONS):
                raise Refused(f"{source}: a generator runs over a function's finite result")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in (*FUNCTIONS, "at"):
                raise Refused(f"{source}: {ast.unparse(node.func)!r} is no function in the table")
    if generators > 1:
        raise Refused(f"{source}: one bounded generator at most")
    return tree


# ---------------------------------------------------------------------------------------------------------------
# Evaluate: one map of parts; each name evaluated once per cell.
# ---------------------------------------------------------------------------------------------------------------

_BINOPS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_CMPS: dict[type[ast.cmpop], Callable[[Any, Any], bool]] = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}


@dataclass
class DecideScope:
    """What a decide-time reader hands an expression: whose rows, the named references, row sets and field."""

    arm: str
    own: RowSet
    refs: dict[str, RowSet] = field(default_factory=dict)
    rowsets: dict[str, list[str]] = field(default_factory=dict)
    fields: dict[str, dict[str, RowSet]] = field(default_factory=dict)

    def ref(self, name: str) -> RowSet:
        return self.refs[name]

    def rowset(self, name: str) -> list[str]:
        return self.rowsets[name]

    def field(self, name: str) -> dict[str, RowSet]:
        return self.fields[name]


class Evaluator:
    """A compiled map `{name: expression}` (a part may be a text). Cell time reads one cell's fields."""

    def __init__(self, parts: Mapping[str, str], texts: Mapping[str, str] | None = None) -> None:
        self.texts = dict(texts or {})
        self.trees = {name: validate(text, name) for name, text in parts.items()}
        self.source = dict(parts)
        self.bound: dict[str, object] = {}  # at(moment, expr) -> value, filed once by its reader

    def called(self, name: str) -> list[str]:
        return sorted({n.func.id for n in ast.walk(self.trees[name]) if isinstance(n, ast.Call)})  # type: ignore[union-attr]

    # -- cell time
    def cell(self, fields: Mapping[str, object]) -> Callable[[str], object]:
        memo: dict[str, object] = {}

        def read(name: str) -> object:
            if name in memo:
                return memo[name]
            if name in self.trees:
                try:
                    value = self._eval(self.trees[name].body, fields, read, None)
                except TermMissing:
                    value = ABSENT
            elif name in self.texts:
                value = self.texts[name]
            else:
                value = fields.get(name, ABSENT)
            memo[name] = value
            return value

        return read

    # -- decide time
    def decide(self, name: str, scope: DecideScope) -> object:
        return self._eval(self.trees[name].body, {}, lambda n: (_ for _ in ()).throw(TermMissing(n)), scope)

    def bind(self, text: str, value: object) -> None:
        self.bound[text] = value

    def _eval(self, node: ast.AST, fields: Mapping[str, object], read: Callable[[str], object], scope: DecideScope | None) -> Any:
        ev = lambda n: self._eval(n, fields, read, scope)  # noqa: E731
        match node:
            case ast.Constant(value=v):
                return v
            case ast.Name(id=n):
                v = read(n)
                if v is ABSENT:
                    raise TermMissing(n)
                return v
            case ast.BinOp(left=l, op=op, right=r):
                a, b = _numeric(ev(l)), _numeric(ev(r))
                if isinstance(op, ast.Pow):
                    return FUNCTIONS["pow"].run(a, b)
                return _BINOPS[type(op)](a, b)
            case ast.UnaryOp(op=ast.Not(), operand=o):
                return not ev(o)
            case ast.UnaryOp(op=ast.USub(), operand=o):
                return -_numeric(ev(o))
            case ast.UnaryOp(op=ast.UAdd(), operand=o):
                return +_numeric(ev(o))
            case ast.BoolOp(op=ast.And(), values=vs):
                out: Any = True
                for v in vs:
                    out = ev(v)
                    if not out:
                        return out
                return out
            case ast.BoolOp(op=ast.Or(), values=vs):
                out = False
                for v in vs:
                    out = ev(v)
                    if out:
                        return out
                return out
            case ast.Compare(left=l, ops=ops, comparators=cs):
                left = ev(l)
                for op, c in zip(ops, cs, strict=True):
                    right = ev(c)
                    if not _CMPS[type(op)](left, right):
                        return False
                    left = right
                return True
            case ast.IfExp(test=t, body=b, orelse=o):
                return ev(b) if ev(t) else ev(o)
            case ast.List(elts=es):
                return [ev(e) for e in es]
            case ast.Dict(keys=ks, values=vs):
                return {ev(k): ev(v) for k, v in zip(ks, vs, strict=True)}  # type: ignore[arg-type]
            case ast.GeneratorExp(elt=elt, generators=[gen]):
                items = list(ev(gen.iter))[:GENERATOR_CAP]
                name = gen.target.id  # type: ignore[attr-defined]
                return [self._eval(elt, {**fields, name: item}, lambda n, i=item: i if n == name else read(n), scope) for item in items]
            case ast.Call(func=ast.Name(id="at"), args=[ast.Name(id=moment), inner], keywords=[]):
                key = f"at({moment}, {ast.unparse(inner)})"
                if key not in self.bound:
                    raise TermMissing(key)  # an unbound `at` is absent
                return self.bound[key]
            case ast.Call(func=ast.Name(id=fn), args=args, keywords=kws):
                row_ = FUNCTIONS[fn]
                if row_.time == "rows":
                    assert scope is not None, f"{fn} is an aggregate: it runs at decide time"
                    pos = [a.id if isinstance(a, ast.Name) else ev(a) for a in args]
                    kw = {k.arg: (k.value.id if isinstance(k.value, ast.Name) else ev(k.value)) for k in kws}
                    return row_.run(scope, *pos, **kw)
                pos = [ev(a) for a in args]
                kw = {k.arg: ev(k.value) for k in kws}
                if any(v is ABSENT for v in (*pos, *kw.values())) and fn != "score_of":
                    raise TermMissing(fn)
                return row_.run(*pos, **kw)
        raise Refused(f"no evaluation for {type(node).__name__}")


def bind_at(ev: Evaluator, moment: str, inner: str, rows: list[Callable[[str], object]]) -> object:
    """`at(moment, agg(column))`, evaluated once over the moment's rows by its reader."""
    tree = ast.parse(inner, mode="eval").body
    assert isinstance(tree, ast.Call) and isinstance(tree.func, ast.Name) and len(tree.args) == 1
    column = tree.args[0].id  # type: ignore[attr-defined]
    values = [v for r in rows if (v := r(column)) is not ABSENT]
    value = AGGREGATES[tree.func.id](values) if values else ABSENT
    ev.bind(f"at({moment}, {inner})", value)
    return value


# ---------------------------------------------------------------------------------------------------------------
# Reading the legs
# ---------------------------------------------------------------------------------------------------------------


def one(pattern: str) -> Path:
    found = sorted(glob.glob(pattern))
    assert len(found) == 1, (pattern, found)
    return Path(found[0])


def ledger(home: Path) -> list[dict[str, Any]]:
    path = one(str(home / "data/projects/default/campaigns/*/cycles/*/.runtime/cycle_events.jsonl"))
    say("  read", path)
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def archive(home: Path) -> dict[str, dict[str, Any]]:
    """Every archive cell line by its `answer` address."""
    out: dict[str, dict[str, Any]] = {}
    paths = sorted(glob.glob(str(home / "data/projects/default/measurements/cells/*.jsonl")))
    for p in paths:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                out[d["answer"]] = d
    say("  read", len(paths), "archive cell files under", home / "data/projects/default/measurements/cells")
    return out


def fields_of(facts: MeasuredCell) -> dict[str, object]:
    """The cell's fields: what today's namespace binds off the record, less the callables and the grade's own
    names, plus `question` as the judge path reads it (`call.py::judge_question`)."""
    blank = Grade(None, None, None, None, None, None, None)
    ns = {k: v for k, v in objective_namespace(facts, blank).items() if not callable(v)}
    for graded in ("fitness", "objective"):
        ns.pop(graded, None)
    ns["question"] = judge_question(facts)
    return ns


def cell_of(record: dict[str, Any], cells: Mapping[str, dict[str, Any]]) -> MeasuredCell:
    """The ledger's row joined to its archive line by address: the archive carries what the ledger trims."""
    filed = cells.get(record["result"].get("answer") or "")
    return MeasuredCell.from_wire(filed if filed is not None else record["result"])


# ---------------------------------------------------------------------------------------------------------------
# Check 1
# ---------------------------------------------------------------------------------------------------------------


def substitute_fitness(text: str) -> str:
    """C1: C with `fitness := 1` by AST substitution (the float today's `{**namespace, "fitness": 1.0}` binds)."""

    class Sub(ast.NodeTransformer):
        def visit_Name(self, node: ast.Name) -> ast.AST:
            return ast.copy_location(ast.Constant(1.0), node) if node.id == "fitness" else node

    return ast.unparse(Sub().visit(ast.parse(text, mode="eval")))


def parts_of(per_sample: str, per_cell: str) -> dict[str, str]:
    c1 = substitute_fitness(per_cell)
    return {
        "fitness": f"clamp({per_sample})",
        "objective": f"clamp({per_cell}) + {MISS_COST_SHARE!r} * (clamp({c1}) - clamp({per_cell}))",
    }


def check1(legs: Path) -> tuple[bool, str]:
    say("\n=== CHECK 1: both shipped blocks grade a banked sheet bit-equal ===")
    home = one(str(legs / "potter/*/potter/warm"))
    records = [r for r in ledger(home) if r.get("record_type") == "sample_scored" and r["round"] in (0, 1)]
    cells = archive(home)
    fold_path = one(str(home / "data/projects/default/measurements/sample_folds/*.jsonl"))
    say("  read", fold_path)
    folds: dict[tuple[str, str], float] = {}
    for line in fold_path.read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        for key, objective, _prov in d["graded"]:
            folds[(d["config_key"], key)] = objective
    filed_block = records[0]["result"].get("grading") or cells[records[0]["result"]["answer"]]["grading"]
    say("  the leg filed under scoring block:", json.dumps(filed_block["scoring"]))

    family_ps = "label_match(predicted, ground_truth)"
    family_pc = "fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))"
    assert filed_block["scoring"] == {"per_sample": family_ps, "per_cell": family_pc}, "the leg files another block"
    default_ps = "label_match(predicted, ground_truth)"
    # compile_scorer gives a block with no per_cell the per-cell line `Scorer.cell_formula` = CRITERION_BASE.
    today_default = compile_scorer(default_ps, None, verifier_graded=False, two_valued_terms=frozenset())
    default_pc_line = today_default.cell_formula
    say("  default block's per-cell line, read off compile_scorer:", repr(default_pc_line))

    blocks = {
        "family (justlogic/family.yaml)": (family_ps, family_pc, parts_of(family_ps, family_pc), True),
        "default (defaults.yaml), by the landing rule": (default_ps, None, parts_of(default_ps, default_pc_line), False),
        "default (defaults.yaml), objective: fitness": (
            default_ps,
            None,
            {"fitness": f"clamp({default_ps})", "objective": "fitness"},
            False,
        ),
    }
    verdict: dict[str, bool] = {}
    first_bad: dict[str, str] = {}
    for label, (ps, pc, parts, filed) in blocks.items():
        ev = Evaluator(parts)
        today = compile_scorer(ps, pc, verifier_graded=False, two_valued_terms=frozenset())
        say(f"\n  block {label}")
        for name, text in parts.items():
            say(f"    {name}: {text}    # calls {ev.called(name)}")
        n = eq_b = eq_a = eq_fold = errored = 0
        for rec in records:
            facts = cell_of(rec, cells)
            if facts.errored:
                errored += 1
            read = ev.cell(fields_of(facts))
            mine = (read("fitness"), read("objective"))
            g = today.grade(facts).grade
            n += 1
            ok_b = mine == (g.fitness, g.objective) and all(type(v) is float for v in mine)
            eq_b += ok_b
            if not ok_b and label not in first_bad:
                first_bad[label] = f"(b) {rec['result']['sample_key']} r{rec['round']}: parts {mine} vs compile_scorer {(g.fitness, g.objective)}"
            if filed:
                res = rec["result"]
                ok_a = mine == (res["fitness"], res["objective"])
                eq_a += ok_a
                fk = (rec["result"]["answer"].split(".")[0], res["sample_key"])
                eq_fold += fk in folds and folds[fk] == mine[1]
                if not ok_a and label not in first_bad:
                    first_bad[label] = f"(a) {res['sample_key']} r{rec['round']}: parts {mine} vs filed {(res['fitness'], res['objective'])}"
        say(f"    cells compared {n} (rounds 0 and 1, errored {errored}); (b) == compile_scorer: {eq_b}/{n}")
        if filed:
            say(f"    (a) == the ledger's filed fitness+objective: {eq_a}/{n}; objective == sample_folds' graded: {eq_fold}/{n}")
        say("    first unequal:", first_bad.get(label, "none"))
        verdict[label] = eq_b == n and (not filed or (eq_a == n and eq_fold == n))
    fam = verdict["family (justlogic/family.yaml)"]
    rule = verdict["default (defaults.yaml), by the landing rule"]
    if fam and rule:
        return True, ""
    if fam and not rule:
        return False, (
            "the landing rule applied to the default block's per-cell line `fitness` charges a miss "
            f"{MISS_COST_SHARE} where compile_scorer grades objective = fitness, so the default block needs "
            "`objective: fitness`, not the rule."
        )
    return False, "the family block's parts differ from the filed or compiled grade: " + first_bad.get(
        "family (justlogic/family.yaml)", "?"
    )


# ---------------------------------------------------------------------------------------------------------------
# Check 2
# ---------------------------------------------------------------------------------------------------------------

LETTER_TABLE = ["A", "a", " B\n", "A.", "The answer is A", "C, because B", "", "D", "AB", "CORRECT", "(B)"]


def check2(legs: Path) -> tuple[bool, str]:
    global BANK
    say("\n=== CHECK 2: the simpleqa judge as an expression, re-derived from filed replies ===")
    home = one(str(legs / "potter/*/potter/capped-graded"))
    reuse = home / "data/projects/default/judge_reuse"
    say("  reply source: the leg's reply cache on disk,", reuse, f"({len(list(reuse.glob('*.json')))} replies)")
    BANK = ReplyBank(reuse)
    letter_map = {letter: simpleqa._LABEL_TO_SCORE[label] for letter, label in simpleqa._LETTER_TO_LABEL.items()}
    judged = (
        'score_of(model("openai/gpt-oss-120b", render(simpleqa_rubric, question=question, target=ground_truth, '
        'predicted_answer=predicted), provider="groq", temperature=0.0, max_tokens=16), '
        + "{" + ", ".join(f"{k!r}: {v!r}" for k, v in letter_map.items()).replace("'", '"') + "})"
    )
    rubric = simpleqa.SIMPLEQA.rubric
    ev = Evaluator({"judged": judged}, texts={"simpleqa_rubric": rubric})
    say("  judged:", judged, f"   # calls {ev.called('judged')}; simpleqa_rubric = `SIMPLEQA.rubric` ({len(rubric)} chars)")
    cells = archive(home)
    rows = [d for d in cells.values() if "graded" in (d.get("grading") or {}).get("judges", {})]
    say(f"  cells laid under the judge: {len(rows)} of {len(cells)}")
    n = eq_score = eq_hash = absent_filed = errored = errored_absent = 0
    first_bad = ""
    say("  sample_key        cfg       sha(render)  sha(format)  reply  expr  filed")
    for d in rows:
        facts = MeasuredCell.from_wire(d)
        filed = (d.get("pipeline_data") or {}).get("graded", ABSENT)
        if facts.errored:
            # An errored row is graded by the row rule (`GradedCell.of`), never a formula: no judge reads it.
            errored += 1
            errored_absent += filed is ABSENT
            say(f"  {d['sample_key']}  {d['config_key'][:8]}  errored row ({str(d.get('error'))[:60]!r}); filed graded {filed!r}")
            continue
        read = ev.cell(fields_of(facts))
        answer = judge_answer(facts)
        if answer is None:
            absent_filed += filed is ABSENT
            continue
        h_render = hashlib.sha256(_render(rubric, question=read("question"), target=facts.ground_truth, predicted_answer=facts.predicted).encode()).hexdigest()[:10]
        h_format = hashlib.sha256(rubric.format(question=judge_question(facts), target=facts.ground_truth, predicted_answer=answer).encode()).hexdigest()[:10]
        before = BANK.reads
        score = read("judged")
        reply = "?" if BANK.reads == before else "(read)"
        n += 1
        eq_hash += h_render == h_format
        eq_score += score == filed and type(score) is type(filed)
        if (score != filed or h_render != h_format) and not first_bad:
            first_bad = f"{d['sample_key']}: expr {score!r} filed {filed!r}, hashes {h_render}/{h_format}"
        say(f"  {d['sample_key']}  {d['config_key'][:8]}  {h_render}   {h_format}   {reply:6} {score!r:5} {filed!r}")
    say(f"  judged cells {n}; prompt hashes equal {eq_hash}/{n}; scores equal {eq_score}/{n}; replies read {BANK.reads}, "
        f"missing {BANK.misses}; sends {BANK.sends}; no-answer cells {absent_filed} (filed absent); "
        f"errored rows {errored} (filed absent {errored_absent})")
    say("  first disagreement:", first_bad or "none")

    say("\n  the letter map apart from the leg: score_of(reply, map) beside _LABEL_TO_SCORE[_parse(reply)]")
    table_ok = 0
    for reply in LETTER_TABLE:
        mine = _score_of(reply, letter_map)
        label = simpleqa._parse(reply)
        today = ABSENT if label is None else simpleqa._LABEL_TO_SCORE[label]
        same = (mine is ABSENT and today is ABSENT) or mine == today
        table_ok += same
        say(f"    {reply!r:20} score_of={mine!r:7} today={today!r:7} {'==' if same else 'DIFFERS'}")
    say(f"  letter-map rows equal: {table_ok}/{len(LETTER_TABLE)}")
    ok = (
        n > 0
        and eq_score == n
        and eq_hash == n
        and BANK.misses == 0
        and BANK.sends == 0
        and table_ok == len(LETTER_TABLE)
        and errored_absent == errored
    )
    if ok:
        return True, ""
    if BANK.misses:
        return False, f"{BANK.misses} judged cells have no filed reply under the key `call.py::ask` builds."
    return False, f"the expression disagrees with the leg: {first_bad or 'letter-map table'}."


# ---------------------------------------------------------------------------------------------------------------
# Check 3
# ---------------------------------------------------------------------------------------------------------------

FAMILY = parts_of("label_match(predicted, ground_truth)", "fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))")


def arm_rows(records: list[dict[str, Any]], cells: Mapping[str, dict[str, Any]], ev: Evaluator, rnd: int, roles: set[str]) -> dict[str, dict[str, Callable[[str], object]]]:
    """By arm, `{sample key: column reader}` in walk order, scored cells only (`GradedCell.scored`)."""
    out: dict[str, dict[str, Callable[[str], object]]] = {}
    for rec in records:
        if rec.get("record_type") != "sample_scored" or rec["round"] != rnd or rec["role"] not in roles:
            continue
        facts = cell_of(rec, cells)
        if facts.errored and not facts.charged:
            continue
        read = ev.cell(fields_of(facts))
        assert read("objective") == rec["result"]["objective"] and read("fitness") == rec["result"]["fitness"]
        out.setdefault(rec["individual_id"], {})[rec["result"]["sample_key"]] = read
    return out


def check3(legs: Path) -> tuple[bool, str]:
    say("\n=== CHECK 3: GEPA's bar, CAPO's cut and the crown, each one line, over a banked round ===")
    lines_ok = True
    agree = True
    notes: list[str] = []

    # ---- GEPA
    say("\n  -- GEPA's minibatch bar (gepa/warm)")
    home = one(str(legs / "gepa/*/gepa/warm"))
    recs = ledger(home)
    cells = archive(home)
    gepa = Evaluator({**FAMILY, "accept": "lift(objective, over=parent, rows=minibatch) > 0"})
    say("    accept:", gepa.source["accept"], f"   # calls {gepa.called('accept')}")
    say("    file/key read: ledger `decision` lines, kind `minibatch_gate` (race.py::BeatsBarTest.cut -> Replay.decide)")
    for d in (r for r in recs if r.get("record_type") == "decision" and r["kind"] == "minibatch_gate"):
        i = d["inputs"]
        rows = arm_rows(recs, cells, gepa, d["round"], {"panel"})
        own = RowSet(rows.get(i["arm"], {}))
        bar = RowSet(banked={"objective": dict(i["parent_scores"])})
        scope = DecideScope(i["arm"], own, refs={"parent": bar}, rowsets={"minibatch": list(i["parent_scores"])})
        mine = gepa.decide("accept", scope)
        sig_prime = _mean_on(own.column("objective"), _shared(i["parent_scores"], own.column("objective")))
        same = mine == d["outcome"] and sig_prime == i["sigma_prime"]
        agree &= same
        say(f"    round {d['round']} arm {i['arm'][:8]}: filed {d['outcome']!s:5} expr {mine!s:5} "
            f"(sigma' filed {i['sigma_prime']!r} / re-read {sig_prime!r}) {'==' if same else 'DIFFERS'}")

    # ---- CAPO
    say("\n  -- CAPO's cut (capo/warm)")
    home = one(str(legs / "capo/*/capo/warm"))
    recs = ledger(home)
    cells = archive(home)
    cut_lines = [r for r in recs if r.get("record_type") == "decision" and r["kind"] == "paired_t_cut"]
    knobs = cut_lines[0]["inputs"]
    capo = Evaluator(
        {
            **FAMILY,
            "capo_objective": f"fitness - {knobs['objective']['length_penalty']!r} * target_prompt_chars / at(start, max(target_prompt_chars))",
            "cut": f"outscored(capo_objective, by=rivals, alpha={knobs['alpha']!r}) >= {knobs['survivors']!r}",
        }
    )
    for name in ("capo_objective", "cut"):
        say(f"    {name}:", capo.source[name], f"   # calls {capo.called(name)}")
    say("    file/key read: ledger `decision` lines, kind `paired_t_cut` (race.py::PairedTTest.judge -> Replay.decide)")
    filed_norm = knobs["objective"]["length_norm"]
    origin_rows = [r for a in arm_rows(recs, cells, capo, 0, {"origin"}).values() for r in a.values()]
    initial = arm_rows(recs, cells, capo, 1, {"panel"})
    say("    CAPO sets length_norm at proposal time: the longest initial proposal's `render_target` "
        "(capo/members.py, CapoObjective(...)), before any cell is measured")
    for arm, rs in initial.items():
        say(f"      initial arm {arm[:8]}: target_prompt_chars {sorted({r('target_prompt_chars') for r in rs.values()})}")
    at_origin = bind_at(capo, "origin", "max(target_prompt_chars)", origin_rows)
    norm = bind_at(capo, "start", "max(target_prompt_chars)", [r for a in initial.values() for r in a.values()])
    say(f"    at(start, max(target_prompt_chars)) = {norm!r} (start = the initial population's rows); "
        f"at(origin, ...) = {at_origin!r}; filed length_norm {filed_norm!r} {'==' if norm == filed_norm else 'DIFFERS'}")
    norm_ok = norm == filed_norm
    if not norm_ok:
        notes.append(
            f"CAPO's length norm is its initial proposals' rendered length ({filed_norm}), which no cell banks: "
            f"at(start, max(target_prompt_chars)) reads {norm}"
        )

    def capo_cuts(label: str, bound: object) -> bool:
        capo.bind("at(start, max(target_prompt_chars))", bound)
        all_same = True
        say(f"    the cut with at(start, ...) = {bound!r} ({label})")
        for rnd in sorted({r["round"] for r in cut_lines}):
            rows = arm_rows(recs, cells, capo, rnd, {"panel"})
            cut_here = {r["inputs"]["arm"]: r for r in cut_lines if r["round"] == rnd}
            racing = [a for a in rows if a not in cut_here]
            line = []
            for arm in rows:
                if arm in cut_here:
                    i = cut_here[arm]["inputs"]
                    own = RowSet(dict(list(rows[arm].items())[: i["queries_scored"]]))
                    rivals = {p: RowSet(rows[p]) for p in i["raced_against"]}
                    filed = True
                else:
                    own, rivals, filed = RowSet(rows[arm]), {p: RowSet(rows[p]) for p in racing if p != arm}, False
                mine = capo.decide("cut", DecideScope(arm, own, fields={"rivals": rivals}))
                all_same &= mine == filed
                line.append(f"{arm[:8]}[{len(own.cells)}r/{len(rivals)}v] filed {filed!s:5} expr {mine!s:5} {'==' if mine == filed else 'DIFFERS'}")
            say(f"      round {rnd}: " + "; ".join(line))
        return all_same

    agree_bound = capo_cuts("the line's own bind", norm)
    agree_filed = capo_cuts("the filed norm, handed in", filed_norm)
    # Per cell, under the filed norm: the part beside `CapoObjective.of` (fitness - penalty * prompt_chars / norm).
    rows1 = arm_rows(recs, cells, capo, 1, {"panel"})
    per_cell = total = 0
    for arm, rs in rows1.items():
        chars = next(c for r in rs.values() if (c := r("target_prompt_chars")) is not ABSENT)
        for r in rs.values():
            total += 1
            today = float(r("fitness")) - knobs["objective"]["length_penalty"] * chars / filed_norm
            per_cell += r("capo_objective") == today
    say(f"    capo_objective under the filed norm == CapoObjective.of, round 1: {per_cell}/{total}")
    agree &= agree_bound and agree_filed and per_cell == total
    capo.bind("at(start, max(target_prompt_chars))", norm)

    # ---- the crown
    say("\n  -- the crown (potter/warm)")
    home = one(str(legs / "potter/*/potter/warm"))
    recs = ledger(home)
    cells = archive(home)
    winners = [r for r in recs if r.get("record_type") == "decision" and r["kind"] == "round_winner"]
    bar = winners[0]["inputs"]["bar"]
    alpha_text = f"1 - {bar['admission']!r}"
    crown = Evaluator(
        {
            **FAMILY,
            "crown": "lift(fitness, over=adopted) > 0 and wins(fitness, over=adopted) > losses(fitness, over=adopted)",
            "crown_sign_test": f"sign_test(fitness, over=adopted, among=rivals, alpha={alpha_text})",
            "lead": "lift(fitness, over=adopted)",
        }
    )
    say(f"    the leg's filed bar: {bar}; so `crown` is the paired_point line, and `crown_sign_test` the plan's line")
    for name in ("crown", "crown_sign_test", "lead"):
        say(f"    {name}:", crown.source[name], f"   # calls {crown.called(name)}")
    say("    file/key read: ledger `decision` lines, kind `round_winner` (potter/election.py::elect_on_pairings),"
        " and rounds/round_NNNN.json `election.vs_reference` for each pairing")
    rounds_dir = one(str(home / "data/projects/default/campaigns/*/cycles/*/rounds"))
    for w in winners:
        i, (ending, leading) = w["inputs"], w["outcome"]
        rnd = w["round"]
        rf = json.loads((rounds_dir / f"round_{rnd:04d}.json").read_text(encoding="utf-8"))
        say(f"    round {rnd}: read {rounds_dir / f'round_{rnd:04d}.json'}; filed [{ending}, {leading[:8] if leading else None}]")
        rows = arm_rows(recs, cells, crown, rnd, {"panel", "adopted"})
        adopted = RowSet(rows[i["adopted"]])
        arms = {a: RowSet(rows.get(a, {})) for a in i["arms"]}
        # The race's row set: arms read on two cells or more and on the coverage floor.
        def shared_n(a: str) -> int:
            return len(_shared(arms[a].column("fitness"), adopted.column("fitness")))
        subjects = [a for a in arms if shared_n(a) >= max(2, i["coverage_floor"])]
        values: dict[str, dict[str, object]] = {}
        for a in subjects:
            scope = DecideScope(a, arms[a], refs={"adopted": adopted}, fields={"rivals": {b: arms[b] for b in subjects if b != a}})
            values[a] = {k: crown.decide(k, scope) for k in ("crown", "crown_sign_test", "lead")}
            pair = rf["election"]["vs_reference"][a]["headline"]
            fit_a, fit_r = arms[a].column("fitness"), adopted.column("fitness")
            sh = _shared(fit_a, fit_r)
            w_, l_ = discordant_counts([fit_a[k] for k in sh], [fit_r[k] for k in sh])
            filed_pair = (pair["flips"]["gained"], pair["flips"]["lost"], pair["estimate"]["n"])
            agree &= (w_, l_, len(sh)) == filed_pair and math.isclose(values[a]["lead"], pair["estimate"]["value"], abs_tol=1e-12)  # type: ignore[arg-type]
            say(f"      arm {a[:8]}: wins/losses/n {(w_, l_, len(sh))} filed {filed_pair}; lead {values[a]['lead']!r} filed lift {pair['estimate']['value']!r}; "
                f"crown {values[a]['crown']} crown_sign_test {values[a]['crown_sign_test']}")
        # The reader: the crown is the arm `lead` ranks first among those `crown` passes, more cells holding a tie.
        clearing = [a for a in subjects if values[a]["crown"]]
        pick = max(clearing, key=lambda a: (values[a]["lead"], shared_n(a)), default=None)
        expr_crowned = pick
        filed_crowned = leading if ending == "crowned" else None
        same = expr_crowned == filed_crowned
        agree &= same
        for a in i["arms"]:
            say(f"      arm {a[:8]}: filed crowned {a == filed_crowned!s:5} expr crowned {a == expr_crowned!s:5}")
        # The plan's sign-test line against today's CrowningBar(sign_test) over the same banked subjects.
        today = CrowningBar(statistic="sign_test", admission=bar["admission"])
        subj = {}
        for a in subjects:
            fa, fr = arms[a].column("fitness"), adopted.column("fitness")
            sh = _shared(fa, fr)
            w_, l_ = discordant_counts([fa[k] for k in sh], [fr[k] for k in sh])
            subj[a] = BarSubject(values[a]["lead"], w_, l_, len(sh))  # type: ignore[arg-type]
        clears = today.clears(subj)
        st_same = all(clears[a] == values[a]["crown_sign_test"] for a in subjects)
        agree &= st_same
        say(f"      sign_test line vs today's CrowningBar(sign_test).clears on the same subjects: "
            f"{ {a[:8]: (values[a]['crown_sign_test'], clears[a]) for a in subjects} } {'==' if st_same else 'DIFFERS'}")
        say(f"      round {rnd}: filed crown {filed_crowned and filed_crowned[:8]} expr crown {expr_crowned and expr_crowned[:8]} {'==' if same else 'DIFFERS'}")
    say("\n  note: no leg files a sign_test crown (potter/warm crowns on paired_point); the plan's sign_test line is held"
        " to today's CrowningBar(sign_test) over the same banked subjects instead")
    # Every part above compiled through `validate` (one expression each), and every function it calls is a row of
    # the table whose arguments are columns, row sets, references and numbers.
    for ev in (gepa, capo, crown):
        for name in ev.trees:
            for fn in ev.called(name):
                lines_ok &= fn == "at" or (fn in FUNCTIONS and FUNCTIONS[fn].origin in ("plan", "added", "builtin", "matcher"))
    say("  every decision is one expression the grammar admits, over generic functions:", lines_ok)
    say("  every arm agrees with its filed decision (and the paired readings with the round file's):", agree)
    say("  the bound values reproduce what the legs filed:", norm_ok)
    if lines_ok and agree and norm_ok:
        return True, ""
    if not norm_ok:
        return False, (
            f"CAPO's cut needs the initial proposals' rendered prompt length ({filed_norm}, set at proposal time by "
            f"`capo/members.py`), a field no cell banks: `at(start, max(target_prompt_chars))` reads {norm}, though "
            "every arm's cut still agrees."
        )
    return False, "a decision's line disagrees with what its leg filed (see printed.txt)."


# ---------------------------------------------------------------------------------------------------------------
# The unjudged extra: one `keep` line against the filed locked criterion
# ---------------------------------------------------------------------------------------------------------------


@row("keep", "cell")
def _keep(x: float, w: float, a: float) -> float:
    """An anchored dial: `round(1 - w, 9) + w * a / max(a, x)`, in that order."""
    return round(1 - w, 9) + w * a / max(a, x)


def extra(legs: Path) -> None:
    say("\n=== EXTRA (no verdict): an unlocked dial as one `keep` line, potter/criteria ===")
    home = one(str(legs / "potter/*/potter/criteria"))
    campaigns = sorted(glob.glob(str(home / "data/projects/default/campaigns/*/cycles/*/.runtime/cycle_events.jsonl")))
    cells = archive(home)
    for path in campaigns:
        say("  read", path)
        recs = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
        locks = [r for r in recs if r.get("record_type") == "scoring_locked"]
        if not locks:
            say("    no scoring_locked line")
            continue
        lock = locks[-1]
        say("    filed lock:", json.dumps({k: v for k, v in lock.items() if k not in ("timestamp",)})[:600])
        declared, locked = lock["declared"], lock["locked"]
        dials = dict(part.split("=") for part in declared["dials"].split(","))
        if set(dials) != {"tokens"}:
            say("    a dial on another term: not read here")
            continue
        weight = float(dials["tokens"])
        scored = [r for r in recs if r.get("record_type") == "sample_scored"]
        origin_cells = [cell_of(r, cells) for r in scored if r["round"] == 0 and r["role"] == "origin"]
        parts = {
            "fitness": f"clamp({declared['per_sample']})",
            "worth": f"fitness * keep(tokens, {weight!r}, at(origin, median(tokens)))",
        }
        c1 = substitute_fitness(parts["worth"])
        parts["objective"] = f"clamp(worth) + {MISS_COST_SHARE!r} * (clamp({c1}) - clamp(worth))"
        ev = Evaluator(parts)
        for name, text in parts.items():
            say(f"    {name}: {text}")
        rows = [ev.cell(fields_of(f)) for f in origin_cells if not f.errored]
        median = statistics.median([float(r("tokens")) for r in rows])  # type: ignore[arg-type]
        anchor = round(median, 6)
        assert anchor > 0.0
        ev.bind("at(origin, median(tokens))", anchor)
        say(f"    at(origin, median(tokens)) = round({median!r}, 6) = {anchor!r} over {len(rows)} non-errored origin cells")
        today = compile_scorer(locked["per_sample"], locked["per_cell"], verifier_graded=False, two_valued_terms=frozenset())
        n = eq = eq_filed = 0
        for r in scored:
            facts = cell_of(r, cells)
            read = ev.cell(fields_of(facts))
            g = today.grade(facts).grade
            mine = (read("fitness"), read("objective"))
            n += 1
            eq += mine == (g.fitness, g.objective)
            same_filed = mine == (r["result"]["fitness"], r["result"]["objective"])
            eq_filed += same_filed
            if not same_filed:
                say(f"      unequal to filed: r{r['round']} {r['role']} {r['result']['sample_key']} "
                    f"keep {mine} filed {(r['result']['fitness'], r['result']['objective'])} at {r['timestamp']}")
        lock_at = lock["timestamp"]
        say(f"    the lock was filed at {lock_at}")
        say(f"    cells {n}: the keep line == compile_scorer(locked block): {eq}/{n}; == the ledger's filed grade: {eq_filed}/{n}")


def main() -> None:
    legs = Path(sys.argv[1])
    say("ev0 proof over legs", legs)
    say("grammar added to _ALLOWED_AST_NODES:", [t.__name__ for t in ADDED_NODES])
    say("functions beyond builtins and matchers:", sorted((f.name, f.time, f.origin) for f in FUNCTIONS.values() if f.origin in ("plan", "added")))
    results = {}
    for n, check in ((1, check1), (2, check2), (3, check3)):
        try:
            results[n] = check(legs)
        except Exception as exc:  # a check that cannot read is a FAIL, named
            results[n] = (False, f"{type(exc).__name__}: {exc}")
            say(f"CHECK {n} raised:", results[n][1])
            say(traceback.format_exc())
    try:
        extra(legs)
    except Exception as exc:
        say("EXTRA raised:", f"{type(exc).__name__}: {exc}")
    say("\n=== VERDICTS ===")
    for n, (ok, why) in results.items():
        say(f"CHECK {n}: PASS" if ok else f"CHECK {n}: FAIL {why}")
    Path(sys.argv[2] if len(sys.argv) > 2 else "/dev/null").write_text("\n".join(OUT) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
