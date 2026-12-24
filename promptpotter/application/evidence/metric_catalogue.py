from collections.abc import Mapping

from pydantic import Field, computed_field

from promptpotter.application.scoring.formula.compiler import CompiledExpression, compile_expression
from promptpotter.domain.fitness_fold import CELL_CHANNELS, cell_channels_of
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
    # `None` on a composed expression: `lift / latency` is up, `latency / lift` down, and nothing can tell.
    higher_is_better: bool | None
    description: str

    @computed_field  # type: ignore[prop-decorator]
    @property
    def axis_label(self) -> str:
        """The label, plus the unit only where it names something new; served, so no surface hand-writes the set."""
        return self.label if self.unit in _UNNAMED_UNITS else f"{self.label} ({self.unit})"


_UNNAMED_UNITS: frozenset[MeasurandUnit] = frozenset({"rate", "score", "theta"})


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


def merge_cells(values: dict[str, float], metric: MetricSpec) -> Estimate | None:
    """No bracket below two cells; ``None`` on none."""
    ordered = [values[c] for c in sorted(values)]
    if not ordered:
        return None
    # Unbounded: a merged metric may be a lift.
    value, lo, hi, _, se = paired_mean_t(ordered, [0.0] * len(ordered))
    return Estimate(value=value, ci_lo=lo, ci_hi=hi, n=len(ordered), se=se, unit=metric.unit, form=metric.form)


def _row(
    key: str,
    label: str,
    unit: MeasurandUnit,
    form: EstimateForm,
    better: bool | None,
    expr: str = "",
    *,
    description: str,
) -> MetricSpec:
    return MetricSpec(
        key=key,
        label=label,
        expression=expr or key,
        unit=unit,
        form=form,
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
# (key, label, unit, form, higher_is_better[, expression]); each row's description is its `_DESCRIPTIONS` entry.
_ENTRIES: tuple[MetricSpec, ...] = tuple(
    _row(*fields, description=_DESCRIPTIONS[fields[0]])
    for fields in (
        ("final_lift", "Final lift", "score", "lift", True),
        ("peak_lift", "Peak lift", "score", "lift", True),
        ("rounds", "Rounds run", "rounds", "level", False),
        ("round_budget", "Rounds available", "rounds", "level", None),
        ("unworked", "Time not working", "seconds", "level", False),
        ("latency", "Time to reply", "seconds", "level", False),
        ("cost", "Cost", "usd", "level", False),
        ("tokens", "Tokens", "tokens", "level", False),
        ("rank", "Ground-truth rank", "rank", "level", False, "ground_truth_rank"),
    )
)


def catalogue_for(available: frozenset[str], fitness: str) -> tuple[MetricSpec, ...]:
    """*fitness* is the part the grader's `graded_parts` gives the role: the Fitness row reads that part."""
    out = [_fitness(fitness)] if fitness in available else []
    out.extend(m for m in _ENTRIES if m.expression in available)
    return tuple(out)


def _fitness(part: str) -> MetricSpec:
    return _row(
        MEASURAND,
        "Fitness",
        "score",
        "level",
        True,
        part,
        description="The value each cell was scored at, under the one formula every campaign here declares. A cell "
        "here is a sample, which has no origin of its own to lift over.",
    )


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


def resolve_metric(selector: str, available: frozenset[str], fitness: str) -> tuple[MetricSpec, CompiledExpression]:
    if selector.startswith(CUSTOM_METRIC_PREFIX):
        expression = selector[len(CUSTOM_METRIC_PREFIX) :].strip()
        if not expression:
            raise BadRequestError(f"{CUSTOM_METRIC_PREFIX!r} was given no expression.")
        return (
            _row(
                CUSTOM_METRIC_KEY,
                expression,
                "score",
                "level",
                None,
                expression,
                description="Composed from the channels this selection carries.",
            ),
            compile_metric(expression, available),
        )

    catalogue = catalogue_for(available, fitness)
    named = next((m for m in catalogue if m.key == selector), None)
    if named is None:
        offered = sorted(m.key for m in catalogue)
        raise BadRequestError(
            f"Metric {selector!r} is not one this selection can answer. It offers "
            f"{offered or 'nothing — no channel is carried by every campaign here'}, or "
            f"'{CUSTOM_METRIC_PREFIX}<expression>' over {sorted(available)}."
        )
    return (named, compile_metric(named.expression, available))
