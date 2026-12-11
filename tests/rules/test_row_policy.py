"""Rules of the row policy and a race's replays (`optimizers/row_policy.py`,
`scoring/race_protocol.py`): the rows a walk sends and the cut its record replays."""

from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from factories import (
    degradation_health,
    election,
    measurement,
    measurements,
    optimizer_state,
    pobb_knobs,
    samples,
    scorer_of,
    sheet,
)

from promptpotter.application.bench.resume import replay_all_mismatches
from promptpotter.application.optimizers.capo.members import PopulationKept
from promptpotter.application.optimizers.potter.election import RoundWinner
from promptpotter.application.optimizers.race import (
    BeatsBarKnobs,
    BoundStopped,
    CapoObjective,
    EliminationCut,
    MinibatchBar,
    MinibatchTested,
    PairedTCut,
    PoBBCheck,
    PoBBStop,
    ThresholdTested,
    bar_test,
)
from promptpotter.application.optimizers.row_policy import FieldRead, RowGround, RowKnobs, send_rows
from promptpotter.application.scoring.paired import RoundPairs, grade_measurands
from promptpotter.application.scoring.race_protocol import View, WalkView
from promptpotter.application.scoring.turns import Turn
from promptpotter.domain.bank import Sample
from promptpotter.domain.crowning_bar import CrowningBar
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import ArmKey, ReadingState
from promptpotter.domain.records.decision import decision
from promptpotter.domain.round import Round, RoundRows
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.ruler import DeltaRuler, anchor_id_of
from promptpotter.domain.scoring import CellSheet


def delta_ruler(
    delta: Mapping[int, float],
    *,
    mu: float = 0.0,
    sigma: float = 2.0,
    se: float | Mapping[int, float] = 0.5,
    sigma_theta: float = 1.5,
) -> DeltaRuler:
    """Keyed by slot here, by the slot's `measurement` key on the ruler."""
    keyed = {str(sid): d for sid, d in delta.items()}
    return DeltaRuler(
        delta=keyed,
        delta_se=({str(sid): s for sid, s in se.items()} if isinstance(se, Mapping) else dict.fromkeys(keyed, se)),
        mu_delta=mu,
        sigma_delta=sigma,
        sigma_theta=sigma_theta,
        calibration_model="1PL",
        anchor_id=anchor_id_of(keyed, mu, sigma, "1PL"),
    )


def _round(cells: dict[ArmKey, CellSheet], **kw: Any) -> Round:
    fields: dict[str, Any] = {
        "folds": {},
        "caught": {},
        "election": election(),
        "origin_panel": OverlapReading.unpaired(ReadingState.NOT_HELD),
        "health": degradation_health(),
        "start": None,
        "optimizer_state": optimizer_state(),
    }
    return Round(sheets=RoundRows(cells=cells), **fields | kw)


def _keyed_ruler(rows: Sequence[Sample]) -> DeltaRuler:
    """A warm ruler on *rows* by their `Sample.key`, δ = slot − 4: an answer at θ tells most on the
    row whose δ sits nearest it."""
    slots = delta_ruler({int(s.id): float(s.id) - 4.0 for s in rows})
    return slots.model_copy(
        update={
            "delta": {s.key: slots.delta[str(s.id)] for s in rows},
            "delta_se": {s.key: slots.delta_se[str(s.id)] for s in rows},
        }
    )


_TEN = samples(10, "g")


def _row_knobs(**bend: Any) -> RowKnobs:
    return pobb_knobs(row_choice="informative", refit="per_round", shape="per_candidate", dispatch="batch").model_copy(
        update=bend
    )


