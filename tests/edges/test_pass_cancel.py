"""A paid pass stops by its command's cancel at every door, and a command acts on the address it
resolves (`application/jobs/launcher/admission.py::paid_pass`, `application/commands/dispatcher.py::CommandDispatcher`)."""

import asyncio
import signal
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from world import World

from edges.factories import minted_inner_tree
from promptpotter.application.caller import Caller
from promptpotter.application.commands import measuring
from promptpotter.application.commands.dispatcher import Applier, CommandCall, CommandDispatcher
from promptpotter.application.host_surface import (
    IDEMPOTENCY_KEY,
    CallTool,
    CancelTask,
    HostSession,
    HostTask,
    TaskResultOf,
    TaskStatusOf,
)
from promptpotter.application.jobs.launcher.admission import PassStoppedError, paid_pass
from promptpotter.application.run_phase_control import RunControl
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import CancelPayload, HeldOutPayload, VerifyCandidatePayload
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.presentation.cli.commands.launch import ctrl_c_stops_pass
from promptpotter.shared.errors import ConflictError, NotFoundError, PotterError
from promptpotter.shared.measurement_context import MeasurementRole


class _Filed(NamedTuple):
    stores: Stores
    hop: CycleHop

    @property
    def cycle_dir(self) -> Path:
        return self.stores.campaigns.cycle_dir(self.hop)


@pytest.fixture
def filed_cycle(world: World) -> _Filed:
    """A campaign minted by the world's real mint: what a command door finds."""
    return _Filed(world.stores, asyncio.run(world.minted()))


async def _held_pass(filed: _Filed, stop: Callable[[], Awaitable[object]], acting: str | None = None) -> None:
    stores = filed.stores
    async with paid_pass(
        stores=stores,
        pass_kind=MeasurementRole.BENCH,
        at=stores.campaigns.campaign_cycle(filed.hop),
        declared=Budget(),
        sends=(),
        acting=acting,
    ):
        await stop()
        # What the walk and every wait inside a pass do once its cancel stands.
        walk = RunControl(
            commands=stores.commands,
            enclosing=(stores.campaigns.subject(filed.hop),),
            acting=() if acting is None else (acting,),
        )
        if walk.pause_requested() and (pause := run_scope().pause) is not None and pause.pause_requested():
            raise asyncio.CancelledError("aborted")
        raise AssertionError("a stop left the pass running")


def _cancels(stores: Stores) -> list[object]:
    book = stores.commands.book()
    return [
        record.payload.command_id
        for _, record in book.lines()
        if isinstance(record.payload, CancelPayload) and book.status(record.command_id) == "applied"
    ]


def _passing(filed: _Filed, stop: Callable[[], Awaitable[object]]) -> Callable[[Any], Awaitable[Any]]:
    async def _verify(dispatched: Any) -> Applier[None]:
        return Applier(lambda: _held_pass(filed, stop, dispatched.command_id))

    return _verify


def _verify_call(hop: CycleHop, candidate_id: str) -> CommandCall[Any]:
    return CommandCall(
        VerifyCandidatePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, candidate_id=candidate_id),
        door=Door.HOST,
    )


async def _cancel_command(stores: Stores, command_id: str) -> str:
    sent = CommandCall(CancelPayload(command_id=command_id), door=Door.HOST)
    return (await CommandDispatcher(stores).dispatch(sent)).ack


