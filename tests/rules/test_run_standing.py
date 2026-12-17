"""A line's standing (`promptpotter/domain/run_standing.py`): its paired-lift ladder `lift_levels`, which every
decider reads (each arm sits at its adopted's level plus the lift its round read it at, and a rung never read is
None), and `RunStanding.after`, the selection a run stands on read against the origin it was promoted from."""

import math
from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

import pytest
from factories import PARENT, arm_key, arm_state, measurements, prompted, round_result, sheet

from promptpotter.application.scoring.paired import MemberRows
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.bench import COST_ABSENCE_WORDS, CostAbsence
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import ArmKey, CellSetName, PairedReading, ReadingState, RoundArm, UnreadPair
from promptpotter.domain.round import Election, Round
from promptpotter.domain.round_ending import RoundAdvance, RoundEnding
from promptpotter.domain.run_standing import LineOutlay, RunStanding, lift_levels
from rules.scoring_values import _C0_PANEL, _CLEAN_PANEL, _PAIRS, _TIED_PANEL, LineRead, _line_read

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
    election = Election.closed(
        leading=None if ending is RoundEnding.HELD else on,
        ending=ending,
        adopted=None if ending is RoundEnding.ADOPTED else RoundArm(round=max(rnd - 1, 0), arm=adopted),
        electable=[key for key in pairs if key not in refused],
        vs_reference=pairs,
        elects_on="fitness",
        crowned_on=None,
        not_separated="counts",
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
    parent: dict[str, float] = {C0: 0.0, C1: 0.3}
    rows: tuple[tuple[list[Round], dict[str, float] | None, dict[Any, float], dict[int, float | None], str], ...] = (
        (
            [
                _round(0, adopted, C0, C0, {}),
                _round(1, crowned, C1, C0, {C1: _over(C0, 5, C1, 8), C2: _over(C0, 5, C2, 4)}),
                _round(2, crowned, C3, C1, {C3: _over(C1, 6, C3, 7)}),
            ],
            None,
            {C0: 0.0, C1: 0.3, C2: -0.1, C3: 0.4},
            {0: 0.0, 1: 0.3, 2: 0.4},
            "a root line climbs from its origin at zero by each round's paired lift",
        ),
        (
            [_round(0, adopted, C1, C1, {}), _round(1, crowned, C3, C1, {C3: _over(C1, 6, C3, 4)})],
            parent,
            {C0: 0.0, C1: 0.3, C3: 0.1},
            {0: 0.3, 1: 0.1},
            "a fork climbs on its parent's ladder, and its adopting round resets nothing",
        ),
        (
            [
                _round(0, adopted, C0, C0, {}),
                _round(1, crowned, C1, C0, {C1: _over(C0, 5, C1, 7)}),
                _round(2, held, C1, C1, {C2: _over(C1, 7, C2, 4)}),
            ],
            None,
            {C0: 0.0, C1: 0.2, C2: -0.1},
            {0: 0.0, 1: 0.2, 2: 0.2},
            "a held round picks its adopted's level, its lift zero; its losing arm sits off its adopted",
        ),
        (
            [_round(1, crowned, C3, C4, {C3: _over(C4, 5, C3, 9)})],
            {C0: 0.0},
            {C0: 0.0},
            {1: None},
            "a fork whose adopted is off its parent's ladder: its crown stands on no read rung, None never zero",
        ),
        (
            [_round(0, adopted, C0, C0, {}), _round(1, crowned, C1, C0, {C1: unread})],
            None,
            {C0: 0.0},
            {0: 0.0, 1: None},
            "a crown whose pair was never read is no rung, None never zero",
        ),
        (
            [
                _round(0, adopted, C0, C0, {}),
                _round(1, crowned, C1, C0, {C1: _over(C0, 5, C1, 6), C2: _over(C0, 0, C2, 10)}, frozenset({C2})),
            ],
            None,
            {C0: 0.0, C1: 0.1},
            {0: 0.0, 1: 0.1},
            "a collapsed or under-floor arm keeps its filed reading, yet climbs no ladder a decider reads",
        ),
        # An operator-steered fork's edited origin is on no parent rung: its line starts there at 0.
        (
            [_round(0, adopted, C4, C4, {}), _round(1, crowned, C3, C4, {C3: _over(C4, 4, C3, 6)})],
            parent,
            {C0: 0.0, C1: 0.3, C4: 0.0, C3: 0.2},
            {0: 0.0, 1: 0.2},
            "an adopted origin off the ladder it climbs on is its line's zero",
        ),
        (
            [_round(0, adopted, C1, C1, {}), _round(1, crowned, C3, C1, {C3: _over(C1, 4, C3, 6)})],
            parent,
            {C0: 0.0, C1: 0.3, C3: 0.5},
            {0: 0.3, 1: 0.5},
            "an adopted origin on its parent's ladder starts at its rung",
        ),
        (
            [_round(0, adopted, C4, C4, {}), _round(1, crowned, C3, C4, {C3: _over(C4, 4, C3, 6)})],
            None,
            {C4: 0.0, C3: 0.2},
            {0: 0.0, 1: 0.2},
            "a root's adopted origin is its line's zero",
        ),
    )
    for rounds, on, lifts, picks, why in rows:
        before = dict(on or {})
        ladder = lift_levels(rounds, on=on)
        assert _near(ladder.fitness_lift, lifts) and _near(ladder.picks, picks), (why, ladder)
        assert (on or {}) == before, f"{why}: the parent's ladder was written through"


class _StandingRun(NamedTuple):
    run: list[Round]
    closed: Callable[..., Round]
    stands: Callable[[list[Any]], RunStanding]
    first_line: LineRead
    newest: LineRead
    reread: LineRead
    second_pick: OptSearchPoint
    third_pick: OptSearchPoint


def _standing_run() -> _StandingRun:
    """A line promoted twice off C0 and held once between, and the standing read after any prefix."""
    origin, first_pick, second_pick, third_pick = (
        prompted(instruction=text) for text in ("origin", "one", "three", "five")
    )
    named = {"C0": origin, "C1.1": first_pick, "C3.2": second_pick, "C5.1": third_pick}
    ids = {label: sp.id for label, sp in named.items()}

    def closed(
        rnd: int,
        on: OptSearchPoint,
        *arms: str,
        selected: str = "",
        line: OverlapReading | None = None,
        crown: Any = None,
    ) -> Any:
        """A held round ends on its parent *on*, re-read as the reference arm; a crowned one on its *crown*."""
        proposed = [
            arm_state(
                label,
                position=ArmPosition(round=rnd, idx=idx, total=len(arms)),
                individual=named.get(label) or prompted(instruction=label),
            )
            for idx, label in enumerate(arms)
        ]
        rr = round_result(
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
        return rr if line is None else rr.model_copy(update={"origin_panel": line})

    def stands(run: list[Any]) -> RunStanding:
        return RunStanding.after(run, outlay=LineOutlay(search_usd=None, worked_s=None))

    # C0 is re-read between the lines: the panel cell it took in round 1 it misses by round 3.
    first_line = _line_read(True, ("C1.1", _TIED_PANEL), c0=_C0_PANEL, ids=ids)
    newest = _line_read(True, ("C1.1", _TIED_PANEL), ("C3.2", _CLEAN_PANEL), c0=[0.0] * 9, ids=ids)
    reread = _line_read(False, ("C3.2", _CLEAN_PANEL), c0=_C0_PANEL, ids=ids)

    def crowned(rnd: int, on: OptSearchPoint, *arms: str, read: LineRead) -> Any:
        pick = read.election.leading
        assert pick is not None
        label = next(label for label, sp_id in ids.items() if sp_id == pick)
        return closed(rnd, on, *arms, selected=label, line=read.panel, crown=read.election.vs_reference[pick])

    run = [
        closed(0, origin, "C0", selected="C0"),
        crowned(1, first_pick, "C1.1", "C1.2", read=first_line),
        closed(2, first_pick, "C2.1"),  # held: nobody promoted, no line re-read
        crowned(3, second_pick, "C3.1", "C3.2", read=newest),
    ]
    return _StandingRun(run, closed, stands, first_line, newest, reread, second_pick, third_pick)


def test_a_run_stands_on_its_selection_read_against_the_origin_it_was_promoted_from() -> None:
    run, closed, stands, first_line, newest, reread, second_pick, third_pick = _standing_run()
    assert (first_line.election.advance, newest.election.advance) == (RoundAdvance.NOT_SEPARATED, RoundAdvance.ADVANCED)
    at_c0 = stands(run[:1])
    assert at_c0.selection is not None
    assert at_c0.selection.label == "C0"
    assert at_c0.vs_origin == UnreadPair(state=ReadingState.SAME_INDIVIDUAL)
    held = stands(run[:3])
    assert held.selection is not None
    assert held.selection.label == "C1.1", "a held round keeps the selection before it"
    assert held.vs_origin == first_line.panel.lead
    standing_now = stands(run)
    assert standing_now.selection is not None
    assert standing_now.selection.model_dump() == {"key": second_pick.id, "round": 3, "label": "C3.2"}
    assert (standing_now.rounds_closed, standing_now.improved, standing_now.advanced) == (3, 2, 1), (
        "promotions and separations are counted apart: a promotion is a point estimate"
    )
    assert (at_c0.candidates_tested, standing_now.candidates_tested) == (0, 5), (
        "the climb's per-candidate divisor counts the arms rounds after the origin proposed, "
        "never the parent each re-read"
    )
    vs_c0 = standing_now.vs_origin
    assert vs_c0.state is ReadingState.READ
    assert (vs_c0.coverage.scored, vs_c0.headline.rate_a, vs_c0.headline.rate_b) == (9, 0.0, 1.0), (
        "C0 on the reading its selection sat beside: rates differenced must have sat one exam"
    )
    held_on = stands([*run, closed(4, second_pick, "C4.1", line=reread.panel)])
    assert held_on.selection == standing_now.selection
    assert held_on.vs_origin.state is ReadingState.READ
    assert held_on.vs_origin.headline.rate_a == pytest.approx(1 / 9), (
        "a later round that holds re-reads the line, and the standing follows the NEWEST reading"
    )
    stopped = UnreadPair(state=ReadingState.PASS_STOPPED)
    unread = stands(
        [
            *run,
            closed(5, third_pick, "C5.1", selected="C5.1", line=OverlapReading.unpaired(stopped.state), crown=stopped),
        ]
    )
    assert unread.selection is not None
    assert unread.selection.label == "C5.1"
    assert unread.vs_origin.state is ReadingState.PASS_STOPPED, (
        "a pick nobody has read against C0 yet says so — never the pick before it under its name"
    )
    assert (standing_now.rounds_without_advance, unread.rounds_without_advance) == (0, 0), (
        "round 3 advanced, and an unread pick is no stall"
    )
    assert held_on.rounds_without_advance == 1
    # The climb prices the pick's +88.9-point level on the paired-lift ladder by what the line paid; an absent denominator says why, never an instant climb.
    assert at_c0.climb is None and held.climb is not None and standing_now.climb is not None
    for usd, worked, key, value, why in (
        (None, None, "lift_per_usd", None, COST_ABSENCE_WORDS[CostAbsence.SEARCH_PARTS_UNPRICED]),
        (0.0, 50.0, "lift_per_usd", None, COST_ABSENCE_WORDS[CostAbsence.ZERO_SPEND]),
        (None, None, "time_per_lift", None, "no launch's clock parsed"),
        (2.0, 50.0, "lift_per_usd", "+44.4\xa0pts", None),
        (2.0, 50.0, "lift_per_candidate", "+17.8\xa0pts", None),
        (2.0, 50.0, "time_per_lift", "0.6s", None),
    ):
        climb = RunStanding.after(run, outlay=LineOutlay(search_usd=usd, worked_s=worked)).climb
        assert climb is not None
        (rate,) = (rate for rate in climb.rates if rate.key == key)
        assert (rate.value, rate.sub if why else None) == (value, why), f"{key} at ${usd} over {worked}s"