def test_each_walk_leads_with_the_row_its_theta_reads_most_and_loses_none() -> None:
    walks = (ArmKey("c1"), ArmKey("c2"))
    fit = FieldRead(
        theta={walks[0]: -2.0, walks[1]: 3.0},
        variance=dict.fromkeys(walks, 1.0),
        p_best=dict.fromkeys(walks, 0.5),
        bar=dict.fromkeys(walks, 0.05),
    )
    warm = _keyed_ruler(_TEN)
    # knobs, the fit, the ruler, the round's θ, c1's calls out → the slot each walk leads with, and
    # the slots a block of one row a walk sends each.
    table: list[tuple[dict[str, str], FieldRead[ArmKey] | None, DeltaRuler | None, int | None, int, Any]] = [
        # `per_round` refit reads the parent's θ for every walk, never the field's.
        ({}, fit, warm, 0, 0, ((4, 4), ([4], [4]))),
        # `per_decision` under `per_candidate`: one shared θ set, so both answer the same rows.
        ({"refit": "per_decision"}, fit, warm, 0, 0, ((2, 2), ([2], [2]))),
        # `per_decision` under `per_round`: each at its own θ, the block's two calls one a walk.
        ({"refit": "per_decision", "shape": "per_round"}, fit, warm, 0, 0, ((2, 7), ([2], [7]))),
        # Before a check first fits, the round's θ stands in for every walk's.
        ({"refit": "per_decision", "shape": "per_round"}, None, warm, 1, 0, ((5, 5), ([5], [5]))),
        # A call out keeps its seat at the head; the choice ranks only the rows behind it.
        ({}, fit, warm, 0, 1, ((0, 4), ([], [4]))),
        # `random`, or a cold ruler that tells every row alike, keeps the sampler's order.
        ({"row_choice": "random"}, fit, warm, 0, 0, ((0, 0), ([0], [0]))),
        ({}, fit, None, 0, 0, ((0, 0), ([0], [0]))),
        # An adopted that reads no θ informs no row: never a centre's 0.
        ({}, None, warm, None, 0, ((0, 0), ([0], [0]))),
    ]
    for bend, read, ruler, theta, out, (led, sent) in table:
        view = View({key: WalkView([], _TEN, out if key == walks[0] else 0, len(_TEN)) for key in walks}, opening=False)
        ground: RowGround[ArmKey] = RowGround(ruler, None if theta is None else float(theta), 4, 1, {})
        chosen = send_rows(view, {}, read, _row_knobs(**bend), ground)
        assert tuple(int(chosen.order[key][0].id) for key in walks) == led, (
            f"{bend} at θ={theta}: the walks led with the wrong rows"
        )
        assert tuple([int(s.id) for s in chosen.sends[key]] for key in walks) == sent, (
            f"{bend} at θ={theta}: the block sent the wrong rows"
        )
        for key in walks:
            assert sorted(int(s.id) for s in chosen.order[key]) == list(range(10)), (
                f"{bend}: the choice lost or added a row"
            )


def test_a_rolling_decision_sends_none_where_the_calls_out_can_settle_the_cut() -> None:
    # ε(n) 0.05: `contested` and `idle` sit just above it, `sure` far past it.
    read = FieldRead(
        theta={},
        variance=dict.fromkeys(map(ArmKey, ("contested", "idle", "sure")), 1.0),
        p_best={ArmKey("contested"): 0.06, ArmKey("idle"): 0.06, ArmKey("sure"): 0.9},
        bar=dict.fromkeys(map(ArmKey, ("contested", "idle", "sure")), 0.05),
    )
    rows, deep = samples(6, "r"), sheet(measurements([1.0] * 6)).cells
    # walk → its depth's cells, its calls out, and the new calls a decision then sends it.
    table = {
        # One call out on a decision one answer can move across its bar: it waits on that call.
        "contested": (deep, 1, 0),
        # None out: nothing can settle it, so it is sent the one call that can.
        "idle": (deep, 0, 1),
        # No answer moves it to its bar: every row its budget takes is sent at once.
        "sure": (deep, 0, 6),
        # Unread yet: sent the calls that bring it to the depth the cut first reads.
        "young": ((), 0, 4),
    }
    knobs = _row_knobs(row_choice="random", dispatch="rolling")
    ground: RowGround[ArmKey] = RowGround(None, 0.0, 4, 1, {})

    def sent(outs: Mapping[str, int]) -> dict[str, int]:
        view = View(
            {
                ArmKey(name): WalkView(taken, rows, outs[name], len(taken) + len(rows))
                for name, (taken, _, _) in table.items()
            },
            opening=False,
        )
        return {key: len(s) for key, s in send_rows(view, {}, read, knobs, ground).sends.items()}

    first = sent({name: out for name, (_, out, _) in table.items()})
    assert first == {name: calls for name, (_, _, calls) in table.items()}, f"a rolling decision sent {first}"
    settled = sent({name: out + first[name] for name, (_, out, _) in table.items()})
    assert settled == dict.fromkeys(table, 0), f"a decision whose calls out can settle every walk sent {settled}"


