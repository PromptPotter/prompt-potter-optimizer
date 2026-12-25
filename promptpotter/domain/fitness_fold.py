"""A round's cells folded to each arm's `ArmFold`, the levels of its named parts, for every reader: nothing here
decides a round."""

import math
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence

from promptpotter.domain.arms import ArmState
from promptpotter.domain.cell_bindings import CELL_BINDINGS
from promptpotter.domain.paired_reading import ArmKey, Estimate, MeasurandUnit
from promptpotter.domain.pipeline_schema import NodeRole, PipelineNode, PipelineSchema
from promptpotter.domain.results_health import is_degraded, is_deprecated
from promptpotter.domain.scoring import (
    FOLD_OPS,
    NO_RESULT,
    SERIES_FOLDS,
    CellSheet,
    EvaluatorFacts,
    Grade,
    GradedCell,
    GradedParts,
    MeasuredCell,
    PipelineData,
    RoleWord,
    RowsFold,
    SeriesFold,
    TurnRecord,
    is_verifier_graded,
)
from promptpotter.domain.spend import StepUsage, TokenAccount, bill_or_rate_usd, usd_sum
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.statistics import TWO_VALUES, bounded_mean_interval, within_value_set


def _number(value: float | None) -> float | None:
    return None if value is None else float(value)


def _step_cost(steps: Mapping[str, StepUsage]) -> float | None:
    """A step no attempt of which reported a bill is a part at an unknown price: the row's cost is unknown
    (`usd_sum`)."""
    costs = [
        None
        if usage.left_unreported and not usage.tokens.total
        else bill_or_rate_usd(usage.cost_usd, usage.rate_priced_usd)
        for usage in steps.values()
    ]
    return usd_sum(*costs) if costs else None


def _step_tokens(steps: Mapping[str, StepUsage]) -> float | None:
    account = TokenAccount.from_step_tokens(steps)
    return None if account is None else float(account.total)


ChannelReader = Callable[[MeasuredCell, Grade | None], float | None]

# The core's own channels, each answered by its reader alone.
_CHANNEL_READERS: dict[str, ChannelReader] = {
    # `cost_s`, never `total_time`: a replayed row's `total_time` is zeroed.
    "latency": lambda facts, _grade: facts.cost_s,
    "unworked": lambda facts, _grade: facts.pipeline.unworked_s,
    "cost": lambda facts, _grade: _step_cost(facts.pipeline.step_tokens),
    "tokens": lambda facts, _grade: _step_tokens(facts.pipeline.step_tokens),
}

# Channels whose value another owner serves, so no report answers them: the rank the cell's
# grade read, the prompt length its `PipelineData` carries.
_BORROWED_CHANNELS: dict[str, ChannelReader] = {
    "ground_truth_rank": lambda _facts, grade: None if grade is None else _number(grade.reading("ground_truth_rank")),
    # Characters, not tokens: no tokenizer ships.
    "target_prompt_chars": lambda facts, _grade: _number(facts.pipeline.target_prompt_chars),
}

# Deliberately NOT channels: a predicate answers for ANY cell, measured or not.
ROW_HEALTH: dict[str, Callable[[MeasuredCell], float]] = {
    "errored": lambda facts: float(facts.errored),
    "degraded": lambda facts: float(is_degraded(facts)),
    "cached": lambda facts: float(facts.cached),
}

CELL_CHANNELS: tuple[str, ...] = tuple(
    name for name in CELL_BINDINGS if name in _CHANNEL_READERS or name in _BORROWED_CHANNELS
)
# Each reader answers its rows (`domain/cell_bindings.py`); no report answers either.
assert {n for n, row in CELL_BINDINGS.items() if row.source == "channel"} == set(_CHANNEL_READERS), (
    "a channel row went untaught"
)
assert {n for n, row in CELL_BINDINGS.items() if row.source == "row health"} == set(ROW_HEALTH), (
    "a row-health row went untaught"
)


def cell_channels_of(facts: MeasuredCell, grade: Grade | None = None) -> dict[str, float]:
    """A key absent from the result is a channel the cell cannot answer."""
    out: dict[str, float] = {}
    for name, read in (*_CHANNEL_READERS.items(), *_BORROWED_CHANNELS.items()):
        value = read(facts, grade)
        if value is not None:
            out[name] = value
    for name, value in facts.pipeline.cell_report.items():
        if isinstance(value, int | float) and not isinstance(value, bool):
            out[name] = float(value)
    return out


