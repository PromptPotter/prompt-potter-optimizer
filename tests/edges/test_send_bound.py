"""A send's bound (`infrastructure/llm/send_pacing.py`): a cancelled cell, a part no bill can be."""

import asyncio
import contextlib
import json
import os
import subprocess
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from offline_world import NOT_A_KEY, Router, child
from processes import REPO
from world import CHILD_PYTHONPATH

from edges.factories import backend_client, jumping_clock, spend_book
from edges.spend_world import _billing_on, _priced_wire, _token_bills
from promptpotter.application.scoring.sample_measurement import CellEnvelope
from promptpotter.domain.bank import Sample
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.spend import HOST
from promptpotter.infrastructure.backend import CELL
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SendAsk, SendBound

_DSPY_CHILD = """
import json, sys
from pathlib import Path
from edges.dspy_child import dspy_billed
print(json.dumps(dspy_billed(world, Path(sys.argv[1]))))
"""


def _seam() -> Any:
    from promptpotter.connectors import harbor

    call = NodeCall(model="gpt-x", provider="openai", max_tokens=100)
    episode: tuple[Any, ...] = (
        "q", {}, Path(), "reward", "terminus-2", {}, call, 1000, None, "docker", False, None, False, (), (),
    )  # fmt: skip
    return harbor._AgentModel(harbor._Episode(*episode))


def test_a_dspy_cell_bills_each_lm_call_and_its_row_states_the_price_a_replay_reads(tmp_path: Path) -> None:
    ran = subprocess.run(
        child(_DSPY_CHILD, str(tmp_path)),
        cwd=REPO / "tests",
        env={**os.environ, "PYTHONPATH": CHILD_PYTHONPATH},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    assert ran.returncode == 0, f"the dspy cells did not run: {ran.stderr[-2000:]}"
    dspy_paid = json.loads(ran.stdout.splitlines()[-1])
    call_usd = 11 * 1e-6 + 3 * 2e-6
    assert dspy_paid["score"] == 1.0, "a DSPy cell that answered scored another"
    assert dspy_paid["row_input"] == 2 * 11, "a DSPy cell's row lost a call's tokens"
    bills = dspy_paid["bills"][:2]
    assert [(i, o, cost) for i, o, cost, _ in bills] == [(11, 3, None)] * 2, (
        "a student's call left no bill of its own, or one at a cost the engine never reported"
    )
    assert [rated for *_, rated in bills] == pytest.approx([call_usd] * 2), (
        "the engine reports tokens and no cost: each call is priced at our rate"
    )
    assert dspy_paid["sent_usd"] == pytest.approx(2 * call_usd), "the ceiling bound another price"
    assert dspy_paid["row_route"] == ["gpt-x", "openai"], "the ROW names no route its price could be read on"
    assert dspy_paid["row_usd"] == pytest.approx(2 * call_usd), (
        "the ROW states another price: the fitness cost term and a replay's ceiling read it"
    )
    assert dspy_paid["replay_usd"] == pytest.approx(2 * call_usd), "a replayed DSPy cell read as free"
    assert dspy_paid["keys"] == [NOT_A_KEY, "sk-own"], (
        "a DSPy LM read the process environment's key, or the box's paid past the account's own"
    )
    # A cell past its bound, after an answered one whose two bills its own two join.
    assert dspy_paid["halted"] == [2, 4], (
        "a cell asking past its bound sent past a bound sized on two calls, or left them unbilled"
    )


class _AgentCells(NamedTuple):
    agent_cell: Callable[[int], Coroutine[Any, Any, Any]]
    seams: list[Any]
    cut_short: list[bool]
    three_answered: asyncio.Event
    whole: SendBound


@pytest.fixture
def agent_cells(tmp_path: Path, offline: Router) -> _AgentCells:
    """A cell billed send by send through the agent's model seam; its fourth turn hangs while
    `cut_short` holds."""
    wire = _priced_wire(offline)
    jobs = tmp_path / "jobs"
    turns: list[Any] = []
    seams: list[Any] = []
    cut_short = [True]
    three_answered = asyncio.Event()

    async def episode_run(*_args: Any) -> dict[str, Any]:
        seams.append(seam := _seam())
        for n in range(4):
            wire.hang = cut_short[0] and n == 3
            turns.append(await seam.call(f"turn {n}"))
            if len(turns) == 3:
                three_answered.set()
        return {"data": {"terminal_node": "agent"}}

    agent = backend_client(jobs, execution="in_process", in_process_run=episode_run, holds_own_sends=True)
    whole = SendBound(input_tokens=100_000, output_tokens=50_000, usd=0.5)

    async def agent_cell(sample_id: int) -> Any:
        async with CellEnvelope(600.0, attempts=agent.connector.cell_attempts, label="q"):
            return await agent.run_query(
                Sample(id=sample_id, query="q", ground_truth=None),
                PipelineParams(),
                bound=whole,
                paid_by=HOST,
                pairs={},
                billed=lambda _data: None,
            )

    return _AgentCells(agent_cell, seams, cut_short, three_answered, whole)


@pytest.mark.usefixtures("run_bound")
def test_a_cell_cancelled_mid_episode_reserves_its_bound_and_holds_only_what_is_out(
    tmp_path: Path, agent_cells: _AgentCells
) -> None:
    agent_cell, seams, cut_short, three_answered, whole = agent_cells

    async def cancel_mid_episode() -> None:
        running = asyncio.ensure_future(agent_cell(0))
        await three_answered.wait()
        await asyncio.sleep(0.05)
        running.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await running

    # Each row: whether the fourth turn hangs, the episode, and which turns close unread. The row an
    # episode's seam files counts the tokens its sends billed, and sends reporting no cost sum to none.
    episodes: tuple[tuple[bool, Callable[[], Coroutine[Any, Any, Any]], list[bool]], ...] = (
        (True, cancel_mid_episode, [False] * 3 + [True]),
        (False, lambda: agent_cell(1), [False] * 4),
    )
    for cut, episode, unread in episodes:
        cut_short[0] = cut
        turns_ledger = CycleEventLog(tmp_path / f"turns-{cut}.jsonl")
        purse = spend_book(1.0)
        with _billing_on(turns_ledger, purse):
            jumping_clock(episode())
        bills = _token_bills(turns_ledger)
        assert [(r.node, r.price.read == "unread") for r in bills] == [("agent", one) for one in unread], (
            "a turn that answered left no bill, or the one the cancel cut closed at nothing"
        )
        billed_usd = sum(r.price.usd or 0.0 for r in bills)
        assert purse.count().billed.usd == pytest.approx(billed_usd), "the book read another bill than the turns wrote"
        assert (purse.count().unreported.usd_amount > 0.0) is cut, "the turn the cancel cut was counted at nothing"
        assert purse.fits(SendAsk(CELL, whole, "host")) == 1, "a cell's bound was not reserved whole"
        assert seams[-1].spent.input == sum(r.input_tokens for r in bills), (
            "the cell's row counts other tokens than its sends billed"
        )
        assert seams[-1].cost_usd is None, (
            "sends that reported no cost summed to a REPORTED price: unknown, never a smaller one"
        )
