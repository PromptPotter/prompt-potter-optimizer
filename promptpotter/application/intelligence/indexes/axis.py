from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field
from itertools import combinations, pairwise

from promptpotter.application.intelligence.indexes.sample import (
    FailureModeCount,
    SampleIndex,
    SampleRecord,
)
from promptpotter.domain.arms import is_leader_eligible
from promptpotter.domain.paired_reading import MeasurandUnit, level_text
from promptpotter.domain.pipeline_params import PARAM_FORBIDDEN_KEYS
from promptpotter.domain.pipeline_schema import LocusKind, PipelineSchema
from promptpotter.domain.round import Round

NOISE_THRESHOLD: float = 0.02


_PEAKED = (
    ", PEAKED — do not mutate unless the critique names this axis or exploration_budget=wide rebut"
)


def _fmt_axis_rankings(rankings: list[AxisImpact], peaked: frozenset[str]) -> str:
    """Peakedness is tagged INLINE: on its own line L1 reads "highest effect ⇒ mutate" past it."""
    return "; ".join(
        f"{a.axis} (effect={a.effect_size:.3f}, {a.classification}"
        f"{_PEAKED if a.axis in peaked else ''})"
        for a in rankings
    )


def _fmt_clusters(clusters: list[FailureModeCount]) -> str:
    return "; ".join(
        f"{c.failure_mode} ({c.fraction:.0%}, {c.sample_count} samples)" for c in clusters
    )


def _fmt_persistent_failures(persistent: list[SampleRecord]) -> str:
    intractable = [q for q in persistent if q.hit_rate == 0]
    chronic = [q for q in persistent if q.hit_rate > 0]
    parts: list[str] = []
    if intractable:
        parts.append(f"{len(intractable)} intractable (never hit in any config)")
    if chronic:
        parts.append(f"{len(chronic)} chronic (recently failing but hit_rate > 0)")
    return "; ".join(parts)


@dataclass
class ValueRecord:
    value_preview: str
    # Over the ARMS carrying the value, each its fold's level once: never a level of cells.
    arm_mean: float


@dataclass
class AxisImpact:
    axis: str
    effect_size: float
    classification: str
    top_values: list[ValueRecord] = field(default_factory=list)


class AxisIndex:
    """Ranks the loci of the cycle's own measured arms; its failure readings remember as its
    sample index does."""

    def __init__(
        self, sample_index: SampleIndex, schema: PipelineSchema, fitness_unit: MeasurandUnit
    ) -> None:
        self.sample_index = sample_index
        self._schema = schema
        self._fitness_unit = fitness_unit
        self._axis_values: dict[str, dict[str, list[float]]] = defaultdict(
            lambda: defaultdict(list),
        )
        self._axis_kinds: dict[str, LocusKind] = {}

    def peaked_axes(self) -> frozenset[str]:
        return frozenset(
            axis for axis in self._axis_values if self._axis_value_trend(axis) == "peaked"
        )

    def axis_rankings(self, only: LocusKind | None) -> list[AxisImpact]:
        """``None`` ranks every kind."""
        impacts = [
            self._compute_axis_impact(axis, vals)
            for axis, vals in self._axis_values.items()
            if axis.partition(".")[2] not in PARAM_FORBIDDEN_KEYS
            and only in (None, self._axis_kinds[axis])
        ]
        return sorted(impacts, key=lambda a: -a.effect_size)

    def _exhausted_axes(self, only: LocusKind | None) -> list[AxisImpact]:
        """Four values or more tested, none moving the arms past the noise; least effect first."""
        out = [
            i
            for i in self.axis_rankings(only)
            if len(self._axis_values[i.axis]) >= 4 and i.effect_size <= NOISE_THRESHOLD
        ]
        return sorted(out, key=lambda a: a.effect_size)

    def _axis_value_trend(self, axis: str) -> str:
        pairs: list[tuple[float, float]] = []
        for v, accs in self._axis_values.get(axis, {}).items():
            if not accs:
                continue
            try:
                pairs.append((float(v), sum(accs) / len(accs)))
            except (ValueError, TypeError):
                return "non_numeric"
        if len(pairs) < 3:
            return "flat"
        means = [m for _, m in sorted(pairs)]
        deltas = [b - a for a, b in pairwise(means)]
        pos = sum(1 for d in deltas if d > NOISE_THRESHOLD)
        neg = sum(1 for d in deltas if d < -NOISE_THRESHOLD)
        if pos > len(deltas) * 0.6 and neg == 0:
            return "increasing"
        if neg > len(deltas) * 0.6 and pos == 0:
            return "decreasing"
        if pos > 0 and neg > 0:
            peak = means.index(max(means))
            if 0 < peak < len(means) - 1:
                return "peaked"
        return "flat"

    def digest(self, *, only: LocusKind | None) -> dict[str, str] | None:
        """An empty reading is left out."""
        rankings5 = self.axis_rankings(only)[:5]
        clusters = self.sample_index.failure_clusters(2)
        out = {
            "axis_rankings": _fmt_axis_rankings(rankings5, self.peaked_axes()),
            "top_values": "; ".join(
                f"{r.value_preview} (fit={level_text(r.arm_mean, self._fitness_unit)})"
                for r in (rankings5[0].top_values[:2] if rankings5 else [])
            ),
            "exhausted_axes": "; ".join(
                f"{a.axis} ({len(self._axis_values[a.axis])} values tested, "
                f"effect={a.effect_size:.3f})"
                for a in self._exhausted_axes(only)[:5]
            ),
            "persistent_failures": _fmt_persistent_failures(
                self.sample_index.persistent_failures(min_streak=3)
            ),
            # One cluster partitions nothing: on a single-node pipeline it is the node, at 100%.
            "failure_clusters": _fmt_clusters(clusters) if len(clusters) > 1 else "",
        }
        return {k: v for k, v in out.items() if v} or None

    def refresh(self, rounds: Sequence[Round]) -> None:
        """An arm with no fitness is skipped: folded as 0.0 it manufactures ``effect_size``."""
        self._axis_values = defaultdict(lambda: defaultdict(list))
        self._axis_kinds = {}
        for rr in rounds:
            for key, arm in rr.arms.items():
                fold = rr.folds.get(key)
                if not is_leader_eligible(arm) or fold is None or fold.fitness is None:
                    continue
                for locus, value in arm.individual.loci().items():
                    self._axis_kinds[locus.name] = self._schema.locus_kind(*locus)
                    # Keyed whole: two prompts sharing a preview are two values.
                    self._axis_values[locus.name][str(value)].append(fold.fitness)

    def _compute_axis_impact(self, axis: str, values: dict[str, list[float]]) -> AxisImpact:
        records = [ValueRecord(str(v)[:80], sum(a) / len(a)) for v, a in values.items() if a]
        records.sort(key=lambda r: -r.arm_mean)
        means = [r.arm_mean for r in records]
        if len(means) < 2:
            return AxisImpact(axis, 0.0, "dead")

        deltas = [abs(a - b) for a, b in combinations(means, 2)]
        effect = sum(deltas) / len(deltas)
        consistency = sum(1 for d in deltas if d > NOISE_THRESHOLD) / len(deltas)
        cls = (
            "consistently_impactful"
            if consistency >= 0.7
            else "sometimes_impactful"
            if consistency >= 0.3
            else "dead"
        )
        return AxisImpact(axis, round(effect, 4), cls, records[:5])
