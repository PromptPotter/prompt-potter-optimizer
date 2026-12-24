from collections.abc import Callable, Iterable, Sequence
from copy import copy
from enum import StrEnum
from types import NoneType
from typing import Any, Literal, Self, get_args

from pydantic import BaseModel, Field, create_model, model_validator
from pydantic.fields import FieldInfo

from promptpotter.domain.cell_bindings import CellBinding
from promptpotter.domain.fitness_fold import step_cost
from promptpotter.domain.l4.inner_facts import InnerCellFacts, SeriesGap
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.paired_reading import READING_STATE_INFO, Estimate
from promptpotter.domain.phases import StopOutcome, StopReason, stop_reason_outcome
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import AbilityReading, ThetaCaveat, withheld
from promptpotter.domain.scoring import GradedCell, PipelineData
from promptpotter.domain.spend import StepUsage
from promptpotter.domain.stop import CycleResult
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import CellUnscoreableError
from promptpotter.shared.statistics import paired_mean_t, sample_sd


class OuterSampleProxies(FrozenModel):
    """No field may be defaulted: a cycle that cannot fill them is floored or excluded, never zeroed."""

    # 1 where the optimizer prompt spoiled the inner run (`floor_reason`): no lift was measured.
    floored: Literal[0, 1]
    # The standing selection's headline on the cell's held-out rows minus the origin's on the same
    # rows, in headline points, averaged over the round budget (`BenchCurve.area`'s estimate):
    # what ranks and separates outer cells. ``None`` on a floored cell.
    held_out_lift: float | None = Field(ge=-1.0, le=1.0)
    # That estimate's SE, a precision the formula never reads; ``None`` where it took none.
    held_out_lift_se: float | None = Field(ge=0.0)

    @model_validator(mode="after")
    def _a_floor_measured_no_lift(self) -> Self:
        if (self.held_out_lift is None) != bool(self.floored):
            raise ValueError("a floored cell carries no held-out lift, and a measured one does")
        if self.floored and self.held_out_lift_se is not None:
            raise ValueError("a floored cell carries no SE")
        return self


OUTER_PROXY_KEYS: tuple[str, ...] = tuple(OuterSampleProxies.model_fields)

# Here because the `promptpotter` connector declares it too and may not import `application/runner`.
INNER_RESULT_KEY = "final_ranking"
# The facts no term names (the θ series and its reason): columns a reader shows, never a ranked term.
INNER_FACTS_KEY = "inner"
# The per-row matrix the held-out area reads (`BenchCurve.rows`), banked whole on the cell's row.
BENCH_ROWS_KEY = "bench_rows"
# The content id of the campaign the cell ran (`inner/spawn.py::inner_campaign_id`): what it is and the edits laid
# on it, never where it ran, which its reader finds by the cycle that bought the answer.
INNER_CAMPAIGN_KEY = "inner_campaign"


def _term(name: str, description: str, kind: Literal["number", "text", "many"] = "number") -> CellBinding:
    return CellBinding(name=name, source="connector", description=description, kind=kind)


# The `promptpotter` connector's cell bindings (`Connector.cell_bindings`): its ranked terms, then what it reports.
INNER_CELL_BINDINGS: tuple[CellBinding, ...] = (
    _term("floored", "1 where the optimizer prompt spoiled the inner campaign, else 0."),
    _term("held_out_lift", "The inner campaign's mean lift over its origin on its held-out rows."),
    _term("held_out_origin", "The inner origin's headline on the held-out rows."),
    _term("held_out_final_lift", "The held-out lift the inner campaign ended on."),
    _term("final_lift", "The paired fitness lift over its origin the inner campaign ended on."),
    _term("peak_lift", "The best paired fitness lift over its origin the inner campaign reached."),
    _term("rounds", "Rounds the inner campaign ran."),
    _term("round_budget", "Rounds the inner campaign was allowed."),
    _term("model_calls", "Model calls the inner campaign made, replays included; their dollars are `cost`."),
    _term(INNER_FACTS_KEY, "The inner campaign's facts no ranked term names: its θ series and its reason.", "many"),
    _term(BENCH_ROWS_KEY, "The per-row matrix the held-out area reads, banked whole.", "many"),
    _term(INNER_CAMPAIGN_KEY, "The content id of the campaign the cell ran.", "text"),
    _term("held_out_lift_se", "The held-out lift's SE, a precision no formula reads."),
)

