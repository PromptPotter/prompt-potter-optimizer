"""A send's bound (`infrastructure/llm/send_pacing.py`): a cancelled cell, a part no bill can be."""

import asyncio
import contextlib
import json
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Any, NamedTuple, cast

import httpx
import pytest
from factories import pipeline_schema
from offline_world import NOT_A_KEY, Router

from edges.factories import backend_client, jumping_clock, spend_book
from edges.spend_world import _CELL_USD, _billing_on, _priced_wire, _remote_cell, _stopped_on, _token_bills
from promptpotter.application.scoring.sample_measurement import CellEnvelope, cell_billing
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.infrastructure import docker_host
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import CellInfrastructureError, ErrorCategory


# A run capped at one cell's bound, its backend naming a step's or a web search's cost as no bill
# can be: with no rate on the cell's models, that part is unread and the cell's bound stays held.
@pytest.mark.usefixtures("run_bound")
def test_a_backend_cost_that_is_not_a_finite_number_at_or_above_zero_keeps_the_cells_bound(
    tmp_path: Path, offline: Router
) -> None:
    books, spent = [], []
    # Each row: the step's said cost, the web search's, and what of the two is a measurement. No
    # step says NaN: the wire's reader refuses it before any price reads it (`wire_record.py::real`).
    rows = (
        ({"cost_usd": -0.5}, None, 0.0),
        ({"rate_priced_usd": -0.5}, None, 0.0),
        ({"input": 0, "output": 0, "cost_usd": -0.5}, None, 0.0),
        ({"cost_usd": 0.001}, -0.5, 0.001),
        ({"cost_usd": 0.001}, float("nan"), 0.001),
    )
    for at, (said, web_usd, _billed) in enumerate(rows):
        step = {"input": 10, "output": 5, **said}
        data = {"terminal_node": "n", "step_tokens": {"n": step}, "web_cost": {"usd": web_usd}}
        body = json.dumps({"status": "success", "data": data}).encode()
        offline.backend.faults = {"/matches": [httpx.Response(200, content=body)]}
        book = spend_book(_CELL_USD)
        with _billing_on(CycleEventLog(tmp_path / f"cell-{at}.jsonl"), book):
            jumping_clock(_remote_cell(tmp_path / "jobs"))
        books.append(book)
        spent.append(book.spent.at_most_usd)
    assert spent == pytest.approx([billed + _CELL_USD for *_, billed in rows]), (
        "a backend's cost that is no measurement was filed as its part's bill"
    )
    assert [_stopped_on(book) for book in books] == [StopReason.SPEND_BUDGET] * len(rows), (
        "a run past its cap on a cell whose reported cost was no measurement did not stop"
    )


