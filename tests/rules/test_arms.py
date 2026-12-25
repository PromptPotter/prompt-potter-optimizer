"""`domain/arm_reading.py::sent_nothing`: whether an arm sent nothing, off the launch lines
`domain/dashboard_rows.py::ArmSends` counts unanswered replayed, and the bill it serves on that (`ArmReading.served`)."""

from factories import arm_fold_of, arm_state, priced, replayed_call

from promptpotter.domain.arm_reading import ArmSamples, sent_nothing
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.bench import BenchReading, OwnLevel
from promptpotter.domain.dashboard_rows import ArmSends, LaunchedCell
from promptpotter.domain.paired_reading import ArmKey, ArmName, ReadingState, UnreadPair
from promptpotter.domain.round import Round
from promptpotter.domain.spend_rollup import SpendRollup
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


def _unreplayed(lines: list[_Line] | None) -> int | None:
    """The arm's round-1 launch lines no scored row answered replayed; ``None`` where its lines went unread."""
    if lines is None:
        return None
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
    level = OwnLevel(fitness=None, composite=None, n=0)
    verify = VerifyReading(
        label="v", part="fitness", evaluator_id="s", strategy="random", fresh=level, recorded=level,
        fitness_difference=None, composite_difference=None, vs_origin=UnreadPair(state=ReadingState.NOT_HELD), held=None,
    )  # fmt: skip
    bench = BenchReading.read(level, arm=name, reelection=None, sp_hash="a", headline="fitness")

    def walk(scored: int | None, cached: int | None, own: int | None, expected: int | None = 2) -> ArmSamples:
        caught = None if scored is None or own is None else scored - own
        return ArmSamples(scored=scored, expected=expected, cached=cached, cached_share=None, own=own, caught=caught)

    whole, replayed = walk(2, 2, 2), [_started(), _scored(True)]
    # (case: the clause it guards, samples, its launch lines (None: unread), verify, bench, sent nothing)
    table: list[tuple[str, ArmSamples, list[_Line] | None, VerifyReading | None, BenchReading | None, bool]] = [
        ("whole, every cell replayed (a second campaign, an L4 outer)", whole, replayed, None, None, True),
        ("never measured: own known", walk(None, None, None), replayed, None, None, False),
        ("walk length unknown: expected known", walk(2, 2, 2, expected=None), replayed, None, None, False),
        ("a stop ended it short: own >= expected", walk(1, 1, 1), replayed, None, None, False),
        ("asked none, holds none: a cell held", walk(0, 0, 0, expected=0), replayed, None, None, False),
        ("one fresh cell: cached == scored", walk(2, 1, 2), replayed, None, None, False),
        ("a fresh caught-up cell: cached == scored", walk(3, 2, 2), replayed, None, None, False),
        ("its launch lines unread: null, never 0", whole, None, None, None, False),
        ("a verify pass graded it: verify None", whole, replayed, verify, None, False),
        ("a bench pass graded it: bench None", whole, replayed, None, bench, False),
        # A launch line no replayed row of its cell answered in its own launch may have sent.
        ("a fresh cell", whole, [_started(), _scored(False)], None, None, False),
        ("taken fresh, re-read by the resume", whole, [_started(), _scored(False), _WIRED, *replayed], None, None, False),
        ("sent ahead and banked, replayed by the resume", whole, [_started(), _WIRED, *replayed], None, None, False),
        ("a call out at the stop", whole, [_started(), _WIRED], None, None, False),
        ("a replayed row after the next launch wired", whole, [_started(), _WIRED, _scored(True)], None, None, False),
        ("launched again before its answer", whole, [_started(), *replayed], None, None, False),
        ("a verify pass in flight, any round", whole, [_started(_VERIFY)], None, None, False),
        ("a verify pass that filed its fresh cell", whole, [_started(_VERIFY), _scored(False, _VERIFY)], None, None, False),
        ("a pass that launched nothing (refused)", whole, [], None, None, True),
        ("an overlap pass is no send of the arm's", whole, [_started((1, _ARM, MeasurementRole.OVERLAP, 3))], None, None, True),
        ("another round's line", whole, [_started((2, _ARM, MeasurementRole.PANEL, 3))], None, None, True),
    ]  # fmt: skip
    for case, samples, lines, verified, benched, expected in table:
        assert sent_nothing(samples, _unreplayed(lines), verify=verified, bench=benched) == expected, case

    fold = arm_fold_of(total=2).model_copy(update={"cached": 2})
    state = arm_state("a", position=ArmPosition(round=1, idx=0, total=2), total=2)
    key = ArmKey(state.individual.id)
    unread = Round.read_arm(1, key, state, fold=fold, caught=0, election=None)
    read = unread.launches(0)
    own_unread = SpendRollup()
    call = replayed_call(node="n", arm=key, role=MeasurementRole.PANEL, input_tokens=10)
    own_unread.bank(call, "optimizer", priced(None), billed=True, bound_usd=None)
    assert read.served(None, None).spend is not None, "served: a whole replayed walk bills the empty bill"
    assert read.served(verify, None).spend is None, "served: the verify reading it is handed may have sent"
    assert read.launches(1).served(None, None).spend is None, (
        "served: a launch line not answered replayed may have sent"
    )
    assert unread.served(None, None).spend is None, "served: a reading off the dashboard never read its lines"
    floor = read.served(None, own_unread).spend
    assert floor is not None and floor.reading.startswith("≥"), f"served: its own unread part bills $0: {floor}"
