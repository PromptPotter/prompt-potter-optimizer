"""Elimination, who is cut and when, and what a selector files (`application/optimizers/race.py::PoBBCheck`,
`domain/results_health.py::classify_result`)."""

import random
from collections.abc import Sequence
from typing import Any

import pytest
from factories import (
    PARENT,
    arm_fold_of,
    arm_state,
    evaluator_over,
    measurement,
    measurements,
    pobb_knobs,
    round_result,
    sheet,
)

from promptpotter.application.intelligence.rasch import p_best_shares, responses_of
from promptpotter.application.optimizer_contract import RaceSnapshot
from promptpotter.application.optimizers.race import PoBBCheck, PoBBKnobs, bound_stop
from promptpotter.application.scoring.classification import DegradationCheck
from promptpotter.domain.arms import ArmPosition, Cut, Measured
from promptpotter.domain.crowning_bar import BarSubject, CrowningBar
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.results_health import classify_result
from promptpotter.domain.scoring import NO_CELLS, NO_RESULT, CellSheet, GradedCell, is_answer_collapsed
from promptpotter.shared.errors import ErrorCategory
from promptpotter.shared.statistics import discordant_counts


def _answered(fitness: list[float], **over: Any) -> list[GradedCell]:
    return [measurement(i, f, **{"ground_truth": "", "predicted": "done", **over}) for i, f in enumerate(fitness)]


# A verifier proves an answer wrong by an unsolved cell, and alike-and-all-solved is NOT collapsed.
# Collapse is read against the parent's answers on the same cells.
def test_the_collapse_refusal_reads_the_answer_against_the_parents_never_the_labels() -> None:
    constant = _answered([1.0, 0.0, 0.0, 1.0, 0.0, 0.0])
    apart = sheet(
        GradedCell.from_wire({**c.wire(), "predicted": "done" if i % 2 else "other"}) for i, c in enumerate(constant)
    )
    labelled = [
        measurement(
            i, 1.0 if i % 2 == 0 else 0.0, predicted="Uncertain", ground_truth="TRUE" if i % 2 == 0 else "FALSE"
        )
        for i in range(6)
    ]
    truthful = sheet(GradedCell.from_wire({**c.wire(), "predicted": c.facts.ground_truth}) for c in labelled)

    def spans(said: str, last: str) -> list[GradedCell]:
        """*labelled*, each reply saying *said* (its slot spelled in), graded on the span "Uncertain", the last on *last*."""
        return [
            GradedCell.from_wire(
                {
                    **c.wire(),
                    "predicted": said.format(i),
                    "readings": {"fitness": {"span": last if i == 5 else "Uncertain"}},
                }
            )
            for i, c in enumerate(labelled)
        ]

    # (case, the arm's cells, its parent's on the same cells, collapsed)
    table: list[tuple[str, list[GradedCell], CellSheet, bool]] = [
        ("a constant answerer, refused with no labels to read", constant, apart, True),
        ("one answer the parent gave on every same cell is the draw's, read by θ", constant, sheet(constant), False),
        ("with no parent answer there is no contrast", constant, NO_CELLS, False),
        ("one answer that solves every cell", _answered([1.0] * 6), apart, False),
        ("an agent that wrote no answer file answered nothing", _answered([1.0, 0.0, 0.0] * 2, predicted=NO_RESULT), apart, False),
        ("a backend that broke on every cell", _answered([0.0] * 6, error_category=ErrorCategory.PIPELINE), apart, False),
        ("one label on labelled cells", labelled, truthful, True),
        ("replies reasoning apart to one graded answer", spans("step {}: **Uncertain**", "Uncertain"), truthful, True),
        ("a reply with no graded span is not the answer", spans("Uncertain", ""), truthful, False),
    ]  # fmt: skip
    for case, cells, parent, collapsed in table:
        assert is_answer_collapsed(cells, parent) == collapsed, case