@pytest.mark.usefixtures("run_bound")
def test_harbors_own_docker_fault_out_of_a_trial_ends_the_cell_on_the_machine_retried(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harbor.trial.trial import Trial  # extras: harbor

    from promptpotter.connectors import harbor  # extras: harbor

    created: list[int] = []

    async def compose_down(*_args: Any, **_kw: Any) -> Any:
        created.append(1)
        # Harbor's own words (`DockerEnvironment._run_docker_compose_command`).
        raise RuntimeError("Docker compose command failed for environment task. Return code: 1.")

    monkeypatch.setattr(Trial, "create", compose_down)
    # The machine claimed off the loop, as a session's opening claims it, and the producer its trials are
    # labelled with: restored after.
    monkeypatch.setenv(harbor._PRODUCER_ENV, "")
    docker_host.claim_machine(docker_host.cell_jobs_dir())
    client = BackendClient(
        harbor.CONNECTOR,
        endpoint=None,
        workload=InProcessWorkload(
            # Harbor's own agent, so no model of ours is bound before the trial is.
            experiment=harbor.HarborPanel(tasks=[], agent={"name": "oracle", "environment": "docker"}),
            experiment_dir=tmp_path,
            program=None,
        ),
        jobs_dir=tmp_path / "jobs",
    )

    async def container_cell() -> Any:
        async with CellEnvelope(600.0, attempts=harbor.CONNECTOR.cell_attempts, label="task"):
            return await client.run_query(
                Sample(id=0, query="task", ground_truth=None, source_pin={"path": "task"}),
                PipelineParams().with_nodes({harbor.AGENT_NODE: {harbor.SKILL_DELIVERY_KEY: "agent_skill"}}),
                bound=None,
                pairs={},
                billed=cell_billing(pipeline_schema([]), {}),
            )

    with pytest.raises(CellInfrastructureError) as ended:
        jumping_clock(container_cell())
    assert (ended.value.category, len(created)) == (ErrorCategory.CONNECTION, harbor.CONNECTOR.cell_attempts), (
        "Harbor's docker fault reached the cell raw, charged as the prompt's, or went unretried"
    )


@pytest.fixture
def dspy_paid(dspy_child: dict[str, Any]) -> dict[str, Any]:
    """`dspy_billed`, as `conftest.py::dspy_child` ran it."""
    paid: dict[str, Any] = dspy_child["spend"]
    return paid


def test_a_dspy_cell_bills_each_lm_call_and_its_row_states_the_price_a_replay_reads(dspy_paid: dict[str, Any]) -> None:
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
    assert tuple(dspy_paid["halted"]) == ("halted", 2, 4), (
        "a cell asking past its bound was not halted, sent past a bound sized on two calls, or left them unbilled"
    )


def test_a_dspy_cell_reads_a_providers_failure_as_a_hole_and_ends_on_its_sends_close(dspy_paid: dict[str, Any]) -> None:
    # Refused, out of credit (402, and a 400 saying so), a 400 the close reads as ours, then a
    # status-less failure, which leaves the program typed as its close, never raw.
    assert dspy_paid["holes"] == [
        ["infrastructure", ErrorCategory.CONNECTION, None],
        ["refused", ErrorCategory.PROVIDER_CREDIT, None],
        ["refused", ErrorCategory.PROVIDER_CREDIT, None],
        ["closed", ErrorCategory.CLIENT, 400],
        ["closed", ErrorCategory.UNKNOWN, None],
    ], "a provider's failure scored a cell, or the cell re-read the raw error past its close"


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
    from promptpotter.connectors import harbor  # extras: harbor

    wire = _priced_wire(offline)
    jobs = tmp_path / "jobs"
    turns: list[Any] = []
    seams: list[Any] = []
    cut_short = [True]
    three_answered = asyncio.Event()

    async def episode_run(*_args: Any) -> dict[str, Any]:
        seams.append(seam := harbor._AgentModel(NodeCall(model="gpt-x", provider="openai", max_tokens=100), 1000))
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
                pairs={},
                billed=lambda _data: (None, None),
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
        assert purse.spent.sent_usd == pytest.approx(billed_usd), "the book read another bill than the turns wrote"
        assert (purse.spent.unreported_usd > 0.0) is cut, "the turn the cancel cut was counted at nothing"
        assert purse.fits(whole, paid_by="host") == 1, "a cell's bound was not reserved whole"
        assert seams[-1].spent.input == sum(r.input_tokens for r in bills), (
            "the cell's row counts other tokens than its sends billed"
        )
        assert seams[-1].cost_usd is None, (
            "sends that reported no cost summed to a REPORTED price: unknown, never a smaller one"
        )


@pytest.mark.usefixtures("run_bound")
def test_an_agent_whose_sends_died_on_a_5xx_never_measured_the_prompt(offline: Router) -> None:
    from promptpotter.connectors import harbor  # extras: harbor

    wire = _priced_wire(offline)
    wire.down = True

    async def downed_turn() -> Any:
        seam = harbor._AgentModel(NodeCall(model="gpt-x", provider="openai", max_tokens=100), 1000)
        with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)), pytest.raises(FailedSendError):
            await seam.call("turn")
        return seam

    with scoped(book=spend_book()):
        downed = jumping_clock(downed_turn())
    wire.down = False
    # Read before the trial's result: a send's fault decides alone.
    ended = downed.failure(cast("Any", None))
    assert ended is not None and ended[1] is ErrorCategory.SERVER, (
        f"an episode the provider's 5xx ended scored as the prompt's failure: {ended!r}"
    )


@pytest.mark.usefixtures("run_bound")
def test_an_agents_own_retries_resend_nothing_past_the_one_send_budget(offline: Router) -> None:
    from promptpotter.connectors import harbor  # extras: harbor

    wire = _priced_wire(offline)
    wire.down = True

    async def retried_turn() -> None:
        seam = harbor._AgentModel(NodeCall(model="gpt-x", provider="openai", max_tokens=100), 1000)
        with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
            # terminus-2's `_query_llm` tries a failed query three times.
            for _try in range(3):
                with pytest.raises(FailedSendError):
                    await seam.call("turn")

    with scoped(book=spend_book()):
        offline.llm.sent.clear()
        jumping_clock(retried_turn())
    wire.down = False
    assert len(offline.llm.sent) == SEND_ATTEMPTS, (
        f"{len(offline.llm.sent)} sends: the agent's retries resent past the one budget's {SEND_ATTEMPTS}"
    )
