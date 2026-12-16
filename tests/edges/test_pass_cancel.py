"""A paid pass stops by its command's cancel at a Ctrl+C (`application/jobs/launcher/admission.py::paid_pass`,
`presentation/cli/commands/launch.py::ctrl_c_stops_pass`)."""

import asyncio
import signal
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from world import World

from promptpotter.application.commands import measuring
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.jobs.launcher.admission import PassStoppedError, paid_pass
from promptpotter.application.run_phase_control import RunControl
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import CancelPayload, VerifyCandidatePayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.presentation.cli.commands.launch import ctrl_c_stops_pass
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
    async def _verify(dispatched: Any) -> None:
        await _held_pass(filed, stop, dispatched.command_id)

    return _verify


def _verify_call(hop: CycleHop, candidate_id: str) -> CommandCall[Any]:
    return CommandCall(
        VerifyCandidatePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, candidate_id=candidate_id),
        door=Door.HOST,
    )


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
