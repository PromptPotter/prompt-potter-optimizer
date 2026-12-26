"""A bill no rate prices (`infrastructure/llm/send_pacing.py`, `spend_book.py`): its bound held on
the charge book."""

import uuid
from pathlib import Path
from typing import Any

import httpx
import pytest
from offline_world import Router
from world import World

from edges.factories import booked, jumping_clock, spend_book
from edges.spend_world import (
    _CELL_USD,
    _HOLD_USD,
    _bill,
    _billed,
    _billing_on,
    _charges,
    _owned_chat,
    _priced_wire,
    _remote_cell,
    _token_bills,
    _unpriced_sends,
)
from promptpotter.application.hierarchy_listing import list_hierarchy
from promptpotter.domain.hierarchy import HierarchyCampaign
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.records.money import Hold
from promptpotter.domain.spend import Budget, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.spend_book import Admission, Billed, CallLabel, SendBound
from promptpotter.infrastructure.store.account_spend import spent_under
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.shared.errors import CellSendRefusedError, ErrorCategory


# A priceless bill's bound is held on the charge book, not a ledger: the cycle's row reads it.
async def test_a_cycles_row_says_the_bound_its_priceless_bills_hold_never_a_bare_bill(world: World) -> None:
    hop = await world.minted()
    charges = world.stores.charges
    priceless = Hold(
        hold_id="priceless",
        on="account",
        parent=None,
        key_source="host",
        bound=Budget(usd=_HOLD_USD, tokens=0),
        resource="optimizer",
        node="o",
        ledger=charges.held_on(world.stores.campaigns.ledger(hop)),
    )
    booked(charges, priceless, _bill("priceless", None))
    [entry] = list_hierarchy(
        world.stores, inside=(), dataset=None, lifecycle="all", campaign_id=None, attached_only=False, depth=1
    ).entries
    assert isinstance(entry, HierarchyCampaign), "a minted campaign listed as an open check-in"
    spend = [f.sub for cycle in entry.children for f in cycle.figures if f.key == "spend"]
    assert spend == [f"up to {usd_text(_HOLD_USD)} more unreported"], (
        "a cycle's row read a priceless bill as nothing spent"
    )


# Each send's count reads on from the sends held before it.
@pytest.mark.usefixtures("run_bound")
def test_a_send_that_named_no_price_stays_held_at_its_bound_and_one_with_no_bill_costs_nothing(
    tmp_path: Path, offline: Router
) -> None:
    wire = _priced_wire(offline)
    cut = SendBound(input_tokens=600, output_tokens=1500, usd=_HOLD_USD)
    charges = _charges()
    held_ledger = CycleEventLog(tmp_path / "held.jsonl")
    book = spend_book(0.05)
    wire.broken_once = True
    with _billing_on(held_ledger, book):
        jumping_clock(_owned_chat("tls"))
    wire.unbilled = True
    bills, spent_usd = len(_token_bills(held_ledger)), book.count().billed.usd
    with _billing_on(held_ledger, book):
        jumping_clock(_owned_chat("unbilled"))
    assert book.count().counted.usd == spent_usd, (
        "a TLS-broken send, or a reply reporting no usage, ended with no bill and cost something"
    )
    assert len(_token_bills(held_ledger)) == bills, "a reply with no usage wrote a bill"
    wire.unbilled = False
    nitro = CallLabel("nitro", "optimizer")
    sends_before, before, held_usd, spent_usd = (
        _unpriced_sends(held_ledger),
        spent_under(charges, held_ledger.path).host,
        book.count().unreported.usd_amount,
        book.count().billed.usd,
    )
    with _billing_on(held_ledger, book):
        Admission(book, nitro, cut, model="m:nitro", provider="openrouter", paid_by="host").close(
            _billed(Billed(TokenAccount(input=600, output=100), None))
        )
    assert book.count().billed.usd == spent_usd, "a bill naming tokens and no price read as free"
    assert book.count().unreported.usd == pytest.approx(held_usd + _HOLD_USD), "it was not held at its bound"
    after = spent_under(charges, held_ledger.path).host
    assert _unpriced_sends(held_ledger) == sends_before + 1, "a priceless bill's hold went unread"
    assert after.unreported_usd == pytest.approx(before.unreported_usd + _HOLD_USD), "a priceless hold left its bound"


