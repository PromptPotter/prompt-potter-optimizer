"""Electing a round winner: the crown and its bar (`application/optimizers/potter/election.py::RoundWinner`,
`knobs.py::ElectionKnobs`), and a peer's crown (`application/optimizer_contract.py::RankedWinner`)."""

from collections.abc import Mapping
from typing import cast

from factories import PARENT, arm_key, arm_state, fact_root, measurements, round_result, sheet

from promptpotter.application.optimizer_contract import RankedCells, RankedWinner
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.optimizers.potter.election import RoundWinner
from promptpotter.application.optimizers.potter.escalation import stand_decline
from promptpotter.application.optimizers.potter.knobs import ElectionKnobs
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.paired import MemberRows
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.fork import Declined, ForkDecline
from promptpotter.domain.paired_reading import CellSetName, PairedReading, ReadPair, RoundArm
from promptpotter.domain.round import InRunCells
from promptpotter.domain.round_ending import Chosen, Decided, RoundEnding, RunGoal, Taken
from promptpotter.domain.run_standing import declared_selection, line_reference
from promptpotter.domain.scoring import CellSheet
from rules.scoring_values import _PAIRS

_GOAL = RunGoal(right=1, then="price")


def election_knobs() -> ElectionKnobs:
    return cast(
        "ElectionKnobs", select_optimizer(bench_choice(fact_root(), "potter"), fact_root()).knobs("paired_election")
    )


def _winner(arms: list[ArmKey], adopted: ArmKey) -> RoundWinner:
    return RoundWinner(
        arms=arms, coverage_floor=6, crown=election_knobs().crown, admission=0.85, elects_on="fitness", goal=_GOAL, taken={},next_parent="crowned", adopted=adopted, pairs=_PAIRS
    )  # fmt: skip


def _decide(vote: RoundWinner, rows: Mapping[ArmKey, CellSheet], adopted: CellSheet) -> tuple[Decided, Chosen]:
    def member(key: ArmKey, held: CellSheet) -> MemberRows:
        return vote.pairs.member(key, held, name=None, role=None, cut=False)

    against = member(vote.adopted, adopted)
    subjects = vote.subjects({key: vote.pairs.over_reference(against, member(key, rows[key])) for key in vote.arms})

    def read(text: str) -> dict[ArmKey, float | None]:
        read_field = compile_expression(text, source="crown").read_field
        readings = read_field({key: rows[key] for key in subjects}, {"adopted": adopted}, admission=vote.admission)
        return {key: reading.value for key, reading in readings.items()}

    states = {key: arm_state(cut="eliminated" if key == "cut" else None) for key in subjects}
    return vote.decide(subjects, read, states)


def test_a_re_election_onto_an_arm_under_the_arm_stood_on_is_declined_with_its_reading() -> None:
    # A live run: L3 stood a fork on an arm 5 points under the pick on the 20 cells both held.
    c1 = arm_key("c1")

    def read(wins: int, on: range) -> PairedReading:
        return _PAIRS.read(
            _PAIRS.member(
                PARENT, sheet(measurements([1.0] * 14 + [0.0] * 6, range(20))), name=None, role=None, cut=False
            ),
            _PAIRS.member(
                c1, sheet(measurements([1.0] * wins + [0.0] * (20 - wins), on)), name=None, role=None, cut=False
            ),
            cell_set=CellSetName.MEASURED_BY_BOTH,
            cells=None,
            measurands=_PAIRS.measurands[:1],
        )

    under, level, apart = read(13, range(20)), read(14, range(20)), read(14, range(20, 40))
    assert isinstance(under, ReadPair) and isinstance(level, ReadPair), "guard: both read"
    walked = arm_state("c1", position=ArmPosition(round=1, idx=0, total=1))
    cut = arm_state("c1", position=ArmPosition(round=1, idx=0, total=1), cut="eliminated")
    goal, half = RunGoal(right=1, then="price", more_right=6), Taken(arm=1, in_hand=2)
    for arm, reading, took, declined in (
        (walked, under, None, Declined(ForkDecline.BELOW, under.decided_text)),
        (walked, under, half, None),
        (walked, level, None, None),
        (walked, apart, half, Declined(ForkDecline.UNPAIRED, apart.state.value)),
        (cut, level, half, Declined(ForkDecline.CUT)),
    ):
        assert stand_decline(c1, arm, reading, goal, took) == declined, (arm, reading.state, took, declined)