def test_the_fields_p_best_sums_to_one_discriminates_graded_rows_and_reads_no_slot() -> None:
    """`rasch.py::p_best_shares` and the race's standings a cut and a crown read off it."""

    def uncharged(*values: float) -> CellSheet:
        return sheet(measurement(i, v, objective=v) for i, v in enumerate(values))

    def shares(field: dict[ArmKey, CellSheet]) -> dict[ArmKey, float]:
        return p_best_shares({key: responses_of(rows) for key, rows in field.items()}, 12)[0]

    strong, weak = uncharged(*[0.66] * 12), uncharged(*[0.30] * 12)
    field = {ArmKey("a"): weak, ArmKey("b"): strong, ArmKey("c"): weak}
    p_best = shares(field)
    assert sum(p_best.values()) == pytest.approx(1.0), "the field's shares do not sum to 1"
    assert p_best[ArmKey("b")] > 0.8, f"graded rows failed to discriminate: {p_best}"
    reordered = shares(dict(reversed(field.items())))
    assert reordered == p_best, "the order the field was walked in moved an arm's p_best"
    ties = shares({ArmKey("a"): weak, ArmKey("c"): weak})
    assert ties[ArmKey("a")] == pytest.approx(0.5, abs=0.03), "a tie reads as a coin"

    # A length-priced composite makes every tie the longer answer's loss: its tie-breaks never pin p_best at a coin.
    priced = evaluator_over(objective="clamp(fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens)))")

    def walked(hits: range, tokens: int) -> CellSheet:
        return priced.sheet(
            measurement(
                sid, None, query=f"q{sid}", predicted="a" if sid in hits else "b", ground_truth="a", error=None,
                pipeline_data={"step_tokens": {"solve": {"input": tokens, "output": 0}}},
            ).facts
            for sid in range(34)
        )  # fmt: skip

    standings: list[RaceSnapshot] = []
    knobs, parent = pobb_knobs(epsilon=0.30, epsilon_floor=0.15), ArmKey("parent")
    check = PoBBCheck(knobs, n_min=6, ruler=None, parent=parent, admission=None, on_snapshot=standings.append)
    check.check({parent: walked(range(14, 18), 692), ArmKey("l"): walked(range(17), 2768)}, {ArmKey("l"): 28})
    assert standings[-1].p_best > 0.5, "a cost term's tie-breaks pinned p_best at a coin"

    # The standings: a walk cut short ranks below a full one; a stop against an arm sinks it, one for it never.
    def arm(name: str, **kw: Any) -> Cut | Measured:
        return arm_state(name, position=ArmPosition(round=1, idx=0, total=3), total=8, **kw)

    walks = {"won": (arm("won", locked_in=True), 0.6, 3), "cut": (arm("cut", cut="eliminated"), 0.9, 3)}
    walks["full"] = (arm("full"), 0.7, 8)
    name = {ArmKey(a.individual.id): n for n, (a, _, _) in walks.items()}
    key = {n: k for k, n in name.items()}
    folds = {key[n]: arm_fold_of(fitness=f, total=8, walked=w) for n, (_, f, w) in walks.items()}
    arms = [a for a, _, _ in walks.values()] + [arm_state(PARENT)]
    for leading, order in (("won", ["won", "full", "cut"]), (None, ["full", "won", "cut"])):
        pick = None if leading is None else key[leading]
        rr = round_result(1, arms=arms, selected=pick, improved=bool(pick), folds=folds)
        ranked = [name[row.reading.arm.key] for row in rr.ranked() if row.reading.role.is_proposal]
        assert ranked == order, f"led by {leading}, ranked {ranked}"


