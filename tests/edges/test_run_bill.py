"""What a run is billed (`infrastructure/ledger`, `spend_book.py`): its bills filed, compacted and
read back."""

import asyncio
import contextlib
import json
import sys
import threading
from pathlib import Path
from typing import Any, NoReturn

import pytest
from factories import (
    LAUNCHED_DATASET,
    arm_state,
    cycle_result,
    defaulted_config,
    filed,
    filed_under,
    inner_cells,
    measurement,
    samples,
    workspace,
)

from edges.factories import arm_walk, laid_ledger, launched_bank, on_jumping_clock, spend_book
from edges.spend_world import _billed, _billing_on, _inner_seat, _sent_on
from promptpotter.application.inner import spawn
from promptpotter.application.maintenance.archive_maintenance import purge_cold_store
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.run_stop import panel_gate_tripped
from promptpotter.application.runner import entry as run_entry
from promptpotter.application.runner import loop
from promptpotter.application.runner import round as round_walk
from promptpotter.application.scoring.sample_measurement import CellEnvelope, cell_budget_s, emit_replayed_step_tokens
from promptpotter.config.settings import settings
from promptpotter.domain.arms import CutKind, Measuring
from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_state import LEDGER_SPEND, STANDING_ROUNDS, StandingRounds, spans_spend
from promptpotter.domain.fork import ForkSpec, ForkTrigger, RebaseRequest
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.records.lineage import CycleMintedRecord, CycleStart
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.domain.records.passes import Draw
from promptpotter.domain.records.rounds import ArmRecord, RoundEnteredRecord
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.domain.spend import CeilingMeter, TokenAccount, TokenUsageKind
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import Billed, CallLabel, SendBound, admitted
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.run_scope import rescope, scoped
from promptpotter.infrastructure.store.io import read_lines, write_jsonl
from promptpotter.infrastructure.store.layout import CycleLayout, campaign_cycles_dir
from promptpotter.infrastructure.store.read_model import money_on, read_line
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import (
    CellHaltedError,
    CellSendRefusedError,
    CellUnscoreableError,
    ConflictError,
    ErrorCategory,
    PayloadInvalidError,
    PotterError,
    SendRefusedError,
)
from promptpotter.shared.identity import SYSTEM_PRINCIPAL, IdentityContext, TenantId, UserId, default_identity
from promptpotter.shared.measurement_context import MeasurementRole


@pytest.mark.usefixtures("run_bound")
def test_a_ceiling_refuses_the_send_its_calls_out_would_carry_past_it() -> None:
    # A walk plans no more than the ceiling fits; a send past a wrong plan is refused at its hold.
    dollar = SendBound(input_tokens=0, output_tokens=0, usd=1.0)
    book = spend_book(5.0)

    def cell() -> Any:
        label = CallLabel("cell", "backend")
        return admitted(label, dollar, model=None, provider=None, paid_by="host")

    with scoped(book=book), contextlib.ExitStack() as out:
        held = [out.enter_context(cell()) for _ in range(5)]
        with pytest.raises(SendRefusedError) as refused:
            out.enter_context(cell())
        for bill in held:
            bill.close(_billed(Billed(TokenAccount(), 1.0)))
    assert (refused.value.category, book.spent.sent_usd) == (ErrorCategory.SPEND_CEILING, 5.0), (
        "a spend ceiling binds BEFORE a call: every cell out is counted at its bound"
    )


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


