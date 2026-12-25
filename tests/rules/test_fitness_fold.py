"""An arm's fold: what a round scores, and an absence never as a zero (`domain/fitness_fold.py::arm_fold`)."""

from typing import Any

import pytest
from factories import evaluator_over, measurement

from promptpotter.domain.arm_reading import order_floor
from promptpotter.domain.fitness_fold import arm_fold, role_level
from promptpotter.domain.scoring import GradedCell

RATES = {"error_rate": "average(errored)", "degraded_rate": "average(degraded)"}


def test_a_round_scores_the_cells_its_prompt_answered_and_never_an_absence_as_zero() -> None:
    rated = evaluator_over(verifier_graded=False, **RATES)
    # A round that measured every sample and failed them all IS a 0.0; an unmeasured one is not.
    empty = arm_fold(rated.sheet([]), ())
    for rate in RATES:
        assert empty.level(rate) is None, f"{rate} read an empty round as 0.0"
    assert role_level("fitness", rated.sheet([])) is None, "an empty round read as 0.0"
    assert (empty.value("composite"), empty.value("fitness"), empty.total) == (None, None, 0), (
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
    level = role_level("fitness", rated.sheet([deprecated.facts]))
    assert level and level.value == 0.0, "a deprecated row is a measured miss"
    # A provider's fault is the ABSENCE of a verdict: out of the mean, still on the error channel.
    faulted = rated.sheet([c.facts for c in (asked(0, "a"), asked(0, "ERROR", error="boom", error_category="SERVER"))])
    level = role_level("fitness", faulted)
    assert level and level.value == 1.0, "a provider fault entered the mean"
    errors = arm_fold(faulted, ()).level("error_rate")
    assert errors and errors.value == 0.5, "a provider fault left the error channel"
    # A CHARGED error with no label is still the prompt's answer: an L4 cell cut throughout is a 0.0.
    unlabelled = asked(0, "ERROR", ground_truth="", error="boom", error_category="HALTED")
    labelled = evaluator_over()
    cut_level = labelled.sheet([unlabelled.facts])
    held = (role_level("fitness", cut_level), role_level("composite", cut_level))
    levels = [(level.value, level.n) for level in held if level]
    assert levels == [(0.0, 1), (0.0, 1)], "a verifier-graded cut left the fold, so its arm shed its own failure"

    # Only a provider fault leaves the count: a refusal and a cut cell are the prompt's own.
    cut: dict[str, Any] = {"error": "ran past its envelope", "error_category": "HALTED"}
    walked = [asked(i, "a") for i in range(5)]
    walked += [asked(5 + i, "I cannot help with that request.") for i in range(5)]
    walked += [asked(10, "ERROR", **cut), asked(11, "ERROR", error="HTTP 502", error_category="SERVER")]
    scores = arm_fold(labelled.sheet([c.facts for c in walked]), ())
    assert (scores.total, len(walked) - scores.total) == (11, 1), "only the provider fault left"
    assert scores.value("fitness") == pytest.approx(5 / 11), "the prompt's own failures left the count"
    assert scores.value("composite") == pytest.approx(scores.value("fitness")), (
        "the default formula is plain accuracy, so the decision metric and the headline agree"
    )
    assert labelled.grade(asked(10, "ERROR", ground_truth="", **cut).facts).scored("fitness"), (
        "with no label a cut cell left the fold, so its arm shed its own failure"
    )
