"""An operator inside a run: a press, a pause inside a walk or a bench pass and its resume, a skip,
crossover resumed, each held to the twin it ran beside."""

from typing import Any

from offline_run import (
    BENCH_REFUSED,
    BENCHED,
    CROSSED,
    L4,
    L4_LEVERS_REVERSED,
    PRESS,
    PRESSED,
    PRESSED_RESUMED,
    RESUMED,
    SKIPPED,
    STEPPED,
    WARM,
    BehaviourTrace,
    leg_ledger,
)

from journeys.conftest import Legs
from journeys.leg_reads import PAUSE_AFTER, PressBill, Twin, decided, resumed_otherwise, the_record
from journeys.served_leg import lever_seats
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.phases import StopReason


def test_a_press_moves_the_bill_never_the_record_or_a_request(legs: Legs) -> None:
    """The press reached the walk, a cut wasted at most the press, the ledger's and the dashboard's
    discards are one count; an optimizer request reading a cell the press bought past a close read
    the running campaign's banked spend as its memory."""
    for name in legs.names():
        warm, pressed = legs(name, WARM), legs(name, PRESSED)
        bill = PressBill.read(pressed, leg_ledger(pressed))
        sent = {leg: BehaviourTrace.read(at) for leg, at in ((WARM, warm), (PRESSED, pressed))}
        cells = [sent[leg].decisions["harness"]["backend_cells"] for leg in (WARM, PRESSED)]
        said = f"{name}: pressed {PRESS.cells} cells x {PRESS.abreast} on a warm ruler, backend cells {cells}"
        assert the_record(sent[PRESSED]) == the_record(sent[WARM]), f"{said}, record MOVED"
        assert bill.depth == PRESS.cells and bill.most_wasted <= PRESS.cells, (
            f"{said}, at depth {bill.depth} a walk wasted at most {bill.most_wasted} (NOT the press it was handed)"
        )
        assert bill.discarded == bill.served, f"{said}, {bill.discarded} discarded (dashboard {bill.served})"
        asked = sorted(n for n, h in sent[PRESSED].requests.items() if sent[WARM].requests.get(n) != h)
        assert not asked, f"{said}, requests MOVED {asked}"


def test_a_walk_paused_and_resumed_decides_what_its_twin_did(legs: Legs) -> None:
    """Each leg paused and resumed decides what the twin it ran beside did
    (`leg_reads.py::resumed_otherwise`): inside a round past the boundary, whose walk banked, a
    resume of the warm run, of a press, of a skip standing from round 0, and of a pause that a cell
    landed inside (`offline_world.py::_acted`); at the boundary, crossover's, whose origin's
    charged errors stop its bench pass."""
    every = [
        Twin(WARM, RESUMED, PAUSE_AFTER),
        Twin(PRESSED, PRESSED_RESUMED, PAUSE_AFTER),
        Twin(SKIPPED, f"{SKIPPED}-{RESUMED}", 0),
    ]
    potter = [
        Twin(WARM, STEPPED, PAUSE_AFTER),
        Twin(CROSSED, f"{CROSSED}-{RESUMED}", PAUSE_AFTER, inside=False, origin_stopped=True),
    ]
    wrong = [
        f"{row}: {said}"
        for name in legs.names()
        for row in (*every, *(potter if name == "potter" else ()))
        if (said := resumed_otherwise(name, legs(name), row))
    ]
    assert not wrong, "\n".join(wrong)


def test_an_l4_seat_reads_alike_whether_it_asks_first_or_replays_its_sibling(legs: Legs) -> None:
    """One set of lever arms pressed in two orders: a request two arms' seats share is sent by whichever asks
    first, and no seat's reading follows who sent it."""
    one, other = (lever_seats(legs("potter", leg)) for leg in (f"{L4}-authored", L4_LEVERS_REVERSED))
    assert {at: read for at, (read, _) in one.items()} == {at: read for at, (read, _) in other.items()}
    assert any(sent != other[at][1] for at, (_, sent) in one.items()), "one seat asks first in both orders"


def test_a_pause_inside_a_bench_pass_banks_what_it_walked_and_the_resume_replays_it(legs: Legs) -> None:
    """Potter's warm run paused inside its end pass: the pass banks pending, stopped by the pause,
    and the resumed pass, read or refused, replays each banked cell; read, it reads the bench `warm/`
    read; refused, it names what stopped it. An arm by its label, never by the id first appearance
    on the ledger names."""
    for leg, ends in ((BENCHED, ReadingState.READ), (BENCH_REFUSED, ReadingState.PASS_STOPPED)):
        paused_leg = legs("potter", leg)
        passes = [
            (r["state"], r["verification"])
            for r in leg_ledger(paused_leg)
            if r.get("record_type") == "pass_graded" and r["verification"]["kind"] == "bench"
        ]
        paused: dict[str, Any] = next((v for state, v in passes if state == "pending"), {})
        width = max((len(v["cells"]) for _, v in passes), default=0)
        banked = {c[0] for c in paused.get("cells", ())}
        said = f"potter {leg}: a pause inside a bench pass banked {len(banked)} of {width} cells"
        stopped = (paused.get("stop") or {}).get("cause") == StopReason.PAUSED and 0 < len(banked) < width
        assert stopped, f"{said} NOT as stopped by it"
        resumed = [
            v
            for state, v in passes
            if state == ends and v["arm"] == paused["arm"] and (v["stop"] or {}).get("cause") != StopReason.PAUSED
        ]
        assert resumed, f"{said}, its resumed pass NOT {ends}"
        assert banked <= {c[0] for c in resumed[-1]["cells"] if c[2]}, f"{said}, the resume bought them AGAIN"
        if ends == ReadingState.READ:
            both = [BehaviourTrace.read(at) for at in (paused_leg, legs("potter", WARM))]
            bench = [decided(trace, after=0)["run"]["bench"] for trace in both]
            assert bench[0] == bench[1], f"{said}, its bench MOVED from warm/"
        else:
            assert (resumed[-1]["stop"] or {}).get("cause"), f"{said}, refused on NOTHING"
