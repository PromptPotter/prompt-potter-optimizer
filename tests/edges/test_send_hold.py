"""What a send is held at (`infrastructure/llm/spend_book.py`): each call's hold, read after the
bills before it."""

import contextlib
import json
import os
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from edges.factories import booked, spend_book
from edges.spend_world import _OPTIMIZER, _bill, _billed, _drawn, _room
from promptpotter.application.run_stop import run_end
from promptpotter.domain.command_events import CommandRecord
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import CancelQueuedRunPayload
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import BankedSpend, CallPrice, Hold
from promptpotter.domain.spend import Budget, KeySource, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import Billed, CallLabel, SendBound, admitted
from promptpotter.infrastructure.producer_lock import this_producer
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store import io
from promptpotter.infrastructure.store.command_log import CommandBook, CommandLog
from promptpotter.infrastructure.store.io import read_lines
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import ConflictError, ErrorCategory, HostAllowanceExhaustedError, SendRefusedError
from promptpotter.shared.identity import SYSTEM_PRINCIPAL

_CELL = CallLabel("cell", "backend")


@pytest.mark.usefixtures("account_bound")
def test_a_settle_lands_its_bills_and_its_close_in_one_locked_write(
    built_stores: Stores, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Two writes would let a crash or another writer land between two parts' bills; a refusing ledger takes none back.
    locked, fsyncs, real_lock, real_fsync = list[Path](), list[int](), io.write_lock, os.fsync

    def spied_lock(path: Path) -> contextlib.AbstractContextManager[None]:
        locked.append(path)
        return real_lock(path)

    def spied_fsync(fd: int, *args: Any, **kwargs: Any) -> None:
        fsyncs.append(fd)
        real_fsync(fd, *args, **kwargs)

    def unappendable(*_: object, **__: object) -> None:
        raise OSError("the ledger's disk is full")

    for ledger_refuses in (False, True):
        book = spend_book(1.0)
        with (
            scoped(ledger=CycleEventLog(tmp_path / f"ledger-{ledger_refuses}.jsonl")),
            scoped(book=book),
            pytest.raises(OSError) if ledger_refuses else contextlib.nullcontext(),
            monkeypatch.context() as spy,
            admitted(
                CallLabel("backend", "backend"),
                SendBound(input_tokens=2_000, output_tokens=800, usd=0.5),
                model="openai/gpt-4o",
                provider="openrouter",
                paid_by="host",
            ) as parts,
        ):
            before, locked[:] = len(read_lines(built_stores.charges.path)), []
            spy.setattr(io, "write_lock", spied_lock)
            if ledger_refuses:
                spy.setattr("promptpotter.infrastructure.ledger.CycleEventLog.append", unappendable)
            parts.close(
                _billed(Billed(TokenAccount(input=10, output=5), 0.02), Billed(TokenAccount(input=10, output=5), 0.03))
            )
        landed = [json.loads(row)["record_type"] for row in read_lines(built_stores.charges.path)]
        assert landed[before:] == ["bill", "bill"], f"a settle left a bill off (its ledger refusing: {ledger_refuses})"
        assert locked.count(built_stores.charges.path) == 1, "a settle took the book's lock twice"
        assert _room(book).usd == pytest.approx(1.0 - 0.05), "a settle left its book holding another sum than it billed"
    # A hold or a refund lost to a crash bills less than was spent; a settle lost leaves its hold out.
    charges, bound = ChargeBook(tmp_path), Budget(usd=0.2, tokens=0)
    spent = BankedSpend(used_usd=0.1, rate_priced_usd=0.0, used_tokens=5, unpriced_tokens=0)
    price = CallPrice(kind="backend", model=None, provider=None, read="reported", usd=0.1)
    acts: list[tuple[str, Callable[[], object], int]] = [
        ("hold", lambda: charges.file(Hold.account("h1", bound, parent=None)), 1),
        ("settle", lambda: charges.settle("h1", "host", [(price, 5)]), 0),
        ("release", lambda: charges.release("h1"), 0),
        ("refund", lambda: charges.refund(tmp_path / "unit", spent), 1),
    ]
    for verb, act, synced in acts:
        fsyncs.clear()
        with monkeypatch.context() as spy:
            spy.setattr(os, "fsync", spied_fsync)
            act()
        assert len(fsyncs) == synced, f"{verb} fsynced {fsyncs}"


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
    # A host-paid send asks the box's reserve its whole bound whatever key its level spends: an own-key cell
    # lends it nothing, and the own key's spend draws none of the reserve.
    in_cell = spend_book(None, usd_reserve=0.4)
    cell = Hold(
        hold_id="own-cell",
        on="account",
        parent=in_cell.hold_id,
        key_source="user",
        bound=Budget(usd=0.9),
        resource="backend",
        node="cell",
        ledger=None,
    )
    booked(in_cell.charges, cell)
    spent_own = spend_book(None, usd_reserve=0.05)
    _drawn(spent_own, 1.0, key_source="user", priced=True)
    assert spent_own.exhausted() is None, "a run spending its own key stopped at the host's coupon"
    half, sliver = (
        SendBound(input_tokens=0, output_tokens=100, usd=0.5),
        SendBound(input_tokens=1, output_tokens=1, usd=0.04),
    )
    books: tuple[tuple[str, Any, str | None, list[tuple[SendBound, KeySource, str | None, bool]]], ...] = (
        ("an own-key cell", in_cell, "own-cell", [(half, "host", None, True)]),
        (
            "an own key spent",
            spent_own,
            None,
            [(sliver, "host", "o", False), (sliver, "host", "o", True), (sliver, "user", "o", False)],
        ),
    )
    for name, book, reservation, sends in books:
        with scoped(reservation=reservation) if reservation else contextlib.nullcontext():
            for bound, paid_by, ledger, refused in sends:
                with pytest.raises(HostAllowanceExhaustedError) if refused else contextlib.nullcontext() as past:
                    book.hold(bound, _OPTIMIZER, what="a send", paid_by=paid_by, ledger=ledger)
                assert past is None or run_end(past.value).reason is StopReason.HOST_ALLOWANCE, (
                    f"{name}: a run stopped past the coupon read as another stop"
                )
