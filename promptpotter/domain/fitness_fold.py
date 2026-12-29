"""A round's cells folded to each arm's `ArmFold`, the levels of its named parts, for every reader: nothing here
decides a round."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from functools import partial

from promptpotter.domain.arms import ArmState
from promptpotter.domain.cell_bindings import CELL_BINDINGS
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.paired_reading import Estimate
from promptpotter.domain.pipeline_schema import NodeRole, PipelineNode, PipelineSchema
from promptpotter.domain.results_health import is_degraded, is_deprecated
from promptpotter.domain.scoring import (
    NO_RESULT,
    CellSheet,
    EvaluatorFacts,
    Grade,
    GradedCell,
    GradedParts,
    MeasuredCell,
    PipelineData,
    RoleWord,
    TurnRecord,
    is_verifier_graded,
)
from promptpotter.domain.spend import TokenAccount, usd_sum
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.units import MeasurandUnit
from promptpotter.shared.statistics import TWO_VALUES, bounded_mean_interval, within_value_set


def _number(value: float | None) -> float | None:
    return None if value is None else float(value)


def _answer_cost(pipeline: PipelineData) -> float | None:
    """A step at an unknown price makes it unknown (`usd_sum`)."""
    steps = pipeline.step_tokens.values()
    return usd_sum(*(step.usd for step in steps)) if steps else None


ChannelReader = Callable[[MeasuredCell, Grade | None], float | None]

# The core's own channels, each answered by its reader alone.
_CHANNEL_READERS: dict[str, ChannelReader] = {
    # `cost_s`, never `total_time`: a replayed row's `total_time` is zeroed.
    "latency": lambda facts, _grade: facts.cost_s,
    "unworked": lambda facts, _grade: facts.pipeline.unworked_s,
    "cost": lambda facts, _grade: _answer_cost(facts.pipeline),
    "tokens": lambda facts, _grade: None if (used := facts.pipeline.used) is None else float(used.total),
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


def _reported(pipeline: PipelineData) -> dict[str, object]:
    """The connector's report as a formula reads it: an estimate by its value."""
    said = pipeline.cell_report.items()
    return {key: value if (held := Estimate.filed(value)) is None else held.value for key, value in said}


def cell_channels_of(facts: MeasuredCell, grade: Grade | None = None) -> dict[str, float]:
    """A key absent from the result is a channel the cell cannot answer."""
    out: dict[str, float] = {}
    for name, read in (*_CHANNEL_READERS.items(), *_BORROWED_CHANNELS.items()):
        value = read(facts, grade)
        if value is not None:
            out[name] = value
    for name, said in _reported(facts.pipeline).items():
        if isinstance(said, int | float) and not isinstance(said, bool):
            out[name] = float(said)
    return out


_ON_ERROR = frozenset(name for name, row in CELL_BINDINGS.items() if row.on_error)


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


def _trace(pipeline: PipelineData, answer: str) -> str | None:
    """``None`` where the backend files none beside an *answer*; a reply that brought none back left an empty one."""
    trace = _rendered(pipeline.turns) if pipeline.turns else pipeline.reasoning_trace
    return (None if answer else "") if trace is None else trace.strip()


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
    # A reply that says nothing is the configuration's answer, labelled or not; a connector whose cells carry none
    # binds neither name (`compiler.py::campaign_bindings`).
    record["answer"] = answer = "" if (said := facts.predicted.strip()) == NO_RESULT else said
    if (trace := _trace(facts.pipeline, answer)) is not None:
        record["trace"] = trace
    if rank is not None:
        record["ground_truth_rank"], record["n_candidates"] = rank
    if account := facts.pipeline.used:
        record["input_tokens"] = account.input
        record["output_tokens"] = account.output
    # Each is bound only where the chain runs such a node: a chain with none measured nothing, not an empty map.
    if caches := [n for n in nodes if n.role == NodeRole.CACHE]:
        record["cache_hit"] = {n.name: float(n.name in facts.pipeline.step_timings) for n in caches}
    rankers = [n for n in nodes if n.emits_ranking]
    if rankers and not is_verifier_graded(facts.ground_truth):
        ran = (n for n in rankers if facts.pipeline.ran(n.name))
        record["node_rankings"] = {n.name: n.ranking_in(facts.pipeline.observations) or [] for n in ran}
    terms = facts.pipeline.terms()
    terms.pop("cell_report", None)
    # The connector's report is bound key by key; the cell's own names win.
    for key, val in {**_reported(facts.pipeline), **terms}.items():
        if isinstance(val, Mapping) or key not in record:
            record[key] = val
    health = {name: read(facts) for name, read in ROW_HEALTH.items()}
    record = {**cell_channels_of(facts), **health, **record}
    return {k: v for k, v in record.items() if k in _ON_ERROR} if facts.errored else record


# How many items a node may find; a reply's own cap (`max_tokens`) counts none.
_LIMIT_KEY_SUFFIXES = ("max_sites", "num_results", "max_token_candidates")