def test_the_round_names_the_row_choice_its_race_ran() -> None:
    warm = _keyed_ruler(_TEN)
    for row_choice, ruler, ran in (
        ("informative", warm, "informative"),
        # A cold ruler tells every row alike: `informative` there runs the sampler's order.
        ("informative", None, "cold"),
        ("random", warm, "random"),
    ):
        assert _row_knobs(row_choice=row_choice).rows_ran(ruler) == ran, (
            f"{row_choice} on a {'warm' if ruler else 'cold'} ruler reported as another choice"
        )


def test_a_random_batch_decision_sends_the_next_block_and_moves_no_walks_rows() -> None:
    taken = measurements([1.0] * 2)
    # The walk's calls out → the block it is sent past them, read off its untaken rows.
    for out, sent in ((0, [2, 3, 4]), (1, [3, 4]), (7, [])):
        view = View({ArmKey("c1"): WalkView(taken, _TEN[2:], out, 10)}, opening=False)
        knobs = _row_knobs(row_choice="random", refit="per_round")
        decision = send_rows(view, {}, None, knobs, RowGround(None, 0.0, None, 3, {}))
        assert [int(s.id) for s in decision.sends[ArmKey("c1")]] == sent, (
            f"{out} out: a random batch race sent another block than its sampler's next"
        )
        ranked = Turn([*_TEN[:2], *decision.order.get(ArmKey("c1"), _TEN[2:])], 1, 1)
        assert not ranked.moved(Turn(_TEN, 1, 1)), "a random batch decision moved a walk's rows"


def _cut(
    walked: Mapping[ArmKey, CellSheet], parent: CellSheet, **knobs: Any
) -> tuple[dict[ArmKey, Any], EliminationCut | None]:
    """PoBB's check on *walked* beside the parent's prior, and the record a cut of `c1` files."""
    stops = _checked(walked, parent, **knobs)[1]
    stop = stops.get(ArmKey("c1"))
    assert stop is None or isinstance(stop, PoBBStop)
    return dict(stops), None if stop is None else EliminationCut.of(stop, ArmKey("c1"), ArmKey("parent"))


def _checked(
    walked: Mapping[ArmKey, CellSheet], parent: CellSheet, **knobs: Any
) -> tuple[PoBBCheck, Mapping[ArmKey, Any]]:
    check = PoBBCheck(pobb_knobs(**knobs), n_min=4, ruler=_keyed_ruler(_TEN), parent=ArmKey("parent"), admission=0.85)
    check.register_completed(parent, key=ArmKey("parent"))
    return check, check.check({ArmKey("parent"): parent, **walked}, {key: len(_TEN) for key in walked})


def _graded_ten(grades: Mapping[int, float | None]) -> CellSheet:
    return sheet(
        measurement(i, g, sample_key=_TEN[i].key)
        if g is not None
        else measurement(i, None, sample_key=_TEN[i].key, error="boom", error_category="SERVER")
        for i, g in grades.items()
    )


def test_a_stop_on_the_crowns_bound_replays_on_the_flips_it_read_and_locks_in_the_arm_it_favours() -> None:
    """`race.py::PoBBCheck.check` under `stops_on: e_process`, and `BoundStopped.replay`."""
    arm, parent = ArmKey("c1"), ArmKey("parent")
    # An errored cell is read by no side: seven cells flipped, past 1/α = 6.7 for the side that won them.
    lost_all = _graded_ten({i: None if i == 2 else 0.0 for i in range(8)})
    for own, against, outcome, flips in (
        (lost_all, _graded_ten(dict.fromkeys(range(10), 1.0)), "eliminated", (0, 7)),
        (_graded_ten(dict.fromkeys(range(8), 1.0)), _graded_ten(dict.fromkeys(range(10), 0.0)), "locked_in", (8, 0)),
        (_graded_ten({i: float(i % 2) for i in range(8)}), _graded_ten(dict.fromkeys(range(10), 0.5)), None, (0, 0)),
    ):
        check, stops = _checked({arm: own}, against, stops_on="e_process")
        if outcome is None:
            assert not stops, "an arm level with the adopted was stopped on the crown's bound"
            continue
        stop = stops[arm]
        assert (stop.outcome, stop.flips.wins, stop.flips.losses) == (outcome, *flips)
        assert stop.check_result["gate"] == "e_process", "the abort lens switches a bound stop off by its own gate"
        assert check.bar is not None
        record = BoundStopped.of(stop, arm, parent, check.bar)
        banked = _round(round=3, cells={arm: own, parent: against})
        assert replay_all_mismatches(banked, [decision(record, True, node=None)]) == [], (
            "the stop the live rule made is not the stop its own record replays"
        )
        short = _round(round=3, cells={arm: own, parent: replace(against, cells=against.cells[:4])})
        assert replay_all_mismatches(short, [decision(record, True, node=None)]), "a stop replayed on fewer cells"