# The cancel after the pass ended names the task the host cancel opened.
def test_a_host_cancel_stops_a_pass_by_its_commands_cancel(
    monkeypatch: pytest.MonkeyPatch, filed_cycle: _Filed
) -> None:
    stores = filed_cycle.stores
    host = HostSession(Caller(stores))
    held_task: dict[str, str] = {}
    # The act runs on past the answer, so it can reach its pass before the host holds the id.
    answered = asyncio.Event()

    async def _cancel_held() -> HostTask:
        await answered.wait()
        return await host.answer(CancelTask(held_task["held"]))

    async def _host_cancel() -> tuple[HostTask, str]:
        sent = {
            "campaign_id": filed_cycle.hop.campaign_id,
            "cycle_id": filed_cycle.hop.cycle_id,
            "candidate_id": "held",
            IDEMPOTENCY_KEY: "held",
        }
        opened = await host.answer(CallTool("verify-candidate", sent))
        assert opened.task is not None
        held_task["held"] = opened.task.task_id
        answered.set()
        with pytest.raises(PotterError) as stopped:
            await host.answer(TaskResultOf(opened.task.task_id))
        return await host.answer(TaskStatusOf(opened.task.task_id)), stopped.value.code

    before = len(_cancels(stores))
    with monkeypatch.context() as patched:
        patched.setattr(measuring, "verify_candidate", _passing(filed_cycle, _cancel_held))
        cancelled, result_code = asyncio.run(_host_cancel())
    assert cancelled.status == "cancelled" and "cancel by" in cancelled.status_message, (
        "a host cancel left the pass running"
    )
    assert result_code == PassStoppedError.code, "a stopped pass's result is not its refusal"
    assert len(_cancels(stores)) == before + 1 and held_task["held"] in _cancels(stores), (
        "a host cancel ended the pass without its cancel"
    )
    assert stores.commands.book().stop(held_task["held"]) is None, "a door's stop outlived its pass"
    assert stores.campaigns.holder(filed_cycle.hop) is None, "the pass kept its cycle"
    # A cancel of a command that ended stands for nothing, so no stop waits for whatever holds
    # the cycle next.
    assert asyncio.run(_cancel_command(stores, held_task["held"])) == "applied", (
        "a cancel of an ended command was refused"
    )
    assert stores.commands.book().stop(held_task["held"]) is None, "a cancel after its pass ended stood"
    with pytest.raises(NotFoundError):
        asyncio.run(_cancel_command(stores, "never-filed"))


def test_a_ctrl_c_stops_a_pass_by_its_commands_cancel(monkeypatch: pytest.MonkeyPatch, filed_cycle: _Filed) -> None:
    stores = filed_cycle.stores
    landed: list[str] = []
    pressed_call = _verify_call(filed_cycle.hop, "pressed")

    async def _press() -> None:
        signal.raise_signal(signal.SIGINT)
        # A send already out bills either way: the press stops the pass at its next
        # checkpoint, never by cancelling the wait on what it paid for.
        while stores.commands.book().stop(pressed_call.command_id) is None:
            await asyncio.to_thread(lambda: None)
        landed.append(pressed_call.command_id)

    async def _ctrl_c() -> str:
        with monkeypatch.context() as patched:
            patched.setattr(measuring, "verify_candidate", _passing(filed_cycle, _press))
            with pytest.raises(PassStoppedError) as ended, ctrl_c_stops_pass(CommandDispatcher(stores), pressed_call):
                await CommandDispatcher(stores).dispatch(pressed_call)
        return str(ended.value)

    before = len(_cancels(stores))
    pressed = asyncio.run(_ctrl_c())
    assert "cancel by" in pressed, "a Ctrl+C left the pass running"
    assert len(landed) == 1, "a Ctrl+C cancelled the pass's in-flight sends (bl1.B2)"
    assert len(_cancels(stores)) == before + 1, "a Ctrl+C ended the pass without its cancel"
    assert stores.campaigns.holder(filed_cycle.hop) is None, "the pass kept its cycle"


def test_a_refused_ctrl_c_stop_is_said_while_the_run_goes_on(
    filed_cycle: _Filed, capsys: pytest.CaptureFixture[str]
) -> None:
    # A cancel of a command never filed is refused; a swallowed one leaves a paid run going unsaid.
    unfiled = _verify_call(filed_cycle.hop, "never-filed")

    async def _ctrl_c() -> str:
        with ctrl_c_stops_pass(CommandDispatcher(filed_cycle.stores), unfiled):
            signal.raise_signal(signal.SIGINT)
            await asyncio.sleep(0)  # the handler's spawn of the stop lands on the loop
            await asyncio.gather(*asyncio.all_tasks() - {asyncio.current_task()})
        return capsys.readouterr().err

    assert asyncio.run(_ctrl_c()).strip(), "a refused Ctrl+C stop said nothing"


