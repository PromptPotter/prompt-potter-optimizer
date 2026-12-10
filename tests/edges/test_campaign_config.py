"""A campaign's determinism and pins as a run asks them (`domain/campaign_config.py`): the clamp, a head-to-head's
seed, an unpinned node's host."""

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from factories import PROMPT_INFO, fact_root, pipeline_schema, prompted
from offline_world import Router

from edges.factories import spend_book
from promptpotter.application.bench import llm_call as call_mod
from promptpotter.application.datasets.loaders import archive_entry
from promptpotter.application.optimizer_manifest import checkin_manifest, checkin_template
from promptpotter.application.pipeline_resolve import configured
from promptpotter.domain.arms import PointContext
from promptpotter.domain.campaign import Arm, Compare, DeterminismClamp, Optimize, run_clamp
from promptpotter.domain.pipeline_overlay import normalize_model_id
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.llm.reuse_cache import LLMReuseCache
from promptpotter.infrastructure.run_scope import scoped

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")


@pytest.fixture
def ask(tmp_path: Path, offline: Router) -> Callable[..., Any]:
    reuse = LLMReuseCache(tmp_path / "reuse", "optimizer_reuse")

    def ask(content: str, clamp: DeterminismClamp | None = None, *, seed: int | None = None, **laid: Any) -> Any:
        """One optimizer call as an entry sends it, *laid* on its node's config (a steer's
        temperature among them); the body that reached the provider."""

        async def entered() -> None:
            with scoped(ledger=CycleEventLog(tmp_path / "asked.jsonl")), scoped(book=spend_book()):
                await call_mod.llm_call(
                    [{"role": "user", "content": content}],
                    context=call_mod.LLMCallContext(
                        node="checkin",
                        # Routed as a check-in's door routes it (`checkin_call_context`).
                        config=call_mod.routed(
                            NodeCall.model_validate(
                                checkin_manifest(fact_root()).config.model_dump(exclude_unset=True) | laid
                            ),
                            default_routes(),
                        ),
                        template=checkin_template(fact_root()),
                        cache=reuse,
                        clamp=clamp,
                        seed=seed,
                    ),
                )

        asyncio.run(entered())
        return offline.llm.sent[-1]

    return ask


def test_the_determinism_clamp_outranks_every_other_layer_and_keys_the_bank(
    tmp_path: Path, ask: Callable[..., Any]
) -> None:
    pinned = DeterminismClamp(temperature=0.0, seed=7, route_order={"m": ["Alibaba"]})
    for clamp, model, (temperature, seed, route) in (
        (pinned, "m", (0.0, 7, ["Alibaba"])),
        (pinned.model_copy(update={"route_order": {"m": ["Baidu"]}}), "m", (0.0, 7, ["Baidu"])),
        (pinned, "other", (0.0, 7, None)),
        (None, "m", (0.7, None, None)),
    ):
        sent = ask("q", clamp, provider="openrouter", model=model, temperature=0.7)
        assert (sent["temperature"], sent.get("seed"), sent["provider"].get("order")) == (temperature, seed, route), (
            f"{clamp}: the node's file value or the per-call override beat the clamp — the "
            "campaign reports itself pinned and runs unpinned"
        )
    banked = tmp_path / "reuse" / "optimizer_reuse"
    assert len(list(banked.glob("*.json"))) == 4, "the second route replayed the first route's banked answer"


def test_a_head_to_head_pins_one_seed_on_every_arm(ask: Callable[..., Any]) -> None:
    # An arm's replicate (numbered at the mint, § 2) enters the seed, and arms of one replicate
    # share it, so a pair differs by its treatment alone (common random numbers).
    pinned = DeterminismClamp(temperature=0.0, seed=7, route_order={"m": ["Alibaba"]})

    def armed(key: str, replicate: int) -> Compare:
        return Compare(arm=Arm(head_to_head_id="h", arm_key=key, replicate=replicate))

    drawn = [ask("q", run_clamp(pinned, armed("potter", n))).get("seed") for n in (1, 2)]
    assert drawn[0] != drawn[1], (
        "two replicates under a pinned seed sent one request, so the second replayed the first's "
        "answer and N replicates read as one draw"
    )
    assert run_clamp(pinned, armed("gepa", 1)) == run_clamp(pinned, armed("potter", 1)), (
        "two arms of one replicate drew apart, so their difference carries draw noise"
    )
    assert run_clamp(pinned, Optimize()) == pinned, "a run outside a head-to-head moved its pin"


def test_an_unpinned_node_is_filed_as_and_sent_to_the_host_it_is_pinned_to(ask: Callable[..., Any]) -> None:
    # A node left to the gateway's choice of host is filed as, and sent to, the host it is pinned to.
    routes = default_routes()

    def filed_under(cfg: dict[str, Any]) -> str:
        routed = pipeline_schema(
            [
                PipelineNode(
                    name="llm_only",
                    kind=NodeKind.LLM,
                    current_config=NodeCall(model=cfg["model"]),
                    prompt_info=PROMPT_INFO,
                    tunes_llm=True,
                )
            ],
            default_routes=routes,
        )
        point = configured(
            prompted("llm_only", instruction="x").model_copy(
                update={"pipeline_params": PipelineParams().with_nodes({"llm_only": cfg})}
            ),
            routed,
        )
        job = PointContext(schema=routed, framing=TaskDecomposition(), demo=[]).job(point)
        return archive_entry(job, dataset_hash="d", pipeline_schema=routed, cell_identity={}).config_key

    for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b:nitro"):
        bare = normalize_model_id(model)
        gateway = next(name for name, pins in routes.items() if bare in pins)
        pin = routes[gateway][bare]
        routing = {"provider": gateway, "model": model}
        assert filed_under(routing) == filed_under({**routing, "route_order": pin}), (
            f"{model}: an unpinned node was filed apart from the host it is served by"
        )
        assert filed_under(routing) != filed_under({**routing, "route_order": ["Elsewhere"]}), (
            f"{model}: two hosts answered under one key"
        )
        opts: tuple[tuple[dict[str, Any], Any], ...] = (({}, pin), ({"route_order": []}, None))
        for opted, route in opts:
            sent = ask(model, provider=gateway, model=model, **opted)
            assert sent.get("provider", {}).get("order") == route, (
                f"{model} {opted}: an optimizer call went to another host than the one it is filed under"
            )