def _graded(grades: Sequence[float | None], ids: Sequence[int] | None = None) -> CellSheet:
    """A cell per grade at *ids* (its slots by default); ``None`` is a cell that errored, read by no side."""
    return sheet(
        measurement(i, g) if g is not None else measurement(i, None, error="boom", error_category="SERVER")
        for i, g in zip(range(len(grades)) if ids is None else ids, grades, strict=True)
    )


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

    # ε ramps in from its floor over n_min cells; a floor at ε does not ramp.
    trailing, arm = pobb_knobs(epsilon=0.30, epsilon_floor=0.15), ArmKey("arm")
    for floor, n, at in ((0.15, 6, 0.15), (0.15, 9, 0.225), *((0.15, n, 0.30) for n in range(12, 29)), (0.30, 6, 0.30)):
        ramp = PoBBCheck(pobb_knobs(epsilon=0.30, epsilon_floor=floor), n_min=6, ruler=None, parent=parent, admission=None)  # fmt: skip
        assert ramp.epsilon_at(n) == pytest.approx(at), f"ε at {n} cells over a floor at {floor}"

    def behind(n: int, misses: int) -> dict[ArmKey, CellSheet]:
        """*arm* *misses* cells behind a perfect prior on its first *n*, beside a rival as perfect."""
        return {winner: _graded([1.0] * n), parent: _graded([1.0] * 28), arm: _graded([0.0] * misses + [1.0] * (n - misses))}  # fmt: skip

    winner, lucky, bound = ArmKey("winner"), ArmKey("lucky"), pobb_knobs(stops_on="e_process")
    unsat = {lucky: _graded([1.0] * 8), parent: _graded([0.0] * 20), arm: _graded([0.0] * 5, [9, 12, 13, 14, 8])}
    # (case, knobs, n_min, field, the arms racing, the arm's stop: outcome, gate, the ε that fired or its flips). On the
    # bound an errored cell is read by no side: seven flips, past 1/α = 6.7. The admission feeds that bound alone.
    table: list[tuple[str, PoBBKnobs, int, dict[ArmKey, CellSheet], list[ArmKey], tuple[str, str, object] | None]] = [
        ("one adverse cell of six: the field shares one fit", trailing, 6, behind(6, 1), [winner, arm], None),
        ("one adverse cell of nine", trailing, 6, behind(9, 1), [winner, arm], None),
        ("two of nine: the ε that fired, never the configured", trailing, 6, behind(9, 2), [winner, arm], ("eliminated", "epsilon", 0.225)),
        ("four of 26", trailing, 6, behind(26, 4), [winner, arm], ("eliminated", "epsilon", 0.3)),
        ("cells its rival never sat", pobb_knobs(epsilon=0.05), 4, unsat, [arm], None),
        ("one label on an n_min prefix, read against no parent", pobb_knobs(), 6, {arm: _graded([1.0, 0.0, 0.0] * 2)}, [arm], None),
        ("lost every cell both scored, on the bound", bound, 4, {parent: _graded([1.0] * 10), arm: _graded([0.0, 0.0, None, *[0.0] * 5])}, [arm], ("eliminated", "e_process", (0, 7))),
        ("won every cell both scored, on the bound", bound, 4, {parent: _graded([0.0] * 10), arm: _graded([1.0] * 8)}, [arm], ("locked_in", "e_process", (8, 0))),
        ("level with the adopted, on the bound", bound, 4, {parent: _graded([0.5] * 10), arm: _graded([0.0, 1.0] * 4)}, [arm], None),
    ]  # fmt: skip
    for case, bent, n_min, field, racing, expected in table:
        check = PoBBCheck(bent, n_min=n_min, ruler=None, parent=parent, admission=0.85)
        stop = check.check(field, dict.fromkeys(racing, 28)).get(arm)
        read = {} if stop is None else stop.check_result
        fired = round(read["epsilon"], 6) if "epsilon" in read else (read.get("wins"), read.get("losses"))
        assert (None if stop is None else (stop.outcome, read["gate"], fired)) == expected, f"{case}: {read}"


