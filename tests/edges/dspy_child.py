"""The dspy cells the suite's child runs (`conftest.py::dspy_child`), the one process dspy is
imported in."""

import asyncio
import json
import sqlite3
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

from factories import fact_root, ledger_records, pipeline_schema, workspace
from offline_world import Router
from pydantic import SecretStr

from edges.factories import spend_book
from edges.spend_world import _billing_on, _priced_wire, _token_bills
from promptpotter.application.maintenance.landing import complete_registries
from promptpotter.application.scoring.sample_measurement import (
    CellBill,
    CellEnvelope,
    CellLine,
    emit_replayed_step_tokens,
)
from promptpotter.connectors import dspy_module
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.records.money import TokenUsageRecord
from promptpotter.domain.scoring import PipelineData
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import pricing
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.spend_book import SendBound
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import (
    CellHaltedError,
    CellInfrastructureError,
    CellSendRefusedError,
    CellUnscoreableError,
)


def _lm_bills(ledger: Path) -> list[TokenUsageRecord]:
    return [r for r in ledger_records(ledger) if isinstance(r, TokenUsageRecord) and r.input_tokens]


def _scripted_lm(sends: list[int], script: list[Exception]) -> Any:
    import dspy  # extras: dspy
    from dspy import lm15

    class _Engine:
        def complete(self, _request: Any) -> Any:
            sends.append(1)
            if script:
                raise script.pop(0)
            said = lm15.TextPart("[[ ## answer ## ]]\n4\n\n[[ ## completed ## ]]")
            return lm15.Response(
                id=None,
                model="gpt-x",
                message=lm15.Message.assistant([said]),
                finish_reason="stop",
                usage=lm15.Usage(input_tokens=11, output_tokens=3, reasoning_tokens=2),
            )

    return dspy.LM("openai/gpt-x", engine=_Engine(), cache=False)


def _dspy_cell(program: dspy_module.DspyProgram, max_calls: int, ledger: Path) -> dict[str, Any]:
    home = fact_root().home
    client = BackendClient(
        dspy_module.CONNECTOR,
        endpoint=None,
        workload=InProcessWorkload(experiment=None, experiment_dir=None, program=program),
        jobs_dir=ledger.parent,
        home=home,
    )
    config = {"prompt": "Answer.", "model": "openai/gpt-x", "max_calls": max_calls, "max_tokens": 50}
    pairs = {dspy_module.PROGRAM_NODE: client.connector.priced_as(NodeCall.model_validate(config), home)}

    async def one_cell() -> Any:
        async with CellEnvelope(600.0, attempts=client.connector.cell_attempts, label="q"):
            return await client.run_query(
                Sample(id=0, query="q", ground_truth="4"),
                PipelineParams().with_nodes({dspy_module.PROGRAM_NODE: config}),
                bound=SendBound(input_tokens=20_000, output_tokens=2_000, usd=0.5),
                pairs=pairs,
                billed=CellBill(pipeline_schema([]), pairs),
            )

    # A real clock: the student runs in a worker thread, which a jumping clock outruns.
    with scoped(ledger=CycleEventLog(ledger)), scoped(book=spend_book(1.0)):
        return dict(asyncio.run(one_cell()))


def _priced(offline: Router) -> None:
    offline.rates = {"openai/gpt-x": {"input_cost_per_token": 1e-6, "output_cost_per_token": 2e-6}}
    assert pricing.refresh_rates(fact_root().home, force=True).fault is None, "the world's price list was not fetched"


def _program(lm: Any, calls: int, metric: Any, tool: Any = lambda: None) -> dspy_module.DspyProgram:
    """A student of *calls* `Predict` steps, each sending on *lm*, then its *tool*, judged by *metric*."""
    import dspy  # extras: dspy

    class _Calls(dspy.Module):  # type: ignore[misc]
        def __init__(self, calls: int) -> None:
            super().__init__()
            self.steps = [dspy.Predict("question -> answer") for _ in range(calls)]
            for step in self.steps:
                step.lm = lm

        def forward(self, question: str) -> Any:
            for step in self.steps:
                answer = step(question=question)
            tool()
            return answer

    example = dspy.Example(question="2+2?", answer="4").with_inputs("question")
    return dspy_module.DspyProgram(student=_Calls(calls), metric=metric, examples=[example])