@pytest.mark.usefixtures("run_bound")
def test_a_skip_stands_on_the_walk_its_opener_filed_past_a_replayed_earlier_walk(tmp_path: Path) -> None:
    skips = CycleEventLog(CycleLayout(tmp_path / "skips").ledger)

    def walk(cid: str, ordinal: int, n: int, cut: CutKind | None) -> None:
        cells = [(i, (f"k{i}", "a", False)) for i in range(n)]
        arm_walk(skips, cells, rnd=2, individual=cid, role=MeasurementRole.PANEL, walk=ordinal)
        state = arm_state(cid, cut=cut, total=n, walk=ordinal)
        skips.append(ArmRecord(round=2, arm=ArmKey(cid), state=state))

    def standing() -> StandingRounds:
        return read_line(CycleLayout.of_ledger(skips.path).cycle_dir, STANDING_ROUNDS)

    # gepa's parent: measured on its first walk, skipped 3 cells into its second.
    walks: tuple[tuple[str, int, int, CutKind | None], ...] = (
        *(("a", 0, 3, "skipped"), ("b", 0, 2, "skipped"), ("b", 1, 8, None)),
        *(("p", 0, 5, None), ("p", 1, 3, "skipped")),
    )
    with scoped(round=2):
        for cid, ordinal, n, cut in walks:
            walk(cid, ordinal, n, cut)
    filed = {(2, "a", 0): 3, (2, "b", 0): 2, (2, "p", 1): 3}
    assert standing().skipped == filed, "a later walk's end took an earlier walk's skip"
    skips.append(RoundEnteredRecord(round=2))
    assert standing().skipped == filed, "a resume re-entering lost a skip"
    assert [standing().walk(2, ArmKey(c)) for c in "abp"] == [0, 0, 0], "a resume walks anew"
    with scoped(round=2):
        walk("p", 0, 5, None)
    assert standing().skip_at(2, ArmKey("p"), standing().walk(2, ArmKey("p"))) == 3, (
        "a replayed earlier walk erased the skip its arm's next walk stops at"
    )
    skips.append(RoundEnteredRecord(round=2, rewound=True))
    assert standing().skipped == {}, "a regenerated round inherited a displaced skip"


@pytest.mark.usefixtures("run_bound")
def test_an_arms_walk_read_past_a_resume_is_what_its_lines_file(tmp_path: Path) -> None:
    lines = CycleEventLog(CycleLayout(tmp_path / "walked").ledger)

    def walk(ordinal: int, ids: list[int], draw: Draw) -> None:
        cells = [(i, (f"k{i}", f"a{i}", False)) for i in ids]
        arm_walk(lines, cells, rnd=2, individual="p", role=MeasurementRole.ADOPTED, walk=ordinal, draw=draw)
        if draw == "catch_up":
            return
        ended = arm_state("p", total=len(ids), walk=ordinal)
        opened = {k: v for k, v in ended.model_dump().items() if k in Measuring.model_fields}
        opened |= {"state": "measuring", "sample_order": ids}
        lines.append(ArmRecord(round=2, arm=ArmKey("p"), state=Measuring.model_validate(opened)))
        lines.append(ArmRecord(round=2, arm=ArmKey("p"), state=ended))

    def walked() -> tuple[tuple[int, ...], list[str], tuple[str, ...]]:
        cycle = CycleLayout.of_ledger(lines.path).cycle_dir
        arm = read_line(cycle, STANDING_ROUNDS).arms[2, ArmKey("p")]
        return arm.asked, [cell.key for cell in arm.rows], arm.caught

    # The parent's first read, its race's catch-up on k7, then its election read re-reading k1.
    walks: tuple[tuple[int, list[int], Draw], ...] = ((0, [3, 1, 2], "own"), (0, [7], "catch_up"), (1, [4, 1], "own"))
    with scoped(round=2):
        for ordinal, ids, draw in walks:
            walk(ordinal, ids, draw)
    filed = ((3, 1, 2, 4), ["k3", "k1", "k2", "k4", "k7"], ("k7",))
    assert walked() == filed, "the arm's walk is not what its lines file"
    lines.append(RoundEnteredRecord(round=2))
    with scoped(round=2):
        for ordinal, ids, draw in walks:
            walk(ordinal, ids, draw)
    assert walked() == filed, "a resumed walk reads otherwise than its lines file"


