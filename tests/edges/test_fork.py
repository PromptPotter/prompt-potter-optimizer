"""A fork of a line (`commands/` `fork_cycle`, `domain/fork.py`): what it carries of its parent."""

from typing import Any

import pytest
from world import Shared, World

from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.commands.launching import fork_laid
from promptpotter.application.jobs.launcher.opening import supersede_parent
from promptpotter.application.pipeline_resolve import cycle_config, permitted_narrowing
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CycleConfig
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fork import ConfigOverrides, ForkTrigger
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.stores import Stores


def _operator_fork(stores: Stores, hop: CycleHop, steer: CycleStart, **asked: Any) -> CycleHop:
    """An operator's fork of *hop* at round 2 cut and taken, its *steer* parsed as the fork door
    parses it."""
    campaign = stores.campaigns.campaign(hop.campaign_id)
    payload = ForkCyclePayload(address=hop.address, round=2, start=steer, **asked)
    fork = cut_operator_fork(stores, payload, fork_laid(stores, CampaignCycle(campaign, hop.cycle_id), payload)[0])
    supersede_parent(stores, fork)
    return fork


def _laid(stores: Stores, hop: CycleHop) -> CycleConfig:
    return cycle_config(stores, CampaignCycle(stores.campaigns.campaign(hop.campaign_id), hop.cycle_id))


# A model the world prices and its campaign does not permit.
STEERED = "openai/gpt-oss-120b"


# The steered forks cut from the applied scenario's fork, and from each other.
@pytest.mark.usefixtures("optimizing_memory")
async def test_an_applied_scenario_forks_at_its_round_keeps_the_holdout_and_carries_its_criterion(
    world: World, line: Shared
) -> None:
    world, (hop, _) = world.adopt(line), line.made
    stores = world.stores
    store = stores.campaigns
    criterion = "clamp(0.9 * fitness + 0.1 * (1 - latency))"
    scenario = CycleStart(config_overrides=ConfigOverrides(evaluator={"objective": criterion}))
    applied = _operator_fork(stores, hop, scenario, keep_rounds=True)
    index = store.load(applied, moment=None)
    assert index is not None and index.fork is not None
    assert store.last(hop, RunPhaseRecord) is not None, "the parent ran no phase"
    assert store.last(applied, RunPhaseRecord) is None, "a fork read its parent's phase"
    assert store.claimer(hop) is not None and store.claimer(applied) is None, "a fork read its parent's share"
    # OPERATOR_REWIND is the rebase branch, the one that lifts rounds 0..N-1; it stands on the
    # pick the parent's line stood on into the cut.
    crowns = store.standing_rounds(hop, moment=None).crowns
    stood = crowns[max(r for r in crowns if r < 2)]
    assert (index.fork.trigger, index.cut_round, index.from_candidate) == (
        ForkTrigger.OPERATOR_REWIND,
        2,
        RoundArm(round=1, arm=ArmKey(stood)),
    ), "a rewind's record names another arm than the pick its parent's line stood on"
    scored = (_laid(stores, applied).config.evaluator["objective"], _laid(stores, hop).config.evaluator["objective"])
    assert scored[0] == criterion != scored[1], (
        "the scenario's criterion missed its fork, or wrote through to its parent"
    )
    # A steer outside what the campaign permits is the babysit act, run to its origin, and a fork of that fork
    # lays its start over its parent's: steering nothing more, it still runs babysat, and its mint
    # stamps the intervention every answer it files is graded by.
    permitted = permitted_narrowing(stores, store.campaign(hop.campaign_id).root_cycle)
    steer = CycleStart(pipeline_overlay={"llm_only": {"model": STEERED}})
    babysat = (await world.fork(applied, 0, start=steer, budget=Budget(rounds=0))).hop
    assert _laid(stores, babysat).steers_outside(permitted), "an unpermitted steer forked clean"
    back = _operator_fork(stores, babysat, CycleStart())
    onward = _laid(stores, back)
    assert (onward.start_overlay, onward.steers_outside(permitted), onward.config.evaluator["objective"]) == (
        {"llm_only": {"model": STEERED}},
        True,
        criterion,
    ), "a fork of a babysat fork dropped what its line laid, or ran clean"
    for fork, babysit in ((applied, False), (babysat, True), (back, True)):
        index = store.load(fork, moment=None)
        assert index is not None and index.human_intervened is babysit, (
            f"{fork.cycle_id} runs {'babysat' if babysit else 'clean'}, its mint stamped otherwise"
        )