def dspy_cells(world: Router, out: Path) -> dict[str, Any]:
    """The dspy cells, run where dspy is imported: a child process in the offline world, never the
    suite's (its `extras` import costs the suite's process tens of MB it never returns). What each
    cell paid."""
    from dspy import lm15

    complete_registries()
    # The world answers a resend's wait unslept (`offline_world.py::install_network`).
    with scoped(account=workspace()):
        _priced(world)
        resent_sends: list[int] = []
        lm = _scripted_lm(resent_sends, [lm15.ServerError("boom", status=500)])
        program = _program(lm, 2, lambda ex, pred: pred.answer == ex.answer)
        resent = _dspy_cell(program, 2, out / "resent.jsonl")

        judge_sends: list[int] = []
        judge = _scripted_lm(judge_sends, [])

        def judged(_example: Any, prediction: Any) -> float:
            # A model of the metric's own, asked with no adapter between.
            return float(bool(judge(f"Is {prediction.answer} right?", max_tokens=40)))

        judged_cell = _dspy_cell(_program(_scripted_lm(judge_sends, []), 1, judged), 2, out / "judged.jsonl")

        def raised(name: str, tool: Any) -> str:
            try:
                _dspy_cell(_program(_scripted_lm([], []), 1, lambda _ex, _pred: 1.0, tool), 2, out / f"{name}.jsonl")
            except CellUnscoreableError as exc:
                return exc.category
            return "answered"

        def locked() -> None:
            raise sqlite3.OperationalError("database is locked")

        def wrapped() -> None:
            try:
                locked()
            except sqlite3.Error as exc:
                raise ValueError("no passages") from exc

        tools = {"locked": locked, "wrapped": wrapped, "unread": lambda: json.loads("about 40")}
        ended = {name: raised(name, tool) for name, tool in tools.items()}
    return {
        "raised": ended,
        "resent": {
            "score": resent[dspy_module.SCORE_KEY],
            "sends": len(resent_sends),
            "reasoning": [bill.reasoning_tokens for bill in _lm_bills(out / "resent.jsonl")],
            "served": resent["step_tokens"][dspy_module.PROGRAM_NODE],
        },
        "judged": {"score": judged_cell[dspy_module.SCORE_KEY], "bills": len(_lm_bills(out / "judged.jsonl"))},
    }


