"""A steered fork on its own menu (`domain/fork.py`, `application/commands/launching.py`): its seed is its
declared delta."""

from typing import NamedTuple

import pytest
from offline_world import LLM_ONLY_NODE
from world import Shared, World, shared_run

from edges.identity_world import _MODELS, _opened
from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.commands.launching import cut_read
from promptpotter.application.initialization.mint import ConfigDriftError, resolve_resume
from promptpotter.application.initialization.wiring import bind_resolution
from promptpotter.application.jobs.launcher.opening import supersede_parent
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.infrastructure.store.stores import Stores

_SERVED = LLM_ONLY_NODE["optimizer"]["param_allowed_values"]


class _Steered(NamedTuple):
    stores: Stores
    root: CampaignCycle
    fork: CampaignCycle


@pytest.fixture(scope="module")
def steered_line(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    # A root and its fork, each on the menu the backend served it: the fork's carries one rung more
    # and one model less. The facts read menus, so the root runs no round past its origin.
    # Run once for the module (~1.7 s), ~25 ms a fact.
    async def act(world: World) -> tuple[CampaignCycle, CampaignCycle]:
        with pytest.MonkeyPatch.context() as served:
            served.setitem(_SERVED, "model", _MODELS)
            root = await world.campaign(rounds=0, rows=24)
            served.setitem(_SERVED, "reasoning_effort", [*_SERVED["reasoning_effort"], "xhigh"])
            served.setitem(_SERVED, "model", _MODELS[:1])
            fork = await world.fork(root.hop, 0)
        return root.session.at, fork.session.at

    return shared_run(tmp_path_factory, act)


@pytest.fixture
def steered(world: World, steered_line: Shared) -> _Steered:
    return _Steered(world.adopt(steered_line).stores, *steered_line.made)


def test_a_steering_seed_is_its_forks_declared_delta_never_a_waiver_of_drift(steered: _Steered) -> None:
    # Never a waiver of the root's own drift: a fork the operator's door cut off a measured origin.
    stores, campaign = steered.stores, steered.root.campaign
    root = campaign.root_hop
    steering = CycleStart(pipeline_overlay={"llm_only": {"temperature": 0.3}})
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id, start=steering)
    fork = cut_operator_fork(stores, asked, cut_read(stores, steered.root, asked))
    supersede_parent(stores, fork)
    opened, _ = _opened(stores, campaign.dataset_name)
    at = CampaignCycle(campaign, fork.cycle_id)
    bound = opened.bound(at)
    steered_fork = bind_resolution(bound, cycle_config(stores, at))
    steered_fork.record_resolved_run()
    rows = opened.bank.samples
    resolve_resume(steered_fork, campaign, rows)
    with pytest.raises(ConfigDriftError):
        resolve_resume(steered_fork, campaign, rows[:-1])
