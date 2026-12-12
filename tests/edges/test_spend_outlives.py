"""Spend outlives what spent it (`infrastructure/llm/spend_book.py`, `store/stores.py`): a deleted
cycle's bills stand."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import pytest
from offline_world import Router
from world import Shared, World

from edges.factories import booked, laid_ledger, minted_inner_tree, spend_book
from edges.spend_world import _billed, _billing_on, _line, _minted, _pay, _sent_on, _token_bills
from promptpotter.application.account_activity import account_activity
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.reset import apply_reset, plan_reset
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.records.money import Hold
from promptpotter.domain.spend import Budget, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import Billed, CallLabel, SendBound, admitted
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store import campaign_store as campaign_store_module
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend
from promptpotter.infrastructure.store.account_trail import bank_before_removal
from promptpotter.infrastructure.store.io import read_lines, rmtree_robust, write_jsonl
from promptpotter.infrastructure.store.layout import CycleLayout, dataset_id_prefix
from promptpotter.infrastructure.store.read_model import read_line
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import FileUnreadableError


def _spent(stores: Stores, hop: CycleHop, cost_usd: float) -> Path:
    """*hop*'s ledger, one send of *cost_usd* on the box's key billed on it."""
    cycle_dir = stores.campaigns.cycle_dir(hop)
    _pay(CycleEventLog.open(CycleDir(cycle_dir)), cost_usd, input_tokens=2_000, output_tokens=800)
    return CycleLayout(cycle_dir).ledger


class _SpentCampaign(NamedTuple):
    root: CycleHop
    stub: CycleHop
    retried: CycleHop
    stub_ledger: Path
    retried_ledger: Path
    account_usd: Callable[[], float]
    cleanup: Callable[[CycleHop], bool]
    ceiling_counts_now: Callable[[str], tuple[float, int, float]]


@pytest.fixture
def spent_campaign(built_stores: Stores, world: World, ran_24: Shared) -> _SpentCampaign:
    """A campaign the world ran and two forks off it, each then spent on the box's key, and
    readers of that spend."""
    stores = built_stores
    root, stub, retried = _line(world, 2, ran_24)
    _spent(stores, root, 0.07)
    stub_ledger, retried_ledger = _spent(stores, stub, 0.11), _spent(stores, retried, 0.05)

    def account_usd() -> float:
        return account_bill(stores.charges).host.used_usd

    def cleanup(hop: CycleHop) -> bool:
        return stores.campaigns.cleanup_stub_fork_if_empty(hop)[0]

    def ceiling_counts_now(campaign_id: str) -> tuple[float, int, float]:
        counted = stores.campaigns.metered_spend(campaign_id, "bill")
        searched = stores.campaigns.metered_spend(campaign_id, "search_incurred")
        return counted.usd_amount, counted.token_amount, searched.usd_amount

    return _SpentCampaign(root, stub, retried, stub_ledger, retried_ledger, account_usd, cleanup, ceiling_counts_now)


@pytest.mark.usefixtures("run_bound")
def test_a_sends_parts_are_each_read_at_the_bill_its_ledger_line_names(tmp_path: Path) -> None:
    ledger = CycleEventLog(tmp_path / "parts.jsonl")
    with (
        _billing_on(ledger, spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
    ):
        parts.close(
            _billed(Billed(TokenAccount(input=10, output=5), 0.02), Billed(TokenAccount(input=30, output=5), 0.03))
        )
    rows = [json.loads(line) for line in read_lines(ledger.path)]
    named = [row["money"]["part"] for row in rows if row["record_type"] == "token_usage"]
    assert named == [0, 1], "a part's ledger line named no part of its call's bill"
    assert [(r.input_tokens, r.price.usd) for r in _token_bills(ledger)] == [(10, 0.02), (30, 0.03)], (
        "a part was read at another part's bill"
    )


def _tear_delete(stores: Stores, monkeypatch: pytest.MonkeyPatch, root_hop: CycleHop) -> tuple[Path, Path]:
    """Delete the campaign, killed while removing its tree: (its dir, the inner tree it owned)."""
    camp = root_hop.campaign_id
    camp_dir = stores.campaigns.campaign_root_dir(camp)
    owned_tree = minted_inner_tree(stores, camp, root_hop.cycle_id).projects_root
    with monkeypatch.context() as patched:

        def torn(path: Path) -> None:
            if path == camp_dir:
                raise OSError(f"killed while removing {path}")
            rmtree_robust(path)

        patched.setattr(campaign_store_module, "rmtree_robust", torn)
        with pytest.raises(OSError):
            stores.campaigns.delete_campaign(camp, keep_results=False)
    return camp_dir, owned_tree


@pytest.mark.usefixtures("account_bound")
def test_deleting_a_spent_stub_fork_keeps_its_money_on_the_account_and_the_ceiling(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root, stub, retried, stub_ledger, retried_ledger, account_usd, cleanup, ceiling_counts_now = spent_campaign

    def crashed_then_retried() -> bool:
        # Banking precedes the delete: a retry after a crash in between must find the tombstone.
        for _crashed_attempt in range(2):
            bank_before_removal(
                workspace=stores.campaigns.workspace,
                ledgers={retried: stores.campaigns.ledger(retried)},
                subject=stores.campaigns.subject(retried),
            )
        return cleanup(retried)

    # An L4 campaign: its own send, and its inner run's, spawned by its bench pass on the inner tree it owns,
    # which its bill counts and its search meter skips.
    outer = CycleHop(campaign_id="outer__000001", cycle_id="c0")
    stores.campaigns.mint_cycle(outer)
    inner = minted_inner_tree(stores, outer.campaign_id, outer.cycle_id)
    outer_ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(outer)))
    outer_book = spend_book(1.0, meters="search_incurred", metered_on=outer_ledger.path)
    outer_book.ledger = outer_ledger
    _pay(outer_ledger, 0.07, input_tokens=2_000, output_tokens=800, book=outer_book)
    nested = CycleDir(
        inner.campaigns.cycle_dir(CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0"))
    )
    _pay(
        CycleEventLog.open(nested),
        0.11,
        input_tokens=2_000,
        output_tokens=800,
        book=spend_book(5.0, spawner=outer_book, kind="bench"),
    )
    billed = campaign_spend(stores.base_dir, stores.charges, outer.campaign_id).total.sent_usd
    assert billed == pytest.approx(0.18) and ceiling_counts_now(outer.campaign_id)[::2] == pytest.approx(
        (0.18, 0.07)
    ), "an L4 campaign left out its inner run's send, or metered a bench pass's as its search"

    # Each row: the delete, the ledger or tree it takes, and the campaign it spent on. One torn at its tree
    # commits at its tombstone, which counts once beside the rows the tear left.
    deletes: tuple[tuple[str, Callable[[], object], Path | None, str], ...] = (
        ("a spent stub fork", lambda: cleanup(stub), stub_ledger, root.campaign_id),
        ("a crash retried between bank and delete", crashed_then_retried, retried_ledger, root.campaign_id),
        ("a delete torn at its tree", lambda: _tear_delete(stores, monkeypatch, root), None, root.campaign_id),
        (
            "an L4 campaign and its inner run",
            lambda: stores.campaigns.delete_campaign(outer.campaign_id, keep_results=False),
            inner.projects_root,
            outer.campaign_id,
        ),
    )
    for deleted, act, ledger, campaign in deletes:
        before, ceiling_counts = account_usd(), ceiling_counts_now(campaign)
        spent_before = campaign_spend(stores.base_dir, stores.charges, campaign)
        assert act() and (ledger is None or not ledger.exists()), f"{deleted}: the cycle survived its delete"
        assert account_usd() == pytest.approx(before), f"{deleted} un-spent it"
        assert campaign_spend(stores.base_dir, stores.charges, campaign) == spent_before, (
            f"{deleted}: its rows counted beside its tombstone, the campaign's spend read twice"
        )
        assert ceiling_counts_now(campaign) == pytest.approx(ceiling_counts), (
            f"{deleted} handed its money back to the campaign's ceiling, or metered it twice"
        )


@pytest.mark.usefixtures("account_bound")
def test_a_reset_over_a_reshaped_ledger_drops_it_and_keeps_the_accounts_charges(
    built_stores: Stores, offline: Router, spent_campaign: _SpentCampaign
) -> None:
    stores = built_stores
    root, account_usd = spent_campaign.root, spent_campaign.account_usd
    root_ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(root)))
    tokens_before = account_activity(stores, window="1d", group_by="model").total_tokens
    # The sends the Activity pane sums beside the cycles': a two-part send, a draft's, a framing's.
    with (
        scoped(ledger=root_ledger),
        scoped(book=spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
    ):
        parts.close(
            _billed(Billed(TokenAccount(input=10, output=5), 0.02), Billed(TokenAccount(input=10, output=5), 0.03))
        )
    _pay(root_ledger, 0.04, input_tokens=300, output_tokens=100)
    _pay(root_ledger, 0.03, input_tokens=500, output_tokens=200)
    framed_total = account_usd()
    reshaped = _spent(stores, _minted(stores, offline).hop, 0.13)
    lines = [json.loads(line) for line in reshaped.read_text(encoding="utf-8").splitlines()]
    for line in lines:
        line.pop("money", None)
    write_jsonl(reshaped, lines)
    with pytest.raises(FileUnreadableError):
        read_line(CycleLayout.of_ledger(reshaped).cycle_dir, LEDGER_SPEND)
    activity = account_activity(stores, window="1d", group_by="model")
    billed = sum(sum(b.series_spend.values()) for b in activity.buckets)
    assert billed == pytest.approx(framed_total + 0.13), (
        "the Activity pane read another bill than the account's charges"
    )
    assert activity.total_tokens == tokens_before + 2_800 + 400 + 700 + 2 * 15, (
        "the Activity pane lost the sends of what was deleted or never minted"
    )
    # Each call's job ends with it, so no live job is in the reset's reach.
    calls = JobRegistry.attach(stores.jobs_dir)
    for job in calls.list_all():
        calls.release(job.job_id)
    # The account's one launch today, withdrawn: its line in the box log is the daily quota's.
    quota = JobRegistry(stores.jobs_dir, capacity=lambda _live: 0)
    (launch,) = request_jobs(
        stores=stores, job_registry=quota, holder=CampaignLaunch("ds1", slot="machine"), hop=root
    ).jobs
    quota.cancel_queued(launch.job_id)
    # A billed number is never erased unasked: the book and the box log are survivors (§0011, 2026-12-11).
    survivors: tuple[tuple[str, Callable[[], float]], ...] = (
        ("the account's bill", account_usd),
        ("its launches today", lambda: len(quota.list_launched_today())),
    )
    kept = [read() for _, read in survivors]
    apply_reset(plan_reset(stores.projects_root, tenant_id=None))
    assert not stores.campaigns.iter_campaign_dirs(), "a reset kept a campaign it cannot read"
    for (survivor, read), was in zip(survivors, kept, strict=True):
        assert read() == was and was, f"a reset moved {survivor}, or the fact read none"


@pytest.mark.usefixtures("account_bound")
def test_a_campaign_id_is_drawn_again_over_a_live_dir_a_tombstone_and_a_charged_id(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A charged id: one a landing wiped whose charges still name its ledger.
    campaigns = built_stores.campaigns
    prefix = dataset_id_prefix("ds1")
    live = campaigns.campaign_root_dir(f"{prefix}__aaaaaa") / "cycles"
    live.mkdir(parents=True)
    (live / "mark").write_text("live", encoding="utf-8")
    gone = CycleHop(campaign_id=f"{prefix}__bbbbbb", cycle_id="cycle-0")
    _sent_on(built_stores, laid_ledger(campaigns.cycle_dir(gone)), 0.1)
    assert campaigns.delete_campaign(f"{prefix}__bbbbbb", keep_results=True)
    wiped = CycleHop(campaign_id=f"{prefix}__dddddd", cycle_id="cycle-0")
    booked(
        built_stores.charges,
        Hold(
            hold_id="wiped",
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=0.1),
            resource="backend",
            node="cell",
            ledger=built_stores.charges.held_on(campaigns.ledger(wiped)),
        ),
    )
    drawn = iter(["aaaaaa", "bbbbbb", "dddddd", "cccccc"])
    monkeypatch.setattr("secrets.token_hex", lambda _n: next(drawn))
    assert campaigns.claim_campaign_id("ds1") == f"{prefix}__cccccc", (
        "a draw took a live campaign's, a deleted one's or a charged one's id"
    )
    assert [p.name for p in live.iterdir()] == ["mark"], "the draw wrote into a live campaign"
    assert (live / "mark").read_text(encoding="utf-8") == "live"
