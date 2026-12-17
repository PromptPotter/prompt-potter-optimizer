"""Rules of the offline run: what a member's behaviour key reads (`scripts/offline_run.py::draws_material`,
`::_unvouched`)."""

import ast
from typing import Any

from offline_run import SEEDED, BehaviourTrace, _unvouched, draws_material, straight_draws


def test_a_members_key_reads_every_straight_draw_of_it() -> None:
    # Keyed on its first draw alone, CAPO's settled race (its second seed's) moved under an unmoved
    # key, so no banked origin was voided by the move.
    def draw(decisions: dict[str, Any]) -> BehaviourTrace:
        return BehaviourTrace(world="w", decisions=decisions, requests={"l1_generate-0": "sent"})

    first, settled, moved = draw({"round": 1}), draw({"settled": 4}), draw({"settled": 3})
    # One draw hashes as before a second was read: no other member's key moves.
    assert draws_material([first], {}) == [first.decisions, first.requests, {}]
    assert draws_material([first, settled], {}) != draws_material([first, moved], {})
    assert [straight_draws(name) for name in ("capo", "potter")] == [("", SEEDED), ("",)]
    # A member's import keys the names it binds: a bound name moved, or an import moved in a body no run
    # reached, moves its key.
    base = "from a.b import x as y, z\nimport p.q\nimport r.s as t\ndef f():\n    from m import n\n"
    for old, new in (("x as y", "x"), ("import n", "import o")):
        moved_source = base.replace(old, new)
        assert _unvouched(ast.parse(moved_source).body, set(), "", inside=False) != _unvouched(
            ast.parse(base).body, set(), "", inside=False
        ), moved_source
