"""`domain/arm_reading.py::sent_nothing`: whether an arm sent nothing, off the launch lines
`domain/dashboard_rows.py::ArmSends` counts unanswered replayed, and the bill it serves on that (`DashboardCandidate.bill`)."""

from factories import LABEL_PARTS, arm_fold_of, arm_state

from promptpotter.domain.arm_reading import ArmSamples, sent_nothing
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.bench import BenchReading, OwnLevel
from promptpotter.domain.dashboard_rows import ArmSends, Check, DashboardCandidate, LaunchedCell
from promptpotter.domain.paired_reading import ArmKey, ArmName, ReadingState, UnreadPair
from promptpotter.domain.round import Round
from promptpotter.domain.spend import Bills, LineKey, Spend
from promptpotter.domain.verification import VerifyReading
from promptpotter.shared.measurement_context import MeasurementRole

_ARM = ArmKey("a")
_OWN: LaunchedCell = (1, _ARM, MeasurementRole.PANEL, 3)
_VERIFY: LaunchedCell = (4, _ARM, MeasurementRole.VERIFY, 3)
# A launch line as the dashboard's fold reads it: its cell launched, its row scored (read cached or not), or the
# next launch wired.
type _Line = tuple[str, LaunchedCell | None, bool]
_WIRED: _Line = ("wired", None, False)


def _started(cell: LaunchedCell = _OWN) -> _Line:
    return ("started", cell, False)


def _scored(cached: bool, cell: LaunchedCell = _OWN) -> _Line:
    return ("scored", cell, cached)


def _unreplayed(lines: list[_Line]) -> int:
    """The arm's round-1 launch lines no scored row answered replayed."""
    sends = ArmSends()
    for kind, cell, cached in lines:
        if cell is None:
            sends.wired()
        elif kind == "started":
            sends.started(cell)
        else:
            sends.scored(cell, cached=cached)
    return sends.unreplayed(1, _ARM)


def test_an_arm_sent_nothing_only_on_its_whole_known_walk_every_cell_replayed_and_no_pass_graded_on_it() -> None:
    # A $0 where a send may have filed nothing is a false zero; each row turns red with the clause it names dropped.
    name = ArmName(key=_ARM, round=1, label="C1")
    level = OwnLevel(graded_parts=LABEL_PARTS, fitness=None, composite=None, n=0)
    verify = VerifyReading(
        label="v", evaluator_id="s", strategy="random", fresh=level, recorded=level, fitness_difference=None,
        vs_origin=UnreadPair(state=ReadingState.NOT_HELD), held=None,
    )  # fmt: skip
    bench = BenchReading(**dict(level), arm=name, reelection=None, sp_hash="a")

    def walk(scored: int | None, cached: int | None, own: int | None, expected: int | None = 2) -> ArmSamples:
        caught = None if scored is None or own is None else scored - own
        return ArmSamples(scored=scored, expected=expected, cached=cached, cached_share=None, own=own, caught=caught)

    whole, replayed = walk(2, 2, 2), [_started(), _scored(True)]
    # (case: the clause it guards, samples, its launch lines, graded by a pass, sent nothing)
    table: list[tuple[str, ArmSamples, list[_Line], bool, bool]] = [
        ("whole, every cell replayed (a second campaign, an L4 outer)", whole, replayed, False, True),
        ("never measured: own known", walk(None, None, None), replayed, False, False),
        ("walk length unknown: expected known", walk(2, 2, 2, expected=None), replayed, False, False),
        ("a stop ended it short: own >= expected", walk(1, 1, 1), replayed, False, False),
        ("asked none, holds none: a cell held", walk(0, 0, 0, expected=0), replayed, False, False),
        ("one fresh cell: cached == scored", walk(2, 1, 2), replayed, False, False),
        ("a fresh caught-up cell: cached == scored", walk(3, 2, 2), replayed, False, False),
        ("a pass graded it: not graded", whole, replayed, True, False),
        # A launch line no replayed row of its cell answered in its own launch may have sent.
        ("a fresh cell", whole, [_started(), _scored(False)], False, False),
        ("taken fresh, re-read by the resume", whole, [_started(), _scored(False), _WIRED, *replayed], False, False),
        ("sent ahead and banked, replayed by the resume", whole, [_started(), _WIRED, *replayed], False, False),
        ("a call out at the stop", whole, [_started(), _WIRED], False, False),
        ("a replayed row after the next launch wired", whole, [_started(), _WIRED, _scored(True)], False, False),
        ("launched again before its answer", whole, [_started(), *replayed], False, False),
        ("a verify pass in flight, any round", whole, [_started(_VERIFY)], False, False),
        ("a verify pass that filed its fresh cell", whole, [_started(_VERIFY), _scored(False, _VERIFY)], False, False),
        ("a pass that launched nothing (refused)", whole, [], False, True),
        ("an overlap pass, billed to the arm", whole, [_started((1, _ARM, MeasurementRole.OVERLAP, 3))], False, False),
        ("another round's line", whole, [_started((2, _ARM, MeasurementRole.PANEL, 3))], False, True),
    ]  # fmt: skip
    for case, samples, lines, graded, expected in table:
        assert sent_nothing(samples, _unreplayed(lines), graded=graded) == expected, case

    fold = arm_fold_of(total=2).model_copy(update={"cached": 2})
    state = arm_state("a", position=ArmPosition(round=1, idx=0, total=2), total=2)
    key = ArmKey(state.individual.id)
    read = Round.read_arm(1, key, {key: state}, fold=fold, caught=0, election=None)
    unread = Bills(tokens=10, unread_parts=1, unread_tokens=10, unbounded=1)
    own_unread = Spend({LineKey("optimizer", False, False, "n", MeasurementRole.PANEL, key): unread})
    replayed_whole = DashboardCandidate(reading=read, unreplayed=0, samples=None, open_cells=[])
    assert replayed_whole.bill(None, []) is not None, "bill: a whole replayed walk bills the empty bill"
    for kind, reading in ((MeasurementRole.VERIFY, verify), (MeasurementRole.BENCH, bench)):
        check = Check(
            kind=kind, arm=read.arm, state="done", rows=1, scored=1, level=None, failed_as=None, reading=reading, read_round=1
        )  # fmt: skip
        assert replayed_whole.bill(None, [check]) is None, f"bill: a graded {kind} pass may have sent"
    assert DashboardCandidate(reading=read, unreplayed=1, samples=None, open_cells=[]).bill(None, []) is None, (
        "bill: a launch line not answered replayed may have sent"
    )
    floor = replayed_whole.bill(own_unread, [])
    assert floor is not None and floor.reading.startswith("≥"), f"bill: its own unread part bills $0: {floor}"
