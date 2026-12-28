from collections.abc import Iterable, Mapping

from pydantic import Field, computed_field

from promptpotter.application.scoring.formula.compiler import CompiledExpression, compile_expression, unit_said
from promptpotter.domain.cell_bindings import CELL_BINDINGS
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fitness_fold import CELL_CHANNELS, cell_channels_of, mean_level
from promptpotter.domain.l4.proxies import INNER_CELL_BINDINGS
from promptpotter.domain.paired_reading import Estimate, EstimateForm, MeasurandUnit
from promptpotter.domain.read_inputs import MEASURAND
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.errors import BadRequestError
from promptpotter.shared.statistics import paired_mean_t

CUSTOM_METRIC_PREFIX = "expr:"
CUSTOM_METRIC_KEY = "custom"


class MetricSpec(StrictModel):
    """One pickable metric, served so a label and a unit have one owner and a picker cannot drift from the server."""

    key: str
    label: str
    expression: str
    unit: MeasurandUnit
    form: EstimateForm = Field(description="`lift` where each value is a difference off an origin, so it reads signed")
    binary: bool = Field(description="DECLARED: every cell reads 0 or 1")
    # `None` on a composed expression: `lift / latency` is up, `latency / lift` down, and nothing can tell.
    higher_is_better: bool | None
    description: str

    @computed_field  # type: ignore[prop-decorator]
    @property
    def axis_label(self) -> str:
        """The label, plus the unit only where it names something new; served, so no surface hand-writes the set."""
        return self.label if self.unit in _UNNAMED_UNITS else f"{self.label} ({self.unit})"


_UNNAMED_UNITS: frozenset[MeasurandUnit] = frozenset({"rate", "score", "theta", "none"})


def cell_channels(sheet: CellSheet) -> dict[str, dict[str, float]]:
    """Keyed by the row's `query`: a per-campaign `position` names a different cell across campaigns."""
    sums: dict[str, dict[str, list[float]]] = {}
    for row in sheet:
        answered = cell_channels_of(row.facts, row.grade)
        # No key for a row that answered nothing: an empty map reads as unscorable, not unmeasured.
        if not answered:
            continue
        per_cell = sums.setdefault(row.facts.query, {})
        for channel, value in answered.items():
            per_cell.setdefault(channel, []).append(value)
    return {cell: {channel: sum(vs) / len(vs) for channel, vs in channels.items()} for cell, channels in sums.items()}


def available_channels(channels_by_campaign: Mapping[str, dict[str, dict[str, float]]]) -> frozenset[str]:
    """Intersected, not unioned: a channel only one campaign carries compares it against nothing."""
    per_campaign = [
        frozenset(channel for cell in cells.values() for channel in cell) for cells in channels_by_campaign.values()
    ]
    return frozenset.intersection(*per_campaign) if per_campaign else frozenset()


def channel_units(sheets: Iterable[CellSheet]) -> dict[str, MeasurandUnit]:
    """Each channel's unit: its binding's, or the one every cell filed its reading in."""
    units: dict[str, set[MeasurandUnit]] = {
        row.name: {row.unit} for row in (*CELL_BINDINGS.values(), *INNER_CELL_BINDINGS) if row.unit is not None
    }
    for cell in (cell for sheet in sheets for cell in sheet):
        for name, value in cell.facts.pipeline.cell_report.items():
            if (held := Estimate.filed(value)) is not None:
                units.setdefault(name, set()).add(held.unit)
    return {name: next(iter(said)) for name, said in units.items() if len(said) == 1}


def merge_cells(values: dict[str, float], metric: MetricSpec) -> Estimate | None:
    """``None`` on no cell. A level is banded where its support is known, the fitness part's alone."""
    ordered = [values[c] for c in sorted(values)]
    if not ordered:
        return None
    if metric.form == "level":
        return mean_level(ordered, binary=metric.binary, unit=metric.unit, banded=metric.key == MEASURAND)
    value, lo, hi, _, se = paired_mean_t(ordered, [0.0] * len(ordered))
    return Estimate(value=value, ci_lo=lo, ci_hi=hi, n=len(ordered), se=se, unit=metric.unit, form="lift")


def _row(
    key: str,
    label: str,
    unit: MeasurandUnit,
    form: EstimateForm,
    better: bool | None,
    expr: str,
    *,
    binary: bool = False,
    description: str,
) -> MetricSpec:
    return MetricSpec(
        key=key,
        label=label,
        expression=expr,
        unit=unit,
        form=form,
        binary=binary,
        higher_is_better=better,
        description=description,
    )


