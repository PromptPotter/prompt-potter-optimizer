"""`domain/dashboard_rows.py::ArmSends`: each arm's launch lines no scored row answered replayed, every launch's;
`round_spend_lines`: a closed round's bill as the terminal prints it."""

from factories import arm_state, score_summary

from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.dashboard_rows import (
    ARM_BILL_UNKNOWN,
    ArmSends,
    DashboardCandidate,
    LaunchedCell,
    RoundRemainder,
    round_spend_lines,
)
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.round import Round
from promptpotter.domain.spend_rollup import BilledSpend
from promptpotter.shared.measurement_context import MeasurementRole

_ARM = ArmKey("a")
_OWN: LaunchedCell = (1, _ARM, MeasurementRole.PANEL, 3)
_VERIFY: LaunchedCell = (4, _ARM, MeasurementRole.VERIFY, 3)
# (a cell's launch line, its scored row and whether it read cached, or the next launch's wiring)
type _Line = tuple[str, LaunchedCell | None, bool]


def _started(cell: LaunchedCell = _OWN) -> _Line:
    return ("started", cell, False)


def _scored(cached: bool, cell: LaunchedCell = _OWN) -> _Line:
    return ("scored", cell, cached)


_WIRED: _Line = ("wired", None, False)


def test_an_arms_launch_line_counts_until_a_replayed_row_of_its_cell_answers_it_in_its_own_launch() -> None:
    # A line no replayed row answered may have sent: read as nothing sent, it serves a false $0.
    table: list[tuple[str, list[_Line], int]] = [
        ("a banked cell replayed (a second campaign, an L4 outer)", [_started(), _scored(True)], 0),
        ("a fresh cell", [_started(), _scored(False)], 1),
        ("taken fresh, re-read by the resume", [_started(), _scored(False), _WIRED, _started(), _scored(True)], 1),
        ("sent ahead and banked, replayed by the resume", [_started(), _WIRED, _started(), _scored(True)], 1),
        ("a call out at the stop", [_started(), _WIRED], 1),
        ("a replayed row after the next launch wired", [_started(), _WIRED, _scored(True)], 1),
        ("launched again before its answer", [_started(), _started(), _scored(True)], 1),
        ("a verify pass in flight, any round", [_started(_VERIFY)], 1),
        ("a verify pass that filed its fresh cell", [_started(_VERIFY), _scored(False, _VERIFY)], 1),
        ("a pass that launched nothing (refused)", [], 0),
        ("an overlap pass is no send of the arm's", [_started((1, _ARM, MeasurementRole.OVERLAP, 3))], 0),
        ("another round's line", [_started((2, _ARM, MeasurementRole.PANEL, 3))], 0),
    ]
    for case, lines, expected in table:
        sends = ArmSends()
        for kind, cell, cached in lines:
            if cell is None:
                sends.wired()
            elif kind == "started":
                sends.started(cell)
            else:
                sends.scored(cell, cached=cached)
        assert sends.unreplayed(1, _ARM) == expected, case


def test_a_closed_arm_served_no_bill_prints_unknown_whether_or_not_its_round_filed_a_call() -> None:
    # An arm left out, or printed as "no call filed", reads in the terminal as one that sent nothing: a false $0.
    fold = score_summary(total=2).model_copy(update={"cached": 2})
    state = arm_state("a", position=ArmPosition(round=1, idx=0, total=2), total=2)
    read = Round.read_arm(1, ArmKey(state.individual.id), state, fold=fold, caught=0, election=None)
    empty, null = (DashboardCandidate(reading=read.launches(n).served(None, None)) for n in (0, 1))
    assert empty.reading.spend is not None and null.reading.spend is None, "guard: one empty bill, one null"
    table: list[tuple[str, RoundRemainder | None]] = [
        ("no call filed in its round", None),
        ("a remainder beside its arms", RoundRemainder(spend=BilledSpend.empty(), unknown=None)),
    ]
    for case, remainder in table:
        _, *arms = round_spend_lines(1, remainder, [empty, null])
        assert [line.endswith(ARM_BILL_UNKNOWN) for line in arms] == [False, True], f"{case}: {arms}"
