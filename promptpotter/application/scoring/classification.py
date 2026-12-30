from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any

from promptpotter.domain.bank import Sample
from promptpotter.domain.failures import NurseOwner, RunHealthStop
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.results_health import classify_result, is_deprecated
from promptpotter.domain.scoring import GradedCell, MeasuredCell


def terminal_ranking(pipeline_data: Mapping[str, Any], schema: PipelineSchema | None) -> list[Any]:
    """Decided by key PRESENCE: an empty terminal list is NO_RESULT, never an earlier node's pool."""
    if not schema:
        return []
    for node in reversed(schema.nodes):
        if node.emits_ranking and (ranking := node.ranking_in(pipeline_data)) is not None:
            return ranking
    return []


class DegradationCheck:
    def __init__(self, threshold: float = 0.4, min_samples: int = 3) -> None:
        self.threshold = threshold
        self.min_samples = min_samples

    def check(self, results: Sequence[GradedCell]) -> RunHealthStop | None:
        n = len(results)
        # Deprecated samples only: an advisory transient must not eliminate a candidate.
        degraded = sum(1 for r in results if is_deprecated(r.facts))
        fatal = sorted(classify_result(results[-1].facts).fatal_codes) if results else []
        if fatal:
            dominant = fatal[0]
        elif n < self.min_samples or degraded / n < self.threshold:
            return None
        else:
            codes = Counter(code for r in results for code in classify_result(r.facts).all_codes)
            dominant = codes.most_common(1)[0][0] if codes else "unknown"
        return RunHealthStop(
            source="degradation",
            dominant_warning=dominant,
            degraded_count=degraded,
            total_scored=n,
            owner=NurseOwner.OPERATOR if fatal else NurseOwner.L1,
        )

    def earliest_stop(
        self, results: Sequence[GradedCell], upcoming: Sequence[tuple[Sample, MeasuredCell | None]]
    ) -> int | None:
        """The RATE alone — the fatal fast-path fires on one row's content."""
        degraded = sum(1 for r in results if is_deprecated(r.facts))
        for m, (_, row) in enumerate(upcoming, start=len(results) + 1):
            degraded += row is None or is_deprecated(row)
            if m >= self.min_samples and degraded / m >= self.threshold:
                return m
        return None
