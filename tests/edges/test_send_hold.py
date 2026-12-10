"""What a send is held at (`infrastructure/llm/spend_book.py`): each call's hold, read after the
bills before it."""

import asyncio
import contextlib
import json
import os
import subprocess
import threading
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any, get_args

import httpx
import offline_world
import pytest
from factories import fact_root, priced, replayed_call
from offline_world import Hang, Router
from world import World

from edges.factories import booked, jumping_clock, run_wiring, sent_call, spend_book
from edges.spend_world import (
    _BENCH,
    _OPTIMIZER,
    _armed,
    _at,
    _bill,
    _billed,
    _billing_on,
    _change_run_limits,
    _drawn,
    _held,
    _minted,
    _room,
    _stopped_on,
)
from promptpotter.application.bench.fork import stand_held_budget
from promptpotter.application.commands.dispatcher import CommandDispatcher
from promptpotter.application.jobs.launcher.admission import declare_round_allowance
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.run_stop import run_end
from promptpotter.application.scoring.sample_measurement import measure_sample
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain.command_events import CommandRecord
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import CancelQueuedRunPayload
from promptpotter.domain.cycle_paths import CycleDir, WorkspaceDir
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import BankedSpend, CallPrice, Hold, Release, ReplayPart
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.domain.spend import Budget, CeilingMeter, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import base, pricing
from promptpotter.infrastructure.llm.spend_book import (
    Admission,
    Billed,
    CallLabel,
    SendBound,
    SpendBook,
    admitted,
    reserved,
)
from promptpotter.infrastructure.producer_lock import this_producer
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store import io
from promptpotter.infrastructure.store.command_log import CommandBook, CommandLog
from promptpotter.infrastructure.store.io import read_lines
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import ConflictError, ErrorCategory, SendRefusedError
from promptpotter.shared.identity import SYSTEM_PRINCIPAL

_CELL = CallLabel("cell", "backend")


def test_a_hold_and_a_refund_are_fsynced_and_a_settle_is_flushed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A hold lost to a crash bills less than was spent; a settle lost leaves its hold out.
    book, bound = ChargeBook(tmp_path), Budget(usd=0.2, tokens=0)
    spent = BankedSpend(used_usd=0.1, rate_priced_usd=0.0, used_tokens=5, unpriced_tokens=0)
    price = CallPrice(kind="backend", model=None, provider=None, read="reported", usd=0.1)
    fsyncs, real_fsync = list[int](), os.fsync

    def spied(fd: int, *args: Any, **kwargs: Any) -> None:
        fsyncs.append(fd)
        real_fsync(fd, *args, **kwargs)

    acts: list[tuple[str, Callable[[], object], int]] = [
        ("hold", lambda: book.file(Hold.account("h1", bound, parent=None)), 1),
        ("settle", lambda: book.settle("h1", "host", [(price, 5)]), 0),
        ("release", lambda: book.release("h1"), 0),
        ("refund", lambda: book.refund(tmp_path / "unit", spent), 1),
    ]
    for verb, act, synced in acts:
        fsyncs.clear()
        with monkeypatch.context() as spy:
            spy.setattr(os, "fsync", spied)
            act()
        assert len(fsyncs) == synced, f"{verb} fsynced {fsyncs}"


