"""What a potter node may be answered with is bounded on the schema its request sent
(`application/optimizers/potter/dispatch/schemas.py`, `application/optimizers/potter/dispatch/l1_wire_schema.py`)."""

import json
from typing import Any

from offline_run import CROSSED, L4

from journeys.conftest import Legs


def _unbounded(node: Any, at: str = "") -> list[str]:
    """Each array under *node* declaring no `maxItems`, by path; an `edits` list is bounded by its
    arm's `length_budget`, since several edits may land on one field."""
    if isinstance(node, list):
        return [found for i, v in enumerate(node) for found in _unbounded(v, f"{at}[{i}]")]
    if not isinstance(node, dict):
        return []
    here = [at] if node.get("type") == "array" and "maxItems" not in node else []
    return here + [found for k, v in node.items() if k != "edits" for found in _unbounded(v, f"{at}/{k}")]


def test_every_list_a_potter_reply_may_write_but_edits_is_bounded_on_the_schema_sent(legs: Legs) -> None:
    """All four nodes, crossover off and hosted by each node, and an L4 outer's inner campaigns: a
    list with no bound is one a decoder may run to `max_tokens`, re-asked at a full call's price."""
    open_lists: list[str] = []
    asked: set[str] = set()
    for leg in ("", CROSSED, f"{CROSSED}-l2", L4):
        # The L4 outer is the nested entry's leg; every other is the full run's.
        at = legs("potter", leg, kind="nested" if leg == L4 else "full")
        for path in sorted((at / "requests").glob("*.json")):
            sent = json.loads(path.read_text(encoding="utf-8"))["request"]["response_format"]["json_schema"]
            asked.add(sent["name"])
            open_lists += [f"{leg or 'straight'}/{path.name}{at}" for at in _unbounded(sent["schema"])]
    assert asked >= {"L1GenerateOutput", "L1CritiqueOutput", "L2ContextOutput", "L3PlanOutput"}, asked
    assert not open_lists, f"{len(open_lists)} unbounded lists sent, the first {open_lists[:5]}"
