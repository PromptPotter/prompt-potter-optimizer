"""A bill no rate prices (`infrastructure/llm/send_pacing.py`, `spend_book.py`): its bound held on
the charge book."""

from pathlib import Path
from typing import Any

import httpx
import pytest
from offline_world import Router

from edges.factories import jumping_clock, spend_book
from edges.spend_world import _CELL_USD, _billing_on, _remote_cell, _token_bills
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.shared.errors import CellSendRefusedError, ErrorCategory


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
    # The 500's reported step beside its two unreported attempts, then the timeout and the two deadlines: each POST
    # that left and reported nothing is unknown, held at the cell's bound.
    assert [r.price.cost_usd for r in _token_bills(cell_ledger)] == [0.001, None, None, None, None], (
        "a send that reported no bill closed at nothing, or a reported step went unbilled"
    )
    assert wallet.count().counted.usd == pytest.approx(0.001 + 4 * _CELL_USD), (
        "a cell whose attempts went unreported was counted at nothing"
    )
