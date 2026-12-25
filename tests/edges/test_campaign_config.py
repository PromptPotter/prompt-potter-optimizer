"""A campaign's determinism as a call sends it (`application/bench/llm_call.py::_merged_config`): the clamp beats
every per-call setting, and its route keys the bank."""

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root
from offline_world import Router

from edges.factories import spend_book
from promptpotter.application.bench import llm_call as call_mod
from promptpotter.application.optimizer_manifest import checkin_manifest, checkin_template
from promptpotter.domain.campaign import DeterminismClamp
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.llm.reuse_cache import LLMReuseCache
from promptpotter.infrastructure.run_scope import scoped


@pytest.fixture
def ask(tmp_path: Path, offline: Router) -> Callable[..., Any]:
    reuse = LLMReuseCache(tmp_path / "reuse", "optimizer_reuse", home=fact_root().home)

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
                            default_routes(fact_root().home),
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
    # The seed a head-to-head's arm draws under it is `rules/test_campaign.py`'s `run_clamp` table.
    pinned = DeterminismClamp(temperature=0.0, seed=7, route_order={"m": ["Alibaba"]})
    for clamp, route in (
        (pinned, ["Alibaba"]),
        (pinned.model_copy(update={"route_order": {"m": ["Baidu"]}}), ["Baidu"]),
    ):
        sent = ask("q", clamp, provider="openrouter", model="m", temperature=0.7)
        assert (sent["temperature"], sent.get("seed"), sent["provider"].get("order")) == (0.0, 7, route), (
            f"{route}: the per-call override beat the clamp — the campaign reports itself pinned and runs unpinned"
        )
    banked = tmp_path / "reuse" / "optimizer_reuse"
    assert len(list(banked.glob("*.json"))) == 2, "the second route replayed the first route's banked answer"
