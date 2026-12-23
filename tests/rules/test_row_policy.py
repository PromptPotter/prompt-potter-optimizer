"""A race's replays (`application/bench/resume.py::replay_all_mismatches` over `optimizers/race.py`'s records):
the decision a resume re-reads by value on the cells banked now."""

from collections.abc import Mapping, Sequence
from typing import Any

from factories import (
    degradation_health,
    election,
    measurement,
    measurements,
    optimizer_state,
    pobb_knobs,
    samples,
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
    gate_tests,
)
from promptpotter.domain.crowning_bar import CrowningBar, NextParent
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import ArmKey, ReadingState
from promptpotter.domain.records.decision import Replayed, decision
from promptpotter.domain.round import Round, RoundRows
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.scoring import CellSheet
from rules.scoring_values import _PAIRS


def _round(cells: Mapping[ArmKey, CellSheet]) -> Round:
    return Round(
        sheets=RoundRows(cells=dict(cells)),
        round=3,
        folds={},
        caught={},
        election=election(),
        origin_panel=OverlapReading.unpaired(ReadingState.NOT_HELD),
        health=degradation_health(),
        start=None,
        optimizer_state=optimizer_state(),
    )


_TEN = samples(10, "g")


def _graded_ten(grades: Mapping[int, float | None]) -> CellSheet:
    return sheet(
        measurement(i, g, sample_key=_TEN[i].key)
        if g is not None
        else measurement(i, None, sample_key=_TEN[i].key, error="boom", error_category="SERVER")
        for i, g in grades.items()
    )


def _stops(walked: Mapping[ArmKey, CellSheet], parent: CellSheet, **knobs: Any) -> Mapping[ArmKey, Any]:
    """PoBB's check on *walked* beside the parent's prior."""
    check = PoBBCheck(pobb_knobs(**knobs), n_min=4, ruler=None, parent=ArmKey("parent"), admission=0.85)
    check.register_completed(parent, key=ArmKey("parent"))
    return check.check({ArmKey("parent"): parent, **walked}, {key: len(_TEN) for key in walked})


def _cut(walked: Mapping[ArmKey, CellSheet], parent: CellSheet, **knobs: Any) -> EliminationCut:
    """The record PoBB's cut of `c1` files."""
    stop = _stops(walked, parent, **knobs).get(ArmKey("c1"))
    assert isinstance(stop, PoBBStop), f"guard: c1 cut under {knobs}"
    return EliminationCut.of(stop, ArmKey("c1"), ArmKey("parent"))


def _winner(arms: list[ArmKey], adopted: ArmKey, *, coverage_floor: int, next_parent: NextParent) -> RoundWinner:
    """An election on potter's shipped `paired_election` bar (`paired_point` at admission 0.85)."""
    bar = CrowningBar(statistic="paired_point", admission=0.85)
    return RoundWinner(
        arms=arms,
        parent=None,
        coverage_floor=coverage_floor,
        bar=bar,
        next_parent=next_parent,
        adopted=adopted,
        pairs=_PAIRS,
    )


# (case, the record, its outcome as filed, the round's banked cells, None where it replays, else (the outcomes it
# may replay as, the arm it then stands on))
type _Row = tuple[str, Replayed, Any, Mapping[ArmKey, CellSheet], tuple[tuple[Any, ...], ArmKey | None] | None]


def _gated(name: str, own: float, parent: float, passed: bool) -> _Row:
    """An arm's first block under a gate's `bar: parent`, its objective *own* against its parent's *parent*, filed
    *passed*: a replay re-deciding it otherwise is a mismatch."""
    block, arm, knobs = [measurement(i, 1.0, objective=own) for i in range(2)], ArmKey(name), BeatsBarKnobs(bar="parent", thresholds=[])  # fmt: skip
    banked: dict[str, MinibatchBar] = {arm: MinibatchBar(parent_id="p", objectives={"0": parent, "1": parent})}
    test = bar_test(knobs, banked, arm, sheet(block), 2)
    assert test is not None, f"guard: {name}'s block tested"
    return f"the parent gate's test of {name}", test[0], passed, {arm: sheet(block)}, None