def test_a_cut_replays_on_the_cells_it_was_fit_on_and_on_its_rivals_grades() -> None:
    parent = _graded_ten(dict.fromkeys(range(10), 1.0))
    # An errored cell is read by no side: the cut's record names the seven its field was fit on.
    walked = _graded_ten({i: None if i == 2 else 1.0 if i == 4 else 0.0 for i in range(8)})
    stops, cut = _cut({ArmKey("c1"): walked}, parent, epsilon=0.30)
    assert cut is not None and stops[ArmKey("c1")].check_result["gate"] == "epsilon"
    assert cut.cells[ArmKey("c1")] == [_TEN[i].key for i in range(8) if i != 2]
    # The round banks the parent re-read on its cells beside the arm, as the loop files it.
    banked = {ArmKey("c1"): walked, ArmKey("parent"): parent}
    assert replay_all_mismatches(_round(round=3, cells=banked), [decision(cut, True, node=None)]) == [], (
        "the cut the live rule made is not the cut its own record replays"
    )
    # A rival's re-grade reaches the replay: a parent that now misses every cell cuts nothing.
    regraded = {**banked, ArmKey("parent"): _graded_ten(dict.fromkeys(range(10), 0.0))}
    [rival_moved] = replay_all_mismatches(_round(round=3, cells=regraded), [decision(cut, True, node=None)])
    assert rival_moved.current_outcome is False, "the replay read its rival's grades by value"


def test_a_per_round_cut_reads_rows_its_rivals_never_answered_and_its_record_replays() -> None:
    parent = _graded_ten(dict.fromkeys(range(10), 1.0))
    # Apart: c1 lost 0..5, c2 won 4..9, so the two share two rows, short of the depth a cut reads.
    apart = {
        ArmKey("c1"): _graded_ten(dict.fromkeys(range(6), 0.0)),
        ArmKey("c2"): _graded_ten(dict.fromkeys(range(4, 10), 1.0)),
    }
    for shape, cuts in (("per_candidate", False), ("per_round", True)):
        stops, cut = _cut(apart, parent, shape=shape)
        assert (cut is not None) is cuts, f"{shape}: the union read cut {sorted(stops)}"
        if cut is None:
            continue
        assert set(cut.cells[ArmKey("c1")]) == {s.key for s in _TEN[:6]}, "the arm's cells moved"
        banked = {ArmKey("parent"): parent, **apart}
        assert replay_all_mismatches(_round(round=3, cells=banked), [decision(cut, True, node=None)]) == [], (
            "a per_round cut does not replay on its own record"
        )


def test_every_replayer_reads_an_absent_arm_as_no_cut_no_gain_and_no_winner() -> None:
    unwalked, bar_arm = ArmKey("c1"), ArmKey("parent")
    objective = CapoObjective(length_penalty=0.0, length_norm=1)
    paired = PairedTCut(
        objective=objective,
        arm=unwalked,
        queries_scored=8,
        alpha=0.05,
        survivors=1,
        raced_against=[bar_arm],
        outscored_by=[bar_arm],
    )
    _, cut = _cut(
        {unwalked: _graded_ten(dict.fromkeys(range(8), 0.0))}, _graded_ten(dict.fromkeys(range(10), 1.0)), epsilon=0.30
    )
    assert cut is not None, "guard: the check cut the arm"
    for inputs, recorded in (
        (cut, True),
        (paired, True),
        (MinibatchTested(arm=unwalked, parent_id="p", parent_scores={"g0": 0.0}, sigma=0.0, sigma_prime=1.0), True),
        (ThresholdTested(arm=unwalked, stage=1, threshold=0.0, cells=["g0"], mean=1.0), True),
        (
            RoundWinner(
                arms=[unwalked],
                parent=None,
                coverage_floor=1,
                bar=CrowningBar(statistic="paired_point", admission=0.75),
                next_parent="not_lost",
                adopted=bar_arm,
                pairs=RoundPairs(
                    path=(CycleHop(campaign_id="camp", cycle_id="cyc"),),
                    instrument_id="bank",
                    dataset_hash="ds",
                    measurands=tuple(grade_measurands(scorer_of())),
                ),
            ),
            [RoundEnding.CROWNED, unwalked],
        ),
        (PopulationKept(survivors=[unwalked], earlier={}), [unwalked]),
    ):
        [gone] = replay_all_mismatches(_round(round=3, cells={}), [decision(inputs, recorded, node=None)])
        assert gone.current_outcome in (False, None, [], [RoundEnding.HELD, None]), (
            f"{inputs.kind}: an absent arm's decision replayed"
        )
    # The reference's reading: each survivor on every cell it was read on, earlier rounds' included,
    # so an incumbent's deeper blocks outrank an offspring's one lucky block.
    chars = {"target_prompt_chars": 10}
    lucky = sheet(measurements([1.0, 1.0, 0.0, 0.0], sample_ids=[10, 11, 12, 13], pipeline_data=chars))
    rows = {unwalked: lucky, bar_arm: sheet(measurements([0.0] * 4, pipeline_data=chars))}
    for earlier, ranked in (
        ({bar_arm: {f"e{i}": 1.0 for i in range(8)}}, [bar_arm, unwalked]),
        ({}, [unwalked, bar_arm]),
    ):
        survived = PopulationKept(survivors=[unwalked, bar_arm], earlier=earlier)
        assert survived.rank(rows) == ranked, f"population_kept on {earlier} ranked otherwise"


