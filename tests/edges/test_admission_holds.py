"""Admission's holds (`jobs/launcher/admission.py`, `jobs/registry.py`): a budget change, the served
cap, and two raises at once."""

import contextlib
import threading
import uuid
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root
from offline_world import Router
from rules.spend_values import _CELLS, _OPENED
from world import Shared, World

from edges.factories import booked, claimed, run_holding
from edges.spend_world import (
    _admitted,
    _armed,
    _at,
    _bill,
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
from promptpotter.application.jobs.launcher.admission import change_budget
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.served_dashboard import current_caps
from promptpotter.domain import money_admit
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.money_admit import job_hold
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import Hold, Release
from promptpotter.domain.spend import Budget, HeldBudget, SpendCount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ErrorCategory, PotterError


def _reserve_of(stores: Stores, job_id: str) -> Budget:
    return money_on(stores.charges.path).holds[job_id].bound


# The uncap arms over the round cap and token ceiling the changes before it moved.
@pytest.mark.usefixtures("run_bound")
def test_a_budget_change_leaves_the_axis_it_did_not_touch_alone(
    tmp_path: Path, offline: Router, built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling
) -> None:
    metered = _web_account("sub-9")
    minted = _minted(metered, offline)
    hop, campaign = minted.hop, minted.campaign
    assert campaign is not None, "a minted session names its campaign"
    registry = JobRegistry(metered.jobs_dir, capacity=lambda _live: 1)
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
    forked = JobRegistry(forker.jobs_dir, capacity=lambda _live: 1)
    forker.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    change_budget(Budget(usd=5.0), stores=forker, job_registry=forked, at=_at(forker, fork), sends=_CELLS)
    assert forker.campaigns.read_campaign_ceiling(_at(forker, fork).campaign).usd == pytest.approx(1.0), (
        "$1.00 allowance, $0.50 of it the campaign's own: its ceiling is the whole $1.00, which "
        "already counts that $0.50 — not $1.10 off a fork prefix counted twice"
    )
    assert _change_run_limits(CommandDispatcher(forker, forked), fork, Budget(rounds=4)).usd == pytest.approx(1.0), (
        "a fork armed its own ledger's ceiling, not the campaign's"
    )

    # A raise re-shares over every live cycle, never hands the whole to one: A runs at $1, B is
    # admitted at $3 beside it ($2), and the raise to $3 leaves A its $1.
    _, launch, share, _ = shared_ceiling
    pair = _line(world, 1, ran_24)
    _, held_a = launch(pair[0], 1.0)
    book_a = _armed(built_stores, pair[0], held_a)
    _, held_b = launch(pair[1], 3.0)
    _change_run_limits(CommandDispatcher(built_stores, shared_ceiling.shared), pair[0], Budget(usd=3.0))
    assert (book_a.allotment.usd, share(held_a), share(held_b)) == pytest.approx((1.0, 1.0, 2.0)), (
        "a raised ceiling handed one cycle what its sibling holds: the two may spend past it"
    )


@pytest.mark.usefixtures("run_bound")
def test_the_served_spend_cap_reads_the_count_its_books_stop_reads(tmp_path: Path, offline: Router) -> None:
    # A cap served short of its book's count halts a run on money no door showed.
    stores = _web_account("sub-9")
    hop = _minted(stores, offline).hop
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    with scoped(account=stores):
        _pay(ledger, 0.2, input_tokens=1_000, output_tokens=0)
    # A cell under its run's job billed with no price: its bound stays held.
    job, cell, bound = uuid.uuid4().hex, uuid.uuid4().hex, Budget(usd=0.3, tokens=0)
    for record in (
        Hold(
            hold_id=job,
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=1.0, tokens=0),
            resource=None,
            node=None,
            ledger=None,
        ),
        Hold(
            hold_id=cell,
            on="account",
            parent=job,
            key_source="host",
            bound=bound,
            resource="backend",
            node="cell",
            ledger=stores.charges.held_on(ledger.path),
        ),
        _bill(cell, None),
        Release(hold_id=job),
    ):
        booked(stores.charges, record)
    book = SpendBook(
        declared=Budget(),
        share=Budget(usd=0.5),
        charges=stores.charges,
        hold_id=job,
        headroom=Budget(),
        metered_on=ledger.path,
        meters=ceiling_meter(_at(stores, hop).campaign.declaration.purpose),
        opened=0.0,
    )
    assert book.exhausted() is ErrorCategory.SPEND_CEILING, "vacuous — the held bound never tipped it"
    spend = next(cap for cap in current_caps(stores, hop).caps if cap.axis == "usd")
    counted = book.count().counted.usd_amount
    assert counted > 0.2 and spend.used == pytest.approx(counted), (
        "the served cap read the bills alone, short of the priceless cell its book's stop counts"
    )

    # A live run's bench set-aside: billed, a priceless cell and the set-aside tip the cap together.
    benched = _web_account("sub-9b")
    hop = _minted(benched, offline).hop
    ledger = CycleEventLog.open(CycleDir(benched.campaigns.cycle_dir(hop)))
    with scoped(account=benched):
        _pay(ledger, 0.2, input_tokens=1_000, output_tokens=0)
    job, cell, bound = run_holding(benched, hop), uuid.uuid4().hex, Budget(usd=0.2, tokens=0)
    for record in (
        job_hold(job, Budget(usd=1.0, tokens=0), None),
        Hold(
            hold_id=cell,
            on="account",
            parent=job,
            key_source="host",
            bound=bound,
            resource="backend",
            node="cell",
            ledger=benched.charges.held_on(ledger.path),
        ),
        _bill(cell, None),
    ):
        booked(benched.charges, record)
    meters = ceiling_meter(_at(benched, hop).campaign.declaration.purpose)
    book = SpendBook(
        declared=Budget(),
        share=Budget(usd=0.5),
        charges=benched.charges,
        hold_id=job,
        headroom=Budget(),
        metered_on=ledger.path,
        meters=meters,
        opened=0.0,
    )
    assert book.exhausted() is None, "vacuous — the cap tipped before the set-aside"
    book.set_aside(0.1, 0, paid_by="host")
    assert book.exhausted() is ErrorCategory.SPEND_CEILING, "the set-aside never tipped the cap"

    def served() -> SpendCount:
        count = next(cap for cap in current_caps(benched, hop).caps if cap.axis == "usd").count
        assert count is not None, "a door served a live run's money cap with no count"
        return count

    for part in ("billed", "unreported", "set_aside", "out"):
        assert getattr(served(), part).usd_amount == pytest.approx(getattr(book.count(), part).usd_amount), (
            f"a door served the {part} short of the count the book stopped on"
        )
    book.release_aside()
    assert served().set_aside.usd_amount == 0 and book.exhausted() is None, "a released set-aside still binds"

    # A clamped cap reads the campaign's own spend, never one cycle's.
    clamped = _web_account("sub-6")
    root, sibling = _line(World(clamped, offline, tmp_path / "clamped"), 1)
    for at, usd in ((root, 0.2), (sibling, 0.3)):
        with scoped(account=clamped):
            on = CycleEventLog.open(CycleDir(clamped.campaigns.cycle_dir(at)))
            _pay(on, usd, input_tokens=1_000, output_tokens=0)
    clamped.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    _change_run_limits(CommandDispatcher(clamped, JobRegistry(clamped.jobs_dir, capacity=lambda _live: 1)), sibling, Budget(usd=5.0))  # fmt: skip
    spend = next(cap for cap in current_caps(clamped, sibling).caps if cap.axis == "usd")
    assert spend.used == pytest.approx(0.5) and spend.fill == pytest.approx(0.5), (
        "the campaign's cap was read against one cycle's spend, not the campaign's $0.50"
    )


def _two_admitted_runs(offline: Router) -> tuple[Stores, JobRegistry, list[CycleHop]]:
    """Two runs admitted at $0 reserve on one $0.30 coupon: the account, its registry, their hops."""
    racer = _web_account("sub-8")
    racer.charges.grant(Budget(usd=0.30), afresh=False, opened_at=_OPENED)
    racing = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 2)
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
