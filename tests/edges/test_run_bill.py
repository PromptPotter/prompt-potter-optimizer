"""What a run is billed (`infrastructure/ledger`, `spend_book.py`): its bills filed and read back."""

import json
import sys
import threading
from pathlib import Path

import pytest
from factories import filed, filed_under, priced, replayed_call, workspace

from edges.factories import booked, laid_ledger, sent_call, spend_book
from edges.spend_world import _BENCH, _billing_on, _sent_on
from promptpotter.application.maintenance.archive_maintenance import purge_cold_store
from promptpotter.application.scoring.sample_measurement import emit_replayed_step_tokens
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_state import LEDGER_SPEND, spans_spend
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records.lineage import CycleMintedRecord, CycleStart
from promptpotter.domain.records.money import PricedKeyRecord, Release, ReplayPart
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.domain.spend import CeilingMeter, TokenUsageKind
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SendBound, SpendBook
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.run_scope import rescope
from promptpotter.infrastructure.store.io import read_lines
from promptpotter.infrastructure.store.layout import CycleLayout, campaign_cycles_dir
from promptpotter.infrastructure.store.read_model import money_on, read_line
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ErrorCategory, PayloadInvalidError
from promptpotter.shared.identity import IdentityContext, TenantId, UserId, default_identity


def _replayed(book: SpendBook, ledger: CycleEventLog, usd: float) -> None:
    """A replay as `telemetry.py::emit_replay_usage` files it: on its run's ledger, its meter on its run's book."""
    replay = replayed_call(kind="backend", node="n", input_tokens=10, output_tokens=5)
    assert isinstance(replay.money, ReplayPart)
    ledger.append(replay)
    book.file_replay(ledger.path, replay.money, priced(usd, kind="backend"), None)


@pytest.mark.usefixtures("run_bound")
def test_a_search_ceiling_meters_its_search_and_prices_a_reread_once_per_campaign(tmp_path: Path) -> None:
    # The bench grades past the search's ceiling; a launch's re-read of a cell its campaign priced is free.
    metered: tuple[tuple[CeilingMeter, TokenUsageKind, bool], ...] = (
        ("search_incurred", "optimizer", True),
        ("search_incurred", "bench", False),
        ("bill", "bench", True),
    )
    for meters, kind, binds in metered:
        assert spend_book(1.0, meters=meters).binds(kind) is binds, f"{meters} binds {kind}"
    # Arms replay each other's cells: a replay bills nothing, yet spends the search's share, which a bench
    # pass on the account's own key leaves whole. Each row: the replays, the bench pass, the stop on $0.10.
    spent: tuple[tuple[CeilingMeter, tuple[float, ...], float, ErrorCategory | None], ...] = (
        ("bill", (0.06, 0.05), 0.0, None),
        ("search_incurred", (0.06, 0.05), 0.0, ErrorCategory.SPEND_CEILING),
        ("search_incurred", (0.09,), 5.0, None),
    )
    for at, (meters, replays, bench_usd, stops) in enumerate(spent):
        searched = CycleEventLog(tmp_path / f"searched-{at}.jsonl")
        book = spend_book(0.10, meters=meters, metered_on=searched.path)
        for usd in replays:
            _replayed(book, searched, usd)
        if bench_usd:
            # On the account's own key: one on the box's would meet the reserve (B2).
            pass_bound = SendBound(input_tokens=100, output_tokens=100, usd=bench_usd)
            benched = book.hold(pass_bound, _BENCH, what="bench pass", paid_by="user", ledger="b")
            booked(book.charges, Release(hold_id=benched))
            searched.append(
                sent_call(
                    book.charges, searched.path, bench_usd, kind="bench", key_source="user", node="b", output_tokens=1
                )
            )
        assert book.exhausted() == stops, f"under {meters}, replays {replays} and a ${bench_usd} bench pass"
    campaign = tmp_path / "campaign"
    laid_ledger(campaign_cycles_dir(campaign) / "stopped").append(PricedKeyRecord(priced_key="k"))
    rescope(priced=campaign)
    reread: tuple[tuple[CeilingMeter, str, bool], ...] = (
        ("search_incurred", "k", True),
        ("search_incurred", "j", False),
        ("bill", "j", True),
    )
    for meters, key, free in reread:
        assert spend_book(1.0, meters=meters).replays_free(key) is free, (
            f"under {meters}, a re-read of {key} is {'billed' if free else 'free'}"
        )


@pytest.fixture
def ledger_index(tmp_path: Path) -> CycleEventLog:
    return laid_ledger(tmp_path / "index")


def _bill_calls(log: CycleEventLog, n: int, round: int | None = None, *, stores: Stores | None = None) -> None:
    """*stores*: the account a thread's sends bill to, which no run scope lends it."""
    for _ in range(n):
        _sent_on(
            stores or account_stores("a ledger's calls"),
            log,
            1.0,
            kind="backend",
            node="llm_only",
            model="openai/gpt-oss-20b",
            provider="openrouter",
            output_tokens=1,
            duration_s=1.0,
            round=round,
        )