@pytest.mark.usefixtures("account_bound")
def test_a_settle_lands_its_bills_and_its_close_in_one_locked_write(
    built_stores: Stores, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Two writes would let a crash or another writer land between one part's bill and the next.
    locked, real_lock = list[Path](), io.write_lock

    def spied_lock(path: Path) -> contextlib.AbstractContextManager[None]:
        locked.append(path)
        return real_lock(path)

    with (
        scoped(ledger=CycleEventLog(tmp_path / "ledger.jsonl")),
        scoped(book=spend_book(1.0)),
        admitted(
            CallLabel("backend", "backend"),
            SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
            model="openai/gpt-4o",
            provider="openrouter",
            paid_by="host",
        ) as parts,
        monkeypatch.context() as spy,
    ):
        before = len(read_lines(built_stores.charges.path))
        spy.setattr(io, "write_lock", spied_lock)
        parts.close(
            _billed(Billed(TokenAccount(input=10, output=5), 0.02), Billed(TokenAccount(input=10, output=5), 0.03))
        )
    landed = [json.loads(row)["record_type"] for row in read_lines(built_stores.charges.path)]
    assert landed[before:] == ["bill", "bill"], "a settle left a bill off"
    assert locked.count(built_stores.charges.path) == 1, "a settle took the book's lock twice"


def test_a_duplicate_key_refuses_inside_the_write_under_two_writers(tmp_path: Path) -> None:
    # A key matched before the lock lets two writers both file it, and both act.
    jobs = tmp_path / "jobs"
    first, second = (CommandLog(WorkspaceDir(tmp_path), jobs) for _ in range(2))
    inside, go, answers = threading.Event(), threading.Event(), list[str]()
    real_book = first.book

    def stalled() -> CommandBook:
        inside.set()
        go.wait()
        return real_book()

    filer = this_producer(jobs)
    asked = {
        command_id: CommandRecord(
            command_id=command_id,
            kind=CommandKind.CANCEL_QUEUED,
            payload=CancelQueuedRunPayload(job_id="j1"),
            idempotency_key="k1",
            act_digest="d1",
            issued_by=SYSTEM_PRINCIPAL,
            subject="campaign:c1",
            filer=filer,
        )
        for command_id in ("c1", "c2")
    }

    def filing(log: CommandLog, command_id: str) -> None:
        try:
            log.file(asked[command_id])
            answers.append("filed")
        except ConflictError as refused:
            answers.append(refused.code)
        finally:
            inside.set()

    first.book = stalled  # type: ignore[method-assign]
    threads = [threading.Thread(target=filing, args=(first, "c1"))]
    threads[0].start()
    inside.wait()
    threads.append(threading.Thread(target=filing, args=(second, "c2")))
    threads[1].start()
    go.set()
    for thread in threads:
        thread.join()
    assert sorted(answers) == ["filed", "idempotency_key_acting"], f"two writers answered {answers}"


@pytest.mark.usefixtures("run_bound")
def test_a_remote_cell_open_at_the_runs_wall_clock_is_cut_on_it(world: World) -> None:
    async def cut_cell() -> tuple[SpendBook, MeasuredCell, float]:
        loop = asyncio.get_running_loop()
        async with world.opened() as session:
            world.net.backend.faults = {"/matches": [Hang()]}
            # The book's clock is real seconds: it opens where the wait does, so the session's opening spends none of it.
            clock = spend_book(None, usd_reserve=None, wall_clock_s=30.0)
            began = loop.time()
            with scoped(book=clock):
                row = await measure_sample(session.bank.samples[0], session, session.pipeline_params)
        return clock, row, loop.time() - began

    clock, row, waited = jumping_clock(cut_cell())
    assert row.error_category == ErrorCategory.HALTED, (
        "a cell open at the wall clock's edge ended as anything but a HALTED cut"
    )
    assert waited == pytest.approx(30.0, abs=1.0), (
        f"the cell ran {waited:.0f}s: its envelope, not the run's clock, bounded it"
    )
    clock.opened -= 31.0
    assert _stopped_on(clock) is StopReason.WALL_CLOCK, "a run past its wall clock was not stopped on it"


@pytest.mark.usefixtures("run_bound")
def test_a_cell_row_carries_the_category_its_sends_close_decided(world: World) -> None:
    async def downed_cell() -> MeasuredCell:
        async with world.opened() as session:
            down = httpx.Response(503, json={"detail": "down"})
            world.net.backend.faults = {"/matches": [down] * 12}
            with scoped(book=spend_book(None, usd_reserve=None)):
                return await measure_sample(session.bank.samples[0], session, session.pipeline_params)

    row = jumping_clock(downed_cell())
    assert row.error_category == ErrorCategory.SERVER, (
        f"a 5xx past its resends reached the row as {row.error_category}, not the close's SERVER"
    )


@pytest.mark.usefixtures("run_bound")
def test_every_level_holds_a_sends_whole_bound_whatever_such_sends_billed_before() -> None:
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.125)
    for reserve in (0.5, None, 1.0):
        own = spend_book(0.5, usd_reserve=reserve)
        assert own.fits(worst, paid_by="host") == 4, f"reserve {reserve}: the bound holds"
        held = [own.hold(worst, _CELL, what="cell", paid_by="host", ledger="cells.jsonl") for _ in range(4)]
        with pytest.raises(SendRefusedError):
            own.hold(worst, _CELL, what="cell", paid_by="host", ledger="cells.jsonl")
        for hold in held:
            booked(own.charges, _bill(hold, worst.usd or 0.0))
        assert own.exhausted() is ErrorCategory.SPEND_CEILING, f"reserve {reserve}: billed, no stop"


