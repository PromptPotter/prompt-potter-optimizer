"""A ceiling at admission (`jobs/launcher/admission.py`): forks and embedded runs admitted on
one ceiling."""

import asyncio
import contextlib
import threading
from pathlib import Path
from typing import Any

import pytest
from factories import cycle_result, fact_root, filed, filed_under, workspace
from offline_world import Router
from rules.spend_values import _CELLS, _OPENED
from world import Shared, World

from edges.factories import archive_row
from edges.spend_world import (
    _armed,
    _at,
    _budgeted,
    _change_run_limits,
    _line,
    _minted,
    _sent_on,
    _share_of,
    _SharedCeiling,
)
from promptpotter import connectors
from promptpotter.application.account import account_of
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_cycle, job_act
from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.head_to_head_price import optimizer_round_price
from promptpotter.application.jobs import interlock
from promptpotter.application.jobs.launcher import admission
from promptpotter.application.jobs.launcher.admission import admit_job, change_budget, request_jobs
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import laid_config
from promptpotter.application.scoring.sample_measurement import measured_cell_price
from promptpotter.config.paths import ADMISSION_LOCK
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.job import CampaignLaunch, LaunchMove
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.records.run_phase import Running, RunPhaseRecord
from promptpotter.domain.spend import Budget, HeldBudget
from promptpotter.domain.stop import CycleResult
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import take_lock, write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PotterError
from promptpotter.shared.identity import IdentityContext, TenantId, UserId


