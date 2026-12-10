"""A bill no rate prices (`infrastructure/llm/send_pacing.py`, `spend_book.py`): its bound held on
the charge book."""

import asyncio
import time
import uuid
from dataclasses import replace
from pathlib import Path
from typing import Any

import httpx
import offline_world
import pytest
from factories import cycle_result, priced, replayed_call
from offline_world import Router, Said, completion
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
    _stopped_on,
    _token_bills,
    _unpriced_sends,
)
from promptpotter.application.hierarchy_listing import list_hierarchy
from promptpotter.application.scoring.judges import call as judge_call
from promptpotter.domain.fitness_fold import cell_channels_of
from promptpotter.domain.hierarchy import HierarchyCampaign
from promptpotter.domain.judges import JudgeStage
from promptpotter.domain.l4.proxies import OuterSampleProxies, inner_cell_facts, inner_cell_report
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import Hold
from promptpotter.domain.scoring import MeasuredCell, PipelineData
from promptpotter.domain.spend import Budget, TokenAccount
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget
from promptpotter.infrastructure.llm.spend_book import Admission, Billed, CallLabel, SendBound
from promptpotter.infrastructure.llm.wallet import keyed_client
from promptpotter.infrastructure.run_scope import scoped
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


@pytest.mark.usefixtures("run_bound")
def test_an_inner_campaign_whose_provider_reports_no_bill_is_not_a_free_cell() -> None:
    silent = SpendRollup()
    sent = replayed_call(node="n", input_tokens=10, output_tokens=5)
    silent.bank(sent, "optimizer", priced(rate_priced_usd=0.02), billed=True)
    facts = inner_cell_facts(replace(cycle_result([0.4], 0.3, []), spend=silent))
    assert silent.total_used_usd == 0.0, "an unbilled inner cell vanished"
    inner_row = MeasuredCell(
        sample_key="k0",
        query="q",
        predicted="",
        ground_truth="",
        pipeline=PipelineData(
            cell_report=inner_cell_report(
                facts, OuterSampleProxies(floored=0, held_out_lift=0.0, held_out_lift_se=0.02)
            )
        ),
    )
    assert cell_channels_of(inner_row, None)["cost"] == pytest.approx(0.02), (
        "an inner campaign whose provider reported no bill read as a free cell"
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
    bills, spent_usd = len(_token_bills(held_ledger)), book.spent.sent_usd
    with _billing_on(held_ledger, book):
        jumping_clock(_owned_chat("unbilled"))
    assert book.spent.at_most_usd == spent_usd, (
        "a TLS-broken send, or a reply reporting no usage, ended with no bill and cost something"
    )
    assert len(_token_bills(held_ledger)) == bills, "a reply with no usage wrote a bill"
    wire.unbilled = False
    nitro = CallLabel("nitro", "optimizer")
    sends_before, before, held_usd, spent_usd = (
        _unpriced_sends(held_ledger),
        spent_under(charges, held_ledger.path).host,
        book.spent.unreported_usd,
        book.spent.sent_usd,
    )
    with _billing_on(held_ledger, book):
        Admission(book, nitro, cut, model="m:nitro", provider="openrouter", paid_by="host").close(
            _billed(Billed(TokenAccount(input=600, output=100), None))
        )
    assert book.spent.sent_usd == spent_usd, "a bill naming tokens and no price read as free"
    assert book.spent.unreported_usd == pytest.approx(held_usd + _HOLD_USD), "it was not held at its bound"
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


async def _routed(model: str) -> Any:
    """One optimizer send through OpenRouter's client, owned as an entry owns it."""
    with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
        return await keyed_client("openrouter").chat(
            ChatRequest([{"role": "user", "content": "x"}], model, max_tokens=10),
            label=CallLabel("routed", "optimizer"),
        )


# OpenRouter answers with its host and its tokens and no cost, as on an account it does not meter;
# a reply naming a model no listing was read for stays at its bound.
@pytest.mark.usefixtures("run_bound")
def test_an_openrouter_send_that_reports_no_cost_counts_at_its_hosts_listed_price_not_its_bound(
    tmp_path: Path, offline: Router
) -> None:
    offline.llm.openrouter_reports, offline.llm.says = False, lambda _body: "ok"
    ledger, book = CycleEventLog(tmp_path / "routed.jsonl"), spend_book(1.0)
    with _billing_on(ledger, book):
        jumping_clock(_routed("vendor/model-x"))
    (price,) = [record.price for record in _token_bills(ledger)]
    per_in, per_out = offline_world.OPENROUTER_RATE
    usage = offline_world.USAGE
    listed = usage["prompt_tokens"] * per_in + usage["completion_tokens"] * per_out
    spent = book.spent
    assert (spent.used_usd, spent.unreported_usd) == (0.0, 0.0), (
        "an OpenRouter send that reported no cost was read as billed, or counted at its bound"
    )
    assert spent.rate_priced_usd == pytest.approx(listed), "it was not counted at its host's row"
    assert "offlinehost" in str(price.priced_by), "its price named no host's listing row"
    offline.llm.says = lambda _body: completion("ok", model="vendor/unlisted")
    with _billing_on(ledger, book):
        jumping_clock(_routed("vendor/model-x"))
    assert book.spent.unreported_usd > 0 and book.spent.rate_priced_usd == pytest.approx(listed), (
        "a send whose reply named a model no listing was read for was priced off another's"
    )


# A run capped below one send's rate price, its reply naming a cost no bill can be.
@pytest.mark.usefixtures("run_bound")
def test_a_reported_cost_that_is_not_a_finite_number_at_or_above_zero_reads_as_unreported(
    tmp_path: Path, offline: Router
) -> None:
    _priced_wire(offline)
    told = iter((-0.5, float("nan"), float("inf")))
    offline.llm.says = lambda _body: completion("ok", model="gpt-x", usd=next(told))
    books, costs, said = [], [], []
    for at in range(3):
        book, ledger = spend_book(0.001), CycleEventLog(tmp_path / f"send-{at}.jsonl")
        with _billing_on(ledger, book):
            costs.append(jumping_clock(_owned_chat("garbled")).cost_usd)
        books.append(book)
        said += [(r.price.read, r.price.said) for r in _token_bills(ledger)]
    # `USAGE` at `_priced_wire`'s rates: the price of a reply that named no cost.
    rated = 1000 * 1e-6 + 200 * 2e-6
    spent = [book.spent.at_most_usd for book in books]
    assert costs == [None] * 3 and spent == pytest.approx([rated] * 3), (
        "a reported cost that is no measurement was filed as the call's bill"
    )
    assert said == [("rate_priced", s) for s in ("-0.5", "nan", "inf")], (
        "a reported cost no reading took was not kept as said beside our rate's price"
    )
    assert [_stopped_on(book) for book in books] == [StopReason.SPEND_BUDGET] * 3, (
        "a run past its cap on a send whose reported cost was no measurement did not stop"
    )


# A preview run capped at $0.15 halted at $0.115 billed: each 5xx lapsed at its whole bound.
@pytest.mark.usefixtures("run_bound")
def test_a_capped_call_resent_past_a_5xx_costs_its_bill_alone_and_admits_the_next(
    tmp_path: Path, offline: Router
) -> None:
    _priced_wire(offline)
    sent: list[int] = []

    def blip_then_answer(_body: dict[str, Any]) -> Said:
        sent.append(1)
        if len(sent) == 1:
            return httpx.Response(503, json={"error": "blip"})
        return completion("ok", model="gpt-x", usd=0.0042)

    offline.llm.says = blip_then_answer
    # A share with room for the bill and less than one send's bound past it.
    book = spend_book(0.0042 + 0.0001, usd_reserve=1.0)
    with _billing_on(CycleEventLog(tmp_path / "resent.jsonl"), book):
        reply = jumping_clock(_owned_chat("resent"))
        count = book.count()
        assert len(sent) == 2, "the 5xx was not resent"
        assert reply.cost_usd == count.counted.usd_amount == pytest.approx(0.0042), (
            "a resent call's cost or its book's count read past its one bill"
        )
        jumping_clock(_owned_chat("next"))
    assert len(sent) == 3, "a send that ended with no bill used up the room of the next"


@pytest.mark.usefixtures("run_bound")
def test_the_offline_worlds_llm_resend_waits_no_wall_time(offline: Router) -> None:
    _priced_wire(offline)
    answered: list[float] = []

    def says(_body: dict[str, Any]) -> dict[str, Any] | httpx.Response:
        answered.append(time.monotonic())
        if offline.llm.sent[1:]:
            return completion("ok", model="gpt-x", usd=0.001)
        return httpx.Response(500, json={"error": "blip"})

    offline.llm.says = says
    # The loop's own clock, never a jumping one: what the offline run's legs run on.
    with scoped(book=spend_book()):
        asyncio.run(_owned_chat("resent"))
    # Timed from the refusal to its resend: a first client's TLS context costs a second cold.
    assert len(answered) == 2 and (waited := answered[1] - answered[0]) < 0.5, (
        f"{waited:.2f}s between a refusal and its resend: the world slept the resend's wait"
    )


@pytest.mark.usefixtures("run_bound")
def test_one_unit_of_work_resends_from_one_budget_whichever_loop_asks(offline: Router) -> None:
    wire = _priced_wire(offline)

    async def two_rungs() -> None:
        with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
            for _rung in range(2):
                with pytest.raises(FailedSendError):
                    await keyed_client("openai").chat(
                        ChatRequest([{"role": "user", "content": "x"}], "gpt-x", max_tokens=10),
                        label=CallLabel("down", "optimizer"),
                    )

    wire.down = True
    with scoped(book=spend_book()):
        offline.llm.sent.clear()
        jumping_clock(two_rungs())
        attempts = len(offline.llm.sent)
        assert attempts == SEND_ATTEMPTS + 1, f"{attempts} attempts in one unit of work"
        offline.llm.sent.clear()
        _reply_text, error = jumping_clock(
            judge_call.ask(
                JudgeStage(role="grade", temperature=0.0, model="gpt-x", provider="openai"), "grade", judge="j"
            )
        )
    attempts = len(offline.llm.sent)
    assert error and attempts == SEND_ATTEMPTS, (
        f"{attempts} attempts on one grading: a grading opens its own budget, and spends that"
    )
    wire.down = False


def _restarting_backend_faults() -> dict[str, list[Any]]:
    """A restart, a refusal, a 500 that billed a step, a read timeout, and a 504 deadline."""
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
            httpx.Response(504, json=deadline),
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
    assert posts == 4, (
        f"{posts} POSTs — a read timeout is NEVER resent: the backend still works it, and a second POST bills twice"
    )
    # The 500's reported step, and its two attempts that left and reported nothing: unknown, held
    # at the cell's bound.
    assert [r.price.cost_usd for r in _token_bills(cell_ledger)] == [0.001, None], (
        "a step's unreported attempts closed at nothing, or its reported step went unbilled"
    )
    assert wallet.spent.at_most_usd == pytest.approx(0.001 + _CELL_USD), (
        "a cell whose attempts went unreported was counted at nothing"
    )
