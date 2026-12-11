"""Elimination, who is cut and when, and what a selector files (`application/optimizers/race.py::PoBBCheck`,
`domain/results_health.py::classify_result`)."""

import random
from statistics import fmean
from typing import Any

import pytest
from factories import (
    PARENT,
    arm_state,
    measurement,
    measurements,
    pobb_knobs,
    round_result,
    score_summary,
    scorer_of,
    sheet,
)

from promptpotter.application.optimizers.race import PoBBCheck, bound_stop, field_p_best
from promptpotter.application.scoring.classification import DegradationCheck
from promptpotter.application.scoring.paired import origin_floor
from promptpotter.application.scoring.race_protocol import Trigger
from promptpotter.domain.arms import ArmPosition, Cut, Measured
from promptpotter.domain.cell_fold import repairable_holes
from promptpotter.domain.crowning_bar import BarSubject, CrowningBar
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.results_health import (
    classify_result,
    compute_round_health,
    health_reading,
    is_deprecated,
    origin_said,
)
from promptpotter.domain.scoring import NO_CELLS, NO_RESULT, CellSheet, GradedCell, is_answer_collapsed
from promptpotter.shared.errors import ErrorCategory
from promptpotter.shared.statistics import discordant_counts


def test_an_origin_reads_its_lift_over_the_constant_answer_on_the_labelled_cells_it_scored() -> None:
    truths = ["TRUE"] * 9 + ["FALSE"] * 3
    for said in (truths, ["TRUE"] * 12, ["FALSE"] * 12):
        walked = scorer_of().sheet(
            measurement(i, None, predicted=p, ground_truth=t).facts
            for i, (p, t) in enumerate(zip(said, truths, strict=True))
        )
        unlabelled = measurement(12, None, predicted="TRUE", ground_truth="").facts
        floor = origin_floor(walked.merged(scorer_of().sheet([unlabelled])))
        assert floor is not None and (floor.label, floor.floor) == ("TRUE", 0.75), (
            f"the floor is not the modal truth's share: {floor}"
        )
        paired = fmean(float(p == t) - (t == "TRUE") for p, t in zip(said, truths, strict=True))
        assert floor.lift.value == pytest.approx(paired), "the lift is not the origin paired per cell"
    assert origin_floor(scorer_of().sheet([unlabelled])) is None, "no label, no constant answer"


def _origin_read(per_sample: str, said: list[str], truths: list[str], **cells: int) -> Any:
    """Round 0 read as `round_analysis.py::ended_on` and the start's render read it; *cells* names
    the origin's ``errored`` and ``unsent`` ones past *said*."""
    scorer = scorer_of(per_sample)
    errored = [measurement(len(said) + i, None, error_category="SERVER") for i in range(cells.get("errored", 0))]
    sheet = scorer.sheet(
        [
            measurement(i, None, predicted=p, ground_truth=t).facts
            for i, (p, t) in enumerate(zip(said, truths, strict=True))
        ]
        + [cell.facts for cell in errored]
    )
    health, start = compute_round_health(
        sheet=sheet,
        prior_healths=[],
        not_attempted=cells.get("unsent", 0),
        permanent=True,
        constant_floor=origin_floor(sheet),
    )
    return health, start, None if start is None else origin_said(start, health)


def test_an_origins_right_and_wrong_are_read_only_on_a_rate_or_a_two_valued_fitness() -> None:
    truths, form = ["TRUE"] * 38 + ["FALSE"] * 2, "**{'ok': 1}**"
    # A penalty never above 0 on every reply right; a sum above 1 with a wrong cell in it.
    for formula, said in (
        ("label_match(predicted, ground_truth) - 1", truths),
        ("2 * label_match(predicted, ground_truth)", ["FALSE", *truths[1:]]),
    ):
        health, start, _ = _origin_read(formula, said, truths)
        assert health.grade == "healthy" and start is None, f"{formula} read the origin's cells right or wrong: {start}"
    # The rate the readings assume: every reply wrong halts, every one right has no headroom.
    for said, key in ((([form] * 40), "none_right"), (truths, "origin_no_headroom")):
        health, _, says = _origin_read("label_match(predicted, ground_truth)", said, truths)
        assert (health.cause, says and says.key) == (None, key), f"{said[:1]} read {health.cause}"


