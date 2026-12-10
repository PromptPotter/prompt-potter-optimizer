"""Admission's holds (`jobs/launcher/admission.py`, `jobs/registry.py`): headroom, siblings and
dead jobs."""

import contextlib
import threading
import time
import uuid
from pathlib import Path
from typing import Any

import pytest
from offline_world import Router
from rules.spend_values import _CELLS, _OPENED
from world import World

from edges.factories import booked, claimed, run_holding
from edges.spend_world import (
    _OWN_ONLY,
    _UNPRICED_CELLS,
    _admitted,
    _asked,
    _at,
    _bill,
    _campaigns,
    _change_run_limits,
    _dispatched,
    _Duel,
    _launch_admitted,
    _line,
    _live_job,
    _minted,
    _pay,
    _share_of,
    _web_account,
)
from promptpotter.application.account import account_of
from promptpotter.application.commands.dispatcher import CommandDispatcher
from promptpotter.application.jobs import registry as registry_mod
from promptpotter.application.jobs.launcher import admission
from promptpotter.application.jobs.launcher.admission import account_wallet, change_budget, request_jobs
from promptpotter.application.jobs.launcher.opening import Opening, destroying, release_run
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.served_dashboard import current_caps
from promptpotter.domain import money_admit
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.job import CampaignLaunch, PaidCall
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.money_admit import AllowanceState, job_hold
from promptpotter.domain.records.money import Bill, CallPrice, Hold, Release
from promptpotter.domain.spend import Budget, SpendCount
from promptpotter.infrastructure import holders
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook, spend_counts
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.read_model import Log, money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    BudgetUnenforceableError,
    CycleBusyError,
    ErrorCategory,
    NotFoundError,
    PayloadInvalidError,
    PotterError,
    RateLimitedError,
)


def _reserve_of(stores: Stores, job_id: str) -> Budget:
    return money_on(stores.charges.path).holds[job_id].bound


# The uncap arms over the round cap and token ceiling the changes before it moved.
@pytest.mark.usefixtures("run_bound")
def test_a_budget_change_leaves_the_axis_it_did_not_touch_alone(offline: Router) -> None:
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


@pytest.mark.usefixtures("run_bound")
def test_a_set_limits_moves_its_ceiling_claims_and_reserve_in_one_book_write_and_no_ledger(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    stores = _web_account("sub-9")
    stores.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    hop = _minted(stores, offline).hop
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="sub-9",
        principal_id="sub-9",
        workspace=stores.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=hop,
    )
    _admitted(stores, registry, job.job_id, Budget(usd=0.30))
    claimed(stores, hop, job.job_id, Budget(usd=0.30))
    appended, append = [], Log.append

    def counted(log: Log[Any], *rows: Any, **kwargs: Any) -> Any:
        appended.append((log.path, len(rows)))
        return append(log, *rows, **kwargs)

    with monkeypatch.context() as spying:
        spying.setattr(Log, "append", counted)
        change_budget(Budget(usd=0.5), stores=stores, job_registry=registry, at=_at(stores, hop), sends=_CELLS)
    assert appended == [(stores.charges.path, 3)], (
        f"a set-limits wrote {appended}: its ceiling, its claim and its reserve, one write apart"
    )
    assert _share_of(stores, job).usd == pytest.approx(0.5), "vacuous: the claim never moved"


