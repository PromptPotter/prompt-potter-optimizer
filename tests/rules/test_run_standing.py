"""A line's standing (`promptpotter/domain/run_standing.py`): its paired-lift ladder `lift_levels`, which every
decider reads (each arm sits at its adopted's level plus the lift its round read it at, and a rung never read is
None), and `RunStanding.after`, the selection a run stands on."""

import math
from collections.abc import Mapping
from typing import Any

from factories import PARENT, arm_key, arm_state, measurements, parts_under, prompted, round_result, sheet

from promptpotter.application.scoring.paired import MemberRows
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import CellSetName, PairedReading, ReadingState, RoundArm, UnreadPair
from promptpotter.domain.round import Election, Round
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.run_standing import LineOutlay, RunStanding, lift_levels
from rules.scoring_values import _PAIRS

C0, C1, C2, C3, C4 = PARENT, arm_key("c1"), arm_key("c2"), arm_key("c3"), arm_key("c4")


def _over(a: ArmKey, hits_a: int, b: ArmKey, hits_b: int, under: str = "test") -> PairedReading:
    """*b* read over *a* on ten shared cells, graded by evaluator *under*: a lift of (hits_b - hits_a) / 10."""

    def member(key: ArmKey, hits: int) -> MemberRows:
        rows = sheet(measurements([1.0] * hits + [0.0] * (10 - hits), range(10)), under)
        return _PAIRS.member(key, rows, name=None, role=None, cut=False)

    return _PAIRS.read(
        member(a, hits_a),
        member(b, hits_b),
        cell_set=CellSetName.MEASURED_BY_BOTH,
        cells=None,
        measurands=[m.model_copy(update={"parts": parts_under("fitness", under)}) for m in _PAIRS.measurands],
    )


def _round(
    rnd: int,
    ending: RoundEnding,
    on: ArmKey,
    adopted: ArmKey,
    pairs: dict[ArmKey, PairedReading],
    refused: frozenset[ArmKey] = frozenset(),
) -> Round:
    """Round *rnd* ending *ending* on *on*, its arms read against *adopted* as *pairs* say, its election
    reading all but *refused*."""
    election = Election(
        leading=None if ending is RoundEnding.HELD else on,
        ending=ending,
        adopted=None if ending is RoundEnding.ADOPTED else RoundArm(round=max(rnd - 1, 0), arm=adopted),
        electable=[key for key in pairs if key not in refused],
        vs_reference=pairs,
        elects_on="fitness",
        crowned_at=None,
    )
    return round_result(rnd).model_copy(update={"election": election})


def _near(read: Mapping[Any, float | None], expected: Mapping[Any, float | None]) -> bool:
    """*read* holds *expected*'s keys alone, each value within float noise, a None as None."""
    return read.keys() == expected.keys() and all(
        a is b is None or (a is not None and b is not None and math.isclose(a, b, abs_tol=1e-9))
        for a, b in ((read[k], v) for k, v in expected.items())
    )


def test_a_root_line_climbs_from_its_origin_at_zero_by_each_rounds_paired_lift() -> None:
    adopted, crowned, held = RoundEnding.ADOPTED, RoundEnding.CROWNED, RoundEnding.HELD
    unread = UnreadPair(state=ReadingState.UNDER_TWO_CELLS)
    rows: tuple[tuple[list[Round], dict[Any, float], dict[int, float | None], str], ...] = (
        (
            [
                _round(0, adopted, C0, C0, {}),
                _round(1, crowned, C1, C0, {C1: _over(C0, 5, C1, 8), C2: _over(C0, 5, C2, 4)}),
                _round(2, crowned, C3, C1, {C3: _over(C1, 6, C3, 7)}),
            ],
            {C0: 0.0, C1: 0.3, C2: -0.1, C3: 0.4},
            {0: 0.0, 1: 0.3, 2: 0.4},
            "a root line climbs from its origin at zero by each round's paired lift",
        ),
        (
            [
                _round(0, adopted, C0, C0, {}),
                _round(1, crowned, C1, C0, {C1: _over(C0, 5, C1, 7)}),
                _round(2, held, C1, C1, {C2: _over(C1, 7, C2, 4)}),
            ],
            {C0: 0.0, C1: 0.2, C2: -0.1},
            {0: 0.0, 1: 0.2, 2: 0.2},
            "a held round picks its adopted's level, its lift zero; its losing arm sits off its adopted",
        ),
        (
            [_round(0, adopted, C0, C0, {}), _round(1, crowned, C1, C0, {C1: unread})],
            {C0: 0.0},
            {0: 0.0, 1: None},
            "a crown whose pair was never read is no rung, None never zero",
        ),
        (
            [
                _round(0, adopted, C0, C0, {}),
                _round(1, crowned, C1, C0, {C1: _over(C0, 5, C1, 6), C2: _over(C0, 0, C2, 10)}, frozenset({C2})),
            ],
            {C0: 0.0, C1: 0.1},
            {0: 0.0, 1: 0.1},
            "a collapsed or under-floor arm keeps its filed reading, yet climbs no ladder a decider reads",
        ),
        (
            [_round(0, adopted, C4, C4, {}), _round(1, crowned, C3, C4, {C3: _over(C4, 4, C3, 6)})],
            {C4: 0.0, C3: 0.2},
            {0: 0.0, 1: 0.2},
            "a root's adopted origin is its line's zero",
        ),
        (
            [
                _round(0, adopted, C0, C0, {}),
                _round(1, crowned, C1, C0, {C1: _over(C0, 5, C1, 8)}),
                _round(2, crowned, C3, C1, {C3: _over(C1, 3, C3, 4, under="s")}),
            ],
            {C1: 0.0, C3: 0.1},
            {0: None, 1: None, 2: 0.1},
            "a lift read under another formula sums onto no level: the ladder starts anew on its adopted",
        ),
    )
    for rounds, lifts, picks, why in rows:
        ladder = lift_levels(rounds)
        assert _near(ladder.fitness_lift, lifts) and _near(ladder.picks, picks), (why, ladder)