# Each reported key's `InnerCellFacts` field: the fact rides ONCE, under the key, never in `inner`.
_FACT_OF_KEY: dict[str, str] = {
    "held_out_origin": "bench_origin_level",
    "held_out_final_lift": "bench_final_lift",
    "final_lift": "final_lift",
    "peak_lift": "peak_lift",
    "rounds": "rounds_ran",
    "round_budget": "round_budget",
    "model_calls": "model_calls",
}


class _HoldsItsProxies(FrozenModel):
    @model_validator(mode="after")
    def _proxies_hold(self) -> Self:
        OuterSampleProxies.model_validate({key: getattr(self, key) for key in OUTER_PROXY_KEYS})
        return self


def _reported(info: FieldInfo) -> tuple[Any, FieldInfo]:
    """A key the report left out (`inner_cell_report` drops a ``None``) reads ``None``."""
    held = copy(info)
    if held.is_required() and NoneType in get_args(info.annotation):
        held.default = None
    return info.annotation, held


_FACTS = InnerCellFacts.model_fields
_UNKEYED: dict[str, Any] = {f: (i.annotation, i) for f, i in _FACTS.items() if f not in _FACT_OF_KEY.values()}
_REPORT: dict[str, Any] = {k: _reported(i) for k, i in OuterSampleProxies.model_fields.items()} | {
    **{key: _reported(_FACTS[field]) for key, field in _FACT_OF_KEY.items()},
    INNER_FACTS_KEY: (create_model("InnerFacts", __base__=FrozenModel, **_UNKEYED), ...),
    BENCH_ROWS_KEY: (Any, None),
    INNER_CAMPAIGN_KEY: (Any, None),
}
# The report a recursion row is held to (`Connector.cell_report_model`), which the archive's reader proves a row
# by alone (`read_inner_report`) and the landing key hashes: `inner` holds the facts no key carries.
InnerCellReport: type[BaseModel] = create_model("InnerCellReport", __base__=_HoldsItsProxies, **_REPORT)
assert set(_REPORT) == {row.name for row in INNER_CELL_BINDINGS}, "a reported key went unreported"


def inner_cell_report(facts: InnerCellFacts, proxies: OuterSampleProxies) -> dict[str, object]:
    """An absent value is a key left out: a bound 0 would score a measurement nobody took."""
    dumped = facts.model_dump(mode="json")
    reported = {**proxies.model_dump(), **{key: dumped[field] for key, field in _FACT_OF_KEY.items()}}
    return {
        **{key: value for key, value in reported.items() if value is not None},
        INNER_FACTS_KEY: {k: v for k, v in dumped.items() if k not in _FACT_OF_KEY.values()},
    }


def read_inner_report(pipeline: PipelineData) -> None:
    """The recursion's report proven by `InnerCellReport`, a no-op on any other row: what the archive's one
    reader (`measurement_archive.py::answer_of`) refuses, the landing drops."""
    if INNER_FACTS_KEY in pipeline.cell_report:
        InnerCellReport.model_validate(pipeline.cell_report)


def inner_facts_of(pipeline: PipelineData) -> InnerCellFacts | None:
    """Written by the recursion alone, so a row carrying it IS an L4 outer row."""
    report = pipeline.cell_report
    raw: Any = report.get(INNER_FACTS_KEY)
    if raw is None:
        return None
    return InnerCellFacts.model_validate({**raw, **{field: report.get(key) for key, field in _FACT_OF_KEY.items()}})