def test_a_fatal_row_ends_a_candidate_on_one_sighting_and_an_advisory_never_does() -> None:
    """A transient read fatal cuts a good arm on one row (banking77, 2026-11-18: one stop-finished empty answer at
    row 18 cut an arm that answered 17); a structural one read advisory pays on. A provider's filter trips on one
    row's text, as an empty answer is one attempt's: the rate cuts them, never one sighting."""

    def warned(kind: str | None) -> dict[str, Any]:
        warning = {"step": "entity_profiling", "code": "json_validate_failed"}
        if kind is not None:
            warning["kind"] = kind
        return {"pipeline_data": {"diagnostics": {"warnings": [warning]}}}

    def said(answer: str, finish: str = "stop", code: str | None = None, **usage: Any) -> dict[str, Any]:
        """An `llm_only` reply saying *answer*, its step finishing *finish* with *usage*, warned *code* if named."""
        step, warnings = {"finish_reason": finish, "reasoning": 0, **usage}, [{"step": "llm_only", "code": code}]
        tokens = {"terminal_node": "llm_only", "step_tokens": {"llm_only": step}}
        return {"predicted": answer, "pipeline_data": tokens | {"diagnostics": {"warnings": warnings if code else []}}}

    # (case, a cell's record, deprecated: what reuse and the rate read, fatal: a cut on one sighting)
    rows: list[tuple[str, dict[str, Any], bool, bool]] = [
        ("a structural warning", warned("structural"), True, True),
        ("a transient warning", warned("transient"), False, False),
        ("a warning naming no kind", warned(None), False, False),
        ("an empty answer", said("", code="content_empty"), True, False),
        ("a filtered answer", said("", code="content_filtered"), True, False),
        ("an empty answer cut at the ceiling", said("", "length"), True, False),
        ("an answer cut at the ceiling: the prompt's miss", said("**TRUE**", "length"), False, False),
        ("an empty answer stopped unwarned", said(""), False, False),
        ("a cell re-asked past a cut that answered", said("**TRUE**", reasked_stops=["error"]), False, False),
    ]
    for case, record, deprecated, fatal in rows:
        cell = measurement(0, 0.0, **record)
        read = classify_result(cell.facts)
        assert (read.deprecates, bool(read.fatal_codes)) == (deprecated, fatal), f"{case}: {read}"
        assert cell.scored("fitness") and cell.value("fitness") == 0.0, f"{case}: no graded miss"

    degradation = DegradationCheck(threshold=0.4, min_samples=3)
    sig = degradation.check([measurement(0, 1.0), measurement(1, 1.0, **warned("structural"))])
    assert sig is not None and sig.check_result["fatal"] is True, "a structural row is fatal at once"
    for kind in ("transient", None):
        advisory = [measurement(i, 1.0, **warned(kind)) for i in range(6)]
        assert degradation.check(advisory) is None, f"a {kind} warning is advisory, never a cut"
    for code in ("content_empty", "content_filtered"):
        one = [*(measurement(i, 1.0) for i in range(17)), measurement(17, 0.0, **said("", code=code))]
        assert degradation.check(one) is None, f"one {code} row cut an arm that answered 17"
        mostly = [measurement(i, 0.0, **said("", code=code)) for i in range(2)] + [measurement(2, 1.0)]
        rate_cut = degradation.check(mostly)
        assert rate_cut is not None and rate_cut.check_result["fatal"] is not True, f"{code}: no rate cut"
    assert degradation.check(sheet([measurement(0, 1.0), measurement(1, 0.0)]).cells) is None
    # The rate arm, with the fast path off so the threshold is what is under test.
    rated = DegradationCheck(threshold=0.4, min_samples=3, fatal_fastpath=False)
    structural = [measurement(sid, 0.0, **warned("structural")) for sid in (0, 9)]
    clean = [measurement(i, 1.0) for i in range(1, 6)]
    assert rated.check([structural[0], *clean[:4]]) is None, "1/5 = 0.2, under the bar"
    rate_cut = rated.check([*structural, *clean[:2]])
    assert rate_cut is not None and rate_cut.check_result["degraded_rate"] == pytest.approx(0.5)
    late = degradation.check([*(measurement(i, 1.0) for i in range(17)), structural[1]])
    assert late is not None
    assert (late.check_result["degraded_count"], late.check_result["total_scored"]) == (1, 18), (
        "a one-row cut read every row it scored as degraded"
    )