def test_a_graded_rate_and_a_two_valued_score_each_read_the_origin() -> None:
    # A graded matcher's share of fields, on truths that repeat: the constant answer is a floor.
    truths = ['{"ok": ["TRUE"]}'] * 9 + ['{"ok": ["FALSE"]}'] * 3
    said = ['{"ok": "FALSE"}'] * 12
    _, start, _ = _origin_read("fields_match(predicted, ground_truth)", said, truths)
    assert start is not None and start.constant_floor is not None, "a graded rate read no floor"
    assert start.constant_floor.lift.value == pytest.approx(-0.5), "the floor read off its scale"
    # A score its formula declares 0/1: every reply right leaves no headroom.
    labels = ["TRUE"] * 9 + ["FALSE"] * 3
    _, _, says = _origin_read("label_match(predicted, ground_truth) * 1", labels, labels)
    assert says is not None and says.key == "origin_no_headroom", f"a 0/1 score read {says}"


def test_an_origin_with_none_right_names_the_cells_it_never_scored() -> None:
    truths, form = ["TRUE"] * 32 + ["FALSE"] * 2, "**{'ok': 1}**"
    for cells, named in (({"unsent": 6}, "6 never sent"), ({"errored": 6}, "6 errored")):
        health, start, _ = _origin_read("label_match(predicted, ground_truth)", [form] * 34, truths, **cells)
        reading = health_reading(0, health)
        assert reading is not None and start is not None and start.none_right, health.cause
        assert f"34 of 40 cells — {named}" in reading.advice, f"{cells} went unnamed: {reading.advice}"


def _answered(fitness: list[float], **over: Any) -> list[GradedCell]:
    return [
        GradedCell.from_wire({"sample_key": str(i), "ground_truth": "", "predicted": "done", "fitness": f, **over})
        for i, f in enumerate(fitness)
    ]


def _parent_answering_apart(constant: list[GradedCell]) -> CellSheet:
    return sheet(
        GradedCell.from_wire({**cell.wire(), "predicted": "done" if i % 2 else "other"})
        for i, cell in enumerate(constant)
    )


def _labelled_uncertain() -> list[GradedCell]:
    return [
        GradedCell.from_wire(
            {
                "sample_key": str(i),
                "fitness": 1.0 if i % 2 == 0 else 0.0,
                "predicted": "Uncertain",
                "ground_truth": "TRUE" if i % 2 == 0 else "FALSE",
            }
        )
        for i in range(6)
    ]


def _truthful_parent(labelled: list[GradedCell]) -> CellSheet:
    return sheet(GradedCell.from_wire({**cell.wire(), "predicted": cell.facts.ground_truth}) for cell in labelled)


# A verifier proves an answer wrong by an unsolved cell, and alike-and-all-solved is NOT collapsed.
# Collapse is read against the parent's answers on the same cells.
def test_the_collapse_refusal_reads_the_answer_against_the_parents_never_the_labels() -> None:
    constant = _answered([1.0, 0.0, 0.0, 1.0, 0.0, 0.0])
    apart = _parent_answering_apart(constant)
    assert is_answer_collapsed(constant, apart), "a constant answerer is refused with no labels to read"
    assert not is_answer_collapsed(constant, sheet(constant)), (
        "one answer the parent gave on every same cell is the draw's, read by θ, not a collapse"
    )
    assert not is_answer_collapsed(constant, NO_CELLS), "with no parent answer there is no contrast"
    assert not is_answer_collapsed(_answered([1.0] * 6), apart), "one answer that solves every cell is not a collapse"
    assert not is_answer_collapsed(_answered([1.0, 0.0, 0.0, 1.0, 0.0, 0.0], predicted="NO_RESULT"), apart), (
        "an agent that wrote no answer file answered nothing, which is not one answer"
    )
    assert not is_answer_collapsed(_answered([0.0] * 6, error_category=ErrorCategory.PIPELINE), apart), (
        "a backend that broke on every cell is not a verdict on the idea"
    )


def test_replies_reasoning_apart_to_one_graded_answer_are_one_answer_collapsed() -> None:
    labelled = _labelled_uncertain()
    truthful = _truthful_parent(labelled)
    assert is_answer_collapsed(labelled, truthful)
    reasoned = [
        GradedCell.from_wire({**cell.wire(), "predicted": f"step {i}: **Uncertain**", "span": "Uncertain"})
        for i, cell in enumerate(labelled)
    ]
    assert is_answer_collapsed(reasoned, truthful), (
        "two replies reasoning apart to one graded answer were counted as two answers"
    )