@pytest.mark.usefixtures("run_bound")
def test_arms_asked_in_one_tick_are_admitted_whatever_order_their_ids_draw(monkeypatch: pytest.MonkeyPatch) -> None:
    # One tick ranks its jobs by their random ids; an arm admitted before an earlier-ranked
    # sibling still asked reads it contending, and refuses the whole act.
    host = _web_account("sub-arms")
    host.charges.grant(Budget(usd=10.0), afresh=False, opened_at=_OPENED)
    monkeypatch.setattr(registry_mod, "utcnow_iso", lambda: _OPENED)
    admitted = request_jobs(
        stores=host,
        job_registry=JobRegistry.attach(host.jobs_dir),
        holder=CampaignLaunch("ds1", slot="host"),
        count=6,
        asks=[money_admit.LaunchAsk(None, None, Budget(usd=0.1), _CELLS)] * 6,
    )
    assert all(arm.granted.admitted.usd == pytest.approx(0.1) for arm in admitted), (
        "an arm was admitted at another arm's budget"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_moved_ceiling_counts_every_cycles_spend_against_the_campaign_once(tmp_path: Path, offline: Router) -> None:
    # A fork's walked prefix not twice, and what the parent billed past the cut counts too.
    forker = _web_account("sub-7")
    root, fork = _line(World(forker, offline, tmp_path / "forker"), 1)

    def bill(at: CycleHop, usd: float) -> None:
        with scoped(account=forker):
            ledger = CycleEventLog.open(CycleDir(forker.campaigns.cycle_dir(at)))
            _pay(ledger, usd, input_tokens=1_000, output_tokens=0)

    bill(root, 0.2)
    bill(fork, 0.3)
    registry = JobRegistry(forker.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="sub-7",
        principal_id="sub-7",
        workspace=forker.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=fork,
    )
    _admitted(forker, registry, job.job_id, Budget(usd=0.8))
    claimed(forker, fork, job.job_id, Budget(usd=0.8))
    forker.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    allowance = account_of(forker)
    # A changed ceiling is admitted as a launch is: dollars its cells cannot be held to refuse.
    with pytest.raises(BudgetUnenforceableError):
        change_budget(
            Budget(usd=5.0), stores=forker, job_registry=registry, at=_at(forker, fork), sends=_UNPRICED_CELLS
        )
    at = _at(forker, fork)
    change_budget(Budget(usd=5.0), stores=forker, job_registry=registry, at=at, sends=_CELLS)
    caps = forker.campaigns.read_campaign_ceiling(at.campaign)
    _, relaunched = _launch_admitted(forker, registry, allowance, job.job_id, Budget(), campaign_id=fork.campaign_id)
    assert caps.usd == pytest.approx(1.0), (
        "$1.00 allowance, $0.50 of it the campaign's own: its ceiling is the whole $1.00, which "
        "already counts that $0.50 — not $1.10 off a fork prefix counted twice"
    )
    assert relaunched.usd == _reserve_of(forker, job.job_id).usd == pytest.approx(0.5), (
        "the reservation held past the $0.50 the coupon has left"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_clamped_spend_cap_reads_asked_armed_and_the_campaigns_own_spend(tmp_path: Path, offline: Router) -> None:
    # A cap read against another book than its own, or a clamp nobody hears of, misleads a spend.
    clamped = _web_account("sub-6")
    root, sibling = _line(World(clamped, offline, tmp_path / "clamped"), 1)
    for at, usd in ((root, 0.2), (sibling, 0.3)):
        with scoped(account=clamped):
            ledger = CycleEventLog.open(CycleDir(clamped.campaigns.cycle_dir(at)))
            _pay(ledger, usd, input_tokens=1_000, output_tokens=0)
    registry = JobRegistry(clamped.jobs_dir, capacity=lambda _live: 1)
    clamped.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    dispatcher = CommandDispatcher(clamped, registry)
    armed = _change_run_limits(dispatcher, sibling, Budget(usd=5.0))
    assert armed.usd == pytest.approx(1.0), "a $5 ask past the $1 allowance was not clamped"
    spend = next(cap for cap in current_caps(clamped, sibling).caps if cap.axis == "usd")
    assert spend.asked == pytest.approx(5.0) and spend.clamped_by == "allowance", (
        "the clamp of a $5 ask to the $1 allowance went unsaid"
    )
    assert spend.used == pytest.approx(0.5) and spend.fill == pytest.approx(0.5), (
        "the campaign's cap was read against one cycle's spend, not the campaign's $0.50"
    )


@pytest.mark.usefixtures("run_bound")
def test_the_served_spend_cap_reads_the_count_its_books_stop_reads(offline: Router) -> None:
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


@pytest.mark.usefixtures("run_bound")
def test_a_door_reads_a_live_runs_bench_set_aside_as_its_book_stops_on_it(offline: Router) -> None:
    # Billed, a priceless cell and the bench's set-aside tip the cap together.
    stores = _web_account("sub-9")
    hop = _minted(stores, offline).hop
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    with scoped(account=stores):
        _pay(ledger, 0.2, input_tokens=1_000, output_tokens=0)
    job, cell, bound = run_holding(stores, hop), uuid.uuid4().hex, Budget(usd=0.2, tokens=0)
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
            ledger=stores.charges.held_on(ledger.path),
        ),
        _bill(cell, None),
    ):
        booked(stores.charges, record)
    meters = ceiling_meter(_at(stores, hop).campaign.declaration.purpose)
    book = SpendBook(
        declared=Budget(),
        share=Budget(usd=0.5),
        charges=stores.charges,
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
        count = next(cap for cap in current_caps(stores, hop).caps if cap.axis == "usd").count
        assert count is not None, "a door served a live run's money cap with no count"
        return count

    for part in ("billed", "unreported", "set_aside", "out"):
        assert getattr(served(), part).usd_amount == pytest.approx(getattr(book.count(), part).usd_amount), (
            f"a door served the {part} short of the count the book stopped on"
        )
    book.release_aside()
    assert served().set_aside.usd_amount == 0 and book.exhausted() is None, "a released set-aside still binds"


@pytest.mark.usefixtures("run_bound")
def test_a_campaigns_count_reads_each_part_of_a_job_two_of_its_cycles_claim_once(offline: Router) -> None:
    # A rebase inside one job leaves its root and its fork both claiming the job's hold.
    stores = _web_account("sub-9")
    hop = _minted(stores, offline).hop
    fork = CycleHop(campaign_id=hop.campaign_id, cycle_id="cycle_rebased")
    stores.campaigns.mint_cycle(fork)
    job = _live_job(stores)
    for at in (hop, fork):
        stores.charges.file_claim(job, stores.campaigns.ledger(at), Budget())
    on_fork = stores.charges.held_on(stores.campaigns.ledger(fork))
    booked(
        stores.charges,
        job_hold(job, Budget(usd=1.0, tokens=0), None),
        _open_send("out", job, 0.1, on_fork),
        _open_send("priceless", job, 0.2, on_fork),
        _bill("priceless", None),
    )
    meter = ceiling_meter(_at(stores, hop).campaign.declaration.purpose)
    SpendBook(charges=stores.charges, hold_id=job, metered_on=None, meters=meter).set_aside(0.05, 0, paid_by="host")
    cycle, campaign = spend_counts(stores.campaigns, stores.charges, fork, meter)
    parts = ("out", "set_aside", "unreported")
    assert all(getattr(cycle, part).usd_amount for part in parts), "vacuous — a part held nothing"
    assert [getattr(campaign, p) for p in parts] == [getattr(cycle, p) for p in parts], (
        "the campaign counted a job's call out, set-aside or priceless bill once per cycle claiming it"
    )


def _two_admitted_runs(tmp_path: Path, offline: Router) -> tuple[Stores, JobRegistry, list[CycleHop]]:
    """Two runs admitted at $0 reserve on one $0.30 coupon: the account, its registry, their hops."""
    racer = _web_account("sub-8")
    racer.charges.grant(Budget(usd=0.30), afresh=False, opened_at=_OPENED)
    racing = JobRegistry(tmp_path / "8" / "jobs", capacity=lambda _live: 2)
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
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    # Set-limits is an admission, so the reserves stand within the face.
    racer, racing, raced = _two_admitted_runs(tmp_path, offline)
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


def test_a_set_limits_raced_by_a_delete_answers_not_found_and_leaves_no_campaign_dir(
    tmp_path: Path, offline: Router
) -> None:
    # Its door loaded the campaign; the delete lands before its append. At the data root io reads.
    stores = _web_account("sub-g")
    hop = _minted(stores, offline).hop
    at = _at(stores, hop)
    stores.campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    registry = JobRegistry(tmp_path / "g" / "jobs", capacity=lambda _live: 1)
    with pytest.raises(NotFoundError):
        change_budget(Budget(usd=0.2), stores=stores, job_registry=registry, at=at, sends=_CELLS)
    assert not stores.campaigns.campaign_root_dir(hop.campaign_id).exists(), (
        "an append after the delete re-created a campaign no manifest names"
    )


@pytest.mark.usefixtures("run_bound")
def test_set_limits_inside_a_launchs_admission_window_answers_its_limits_or_a_typed_refusal(offline: Router) -> None:
    # The cycle's holder is a launch whose hold is not written yet: money waits, rounds land.
    starter = _web_account("sub-6")
    starter.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(starter.jobs_dir, capacity=lambda _live: 1)
    at = _minted(starter, offline).hop
    job = registry.request_slot(
        user_id="sub-6",
        principal_id="sub-6",
        workspace=starter.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=at,
    )
    starter.charges.file_claim(job.job_id, starter.campaigns.ledger(at), Budget())
    assert job.holds_spend and not job.admitted, "the launch is not inside its admission window"
    with pytest.raises(RateLimitedError) as waiting:
        change_budget(Budget(usd=0.5), stores=starter, job_registry=registry, at=_at(starter, at), sends=_CELLS)
    assert waiting.value.code == "launch_contended", "a raise in the window read another refusal"
    assert change_budget(Budget(rounds=3), stores=starter, job_registry=registry, at=_at(starter, at), sends=_CELLS)
    assert starter.campaigns.read_standing_budget(at).budget.rounds == 3, "the rounds did not land"


@pytest.mark.usefixtures("run_bound")
def test_a_run_its_own_key_pays_holds_none_of_the_coupon(offline: Router) -> None:
    own = _web_account("sub-5")
    own.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(own.jobs_dir, capacity=lambda _live: 1)
    at = _minted(own, offline).hop
    job = registry.request_slot(
        user_id="sub-5",
        principal_id="sub-5",
        workspace=own.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=at,
    )
    _admitted(own, registry, job.job_id, Budget(usd=0.0))
    claimed(own, at, job.job_id, Budget(usd=0.0))
    change_budget(Budget(usd=0.5), stores=own, job_registry=registry, at=_at(own, at), sends=_OWN_ONLY)
    assert _reserve_of(own, job.job_id).usd == 0.0, (
        "a raise on a run no send of which draws the coupon reserved the coupon for it"
    )
    assert account_wallet(own).state is AllowanceState.OPEN, "the account's next launch read held"
    room = account_wallet(own).headroom.usd
    book = SpendBook(
        declared=Budget(),
        share=Budget(),
        charges=own.charges,
        hold_id=job.job_id,
        headroom=Budget(),
        metered_on=None,
        meters="bill",
        opened=0.0,
    )
    book.set_aside(0.25, 0, paid_by="user")
    assert book.count().set_aside.usd_amount == 0.25, "vacuous — the share never saw the set-aside"
    assert account_wallet(own).headroom.usd == room, (
        "the bench's set-aside on the account's own keys held back the coupon from other launches"
    )


# The window between a sibling's line end, which releases its hold, and its job's exit.
def test_a_launch_admitted_after_a_siblings_line_ended_is_held_back_none_of_its_coupon(offline: Router) -> None:
    own = _web_account("sub-6")
    own.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(own.jobs_dir, capacity=lambda _live: 2)
    at = _minted(own, offline).hop
    job = registry.request_slot(
        user_id="sub-6",
        principal_id="sub-6",
        workspace=own.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=at,
    )
    _admitted(own, registry, job.job_id, Budget(usd=0.5))
    assert account_wallet(own).headroom.usd == pytest.approx(0.5), "vacuous: it held no coupon"
    release_run(own, job.job_id)
    exiting = registry.get(job.job_id)
    assert exiting is not None and exiting.holds_spend, "its job exited before the window opened"
    assert account_wallet(own).headroom.usd == pytest.approx(1.0), (
        "a sibling whose line ended held the coupon back until its job exited"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_resume_reserves_at_most_what_the_coupon_has_left_past_its_campaigns_spend(offline: Router) -> None:
    # The campaign's past spend widens its ceiling's room, never the coupon's.
    resumer = _web_account("sub-4")
    resumer.charges.grant(Budget(usd=1.0), afresh=False, opened_at=_OPENED)
    at = _minted(resumer, offline).hop
    with scoped(account=resumer):
        ledger = CycleEventLog.open(CycleDir(resumer.campaigns.cycle_dir(at)))
        _pay(ledger, 0.6, input_tokens=1_000, output_tokens=0)
    registry = JobRegistry(resumer.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="sub-4",
        principal_id="sub-4",
        workspace=resumer.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=at,
    )
    resumer.charges.file_claim(job.job_id, resumer.campaigns.ledger(at), Budget())
    _, reserve = _launch_admitted(
        resumer, registry, account_of(resumer), job.job_id, Budget(), campaign_id=at.campaign_id
    )
    assert reserve.usd == pytest.approx(0.4), (
        "a resume reserved the coupon past what it has left, by its campaign's past spend"
    )


def _slot(registry: JobRegistry, stores: Stores, user: str, hop: CycleHop) -> Any:
    return registry.request_slot(
        user_id=user,
        principal_id=user,
        workspace=stores.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=hop,
    )


def _open_send(hold_id: str, parent: str, usd: float, ledger: str) -> Hold:
    return Hold(
        hold_id=hold_id,
        on="account",
        parent=parent,
        key_source="host",
        bound=Budget(usd=usd),
        resource="optimizer",
        node="o",
        ledger=ledger,
    )


def _live_run(offline: Router) -> tuple[Stores, JobRegistry, Any, CycleHop, SpendBook]:
    """A run holding a $0.20 reserve on a $0.30 coupon: account, registry, job, hop, its book."""
    biller = _web_account("sub-6")
    biller.charges.grant(Budget(usd=0.30), afresh=False, opened_at=_OPENED)
    billed_hop = _minted(biller, offline).hop
    billing = JobRegistry(biller.jobs_dir, capacity=lambda _live: 2)
    live = _slot(billing, biller, "sub-6", billed_hop)
    _admitted(biller, billing, live.job_id, Budget(usd=0.20))
    live_book = SpendBook(
        declared=Budget(),
        share=Budget(),
        charges=biller.charges,
        hold_id=live.job_id,
        headroom=Budget(),
        metered_on=None,
        meters="bill",
        opened=time.monotonic(),
    )
    return biller, billing, live, billed_hop, live_book


# Each headroom reads the holds and bills the steps before it left on the account.
@pytest.mark.usefixtures("run_bound")
def test_a_live_run_holds_its_reserve_less_what_it_billed_until_its_hold_closes(offline: Router) -> None:
    # Its spend counts once, so a launch beside it is quoted what the coupon can still pay.
    biller, billing, live, billed_hop, live_book = _live_run(offline)
    with scoped(account=biller):
        billed_ledger = CycleEventLog.open(CycleDir(biller.campaigns.cycle_dir(billed_hop)))
        _pay(billed_ledger, 0.08, input_tokens=1_000, output_tokens=0, book=live_book)
    # A fork rebases the run onto another cycle: its bills draw its hold by the hold tree, never by
    # the ledger they landed on.
    forked_ledger = "campaigns/camp-6b/cycles/cycle_forked01/events.jsonl"
    booked(biller.charges, _open_send("forked", live.job_id, 0.02, forked_ledger))
    booked(
        biller.charges,
        Bill(
            hold_id="forked",
            part=0,
            key_source="host",
            price=CallPrice(kind="optimizer", model="gpt-x", provider="openai", read="reported", usd=0.02),
            tokens=10,
        ),
    )
    assert account_wallet(biller).headroom.usd == pytest.approx(0.10), (
        "a live run's billed $0.10 was held twice: once billed, once inside its $0.20 reserve"
    )
    # Liveness is the book's: the run's end closes its hold, and a send it left open then ended
    # with no bill.
    booked(biller.charges, _open_send("left", live.job_id, 0.05, forked_ledger))
    assert account_wallet(biller).headroom.usd == pytest.approx(0.10), (
        "a send open under a live run's reserve was held twice"
    )
    stamped = billing.get(live.job_id)
    assert stamped is not None
    with pytest.raises(RuntimeError), Opening(biller, billing, stamped):
        raise RuntimeError("the run raised")
    assert account_wallet(biller).headroom.usd == pytest.approx(0.20), (
        "an ended run kept its reserve, or the send it left open cost something"
    )


# The sweep closes the dead chat turn's job beside the crashed run's: its open send costs nothing.
@pytest.mark.usefixtures("run_bound")
def test_a_call_on_no_run_holds_the_coupon_under_its_own_job_and_the_sweep_closes_it(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    biller = _web_account("sub-6")
    biller.charges.grant(Budget(usd=0.15), afresh=False, opened_at=_OPENED)
    billed_hop = _minted(biller, offline).hop
    billing = JobRegistry(biller.jobs_dir, capacity=lambda _live: 2)
    # A call on no run is held under its own job, which holds what its calls out hold.
    chat = billing.create(
        user_id="sub-6", principal_id="sub-6", workspace=biller.campaigns.workspace, hop=None, holder=PaidCall("turn")
    )
    _admitted(biller, billing, chat.job_id, Budget())
    booked(biller.charges, _open_send("turn", chat.job_id, 0.04, "chat/events.jsonl"))
    assert account_wallet(biller).headroom.usd == pytest.approx(0.11), "a call on no run held nothing of the coupon"
    # A dead producer's hold holds nothing from its death on, and its sweep brings none back.
    crashed = _slot(billing, biller, "sub-6", billed_hop)
    _admitted(biller, billing, crashed.job_id, Budget(usd=0.05))
    assert account_wallet(biller).headroom.usd == pytest.approx(0.06)
    with monkeypatch.context() as dead:
        dead.setattr(holders, "producer_alive", lambda *_: False)
        assert account_wallet(biller).headroom.usd == pytest.approx(0.15), (
            "a crashed run, or a dead chat turn's open send, held the coupon past its death"
        )
        sweep(biller.root)
    assert chat.job_id not in biller.charges.money().open, "the sweep brought the chat back"


# A read frees a hold only where it knows the job dead: its hold stands until the sweep closes it.
@pytest.mark.usefixtures("run_bound")
def test_a_dead_runs_reserve_frees_the_coupon_at_once(monkeypatch: pytest.MonkeyPatch, offline: Router) -> None:
    killed = _web_account("sub-7")
    killed.charges.grant(Budget(usd=0.30), afresh=False, opened_at=_OPENED)
    registry = JobRegistry(killed.jobs_dir, capacity=lambda _live: 1)
    job = _slot(registry, killed, "sub-7", _minted(killed, offline).hop)
    _admitted(killed, registry, job.job_id, Budget(usd=0.30))
    booked(killed.charges, _open_send("cell", job.job_id, 0.05, "cell/events.jsonl"))
    assert account_wallet(killed).headroom.usd == 0.0, "vacuous: the run held no coupon"
    with monkeypatch.context() as dead:
        dead.setattr(holders, "producer_alive", lambda *_: False)
        assert account_wallet(killed).headroom.usd == pytest.approx(0.30), (
            "a killed run's reserve held the coupon until a sweep"
        )


@pytest.mark.usefixtures("run_bound", "offline")
def test_a_head_to_head_priced_below_its_round_or_on_an_unsplit_bank_mints_no_arm(duel: _Duel) -> None:
    stores = duel.stores
    # A dollar cap is priced before any arm takes a key, on the cell's bound where no run has
    # billed one yet: a cap one round outspends mints nothing.
    pair = {"a": "capo", "b": "potter"}
    with pytest.raises(PayloadInvalidError) as short:
        _dispatched(stores, _asked("duel-2", pair, Budget(usd=0.0001, rounds=1)))
    assert short.value.code == "spend_cap_below_round", "guard: refused for its round"
    assert not _campaigns(stores), "an arm whose round outspends its cap took a key"

    # An arm is judged on its bench: a funded act on a bank holding no rows out mints nothing.
    with pytest.raises(PayloadInvalidError) as blind:
        _dispatched(stores, _asked("duel-2", pair, Budget(usd=50.0, rounds=1)))
    assert blind.value.code == "arm_bench_unsplit", "guard: refused for its split"
    assert not _campaigns(stores), "an arm with no bench rows took a key"


def test_a_full_machine_no_job_holds_names_its_holder_unknown(built_stores: Stores) -> None:
    full = JobRegistry(built_stores.jobs_dir, capacity=lambda _live: 0)
    with pytest.raises(PotterError, check=lambda e: e.code == "machine_busy") as busy:
        request_jobs(stores=built_stores, job_registry=full, holder=CampaignLaunch("ds1", slot="machine"), count=2)
    assert (busy.value.details["holding"], busy.value.details["holder_user"]) == (None, None), (
        "a slot no job holds was served as held by an empty name, not by no one known"
    )


def test_a_delete_under_a_held_cycle_refuses_read_off_its_claim_and_the_box_log(offline: Router) -> None:
    # The hold is the job's claim on the book and its line in the box log: no lock file under the cycle stands for it.
    stores = _web_account("sub-del")
    hop = _minted(stores, offline).hop
    run, registry = run_holding(stores, hop), JobRegistry.attach(stores.jobs_dir)
    assert stores.campaigns.claimer(hop) == run, "the book names another claim of the cycle"
    box = holders.read_box(stores.jobs_dir)
    assert holders.in_flight(stores.jobs_dir, box.jobs[run], box), "the box log reads the holder dead"
    with pytest.raises(CycleBusyError) as refused, destroying(stores, registry, hop.campaign_id):
        pass
    assert refused.value.details["job_id"] == run, "the refusal named no holder off the claim"
    held_by_file = [stores.campaigns.cycle_dir(hop) / ".runtime" / name for name in ("producer.lock", "pass.lock")]
    assert not any(path.exists() for path in held_by_file), "a lock file stood beside the claim"
    registry.release(run)
    with destroying(stores, registry, hop.campaign_id):
        pass