_ON_ERROR = frozenset(name for name, row in CELL_BINDINGS.items() if row.on_error)
_RANKING_ROLES = frozenset({NodeRole.CANDIDATE_SOURCE, NodeRole.RANKER})


def _rendered(turns: Sequence[TurnRecord]) -> str:
    """The turns as a grader reads them: one head line a turn, then what it thought, said and saw."""
    out: list[str] = []
    for turn in turns:
        head = f"[{turn.get('index', '?')}] {turn.get('source') or 'agent'}"
        if step := turn.get("step"):
            head += f" | step={step}"
        if tools := turn.get("tools"):
            head += f" | used {', '.join(str(t) for t in tools)}"
        out.append(head)
        for label, key in (("thought", "reasoning"), ("say", "message"), ("saw", "observation")):
            if text := str(turn.get(key) or "").strip():
                out.append(f"  {label}: {text}")
    return "\n".join(out)


def _trace(pipeline: PipelineData) -> str:
    return (_rendered(pipeline.turns) if pipeline.turns else pipeline.reasoning_trace or "").strip()


def _ran(facts: MeasuredCell, node: PipelineNode) -> bool:
    return facts.pipeline.terminal_node == node.name or node.name in facts.pipeline.step_timings


def cell_record(
    facts: MeasuredCell, rank: tuple[int | None, int] | None, nodes: Sequence[PipelineNode]
) -> dict[str, object]:
    """THE record a cell's parts read: every binding the cell carries, the ranking's two where *rank* places the
    truth (a rank inside a ranking is bound even at ``None``, which ``rr`` scores as a miss), and what each of the
    chain's running *nodes* did on it: `cache_hit` per cache node, and `node_rankings` per ranking node that ran
    where the cell has a label. An errored cell binds only what was measured on it; an absent binding stays unbound,
    never a 0."""
    record: dict[str, object] = {"error": facts.error, "predicted": facts.predicted, "ground_truth": facts.ground_truth}
    record["question"] = facts.pipeline.question or facts.query
    said = (answer := facts.predicted.strip()) not in ("", NO_RESULT)
    # A reply that says nothing is the configuration's answer; a cell without a label may carry none by its shape.
    if said or not facts.verifier_graded:
        record["answer"] = answer if said else ""
    if trace := _trace(facts.pipeline):
        record["trace"] = trace
    if rank is not None:
        record["ground_truth_rank"], record["n_candidates"] = rank
    if account := TokenAccount.from_step_tokens(facts.pipeline.step_tokens):
        record["input_tokens"] = account.input
        record["output_tokens"] = account.output
    # Each is bound only where the chain runs such a node: a chain with none measured nothing, not an empty map.
    if caches := [n for n in nodes if n.role == NodeRole.CACHE]:
        record["cache_hit"] = {n.name: float(n.name in facts.pipeline.step_timings) for n in caches}
    rankers = [n for n in nodes if n.role in _RANKING_ROLES]
    if rankers and not is_verifier_graded(facts.ground_truth):
        ran = (n for n in rankers if _ran(facts, n))
        record["node_rankings"] = {n.name: n.ranking_in(facts.pipeline.observations) or [] for n in ran}
    terms = facts.pipeline.terms()
    terms.pop("cell_report", None)
    # The connector's report is bound key by key; the cell's own names win.
    for key, val in {**facts.pipeline.cell_report, **terms}.items():
        if isinstance(val, Mapping) or key not in record:
            record[key] = val
    health = {name: read(facts) for name, read in ROW_HEALTH.items()}
    record = {**cell_channels_of(facts), **health, **record}
    return {k: v for k, v in record.items() if k in _ON_ERROR} if facts.errored else record


_LIMIT_KEY_SUFFIXES = ("max_sites", "num_results", "max_token_candidates", "max_tokens")


def limit_nodes(schema: PipelineSchema) -> list[tuple[PipelineNode, str, int]]:
    out: list[tuple[PipelineNode, str, int]] = []
    for node in schema.running_nodes:
        cfg = node.current_config.laid_keys()
        for key in cfg:
            if not any(key == s or key.endswith(s) for s in _LIMIT_KEY_SUFFIXES):
                continue
            target = cfg.get(key)
            if not isinstance(target, int) or target <= 0:
                continue
            out.append((node, key, target))
            break
    return out


def has_limit_node(schema: PipelineSchema) -> bool:
    return bool(limit_nodes(schema))