def test_a_reply_with_no_graded_span_is_not_counted_as_the_answer() -> None:
    labelled = _labelled_uncertain()
    spanless = [
        GradedCell.from_wire({**cell.wire(), "span": "" if i == 5 else "Uncertain"}) for i, cell in enumerate(labelled)
    ]
    assert not is_answer_collapsed(spanless, _truthful_parent(labelled)), (
        "a reply with no graded span was counted as the answer"
    )


def test_a_rolling_race_sends_only_what_it_decided_and_banks_only_the_rows_it_took() -> None:
    # A rolling decision reads one returned row, so nothing past its decided calls is sent ahead
    # and a stop banks no cell a later decision might never have taken.
    rolling, batch = Trigger(each_read=True), Trigger(each_read=False)
    for trigger, cells, past, ahead in ((rolling, 4, 0, 0), (batch, 4, 1, 3), (batch, 2, 3, 0)):
        assert trigger.ahead(cells, past) == ahead, f"{trigger} at {cells}/{past} sent ahead"
    for trigger, taken, decided, sure in ((rolling, 3, 2, 3), (batch, 3, 2, 5)):
        assert trigger.sure(taken, decided) == sure, f"{trigger} banked past {sure}"


def test_the_fields_p_best_sums_to_one_discriminates_graded_rows_and_reads_no_slot() -> None:
    def uncharged(*values: float) -> CellSheet:
        return sheet(measurement(i, v, objective=v) for i, v in enumerate(values))

    cells = [str(i) for i in range(12)]
    strong, weak = uncharged(*[0.66] * 12), uncharged(*[0.30] * 12)
    field = {ArmKey("a"): weak, ArmKey("b"): strong, ArmKey("c"): weak}
    p_best, _, _ = field_p_best(field, cells)
    assert sum(p_best.values()) == pytest.approx(1.0), "the field's shares do not sum to 1"
    assert p_best[ArmKey("b")] > 0.8, f"graded rows failed to discriminate: {p_best}"
    reordered, _, _ = field_p_best(dict(reversed(field.items())), cells)
    assert reordered == p_best, "the order the field was walked in moved an arm's p_best"
    ties, _, _ = field_p_best({ArmKey("a"): weak, ArmKey("c"): weak}, cells)
    assert ties[ArmKey("a")] == pytest.approx(0.5, abs=0.03), "a tie reads as a coin"


def test_equal_arms_read_after_every_block_stop_within_alpha_on_the_bound_and_past_epsilon_on_p_best() -> None:
    """`race.py::bound_stop` against `PoBBCheck.check`'s ε: why `stops_on` offers the crown's bound. ε bounds one
    look, so over a walk's looks a level arm is cut more often than ε; the e-process bounds the walk."""
    rng, parent, arms, cells, block = random.Random(11), ArmKey("parent"), [ArmKey(f"c{i}") for i in range(3)], 40, 4
    alpha, bar = 0.15, CrowningBar(statistic="e_process", admission=0.85)

    def level() -> list[float]:
        return [float(rng.random() < 0.5) for _ in range(cells)]

    falsely_stopped = 0
    for _ in range(rounds := 400):
        adopted, raced = level(), [level() for _ in arms]
        falsely_stopped += any(
            bound_stop(bar, BarSubject(0.0, *discordant_counts(own[:n], adopted[:n]), n), len(arms)) is not None
            for own in raced
            for n in range(block, cells + 1, block)
        )
    assert falsely_stopped / rounds <= alpha, "equal arms were cut or locked in past alpha on the walk's bound"

    knobs, cut = pobb_knobs(shape="per_candidate"), 0
    for _ in range(walks := 6):
        grades = {key: level() for key in (parent, *arms)}
        check, live = PoBBCheck(knobs, n_min=block, ruler=None, parent=parent, admission=None), list(arms)
        for n in range(block, cells + 1, block):
            field = {key: sheet(measurements(grades[key][:n])) for key in (parent, *live)}
            live = [key for key in live if key not in check.check(field, dict.fromkeys(live, cells))]
        cut += len(arms) - len(live)
    assert cut / (walks * len(arms)) > knobs.epsilon, "ε held over a walk's looks: the bound it is offered beside"


