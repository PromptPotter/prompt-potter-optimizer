"""Reporting rows: every field required, ``None`` where the round holds no answer to it."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RoundDiagnostics:
    """One round's post-scoring diagnostics, computed once and read by every renderer."""

    rank_buckets: dict[str, int]
    top_k_accuracy: dict[int, float]
    n_valid: int

    # No `terminal_node` tally: the deepest node REACHED reads as that node failing en masse.
    error_rate: float | None
    warning_rate: float | None
