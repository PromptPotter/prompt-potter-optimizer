"""An account's spend (`store/account_spend.py`, `infrastructure/ledger`): a burst of sends under its
ceiling, and an outer's ceiling over its inner runs."""

import asyncio
from pathlib import Path
from typing import Any

import pytest
from offline_world import Router

from edges.factories import jumping_clock, spend_book
from edges.spend_world import _billing_on, _owned_chat, _priced_wire, _token_bills
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.shared.errors import SendRefusedError

_BURST_CEILING_USD = 0.03


def _burst(tmp_path: Path, offline: Router) -> tuple[CycleEventLog, SpendBook, list[Any]]:
    """Twenty-four sends over a flaky wire under a $0.03 ceiling."""
    wire = _priced_wire(offline)
    wire.flaky = True
    rng = wire.rng
    burst_ledger = CycleEventLog(tmp_path / "burst.jsonl")
    book = spend_book(_BURST_CEILING_USD)

    async def burst() -> list[Any]:
        async def one(i: int) -> Any:
            return await _owned_chat(f"n{i}", "x" * rng.randint(10, 400), max_tokens=1500)

        return await asyncio.gather(*(one(i) for i in range(24)), return_exceptions=True)

    with _billing_on(burst_ledger, book):
        outcomes = jumping_clock(burst())
    wire.flaky = False
    return burst_ledger, book, outcomes


@pytest.mark.usefixtures("run_bound")
def test_no_burst_of_sends_records_spend_past_its_ceiling(tmp_path: Path, offline: Router) -> None:
    burst_ledger, book, outcomes = _burst(tmp_path, offline)
    ceiling_usd = _BURST_CEILING_USD
    records = _token_bills(burst_ledger)
    assert all(r.price.cost_usd is None for r in records), "a reply that reported no cost read as one"
    recorded = sum(r.price.rate_priced_usd or 0.0 for r in records)
    assert recorded <= ceiling_usd + 1e-12, f"recorded ${recorded:.6f} past a ${ceiling_usd} ceiling"
    assert recorded == pytest.approx(book.count().billed.usd), (
        "no reply reported a cost: each record is priced at our rate, and the ceiling binds on that"
    )
    assert any(isinstance(o, SendRefusedError) for o in outcomes), "the ceiling never bound"
    # A send the cancel cut mid-flight and a timeout each close at unknown, held at their bound.
    unread = [r for r in records if r.price.read == "unread"]
    assert unread and book.count().unreported.usd_amount > 0.0, "a send nobody read closed at nothing"
    counted = book.count().counted.usd
    assert counted is not None and counted <= ceiling_usd + 1e-12, "what may have been billed went past the ceiling"
    assert len(records) - len(unread) == sum(not isinstance(o, BaseException) for o in outcomes), (
        "a reply left no bill, or a failed send left one"
    )