def nodes_banked(pipeline: PipelineData) -> frozenset[str]:
    """Each node an in-process cell's run banked a call of: its inner run's where it reports one (its terminal
    there stamps the config it consumed, never a call), else the node it reached and each it was billed for."""
    if (inner := inner_facts_of(pipeline)) is not None:
        return frozenset(inner.nodes_called)
    reached = () if pipeline.terminal_node is None else (pipeline.terminal_node,)
    return frozenset((*reached, *pipeline.step_tokens))


def outer_proxies_of(pipeline: PipelineData) -> OuterSampleProxies | None:
    """The scored term's one reader; ``None`` on a row the recursion did not write."""
    report = pipeline.cell_report
    if INNER_FACTS_KEY not in report:
        return None
    # A floored cell's report leaves its lift out.
    return OuterSampleProxies.model_validate({key: report.get(key) for key in OUTER_PROXY_KEYS})


def series_reason(result: CycleResult) -> ThetaCaveat | SeriesGap | None:
    """Why the search split's θ trajectory differences nothing; ``None`` where it does."""
    series = result.level_series
    if series is None:
        return SeriesGap.NEVER_STARTED
    if any(series.levels[r] is None for r in series.rounds):
        return SeriesGap.UNREAD_ROUND
    for rnd in series.rounds:
        read = series.levels[rnd]
        if read is not None and withheld(read.caveat):
            return read.caveat
    if len(series.rounds) < 2:
        return SeriesGap.NO_L1_ROUND
    return None


def parent_levels(result: CycleResult) -> tuple[float, list[float]] | None:
    """``None`` where the series differences nothing (`series_reason` names why)."""
    series = result.level_series
    if series is None or series_reason(result) is not None:
        return None
    levels = [level.theta for rnd in series.rounds if (level := series.level(rnd)) is not None]
    return levels[0], levels[1:]


def _ladder_lifts(result: CycleResult) -> tuple[float, float] | None:
    """The line's final and peak picks on its paired-lift ladder (origin 0), in fitness units; ``None``
    where it closed no round past its origin or a rung of it was never read."""
    picks = {} if result.lift_levels is None else result.lift_levels.picks
    climbed = [picks[n] for n in sorted(picks) if n > 0]
    if not climbed or None in climbed:
        return None
    read = [level for level in climbed if level is not None]
    return read[-1], max(read)


def inner_cell_facts(result: CycleResult) -> InnerCellFacts:
    held = parent_levels(result)
    origin = None if held is None else held[0]
    levels = [] if held is None else held[1]
    padded = _held_forward(levels, result)
    series, curve = result.level_series, result.final.curve
    bench_origin = None if curve is None else curve.origin
    bench_last = curve.levels[-1] if curve is not None and curve.levels else None
    lifts = _ladder_lifts(result)
    return InnerCellFacts(
        origin_level=origin,
        final_lift=None if lifts is None else lifts[0],
        peak_lift=None if lifts is None else lifts[1],
        mean_round_delta=None if origin is None else sum(padded) / len(padded) - origin,
        series_reason=series_reason(result),
        rounds_ran=result.n_rounds_after_origin,
        round_budget=result.final.round_budget,
        model_calls=sum(bucket.calls for bucket in result.spend.by_node.values()),
        bench_origin_level=bench_origin,
        bench_final_lift=(None if bench_origin is None or bench_last is None else bench_last - bench_origin),
        # One scale for every level (`LevelSeries.stamp`): its first fitted reading names it.
        calibration_model=next(
            (
                read.calibration_model
                for read in (series.levels.values() if series is not None else ())
                if isinstance(read, AbilityReading) and read.calibration_model is not None
            ),
            None,
        ),
        nodes_called=sorted(result.spend.by_node),
    )


def inner_step_tokens(result: CycleResult) -> dict[str, StepUsage]:
    """What the inner run read, wrote and incurred, a step per node that called, a replay as the send it stands for; no
    cost where a call held no price, and each no-price send that counted no token an attempt left unreported."""
    steps: dict[str, StepUsage] = {}
    for node, bucket in result.spend.by_node.items():
        tokens, unpriced = bucket.incurred_tokens, bucket.unpriced_parts
        if not (tokens.total or bucket.incurred_usd or bucket.incurred_floor):
            continue
        steps[node] = StepUsage(
            tokens=tokens,
            cost_usd=None if bucket.incurred_floor else bucket.incurred_usd,
            unreported_attempts=unpriced if unpriced and not bucket.unpriced_tokens else 0,
        )
    return steps


