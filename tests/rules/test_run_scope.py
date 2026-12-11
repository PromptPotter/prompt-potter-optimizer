"""Rules of a run's scope (`infrastructure/run_scope.py`, `application/runner/entry.py`): an unbound ledger and a
cancel during a rebase cut."""

import asyncio
import threading

import pytest

from promptpotter.application.initialization.open_cycle import completing
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.run_scope import scoped


def test_a_scope_ledger_of_none_is_unbound_and_refuses_a_record() -> None:
    # `None` alone means nobody bound a ledger (KERN): a record there would reach no file.
    with scoped(ledger=None), pytest.raises(RuntimeError, match="no cycle ledger is bound"):
        append_record(ArmActRecord(act=ArmAct.SKIP))


def test_a_cancel_during_a_rebase_cut_waits_the_cut_out_and_stays_owed() -> None:
    # The cut mints off the loop: a cancel that let it run on would mint a child no stop names.
    async def cancelled_mid_cut() -> tuple[str, asyncio.CancelledError | None]:
        cutting = threading.Event()

        def cut() -> str:
            cutting.wait()
            return "child"

        task = asyncio.ensure_future(completing(asyncio.to_thread(cut)))
        await asyncio.sleep(0)
        task.cancel()
        await asyncio.sleep(0)
        cutting.set()
        return await task

    child, owed = asyncio.run(cancelled_mid_cut())
    assert child == "child" and isinstance(owed, asyncio.CancelledError)