def pooled_band(sheets: Iterable[CellSheet], role: RoleWord) -> Estimate | None:
    """THE level: each sheet's standing scored cells, pooled; one sheet is one individual's. Its
    unit is its role part's, derived off the sheets' map."""
    held = tuple(sheets)
    if not (values := _graded(held, role)):
        return None
    facts = held[0].evaluator.role(role)
    lo, hi = bounded_mean_interval(values, binary=facts.binary) or (None, None)
    return Estimate(
        value=sum(values) / len(values), ci_lo=lo, ci_hi=hi, n=len(values), se=None, unit=facts.unit, form="level"
    )


def _graded(held: tuple[CellSheet, ...], role: RoleWord) -> Sequence[float]:
    """The standing scored cells' *role* part, pooled; a part two-valued by its text that holds another value
    refuses (`within_value_set`), whether its band is solved or only its mean read. A part no scored cell
    holds (one over a selection not yet closed) has no level."""
    if len({s.evaluator.id for s in held}) > 1:
        raise ValueError("a level pools only sheets graded under one evaluator")
    values = [v for s in held for v in s.column(role).values()]
    return within_value_set(values, TWO_VALUES) if values and held[0].evaluator.role(role).binary else values


def level_band(sheet: CellSheet, role: RoleWord) -> Estimate | None:
    return pooled_band((sheet,), role)


def level_of(sheet: CellSheet, role: RoleWord) -> float | None:
    """`level_band`'s value alone: a reader of the level never pays its band's solve."""
    return sum(values) / len(values) if (values := _graded((sheet,), role)) else None


Level = Estimate | dict[str, Estimate]


class ArmFold(FrozenModel):
    """An arm's fold of its cells (B20): each named part's level, each binding its `composite` role part's closure
    reads, and what it walked."""

    # A part's level, a map-valued part's per key; the `fitness` role part's alone carries a band.
    levels: dict[str, Level]
    graded_parts: GradedParts
    # The bindings the `composite` role part's closure reads that hold a level, its own parts aside.
    criterion_reads: list[str]
    # The cells holding the `fitness` role's part, a deprecated one included as a miss.
    total: int
    # Every cell taken, errored and deprecated ones included; ``cached`` of them replayed.
    walked: int
    cached: int
    deprecated: int
    degraded: int
    # BACKEND tokens only, replayed rows excluded: judge and optimizer spend carry no arm.
    tokens: TokenAccount | None

    def level(self, name: str) -> Estimate | None:
        """*name*'s one-number level; ``None`` where none was read, or *name* is keyed."""
        held = self.levels.get(name)
        return held if isinstance(held, Estimate) else None

    def keyed(self, name: str) -> dict[str, Estimate]:
        """A map-valued part's level per key; empty where it holds none."""
        held = self.levels.get(name)
        return held if isinstance(held, dict) else {}

    def role(self, role: RoleWord) -> Estimate | None:
        return self.level(self.graded_parts.part(role))

    def value(self, role: RoleWord) -> float | None:
        return None if (held := self.role(role)) is None else held.value

    def values(self) -> dict[str, float | dict[str, float]]:
        """Each level's value alone, a map-valued part's per key."""
        return {
            name: held.value if isinstance(held, Estimate) else {k: e.value for k, e in held.items()}
            for name, held in self.levels.items()
        }

    @property
    def criterion_levels(self) -> dict[str, float]:
        return {name: held.value for name in self.criterion_reads if (held := self.level(name)) is not None}


def _scalar(value: object) -> float | None:
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


def _rank(grade: Grade) -> tuple[int | None, int] | None:
    n = grade.reading("n_candidates")
    return None if n is None else (grade.reading("ground_truth_rank"), n)


def _binding_unit(name: str) -> MeasurandUnit:
    """B3's unit rule for a binding's level: its row's unit, else `rate` where it takes 0 and 1 alone."""
    row = CELL_BINDINGS.get(name)
    if row is not None and row.unit is not None:
        return row.unit
    return "rate" if row is not None and row.value_set is not None and row.value_set <= TWO_VALUES else "score"


def filed_record(cell: GradedCell, nodes: Sequence[PipelineNode]) -> dict[str, object]:
    """A graded cell's names as filed: its record's bindings (`cell_record`, its rank off its readings), and each part
    its grade holds over them. A part's text is never re-read: its filed value is the part."""
    return {**cell_record(cell.facts, _rank(cell.grade), nodes), **cell.grade.parts}


