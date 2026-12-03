from __future__ import annotations

import functools
from collections.abc import Iterable, Mapping

from pydantic import Field, computed_field

from promptpotter.application.scoring.formula.compiler import (
    CompiledExpression,
    compile_expression,
)
from promptpotter.domain.fitness_fold import CELL_CHANNELS, cell_channels_of
from promptpotter.domain.l4.proxies import THETA_TERMS, inner_facts_of
from promptpotter.domain.paired_reading import Estimate, EstimateForm, MeasurandUnit
from promptpotter.domain.read_inputs import MEASURAND
from promptpotter.domain.ruler import CalibrationModel
from promptpotter.domain.scoring import GradedCell
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.errors import BadRequestError
from promptpotter.shared.statistics import paired_mean_t

CUSTOM_METRIC_PREFIX = "expr:"
CUSTOM_METRIC_KEY = "custom"


class MetricSpec(StrictModel):
    """One pickable metric. Served rather than restated in the browser, so a label and a unit have
    one owner and a picker cannot drift from what the server actually computed."""

    key: str
    label: str
    expression: str
    unit: MeasurandUnit
    form: EstimateForm = Field(
        description="`lift` where each value is a difference off an origin, so it reads signed; "
        "worded as an `Estimate` of this form is"
    )
    # `None` on a composed expression: `lift / latency` is up, `latency / lift` down, and nothing can tell.
    higher_is_better: bool | None
    description: str

    @computed_field  # type: ignore[prop-decorator]
    @property
    def axis_label(self) -> str:
        """What to CALL this metric's axis: the label, plus the unit only where the unit names
        something the reader does not already have. SERVED, so neither surface hand-writes the
        "unnamed" set below to derive it."""
        return self.label if self.unit in _UNNAMED_UNITS else f"{self.label} ({self.unit})"


_UNNAMED_UNITS: frozenset[MeasurandUnit] = frozenset({"rate", "score", "theta"})


def cell_channels(rows: Iterable[GradedCell]) -> dict[str, dict[str, float]]:
    """Keyed by the row's `query`: a per-campaign `position` names a different cell across campaigns."""
    sums: dict[str, dict[str, list[float]]] = {}
    for row in rows:
        answered = cell_channels_of(row.facts, row.grade)
        # No key for a row that answered nothing: an empty map reads as unscorable, not unmeasured.
        if not answered:
            continue
        per_cell = sums.setdefault(row.facts.query, {})
        for channel, value in answered.items():
            per_cell.setdefault(channel, []).append(value)
    return {
        cell: {channel: sum(vs) / len(vs) for channel, vs in channels.items()}
        for cell, channels in sums.items()
    }


def available_channels(
    channels_by_campaign: Mapping[str, dict[str, dict[str, float]]],
) -> frozenset[str]:
    """Intersected, not unioned: a channel only one campaign carries compares it against nothing."""
    per_campaign = [
        frozenset(channel for cell in cells.values() for channel in cell)
        for cells in channels_by_campaign.values()
    ]
    return frozenset.intersection(*per_campaign) if per_campaign else frozenset()


def cell_scales(rows: Iterable[GradedCell]) -> dict[str, CalibrationModel | None]:
    """Keyed as `cell_channels`: each L4 cell's own θ scale; a row carrying no inner facts reads on
    none and is absent."""
    return {
        row.facts.query: facts.calibration_model
        for row in rows
        if (facts := inner_facts_of(row.facts.pipeline)) is not None
    }


@functools.cache
def _reads_theta(expression: str) -> bool:
    """A custom `expr:` is typed `score`, so its names are what tell."""
    return bool(compile_expression(expression, source="metric").names & THETA_TERMS)


def scale_refusal(metric: MetricSpec, scales: Iterable[CalibrationModel | None]) -> str:
    """``""`` where the cells may pool; else why not: a θ-unit metric over more than one scale (a
    cold ruler, `None`, is a scale of its own)."""
    spanned = set(scales)
    if len(spanned) < 2 or not (metric.unit == "theta" or _reads_theta(metric.expression)):
        return ""
    named = ", ".join(sorted(model or "cold ruler" for model in spanned))
    return (
        f"{metric.axis_label} is read on each cell's own θ scale, and these cells span "
        f"{named}: a mean over them averages numbers on different rulers, so none is served."
    )


def merge_cells(
    values: dict[str, float], metric: MetricSpec, scales: Mapping[str, CalibrationModel | None]
) -> Estimate | None:
    """No bracket below two cells; ``None`` on none, or where `scale_refusal` refuses them."""
    ordered = [values[c] for c in sorted(values)]
    if not ordered or scale_refusal(metric, (scales[c] for c in values if c in scales)):
        return None
    # Unbounded: a merged metric may be a lift.
    value, lo, hi, _, se = paired_mean_t(ordered, [0.0] * len(ordered))
    return Estimate(
        value=value, ci_lo=lo, ci_hi=hi, n=len(ordered), se=se, unit=metric.unit, form=metric.form
    )