@pytest.mark.usefixtures("run_bound")
async def test_an_inner_runs_stop_reaches_its_outer_cell_off_the_cycle_it_ended_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Any
) -> None:
    # A journey: the backend's hole is re-asked, and the re-ask rebases before the provider refuses.
    launched_bank(built_stores, offline, samples(40, "TRUE"))
    laid = defaulted_config({"optimization": {"optimizer": "potter", "degradation_threshold": 0.0}})
    workload, cell = _inner_seat(built_stores, inner_cells("potter", dataset=LAUNCHED_DATASET, campaign=laid))
    rounds: list[str] = []
    walked = round_walk.execute_round

    async def _round(cycle: Any, round_num: int, **_final: bool) -> Any:
        """Ask 1's round holed by the backend's 504; ask 2's rebases; its fork's, refused."""
        if not round_num:
            return await walked(cycle, round_num)
        rounds.append(cycle.session.hop.cycle_id)
        if len(rounds) == 1:
            hole = measurement(0, None, error="504: no reply in 164s", error_category="SERVER")
            stop = panel_gate_tripped([hole], None, "strict")
            assert stop is not None
            raise stop
        if len(rounds) == 2:
            raise StopLoop(
                StopReason.REBASED,
                fork=RebaseRequest(
                    fork_from_round=round_num,
                    ask=ForkSpec(trigger=ForkTrigger.OPTIMIZER_REBASE, reason="rebased", issued_by=SYSTEM_PRINCIPAL),
                ),
            )
        raise SendRefusedError("Insufficient credits", category=ErrorCategory.PROVIDER_CREDIT)

    monkeypatch.setattr(loop, "execute_round", _round)
    with (
        scoped(account=built_stores),
        scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
        scoped(book=spend_book(1000.0), round=0),
        pytest.raises(CellSendRefusedError) as refused,
    ):
        await spawn.run_inner_cycle(workload, cell, {})
    assert len(rounds) == 3 and rounds[1] != rounds[2], f"no fork re-asked: {rounds}, {refused.value}"
    assert refused.value.category is ErrorCategory.PROVIDER_CREDIT, (
        "the outer cell read the stop off the cycle its run rebased from, not the one it ended on"
    )
    assert "Insufficient credits" not in str(refused.value), "the cell's fault banked a sentence said to an operator"


@pytest.mark.usefixtures("run_bound")
async def test_a_seat_its_admission_refuses_mints_no_campaign_and_opens_no_observer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Any
) -> None:
    launched_bank(built_stores, offline, samples(40, "TRUE"))
    laid = defaulted_config({"optimization": {"optimizer": "potter", "degradation_threshold": 0.0}})
    seats = inner_cells("potter", dataset=LAUNCHED_DATASET, campaign=laid)
    workload, cell = _inner_seat(built_stores, seats)
    opened: list[object] = []
    monkeypatch.setattr(run_entry, "enter_cycle", lambda *a, **_kw: opened.append(a))

    def _refused(*_a: object, **_kw: object) -> NoReturn:
        raise ConflictError("busy", code="machine_busy", details={"holding": "", "holder_user": "", "started_at": None})

    monkeypatch.setattr(spawn, "request_jobs", _refused)
    with (
        scoped(account=built_stores),
        scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
        scoped(book=spend_book(1000.0), round=0),
        pytest.raises(PotterError, check=lambda e: e.code == "machine_busy"),
    ):
        await spawn.run_inner_cycle(workload, cell, {})
    inner = select_optimizer(seats.held(seats.cells[0]).campaign.optimization, built_stores.root)
    asked = spawn.inner_campaign_id(LAUNCHED_DATASET, seats.cells[0], {}, inner)
    assert inner_tree(built_stores, (workload.spawn.inside[-1],)).campaigns.load_campaign(asked) is None, (
        "a seat refused at its admission left its minted campaign"
    )
    assert not opened, "a seat refused at its admission opened its observers"


@pytest.mark.usefixtures("run_bound")
@on_jumping_clock
async def test_an_outer_cell_outlasts_its_inner_runs_holds_and_the_launch_clock_cuts_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores
) -> None:
    held_s, ran = 24 * 3600.0, {"out": False, "cancelled": False}

    async def _inner(_cell: Any, _minted: list[Any], _spawned_by: dict[str, Any]) -> Any:
        """Held a day by a throttled provider; SWALLOWS a cancel, which a re-raising stub cannot catch."""
        try:
            await asyncio.sleep(held_s)
            ran["out"] = True
        except asyncio.CancelledError:
            ran["cancelled"] = True
        return cycle_result([], 0.0, []), []

    monkeypatch.setattr(spawn, "_run_inner_campaign", _inner)
    workload, cell = _inner_seat(built_stores, inner_cells("potter"), opens=False)
    for launch_clock_s, cut in ((None, False), (30.0, True)):
        ran.update(out=False, cancelled=False)
        with (
            scoped(account=built_stores),
            scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
            scoped(book=spend_book(None, usd_reserve=None, wall_clock_s=launch_clock_s), round=0),
            pytest.raises(CellUnscoreableError) as raised,
        ):
            # As `_send_cell` lays it: the connector's own seconds, under the launch's wall clock.
            own_s = spawn.CONNECTOR.cell_envelope_s(workload, cell, PipelineParams())
            budget_s = cell_budget_s(own_s, cell)
            async with CellEnvelope(budget_s, attempts=1, label=cell.query):
                await spawn.run_inner_cycle(workload, cell, {})
        assert isinstance(raised.value, CellHaltedError) is cut, (launch_clock_s, raised.value)
        assert ran == {"out": not cut, "cancelled": cut}, (launch_clock_s, ran)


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
    overlay = {"llm_only": NodeCall(model=model)}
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


