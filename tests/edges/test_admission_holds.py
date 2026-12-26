"""Admission's holds (`jobs/launcher/admission.py`, `jobs/registry.py`): a budget change, and two raises
at once."""

import contextlib
import threading
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root
from offline_world import Router
from rules.spend_values import _CELLS
from world import Shared, World

from edges.factories import claimed
from edges.spend_world import (
    _admitted,
    _armed,
    _at,
    _change_run_limits,
    _line,
    _minted,
    _pay,
    _sent_on,
    _share_of,
    _SharedCeiling,
    _stopped_on,
    _web_account,
)
from promptpotter.application.commands.dispatcher import CommandDispatcher
from promptpotter.application.jobs.launcher import admission
from promptpotter.application.jobs.launcher.admission import change_budget, request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain import money_admit
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.job import CampaignLaunch, Job
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import Hold
from promptpotter.domain.spend import Amount, Budget, HeldBudget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.run_scope import held, scoped
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PotterError


def _reserve_of(stores: Stores, job_id: str) -> Budget:
    return money_on(stores.charges.path).holds[job_id].bound


def _launched(account: Stores, jobs: JobRegistry, hop: CycleHop, ceiling: float) -> Job:
    at, asked = _at(account, hop), Budget(usd=ceiling)
    ask = LaunchAsk(at, at.campaign, asked, _CELLS, requested=asked)
    holder = CampaignLaunch("ds1", slot="machine")
    (job,) = request_jobs(stores=account, job_registry=jobs, holder=holder, hop=hop, asks=(ask,)).jobs
    return job


# The coupon's room leaves a cycle's earlier draw out already, so a job's reserve counts its own draw alone; that draw
# stays spent of the `2 x` its ceiling reserves, the one bound of a comparison's grading.
def test_a_relaunch_can_send_what_its_ceiling_and_its_account_have_left(
    shared_ceiling: _SharedCeiling, tmp_path: Path, offline: Router
) -> None:
    for n, (coupon, drew, ceiling, reserves) in enumerate(((1.0, 0.30, 0.90, 0.70), (5.0, 1.50, 2.00, 2.50))):
        account = _web_account(f"sub-again-{n}")
        (cycle,) = _line(World(account, offline, tmp_path / f"again-{n}"), 0)
        account.charges.grant(Budget(usd=coupon, tokens=50_000_000), afresh=False)
        _sent_on(account, CycleEventLog.open(CycleDir(account.campaigns.cycle_dir(cycle))), drew)
        job = _launched(account, shared_ceiling.shared, cycle, ceiling)
        book = SpendBook(
            charges=account.charges,
            hold_id=job.job_id,
            metered_on=account.campaigns.ledger(cycle),
            meters="bill",
            share=_share_of(account, job),
        )
        bounds = ((book.allotment, book.count()), (book.reserve, book.count(host=True)))
        left = min(held(bound.less(count.counted), Amount).usd for bound, count in bounds)
        assert book.reserve.usd == pytest.approx(reserves) and left == pytest.approx(ceiling - drew), (
            f"after ${drew} on its cycle a relaunch at ${ceiling} reserves ${book.reserve.usd} and can send ${left}"
        )
        shared_ceiling.shared.release(job.job_id)


# Two live runs on a $1 coupon, a $0.40 call of the first one out: raising their ceiling divides the $0.60 left.
def test_a_raised_ceiling_divides_what_the_calls_out_leave_of_the_coupon(
    shared_ceiling: _SharedCeiling, tmp_path: Path, offline: Router
) -> None:
    account, shared = _web_account("sub-out"), shared_ceiling.shared
    hops = _line(World(account, offline, tmp_path / "out"), 1)
    account.charges.grant(Budget(usd=1.0, tokens=50_000_000), afresh=False)
    jobs = [_launched(account, shared, hop, ceiling) for hop, ceiling in zip(hops, (0.1, 0.4), strict=True)]
    ledger = account.charges.held_on(account.campaigns.ledger(hops[0]))
    out = Hold(
        hold_id="out",
        on="account",
        parent=jobs[0].job_id,
        key_source="host",
        bound=Budget(usd=0.40, tokens=0),
        resource="backend",
        node="cell",
        ledger=ledger,
    )
    account.charges.file(out)
    change_budget(Budget(usd=3.0), stores=account, job_registry=shared, at=_at(account, hops[0]), sends=_CELLS)
    first, second = (_reserve_of(account, job.job_id).usd or 0.0 for job in jobs)
    assert first >= 0.40 and first + second == pytest.approx(1.0), (
        f"reserves of ${first:.2f} and ${second:.2f} stand on a $1 coupon with $0.40 of the first run's out"
    )


