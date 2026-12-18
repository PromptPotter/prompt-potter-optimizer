"""Composite fitness: what a round scores, and an absence never as a zero
(`domain/fitness_fold.py::compute_composite_fitness`)."""

from typing import Any

import pytest
from factories import measurement, scorer_of, sheet

from promptpotter.domain.arm_reading import order_floor
from promptpotter.domain.fitness_fold import (
    compute_composite_fitness,
    compute_degraded_rate,
    compute_error_rate,
    level_band,
)
from promptpotter.domain.scoring import GradedCell
from rules.scoring_values import _LLM_ONLY


def test_a_round_scores_the_cells_its_prompt_answered_and_never_an_absence_as_zero() -> None:
    # A round that measured every sample and failed them all IS a 0.0; an unmeasured one is not.
    for rate in (compute_error_rate, compute_degraded_rate):
        assert rate(results=[]) is None, f"{rate.__name__} read an empty round as 0.0"
    assert level_band(sheet([]), "fitness") is None, "an empty round read as 0.0"
    empty = compute_composite_fitness(sheet([]), scorer_of(), _LLM_ONLY)
    assert (empty.composite_fitness, empty.fitness, empty.total) == (None, None, 0), (
        "an EMPTY round has NO score, never a 0.0 that reads as an arm that failed every cell"
    )
    assert order_floor(None) < order_floor(0.0), "an unscored arm ranks below a failed one"
    # A CACHED replay stamps `total_time` 0.0, so latency reads `step_timings`; empty is absent.
    for steps, cost_s in (({"inner": 600.0}, 600.0), ({}, None)):
        timed = measurement(0, None, pipeline_data={"total_time": 0.0, "step_timings": steps})
        assert timed.facts.cost_s == cost_s, f"latency over {steps} must read {cost_s}"

    def asked(sid: int, predicted: str, fitness: float | None = None, **wire: Any) -> GradedCell:
        cell = {"query": f"q{sid}", "ground_truth": "a", "predicted": predicted, "error": None}
        return measurement(sid, fitness, **(cell | wire))

    deprecated = asked(0, "q", 0.0, error="SCHEMA_VALIDATION_FAILED")
    level = level_band(sheet([deprecated]), "fitness")
    assert level and level.value == 0.0, "a deprecated row is a measured miss"
    # A provider's fault is the ABSENCE of a verdict: out of the mean, still on the error channel.
    faulted = [asked(0, "a", 1.0), asked(0, "ERROR", error="boom", error_category="SERVER")]
    level = level_band(sheet(faulted), "fitness")
    assert level and level.value == 1.0, "a provider fault entered the mean"
    assert compute_error_rate(results=faulted) == 0.5, "a provider fault left the error channel"
    # A CHARGED error with no label is still the prompt's answer: an L4 cell cut throughout is a 0.0.
    unlabelled = asked(0, "ERROR", ground_truth="", error="boom", error_category="HALTED")
    all_errored = compute_composite_fitness(sheet([unlabelled]), scorer_of(), _LLM_ONLY)
    assert (all_errored.fitness, all_errored.composite_fitness, all_errored.total) == (0.0, 0.0, 1), (
        "a verifier-graded cut left the fold, so its arm shed its own failure"
    )

    # Only a provider fault leaves the count: a refusal and a cut cell are the prompt's own.
    labelled = scorer_of()
    cut: dict[str, Any] = {"error": "ran past its envelope", "error_category": "HALTED"}
    walked = [asked(i, "a") for i in range(5)]
    walked += [asked(5 + i, "I cannot help with that request.") for i in range(5)]
    walked += [asked(10, "ERROR", **cut), asked(11, "ERROR", error="HTTP 502", error_category="SERVER")]
    scores = compute_composite_fitness(labelled.sheet([c.facts for c in walked]), labelled, _LLM_ONLY)
    assert (scores.total, len(walked) - scores.total) == (11, 1), "only the provider fault left"
    assert scores.fitness == pytest.approx(5 / 11), "the prompt's own failures left the count"
    assert scores.composite_fitness == pytest.approx(scores.fitness), (
        "the default formula is plain accuracy, so the decision metric and the headline agree"
    )
    assert labelled.grade(asked(10, "ERROR", ground_truth="", **cut).facts).scored, (
        "with no label a cut cell left the fold, so its arm shed its own failure"
    )
