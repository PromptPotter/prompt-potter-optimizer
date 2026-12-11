"""An account's spend (`store/account_spend.py`, `infrastructure/ledger`): bills in any landing
order, and across inner runs."""

import asyncio
import inspect
import json
from collections import OrderedDict
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
from factories import bill_of, inner_cells, ledger_records, samples
from offline_world import FakeBackend, Router
from world import World, minted_now, shared_run

from edges.factories import (
    L4_PANEL,
    booked,
    jumping_clock,
    l4_panel,
    laid_ledger,
    launched_bank,
    minted_inner_tree,
    sent_call,
    spend_book,
)
from edges.spend_world import (
    _HOLD_USD,
    _OPTIMIZER,
    _billed,
    _billing_on,
    _charges,
    _inner_seat,
    _live_job,
    _owned_chat,
    _priced,
    _priced_wire,
    _room,
    _token_bills,
    _unpriced_sends,
)
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.datasets.authored import ConfigLayers, dataset_campaign_block, runnable_definition
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.application.inner.tasks import enter_inner_cell
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import MAX_SPEED, ChangeRunLimitsPayload, SetSampleLookaheadPayload
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import Hold, Release, RootFiling, SentPart, TokenUsageRecord
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.spend import Budget, TokenAccount, TokenUsageKind
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import pricing, telemetry
from promptpotter.infrastructure.llm.capabilities import (
    ensure_model_capabilities,
    resolve_model_capabilities,
    sent_llm_bound,
)
from promptpotter.infrastructure.llm.model_catalogue import host_catalogue
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.llm.send_pacing import Backpressure
from promptpotter.infrastructure.llm.spend_book import Admission, Billed, CallLabel, SendBound, SpendBook
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.run_scope import rescope, scoped
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend, spent_under
from promptpotter.infrastructure.store.dataset_access import resolve_dataset
from promptpotter.infrastructure.store.layout import campaign_cycles_dir
from promptpotter.infrastructure.store.read_model import LedgerIndex, money_on
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import ErrorCategory, FileUnreadableError, PotterError, SendRefusedError


async def _acted_at_terminal(stores: Stores, payload: Any) -> None:
    await CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.TERMINAL))


def _max_speed(hop: CycleHop) -> SetSampleLookaheadPayload:
    """Max speed standing across launches, so it is pressed before its run opens."""
    pressed = MAX_SPEED.model_copy(update={"auto": True}).model_dump()
    return SetSampleLookaheadPayload(**hop.model_dump(), **pressed)


def _answered_late(patched: pytest.MonkeyPatch, turns: Callable[[int], int]) -> None:
    """The world's backend answers its *n*th cell *turns(n)* loop turns late."""
    respond = FakeBackend.respond

    def late(self: FakeBackend, request: httpx.Request, body: bytes) -> Any:
        answer, n = respond(self, request, body), len(self.sent)
        if not inspect.isawaitable(answer):
            return answer

        async def landed() -> httpx.Response:
            for _ in range(turns(n)):
                await asyncio.sleep(0)
            return await answer

        return landed()

    patched.setattr(FakeBackend, "respond", late)


# The cap's last cell, more than Max speed sends before the first lands; each is held at $0.0193.
_CUT_AT_CELL, _CUT_CELL_USD = 20, 0.001


async def _cut_walk(world: World) -> tuple[StopReason, list[str]]:
    """One walk at a time at Max speed, the cap lowered under what the calls out hold as the first
    lands: how it ended, and each cell sent."""
    hop, backend = await world.minted(), world.net.backend
    backend.cell_usd = _CUT_CELL_USD
    usd = (_CUT_AT_CELL - 0.5) * _CUT_CELL_USD
    caps = [ChangeRunLimitsPayload(**hop.model_dump(), budget=Budget(usd=usd))]

    async def lower() -> None:
        while caps:
            await _acted_at_terminal(world.stores, caps.pop())

    await _acted_at_terminal(world.stores, _max_speed(hop))
    backend.before_answer = lower
    ran = await world.resume(hop)
    return ran.result.end.reason, sorted(query for _, query, _ in backend.sent)