# The compaction cuts the file the grown index has already read.
@pytest.mark.usefixtures("run_bound")
def test_a_ledger_index_serves_the_file_as_it_stands_grown_then_compacted(ledger_index: CycleEventLog) -> None:
    index = ledger_index
    _bill_calls(index, 3)
    _seed(index, "first")
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 3, "the index served another bill than the file"
    _bill_calls(index, 2, round=2)
    _seed(index, "second")
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 3 + 2, "the index missed rows appended past its tail"
    spans = read_line(CycleLayout.of_ledger(index.path).cycle_dir, LEDGER_SPEND)
    by_round = spans_spend(spans, money_on(account_stores("a ledger's calls").charges.path)).by_round
    assert {r: spent.total_used_usd for r, spent in by_round.items()} == {0: 3.0, 2: 2.0}, (
        "the per-round split is the same bill: a call that carries no round banks at the origin's"
    )
    write_jsonl(index.path, [json.loads(line) for line in read_lines(index.path)[:2]])
    assert _tailed(index) == _cold(index) == (2.0, 2, None), (
        "a compaction swaps the file for a shorter one; the index kept its old rows"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_ledger_index_read_in_a_race_with_its_writer_sees_no_torn_bill(ledger_index: CycleEventLog) -> None:
    index = ledger_index
    _bill_calls(index, 2)
    seen: list[tuple[float, int]] = []
    written, stores = threading.Event(), account_stores("a ledger's calls")

    def read() -> None:
        racing = True
        while racing:
            racing = not written.is_set()
            seen.append(_tailed(index, stores)[:2])

    # A spinning reader holds the GIL a whole switch interval each time the writer's I/O lets it
    # go, so the writer waits ~5 ms per syscall (3 s on Windows): it takes the GIL back at once.
    switch = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        reader = threading.Thread(target=read)
        reader.start()
        _bill_calls(index, 10)
        _seed(index, "third")
        written.set()
        reader.join()
    finally:
        sys.setswitchinterval(switch)
    assert all(usd == calls for usd, calls in seen), (
        f"a reader racing the writer saw a torn bill: {[s for s in seen if s[0] != s[1]][:3]}"
    )
    assert _tailed(index) == _cold(index) and _cold(index)[1] == 2 + 10, "the index lost a row written under a race"


@pytest.mark.usefixtures("run_bound")
def test_a_ledger_file_shared_by_two_writers_loses_no_bill_to_the_index(ledger_index: CycleEventLog) -> None:
    index = ledger_index
    _bill_calls(index, 2 + 10)
    assert _tailed(index) == _cold(index), "the index served another bill than the file"
    start, stores = threading.Barrier(2), account_stores("a ledger's calls")

    def flood() -> None:
        own = CycleEventLog(index.path)
        start.wait()
        _bill_calls(own, 10, stores=stores)

    writers = [threading.Thread(target=flood) for _ in range(2)]
    for writer in writers:
        writer.start()
    for writer in writers:
        writer.join()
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
                emit_replayed_step_tokens(answer.cell.pipeline.step_tokens, {})
        return replayed_by_bob(), book.spent.sent_usd

    assert bank_and_replay("") == ([], 0), "one account replayed a cell another paid for"
    assert bank_and_replay("lab") == (["k"], 0), (
        "a named home did not carry one account's cell to another, or its replay billed him"
    )
    # Only the host purges the home every account's cells live in.
    with pytest.raises(PayloadInvalidError):
        purge_cold_store(account("ada-id"), apply=True)
    assert replayed_by_bob() == ["k"], "an account's refused purge still took the shared home"
    purge_cold_store(workspace(default_identity()), apply=True)
