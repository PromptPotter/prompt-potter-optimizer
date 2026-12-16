"""A ceiling at admission (`jobs/launcher/admission.py`): forks and embedded runs admitted on
one ceiling."""

import asyncio
import contextlib
from pathlib import Path
from typing import Any

import pytest
from factories import workspace
from offline_world import Router
from rules.spend_values import _CELLS, _OPENED
from world import Shared, World

from edges.spend_world import _armed, _at, _budgeted, _line, _sent_on, _share_of, _SharedCeiling
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_cycle, job_act
from promptpotter.application.jobs.launcher.admission import admit_job, request_jobs
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.spend import Budget, HeldBudget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PotterError
from promptpotter.shared.identity import IdentityContext, TenantId, UserId


# Each fork is admitted what the forks launched before it left of the one ceiling.
def test_forks_launched_side_by_side_hold_one_ceiling_between_them(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling, tmp_path: Path, offline: Router
) -> None:
    shared, launch, share, bill = shared_ceiling
    root, fork_a, fork_b, fork_c = _line(world, 3, ran_24)
    bill(root, 0.25)
    job_a, held_a = launch(fork_a, 0.5)
    # The $0.25 and what the world billed the root's own run.
    spent = built_stores.campaigns.spend(root, LEDGER_SPEND).spend.total_used_usd
    assert share(held_a) == pytest.approx(0.5 - spent), "fork a was not admitted its ceiling less the spent"
    bill(fork_a, 0.125)
    job_b, held_b = launch(fork_b, 1.0)
    assert share(held_b) == pytest.approx(0.5), (
        "$1.00 ceiling, $0.375 spent, fork a holding $0.125 more: fork b may reach $0.50 — no "
        "more, and its own spend counted once"
    )
    assert share(held_a) == pytest.approx(0.5 - spent), (
        "fork b's launch raised the campaign's ceiling and handed fork a fork b's money"
    )
    beside = _armed(built_stores, fork_b, held_b)
    eighth = SendBound(input_tokens=0, output_tokens=0, usd=0.125)
    assert beside.fits(eighth, paid_by="host") == 4, (
        "fork b's book spends what fork a still holds: two forks, two ceilings"
    )
    # A third fork is refused while its siblings hold the ceiling whole.
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        launch(fork_c, 1.0)

    # An embedded run holds a share through the same admission (holder slot `host`), never a machine slot.
    async def embedded() -> None:
        (opening,) = await asyncio.to_thread(
            request_jobs,
            stores=built_stores,
            job_registry=shared,
            holder=CampaignLaunch("ds1", slot="host"),
            hop=fork_c,
        )
        async with contextlib.AsyncExitStack() as closing:
            closing.push_async_exit(opening)
            at = _at(built_stores, fork_c)
            declared, armed = _budgeted(Budget(usd=1.0)).optimization.budget, built_stores.campaigns.armed_budget(at)
            ask = LaunchAsk(at, at.campaign, declared, _CELLS, armed=armed)
            held = await asyncio.to_thread(admit_job, ask, opening)
            assert held.admitted.usd == pytest.approx(1.0)
            holder = built_stores.campaigns.holder(fork_c)
            run = None if holder is None else holder.run
            assert run is not None and _share_of(built_stores, run).usd == pytest.approx(0.5), (
                "an embedded run held no share, or another one"
            )
            assert fork_c not in {j.hop for j in shared.list_running()}, (
                "an embedded run took a machine slot to carry its share"
            )

    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        asyncio.run(embedded())
    shared.release(job_b.job_id)
    asyncio.run(embedded())

    # A fork asked at the door holds its share from its act, before its run opens.
    shared.release(job_a.job_id)
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id, budget=Budget(usd=0.5))

    async def stood() -> tuple[Any, HeldBudget]:
        call = CommandCall(asked, door=Door.HOST, here=True)
        (job,) = (await CommandDispatcher(built_stores, shared).answer(fork_cycle, call)).result.launches
        opening = Opening.of(built_stores, job.job_id)
        async with job_act()(opening):
            return job, opening.granted

    door_job, held = asyncio.run(stood())
    sibling_job, sibling = launch(fork_c, 1.0)
    assert share(sibling) == pytest.approx(1.0 - spent - 0.125 - held.share.usd_amount), (
        "a sibling admitted after a fork's admission spends the fork's share: two cycles, two ceilings"
    )
    for job in (door_job, sibling_job):
        shared.release(job.job_id)
    # A ceiling its campaign has spent admits nothing.
    bill(root, 1.0)
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        launch(fork_c, 1.0)

    # A $10 campaign that has spent $3 shares the $7 left; its account binds through the reserve.
    delegate = workspace(
        IdentityContext(
            user_id=UserId("sub-d"),
            tenant_id=TenantId("sub-d"),
            capabilities=frozenset({"campaign.create", "campaign.run"}),
        )
    )
    spender, claimed = _line(World(delegate, offline, tmp_path / "delegate"), 1)
    delegate.charges.grant(Budget(usd=50.0, tokens=50_000), afresh=False, opened_at=_OPENED)
    _sent_on(delegate, CycleEventLog.open(CycleDir(delegate.campaigns.cycle_dir(spender))), 3.0)
    at = _at(delegate, claimed)
    ask = LaunchAsk(at, at.campaign, Budget(usd=10.0), _CELLS, requested=Budget(usd=10.0))
    holder = CampaignLaunch("ds1", slot="machine")
    (claim,) = request_jobs(stores=delegate, job_registry=shared, holder=holder, hop=claimed, asks=(ask,)).jobs
    claim_held = shared.get(claim.job_id)
    assert claim_held is not None and _share_of(delegate, claim_held).usd == pytest.approx(7.0), (
        "a share was cut from its account's claim, not the campaign's $7 left"
    )
    shared.release(claim.job_id)
