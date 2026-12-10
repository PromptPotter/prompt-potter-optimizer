"""A send's bound (`infrastructure/llm/send_pacing.py`): a cancelled cell, a part no bill can be, a
provider's error stop."""

import asyncio
import contextlib
import json
from collections.abc import Callable, Coroutine, Iterator
from pathlib import Path
from typing import Any, NamedTuple, cast

import httpx
import pytest
from factories import fake_connector, pipeline_schema
from offline_world import NOT_A_KEY, Router, Said, completion
from world import World

from edges.factories import backend_client, jumping_clock, sent_call, spend_book
from edges.spend_world import (
    _CELL_USD,
    _MESSAGES,
    _WHOLE_CELL,
    _billing_on,
    _charges,
    _Plan,
    _priced_wire,
    _remote_cell,
    _stopped_on,
    _token_bills,
)
from promptpotter.application.scoring.sample_measurement import CellEnvelope, cell_billing, measure_sample
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.spend import KeySource, TokenUsageKind
from promptpotter.infrastructure import docker_host
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget
from promptpotter.infrastructure.llm.spend_book import CallLabel, SendBound, admitted
from promptpotter.infrastructure.llm.wallet import keyed_client
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import CellInfrastructureError, ErrorCategory


# A cell cancelled while its send is out (a pause, a closed tab): no close ever reads its bill.
@pytest.mark.usefixtures("run_bound")
def test_an_admission_a_raise_leaves_unclosed_closes_at_unknown(tmp_path: Path) -> None:
    cell_ledger = CycleEventLog(tmp_path / "cell.jsonl")
    wallet = spend_book()
    label = CallLabel("cell", "backend")
    with (
        _billing_on(cell_ledger, wallet),
        contextlib.suppress(asyncio.CancelledError),
        admitted(label, _WHOLE_CELL, model=None, provider=None, paid_by="host"),
    ):
        raise asyncio.CancelledError
    assert [r.price.read for r in _token_bills(cell_ledger)] == ["unread"], (
        "a send cut off mid-flight closed at nothing"
    )
    assert wallet.spent.at_most_usd == pytest.approx(_CELL_USD), "its hold kept less than its bound"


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
def test_a_container_trial_reruns_on_the_budget_its_connector_sized(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from promptpotter.connectors import harbor  # extras: harbor

    trials: list[int] = []

    async def registry_down(_episode: Any) -> Any:
        trials.append(1)
        raise CellInfrastructureError("no such host", spent={})

    monkeypatch.setattr(harbor, "_attempt", registry_down)
    run_trial = harbor.CONNECTOR.in_process_run
    assert run_trial is not None

    async def container_cell() -> Any:
        async with CellEnvelope(600.0, attempts=harbor.CONNECTOR.cell_attempts, label="task"):
            return await run_trial(
                InProcessWorkload(
                    experiment=harbor.HarborPanel(tasks=[], agent={"name": "terminus-2", "environment": "docker"}),
                    experiment_dir=tmp_path,
                    program=None,
                ),
                Sample(id=0, query="task", ground_truth=None, source_pin={}),
                {"config": {harbor.SKILL_DELIVERY_KEY: "agent_skill"}},
                {},
            )

    with pytest.raises(CellInfrastructureError):
        jumping_clock(container_cell())
    assert len(trials) == harbor.CONNECTOR.cell_attempts, (
        f"{len(trials)} trials: a container cell reran past the budget its connector sized"
    )


@pytest.mark.usefixtures("run_bound")
async def test_a_machine_held_cell_in_a_process_with_no_producer_yet_is_measured(world: World) -> None:
    async def ran(_workload: InProcessWorkload, *_args: Any) -> dict[str, Any]:
        return {"data": {"answer": docker_host.machine_producer(docker_host.cell_jobs_dir()), "terminal_node": "agent"}}

    held = fake_connector(
        "held",
        execution="in_process",
        in_process_run=ran,
        endpoint=None,
        cells_hold_the_machine=True,
        pipeline_declaration=world.net.backend.declared,
    )
    async with world.opened(connector=held) as session:
        with scoped(book=spend_book()):
            row_ = await measure_sample(Sample(id=0, query="10452", ground_truth=None), session, PipelineParams())
    assert row_.error_category is None, f"a machine-held cell was refused: {row_!r}"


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


def test_a_machine_held_connector_arms_on_its_pool_never_the_process_count(tmp_path: Path) -> None:
    class Phase:
        def __init__(self, out: int) -> None:
            self.calls = out

        def out(self) -> int:
            return self.calls

    # held -> the room a phase with 1 out has, while another client's phase holds 2 on its machine.
    for held, room in ((False, 1), (True, 3)):
        mine, other = (backend_client(tmp_path, max_cells_in_flight=4, cells_hold_the_machine=held) for _ in range(2))
        phase = Phase(1)
        with other.sending(Phase(2)), mine.sending(phase):
            assert mine.room(phase) == room, (
                f"cells_hold_the_machine={held}: room {mine.room(phase)}, so the machine's "
                "ceiling is counted twice or not shared"
            )


async def test_a_phase_held_on_the_machines_room_wakes_on_the_landing_that_frees_it(tmp_path: Path) -> None:
    class Phase:
        def __init__(self, out: int) -> None:
            self.calls = out

        def out(self) -> int:
            return self.calls

    mine, other = (backend_client(tmp_path, max_cells_in_flight=2) for _ in range(2))
    held, landing = Phase(0), Phase(2)

    async def room() -> None:
        while mine.room(held) <= 0:
            await mine.freed.wait()

    with mine.sending(held):
        for leaves in (False, True):
            with other.sending(landing):
                landing.calls = 2
                waiting = asyncio.ensure_future(room())
                await asyncio.sleep(0)
                other.freed.ring()
                await asyncio.sleep(0)
                assert not waiting.done(), "a ring that freed no room let the held phase send"
                if not leaves:
                    landing.calls = 1
                    other.freed.ring()
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            assert waiting.done(), f"leaves={leaves}: the room freed and the held phase slept on"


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


def test_a_dspy_cells_lm_sends_on_the_wallets_key_the_accounts_own_first(dspy_paid: dict[str, Any]) -> None:
    assert dspy_paid["keys"] == [NOT_A_KEY, "sk-own"], (
        "a DSPy LM read the process environment's key, or the box's paid past the account's own"
    )


def test_a_dspy_cell_past_its_bound_halts_and_bills_the_calls_it_made(dspy_paid: dict[str, Any]) -> None:
    # An answered cell first, whose two bills the halted cell's two join.
    halted, sends, bills = dspy_paid["halted"]
    assert halted == "halted", "a cell asking past its bound was not halted"
    assert sends == 2, f"{sends} calls sent under a bound sized on two"
    assert bills == 4, "the calls a halted cell had made went unbilled"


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
    agent_cell, _, _, three_answered, whole = agent_cells
    turns_ledger = CycleEventLog(tmp_path / "turns.jsonl")
    purse = spend_book(1.0)

    async def cancel_mid_episode() -> None:
        running = asyncio.ensure_future(agent_cell(0))
        await three_answered.wait()
        await asyncio.sleep(0.05)
        running.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await running

    with _billing_on(turns_ledger, purse):
        jumping_clock(cancel_mid_episode())
    cut_bills = _token_bills(turns_ledger)
    assert [(r.node, r.price.read == "unread") for r in cut_bills] == [("agent", False)] * 3 + [("agent", True)], (
        "a turn that answered left no bill, or the one the cancel cut closed at nothing"
    )
    cut_usd = sum(r.price.usd or 0.0 for r in cut_bills)
    assert purse.spent.sent_usd == pytest.approx(cut_usd), "the book read another bill than the turns wrote"
    assert purse.spent.unreported_usd > 0.0, "the turn the cancel cut was counted at nothing"
    assert purse.fits(whole, paid_by="host") == 1, "a cell's bound was not reserved whole"


@pytest.mark.usefixtures("run_bound")
def test_an_episodes_row_counts_the_tokens_its_sends_billed_and_no_reported_price(
    tmp_path: Path, agent_cells: _AgentCells
) -> None:
    agent_cell, seams, cut_short, _, _ = agent_cells
    turns_ledger = CycleEventLog(tmp_path / "turns.jsonl")
    purse = spend_book(1.0)
    cut_short[0] = False
    with _billing_on(turns_ledger, purse):
        jumping_clock(agent_cell(1))
    episode_bills = _token_bills(turns_ledger)
    assert seams[-1].spent.input == sum(r.input_tokens for r in episode_bills), (
        "the cell's row counts other tokens than its sends billed"
    )
    assert seams[-1].cost_usd is None, (
        "sends that reported no cost summed to a REPORTED price: unknown, never a smaller one"
    )


@pytest.mark.usefixtures("run_bound")
def test_a_resume_counts_each_prior_bill_as_its_send_did(tmp_path: Path) -> None:
    # An own key's off the coupon, a kind its meter skips on the box's key.
    prior = CycleEventLog(tmp_path / "prior.jsonl")
    prior_bills: tuple[tuple[TokenUsageKind, KeySource], ...] = (("optimizer", "user"), ("bench", "host"))
    for kind, paid_by in prior_bills:
        prior.append(sent_call(_charges(), prior.path, 0.02, kind=kind, key_source=paid_by, node=kind))
    resumed = spend_book(1.0, meters="search_incurred", metered_on=prior.path)
    assert (resumed.spent.sent_usd, resumed.left(host=True).usd) == pytest.approx((0.02, 0.98)), (
        "a resume read an own key's bill as the box's, or lost a bill its meter skips"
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


# A provider's `error` stop, cut or whole, is a prefix as `length`'s is: a cut one was JSON-repaired
# into an answer with its defaults filled, and banked as said.
@pytest.mark.usefixtures("run_bound")
async def test_an_errored_reply_is_re_asked_never_repaired_into_an_answer(offline: Router) -> None:
    said = [completion(first, model="m") for first in ('{"plan": "abc', '{"plan": "abc"}')]
    whole = '{"plan": "abc", "decision": "keep"}'
    for errored in said:
        errored["choices"][0]["finish_reason"] = "error"
    # Each errored reply, then the re-ask's whole one.
    replies: Iterator[Said] = iter([said[0], whole, said[1], whole])
    offline.llm.says = lambda _body: next(replies)
    banked = []
    for _ in said:
        with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)):
            response = await keyed_client("groq").chat(
                ChatRequest(_MESSAGES, "m", response_model=_Plan), label=CallLabel("l1", "optimizer")
            )
        banked.append(
            (
                _Plan.model_validate(response.parsed).decision,
                [a.finish_reason for a in response.schema_repair_errors],
                response.finish_reason,
            )
        )
    assert banked == [("keep", ["error"], "stop")] * 2, (
        "an errored reply was banked as an answer, or its re-ask lost the errored attempt"
    )