def rows_folded(fold: RowsFold, records: Collection[Mapping[str, object]]) -> tuple[float, int] | None:
    """A rows-scope part's value over an arm's cells' *records* (B20), and the cells its thinnest series row read: each
    over every cell binding its argument. ``None`` where a row reads no cell or the arithmetic gives no finite number."""
    if isinstance(fold, float):
        return fold, len(records)
    if isinstance(fold, SeriesFold):
        folded = [v for record in records if (v := _scalar(record.get(fold.of))) is not None]
        return (SERIES_FOLDS[fold.row](folded), len(folded)) if folded else None
    left, right = rows_folded(fold.left, records), rows_folded(fold.right, records)
    if left is None or right is None or (fold.op == "/" and right[0] == 0.0):
        return None
    value = FOLD_OPS[fold.op](left[0], right[0])
    return (value, min(left[1], right[1])) if math.isfinite(value) else None


def arm_fold(sheet: CellSheet, nodes: Sequence[PipelineNode]) -> ArmFold:
    """THE fold of one arm's cells (B20): the `fitness` role part's banded level over its standing scored cells;
    every other cell-scope part's mean over the standing cells holding it (a map-valued one's per key); a rows-scope
    part's series row over every cell binding its argument; and each binding the `composite` role part reads, meaned
    over every cell binding it. Never re-scored: f(mean) is not mean(f)."""
    facts = sheet.evaluator
    standing = tuple(sheet.by_key().values())
    records = {id(cell): filed_record(cell, nodes) for cell in sheet.cells}

    def bound(cell: GradedCell, name: str) -> float | None:
        return _scalar(records[id(cell)].get(name))

    levels: dict[str, Level] = {}
    for name, part in facts.parts.items():
        if name == facts.graded_parts.fitness:
            if (band := level_band(sheet, "fitness")) is not None:
                levels[name] = band
        elif part.rows_fold is not None:
            if (held := rows_folded(part.rows_fold, records.values())) is not None:
                levels[name] = Estimate.unbanded(held[0], n=held[1], unit=part.unit)
        elif (keyed := _keyed(standing, name, part.unit)) is not None:
            levels[name] = keyed
    composite = facts.role("composite")
    reads = sorted(composite.reads - facts.parts.keys())
    for name in reads:
        if values := [v for cell in sheet.cells if (v := bound(cell, name)) is not None]:
            levels[name] = Estimate.unbanded(sum(values) / len(values), n=len(values), unit=_binding_unit(name))
    return ArmFold(
        levels=levels,
        graded_parts=facts.graded_parts,
        criterion_reads=[name for name in reads if name in levels],
        total=len(sheet.scoreable),
        walked=len(sheet.cells),
        cached=sum(1 for cell in sheet if cell.facts.cached),
        deprecated=sum(1 for cell in sheet if is_deprecated(cell.facts)),
        degraded=sum(1 for cell in sheet if is_degraded(cell.facts)),
        # REPLAYED rows are excluded: their counts are the banked call's, a discount this run never bought.
        tokens=TokenAccount.from_rows(cell.facts.pipeline.step_tokens for cell in sheet if not cell.facts.cached),
    )


def _keyed(standing: Sequence[GradedCell], name: str, unit: MeasurandUnit) -> Level | None:
    """A cell-scope part's mean over the standing cells holding it; a map-valued part's per key, over the cells
    holding that key."""
    held = [cell.grade.parts[name] for cell in standing if name in cell.grade.parts]
    scalars = [float(v) for v in held if not isinstance(v, dict)]
    if scalars:
        return Estimate.unbanded(sum(scalars) / len(scalars), n=len(scalars), unit=unit)
    per_key: dict[str, list[float]] = {}
    for value in held:
        for key, number in value.items() if isinstance(value, dict) else ():
            per_key.setdefault(key, []).append(number)
    if not per_key:
        return None
    return {k: Estimate.unbanded(sum(vs) / len(vs), n=len(vs), unit=unit) for k, vs in per_key.items()}


def arm_folds(
    arms: Mapping[ArmKey, ArmState], cells: Mapping[ArmKey, CellSheet], schema: PipelineSchema
) -> dict[ArmKey, ArmFold]:
    """THE fold of a round's arms, each over the cells the round files for it."""
    return {key: arm_fold(cells[key], schema.running_nodes) for key, arm in arms.items() if not arm.invalid}


class FoldBasis(FrozenModel):
    """What a walk's recorded rows fold under: its map's facts and the chain it ran."""

    evaluator: EvaluatorFacts
    chain: PipelineSchema

    def sheet(self, cells: Iterable[GradedCell]) -> CellSheet:
        return CellSheet(self.evaluator, tuple(cells))

    def fold(self, cells: Iterable[GradedCell]) -> ArmFold:
        return arm_fold(self.sheet(cells), self.chain.running_nodes)