def test_a_point_reading_crowns_the_green_bar_its_interval_spans() -> None:
    # Campaign justlogic.d234__0dcfd7, round 1, C1.3: panel 18 vs 16 of 34 (3 gained, 1 lost),
    # its draw tied, θ level (lift -0.001). Arm b gains 2, loses 1, on a θ lift of +0.5.
    a, b, parent = ArmKey("C1.3"), ArmKey("b"), ArmKey("parent")
    draw = [float(i % 2) for i in range(34)]
    held = [1.0] * 16 + [0.0] * 18
    rows = {
        parent: sheet(measurements(held + draw)),
        a: sheet(measurements([*held[:15], 0.0, 1.0, 1.0, 1.0, *held[19:], *draw])),
        b: sheet(measurements([*held[:15], 0.0, 1.0, 1.0, *held[18:], *draw])),
    }
    flipped = {**rows, a: rows[parent], parent: rows[a]}
    # (case, the arms elected among, their rows, the arm crowned)
    table: list[tuple[str, list[ArmKey], Mapping[ArmKey, CellSheet], ArmKey | None]] = [
        ("a net panel gain over both arms", [a, b], rows, a),
        ("a net panel gain alone", [a], rows, a),
        ("a gain its race cut, over a whole draw's", [ArmKey("cut"), b], {**rows, ArmKey("cut"): rows[a]}, b),
        ("a net panel loss", [a], flipped, None),
    ]
    for case, arms, on, crowned in table:
        ending, won = _decide(_winner(arms, parent), on, on[parent])
        assert (won.leading if ending is RoundEnding.CROWNED else None) == crowned, case

    # A round crowning none hands on its leader and keeps its crown.
    c0, c1, origin = arm_key("c0"), arm_key("c1"), ArmKey("origin")
    crowned_rr, held_rr = round_result(1), round_result(2, improved=False)
    stepped = round_result(2, improved=False, voted={"moved_to": c1})
    assert line_reference([crowned_rr, held_rr], origin=origin) == RoundArm(round=1, arm=c0), "a held round moved"
    assert line_reference([crowned_rr, stepped], origin=origin) == RoundArm(round=2, arm=c1), "a leader not stood on"
    assert declared_selection([crowned_rr, stepped]) is crowned_rr, "an uncrowned leader became the pick"
    # A survey round's starts and reference are its arms, its matrix their cells, a decision reads off them.
    starts = {arm_key(f"c{i}"): sheet(measurements([1.0, 0.0, float(i % 2)])) for i in range(3)}
    starts[PARENT] = sheet(measurements([0.0] * 3))
    survey = round_result(1, candidates_scored=3, improved=False, cells=starts)
    assert {key: survey.rows(key) for key in survey.arms} == starts, "a survey arm's rows are not its cells"
    assert survey.results == starts[PARENT], "a held survey headlines its reference's cells"
    assert [c.key for c in InRunCells([survey]).sheet(c1)] == [c.key for c in starts[c1]], "a start read off others"


def test_a_ranking_crowns_its_best_arm_only_strictly_above_the_incumbent() -> None:
    """`application/optimizer_contract.py::RankedWinner.decide`, the crown of capo, capo-pobb, gepa and levi."""
    inc, a, b = ArmKey("incumbent"), ArmKey("a"), ArmKey("b")
    whole, short = [1.0, 1.0, 0.0, 0.0], [1.0, 1.0]
    # (case, whether the incumbent stands, each one's fitness by cell, the arm that leads, the arm crowned)
    table: list[tuple[str, bool, dict[ArmKey, list[float]], ArmKey | None, ArmKey | None]] = [
        ("the first walked holds a tie at the top", True, {inc: [0.0] * 4, a: whole, b: whole}, a, a),
        ("a tie with the incumbent never wins where nothing is priced", True, {inc: whole, a: whole}, a, None),
        ("an incumbent no cell reads holds", True, {inc: [], a: whole}, a, None),
        ("an incumbent replaced bars no one", False, {inc: [1.0] * 4, a: whole}, a, a),
        ("an arm short of a ranked cell is unread", True, {inc: [0.0] * 4, a: short, b: whole}, b, b),
        ("a round none is read in", True, {inc: whole, a: short}, None, None),
    ]
    for case, stands, fitness, leading, crowned in table:
        sheets = {key: sheet(measurements(read)) for key, read in fitness.items()}
        arms = [key for key in fitness if key != inc]
        inputs = RankedWinner(
            arms=arms, incumbent=inc if stands else None, elects_on="fitness", goal=_GOAL, taken={}, whole_line=False
        )
        cells = RankedCells(keys=[cell.key for cell in sheet(measurements(whole))])
        won = inputs.decide(sheets, cells)
        assert (won.leading, won.leading if won.crowned else None) == (leading, crowned), case