# Each call's hold is read after the bills before it: the mean moves with every one.
@pytest.mark.usefixtures("run_bound")
def test_with_overshoot_on_a_call_holds_its_nodes_mean_bill_in_the_run_after_the_first(
    tmp_path: Path, built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    book = _armed(built_stores, hop, _held(built_stores, jobs, Budget(usd=1.0)))
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.10)

    def held(node: str, billed: float, on: SpendBook = book) -> Budget:
        """What a call of *node* is held at, which then bills *billed* on 100 tokens."""
        with _billing_on(CycleEventLog(tmp_path / "calls.jsonl"), on):
            call = Admission(on, CallLabel(node, "optimizer"), worst, model=None, provider=None, paid_by="host")
            bound = list(money_on(built_stores.charges.path).holds.values())[-1].bound
            call.close(_billed(Billed(TokenAccount(input=60, output=40), billed)))
        return bound

    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    assert held("judge", 0.02) == worst.budget, "a node's first call held less than its worst case"
    assert held("judge", 0.04) == Budget(usd=0.02, tokens=100), (
        "a node's second call held another figure than its first call's bill"
    )
    assert held("judge", 0.05).usd == pytest.approx(0.03), "the hold is not the node's mean bill"
    assert held("other", 0.01) == worst.budget, "another node's bills sized a node's first call"
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=False)
    assert held("judge", 0.01) == worst.budget, "overshoot off still held a call below its worst"
    # An inner run arms no cycle of its own: its root's switch sizes its calls (decision 23).
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    book.ledger = CycleEventLog(tmp_path / "calls.jsonl")
    inner = spend_book(5.0, spawner=book)
    held("judge", 0.02, inner)
    assert held("judge", 0.04, inner) == Budget(usd=0.02, tokens=100), (
        "an inner run held a call at its worst case under its root's overshoot switch"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_bill_past_its_overshoot_hold_draws_on_the_run_and_the_dashboard_serves_it(
    built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    ledger = CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(hop)))
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    book = _armed(built_stores, hop, _held(built_stores, jobs, Budget(usd=1.0)))
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.10)
    with _billing_on(ledger, book):
        for billed in (0.02, 0.05):
            Admission(book, CallLabel("judge", "optimizer"), worst, model=None, provider=None, paid_by="host").close(
                _billed(Billed(TokenAccount(input=60, output=40), billed))
            )
    money = money_on(built_stores.charges.path)
    assert money.drawn[book.hold_id].total.sent_usd == pytest.approx(0.07), (
        "a bill past its hold drew less than its whole bill on the run's hold"
    )
    assert _room(book).usd == pytest.approx(0.93), "the share counted only what was held"
    dash = served_dashboard(built_stores, hop)
    assert isinstance(dash, ServedDashboard) and dash.overshot is not None
    assert dash.overshot.calls == 1 and dash.overshot.usd == pytest.approx(0.03), (
        "the dashboard served another overshoot than the one call billed past its mean"
    )
    assert dash.run_limits.overshoot, "the dashboard served the switch off"


