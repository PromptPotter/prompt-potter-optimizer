"""Composite fitness and coverage: what a round scores, what an arm counts, what a merge keeps
(`domain/fitness_fold.py::compute_composite_fitness`)."""

from typing import Any

import pytest
from factories import arm_state, measurement, measurements, round_result, score_summary, scorer_of, sheet

from promptpotter.application.hierarchy_listing import candidate_figures
from promptpotter.application.optimizers.potter.dispatch.injections.layer_state import _how_won
from promptpotter.application.views.render.candidate import individual_summary
from promptpotter.application.views.render.primitives import _scoreboard
from promptpotter.domain.arm_reading import ArmReading, order_floor
from promptpotter.domain.arms import ArmPosition, Cut, Measured
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.fitness_fold import (
    compute_composite_fitness,
    compute_degraded_rate,
    compute_error_rate,
    fold_cells,
    level_band,
    level_of,
)
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell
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


def test_a_level_declared_two_valued_that_holds_another_value_refuses_its_mean_as_its_band() -> None:
    declared = CellSheet("test", frozenset({"fitness", "objective"}), "score", tuple(measurements([1.0, 0.5])))
    for read in (
        lambda: level_of(declared, "fitness"),
        lambda: fold_cells(declared),
        lambda: level_band(declared, "fitness"),
    ):
        with pytest.raises(ValueError, match="declared two-valued"):
            read()
    honest = CellSheet("test", frozenset({"fitness"}), "score", tuple(measurements([1.0, 0.0])))
    assert level_of(honest, "fitness") == 0.5, "a two-valued level read another mean"


def test_an_arm_counts_its_own_walk_apart_from_the_cells_its_race_caught_it_up_on() -> None:
    # A race catches an admitted arm up on rows another arm took, so a sheet outgrows its own walk.
    def arm(idx: int, **ended: Any) -> Cut | Measured:
        at = ArmPosition(round=1, idx=idx, total=11)
        return arm_state(f"c{idx}", position=at, total=34, **ended)

    # the arm, its sheet, of it caught up -> its own count, its caption, whether a stop ended it
    rows: list[tuple[Cut | Measured, int | None, int, int | None, str | None, bool]] = [
        (arm(0), 34, 0, 34, None, False),  # its draw's end
        (arm(1), 38, 4, 34, "34 +4 caught", False),  # its draw's end, caught up
        (arm(2), 20, 0, 20, "20/34", False),  # a kept budget cut
        (arm(3, cut="eliminated"), 6, 0, 6, "6/34", True),
        (arm(5, cut="broken"), 6, 0, 6, "6/34", True),
        (arm(6, cut="refused"), 1, 0, 1, "1/34", True),
        (arm(7, cut="skipped"), 6, 0, 6, "6/34", True),
        (arm(8, locked_in=True), 20, 0, 20, "20/34", True),
        (arm(9, locked_in=True), 38, 18, 20, "20/34 +18 caught", True),  # then caught up
        (arm(10, invalid_reason=ValidationReason.NO_OP_VARIANT), None, 0, None, None, False),
        (arm_state("parent", total=34), 38, 4, 34, "34 +4 caught", False),
    ]
    keyed = {ArmKey(state.individual.id): (held, caught) for state, held, caught, *_ in rows}
    folds = {key: score_summary(total=held, walked=held) for key, (held, _) in keyed.items() if held is not None}
    caught = {key: [f"k{i}" for i in range(n)] for key, (_, n) in keyed.items() if n}
    rr = round_result(1, arms=[s for s, *_ in rows], folds=folds, cells={}, caught=caught)

    def panels(reading: ArmReading, state: Cut | Measured) -> list[str]:
        """The caption each surface that counts its cells names beside them."""
        said = [candidate_figures(reading)[0].sub or "", _scoreboard([reading])]
        if isinstance(state, Cut):
            fold, n = folds.get(reading.arm.key), keyed[reading.arm.key][1]
            said.append(individual_summary(state, fold, n, unit="sample").body_line)
        return said

    for r, (state, _, _, own, caption, stopped) in zip(rr.arm_readings(), rows, strict=True):
        assert (r.samples.own, r.walked_short) == (own, stopped), f"{r.arm.label} own count"
        count = None if r.samples.count is None else r.samples.count.value
        assert count == caption, f"{r.arm.label} captioned {count}, not {caption}"
        if caption is not None:
            assert all(caption in said for said in panels(r, state)), f"{r.arm.label} reworded"
        if r.end == "locked_in":
            assert _how_won(rr, r.arm.key).startswith(f"locked in at {own} "), r.arm.label


def test_a_merge_never_shrinks_what_was_measured_and_joins_only_its_own_scorer() -> None:
    prior = sheet(measurements([1.0 if i < 10 else 0.0 for i in range(20)]))
    winner = sheet(measurements([1.0 if sid in {10, 12, 15} else 0.0 for sid in range(10, 18)], range(10, 18)))
    merged = prior.merged(winner)
    by_sid = {int(r.key): r for r in merged}
    assert set(by_sid) == set(range(20)), "a merge dropped a measured cell"
    assert [by_sid[i].hit for i in (10, 11, 19)] == [True, False, False], "the later read stands"
    assert all(by_sid[i].hit is True for i in range(10)), "a merge rewrote an untouched cell"
    assert prior.merged(NO_CELLS) == prior, "an empty merge moved something"
    # The declaration rides the merge: a sheet another scorer graded cannot join.
    assert (merged.scorer_id, merged.two_valued) == (prior.scorer_id, prior.two_valued)
    with pytest.raises(ValueError, match="cannot join"):
        prior.merged(sheet(winner, scorer_id="another"))


def test_a_walk_fill_keeps_the_paid_row_over_its_replay_and_the_scored_over_the_errored() -> None:
    paid, replay = measurement(0, 1.0), measurement(0, 1.0, cached=True)
    errored = measurement(0, None, error="504: no reply", error_category="SERVER")
    scored = measurement(0, 0.0)
    # held row, the re-read's row -> the row the walk files (a later read never wins by position)
    rows = [
        (paid, replay, paid),  # bought, then re-read as parent: `MemberRows.bought` keeps it
        (replay, paid, paid),  # caught up after its replay
        (errored, scored, scored),
        (scored, errored, scored),
        (scored, measurement(0, 1.0), scored),  # two paid scored rows: the held one stands
    ]
    for held, read, stands in rows:
        [stood] = sheet([held]).filled_from(sheet([read]))
        assert stood is stands, f"{held} re-read as {read} filed {stood}"
    new = sheet([paid]).filled_from(sheet([measurement(1, 0.0)]))
    assert [c.key for c in new] == ["0", "1"], "a re-read dropped a cell the walk lacked"