_DESCRIPTIONS = {
    "final_lift": "Where the seed's inner campaign ENDED on its paired-lift ladder: each pick's paired fitness lift over "
    "the prompt it was read against, summed from its own origin. Not the held-out lift the loop scores.",
    "peak_lift": "The highest the seed's inner campaign ever stood on its paired-lift ladder, over its own origin.",
    "rounds": "How many L1 rounds each seed's inner campaign got through before it stopped.",
    "round_budget": "How many L1 rounds each seed's inner campaign was GIVEN. Read beside Rounds run: two of two is a "
    "cell that finished, two of twelve is one that stopped early.",
    "unworked": "Seconds the cell was blocked rather than working — the machine suspended, or queued behind the rate "
    "limiter another cell was using — and handed back to its deadline. Read it beside a slow cell: it separates one "
    "that was slow from a box that was oversubscribed while it ran. Blank where the backend declares no envelope, "
    "which is no reading rather than a clean one.",
    "latency": "Seconds across the pipeline's steps, as measured when the cell was scored. A replayed cell reports what "
    "it cost to run, not what the replay cost.",
    "cost": "Dollars per cell. On the recursion that is the seed's whole inner campaign; elsewhere it is the sample's "
    "own priced steps. Unavailable rather than free where nothing priced it.",
    "tokens": "Tokens per cell, on the same two sources as Cost.",
    "rank": "Where the true answer landed in the pipeline's ranking. Lower is better.",
}
# Each is described by its `_DESCRIPTIONS` entry.
_ENTRIES: tuple[tuple[str, str, str, EstimateForm, bool | None], ...] = (
    ("final_lift", "final_lift", "Final lift", "lift", True),
    ("peak_lift", "peak_lift", "Peak lift", "lift", True),
    ("rounds", "rounds", "Rounds run", "level", False),
    ("round_budget", "round_budget", "Rounds available", "level", None),
    ("unworked", "unworked", "Time not working", "level", False),
    ("latency", "latency", "Time to reply", "level", False),
    ("cost", "cost", "Cost", "level", False),
    ("tokens", "tokens", "Tokens", "level", False),
    ("rank", "ground_truth_rank", "Ground-truth rank", "level", False),
)


def catalogue_for(
    available: frozenset[str], evaluator: Evaluator, units: Mapping[str, MeasurandUnit]
) -> tuple[MetricSpec, ...]:
    """The Fitness row reads the part *evaluator*, the grader, gives the role."""
    facts = evaluator.role("fitness")
    fitness = _row(
        MEASURAND,
        "Fitness",
        facts.unit,
        "level",
        True,
        evaluator.part("fitness"),
        binary=facts.binary,
        description="The value each cell was scored at, under the one formula every campaign here declares. A cell "
        "here is a sample, which has no origin of its own to lift over.",
    )
    channels = (
        _row(key, label, units.get(name, "none"), form, better, name, description=_DESCRIPTIONS[key])
        for key, name, label, form, better in _ENTRIES
    )
    return tuple(m for m in (fitness, *channels) if m.expression in available)


def compile_metric(expression: str, available: frozenset[str]) -> CompiledExpression:
    """Checked against every core channel and the namespace (the selection's channels and the grader's parts): a core
    one no row answers is unscorable, never refused."""
    compiled = compile_expression(expression, source="compare metric expression")
    known = set(CELL_CHANNELS) | available
    if unknown := compiled.names - known:
        raise BadRequestError(
            f"Metric expression {expression!r} names {sorted(unknown)}, which no cell carries. "
            f"Available: {sorted(known)}."
        )
    return compiled


def resolve_metric(
    selector: str, available: frozenset[str], evaluator: Evaluator, units: Mapping[str, MeasurandUnit]
) -> tuple[MetricSpec, CompiledExpression]:
    if selector.startswith(CUSTOM_METRIC_PREFIX):
        expression = selector[len(CUSTOM_METRIC_PREFIX) :].strip()
        if not expression:
            raise BadRequestError(f"{CUSTOM_METRIC_PREFIX!r} was given no expression.")
        compiled = compile_metric(expression, available)
        return (
            _row(
                CUSTOM_METRIC_KEY,
                expression,
                unit_said(compiled, evaluator.facts, units),
                "level",
                None,
                expression,
                description="Composed from the channels this selection carries.",
            ),
            compiled,
        )

    catalogue = catalogue_for(available, evaluator, units)
    named = next((m for m in catalogue if m.key == selector), None)
    if named is None:
        offered = sorted(m.key for m in catalogue)
        raise BadRequestError(
            f"Metric {selector!r} is not one this selection can answer. It offers "
            f"{offered or 'nothing — no channel is carried by every campaign here'}, or "
            f"'{CUSTOM_METRIC_PREFIX}<expression>' over {sorted(available)}."
        )
    return (named, compile_metric(named.expression, available))
