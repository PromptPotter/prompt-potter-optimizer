"""Rules of the offline run: what a member's behaviour key reads (`scripts/offline_run.py::draws_material`)."""

from typing import Any

from offline_run import SEEDED, BehaviourTrace, draws_material, straight_draws


def test_a_members_key_reads_every_straight_draw_of_it() -> None:
    # Keyed on its first draw alone, CAPO's settled race (its second seed's) moved under an unmoved
    # key, so no banked origin was voided by the move.
    def draw(decisions: dict[str, Any]) -> BehaviourTrace:
        return BehaviourTrace(world="w", decisions=decisions, requests={"l1_generate-0": "sent"})

    first, settled, moved = draw({"round": 1}), draw({"settled": 4}), draw({"settled": 3})
    # One draw hashes as before a second was read: no other member's key moves.
    assert draws_material([first], []) == [first.decisions, first.requests, []]
    assert draws_material([first, settled], []) != draws_material([first, moved], [])
    assert [straight_draws(name) for name in ("capo", "potter")] == [("", SEEDED), ("",)]