# Two runs, differing in nothing but the order their calls land in.
def test_a_capped_walk_ends_at_the_same_cell_whatever_order_its_calls_land_in(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    ends = []
    orders: tuple[Callable[[int], int], ...] = (lambda n: 40 * n, lambda n: 40 * (16 - n % 16))
    for order in orders:
        with monkeypatch.context() as patched:
            _answered_late(patched, order)
            ends.append(shared_run(tmp_path_factory, _cut_walk).made)
    reason, sent = ends[0]
    assert reason is StopReason.SPEND_BUDGET and len(sent) == _CUT_AT_CELL, (
        f"{reason}: {len(sent)} cells sent, with room on settled spend for {_CUT_AT_CELL}"
    )
    assert ends[1] == ends[0], f"another latency cut the walk at {len(ends[1][1])} cells"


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
    assert recorded == pytest.approx(book.spent.sent_usd), (
        "no reply reported a cost: each record is priced at our rate, and the ceiling binds on that"
    )
    assert any(isinstance(o, SendRefusedError) for o in outcomes), "the ceiling never bound"
    # A send the cancel cut mid-flight closes at unknown, held at its bound; a timeout at nothing.
    unread = [r for r in records if r.price.read == "unread"]
    assert unread and book.spent.unreported_usd > 0.0, "a send cut mid-flight closed at nothing"
    assert len(unread) <= sum(isinstance(o, asyncio.CancelledError) for o in outcomes)
    assert len(records) - len(unread) == sum(not isinstance(o, BaseException) for o in outcomes), (
        "a reply left no bill, or a failed send left one"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_killed_hold_is_out_while_its_job_holds_and_costs_nothing_after(tmp_path: Path, offline: Router) -> None:
    burst_ledger, _, _ = _burst(tmp_path, offline)
    recorded = sum(r.price.rate_priced_usd or 0.0 for r in _token_bills(burst_ledger))
    charges = (stores := account_stores("the test")).charges
    # The burst's own sends cut mid-flight, held at their bound whatever befalls the killed one.
    cut_unread = spent_under(charges, burst_ledger.path).host.unreported_usd
    reaped = _live_job(stores)
    # A hard exit runs no `finally`: the hold written ahead of the call is held while its job
    # holds, and ends with no bill once the job's hold closes.
    killed = Hold(
        hold_id="killed",
        on="account",
        parent=reaped,
        key_source="host",
        bound=Budget(usd=_HOLD_USD, tokens=2_100),
        resource="optimizer",
        node="o",
        ledger=charges.held_on(burst_ledger.path),
    )
    own = {"hold_id": reaped, "parent": None, "resource": None, "node": None, "ledger": None}
    booked(charges, killed.model_copy(update=own), killed)
    job = SpendBook(charges=charges, hold_id=reaped, metered_on=None, meters="bill")
    assert job.count().out.usd_amount == pytest.approx(_HOLD_USD), "a send out under a live job was not held"
    booked(charges, Release(hold_id=reaped))
    account = spent_under(charges, burst_ledger.path).host
    assert account.used_usd == 0.0, "a price off our rate table was read as spent"
    assert account.rate_priced_usd == pytest.approx(recorded), "the rate-priced sum moved"
    assert account.unreported_usd == pytest.approx(cut_unread), "the killed send still cost something"
    assert job.count().out.usd_amount == 0.0, "a killed send whose job closed was still held"


@pytest.mark.usefixtures("run_bound")
def test_a_bill_naming_no_price_closes_its_hold_in_tokens_and_keeps_its_money_held(tmp_path: Path) -> None:
    charges = _charges()
    bare = CycleEventLog(tmp_path / "bare" / "ledger.jsonl")
    on_bare = charges.held_on(bare.path)
    booked(
        charges,
        Hold(
            hold_id="bare",
            on="account",
            parent=None,
            key_source="host",
            bound=Budget(usd=_HOLD_USD, tokens=2_100),
            resource="optimizer",
            node="o",
            ledger=on_bare,
        ),
    )
    booked(charges, bill_of("bare", tokens=49))
    assert spent_under(charges, bare.path).host.unreported_usd == pytest.approx(_HOLD_USD), (
        "a priceless bill freed its hold"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_settled_call_leaves_the_money_fold_at_the_next_line(tmp_path: Path) -> None:
    book = spend_book(1.0)
    bound = SendBound(input_tokens=0, output_tokens=100, usd=0.01)
    with _billing_on(CycleEventLog(tmp_path / "ledger.jsonl"), book):
        sends = [Admission(book, _OPTIMIZER, bound, model=None, provider=None, paid_by="host") for _ in range(3)]
        for send in sends:
            send.close(_billed(Billed(TokenAccount(input=10, output=5), 0.001)))
        Admission(book, _OPTIMIZER, bound, model=None, provider=None, paid_by="host")
    money = money_on(book.charges.path)
    assert set(money.holds) == set(money.open) and len(money.open) == 2, (
        "a settled call stayed in the fold past its settle"
    )
    assert money.drawn[book.hold_id].total.sent_usd == pytest.approx(0.003), (
        "a call that left the fold took its bill off the job's hold"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_nested_runs_replay_is_metered_on_its_roots_ledger(built_stores: Stores) -> None:
    built_stores.campaigns.mint_cycle(outer := CycleHop(campaign_id="outer__000001", cycle_id="c0"))
    root = CycleEventLog(built_stores.campaigns.ledger(outer))
    inner_ledgers = minted_inner_tree(built_stores, outer.campaign_id, outer.cycle_id).campaigns
    hops = [CycleHop(campaign_id="innerds__20260101-000000", cycle_id=f"inner-cycle-{n}") for n in (0, 1)]
    inner_ledgers.mint_cycle(hops[1])
    nested, benched = (CycleEventLog.open(CycleDir(inner_ledgers.cycle_dir(h))) for h in hops)
    book = spend_book(0.05, meters="search_incurred", metered_on=root.path)
    book.ledger = root
    inner = spend_book(5.0, spawner=book)
    price = telemetry.call_price(
        "optimizer",
        TokenAccount(input=10, output=5),
        model=None,
        provider=None,
        served_by=None,
        cost_usd=0.01,
        recorded=None,
    )
    with _billing_on(nested, inner):
        telemetry.emit_replay_usage(
            node="cell", usage=TokenAccount(input=10, output=5), duration_s=0.0, price=price, served_by=None
        )
    metered = built_stores.campaigns.cycle_metered(outer, "search_incurred").usd_amount
    assert metered == pytest.approx(0.01) == book.spent.sent_usd, (
        "a nested run's replay reached its root's search-incurred meter at another price"
    )
    # Spawned by the root's bench pass: the bench's price on the root, the call's own kind inside.
    with scoped(filed_as="bench"), scoped(book=book):
        _, spawner = enter_inner_cell(
            _inner_seat(built_stores, inner_cells("potter"), opens=False)[0].spawn, built_stores.campaigns, "c", None
        )
        with _billing_on(benched, spend_book(5.0, spawner=book, kind=spawner.kind)):
            telemetry.emit_replay_usage(
                node="cell",
                usage=TokenAccount(input=10, output=5),
                duration_s=0.0,
                price=telemetry.call_price(
                    "optimizer",
                    TokenAccount(input=10, output=5),
                    model=None,
                    provider=None,
                    served_by=None,
                    cost_usd=0.01,
                    recorded=None,
                ),
                served_by=None,
            )
    assert [r.price.kind for r in _token_bills(benched)] == ["optimizer"], (
        "an inner run filed its own call as the bench pass that spawned it"
    )
    by_kind = built_stores.campaigns.spend(outer, LEDGER_SPEND).spend.by_kind
    metered = built_stores.campaigns.cycle_metered(outer, "search_incurred").usd_amount
    assert metered == pytest.approx(0.01), "a nested run a bench pass spawned was metered as the search's spend"
    assert by_kind["bench"].incurred_usd == pytest.approx(0.01), (
        "a nested run a bench pass spawned did not read under the bench's kind"
    )


def test_a_bill_landing_after_a_read_reprices_the_part_that_read_saw_unpriced(built_stores: Stores) -> None:
    built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id="late__000001", cycle_id="c0"))
    ledger = CycleEventLog(built_stores.campaigns.ledger(hop))
    charges = built_stores.charges
    record = sent_call(charges, ledger.path, 0.25)
    assert isinstance(record.money, SentPart)
    held = money_on(charges.path).holds[record.money.hold_id]
    late = record.model_copy(update={"money": SentPart(hold_id="late", part=0, kind="optimizer")})
    ledger.append(late)
    before = built_stores.campaigns.spend(hop, LEDGER_SPEND).spend
    assert before.unpriced_tokens > 0 and before.total_used_usd == 0.0, "an unbilled part read as priced"
    booked(charges, held.model_copy(update={"hold_id": "late"}), bill_of("late", 0.25))
    after = built_stores.campaigns.spend(hop, LEDGER_SPEND).spend
    assert after.unpriced_tokens == 0 and after.total_used_usd == pytest.approx(0.25), (
        "a read kept its part unread past the bill that priced it"
    )


def test_a_restarted_spend_banks_only_the_parts_past_its_checkpoint_and_reads_each_round_as_banked(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id="banked__000001", cycle_id="c0"))
    ledger, charges = CycleEventLog(built_stores.campaigns.ledger(hop)), built_stores.charges
    ledger.append(*(sent_call(charges, ledger.path, 0.25, round=n % 2) for n in range(4)))
    built_stores.campaigns.spend(hop, LEDGER_SPEND)
    ledger.append(sent_call(charges, ledger.path, 0.5, round=2))
    banked: list[TokenUsageRecord] = []
    real = SpendRollup.bank

    def counted(self: SpendRollup, part: TokenUsageRecord, *args: Any, **kwargs: Any) -> None:
        banked.append(part)
        real(self, part, *args, **kwargs)

    with monkeypatch.context() as restarted:
        restarted.setattr(LedgerIndex, "_registry", OrderedDict())
        restarted.setattr(SpendRollup, "bank", counted)
        after = built_stores.campaigns.spend(hop, LEDGER_SPEND)
    assert {part.round for part in banked} == {2}, "a restart priced the parts its checkpoint holds banked again"
    by_round = {n: rollup.total_used_usd for n, rollup in after.by_round.items()}
    assert by_round == {0: 0.5, 1: 0.5, 2: 0.5}, "a resumed bank read another round's spend"


@pytest.mark.usefixtures("run_bound")
def test_a_key_two_cycles_of_one_campaign_read_is_priced_once(tmp_path: Path) -> None:
    campaign = tmp_path / "campaign"
    rescope(priced=campaign)
    claims = []
    for cycle in ("a", "b"):
        with scoped(ledger=laid_ledger(campaign_cycles_dir(campaign) / cycle)):
            claims.append(telemetry.claim_campaign_price("cell"))
    assert claims == [True, False], "a second cycle of the campaign priced a key again"


def test_a_malformed_host_catalogue_row_is_refused_never_read_past() -> None:
    _host_catalogue("models:\n  gpt-x:\n    accepts: {reasoning_effort: [low]}\n")
    with pytest.raises(FileUnreadableError):
        resolve_model_capabilities("gpt-x", "openai")


def _host_catalogue(text: str) -> None:
    host_catalogue().parent.mkdir(parents=True, exist_ok=True)
    host_catalogue().write_text(text, encoding="utf-8")


def test_a_host_catalogue_row_lies_over_the_shipped_row_and_adds_a_model() -> None:
    # A host section replaces the shipped one whole; the sections it names no other stay shipped.
    _host_catalogue(
        "models:\n"
        "  openai/gpt-oss-20b:\n    profile: {min_max_tokens: 4000, default_route: [Fireworks]}\n"
        "  org/model-c:\n"
        "    profile: {refuses_efforts: [none], default_route: [Together]}\n"
        "    accepts: {reasoning_efforts: [none, low, high], context_length: 200000}\n"
        "    rate: {openrouter: {input_usd_per_mtok: 0.2, output_usd_per_mtok: 0.8}}\n"
    )
    routes = default_routes()["openrouter"]
    assert (routes["openai/gpt-oss-20b"], routes["openai/gpt-oss-120b"]) == (["Fireworks"], ["Cerebras"]), (
        "a host row did not move its route, or moved a row it does not name"
    )
    overridden = resolve_model_capabilities("openai/gpt-oss-20b", "openrouter")
    assert overridden.refused_efforts == [], "the shipped profile outlived the host's"
    added = resolve_model_capabilities("org/model-c", "openrouter")
    assert (added.reasoning_efforts, added.context_length) == (["low", "high"], 200000), (
        f"{added}: a host-only model is not offered as its row claims, measured narrowing"
    )
    assert (added.input_usd_per_mtok, added.output_usd_per_mtok) == (0.2, 0.8), (
        "a host-typed rate does not price a model no list holds"
    )
    assert sent_llm_bound("node", ("org/model-c", "openrouter"), 100, attempts=1).input_tokens == (200000), (
        "a host-only model's sends have no bound"
    )


async def test_a_fresh_installs_first_catalogue_fetch_lands_its_snapshot(offline: Router) -> None:
    offline.catalogue = [{"id": "openai/gpt-x"}]
    assert await ensure_model_capabilities() == 1, "a fetched catalogue wrote no snapshot"
    assert await ensure_model_capabilities() == 0, (
        "a fresh install's snapshot never landed, so every run refetches the catalogue"
    )


def test_a_rates_file_rewritten_under_a_live_reader_reprices_its_next_lookup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rates = tmp_path / "rates.json"
    monkeypatch.setattr(pricing, "BUNDLED_PATH", rates)
    for usd in (0.000001, 0.0000025):
        row = {"input_cost_per_token": usd, "output_cost_per_token": usd}
        listed = {"models": {"gpt-x": row | {"lister": "openai"}}}
        rates.write_text(json.dumps(listed), encoding="utf-8")
        assert _priced(pricing.lookup_rate("gpt-x", "openai")) == (usd, usd, None, None), (
            "a rewritten rates file left the reader on the rates it read before"
        )


def test_a_book_v0_8_21_wrote_with_a_nested_runs_holds_bills_and_files_the_same(built_stores: Stores) -> None:
    # As v0.8.21 filed them: a nested run's job hold named no kind; a job's hold is the one with
    # no node, so a call's node files under the nested job, the set-aside stays no job's.
    def hold(hold_id: str, parent: str | None, resource: TokenUsageKind | None, node: str | None) -> Hold:
        return Hold(
            hold_id=hold_id, on="account", parent=parent, key_source="host", bound=Budget(usd=1.0),
            resource=resource, node=node, ledger="l" if node == "l1_generate" else None,
        )  # fmt: skip

    book = built_stores.charges
    call = bill_of("call", 0.1)
    booked(book, hold("outer", None, None, None), hold("aside", "outer", "bench", None))
    booked(book, hold("cell", "outer", "backend", "backend_cell"), hold("inner", "cell", None, None))
    booked(book, hold("call", "inner", "optimizer", "l1_generate"), call, Release(hold_id="aside"))
    money = money_on(book.path)
    assert account_bill(book).host.used_usd == pytest.approx(0.1), "a base book billed otherwise"
    assert set(money.by_node) == {("inner", "l1_generate")}, (
        "a call of a base book's nested run filed its node under another job"
    )
    assert money.drawn["outer"].host.used_usd == pytest.approx(0.1), "a bill skipped its job"


@pytest.mark.usefixtures("run_bound")
def test_a_nested_runs_send_is_admitted_by_both_books_and_billed_on_its_roots_ledger(
    tmp_path: Path, offline: Router
) -> None:
    _priced_wire(offline)
    root = CycleEventLog(tmp_path / "root.jsonl")
    book = spend_book(0.05)
    book.ledger = root
    nested = CycleEventLog(tmp_path / "nested.jsonl")
    inner = spend_book(5.0, spawner=book)
    inner.ledger = nested
    with _billing_on(nested, inner):
        jumping_clock(_owned_chat("inner", "nested"))
    assert _token_bills(root) == [], "a nested send was copied onto its root's ledger"
    assert [(r.node, r.root_filing) for r in _token_bills(nested)] == [
        ("inner", RootFiling(round=None, role=None, arm=None))
    ], "a nested send was not filed once, on its own ledger, in its root's round, kindless"
    assert _unpriced_sends(nested) == 0, "a billed nested send stayed held"
    metered_usd = book.spent.sent_usd
    assert 0.0 < metered_usd == pytest.approx(spent_under(book.charges, root.path).total.sent_usd), (
        "the root's book read another bill than the account's book files on its ledger"
    )
    assert inner.spent.sent_usd == pytest.approx(metered_usd), "the nested book counted another bill than its root's"
    room = (_room(inner), _room(book))
    past_root = SendBound(input_tokens=0, output_tokens=0, usd=0.06)
    with pytest.raises(SendRefusedError):
        inner.hold(past_root, _OPTIMIZER, what="past the root", paid_by="host", ledger="r")
    assert (_room(inner), _room(book)) == room, (
        "a nested send past its ROOT's ceiling was admitted on its own book's room, or held half-way"
    )
    held = SendBound(input_tokens=600, output_tokens=1500, usd=_HOLD_USD)
    with _billing_on(nested, inner):
        Admission(
            inner, CallLabel("priceless", "optimizer"), held, model="m:nitro", provider="openrouter", paid_by="host"
        ).close(_billed(Billed(TokenAccount(input=600, output=100), None)))
    assert _unpriced_sends(nested) == 1, "a nested priceless send was held off its own ledger"
    assert book.spent.unreported_usd == pytest.approx(_HOLD_USD), (
        "a nested priceless send stayed held on its own book and freed its root's"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_run_spawned_under_a_cell_the_book_let_go_is_decided_by_its_spawners_job(tmp_path: Path) -> None:
    # A cell the book let go is none of its spawner's, so the spawner's job decides: ended, a run
    # spawned in the cell or past it is refused and holds nothing; live, it draws on that job.
    stores = account_stores("the test")
    registry = JobRegistry.attach(stores.jobs_dir)
    for cell, in_scope, ended in (("past", None, True), ("in", "in", True), ("live", "live", False)):
        book = spend_book(0.05)
        book.ledger = CycleEventLog(tmp_path / f"{cell}.jsonl")
        stores.charges.file(Hold.account(cell, Budget(usd=0.01), parent=book.hold_id))
        stores.charges.release(cell)
        if ended:
            stores.charges.release(book.hold_id)
        refused, job_id = None, ""
        try:
            with scoped(reservation=in_scope):
                spawner = Spawner(book, "bench", None, None, book.ledger.path)
                ask = LaunchAsk(None, None, Budget(), (), spawner=spawner)
                holder = CampaignLaunch("ds1", slot="spawner")
                (opening,) = request_jobs(stores=stores, job_registry=registry, holder=holder, asks=(ask,))
                job_id = opening.job_id
        except PotterError as error:
            refused = error.code
        filed = money_on(stores.charges.path).holds.get(job_id)
        drew = None if filed is None else filed.parent
        assert (refused, drew) == (("spawner_ended", None) if ended else (None, book.hold_id)), (
            f"{cell}: the spawn was refused {refused} and drew on {drew}"
        )


# One journey: the delete meets the bills the inner run filed before it.
@pytest.mark.usefixtures("run_bound")
def test_an_l4_campaign_bills_its_inner_runs_sends_at_their_spawners_kind_through_its_delete(
    built_stores: Stores, offline: Router
) -> None:
    _priced_wire(offline)
    stores, outer = built_stores, CycleHop(campaign_id="outer__000001", cycle_id="c0")
    stores.campaigns.mint_cycle(outer)
    inner_dir = minted_inner_tree(stores, outer.campaign_id, outer.cycle_id).projects_root
    inner = CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0")
    nested = CycleEventLog.open(CycleDir(inner_tree(stores, (outer,)).campaigns.cycle_dir(inner)))
    root = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(outer)))
    book = spend_book(1.0, meters="search_incurred", metered_on=root.path)
    book.ledger = root
    with _billing_on(root, book):
        jumping_clock(_owned_chat("own"))
    own = account_bill(stores.charges).total.sent_usd
    # Spawned by the root's bench pass: the root files its send as bench, which search skips.
    with _billing_on(nested, spend_book(5.0, spawner=book, kind="bench")):
        jumping_clock(_owned_chat("inner", "nested"))
    billed = account_bill(stores.charges).total.sent_usd

    def campaign() -> tuple[float, float, float]:
        return (
            campaign_spend(stores.base_dir, stores.charges, outer.campaign_id).total.sent_usd,
            stores.campaigns.metered_spend(outer.campaign_id, "bill").usd_amount,
            stores.campaigns.metered_spend(outer.campaign_id, "search_incurred").usd_amount,
        )

    assert 0.0 < own < billed and campaign() == pytest.approx((billed, billed, own)), (
        "an L4 campaign left out its inner run's send, or metered a bench pass's as its search"
    )
    assert stores.campaigns.delete_campaign(outer.campaign_id, keep_results=False)
    assert not inner_dir.exists(), "the delete left the campaign's inner tree"
    assert campaign() == pytest.approx((billed, billed, own)), (
        "a delete took an L4 campaign's bill, or its inner run's, or banked it twice"
    )


