"""A line's paired-lift ladder (`promptpotter/domain/run_standing.py::lift_levels`), which every decider reads:
each arm sits at its adopted's level plus the lift its round read it at, and a rung never read is None."""

import math
from collections.abc import Mapping
from typing import Any

from factories import PARENT, arm_key, measurements, round_result, sheet

from promptpotter.application.scoring.paired import MemberRows
from promptpotter.domain.origin_panel import RoundEnding, round_advance
from promptpotter.domain.paired_reading import ArmKey, CellSetName, PairedReading, ReadingState, RoundArm, UnreadPair
from promptpotter.domain.round import Election, Round, crown_of
from promptpotter.domain.run_standing import lift_levels
from rules.scoring_values import _PAIRS

C0, C1, C2, C3, C4 = PARENT, arm_key("c1"), arm_key("c2"), arm_key("c3"), arm_key("c4")


def _over(a: ArmKey, hits_a: int, b: ArmKey, hits_b: int) -> PairedReading:
    """*b* read over *a* on ten shared cells: a lift of (hits_b - hits_a) / 10."""

    def member(key: ArmKey, hits: int) -> MemberRows:
        rows = sheet(measurements([1.0] * hits + [0.0] * (10 - hits), range(10)))
        return _PAIRS.member(key, rows, name=None, role=None, cut=False)

    return _PAIRS.read(
        member(a, hits_a),
        member(b, hits_b),
        cell_set=CellSetName.MEASURED_BY_BOTH,
        cells=None,
        measurands=_PAIRS.measurands,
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
        stall=round_advance(ending, crown_of(None if ending is RoundEnding.HELD else on, pairs)).stall("counts"),
    )
    return round_result(rnd).model_copy(update={"election": election})


def _near(read: Mapping[Any, float | None], expected: Mapping[Any, float | None]) -> bool:
    """*read* holds *expected*'s keys alone, each value within float noise, a None as None."""
    return read.keys() == expected.keys() and all(
        a is b is None or (a is not None and b is not None and math.isclose(a, b, abs_tol=1e-9))
        for a, b in ((read[k], v) for k, v in expected.items())
    )


def test_a_root_line_climbs_from_its_origin_at_zero_by_each_rounds_paired_lift() -> None:
    rounds = [
        _round(0, RoundEnding.ADOPTED, C0, C0, {}),
        _round(1, RoundEnding.CROWNED, C1, C0, {C1: _over(C0, 5, C1, 8), C2: _over(C0, 5, C2, 4)}),
        _round(2, RoundEnding.CROWNED, C3, C1, {C3: _over(C1, 6, C3, 7)}),
    ]
    ladder = lift_levels(rounds)
    assert _near(ladder.levels, {C0: 0.0, C1: 0.3, C2: -0.1, C3: 0.4}), ladder.levels
    assert _near(ladder.picks, {0: 0.0, 1: 0.3, 2: 0.4}), ladder.picks


def test_a_fork_climbs_on_its_parents_ladder_and_its_adopting_round_resets_nothing() -> None:
    parent: dict[str, float] = {C0: 0.0, C1: 0.3}
    rounds = [
        _round(0, RoundEnding.ADOPTED, C1, C1, {}),
        _round(1, RoundEnding.CROWNED, C3, C1, {C3: _over(C1, 6, C3, 4)}),
    ]
    ladder = lift_levels(rounds, on=parent)
    assert _near(ladder.levels, {C0: 0.0, C1: 0.3, C3: 0.1}), ladder.levels
    assert _near(ladder.picks, {0: 0.3, 1: 0.1}), ladder.picks
    assert parent == {C0: 0.0, C1: 0.3}, "the parent's ladder was written through"


def test_a_held_round_picks_its_adopteds_level_its_lift_zero() -> None:
    rounds = [
        _round(0, RoundEnding.ADOPTED, C0, C0, {}),
        _round(1, RoundEnding.CROWNED, C1, C0, {C1: _over(C0, 5, C1, 7)}),
        _round(2, RoundEnding.HELD, C1, C1, {C2: _over(C1, 7, C2, 4)}),
    ]
    ladder = lift_levels(rounds)
    assert _near(ladder.picks, {0: 0.0, 1: 0.2, 2: 0.2}), ladder.picks
    assert _near(ladder.levels, {C0: 0.0, C1: 0.2, C2: -0.1}), "a held round's losing arm sits off its adopted"


def test_an_unread_rung_is_none_never_zero() -> None:
    unread = UnreadPair(state=ReadingState.UNDER_TWO_CELLS)
    cases: tuple[tuple[list[Round], dict[str, float] | None, ArmKey], ...] = (
        # A fork whose adopted is off its parent's ladder: its crown stands on no read rung.
        ([_round(1, RoundEnding.CROWNED, C3, C4, {C3: _over(C4, 5, C3, 9)})], {C0: 0.0}, C3),
        # A crown whose pair was never read.
        ([_round(0, RoundEnding.ADOPTED, C0, C0, {}), _round(1, RoundEnding.CROWNED, C1, C0, {C1: unread})], None, C1),
    )
    for rounds, on, rung in cases:
        ladder = lift_levels(rounds, on=on)
        assert rung not in ladder.levels and ladder.picks[rounds[-1].round] is None, ladder


def test_a_pairing_the_election_did_not_read_is_no_rung() -> None:
    """A collapsed or under-floor arm keeps its filed reading, yet climbs no ladder a decider reads."""
    rounds = [
        _round(0, RoundEnding.ADOPTED, C0, C0, {}),
        _round(1, RoundEnding.CROWNED, C1, C0, {C1: _over(C0, 5, C1, 6), C2: _over(C0, 0, C2, 10)}, frozenset({C2})),
    ]
    ladder = lift_levels(rounds)
    assert _near(ladder.levels, {C0: 0.0, C1: 0.1}), ladder.levels


def test_an_adopted_origin_off_the_ladder_it_climbs_on_is_its_lines_zero() -> None:
    """An operator-steered fork's edited origin is on no parent rung: its line starts there at 0."""
    parent: dict[str, float] = {C0: 0.0, C1: 0.3}
    for on, origin, start in ((parent, C4, 0.0), (parent, C1, 0.3), (None, C4, 0.0)):
        rounds = [
            _round(0, RoundEnding.ADOPTED, origin, origin, {}),
            _round(1, RoundEnding.CROWNED, C3, origin, {C3: _over(origin, 4, C3, 6)}),
        ]
        ladder = lift_levels(rounds, on=on)
        assert _near(ladder.picks, {0: start, 1: start + 0.2}), (origin, ladder.picks)