# The uncap arms over the round cap and token ceiling the changes before it moved.
@pytest.mark.usefixtures("run_bound")
def test_a_budget_change_leaves_the_axis_it_did_not_touch_alone(tmp_path: Path, offline: Router) -> None:
    metered = _web_account("sub-9")
    minted = _minted(metered, offline)
    hop, campaign = minted.hop, minted.campaign
    assert campaign is not None, "a minted session names its campaign"
    registry = JobRegistry(metered.jobs_dir, capacity=1)
    job = registry.request_slot(
        user_id="sub-9",
        principal_id="sub-9",
        workspace=metered.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=hop,
    )
    assert job.holds_slot, "an empty box must hand out a slot, not a place in line"
    _admitted(metered, registry, job.job_id, Budget(usd=0.30, tokens=5_000_000))
    claimed(metered, hop, job.job_id, Budget(usd=0.15, tokens=2_500_000))
    dispatcher = CommandDispatcher(metered, registry)
    _change_run_limits(dispatcher, hop, Budget(rounds=3))
    _change_run_limits(dispatcher, hop, Budget(tokens=1_000))
    held = registry.get(job.job_id)
    assert held is not None and _reserve_of(metered, job.job_id) == Budget(usd=0.30, tokens=2_000), (
        "the untouched USD reservation was released, or the token one did not move with its "
        "ceiling: as much again for the calls out"
    )
    assert _share_of(metered, held) == Budget(usd=0.15, tokens=1_000), (
        "the moved token ceiling was not re-shared, or the untouched USD share moved with it"
    )
    standing = metered.campaigns.read_standing_budget(hop)
    assert standing.budget == Budget(rounds=3), (
        "the standing record is written WHOLE: a spend move must carry the round cap it did not touch"
    )
    assert metered.campaigns.read_campaign_ceiling(campaign) == Budget(tokens=1_000), (
        "a money ceiling landed on one cycle, not the campaign every cycle shares"
    )
    # The running book its token ceiling stops, which the USD uncap below must leave standing.
    _sent_on(metered, CycleEventLog.open(CycleDir(metered.campaigns.cycle_dir(hop))), 0.01, input_tokens=2_000)
    tokens_held = Budget(usd=0.15, tokens=1_000)
    caps = HeldBudget(admitted=tokens_held, standing=Budget(), job_id=job.job_id, share=tokens_held, step_rounds=None)
    running = _armed(metered, hop, caps)
    assert _stopped_on(running) is StopReason.TOKEN_BUDGET, "vacuous: the token ceiling bound nothing"
    # An UNCAP lifts the campaign's ceiling; the account still binds it through the reservation.
    armed = _change_run_limits(dispatcher, hop, Budget(usd=UNBOUNDED))
    assert armed == Budget(usd=UNBOUNDED, tokens=1_000, rounds=3), (
        "the armed ceiling is not what a stop fires at: the campaign's money and the cycle's own"
    )
    lifted, held = (metered.campaigns.read_campaign_ceiling(campaign), registry.get(job.job_id))
    assert lifted == Budget(usd=UNBOUNDED, tokens=1_000), (
        "an uncapped campaign ceiling was stored as the account's headroom"
    )
    assert held is not None and _share_of(metered, held).usd is None, "an uncap became a bounded share"
    assert _reserve_of(metered, job.job_id).usd is not None, "an uncap left the account nothing held back for the run"
    assert _stopped_on(running) is StopReason.TOKEN_BUDGET, "a USD raise lifted the running book's token ceiling"

    # A fork's walked prefix counts once against its campaign's ceiling, and what the parent billed
    # past the cut counts too; the fork then arms its campaign's ceiling, never its own ledger's.
    forker = _web_account("sub-7")
    root, fork = _line(World(forker, offline, tmp_path / "forker"), 1)
    for at, usd in ((root, 0.2), (fork, 0.3)):
        with scoped(account=forker):
            _pay(CycleEventLog.open(CycleDir(forker.campaigns.cycle_dir(at))), usd, input_tokens=1_000, output_tokens=0)
    forked = JobRegistry(forker.jobs_dir, capacity=1)
    forker.charges.grant(Budget(usd=1.0), afresh=False)
    change_budget(Budget(usd=5.0), stores=forker, job_registry=forked, at=_at(forker, fork), sends=_CELLS)
    assert forker.campaigns.read_campaign_ceiling(_at(forker, fork).campaign).usd == pytest.approx(1.0), (
        "$1.00 allowance, $0.50 of it the campaign's own: its ceiling is the whole $1.00, which "
        "already counts that $0.50 — not $1.10 off a fork prefix counted twice"
    )
    assert _change_run_limits(CommandDispatcher(forker, forked), fork, Budget(rounds=4)).usd == pytest.approx(1.0), (
        "a fork armed its own ledger's ceiling, not the campaign's"
    )


