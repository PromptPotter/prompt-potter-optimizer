"""Calls answered invalid: healed on the rung the client's ladder climbs to, or on every send."""

from collections import Counter

from gatehouse.offline_legs import moved_paths
from offline_run import HEALED, HEALS, UNHEALED, UNHEALED_LEG, BehaviourTrace

from journeys.conftest import Legs
from journeys.leg_reads import less_heals, unhealed_marks


def test_calls_healed_on_their_rung_decide_what_potters_straight_run_did(legs: Legs) -> None:
    """Less the sends a heal adds to a call and the failed attempts it records."""
    healed, straight = legs("potter", HEALED), legs("potter")
    calls = BehaviourTrace.read(healed).decisions["ledger"]["optimizer_calls"]
    moved = moved_paths(less_heals(healed), less_heals(straight), "decisions", 2)
    assert not moved, (
        f"potter: {len(HEALS)} calls answered invalid healed, {sum(len(c['repairs'] or ()) for c in calls)} "
        f"failed attempts recorded; decisions MOVED {', '.join(moved)}"
    )


def test_a_call_answered_invalid_on_every_send_is_recorded_once(legs: Legs) -> None:
    """L1 no candidates, an L2 fire a warning, a text node's child its parse failure."""
    wrong = []
    for name in [n for n in legs.names() if n in UNHEALED]:
        marks, owed = unhealed_marks(legs(name, UNHEALED_LEG)), Counter(mark for _, mark in UNHEALED[name].values())
        if marks != owed:
            wrong.append(
                f"{name}: {len(UNHEALED[name])} calls answered invalid on every send, recorded "
                f"{dict(sorted(marks.items()))} (owed {dict(owed)})"
            )
    assert not wrong, "\n".join(wrong)