def dspy_billed(net: Router, out: Path) -> dict[str, Any]:
    """The dspy cells, run where dspy is imported: a child process in the offline world, never the
    suite's (its `extras` import costs the suite's process tens of MB it never returns). What each
    paid."""
    import dspy  # extras: dspy
    from dspy import lm15

    from promptpotter.connectors import dspy_module  # extras: dspy

    complete_registries()
    home = fact_root().home  # Opened as every process door opens its home, before its first write.
    _priced_wire(net)
    jobs = out / "jobs"
    sends: list[int] = []
    script: list[Exception] = []
    keys: list[str | None] = []

    class _Engine:
        def complete(self, _request: Any) -> Any:
            sends.append(1)
            if script:
                raise script.pop(0)
            said = lm15.TextPart("[[ ## answer ## ]]\n4\n\n[[ ## completed ## ]]")
            return lm15.Response(
                id=None,
                model="gpt-x",
                message=lm15.Message.assistant([said]),
                finish_reason="stop",
                usage=lm15.Usage(input_tokens=11, output_tokens=3),
            )

    class _Calls(dspy.Module):  # type: ignore[misc]
        def __init__(self, calls: int) -> None:
            super().__init__()
            self.steps = [dspy.Predict("question -> answer") for _ in range(calls)]
            for step in self.steps:
                step.lm = dspy.LM("openai/gpt-x", engine=_Engine(), cache=False)
            # Never called: DSPy connects it, so the cell hands it the wallet's key.
            self.connected = dspy.Predict("question -> answer")
            self.connected.lm = dspy.LM("openai/gpt-x", cache=False)

        def forward(self, question: str) -> Any:
            keys.append(self.connected.lm.kwargs.get("api_key"))
            for step in self.steps:
                answer = step(question=question)
            return answer

    dspy_ledger = CycleEventLog(out / "dspy.jsonl")
    example = dspy.Example(question="2+2?", answer="4").with_inputs("question")
    rows: list[PipelineData] = []

    def dspy_cell(calls: int, *fails: Exception) -> dict[str, Any]:
        sends.clear()
        script[:] = fails
        program = dspy_module.DspyProgram(
            student=_Calls(calls), metric=lambda ex, pred: pred.answer == ex.answer, examples=[example]
        )
        client = BackendClient(
            dspy_module.CONNECTOR,
            endpoint=None,
            workload=InProcessWorkload(experiment=None, experiment_dir=None, program=program),
            jobs_dir=jobs,
            home=home,
        )
        config = {"prompt": "Answer.", "model": "openai/gpt-x", "max_calls": 2, "max_tokens": 50}
        pairs = {dspy_module.PROGRAM_NODE: client.connector.priced_as(NodeCall.model_validate(config), home)}
        bill = CellBill(pipeline_schema([]), pairs)

        async def one_cell() -> Any:
            async with CellEnvelope(600.0, attempts=client.connector.cell_attempts, label="q"):
                return await client.run_query(
                    Sample(id=0, query="q", ground_truth="4"),
                    PipelineParams().with_nodes({dspy_module.PROGRAM_NODE: config}),
                    bound=SendBound(input_tokens=20_000, output_tokens=2_000, usd=0.5),
                    pairs=pairs,
                    billed=bill,
                )

        # A real clock: the student runs in a worker thread, which a jumping clock outruns.
        line = CellLine()
        with _billing_on(dspy_ledger, purse), scoped(cell_line=line):
            data = asyncio.run(one_cell())
            rows.append(replace(bill.row, unread_sends=line.unread_sends()))
        return cast("dict[str, Any]", data)

    def lm_bills() -> list[tuple[int, int, float | None, float | None]]:
        return [
            (r.input_tokens, r.output_tokens, r.price.cost_usd, r.price.rate_priced_usd)
            for r in _token_bills(dspy_ledger)
            if r.input_tokens
        ]

    def ended(calls: int, *fails: Exception) -> list[Any]:
        """How the cell ended: answered, halted, a hole and its category, or the send's close."""
        try:
            dspy_cell(calls, *fails)
        except CellHaltedError:
            return ["halted", None, None]
        except CellSendRefusedError as refusal:
            return ["refused", refusal.category, None]
        except CellInfrastructureError as hole:
            return ["infrastructure", hole.category, None]
        except FailedSendError as refused:
            return ["closed", refused.outcome.failure, refused.outcome.status]
        return ["answered", None, None]

    account = workspace()
    with scoped(account=account), scoped(ledger=CycleEventLog(out / "bound.jsonl")), scoped(round=1):
        # The one purse every cell bills, laid once the account it draws on is bound.
        purse = spend_book(1.0)
        answered = dspy_cell(2)
        replays = CycleEventLog(out / "replays.jsonl")
        replay_arm = spend_book(1.0, meters="search_incurred", metered_on=replays.path)
        with _billing_on(replays, replay_arm):
            emit_replayed_step_tokens(rows[-1], None, "replayed")
        step = rows[-1].step_tokens[dspy_module.PROGRAM_NODE]
        paid = {
            "score": answered[dspy_module.SCORE_KEY],
            "row_input": answered["step_tokens"][dspy_module.PROGRAM_NODE]["input"],
            "bills": lm_bills(),
            "sent_usd": purse.count().billed.usd,
            "row_route": [step.model, step.provider],
            "row_usd": step.rate_priced_usd,
            "replay_usd": replay_arm.count().billed.usd,
        }
        paid["halted"] = [ended(3)[0], len(sends), len(lm_bills())]
        paid["holes"] = [
            ended(1, fail)
            for fail in (
                lm15.TransportError("refused"),
                lm15.BillingError("Insufficient credits", status=402),
                lm15.InvalidRequestError("Your credit balance is too low", status=400),
                lm15.InvalidRequestError("unknown field", status=400),
                lm15.StreamAssemblyError("the reply broke off"),
            )
        ]
        account.api_keys.put("openai", SecretStr("sk-own"))
        dspy_cell(1)
        paid["keys"] = [keys[0], keys[-1]]
    return paid
