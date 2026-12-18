"""A fork of a line (`commands/` `fork_cycle`, `domain/fork.py`): what it carries of its parent."""

from typing import Any

import pytest
from world import Shared, World

from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.commands.launching import fork_laid
from promptpotter.application.jobs.launcher.opening import supersede_parent
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, permitted_narrowing
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CycleConfig
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fork import ConfigOverrides, ForkTrigger
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.infrastructure.store.stores import Stores


@pytest.mark.usefixtures("optimizing_memory")
def test_an_unmodified_fork_origin_inherits_the_branch_points_reading_and_an_edited_one_rescores(
    world: World, origin_forks: Shared
) -> None:
    stores, forks = world.adopt(origin_forks).stores, origin_forks.made

    def origin_answers(fork: CycleHop) -> set[str | None]:
        origin = closed_round(stores, fork, 0, forks.scorer, moment=None)
        assert origin is not None
        return {cell.facts.answer for cell in origin.rows(origin.election.ended_on)}

    assert forks.paid and origin_answers(forks.unmodified) == forks.paid, (
        "an unmodified fork origin rescored what its parent paid for"
    )
    assert origin_answers(forks.edited).isdisjoint(forks.paid), (
        "an edited fork origin inherited a measurement it never earned"
    )


def _operator_fork(stores: Stores, hop: CycleHop, steer: CycleStart, **asked: Any) -> CycleHop:
    """An operator's fork of *hop* at round 2 cut and taken, its *steer* parsed as the fork door
    parses it."""
    campaign = stores.campaigns.campaign(hop.campaign_id)
    payload = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=2, start=steer, **asked)
    fork = cut_operator_fork(stores, payload, fork_laid(stores, CampaignCycle(campaign, hop.cycle_id), payload)[0])
    supersede_parent(stores, fork)
    return fork


def _laid(stores: Stores, hop: CycleHop) -> CycleConfig:
    return cycle_config(stores, CampaignCycle(stores.campaigns.campaign(hop.campaign_id), hop.cycle_id))


# The steered forks cut from the applied scenario's fork, and from each other.
@pytest.mark.usefixtures("optimizing_memory")
def test_an_applied_scenario_forks_at_its_round_keeps_the_holdout_and_carries_its_criterion(
    world: World, line: Shared
) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    store = stores.campaigns
    criterion = "0.9 * accuracy + 0.1 * (1 - mean_latency_s)"
    scenario = CycleStart(config_overrides=ConfigOverrides(scoring=criterion))
    applied = _operator_fork(stores, hop, scenario, keep_rounds=True)
    index = store.load(applied, moment=None)
    assert index is not None and index.fork is not None
    assert index.fork.issued_by.id == str(stores.identity.user_id), "the fork names no issuer"
    assert drawn_partition(store, applied) == drawn_partition(store, hop), (
        "a redrawn holdout reads the fork's bench lift on rows its parent never held out"
    )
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
    scored = (_laid(stores, applied).config.scoring, _laid(stores, hop).config.scoring)
    assert scored[0] == criterion != scored[1], (
        "the scenario's criterion missed its fork, or wrote through to its parent"
    )
    # A steer outside what the campaign permits is the babysit act, and a fork of that fork lays
    # its start over its parent's: steering nothing more, it still runs babysat, and its mint
    # stamps the intervention every answer it files is graded by.
    permitted = permitted_narrowing(stores, store.campaign(hop.campaign_id).root_cycle)
    steer = CycleStart(pipeline_overlay={"llm_only": {"model": "x"}})
    babysat = _operator_fork(stores, applied, steer, keep_rounds=True)
    assert _laid(stores, babysat).steers_outside(permitted), "an unpermitted steer forked clean"
    back = _operator_fork(stores, babysat, CycleStart(), keep_rounds=True)
    onward = _laid(stores, back)
    assert (onward.start_overlay, onward.steers_outside(permitted), onward.config.scoring) == (
        {"llm_only": {"model": "x"}},
        True,
        criterion,
    ), "a fork of a babysat fork dropped what its line laid, or ran clean"
    for fork, babysit in ((applied, False), (babysat, True), (back, True)):
        index = store.load(fork, moment=None)
        assert index is not None and index.human_intervened is babysit, (
            f"{fork.cycle_id} runs {'babysat' if babysit else 'clean'}, its mint stamped otherwise"
        )