@pytest.mark.usefixtures("run_bound")
async def test_a_nested_runs_provider_hold_is_filed_once_on_its_own_ledger(tmp_path: Path) -> None:
    root, nested = (CycleEventLog(tmp_path / f"{name}.jsonl") for name in ("root", "nested"))
    book = spend_book(0.05)
    book.ledger = root
    pacing = Backpressure("openai")
    with _billing_on(nested, spend_book(5.0, spawner=book)):
        pacing.throttled(0, headers=None, body="slow down")
        pacing.throttled(0, headers=None, body="slow down")
        pacing.eased(1)
    kinds = [type(r).__name__ for r in ledger_records(nested)]
    assert kinds == ["ProviderHoldRecord", "ProviderEasedRecord"], (
        "a nested run's hold was not filed once, with its end, on the ledger whose send heard it"
    )
    assert ledger_records(root) == [], "a nested run's provider hold was copied onto its root's"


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


async def test_an_outers_ceiling_binding_on_two_inner_runs_at_once_ends_its_run(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores, backend, outs = world.stores, world.net.backend, set[int]()
    launched_bank(stores, world.net, samples(8, "TRUE"))
    l4_panel(stores, world.net, world.scratch)
    # Two cells out hold $0.0386, and each inner run's own share is the outer's whole room.
    outer = runnable_definition(resolve_dataset(stores, L4_PANEL))
    raw = dict(dataset_campaign_block(outer))
    raw["optimization"] = raw["optimization"] | {"budget": {"usd": 0.03}}
    raw |= {"dataset_split": {"bench": 0, "demo": 0}, "task_framing": "off"}
    async with init_services(outer, stores=stores) as session:
        layers = ConfigLayers.over_defaults(raw)
        (running,) = await minted_now(*laid_session(session, layers))
    await _acted_at_terminal(stores, _max_speed(running.hop))
    backend.cell_usd = 0.002

    async def inner_runs_open() -> None:
        held = money_on(stores.charges.path).open.values()
        outs.add(sum(hold.node is None and hold.resource == "backend" for hold in held))

    backend.before_answer = inner_runs_open
    _answered_late(monkeypatch, lambda _n: 200)
    async with asyncio.timeout(60):
        ran = await world.resume(running.hop)
    assert max(outs) == 2, "vacuous: the ceiling never bound two inner runs at once"
    assert ran.result.end.reason is StopReason.SPEND_BUDGET, ran.result.end