def test_a_fatal_row_ends_a_candidate_on_one_sighting_and_an_advisory_never_does() -> None:
    def warned(kind: str | None) -> dict[str, Any]:
        warning = {"step": "entity_profiling", "code": "json_validate_failed"}
        if kind is not None:
            warning["kind"] = kind
        return {"pipeline_data": {"diagnostics": {"warnings": [warning]}}}

    degradation = DegradationCheck(threshold=0.4, min_samples=3)
    sig = degradation.check([measurement(0, 1.0), measurement(1, 1.0, **warned("structural"))])
    assert sig is not None and sig.check_result["fatal"] is True, "a structural row is fatal at once"
    for kind in ("transient", None):
        advisory = [measurement(i, 1.0, **warned(kind)) for i in range(6)]
        assert degradation.check(advisory) is None, f"a {kind} warning is advisory, never a cut"
    assert degradation.check(sheet([measurement(0, 1.0), measurement(1, 0.0)]).cells) is None
    # The rate arm, with the fast path off so the threshold is what is under test.
    rated = DegradationCheck(threshold=0.4, min_samples=3, fatal_fastpath=False)
    fatal = [measurement(sid, 0.0, **warned("structural")) for sid in (0, 9)]
    clean = [measurement(i, 1.0) for i in range(1, 6)]
    assert rated.check([fatal[0], *clean[:4]]) is None, "1/5 = 0.2, under the bar"
    rate_cut = rated.check([*fatal, *clean[:2]])
    assert rate_cut is not None and rate_cut.check_result["degraded_rate"] == pytest.approx(0.5)
    late = degradation.check([*(measurement(i, 1.0) for i in range(17)), fatal[1]])
    assert late is not None
    assert (late.check_result["degraded_count"], late.check_result["total_scored"]) == (1, 18), (
        "a one-row cut read every row it scored as degraded"
    )


def test_an_empty_or_filtered_answer_is_a_graded_miss_and_cuts_only_by_the_rate() -> None:
    """banking77, 2026-11-18: one stop-finished empty answer at row 18 cut an arm that answered 17.
    A provider's filter trips on one row's text as an empty answer is one attempt's."""
    for code in ("content_empty", "content_filtered"):
        empty: dict[str, Any] = {
            "predicted": "",
            "pipeline_data": {
                "terminal_node": "llm_only",
                "step_tokens": {"llm_only": {"finish_reason": "stop", "reasoning": 0}},
                "diagnostics": {"warnings": [{"step": "llm_only", "code": code}]},
            },
        }
        degradation = DegradationCheck(threshold=0.4, min_samples=3)
        one_empty = [*(measurement(i, 1.0) for i in range(17)), measurement(17, 0.0, **empty)]
        assert is_deprecated(one_empty[-1].facts), f"{code} left the degradation rate"
        assert degradation.check(one_empty) is None, f"one {code} row cut an arm that answered 17"
        assert one_empty[-1].scored, f"the {code} row is no miss"
        assert one_empty[-1].grade.fitness == 0.0, f"the {code} row is no miss"
        mostly_empty = [measurement(i, 0.0, **empty) for i in range(2)] + [measurement(2, 1.0)]
        cut = degradation.check(mostly_empty)
        assert cut is not None and cut.check_result["fatal"] is not True, f"{code}: no rate cut"


def test_an_empty_answer_cut_at_the_ceiling_reads_truncated_without_an_advisory() -> None:
    for finish, said, codes in (
        ("length", "", {"llm_only:output_truncated"}),
        ("length", "**TRUE**", set()),
        ("stop", "", set()),
    ):
        cell = measurement(
            0,
            0.0,
            predicted=said,
            pipeline_data={
                "terminal_node": "llm_only",
                "step_tokens": {"llm_only": {"finish_reason": finish, "reasoning": 0}},
            },
        )
        assert set(classify_result(cell.facts).infra_codes) == codes, f"{finish} {said!r}"