def test_a_command_resolves_an_l4_leaf_by_the_rule_a_read_takes(
    monkeypatch: pytest.MonkeyPatch, filed_cycle: _Filed, world: World
) -> None:
    stores = filed_cycle.stores
    # The command addresses the leaf by the id prefix a read takes, below its chain, so the act
    # reaches the leaf's campaign under its full id.
    peer = filed_cycle.hop
    inner_dir = minted_inner_tree(stores, peer.campaign_id, peer.cycle_id).projects_root
    (inner_dir / stores.tenant_id).mkdir(exist_ok=True)
    inner = inner_tree(stores, (peer,))
    leaf = asyncio.run(World(inner, world.net, world.scratch / "inner").minted())
    reached: list[CycleHop] = []

    async def _verify_reached(dispatched: Any) -> Any:
        reached.append(dispatched.at.hop)
        raise ConflictError("reached")

    addressed = Subject.parse(
        f"candidate:{leaf.campaign_id[:7]}/{leaf.cycle_id}/r1/c1;in={peer.campaign_id}::{peer.cycle_id}"
    )
    verify = VerifyCandidatePayload.model_validate({**addressed.command_fields, "candidate_id": addressed.candidate_id})
    with monkeypatch.context() as patched:
        patched.setattr(measuring, "verify_candidate", _verify_reached)
        with pytest.raises(ConflictError):
            asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(verify, door=Door.HOST)))
    assert reached == [leaf], "a command resolved its leaf by another rule than a read's"


def test_a_campaigns_command_by_a_prefix_acts_on_its_full_id_as_a_cycles_does(
    monkeypatch: pytest.MonkeyPatch, filed_cycle: _Filed
) -> None:
    stores = filed_cycle.stores
    benched: list[str] = []

    async def _bench_reached(dispatched: Any) -> Any:
        benched.append(dispatched.payload.campaign_id)
        raise ConflictError("reached")

    bench_by_prefix = HeldOutPayload(campaign_id=filed_cycle.hop.campaign_id[:3])
    with monkeypatch.context() as patched:
        patched.setattr(measuring, "held_out", _bench_reached)
        with pytest.raises(ConflictError):
            asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(bench_by_prefix, door=Door.HOST)))
    assert benched == [filed_cycle.hop.campaign_id], "a campaign's command acted on the typed prefix"


def test_a_host_task_is_filed_at_the_address_its_dispatch_acted_on(
    monkeypatch: pytest.MonkeyPatch, filed_cycle: _Filed
) -> None:
    stores = filed_cycle.stores
    host = HostSession(Caller(stores))
    # The filing names the pass's cycle even once another campaign shares the sent prefix.
    sent_by_prefix = {
        "campaign_id": filed_cycle.hop.campaign_id[:3],
        "cycle_id": filed_cycle.hop.cycle_id,
        "candidate_id": "c1",
        IDEMPOTENCY_KEY: "verify-by-prefix",
    }

    async def _tracked_by_prefix() -> HostTask:
        opened = await host.answer(CallTool("verify-candidate", sent_by_prefix))
        assert opened.task is not None
        return opened.task

    async def _verify_filed(_: Any) -> Applier[None]:
        async def _reached() -> None:
            raise ConflictError("reached")

        return Applier(_reached)

    with monkeypatch.context() as patched:
        patched.setattr(measuring, "verify_candidate", _verify_filed)
        tracked = asyncio.run(_tracked_by_prefix())
    filed = stores.commands.book().filing(tracked.task_id)
    assert filed is not None and isinstance(filed.payload, VerifyCandidatePayload), filed
    assert filed.payload.campaign_id == filed_cycle.hop.campaign_id, (
        "a host task filed the prefix it was sent by, which a later mint can make ambiguous"
    )
