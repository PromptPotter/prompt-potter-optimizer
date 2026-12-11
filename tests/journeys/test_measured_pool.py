"""A pool of measured individuals holds only what was measured
(`application/bench/cycle.py::Cycle.measured_pool`)."""

import json

from offline_run import CROSSED, data_root

from journeys.conftest import Legs
from promptpotter.application.optimizers.potter.dispatch.bundle import RECOMBINATION_ID_CHARS
from promptpotter.domain.opt_search_point import OptSearchPoint


def test_an_arm_refused_before_a_cell_is_no_pool_entry_and_no_childs_parent(legs: Legs) -> None:
    """Crossover hosted by `l1_generate` and by `l2_context`, and CAPO's mating drawing its donor from
    the measured: an arm its own validation refused read no cell, so a child taking its loci inherits
    text nothing measured, and its pool entry reads `level unread` beside arms that only lack a rung."""
    offered: list[str] = []
    refusals = 0
    for optimizer, leg in (("potter", CROSSED), ("potter", f"{CROSSED}-l2"), ("capo", "")):
        home = legs(optimizer, leg)
        rounds = sorted(data_root(home).glob("projects/*/campaigns/*/cycles/*/rounds/*.json"))
        arms = [arm for path in rounds for arm in json.loads(path.read_text(encoding="utf-8"))["arms"].values()]
        # A cut with no reason is the arm `domain/arms.py::arm_end` reads `invalid`.
        refused = {
            OptSearchPoint.model_validate(arm["individual"]).id
            for arm in arms
            if arm["state"] == "cut" and arm["reason"] is None
        }
        refusals += len(refused) if optimizer == "potter" else 0
        parents = {parent for arm in arms for parent in arm["individual"]["lineage"]["parent_ids"]}
        offered += [f"{optimizer}/{leg}: {found[:8]} is a child's parent" for found in sorted(refused & parents)]
        for path in sorted((home / "requests").glob("*.json")):
            request = json.loads(path.read_text(encoding="utf-8"))["request"]
            sent = "\n".join(message["content"] for message in request["messages"])
            offered += [
                f"{optimizer}/{leg}/{path.name}: {found[:RECOMBINATION_ID_CHARS]} is a pool entry"
                for found in sorted(refused)
                if f"\n{found[:RECOMBINATION_ID_CHARS]} level " in sent
            ]
    assert refusals, "no potter crossover leg refused an arm, so none proves the pool leaves one out"
    assert not offered, f"{len(offered)} offers of an arm that read no cell, the first {offered[:4]}"
