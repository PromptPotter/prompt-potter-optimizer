"""An optimizer's members on a run: gepa's gate (`application/optimizers/gepa/members.py`)."""

from typing import cast

import pytest
from factories import measurement, samples
from offline_world import Router

from edges.factories import on_jumping_clock, opened_round
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Eliminator, RoundSamples
from promptpotter.application.optimizers.race import MinibatchBar, MinibatchBars
from promptpotter.application.scoring.race_protocol import View, WalkView
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.infrastructure.store.stores import Stores


@pytest.mark.usefixtures("optimizing_memory")
@on_jumping_clock
async def test_gepas_gate_tests_each_arm_against_the_minibatch_scores_of_its_own_parent(
    built_stores: Stores, offline: Router
) -> None:
    bars = MinibatchBars(
        bars={
            "weak_parent_child": MinibatchBar(parent_id="p1", objectives={"0": 0.1, "1": 0.1}),
            "strong_parent_child": MinibatchBar(parent_id="p2", objectives={"0": 0.9, "1": 0.9}),
        }
    )
    weak_child, strong_child = (ArmKey(cid) for cid in bars.bars)
    gate = cast("Eliminator", NODE_MEMBERS.table["minibatch_gate"])
    minibatch = samples(2)
    async with opened_round(built_stores, offline, samples(60, "TRUE"), optimization={"optimizer": "gepa"}) as gated:
        gated.cycle.emit(bars, gated.round_num)
        race = gate.race(BenchContext(gated, gate), RoundSamples(cells=minibatch, order=minibatch, block_size=2))
    assert race.priors == {}, "the gate paired a prior, so the bench would catch it up"
    level = [measurement(i, 1.0, objective=0.5) for i in range(2)]
    walk = WalkView(level, minibatch, 0, len(level))
    stops = race.decide(View(dict.fromkeys((weak_child, strong_child), walk), False)).stops
    assert list(stops) == [strong_child] and stops[strong_child].check_result["parent_id"] == "p2", (
        "one arm's parent bar decided another arm's gate"
    )
