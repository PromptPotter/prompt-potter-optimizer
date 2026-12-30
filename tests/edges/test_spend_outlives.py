"""Spend outlives what spent it (`infrastructure/llm/spend_book.py`, `store/stores.py`): a deleted
cycle's bills stand."""

from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import pytest
from world import Shared, World

from edges.factories import minted_inner_tree, spend_book
from edges.spend_world import _line, _pay
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store import campaign_store as campaign_store_module
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend
from promptpotter.infrastructure.store.account_trail import bank_before_removal
from promptpotter.infrastructure.store.cycle_log import mint_cycle
from promptpotter.infrastructure.store.io import rmtree_robust
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.stores import Stores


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
    ceiling_counts_now: Callable[[str], tuple[float, float, float]]


@pytest.fixture
def spent_campaign(built_stores: Stores, world: World, ran_24: Shared) -> _SpentCampaign:
    """A campaign the world ran and two forks off it, each then spent on the box's key, and
    readers of that spend."""
    stores = built_stores
    root, stub, retried = _line(world, 2, ran_24)
    _spent(stores, root, 0.07)
    stub_ledger, retried_ledger = _spent(stores, stub, 0.11), _spent(stores, retried, 0.05)

    def account_usd() -> float:
        return account_bill(stores.charges)["host"].reported_usd

    def cleanup(hop: CycleHop) -> bool:
        return stores.campaigns.cleanup_stub_fork_if_empty(hop)[0]

    def ceiling_counts_now(campaign_id: str) -> tuple[float, float, float]:
        filed = stores.charges.money().filed_under(
            stores.charges.held_on(stores.campaigns.campaign_root_dir(campaign_id))
        )
        counted = filed.metered("bill")
        return counted.usd, counted.tokens, filed.searched.usd

    return _SpentCampaign(root, stub, retried, stub_ledger, retried_ledger, account_usd, cleanup, ceiling_counts_now)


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
    # which its bill counts and what its search spent leaves out.
    outer = CycleHop(campaign_id="outer__000001", cycle_id="c0")
    mint_cycle(stores, outer)
    inner = minted_inner_tree(stores, outer.campaign_id, outer.cycle_id)
    outer_ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(outer)))
    outer_book = spend_book(1.0, meters="incurred", metered_on=outer_ledger.path)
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
    billed = campaign_spend(stores.base_dir, stores.charges, outer.campaign_id).sent.usd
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
