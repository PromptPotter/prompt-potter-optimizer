"""A launch's cycle (`application/initialization/open_cycle.py`): its stop record."""

from edges.factories import booked, spend_book
from edges.identity_world import _DeclaredLaunch, _MintedRoot
from promptpotter.application.datasets.authored import effective_config
from promptpotter.application.initialization.open_cycle import drain_cycle, enter_cycle
from promptpotter.application.initialization.wiring import declare_run_wiring
from promptpotter.application.runner.entry import declare_run_stop
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.phases import PauseCause, StopReason
from promptpotter.domain.records.money import Bill, CallPrice, Hold
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.spend import Budget
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.stores import Stores


def test_a_stopped_runs_stop_record_counts_its_priceless_cells_and_its_set_aside(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # The stop record's lines read the count the book stopped on, never the bills alone. A pause
    # grades no selection, so its record lands with the set-aside held (`entry.py::_run_line`);
    # the caps bind the campaign, so a sibling cycle's priceless cell counts against them, while
    # the stopping cycle's own line reads its book alone.
    stores = built_stores
    opened, held_campaign = minted_root
    launched = effective_config(declared_launch.declared.spec, stores.root)
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held_campaign.root_hop)))
    sibling = CycleHop(campaign_id=held_campaign.campaign_id, cycle_id="cycle_sibling")
    stores.campaigns.mint_cycle(sibling)
    declare_run_wiring(opened, launched.optimization.budget)
    entered = enter_cycle(opened)
    with scoped(account=stores):
        book = spend_book(1.0, metered_on=ledger.path)
    stores.charges.file_claim(book.hold_id, stores.campaigns.ledger(opened.hop), Budget())
    bound = Budget(usd=0.25, tokens=0)
    priceless = CallPrice(kind="backend", model=None, provider=None, read="unread", usd=None)
    for cell, parent, on in (
        ("priceless-cell", book.hold_id, ledger.path),
        ("sibling-cell", None, stores.campaigns.ledger(sibling)),
    ):
        booked(
            stores.charges,
            Hold(
                hold_id=cell,
                on="account",
                parent=parent,
                key_source="host",
                bound=bound,
                resource="backend",
                node="cell",
                ledger=stores.charges.held_on(on),
            ),
            Bill(hold_id=cell, part=0, key_source="host", price=priceless, tokens=0),
        )
    book.set_aside(0.125, 0, paid_by="host")
    with scoped(book=book):
        declare_run_stop(opened, RunEnd(StopReason.PAUSED, cause=PauseCause.INTERRUPT), job_id=book.hold_id)
    drain_cycle(opened, entered)
    entered.release()
    stop = stores.campaigns.last(opened.hop, RunPhaseRecord)
    assert stop is not None and stop.spend is not None, "vacuous — no stop record landed"
    counted = book.count()
    assert counted.unreported.usd_amount and counted.set_aside.usd_amount, "vacuous — nothing held"
    spent = stop.spend
    assert (spent.campaign.unreported.usd_amount, spent.campaign.set_aside, spent.cycle.unreported) == (
        counted.unreported.usd_amount + bound.usd_amount,
        counted.set_aside,
        counted.unreported,
    ), (
        "the stop record's campaign count dropped a priceless cell, its sibling's or the set-aside its "
        "book stopped on, or the cycle's count took the sibling's"
    )
    cycle_line = stop.spend.meter_lines()[0]
    assert usd_text(counted.counted.usd_amount) in cycle_line, (
        f"the stop record's cycle line set the bills alone against its share: {cycle_line}"
    )