def test_an_overshoot_switched_on_before_the_launch_wires_its_cycle_is_served_on(
    built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    _change_run_limits(CommandDispatcher(built_stores, jobs), hop, Budget(), overshoot=True)
    built_stores.campaigns.append(hop, run_wiring())
    limits = built_stores.campaigns.run_limits(_at(built_stores, hop))
    assert limits is not None and limits.overshoot, (
        "a standing switch landing before the wiring was dropped from the served limits"
    )


def test_a_launch_standing_its_held_budget_keeps_the_pause_its_allowance_declared(
    built_stores: Stores, offline: Router
) -> None:
    hop = _minted(built_stores, offline).hop
    # A launch stepping four rounds from round 1 declares its pause at 4.
    declare_round_allowance(built_stores, hop, resumed_from_round=1, step_rounds=4)
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    held = _held(built_stores, jobs, Budget(usd=1.0), standing=Budget(rounds=2))
    stand_held_budget(built_stores, hop, held)
    standing = built_stores.campaigns.read_standing_budget(hop)
    assert standing.budget.rounds == 2 and standing.pause_at_round == 4, (
        "standing the held budget dropped the pause the launch's allowance declared"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_sends_room_is_the_ceiling_less_bills_unpriced_sends_and_the_set_aside() -> None:
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.125)
    owed = spend_book(0.5)
    _drawn(owed, 0.125, priced=False)
    assert owed.fits(worst, paid_by="host") == 3, "a send no bill priced left its room open"
    owed.set_aside(0.25, 0, paid_by="host")
    assert owed.fits(worst, paid_by="host") == 1, "the search could spend what the bench was set aside"
    assert owed.exhausted() is None, "a set-aside read as spent"
    _drawn(owed, 0.125, priced=True)
    assert owed.fits(worst, paid_by="host") == 0 and owed.exhausted() is not None, (
        "a send's room is the ceiling less EVERYTHING owed: bills, unpriced sends, the set-aside"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_free_send_fits_at_exactly_nothing_left_and_never_once_overdrawn() -> None:
    free = SendBound(input_tokens=0, output_tokens=0, usd=0.0)
    book = spend_book(0.25)
    _drawn(book, 0.25, priced=True)
    assert book.fits(free, paid_by="host") > 0, "a send costing nothing was refused at nothing left"
    _drawn(book, 0.125, priced=True)
    assert (_room(book).usd, book.left(host=True).usd) == pytest.approx((-0.125, -0.125)), (
        "the remainder lost the overdraft a bill past its bound drew"
    )
    assert book.fits(free, paid_by="host") == 0, "an overdrawn book admitted a free send"


_ASK_INSIDE_AN_OUTAGE = """
import sys
from promptpotter.infrastructure.llm import pricing
world.upstream_dead = True
try:
    pricing.route_ceiling(sys.argv[1], "openrouter")
except pricing.PriceListUnreachableError:
    sys.exit(f"{world.rate_fetches} fetches" if world.rate_fetches else 0)
sys.exit("no outage")
"""


@pytest.mark.usefixtures("run_bound")
def test_a_price_list_that_could_not_be_fetched_is_an_outage_never_an_unpriced_call(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fetches: list[str] = []

    def down(url: str, **_kw: Any) -> Any:
        fetches.append(url)
        raise urllib.error.URLError("no route to host")

    async def held_twice() -> BaseException:
        with scoped(book=spend_book(1.0, usd_reserve=None)):
            for _ in range(2):
                with pytest.raises(pricing.PriceListUnreachableError) as outage:
                    await base.hold_ceiling("vendor/model-x", "openrouter")
        with scoped(book=spend_book()):
            assert await base.hold_ceiling("vendor/model-x", "openrouter") is None, (
                "an unbounded book refused a send over a list it never needs"
            )
        return outage.value

    with monkeypatch.context() as patched:
        patched.setattr(urllib.request, "urlopen", down)
        outage = asyncio.run(held_twice())
    assert len(fetches) == 1, f"{len(fetches)} fetches — one per send, each a full timeout"
    assert run_end(outage).reason is StopReason.PRICE_LIST_UNREACHABLE, "an outage read as no rate"
    held_back = subprocess.run(
        offline_world.child(_ASK_INSIDE_AN_OUTAGE, "vendor/model-x"),
        cwd=Path(__file__).resolve().parents[2],
        capture_output=True,
        text=True,
        check=False,
    )
    assert held_back.returncode == 0, f"a second process re-fetched inside the outage: {held_back}"


def _replayed(book: SpendBook, ledger: CycleEventLog, usd: float) -> None:
    """A replay as `telemetry.py::emit_replay_usage` files it: on its run's ledger, its meter on its run's book."""
    replay = replayed_call(kind="backend", node="n", input_tokens=10, output_tokens=5)
    assert isinstance(replay.money, ReplayPart)
    ledger.append(replay)
    book.file_replay(ledger.path, replay.money, priced(usd, kind="backend"))


@pytest.mark.usefixtures("run_bound")
def test_a_controlled_arms_ceiling_is_its_searchs_incurred_cost_a_replay_spends_no_bill(tmp_path: Path) -> None:
    metered = {meter: CycleEventLog(tmp_path / meter / "ledger.jsonl") for meter in get_args(CeilingMeter)}
    arm = spend_book(0.10, meters="search_incurred", metered_on=metered["search_incurred"].path)
    ordinary = spend_book(0.10, metered_on=metered["bill"].path)
    for book, meter in ((arm, "search_incurred"), (ordinary, "bill")):
        _replayed(book, metered[meter], 0.06)
        _replayed(book, metered[meter], 0.05)
    assert ordinary.exhausted() is None, "a replay billed nothing, so it spends no bill"
    assert arm.exhausted() == ErrorCategory.SPEND_CEILING, (
        "arms replay each other's cells: a ceiling on the BILL hands the second arm a bigger search"
    )


# The replays that spend the share read on from the bench pass's bill.
@pytest.mark.usefixtures("run_bound")
def test_a_bench_pass_eats_none_of_an_arms_search_budget_and_replays_spend_it(tmp_path: Path) -> None:
    searched = CycleEventLog(tmp_path / "fresh.jsonl")
    fresh = spend_book(0.10, meters="search_incurred", metered_on=searched.path)
    _replayed(fresh, searched, 0.09)
    pass_bound = SendBound(input_tokens=100, output_tokens=100, usd=5.0)
    # On the account's own key: one on the box's would meet the reserve (B2).
    benched = fresh.hold(pass_bound, _BENCH, what="bench pass", paid_by="user", ledger="b")
    booked(fresh.charges, Release(hold_id=benched))
    searched.append(
        sent_call(fresh.charges, searched.path, 5.0, kind="bench", key_source="user", node="b", output_tokens=1)
    )
    assert fresh.exhausted() is None, "the bench pass ate into the arm's search budget"
    # The pass's cells are backend cells filed as bench: admitted in the bucket they bill to.
    with (
        scoped(book=fresh),
        scoped(filed_as="bench"),
        reserved(CallLabel("cell", "backend"), pass_bound, paid_by="user"),
    ):
        pass
    # A replay draws no coupon: the search's share refuses once replays spend it.
    _replayed(fresh, searched, 0.02)
    small = SendBound(input_tokens=1, output_tokens=1, usd=0.02)
    with pytest.raises(SendRefusedError):
        fresh.hold(small, _OPTIMIZER, what="o", paid_by="host", ledger="o")


@pytest.mark.usefixtures("run_bound")
def test_the_stop_reads_settled_spend_never_what_a_call_out_holds() -> None:
    worst = SendBound(input_tokens=0, output_tokens=1000, usd=0.125)
    book = spend_book(0.10, usd_reserve=1.0)
    for billed, stops in ((0.06, None), (0.03, None), (0.02, StopReason.SPEND_BUDGET)):
        assert _stopped_on(book) is None, "a run halted with its settled spend inside its cap"
        out = book.hold(worst, _CELL, what="cell", paid_by="host", ledger="cells.jsonl")
        assert _stopped_on(book) is None, "a run halted on a hold above the bill it settled at"
        with pytest.raises(SendRefusedError):
            book.hold(worst, _CELL, what="beside it", paid_by="host", ledger="cells.jsonl")
        booked(book.charges, _bill(out, billed))
        assert _stopped_on(book) is stops, f"${billed} billed"