def test_a_cell_re_asked_past_a_cut_names_that_attempts_stop_in_its_steps_usage() -> None:
    for step, named in (
        ({"finish_reason": "stop", "reasked_stops": ["error"]}, {"llm_only:reasked_after_error"}),
        ({"finish_reason": "stop"}, set()),
    ):
        cell = measurement(
            0, 1.0, predicted="**TRUE**", pipeline_data={"terminal_node": "llm_only", "step_tokens": {"llm_only": step}}
        )
        usage = cell.facts.pipeline.step_tokens["llm_only"]
        assert list(usage.reasked_stops) == step.get("reasked_stops", []), "the step's usage dropped its first stop"
        assert usage.wire().get("reasked_stops", []) == step.get("reasked_stops", []), "the row files another stop"
        read = classify_result(cell.facts)
        assert set(read.advisory_codes) == named and not read.deprecates, f"{step}: {read}"


def test_a_hole_is_neither_a_stop_nor_a_deprecated_row() -> None:
    # `scored_samples - total` would count both.
    def hole_row(sample_id: int, predicted: str = "TRUE", **extra: Any) -> GradedCell:
        return measurement(sample_id, None, predicted=predicted, **extra)

    timed_out = {"predicted": "ERROR", "error_category": "SERVER", "error": "504: no reply in 164s"}
    holed = [hole_row(i) for i in range(4)] + [hole_row(4, **timed_out), hole_row(5, **timed_out)]
    assert repairable_holes(sheet(holed)) == 2, "two holes"
    assert repairable_holes(sheet(hole_row(i) for i in range(5))) == 0
    assert repairable_holes([]) == 0
    # A fatal-classified transient with NO error_category: the retry left nothing extractable.
    deprecated = hole_row(
        22,
        predicted=NO_RESULT,
        pipeline_data={
            "terminal_node": "llm_only",
            "diagnostics": {
                "warnings": [
                    {"step": "llm_only", "code": "content_empty", "message": "finish_reason=error", "kind": "transient"}
                ]
            },
        },
    )
    assert is_deprecated(deprecated.facts), "fixture drift — this row must classify as deprecated"
    assert repairable_holes(sheet([hole_row(0), hole_row(1), hole_row(2), deprecated])) == 0, (
        "a classifier-deprecated sample was counted as a hole — the gate would halt a "
        "healthy cycle on a transient retry the loop already handles"
    )


def test_a_cell_a_declared_bound_cut_is_settled_and_never_re_measured() -> None:
    def holes(category: ErrorCategory) -> int:
        rows = [measurement(0, 1.0), measurement(1, None, error="no verdict", error_category=category)]
        return repairable_holes(sheet(rows))

    assert holes(ErrorCategory.HALTED) == 0, (
        "a cell a declared bound CUT is settled: the same bound cuts the next attempt"
    )
    assert holes(ErrorCategory.PIPELINE) == 0, (
        "a charged error is the configuration's answer: a re-walk replays it, never buys it again"
    )
    assert holes(ErrorCategory.UNSCOREABLE) == 1, (
        "a cell that ran to its own end can answer differently on a re-measure"
    )


def test_a_walk_cut_short_ranks_below_a_full_one_and_a_lock_in_is_never_partial() -> None:
    def arm(name: str, **kw: Any) -> Cut | Measured:
        return arm_state(name, position=ArmPosition(round=1, idx=0, total=3), total=8, **kw)

    walks = {
        "won": (arm("won", locked_in=True), 0.6, 3),
        "cut": (arm("cut", cut="eliminated"), 0.9, 3),
        "full": (arm("full"), 0.7, 8),
    }
    name = {ArmKey(a.individual.id): n for n, (a, _, _) in walks.items()}
    key = {n: k for k, n in name.items()}
    folds = {key[n]: score_summary(fitness=f, total=8, walked=w) for n, (_, f, w) in walks.items()}
    arms = [a for a, _, _ in walks.values()] + [arm_state(PARENT)]
    # (the round's leader, its arms in rank order): a stop against an arm sinks it, one for it never.
    for leading, order in (("won", ["won", "full", "cut"]), (None, ["full", "won", "cut"])):
        pick = None if leading is None else key[leading]
        rr = round_result(1, arms=arms, selected=pick, improved=bool(pick), folds=folds)
        ranked = [name[row.reading.arm.key] for row in rr.ranked() if row.reading.role.is_proposal]
        assert ranked == order, f"led by {leading}, ranked {ranked}"
