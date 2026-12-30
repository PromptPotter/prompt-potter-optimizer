"""A race's replays (`application/mask/divergence.py::replay_all_mismatches` over `optimizers/race.py`'s records):
the decision a resume re-reads by value on the cells banked now."""

from collections.abc import Mapping, Sequence
from typing import Any

from factories import (
    arm_state,
    degradation_health,
    election,
    measurement,
    measurements,
    optimizer_state,
    pobb_knobs,
    samples,
    sheet,
)

from promptpotter.application.mask.divergence import replay_all_mismatches
from promptpotter.application.optimizer_contract import RankedWinner
from promptpotter.application.optimizers.potter.election import RoundWinner
from promptpotter.application.optimizers.potter.knobs import NextParent
from promptpotter.application.optimizers.race import (
    BoundStopped,
    EliminationCut,
    PairedTCut,
    PoBBCheck,
    PoBBStop,
    StageRead,
    cells_of,
    stage_of,
    stage_passed,
)
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.evaluator import PartReading
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.records.decision import ReplayContext, Replayed, decision
from promptpotter.domain.round import Round, RoundRows
from promptpotter.domain.round_ending import RoundEnding, RunGoal, Taken
from promptpotter.domain.scoring import CellSheet
from rules.scoring_values import _PAIRS


