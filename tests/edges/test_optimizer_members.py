"""An optimizer's members on a run: potter's queue in a peer's roster, gepa's gate and Pareto set
(`application/optimizers/gepa/members.py::ParetoSet`)."""

import json
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from itertools import count
from pathlib import Path
from typing import Any, NamedTuple, cast
from unittest import mock

import pytest
import yaml
from factories import BENCH_TARGET, fact_root, measurement, samples
from offline_world import Router

from edges.factories import on_jumping_clock, opened_round
from edges.scoring_world import _asked
from promptpotter.application.bench.node_context import BenchContext
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Eliminator, RoundSamples, Sampler
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.optimizers.gepa.members import ParetoSet
from promptpotter.application.optimizers.race import MinibatchBar, MinibatchBars
from promptpotter.application.scoring.race_protocol import View, WalkView
from promptpotter.config.paths import optimizers_root
from promptpotter.domain.campaign_config import OptimizerChoice
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pipeline_schema import ManifestNodeOverlay
from promptpotter.infrastructure.store.stores import Stores


class _Composition(NamedTuple):
    name: str
    walk: list[str]
    composed: Callable[[list[str]], AbstractContextManager[None]]
    crossover_says: Callable[[dict[str, Any]], str]
    crossed: list[str]
    composed_nodes: dict[str, Any]


@pytest.fixture
def peer_composition(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Composition:
    """CAPO's manifest shadowed from an operator's home over any walk, and its crossover's replies."""
    name = "capo"
    capo = yaml.safe_load((optimizers_root() / "capo" / "pipeline.yaml").read_text("utf-8"))
    potter = yaml.safe_load((optimizers_root() / "potter" / "pipeline.yaml").read_text("utf-8"))
    # Potter's race beside capo's selector runs on the draw, as capo-pobb lays it.
    switch = yaml.safe_load((optimizers_root() / "capo-pobb" / "pipeline.yaml").read_text("utf-8"))
    potter["nodes"]["pobb"]["config"] |= switch["swap"]["paired_t"]["config"]
    seed = ["capo_init"]
    walk = ["blocks", "mating", "capo_crossover", "pobb", "score", "population"]
    homes = count()

    @contextmanager
    def composed(walk: list[str]) -> Iterator[None]:
        # Shadows capo from an operator's home, as an install's edit does; one home per variant.
        home = tmp_path / f"home{next(homes)}"
        manifest_dir = home / "optimizers" / name
        manifest_dir.mkdir(parents=True)
        # The demo pool's initializer is the shared pools package's, a third registrant beside the two.
        init = ["demo_pool"]
        nodes = {n: (potter["nodes"] | capo["nodes"])[n] for n in (*init, *seed, *walk)}
        (manifest_dir / "pipeline.yaml").write_text(
            yaml.safe_dump(
                {
                    "name": name,
                    "version": "v0",
                    "available_models": capo["available_models"],
                    "main": [],
                    "nodes": nodes,
                    "pipelines": {"run_init": init, "default": walk, "initial_population": seed},
                    "initial_population_walks": "before_default",
                    "resolved_prompts": {
                        key: capo["resolved_prompts"][key] for key in ("capo_init/1", "capo_crossover/1")
                    },
                }
            ),
            "utf-8",
        )
        with monkeypatch.context() as shadowing:
            shadowing.setenv("PROMPTPOTTER_HOME", str(home))
            yield

    replies = iter(["Merged.", "Other."])
    crossed: list[str] = []

    def crossover_says(body: dict[str, Any]) -> str:
        asked = _asked(body)
        if "Create overall 15 prompts" in asked:
            return json.dumps(["Solve it, A.", "Solve it, B."])
        crossed.append(asked)
        return f"<prompt>{next(replies)}</prompt>"

    composed_nodes = {
        "blocks": {"config": {"block_size": 4, "max_blocks": 3}},
        "capo_init": {"config": {"size": 2, "k_max": 0}},
        "mating": {"config": {"offspring": 2}},
    }
    return _Composition(name, walk, composed, crossover_says, crossed, composed_nodes)


def test_potters_queue_in_a_peers_roster_sizes_its_panel_off_its_own_knobs(peer_composition: _Composition) -> None:
    name, walk, composed, *_ = peer_composition
    with composed(["adaptive_queue", *walk[1:]]):
        queued = select_optimizer(
            OptimizerChoice(
                arm_gate="off",
                call_target=BENCH_TARGET,
                optimizer=name,
                nodes={"adaptive_queue": ManifestNodeOverlay(config={"sp_budget_round": 7})},
            ),
            fact_root(),
        )
    assert queued.round_cells(40) == 7, (
        "potter's queue, the one potter member in a peer's roster, sized its panel off another's knobs"
    )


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


@pytest.mark.usefixtures("optimizing_memory")
@on_jumping_clock
async def test_gepas_pareto_set_is_seeded_at_run_init_and_a_draw_only_reads_it(
    built_stores: Stores, offline: Router
) -> None:
    # Fixed by INIT, never by whichever round draws first: a draw asked twice writes nothing.
    sampler = cast("Sampler", NODE_MEMBERS.table["minibatch"])
    async with opened_round(built_stores, offline, samples(60, "TRUE"), optimization={"optimizer": "gepa"}) as opened:
        ctx = BenchContext(opened, sampler)
        seeded = list(ctx.slice(ParetoSet).keys)
        pool = list(opened.cycle.session.drawn.search)
        with mock.patch.object(BenchContext, "put", side_effect=AssertionError("draw wrote")):
            draws = [sampler.draw(ctx, pool) for _ in range(2)]
    assert seeded == [s.key for s in pool[: len(seeded)]] != [], "run init seeded no Pareto set"
    assert all(d.cells[-len(seeded) :] == pool[: len(seeded)] for d in draws), (
        "a draw walked another Pareto set than the one run init seeded"
    )
