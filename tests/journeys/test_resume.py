"""An operator inside a run: a press, a pause and its resume, a skip, each held to its unbroken twin."""

from offline_run import BROKEN, PRESS, SKIPS, UNBROKEN, leg_ledger

from journeys.conftest import Legs
from journeys.leg_reads import PressBill, acted_otherwise


def test_a_run_acted_on_paused_and_resumed_decides_what_its_unbroken_twin_did(legs: Legs) -> None:
    """Every optimizer's pair (`offline_run.py::UNBROKEN`, `BROKEN`): billed, pressed and paused inside a walk, or
    under the skip both of its runs take (`SKIPS`), and resumed. What an optimizer remembers comes back off the
    disk, so it decides, asks and pays what its twin did (`leg_reads.py::acted_otherwise`)."""
    wrong = [
        f"{name}: {said}"
        for name in legs.names()
        for said in acted_otherwise(legs(name, UNBROKEN), legs(name, BROKEN), pressed=name != SKIPS)
    ]
    assert not wrong, "\n".join(wrong)


def test_a_press_wastes_at_most_its_depth_and_serves_what_it_discarded(legs: Legs) -> None:
    for name in (name for name in legs.names() if name != SKIPS):
        bill = PressBill.read(at := legs(name, BROKEN), leg_ledger(at))
        assert bill.depth == PRESS.cells and bill.most_wasted <= PRESS.cells, f"{name}: NOT the press handed: {bill}"
        assert bill.discarded == bill.served, f"{name}: discards served otherwise than filed: {bill}"