def test_a_run_stands_on_its_last_pick_through_the_rounds_that_hold_it() -> None:
    origin, first_pick, second_pick, third_pick = (
        prompted(instruction=text) for text in ("origin", "one", "three", "five")
    )
    named = {"C0": origin, "C1.1": first_pick, "C3.2": second_pick, "C5.1": third_pick}
    ids = {label: sp.id for label, sp in named.items()}

    def closed(rnd: int, on: OptSearchPoint, *arms: str, selected: str = "", crown: Any = None) -> Any:
        """A held round ends on its parent *on*, re-read as the reference arm; a crowned one on its *crown*."""
        proposed = [
            arm_state(
                label,
                position=ArmPosition(round=rnd, idx=idx, total=len(arms)),
                individual=named.get(label) or prompted(instruction=label),
            )
            for idx, label in enumerate(arms)
        ]
        return round_result(
            rnd,
            arms=[arm_state("parent", individual=on), *proposed],
            improved=bool(selected),
            selected=ids[selected] if selected else None,
            voted={"vs_reference": {ids[selected]: crown}, "electable": [ids[selected]]}
            if crown
            else {}
            if selected
            else {"adopted": on.id},
            cells={},
        )

    def stands(run: list[Any]) -> RunStanding:
        return RunStanding.after(run, outlay=LineOutlay(search_usd=None, worked_s=None))

    tied = _over(ArmKey(origin.id), 5, ArmKey(first_pick.id), 6)
    cleared = _over(ArmKey(first_pick.id), 0, ArmKey(second_pick.id), 10)
    run = [
        closed(0, origin, "C0", selected="C0"),
        closed(1, first_pick, "C1.1", "C1.2", selected="C1.1", crown=tied),
        closed(2, first_pick, "C2.1"),  # held: nobody promoted
        closed(3, second_pick, "C3.1", "C3.2", selected="C3.2", crown=cleared),
    ]
    at_c0 = stands(run[:1])
    assert at_c0.selection is not None
    assert at_c0.selection.label == "C0"
    held = stands(run[:3])
    assert held.selection is not None
    assert held.selection.label == "C1.1", "a held round keeps the selection before it"
    standing_now = stands(run)
    assert standing_now.selection is not None
    assert standing_now.selection.model_dump() == {"key": second_pick.id, "round": 3, "label": "C3.2"}
    assert (standing_now.rounds_closed, standing_now.improved, standing_now.advanced) == (3, 2, 1), (
        "promotions and separations are counted apart: a promotion is a point estimate"
    )
    assert (at_c0.candidates_tested, standing_now.candidates_tested) == (0, 5), (
        "the count is the arms rounds after the origin proposed, never the parent each re-read"
    )
    held_on = stands([*run, closed(4, second_pick, "C4.1")])
    assert held_on.selection == standing_now.selection
    stopped = UnreadPair(state=ReadingState.PASS_STOPPED)
    unread = stands([*run, closed(5, third_pick, "C5.1", selected="C5.1", crown=stopped)])
    assert unread.selection is not None
    assert unread.selection.label == "C5.1"
    assert (standing_now.rounds_without_advance, unread.rounds_without_advance) == (0, 0), (
        "round 3 advanced, and an unread pick is no stall"
    )
    assert held_on.rounds_without_advance == 1