def _held_forward(levels: Sequence[float], result: CycleResult) -> list[float]:
    """Padded forward to the ROUND BUDGET: a mean over the series length is a different estimand per cell."""
    if not levels:
        return []
    budget = max(result.final.round_budget, len(levels))
    return [*levels, *([levels[-1]] * (budget - len(levels)))]


def _spoiled(rnd: Round) -> bool:
    """No proposal reached a cell, whatever the reply's failure: an empty panel is spoiled too."""
    return all(arm.invalid for arm in rnd.proposed.values())


class AbortOwner(StrEnum):
    """Who an ``OPTIMIZER_ABORT`` belongs to: read off what its line filed, never the abort's words."""

    PROMPT = "prompt"
    UPSTREAM = "upstream"


def abort_owner(rounds: Sequence[Round]) -> AbortOwner:
    """UPSTREAM where a round its line spent filed a cell the configuration does not answer for
    (`MeasuredCell.hole`): a fault no framing refinement fixes, whatever the abort said."""
    faulted = any(cell.facts.hole for rnd in rounds for sheet in rnd.held_rows.cells.values() for cell in sheet)
    return AbortOwner.UPSTREAM if faulted else AbortOwner.PROMPT


def floor_reason(result: CycleResult, rounds: Sequence[Round]) -> str | None:
    """Optimizer-prompt-OWNED, so FLOORED rather than excluded: it is reproducible, hence evidence.
    *rounds* are the rounds its line spent (`bench/line.py::LineSpan.own`)."""
    if result.end.reason is StopReason.OPTIMIZER_ABORT:
        if abort_owner(rounds) is AbortOwner.UPSTREAM:
            return None
        return floor_words(result.end.reason, len(rounds))
    if stop_reason_outcome(result.end.reason) is not StopOutcome.SUCCESS:
        return None
    if rounds and all(_spoiled(r) for r in rounds):
        return floor_words(result.end.reason, len(rounds))
    return None


def floor_words(stop: StopReason, spent: int) -> str:
    """A floor in words, worded at the read off its run (its stop and the rounds its line spent),
    never filed with the cell: `floor_reason` asks the abort first, so a floored abort is one."""
    if stop is StopReason.OPTIMIZER_ABORT:
        return "its optimizer prompt terminated the inner campaign (optimizer_abort)"
    return f"no proposal of its {spent} L1 round(s) reached a cell: a reply that yielded none, or only invalid edits"


def compute_outer_proxies(result: CycleResult, rounds: Sequence[Round]) -> OuterSampleProxies:
    """A floor is scored by the formula reading `floored`, never by a lift nobody measured. Past
    it, a SUCCESS ``StopOutcome`` or an upstream-owned abort is a measurement, its area read over
    the rounds it ran: any other cut-short run reads flawless to every aggregate."""
    if floor_reason(result, rounds) is not None:
        return OuterSampleProxies(floored=1, held_out_lift=None, held_out_lift_se=None)
    outcome = stop_reason_outcome(result.end.reason)
    if outcome is not StopOutcome.SUCCESS and result.end.reason is not StopReason.OPTIMIZER_ABORT:
        # The inner cycle forwarded its own spend onto the outer ledger as it ran.
        raise CellUnscoreableError(
            f"it did not end on its own terms — {outcome} (stop_reason={result.end.reason}); "
            "its trajectory was cut short by something the optimizer prompt does not own",
            spent={},
        )
    curve = result.final.curve
    state = result.bench.state if curve is None else curve.state
    if curve is None or curve.area is None:
        raise CellUnscoreableError(f"its held-out area reads {state}: {READING_STATE_INFO[state].sentence}", spent={})
    held = curve.area.estimate
    return OuterSampleProxies(floored=0, held_out_lift=held.value, held_out_lift_se=held.se)