def _round(cells: Mapping[ArmKey, CellSheet]) -> Round:
    return Round(
        sheets=RoundRows(cells=dict(cells)),
        arms={key: arm_state() for key in cells},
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
    check = PoBBCheck(pobb_knobs(**knobs), n_min=4, ruler=None, adopted=ArmKey("parent"), admission=0.85)
    check.register_completed(parent, key=ArmKey("parent"))
    return check.check({ArmKey("parent"): parent, **walked}, {key: len(_TEN) for key in walked})


def _cut(walked: Mapping[ArmKey, CellSheet], parent: CellSheet, **knobs: Any) -> EliminationCut:
    """The record PoBB's cut of `c1` files."""
    stop = _stops(walked, parent, **knobs).get(ArmKey("c1"))
    assert isinstance(stop, PoBBStop), f"guard: c1 cut under {knobs}"
    return EliminationCut.of(stop, ArmKey("c1"), ArmKey("parent"))


def _winner(arms: list[ArmKey], adopted: ArmKey, *, coverage_floor: int, next_parent: NextParent) -> RoundWinner:
    """An election on potter's shipped `paired_election` crown."""
    return RoundWinner(
        arms=arms,
        coverage_floor=coverage_floor,
        crown="any_gain",
        admission=0.85,
        elects_on="fitness",
        goal=None,
        taken={},
        next_parent=next_parent,
        adopted=adopted,
        pairs=_PAIRS,
    )


# (case, the record, its outcome as filed, the round's banked cells, None where it replays, else (the outcomes it
# may replay as, the arm it then stands on))
type _Row = tuple[str, Replayed, Any, Mapping[ArmKey, CellSheet], tuple[tuple[Any, ...], ArmKey | None] | None]


def _gated(name: str, own: float, parent: float, passed: bool) -> _Row:
    """An arm's first block under the stage `lift(objective, over=parent) > 0`, its objective *own* against its
    parent's *parent* on the same cells, filed *passed*: a replay re-deciding it otherwise is a mismatch."""
    arm, over = ArmKey(name), ArmKey("p")
    cells = {key: sheet(measurement(i, 1.0, objective=v) for i in range(2)) for key, v in ((arm, own), (over, parent))}
    read = StageRead(arm=arm, stage=1, text="lift(objective, over=parent) > 0", over=over, cells=cells_of(cells), reading=PartReading(value=float(passed), terms={}))  # fmt: skip
    return f"the parent stage's read of {name}", read, passed, cells, None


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
    # A cut fit on seven cells: an errored one is read by no side.
    walked = _graded_ten({i: None if i == 2 else 1.0 if i == 4 else 0.0 for i in range(8)})
    fit = _cut({c1: walked}, full, epsilon=0.30)
    lost_all = _graded_ten({i: None if i == 2 else 0.0 for i in range(8)})
    stop = _stops({c1: lost_all}, full, stops_on="e_process")[c1]
    bound = BoundStopped.of(stop, c1, bar_arm)
    nothing: tuple[Any, ...] = (False, None, [], [RoundEnding.HELD, None])
    table: list[_Row] = [
        ("an absent arm's p_best cut", fit, True, {}, (nothing, None)),
        ("an absent arm's paired-t cut", PairedTCut(text="outscored_p(fitness, over=rival)", reading=PartReading(value=None, terms={}), arm=c1, cells=cells_of({c1: walked, bar_arm: full}), alpha=0.05, survivors=1, raced_against=[bar_arm], outscored_by=[bar_arm]), True, {}, (nothing, None)),
        ("an absent arm's stage gate", StageRead(arm=c1, stage=1, text="average(objective) >= 0", over=None, cells=cells_of({c1: walked}), reading=PartReading(value=1.0, terms={})), True, {}, (nothing, None)),
        ("an absent arm's crown", _winner([c1], bar_arm, coverage_floor=1, next_parent="not_lost"), [RoundEnding.CROWNED, c1], {}, (nothing, None)),
        ("a cut on the cells it was fit on", fit, True, {c1: walked, bar_arm: full}, None),
        ("a cut whose rival now misses every cell", fit, True, {c1: walked, bar_arm: _graded_ten(dict.fromkeys(range(10), 0.0))}, ((False,), None)),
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
        found = replay_all_mismatches(
            ReplayContext(_round(cells), [decision(inputs, recorded, node=None)], (), frozenset())
        )
        outcomes, stands_on = replays_as or ((), None)
        read = [(m.current_outcome in outcomes, m.stands_on) for m in found]
        assert read == ([] if replays_as is None else [(True, stands_on)]), f"{case}: {found}"


def test_a_filed_round_decides_the_same_when_read_again() -> None:
    """A resume that priced a lead otherwise than its round did would stand on another prompt, unsaid."""
    parent = ArmKey("parent")
    # `_WON` leads by 5 in 100. A dear one stands nowhere, one at a price where there was none neither.
    for arm, in_hand, crowned in ((0.02, 0.01, False), (0.011, 0.01, True), (0.01, 0.0, False), (0.0, 0.01, True)):
        priced: dict[str, Any] = {
            "goal": RunGoal(right=1, then="price", more_right=20),
            "taken": {_WON: Taken(arm=arm, in_hand=in_hand)},
        }
        election = _winner([_WON], parent, coverage_floor=6, next_parent="not_lost").model_copy(update=priced)
        ranked = RankedWinner(arms=[_WON], incumbent=parent, elects_on="fitness", whole_line=False, **priced)
        filed = [
            (election, [RoundEnding.CROWNED if crowned else RoundEnding.HELD, _WON]),
            (ranked, _WON if crowned else None),
        ]
        on = {key: sheet(measurements(_DRAW[key])) for key in (parent, _WON)}
        for inputs, outcome in filed:
            read_back = type(inputs).model_validate_json(inputs.model_dump_json())
            held = ReplayContext(_round(on), [decision(read_back, outcome, node=None)], (), frozenset())
            assert replay_all_mismatches(held) == [], (type(inputs).__name__, arm, in_hand)


def _replays(read: StageRead, passed: bool, rows: Sequence[Any]) -> bool:
    held = _round({read.arm: sheet(rows)})
    return replay_all_mismatches(ReplayContext(held, [decision(read, passed, node=None)], (), frozenset())) == []


def test_a_gates_thresholds_are_its_stages_and_a_walk_past_the_last_passed() -> None:
    block, arm = 2, ArmKey("c1")
    # At the bar on block 1 (0.5, passed at-or-above); its mean over two blocks, 0.35, short of it.
    walked = [measurement(i, 1.0, objective=o) for i, o in enumerate((0.5, 0.5, 0.2, 0.2))]
    for stages, cut_at in ((["average(objective) >= 0.5"], None), (["average(objective) >= 0.5"] * 2, 2)):
        for stage in (1, 2):
            taken = walked[: stage * block]
            at = stage_of(stages, len(taken), block)
            if stage > len(stages):
                assert at is None, f"{stages}: a walk past the last stage was read again"
                continue
            assert at is not None and at[0] == stage
            reading = compile_expression(at[1], source="a stage").read(sheet(taken))
            passed = stage_passed(reading)
            assert passed is (stage != cut_at), f"{stages}: stage {stage} read another bar or other cells"
            read = StageRead(arm=arm, stage=stage, text=at[1], over=None, cells=cells_of({arm: taken}), reading=reading)
            assert _replays(read, passed, taken), f"{stages}: stage {stage} does not replay"
            # A re-grade reaches the replay: the same cells, graded under the bar, replay as cut.
            regraded = [measurement(i, 1.0, objective=0.0) for i in range(len(taken))]
            assert _replays(read, False, regraded), "the replay read its recorded reading, not the rescored rows"
    ungraded = compile_expression("average(objective) >= 0.0", source="a stage").read(sheet([measurement(0, None)]))
    assert not stage_passed(ungraded), "a stage with no graded cell passed"