_BASE = [1.0] * 10 + [0.0] * 10
_WON, _TIED, _LOST = ArmKey("won"), ArmKey("tied"), ArmKey("lost")
_DRAW = {ArmKey("parent"): _BASE, _WON: [*_BASE[:10], 1.0, *_BASE[11:]]}
_DRAW |= {_TIED: [0.0, 1.0, *_BASE[2:10], 1.0, *_BASE[11:]], _LOST: [0.0, 0.0, *_BASE[2:10], 1.0, *_BASE[11:]]}


def _elected(arms: list[ArmKey], next_parent: NextParent, ending: RoundEnding, stands_on: ArmKey | None) -> _Row:
    """An election re-graded off a crown it filed: it replays as its ending, led by its first arm."""
    vote = _winner(arms, ArmKey("parent"), coverage_floor=6, next_parent=next_parent)
    on = {key: sheet(measurements(_DRAW[key])) for key in (ArmKey("parent"), *arms)}
    return f"{next_parent} over {arms}", vote, [RoundEnding.CROWNED, "gone"], on, (([ending, arms[0]],), stands_on)


def test_every_replayer_reads_an_absent_arm_as_no_cut_no_gain_and_no_winner() -> None:
    """A resume re-reads each recorded decision by value on the cells banked now: an absent arm, a rival
    re-graded or fewer cells move it, and the cells it read replay it."""
    c1, bar_arm, full = ArmKey("c1"), ArmKey("parent"), _graded_ten(dict.fromkeys(range(10), 1.0))
    # A cut fit on seven cells (an errored one is read by no side), and one off rows its rivals never answered:
    # c1 lost 0..5, c2 won 4..9, two shared rows short of the depth a cut reads, so only `per_round`'s union cuts.
    walked = _graded_ten({i: None if i == 2 else 1.0 if i == 4 else 0.0 for i in range(8)})
    apart = {c1: _graded_ten(dict.fromkeys(range(6), 0.0)), ArmKey("c2"): _graded_ten(dict.fromkeys(range(4, 10), 1.0))}  # fmt: skip
    fit, per_round = _cut({c1: walked}, full, epsilon=0.30), _cut(apart, full, shape="per_round")
    lost_all = _graded_ten({i: None if i == 2 else 0.0 for i in range(8)})
    stop = _stops({c1: lost_all}, full, stops_on="e_process")[c1]
    bound = BoundStopped.of(stop, c1, bar_arm, CrowningBar(statistic="e_process", admission=0.85))
    nothing: tuple[Any, ...] = (False, None, [], [RoundEnding.HELD, None])
    table: list[_Row] = [
        ("an absent arm's p_best cut", fit, True, {}, (nothing, None)),
        ("an absent arm's paired-t cut", PairedTCut(objective=CapoObjective(length_penalty=0.0, length_norm=1), arm=c1, queries_scored=8, alpha=0.05, survivors=1, raced_against=[bar_arm], outscored_by=[bar_arm]), True, {}, (nothing, None)),
        ("an absent arm's minibatch gate", MinibatchTested(arm=c1, parent_id="p", parent_scores={"g0": 0.0}, sigma=0.0, sigma_prime=1.0), True, {}, (nothing, None)),
        ("an absent arm's threshold gate", ThresholdTested(arm=c1, stage=1, threshold=0.0, cells=["g0"], mean=1.0), True, {}, (nothing, None)),
        ("an absent arm's crown", _winner([c1], bar_arm, coverage_floor=1, next_parent="not_lost"), [RoundEnding.CROWNED, c1], {}, (nothing, None)),
        ("an absent arm kept", PopulationKept(survivors=[c1], earlier={}), [c1], {}, (nothing, None)),
        ("a cut on the cells it was fit on", fit, True, {c1: walked, bar_arm: full}, None),
        ("a cut whose rival now misses every cell", fit, True, {c1: walked, bar_arm: _graded_ten(dict.fromkeys(range(10), 0.0))}, ((False,), None)),
        ("a per_round cut on rows its rivals never answered", per_round, True, {bar_arm: full, **apart}, None),
        ("a stop on the crown's bound, on its seven flips, past 1/alpha = 6.7", bound, True, {c1: lost_all, bar_arm: full}, None),
        ("a stop on the crown's bound, on fewer cells", bound, True, {c1: lost_all, bar_arm: _graded_ten(dict.fromkeys(range(4), 1.0))}, ((False,), None)),
        _gated("between", 0.5, 0.8, False),
        _gated("mirror", 0.3, 0.1, True),
        _elected([_WON, _TIED], "not_lost", RoundEnding.CROWNED, _WON),
        _elected([_TIED], "not_lost", RoundEnding.MOVED, _TIED),
        _elected([_LOST], "not_lost", RoundEnding.HELD, None),
        _elected([_LOST], "leading", RoundEnding.MOVED, _LOST),
        _elected([_TIED], "crowned", RoundEnding.HELD, None),
    ]  # fmt: skip
    for case, inputs, recorded, cells, replays_as in table:
        found = replay_all_mismatches(_round(cells), [decision(inputs, recorded, node=None)])
        outcomes, stands_on = replays_as or ((), None)
        read = [(m.current_outcome in outcomes, m.stands_on) for m in found]
        assert read == ([] if replays_as is None else [(True, stands_on)]), f"{case}: {found}"
    # The reference's reading: each survivor on every cell it was read on, earlier rounds' included,
    # so an incumbent's deeper blocks outrank an offspring's one lucky block.
    chars = {"target_prompt_chars": 10}
    lucky = sheet(measurements([1.0, 1.0, 0.0, 0.0], sample_ids=[10, 11, 12, 13], pipeline_data=chars))
    rows = {c1: lucky, bar_arm: sheet(measurements([0.0] * 4, pipeline_data=chars))}
    for earlier, ranked in (({bar_arm: {f"e{i}": 1.0 for i in range(8)}}, [bar_arm, c1]), ({}, [c1, bar_arm])):
        survived = PopulationKept(survivors=[c1, bar_arm], earlier=earlier)
        assert survived.rank(rows) == ranked, f"population_kept on {earlier} ranked otherwise"