def _two_admitted_runs(offline: Router) -> tuple[Stores, JobRegistry, list[CycleHop]]:
    """Two runs admitted at $0 reserve on one $0.30 coupon: the account, its registry, their hops."""
    racer = _web_account("sub-8")
    racer.charges.grant(Budget(usd=0.30), afresh=False)
    racing = JobRegistry(fact_root().jobs_dir, capacity=2)
    raced = [_minted(racer, offline).hop for _ in range(2)]
    for racing_hop in raced:
        held_job = racing.request_slot(
            user_id="sub-8",
            principal_id="sub-8",
            workspace=racer.campaigns.workspace,
            holder=CampaignLaunch("ds1", slot="machine"),
            hop=racing_hop,
        )
        _admitted(racer, racing, held_job.job_id, Budget(usd=0.0))
        claimed(racer, racing_hop, held_job.job_id, Budget(usd=0.0))
    return racer, racing, raced


@pytest.mark.usefixtures("run_bound")
def test_of_two_set_limits_raises_the_second_reads_the_wallet_after_the_firsts_reserve(
    monkeypatch: pytest.MonkeyPatch,
    offline: Router,
    built_stores: Stores,
    world: World,
    ran_24: Shared,
    shared_ceiling: _SharedCeiling,
) -> None:
    # Set-limits is an admission, so the reserves stand within the face.
    racer, racing, raced = _two_admitted_runs(offline)
    first_read, second_at_gate, go = threading.Event(), threading.Event(), threading.Event()
    wallet_of, gate_of = money_admit.wallet_on, racing.admission_gate

    def paused_wallet(*args: Any, **kwargs: Any) -> Any:
        read = wallet_of(*args, **kwargs)
        if threading.current_thread() is first and not first_read.is_set():
            first_read.set()
            go.wait(timeout=60)
        return read

    def watched_racing_gate() -> Any:
        if threading.current_thread() is second:
            second_at_gate.set()
        return gate_of()

    def raise_on(at: CycleHop) -> None:
        with contextlib.suppress(PotterError):
            change_budget(Budget(usd=0.20), stores=racer, job_registry=racing, at=_at(racer, at), sends=_CELLS)

    first = threading.Thread(target=raise_on, args=(raced[0],))
    second = threading.Thread(target=raise_on, args=(raced[1],))
    with monkeypatch.context() as patched:
        patched.setattr(admission, "wallet_on", paused_wallet)
        patched.setattr(racing, "admission_gate", watched_racing_gate)
        first.start()
        assert first_read.wait(timeout=60), "the first raise never read the wallet"
        second.start()
        assert second_at_gate.wait(timeout=60), "the second raise never reached the gate"
        go.set()
        first.join(timeout=60)
        second.join(timeout=60)
    reserved = sum(_reserve_of(racer, job.job_id).usd or 0.0 for job in racing.list_holding_spend(user_id="sub-8"))
    assert reserved <= 0.30 + 1e-9, (
        f"two set-limits reserved ${reserved:.2f} on a $0.30 coupon: the second read the wallet "
        "before the first's reserve landed"
    )

    # A raise, then a launch: A holds $1 of $1 while a raise to $3 re-shares; B, launching at $3
    # meanwhile, is admitted on the shares as moved, never on a torn split.
    shared, launch, _, _ = shared_ceiling
    race = _line(world, 1, ran_24)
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

    def raise_ceiling() -> None:
        at = _at(built_stores, race[0])
        change_budget(Budget(usd=3.0), stores=built_stores, job_registry=shared, at=at, sends=())

    def launch_b() -> None:
        try:
            landed.append(launch(race[1], 3.0))
        except PotterError as exc:
            landed.append(exc)

    raiser = threading.Thread(target=raise_ceiling)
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
    live = [
        job
        for job in shared.list_holding_spend()
        if job.landed_on(built_stores.campaigns.workspace, race[0].campaign_id) is not None
    ]
    racing_shares = [_share_of(built_stores, job).usd or 0.0 for job in live]
    assert landed and sum(racing_shares) <= 3.0 + 1e-9, (
        f"shares {racing_shares} of a $3 ceiling: a launch admitted mid-reshare overcommitted it"
    )
    for job in live:
        shared.release(job.job_id)