def _seed(log: CycleEventLog, model: str) -> None:
    overlay = {"llm_only": {"model": model}}
    log.append(CycleMintedRecord(start=CycleStart(pipeline_overlay=overlay)))


def _tailed(log: CycleEventLog, stores: Stores | None = None) -> tuple[float, int, CycleStart | None]:
    cycle_dir = CycleLayout.of_ledger(log.path).cycle_dir
    # The ledger before the book: a send's bill is booked before its line lands.
    spans = read_line(cycle_dir, LEDGER_SPEND)
    spent = spans_spend(spans, money_on((stores or account_stores("a ledger's calls")).charges.path))
    seeded = read_line(cycle_dir, last(CycleMintedRecord, CYCLE))
    return spent.spend.total_used_usd, spent.calls, None if seeded is None else seeded.start


def _cold(log: CycleEventLog) -> tuple[float, int, CycleStart | None]:
    rows = [json.loads(line) for line in read_lines(log.path)]
    book = account_stores("a ledger's calls").charges.path
    bills = [json.loads(line) for line in read_lines(book)]
    price_of = {(b["hold_id"], b["part"]): b["price"] for b in bills if b["record_type"] == "bill"}
    sent = [row["money"] for row in rows if row["record_type"] == "token_usage"]
    prices = [price_of[part["hold_id"], part["part"]] for part in sent]
    billed = sum(price["usd"] for price in prices if price["read"] == "reported")
    seeds = [row["start"] for row in rows if row["record_type"] == "cycle_minted"]
    seeded = CycleStart.model_validate(seeds[-1]) if seeds else None
    return billed, len(prices), seeded


@pytest.mark.usefixtures("run_bound")
def test_a_ledger_file_shared_by_two_writers_loses_no_bill_to_the_index(ledger_index: CycleEventLog) -> None:
    index = ledger_index
    _bill_calls(index, 2 + 10)
    assert _tailed(index) == _cold(index), "the index served another bill than the file"
    start, stores = threading.Barrier(2), account_stores("a ledger's calls")
    seen: list[tuple[float, int]] = []
    written = threading.Event()

    def flood() -> None:
        own = CycleEventLog(index.path)
        start.wait()
        _bill_calls(own, 10, stores=stores)

    def read() -> None:
        racing = True
        while racing:
            racing = not written.is_set()
            seen.append(_tailed(index, stores)[:2])

    # A spinning reader holds the GIL a whole switch interval each time a writer's I/O lets it
    # go, so a writer waits ~5 ms per syscall (3 s on Windows): it takes the GIL back at once.
    switch = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        reader, writers = threading.Thread(target=read), [threading.Thread(target=flood) for _ in range(2)]
        for thread in (reader, *writers):
            thread.start()
        for writer in writers:
            writer.join()
        _seed(index, "third")
        written.set()
        reader.join()
    finally:
        sys.setswitchinterval(switch)
    assert all(usd == calls for usd, calls in seen), (
        f"a reader racing the writers saw a torn bill: {[s for s in seen if s[0] != s[1]][:3]}"
    )
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 2 + 10 + 2 * 10, (
        "writers sharing one file — the server's command beside the run's records — lost a bill"
    )


# The refused purge reads the cell the named home carried.
@pytest.mark.usefixtures("run_bound")
def test_a_cell_one_account_paid_replays_free_to_another_only_from_a_named_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def account(sub: str) -> Stores:
        signed_in = IdentityContext(user_id=UserId(sub), tenant_id=TenantId(sub))
        return workspace(signed_in)

    cell_entry = filed_under([("llm_only", NodeCall(model="m"))])
    paid = MeasuredCell.from_wire(
        {"sample_key": "k", "pipeline_data": {"step_tokens": {"llm_only": {"input": 900, "rate_priced_usd": 0.3}}}}
    )

    def replayed_by_bob() -> list[str]:
        return [answer.cell.sample_key for answer in account("bob-id").archive.population(cell_entry)]

    def bank_and_replay(shared: str) -> tuple[list[str], float]:
        monkeypatch.setattr(settings, "SHARED_ARCHIVE", shared)
        filed(account("ada-id").archive, [paid], cell_entry, created_at=shared)
        ledger = CycleEventLog(tmp_path / f"bob-{shared}.jsonl")
        book = spend_book(1.0, meters="bill", metered_on=ledger.path)
        with _billing_on(ledger, book):
            for answer in account("bob-id").archive.population(cell_entry):
                emit_replayed_step_tokens(answer.cell.pipeline, None, "replayed")
        return replayed_by_bob(), book.count().billed.usd_amount

    assert bank_and_replay("") == ([], 0), "one account replayed a cell another paid for"
    assert bank_and_replay("lab") == (["k"], 0), (
        "a named home did not carry one account's cell to another, or its replay billed him"
    )
    # Only the host purges the home every account's cells live in.
    with pytest.raises(PayloadInvalidError):
        purge_cold_store(account("ada-id"), apply=True)
    assert replayed_by_bob() == ["k"], "an account's refused purge still took the shared home"
    purge_cold_store(workspace(default_identity()), apply=True)