# Each fork is admitted what the forks launched before it left of the one ceiling.
def test_forks_launched_side_by_side_hold_one_ceiling_between_them(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    _, launch, share, bill = shared_ceiling
    root, fork_a, fork_b, _ = _line(world, 3, ran_24)
    bill(root, 0.25)
    _, held_a = launch(fork_a, 0.5)
    # The $0.25 and what the world billed the root's own run.
    spent = built_stores.campaigns.spend(root, LEDGER_SPEND).spend.total_used_usd
    assert share(held_a) == pytest.approx(0.5 - spent), "fork a was not admitted its ceiling less the spent"
    bill(fork_a, 0.125)
    _, held_b = launch(fork_b, 1.0)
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


def _forks_a_and_b_admitted(
    world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> tuple[CycleHop, CycleHop, Any, HeldBudget]:
    """Fork a admitted $0.50 beside the root's $0.25, fork b $1.00 beside both: (b, c, b's job, b's hold)."""
    _, launch, _, bill = shared_ceiling
    root, fork_a, fork_b, fork_c = _line(world, 3, ran_24)
    bill(root, 0.25)
    launch(fork_a, 0.5)
    bill(fork_a, 0.125)
    job_b, held_b = launch(fork_b, 1.0)
    return fork_b, fork_c, job_b, held_b


def test_a_third_fork_is_refused_while_its_siblings_hold_the_ceiling_whole(
    world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    _, fork_c, _, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        shared_ceiling.launch(fork_c, 1.0)


def test_a_fork_asked_between_its_siblings_declared_stop_and_that_siblings_end_is_admitted(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    # `cold/launch.spec.ts:34`: a run declares its stop before its exit closes its hold, and a fork asked between
    # read the stopped line's unspent share as held.
    shared, launch, share, _ = shared_ceiling
    fork_b, fork_c, job_b, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)
    shared.move(job_b.job_id, LaunchMove.START)
    built_stores.campaigns.append(fork_b, RunPhaseRecord(state=Running()))
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        launch(fork_c, 1.0)
    built_stores.campaigns.declare_stop(fork_b, RunPhaseRecord.stop(StopReason.ROUNDS_BUDGET))
    assert shared.in_flight(shared.known(job_b.job_id)), "vacuous: the stopped sibling's job ended"
    _, held_c = launch(fork_c, 1.0)
    assert share(held_c) == pytest.approx(0.5), (
        "$1.00 ceiling, $0.375 spent, fork a holding $0.125 more: fork c may reach what stopped fork b held"
    )


def test_an_admitted_fork_holds_its_share_against_a_sibling_admitted_before_its_run_opens(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    shared, launch, share, bill = shared_ceiling
    root, fork_a = _line(world, 1, ran_24)
    bill(root, 0.25)
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id, budget=Budget(usd=0.5))

    async def stood() -> HeldBudget:
        # Asked at the door and held by its act, its run never started.
        call = CommandCall(asked, door=Door.HOST, here=True)
        (job,) = (await CommandDispatcher(built_stores, shared).answer(fork_cycle, call)).result.launches
        opening = Opening.of(built_stores, job.job_id)
        async with job_act()(opening):
            return opening.granted

    held = asyncio.run(stood())
    _, sibling = launch(fork_a, 1.0)
    spent = built_stores.campaigns.spend(root, LEDGER_SPEND).spend.total_used_usd
    assert share(sibling) == pytest.approx(1.0 - spent - held.share.usd_amount), (
        "a sibling admitted after a fork's admission spends the fork's share: two cycles, two ceilings"
    )


def test_a_fork_arms_its_campaigns_ceiling_which_the_launch_that_moved_it_wrote_on_the_root(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    fork_b, _, _, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)
    dispatcher = CommandDispatcher(built_stores, shared_ceiling.shared)
    armed = _change_run_limits(dispatcher, fork_b, Budget(rounds=4))
    assert armed.usd == pytest.approx(1.0), "a fork armed its own ledger's ceiling, not the campaign's"


# An embedded run holds a share through the same admission, and never a machine slot.
def test_an_embedded_run_holds_a_share_at_admission_and_gives_it_back_at_its_exit(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    shared = shared_ceiling.shared
    _, fork_c, job_b, _ = _forks_a_and_b_admitted(world, ran_24, shared_ceiling)

    async def held_embedded(held: HeldBudget) -> tuple[None, CycleResult]:
        assert held.admitted.usd == pytest.approx(1.0)
        holder = built_stores.campaigns.holder(fork_c)
        run = None if holder is None else holder.run
        assert run is not None and _share_of(built_stores, run).usd == pytest.approx(0.5), (
            "an embedded run held no share, or another one"
        )
        assert fork_c not in {j.hop for j in shared.list_running()}, (
            "an embedded run took a machine slot to carry its share"
        )
        return None, cycle_result([], None, [])

    def admit_embedded(opening: Opening) -> HeldBudget:
        at = _at(built_stores, fork_c)
        declared, armed = _budgeted(Budget(usd=1.0)).optimization.budget, built_stores.campaigns.armed_budget(at)
        ask = LaunchAsk(at, at.campaign, declared, _CELLS, armed=armed)
        return admit_job(ask, opening)

    async def embedded() -> None:
        holder = CampaignLaunch("ds1", slot="host")
        (opening,) = await asyncio.to_thread(
            request_jobs, stores=built_stores, job_registry=shared, holder=holder, hop=fork_c
        )
        async with contextlib.AsyncExitStack() as closing:
            closing.push_async_exit(opening)
            held = await asyncio.to_thread(admit_embedded, opening)
            await held_embedded(held)

    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        asyncio.run(embedded())
    shared.release(job_b.job_id)
    asyncio.run(embedded())
    assert built_stores.campaigns.holder(fork_c) is None, "an embedded run kept its share past its exit"


# The money-axis refusals read the pair's cycles while they live.
def test_a_raised_ceiling_is_reshared_over_every_live_cycle_never_handed_whole_to_one(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    shared, launch, share, _ = shared_ceiling
    # A runs at $1, B is admitted at $3 beside it ($2), and the raise to $3 leaves A its $1.
    usd = 0.125
    eighth = SendBound(input_tokens=0, output_tokens=0, usd=usd)
    *pair, pair_c, unminted = _line(world, 3, ran_24)
    job_a, held_a = launch(pair[0], 1.0)
    book_a = _armed(built_stores, pair[0], held_a)
    job_b6, held_b6 = launch(pair[1], 3.0)
    assert (share(held_a), share(held_b6)) == pytest.approx((1.0, 2.0)), (
        "two live cycles were admitted more than their campaign's ceiling between them"
    )
    _change_run_limits(CommandDispatcher(built_stores, shared), pair[0], Budget(usd=3.0))
    assert (book_a.allotment.usd, share(held_a), share(held_b6)) == pytest.approx((1.0, 1.0, 2.0)), (
        "a raised ceiling handed one cycle what its sibling holds: the two may spend past it"
    )
    # A's $1 less what its cycle already counts.
    count = book_a.count()
    room = 1.0 - count.counted.usd_amount - count.out.usd_amount
    assert book_a.fits(eighth, paid_by="host") == int(room // usd), (
        f"A's live book binds on another share than it holds: {count}"
    )
    # One campaign's money axis binds every live cycle or none, whichever arrived first.
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_unshared"):
        launch(unminted, None)
    for job in (job_a, job_b6):
        shared.release(job.job_id)
    open_c, _ = launch(pair_c, None)
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_unshared"):
        launch(unminted, 1.0)
    shared.release(open_c.job_id)


def _raise_ceiling(stores: Stores, registry: JobRegistry, at: CycleHop, usd: float) -> None:
    change_budget(Budget(usd=usd), stores=stores, job_registry=registry, at=_at(stores, at), sends=())


def _campaign_jobs(stores: Stores, registry: JobRegistry, campaign_id: str) -> list[Any]:
    return [
        job
        for job in registry.list_holding_spend()
        if job.landed_on(stores.campaigns.workspace, campaign_id) is not None
    ]


def test_a_launch_landing_mid_reshare_waits_it_out(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    shared, launch, _, _ = shared_ceiling
    # A holds $1 of $1 while a raise to $3 re-shares; B, launching at $3 meanwhile, is admitted
    # on the shares as moved, never on a torn split.
    race = _line(world, 1, ran_24)
    camp = race[0].campaign_id
    launch(race[0], 1.0)
    resharing, b_at_gate, go = threading.Event(), threading.Event(), threading.Event()
    share_of, gate = admission.campaign_share, shared.admission_gate
    landed: list[object] = []

    def paused_share(*args: Any) -> Any:
        if threading.current_thread() is raiser and not resharing.is_set():
            resharing.set()
            go.wait(timeout=60)
        return share_of(*args)

    def watched_gate() -> Any:
        if threading.current_thread() is launcher:
            b_at_gate.set()
        return gate()

    def launch_b() -> None:
        try:
            landed.append(launch(race[1], 3.0))
        except PotterError as exc:
            landed.append(exc)

    raiser = threading.Thread(target=_raise_ceiling, args=(built_stores, shared, race[0], 3.0))
    launcher = threading.Thread(target=launch_b)
    with monkeypatch.context() as patched:
        patched.setattr(admission, "campaign_share", paused_share)
        patched.setattr(shared, "admission_gate", watched_gate)
        raiser.start()
        assert resharing.wait(timeout=60), "the raise never reached its re-share"
        launcher.start()
        assert b_at_gate.wait(timeout=60), "the launch never reached the admission gate"
        go.set()
        raiser.join(timeout=60)
        launcher.join(timeout=60)
    racing = [_share_of(built_stores, job).usd or 0.0 for job in _campaign_jobs(built_stores, shared, camp)]
    assert landed and sum(racing) <= 3.0 + 1e-9, (
        f"shares {racing} of a $3 ceiling: a launch admitted mid-reshare overcommitted it"
    )
    for job in _campaign_jobs(built_stores, shared, camp):
        shared.release(job.job_id)


def test_a_ceiling_its_campaign_has_spent_admits_nothing(
    world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    _, launch, _, bill = shared_ceiling
    race = _line(world, 1, ran_24)
    bill(race[0], 3.0)
    with pytest.raises(PotterError, check=lambda e: e.code == "campaign_ceiling_held"):
        launch(race[1], 3.0)


def test_a_job_retargeted_mid_stamp_is_never_overwritten_by_the_runs_stale_copy(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, shared_ceiling: _SharedCeiling
) -> None:
    # A job file has one writer at a time (bl5.B2).
    shared, _, _, _ = shared_ceiling
    race = [CycleHop(campaign_id="camp-8", cycle_id=f"cycle_race000{n}") for n in (1, 2)]
    stamped = shared.create(
        user_id="u-stamp",
        principal_id="u-stamp",
        workspace=built_stores.campaigns.workspace,
        hop=race[1],
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    shared.move(stamped.job_id, LaunchMove.ADMIT)
    api = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 4)
    read_job = shared.get
    retarget = threading.Thread(target=api.move, args=(stamped.job_id, LaunchMove.LAND), kwargs={"hop": race[0]})

    def read_then_moved(job_id: str) -> Any:
        job = read_job(job_id)
        # Another process's stamp, asked mid-stamp: it waits on the gate, never refused.
        retarget.start()
        return job

    with monkeypatch.context() as patched:
        patched.setattr(shared, "get", read_then_moved)
        shared.move(stamped.job_id, LaunchMove.START)
    retarget.join()
    after = shared.get(stamped.job_id)
    assert after is not None and after.hop == race[0], (
        "a job retargeted mid-stamp was overwritten by the run's stale job file"
    )
    assert after.started_at is not None
    shared.release(stamped.job_id)


def test_a_busy_admission_gate_refuses_a_launch_and_never_a_running_jobs_stamp(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    # A paid cell 11 minutes in died on a gate four launches had made busy (gate-hold).
    jobs = tmp_path / "jobs"
    payer = account_of(built_stores)
    running = JobRegistry(jobs, capacity=lambda _live: 4).create(
        user_id=payer.user_id,
        principal_id=payer.user_id,
        workspace=built_stores.campaigns.workspace,
        hop=None,
        holder=CampaignLaunch("ds1", slot="host"),
    )
    JobRegistry(jobs, capacity=lambda _live: 4).move(running.job_id, LaunchMove.ADMIT)
    waiting = threading.Event()
    raised: list[BaseException] = []

    def asked_then_taken(path: Path, *, wait_s: float) -> Any:
        # The holder lets go only once the stamp has asked the held gate: refused, or waiting.
        lock = take_lock(path, wait_s=0.0)
        waiting.set()
        return take_lock(path, wait_s=wait_s) if lock is None and wait_s > 0.0 else lock

    def started() -> None:
        try:
            JobRegistry(jobs, capacity=lambda _live: 4).move(running.job_id, LaunchMove.START)
        except BaseException as exc:  # noqa: BLE001
            raised.append(exc)

    monkeypatch.setattr(interlock, "LOCK_TIMEOUT", 0.0)
    # Another process's hold is the OS lock's alone: this process's registries share one gate and nest in it.
    with contextlib.ExitStack() as other_process:
        held = take_lock(jobs / ADMISSION_LOCK, wait_s=0.0)
        assert held is not None
        other_process.callback(held.release)
        with pytest.raises(PotterError, check=lambda e: e.code == "admission_gate_stuck") as refused:
            request_jobs(
                stores=built_stores,
                job_registry=JobRegistry(jobs, capacity=lambda _live: 4),
                holder=CampaignLaunch("ds1", slot="machine"),
            )
        assert refused.value.code == "admission_gate_stuck"
        monkeypatch.setattr(interlock, "take_lock", asked_then_taken)
        stamp = threading.Thread(target=started)
        stamp.start()
        waiting.wait()
    stamp.join()
    after = JobRegistry(jobs, capacity=lambda _live: 4).get(running.job_id)
    assert not raised and after is not None and after.started_at is not None, (
        f"a running job's stamp was refused by a busy gate: {raised}"
    )


def test_sharing_divides_the_campaigns_ceiling_never_what_the_account_admits(
    tmp_path: Path, offline: Router, shared_ceiling: _SharedCeiling
) -> None:
    # A $10 campaign that has spent $3 shares the $7 left; its account binds through the reserve.
    shared, _, _, _ = shared_ceiling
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


def _archived_cell(stores: Stores, bank: Any) -> Any:
    """X's cells archived at $0.001 and $0.003 beside Y's at $1.00: the price of X's pipeline."""
    for model, usd, seconds, rows in (
        ("X", 0.001, 1.0, slice(0, 3)),
        ("X", 0.003, 3.0, slice(3, 6)),
        ("Y", 1.0, 99.0, slice(0, 3)),
    ):
        steps = {"step_tokens": {"llm_only": {"input": 1, "output": 1, "cost_usd": usd}}}
        filed(
            stores.archive,
            [
                archive_row(s.query, pipeline_data={**steps, "step_timings": {"llm_only": seconds}})
                for s in bank.bank.samples[rows]
            ],
            filed_under([("llm_only", NodeCall(model=model))], bank.bank.dataset_hash),
        )
    on = [("llm_only", {"model": "X"})]
    return measured_cell_price(bank.store, bank.bank.dataset_hash, PipelineParams().with_nodes(dict(on)))


def _billed_optimizer(stores: Stores, hop: CycleHop) -> Any:
    """The origin's init at $0.50, two rounds at $0.02 and $0.04, one that called it for free."""
    for usd, at in ((0.5, None), (0.02, 1), (0.04, 2), (0.0, 3)):
        _sent_on(stores, CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop))), usd, round=at)
    return optimizer_round_price(stores, stores.campaigns.campaign(hop.campaign_id).treatment.digest)


def _planned_arms(stores: Stores) -> tuple[HeadToHeadPlan, list[Any], list[Any]]:
    """The plan's heads, each arm's laid config, and the budget point each was minted on."""
    write_yaml(
        stores.tenant_datasets.dataset_dir("ds1") / DEFINITION_FILE,
        {
            "pipeline": {"connector": "termnorm"},
            "campaign": {"sp_budget_origin": 20, "optimization": {"degradation_threshold": 0.4}},
        },
    )
    plan = HeadToHeadPlan.model_validate(
        {
            "head_to_head_id": "plan",
            "dataset_name": "ds1",
            "arms": {"potter": {"optimizer": "potter"}, "capo": {"optimizer": "capo"}},
            "replicates": 2,
            "budgets": {"under": {"usd": 0.05}, "over": {"usd": 1.2, "rounds": 2}},
        }
    )
    on_disk = ConfigLayers.of(offered_dataset(stores, "ds1"), None)
    configs = [
        laid_config(
            stores,
            on_disk.over(head.head_to_head.declared_optimization(arm)),
            connector=connectors.CONNECTORS.get("termnorm"),
            schema=None,
        )[0]
        for head in plan.heads()
        for arm in head.head_to_head.arms
    ]
    return plan, configs, [point for point in plan.budgets.values() for _ in range(4)]


def test_a_cell_is_priced_at_its_archived_rows_of_its_own_model(built_stores: Stores, offline: Router) -> None:
    cell = _archived_cell(built_stores, _minted(built_stores, offline))
    assert cell is not None and (cell.usd, cell.seconds, cell.cells) == pytest.approx((0.002, 2.0, 6)), (
        "a cell was priced off another model's rows, or off fewer than the archive holds"
    )


def test_an_optimizers_round_is_priced_at_the_rounds_that_billed_it(built_stores: Stores, offline: Router) -> None:
    held = _billed_optimizer(built_stores, _minted(built_stores, offline).hop)
    assert held is not None and (held.usd, held.rounds) == pytest.approx((0.03, 2)), (
        "a round's optimizer price counted the origin's init, or a round that called it for free"
    )


def test_a_planned_head_to_heads_arms_are_minted_on_their_budget_points(built_stores: Stores) -> None:
    _, configs, points = _planned_arms(built_stores)
    assert all(c.optimization.budget.only(point.named) == point for c, point in zip(configs, points, strict=True)), (
        "an arm was minted on another budget than its point's"
    )