def _replays(tested: MinibatchTested | ThresholdTested, passed: bool, rows: Sequence[Any]) -> bool:
    banked = _round(round=3, cells={tested.arm: sheet(rows)})
    return replay_all_mismatches(banked, [decision(tested, passed, node=None)]) == []


def test_a_gates_bar_is_its_parents_scores_or_its_threshold_as_its_knob_declares() -> None:
    block = 2
    # (its own objective, its parent's): `between` sits under its parent and over the 0.4
    # threshold, `mirror` over its parent and under the threshold.
    arms = {ArmKey("between"): (0.5, 0.8), ArmKey("mirror"): (0.3, 0.1)}
    rows = {arm: [measurement(i, 1.0, objective=own) for i in range(block)] for arm, (own, _) in arms.items()}
    bars: dict[str, MinibatchBar] = {
        arm: MinibatchBar(parent_id="p", objectives={str(i): parent for i in range(block)})
        for arm, (_, parent) in arms.items()
    }
    for knobs, walks_on in (
        (BeatsBarKnobs(bar="parent", thresholds=[]), "mirror"),
        (BeatsBarKnobs(bar="fixed", thresholds=[0.4]), "between"),
    ):
        for arm in arms:
            test = bar_test(knobs, bars, arm, rows[arm], block)
            assert test is not None, f"bar={knobs.bar} left {arm}'s first block untested"
            tested, passed = test
            assert passed is (arm == walks_on), f"bar={knobs.bar} read {arm} against the other bar"
            assert _replays(tested, passed, rows[arm]), f"bar={knobs.bar}: {arm}'s test does not replay"


def test_a_gates_thresholds_are_its_stages_and_a_walk_past_the_last_passed() -> None:
    block, arm = 2, ArmKey("c1")
    # At the bar on block 1 (0.5, passed at-or-above); its mean over two blocks, 0.35, short of it.
    walked = [measurement(i, 1.0, objective=o) for i, o in enumerate((0.5, 0.5, 0.2, 0.2))]
    for thresholds, cut_at in (([0.5], None), ([0.5, 0.5], 2)):
        knobs = BeatsBarKnobs(bar="fixed", thresholds=thresholds)
        for stage in (1, 2):
            taken = walked[: stage * block]
            test = bar_test(knobs, {}, arm, taken, block)
            if stage > len(thresholds):
                assert test is None, f"{thresholds}: a walk past the last stage was tested again"
                continue
            assert test is not None
            tested, passed = test
            assert passed is (stage != cut_at), f"{thresholds}: stage {stage} read another bar or other cells"
            assert _replays(tested, passed, taken), f"{thresholds}: stage {stage} does not replay"
            # A re-grade reaches the replay: the same cells, graded under the bar, replay as cut.
            regraded = [measurement(i, 1.0, objective=0.0) for i in range(len(taken))]
            assert _replays(tested, False, regraded), "the replay read its recorded mean, not the rescored rows"
    ungraded = bar_test(BeatsBarKnobs(bar="fixed", thresholds=[0.0]), {}, arm, [measurement(0, None)], block)
    assert ungraded is not None and ungraded[1] is False, "a stage with no graded cell passed"
