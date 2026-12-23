"""An account's spend (`store/account_spend.py`, `infrastructure/ledger`): a burst of sends under its
ceiling, and an outer's ceiling over its inner runs."""

import asyncio
from pathlib import Path
from typing import Any

import pytest
from offline_world import Router

from edges.factories import jumping_clock, spend_book
from edges.spend_world import (
    _HOLD_USD,
    _OPTIMIZER,
    _billed,
    _billing_on,
    _owned_chat,
    _priced_wire,
    _room,
    _token_bills,
    _unpriced_sends,
)
from promptpotter.domain.spend import TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import Admission, Billed, CallLabel, SendBound, SpendBook
from promptpotter.shared.errors import ErrorCategory, SendRefusedError

_BURST_CEILING_USD = 0.05


def _burst(tmp_path: Path, offline: Router) -> tuple[CycleEventLog, SpendBook, list[Any]]:
    """Forty sends over a flaky wire under a $0.05 ceiling, every fifth cancelled mid-flight."""
    wire = _priced_wire(offline)
    wire.flaky = True
    rng = wire.rng
    burst_ledger = CycleEventLog(tmp_path / "burst.jsonl")
    book = spend_book(_BURST_CEILING_USD)

    async def burst() -> list[Any]:
        async def one(i: int) -> Any:
            return await _owned_chat(f"n{i}", "x" * rng.randint(10, 400), max_tokens=1500)

        tasks = [asyncio.ensure_future(one(i)) for i in range(40)]
        await asyncio.sleep(0.005)
        for task in tasks[::5]:
            task.cancel()
        return await asyncio.gather(*tasks, return_exceptions=True)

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
    # A send the cancel cut mid-flight closes at unknown, held at its bound; a timeout at nothing.
    unread = [r for r in records if r.price.read == "unread"]
    assert unread and book.count().unreported.usd_amount > 0.0, "a send cut mid-flight closed at nothing"
    assert len(unread) <= sum(isinstance(o, asyncio.CancelledError) for o in outcomes)
    assert len(records) - len(unread) == sum(not isinstance(o, BaseException) for o in outcomes), (
        "a reply left no bill, or a failed send left one"
    )


@pytest.mark.usefixtures("run_bound")
def test_an_outer_whose_inner_sends_pass_its_ceiling_halts_at_it(tmp_path: Path, offline: Router) -> None:
    _priced_wire(offline)
    book = spend_book(0.001, usd_reserve=1.0)
    book.ledger = CycleEventLog(tmp_path / "root.jsonl")
    nested = CycleEventLog(tmp_path / "nested.jsonl")
    inner = spend_book(5.0, spawner=book)
    inner.ledger = nested
    refused = None
    with _billing_on(nested, inner):
        for _ in range(100):
            try:
                jumping_clock(_owned_chat("inner", "nested"))
            except SendRefusedError as stop:
                refused = stop
                break
    assert refused is not None and refused.category is ErrorCategory.SPEND_CEILING, (
        "an outer's ceiling never stopped the sends its inner run filed on its own ledger"
    )
    # A bill may pass its hold (overshoot), never by a send's worst case ($0.000585 here).
    assert 0.0009 < book.count().counted.usd_amount < 0.0015, "the outer halted off its ceiling"
    assert not _room(inner).run_out, "the inner's own ceiling, not the outer's, halted it"
    # A nested send past its root's ceiling is refused whole, never held half-way on its own book.
    room = (_room(inner), _room(book))
    with pytest.raises(SendRefusedError):
        inner.hold(SendBound(input_tokens=0, output_tokens=0, usd=0.06), _OPTIMIZER, what="past the root", paid_by="host", ledger="r")  # fmt: skip
    assert (_room(inner), _room(book)) == room, (
        "a nested send past its ROOT's ceiling was admitted on its own book's room, or held half-way"
    )
    # A nested priceless send stays held at its bound on its root's book.
    roomy = spend_book(0.05)
    roomy.ledger = CycleEventLog(tmp_path / "roomy.jsonl")
    held = SendBound(input_tokens=600, output_tokens=1500, usd=_HOLD_USD)
    with _billing_on(nested, under := spend_book(5.0, spawner=roomy)):
        Admission(
            under, CallLabel("priceless", "optimizer"), held, model="m:nitro", provider="openrouter", paid_by="host"
        ).close(_billed(Billed(TokenAccount(input=600, output=100), None)))
    assert _unpriced_sends(nested) == 1, "a nested priceless send was held off its own ledger"
    assert roomy.count().unreported.usd == pytest.approx(_HOLD_USD), (
        "a nested priceless send stayed held on its own book and freed its root's"
    )
