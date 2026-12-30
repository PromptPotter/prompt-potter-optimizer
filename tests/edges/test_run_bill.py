"""What a run is billed (`infrastructure/ledger`, `spend_book.py`): its bills filed and read back."""

import json
import sys
import threading
from pathlib import Path

import pytest
from factories import filed, filed_under, priced, replayed_call, workspace

from edges.factories import laid_ledger
from edges.spend_world import _sent_on
from promptpotter.domain.campaign_config import ConfigPatch
from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_state import LEDGER_SPEND, spans_spend
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records.lineage import CycleMintedRecord, CycleStart
from promptpotter.domain.records.money import ReplayPart
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.store.io import read_lines
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import money_on, read_line
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.identity import IdentityContext, TenantId, UserId


def _replayed(book: SpendBook, ledger: CycleEventLog, usd: float) -> None:
    """A replay as `spend_book.py::meter_replay` files it: on its run's ledger, its meter on its run's book."""
    replay = replayed_call(kind="backend", node="n", input_tokens=10, output_tokens=5)
    assert isinstance(replay.money, ReplayPart)
    ledger.append(replay)
    book.file_replay(ledger.path, (replay.money, priced(usd, kind="backend"), None))


@pytest.fixture
def ledger_index(tmp_path: Path) -> CycleEventLog:
    return laid_ledger(tmp_path / "index")


def _bill_calls(log: CycleEventLog, n: int, *, stores: Stores | None = None) -> None:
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
        )


def _seed(log: CycleEventLog, model: str) -> None:
    log.append(CycleMintedRecord(start=CycleStart(config=ConfigPatch(pipeline_overlay={"llm_only": {"model": model}}))))


def _tailed(log: CycleEventLog, stores: Stores | None = None) -> tuple[float, int, CycleStart | None]:
    cycle_dir = CycleLayout.of_ledger(log.path).cycle_dir
    # The ledger before the book: a send's bill is booked before its line lands.
    spans = read_line(cycle_dir, LEDGER_SPEND)
    spent = spans_spend(spans, money_on((stores or account_stores("a ledger's calls")).charges.path))
    seeded = read_line(cycle_dir, last(CycleMintedRecord, CYCLE))
    return spent.spend.sent.reported_usd, spent.calls, None if seeded is None else seeded.start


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


def test_no_account_replays_a_cell_another_paid_for() -> None:
    ada, bob = (
        workspace(IdentityContext(user_id=UserId(sub), tenant_id=TenantId(sub))).archive for sub in ("ada-id", "bob-id")
    )
    entry = filed_under([("llm_only", NodeCall(model="m"))])
    filed(ada, [MeasuredCell.from_wire({"sample_key": "k"})], entry)
    assert (len(ada.population(entry)), bob.population(entry)) == (1, []), "one account read a cell another paid for"
