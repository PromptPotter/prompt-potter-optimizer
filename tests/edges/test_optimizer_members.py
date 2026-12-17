"""An optimizer's members on a run: gepa's gate (`application/optimizers/gepa/members.py`)."""

from typing import cast

import pytest
from factories import samples
from offline_world import Router

from edges.factories import on_jumping_clock, opened_round
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Eliminator, RoundSamples
from promptpotter.application.optimizers.race import MinibatchBar, MinibatchBars
from promptpotter.infrastructure.store.stores import Stores


@pytest.mark.usefixtures("optimizing_memory")
@on_jumping_clock
async def test_gepas_gate_pairs_no_prior(built_stores: Stores, offline: Router) -> None:
    bars = MinibatchBars(
        bars={
            "weak_parent_child": MinibatchBar(parent_id="p1", objectives={"0": 0.1, "1": 0.1}),
            "strong_parent_child": MinibatchBar(parent_id="p2", objectives={"0": 0.9, "1": 0.9}),
        }
    )
    gate = cast("Eliminator", NODE_MEMBERS.table["minibatch_gate"])
    minibatch = samples(2)
    async with opened_round(built_stores, offline, samples(60, "TRUE"), optimization={"optimizer": "gepa"}) as gated:
        gated.cycle.emit(bars, gated.round_num)
        race = gate.race(BenchContext(gated, gate), RoundSamples(cells=minibatch, order=minibatch, block_size=2))
    assert race.priors == {}, "the gate paired a prior, so the bench would catch it up"
