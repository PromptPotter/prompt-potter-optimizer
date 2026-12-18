"""The rates a process prices by (`infrastructure/llm/pricing.py`): refreshed before it sends."""

import threading

from factories import fact_root, samples
from offline_world import Router

from edges.factories import opened_round
from promptpotter.infrastructure.llm.pricing import RatesFile, cache_path
from promptpotter.infrastructure.store.stores import Stores

# Every process that prices refreshes the rates before it sends, and no refresh outlives it


async def test_a_launch_prices_off_what_upstream_lists_and_leaves_no_refresh_running(
    built_stores: Stores, offline: Router
) -> None:
    name, body = next(iter(offline.rates.items()))
    offline.rates[name] = body | {"input_cost_per_token": body["input_cost_per_token"] * 2}
    before = set(threading.enumerate())
    async with opened_round(built_stores, offline, samples(1, "TRUE")):
        pass
    # The loop's own executor pool aside, which the loop joins at its close.
    outliving = {t for t in set(threading.enumerate()) - before if not t.name.startswith("asyncio_")}
    assert not outliving, f"a thread outlived the launch that started it: {outliving}"
    fetched = RatesFile.model_validate_json(cache_path(fact_root().home).read_bytes()).models[name]
    assert fetched.input_cost_per_token == body["input_cost_per_token"] * 2