_ENTRIES: tuple[MetricSpec, ...] = (
    MetricSpec(
        key="final_lift",
        label="Final lift",
        expression="final_lift",
        unit="theta",
        form="lift",
        higher_is_better=True,
        description=(
            "Where the seed's inner campaign ENDED, against its own origin — not the mean over "
            "its round budget that the loop scores, so a run which peaked early and gave it back "
            "reads differently here."
        ),
    ),
    MetricSpec(
        key="peak_lift",
        label="Peak lift",
        expression="peak_lift",
        unit="theta",
        form="lift",
        higher_is_better=True,
        description="The best level the seed's inner campaign ever reached, against its own origin.",
    ),
    MetricSpec(
        key="origin",
        label="Origin level",
        expression="origin",
        unit="theta",
        form="level",
        higher_is_better=True,
        description=(
            "The floor each seed started from. Carried because a lift alone cannot say whether a "
            "cell began hard or easy."
        ),
    ),
    MetricSpec(
        key="rounds",
        label="Rounds run",
        expression="rounds",
        unit="rounds",
        form="level",
        higher_is_better=False,
        description="How many L1 rounds each seed's inner campaign got through before it stopped.",
    ),
    MetricSpec(
        key="round_budget",
        label="Rounds available",
        expression="round_budget",
        unit="rounds",
        form="level",
        higher_is_better=None,
        description=(
            "How many L1 rounds each seed's inner campaign was GIVEN. Read beside Rounds run: "
            "two of two is a cell that finished, two of twelve is one that stopped early."
        ),
    ),
    MetricSpec(
        key="unworked",
        label="Time not working",
        expression="unworked",
        unit="seconds",
        form="level",
        higher_is_better=False,
        description=(
            "Seconds the cell was blocked rather than working — the machine suspended, or queued "
            "behind the rate limiter another cell was using — and handed back to its deadline. "
            "Read it beside a slow cell: it separates one that was slow from a box that was "
            "oversubscribed while it ran. Blank where the backend declares no envelope, which is "
            "no reading rather than a clean one."
        ),
    ),
    MetricSpec(
        key="latency",
        label="Time to reply",
        expression="latency",
        unit="seconds",
        form="level",
        higher_is_better=False,
        description=(
            "Seconds across the pipeline's steps, as measured when the cell was scored. A replayed "
            "cell reports what it cost to run, not what the replay cost."
        ),
    ),
    MetricSpec(
        key="cost",
        label="Cost",
        expression="cost",
        unit="usd",
        form="level",
        higher_is_better=False,
        description=(
            "Dollars per cell. On the recursion that is the seed's whole inner campaign; elsewhere "
            "it is the sample's own priced steps. Unavailable rather than free where nothing "
            "priced it."
        ),
    ),
    MetricSpec(
        key="tokens",
        label="Tokens",
        expression="tokens",
        unit="tokens",
        form="level",
        higher_is_better=False,
        description="Tokens per cell, on the same two sources as Cost.",
    ),
    MetricSpec(
        key="rank",
        label="Ground-truth rank",
        expression="ground_truth_rank",
        unit="rank",
        form="level",
        higher_is_better=False,
        description="Where the true answer landed in the pipeline's ranking. Lower is better.",
    ),
)
assert {m.expression for m in _ENTRIES if m.unit == "theta"} == THETA_TERMS, (
    "one spelling of a θ-unit term"
)


def catalogue_for(available: frozenset[str]) -> tuple[MetricSpec, ...]:
    out = [_FITNESS] if "fitness" in available else []
    out.extend(m for m in _ENTRIES if m.expression in available)
    return tuple(out)


_FITNESS = MetricSpec(
    key=MEASURAND,
    label="Fitness",
    expression="fitness",
    unit="score",
    form="level",
    higher_is_better=True,
    description=(
        "The value each cell was scored at, under the one formula every campaign here declares. "
        "A cell here is a sample, which has no origin of its own to lift over."
    ),
)


def compile_metric(expression: str, available: frozenset[str]) -> CompiledExpression:
    """Checked against every core channel and the selection's own: a core one no row answers is
    unscorable, never refused."""
    compiled = compile_expression(expression, source="compare metric expression")
    known = set(CELL_CHANNELS) | available
    if unknown := compiled.names - known:
        raise BadRequestError(
            f"Metric expression {expression!r} names {sorted(unknown)}, which no cell carries. "
            f"Available: {sorted(known)}."
        )
    return compiled


def resolve_metric(
    selector: str, available: frozenset[str]
) -> tuple[MetricSpec, CompiledExpression]:
    if selector.startswith(CUSTOM_METRIC_PREFIX):
        expression = selector[len(CUSTOM_METRIC_PREFIX) :].strip()
        if not expression:
            raise BadRequestError(f"{CUSTOM_METRIC_PREFIX!r} was given no expression.")
        return (
            MetricSpec(
                key=CUSTOM_METRIC_KEY,
                label=expression,
                expression=expression,
                unit="score",
                form="level",
                higher_is_better=None,
                description="Composed from the channels this selection carries.",
            ),
            compile_metric(expression, available),
        )

    catalogue = catalogue_for(available)
    named = next((m for m in catalogue if m.key == selector), None)
    if named is None:
        offered = sorted(m.key for m in catalogue)
        raise BadRequestError(
            f"Metric {selector!r} is not one this selection can answer. It offers "
            f"{offered or 'nothing — no channel is carried by every campaign here'}, or "
            f"'{CUSTOM_METRIC_PREFIX}<expression>' over {sorted(available)}."
        )
    return (named, compile_metric(named.expression, available))