@pytest.mark.usefixtures("run_bound")
def test_a_cycles_book_holds_an_unpriced_send_of_its_job_or_its_cycle_alone(tmp_path: Path) -> None:
    # A send its kept holds trace to no job of the book's is the cycle's only where it billed there.
    cycle, elsewhere = tmp_path / "cycle.jsonl", tmp_path / "elsewhere.jsonl"
    book = spend_book(1.0, metered_on=cycle)

    def unpriced(parent: str | None, ledger: Path) -> str:
        call = Hold(
            hold_id=uuid.uuid4().hex,
            on="account",
            parent=parent,
            key_source="host",
            bound=Budget(usd=0.01, tokens=0),
            resource="backend",
            node="cell",
            ledger=book.charges.held_on(ledger),
        )
        booked(book.charges, call, _bill(call.hold_id, None))
        return call.hold_id

    held = {unpriced(book.hold_id, elsewhere), unpriced(None, cycle)}
    # Another job's, and one under a hold the book let go, each billed elsewhere.
    unpriced(None, elsewhere)
    unpriced(uuid.uuid4().hex, elsewhere)
    read = {hold.hold_id for hold in book.unpriced(money_on(book.charges.path), host=False)}
    assert read == held, "a cycle's book held an unpriced send of no job of its own or its cycle"


def _restarting_backend_faults() -> dict[str, list[Any]]:
    """A restart, a refusal, a 500 that billed a step, a read timeout, and two 504 deadlines."""
    billed_step = {
        "step_tokens": {"n": {"attempts": 3, "unreported_attempts": 2, "input": 10, "output": 5, "cost_usd": 0.001}}
    }
    deadline = {
        "detail": {"error_code": "llm_timeout", "retryable": False, "message": "no reply in 164s"},
        "data": {"step_tokens": None},
    }
    return {
        "/status": [httpx.ConnectError("still restarting")],
        "/matches": [
            httpx.ConnectError("refused"),
            httpx.Response(500, json={"detail": "upstream", "data": billed_step}),
            httpx.ReadTimeout("slow"),
            *(httpx.Response(504, json=deadline) for _ in range(2)),
        ],
    }


@pytest.mark.usefixtures("run_bound")
def test_a_backend_cell_is_never_sent_again_while_it_may_still_bill(tmp_path: Path, offline: Router) -> None:
    cell_ledger = CycleEventLog(tmp_path / "termnorm.jsonl")
    offline.backend.faults = _restarting_backend_faults()
    offline.backend.asked.clear()
    wallet = spend_book()
    for ends in (FailedSendError, CellSendRefusedError):
        with _billing_on(cell_ledger, wallet), pytest.raises(ends) as ended:
            jumping_clock(_remote_cell(tmp_path / "jobs"))
        if isinstance(ended.value, FailedSendError):
            assert ended.value.outcome.failure is ErrorCategory.CONNECTION, (
                f"the read timeout ended the cell as {ended.value.outcome.failure}"
            )
    posts = offline.backend.asked.count("/matches")
    assert posts == 5, (
        f"{posts} POSTs — a read timeout is NEVER resent, for it bills twice; a deadline the backend closed, once"
    )
    # The 500's reported step, and its two attempts that left and reported nothing: unknown, held
    # at the cell's bound.
    assert [r.price.cost_usd for r in _token_bills(cell_ledger)] == [0.001, None], (
        "a step's unreported attempts closed at nothing, or its reported step went unbilled"
    )
    assert wallet.count().counted.usd == pytest.approx(0.001 + _CELL_USD), (
        "a cell whose attempts went unreported was counted at nothing"
    )