def limit_nodes(schema: PipelineSchema) -> list[tuple[PipelineNode, int]]:
    out: list[tuple[PipelineNode, int]] = []
    for node in schema.running_nodes:
        cfg = node.current_config.laid_keys()
        for key in cfg:
            if not any(key == s or key.endswith(s) for s in _LIMIT_KEY_SUFFIXES):
                continue
            target = cfg.get(key)
            if not isinstance(target, int) or target <= 0:
                continue
            out.append((node, target))
            break
    return out


Level = Estimate | dict[str, Estimate]


def mean_level(values: Sequence[float], *, binary: bool, unit: MeasurandUnit, banded: bool) -> Estimate:
    """THE level of *values*, each one cell's. Declared *binary*, another value refuses, *banded* or not."""
    if binary:
        values = within_value_set(values, TWO_VALUES)
    lo, hi = (bounded_mean_interval(values, binary=binary) if banded else None) or (None, None)
    return Estimate(
        value=sum(values) / len(values), ci_lo=lo, ci_hi=hi, n=len(values), se=None, unit=unit, form="level"
    )


def part_level(sheets: Sequence[CellSheet], name: str, *, banded: bool) -> Level | None:
    """THE level of the cell-scope part *name*: its mean over the standing cells holding it (`CellSheet.held`), which
    are its n; a map-valued part's per key. ``None`` where no cell holds it. *banded* solves its interval."""
    if len({s.evaluator.id for s in sheets}) > 1:
        raise ValueError("a level pools only sheets graded under one evaluator")
    held = [value for s in sheets for value in s.held(name).values()]
    if not held:
        return None
    facts = sheets[0].evaluator.parts[name]
    level = partial(mean_level, binary=facts.binary, unit=facts.unit, banded=banded)
    per_key: dict[str, list[float]] = {}
    for value in held:
        for key, number in value.items() if isinstance(value, dict) else ():
            per_key.setdefault(key, []).append(number)
    if per_key:
        return {key: level(numbers) for key, numbers in per_key.items()}
    numbers = [float(value) for value in held if not isinstance(value, dict)]
    return level(numbers) if numbers else None


def role_level(role: RoleWord, *sheets: CellSheet, banded: bool = True) -> Estimate | None:
    """The *role*'s part's level over *sheets*, pooled; one sheet is one individual's. A reader of its value alone
    asks it un-*banded*, never paying the solve."""
    held = part_level(sheets, sheets[0].part(role), banded=banded) if sheets else None
    assert not isinstance(held, dict), "a role's part is one number per cell"
    return held


class ArmFold(FrozenModel):
    """An arm's fold of its cells (B20): each named part's level, each binding meaned beside them (`arm_fold`), and what
    it walked."""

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


def _scalar(value: object) -> float | None:
    return float(value) if isinstance(value, int | float) else None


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


# The bindings every arm's fold means, whatever its `composite` role part reads.
_ALWAYS_MEANED = frozenset({"latency", "cost", "tokens", "errored", "degraded", "retrieval_shortfall"})


def arm_fold(sheet: CellSheet, nodes: Sequence[PipelineNode]) -> ArmFold:
    """THE fold of one arm's cells (B20): each part's level (`part_level`), the `fitness` role part's alone banded, and
    each binding of `_ALWAYS_MEANED` and each the `composite` role part reads, meaned over every cell binding it. Never
    re-scored: f(mean) is not mean(f)."""
    facts = sheet.evaluator
    records = {id(cell): filed_record(cell, nodes) for cell in sheet.cells}

    def bound(cell: GradedCell, name: str) -> float | None:
        return _scalar(records[id(cell)].get(name))

    levels: dict[str, Level] = {}
    for name in facts.parts:
        if (held := part_level((sheet,), name, banded=name == facts.graded_parts.fitness)) is not None:
            levels[name] = held
    reads = facts.role("composite").reads
    for name in sorted(reads | _ALWAYS_MEANED):
        if values := [v for cell in sheet.cells if (v := bound(cell, name)) is not None]:
            levels[name] = Estimate.unbanded(sum(values) / len(values), n=len(values), unit=_binding_unit(name))
    return ArmFold(
        levels=levels,
        graded_parts=facts.graded_parts,
        criterion_reads=[name for name in sorted(reads) if name in levels],
        total=len(sheet.scoreable),
        walked=len(sheet.cells),
        cached=sum(1 for cell in sheet if cell.facts.cached),
        deprecated=sum(1 for cell in sheet if is_deprecated(cell.facts)),
        degraded=sum(1 for cell in sheet if is_degraded(cell.facts)),
        # REPLAYED rows are excluded: their counts are the banked call's, a discount this run never bought.
        tokens=TokenAccount.sum(
            None if step.unreported_attempts else step.tokens
            for cell in sheet
            if not cell.facts.cached
            for steps in cell.facts.pipeline.sends
            for step in steps.values()
        ),
    )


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

    def keyed(self, fold: ArmFold) -> dict[str, dict[str, Estimate]]:
        """Each map-valued part's level a reader is shown, per key: one off the steps' rankings only where several
        steps of the chain rank, one step's being the answer `fitness` reads."""
        several = sum(node.emits_ranking for node in self.chain.running_nodes) > 1
        return {
            name: held
            for name, held in fold.levels.items()
            if isinstance(held, dict) and (several or "node_rankings" not in self.evaluator.parts[name].reads)
        }