class PanelPrecision(FrozenModel):
    """How sharply each cell was measured, against how far apart the cells landed."""

    # In headline points on the held-out rows, never fitness: a cell's precision cannot cross the user-editable scoring
    # formula. sqrt(mean over cells of (se_variant² + se_origin²)): the spread if every cell had ONE true value.
    estimation_sd: float
    # Sample SD (n−1) of the per-cell paired diffs. Contains `estimation_sd` plus any real spread.
    observed_sd: float
    n_cells: int
    # No RATIO of the two is served: a clamped share rounds noise above the total spread into "100% noise".


def _lift(pipeline: PipelineData) -> float | None:
    held = outer_proxies_of(pipeline)
    return None if held is None else held.held_out_lift


def _lift_se(pipeline: PipelineData) -> float | None:
    held = outer_proxies_of(pipeline)
    return None if held is None else held.held_out_lift_se


def cell_values(rows: Iterable[GradedCell], read: Callable[[PipelineData], float | None]) -> dict[str, float]:
    """Keyed by QUERY: a per-campaign ``position`` names a different cell in each campaign."""
    acc: dict[str, list[float]] = {}
    for r in rows:
        value = read(r.facts.pipeline)
        if value is not None:
            acc.setdefault(r.facts.query, []).append(value)
    return {cell: sum(v) / len(v) for cell, v in acc.items()}


def outer_cells(rows: Iterable[GradedCell]) -> tuple[GradedCell, ...]:
    """The cells `panel_precision` and `seat_contrast` read: those an inner run's recursion wrote."""
    return tuple(r for r in rows if outer_proxies_of(r.facts.pipeline) is not None)


def seat_contrast(variant_rows: Sequence[GradedCell], origin_rows: Sequence[GradedCell]) -> str | None:
    """The arm's held-out lift over the origin, no price in it, beside each one's mean dollars, replays included, on
    the seats both hold them for; ``None`` where they share no measured seat."""

    def paired(read: Callable[[PipelineData], float | None]) -> tuple[list[float], list[float]]:
        held, origin = cell_values(variant_rows, read), cell_values(origin_rows, read)
        seats = sorted(held.keys() & origin.keys())
        return [held[s] for s in seats], [origin[s] for s in seats]

    lifts, usd = paired(_lift), paired(lambda p: step_cost(p.step_tokens))
    if not (n := len(lifts[0])):
        return None
    value, lo, hi, _, se = paired_mean_t(*lifts)
    lift = Estimate(value=value, ci_lo=lo, ci_hi=hi, n=n, se=se, unit="score", form="lift")
    held, origin = (usd_text(sum(u) / len(u)) if u else "unknown" for u in usd)
    return f"held-out lift {lift.text} ({n} seats) · {held} a seat to the origin's {origin} ({len(usd[0])} seats)"


def panel_precision(variant_rows: Sequence[GradedCell], origin_rows: Sequence[GradedCell]) -> PanelPrecision | None:
    """``None`` below two cells both arms measured: a fabricated 0.0 would read as a perfect instrument."""
    # Two reads, not one tuple: an estimate can carry its lift and no SE.
    v_lift, o_lift = cell_values(variant_rows, _lift), cell_values(origin_rows, _lift)
    v_se, o_se = cell_values(variant_rows, _lift_se), cell_values(origin_rows, _lift_se)
    cells = sorted(v_lift.keys() & o_lift.keys() & v_se.keys() & o_se.keys())
    if len(cells) < 2:
        return None
    observed = sample_sd([v_lift[c] - o_lift[c] for c in cells])
    assert observed is not None
    estimation = (sum(v_se[c] ** 2 + o_se[c] ** 2 for c in cells) / len(cells)) ** 0.5
    return PanelPrecision(estimation_sd=float(estimation), observed_sd=observed, n_cells=len(cells))