def _replays(tested: MinibatchTested | ThresholdTested, passed: bool, rows: Sequence[Any]) -> bool:
    return replay_all_mismatches(_round({tested.arm: sheet(rows)}), [decision(tested, passed, node=None)]) == []


def test_a_gates_thresholds_are_its_stages_and_a_walk_past_the_last_passed() -> None:
    block, arm = 2, ArmKey("c1")
    # At the bar on block 1 (0.5, passed at-or-above); its mean over two blocks, 0.35, short of it.
    walked = [measurement(i, 1.0, objective=o) for i, o in enumerate((0.5, 0.5, 0.2, 0.2))]
    for thresholds, cut_at in (([0.5], None), ([0.5, 0.5], 2)):
        knobs = BeatsBarKnobs(bar="fixed", thresholds=thresholds)
        for stage in (1, 2):
            taken = walked[: stage * block]
            test = bar_test(knobs, {}, arm, sheet(taken), block)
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
    ungraded = bar_test(BeatsBarKnobs(bar="fixed", thresholds=[0.0]), {}, arm, sheet([measurement(0, None)]), block)
    assert ungraded is not None and ungraded[1] is False, "a stage with no graded cell passed"


def test_a_parent_gate_tests_each_arm_against_the_bar_banked_for_its_own_parent() -> None:
    # No `_gated` row states this: those hold one arm's replay, never which bar the gate read for which arm.
    weak, strong = ArmKey("weak"), ArmKey("strong")
    bars: dict[str, MinibatchBar] = {
        weak: MinibatchBar(parent_id="p1", objectives={"0": 0.1, "1": 0.1}),
        strong: MinibatchBar(parent_id="p2", objectives={"0": 0.9, "1": 0.9}),
    }
    level = sheet(measurement(i, 1.0, objective=0.5) for i in range(2))
    tests = gate_tests(BeatsBarKnobs(bar="parent", thresholds=[]), bars, dict.fromkeys((weak, strong), level), 2)
    assert {arm: passed for arm, (_, passed) in tests.items()} == {weak: True, strong: False}
    tested = tests[strong][0]
    assert isinstance(tested, MinibatchTested) and tested.parent_id == "p2", "one arm's parent bar decided another's"
