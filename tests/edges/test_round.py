"""A round's arms gate (`application/runner/round.py::operator_arms`): the answers it takes, and the ones no gate
of its run may take."""

import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import pytest
from factories import samples
from offline_world import Router

from edges.factories import on_jumping_clock, opened_round
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.runner.round import operator_arms, round_context
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import SubmitArmsPayload, SubmittedArm
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import LaunchMove
from promptpotter.domain.phases import RunPhase, RunState
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.io import rung_until
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PotterError

_AUTHORED = {"arm_gate": "author"}
# Wall seconds a stalled handler waits on the next gate before the fact fails instead of hanging.
_STALL_S = 60


async def _answer(stores: Stores, hop: CycleHop, said: str) -> str:
    arm = SubmittedArm(prompt_fields={"llm_only": {"instruction": said}}, changes_description=said)
    payload = SubmitArmsPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, arms=[arm])
    return (await CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.HOST))).accepted.command_id


def _started(stores: Stores, hop: CycleHop) -> None:
    """The opened round's job STARTed, as `run_job` moves it: a gate reads open to its producer alone."""
    held = stores.campaigns.holder(hop)
    assert held is not None, "an opened round's job holds its cycle"
    JobRegistry.attach(stores.jobs_dir).move(held.job.job_id, LaunchMove.START)


async def _gate_opened(stores: Stores, hop: CycleHop, holding: asyncio.Task[Any]) -> bool:
    """Whether the run's ledger reads its gate open before *holding* returns, which it does only on an answer."""
    opened = asyncio.ensure_future(
        rung_until(
            lambda: stores.campaigns.run_state(hop).run_phase is RunPhase.GATE or None, stores.campaigns.ledger(hop)
        )
    )
    await asyncio.wait({holding, opened}, return_when=asyncio.FIRST_COMPLETED)
    opened.cancel()
    return not holding.done()


@on_jumping_clock
async def test_a_gate_takes_its_first_answer_and_voids_the_rest_as_it_closes(
    built_stores: Stores, offline: Router
) -> None:
    async with opened_round(built_stores, offline, samples(3, "TRUE"), optimization=_AUTHORED) as ctx:
        hop = ctx.cycle.session.hop
        await asyncio.to_thread(_started, built_stores, hop)
        holding = asyncio.create_task(operator_arms(ctx, []))
        assert await _gate_opened(built_stores, hop, holding), "the round took an answer before its gate opened"
        # Both land while the run's loop waits blocked on them, so the close finds the second standing.
        with ThreadPoolExecutor(1) as aside:
            asked = aside.submit(lambda: [asyncio.run(_answer(built_stores, hop, s)) for s in ("One.", "Two.")])
            taken, other = asked.result()
        await holding
        # Read while the run still holds the cycle: its release would void the other by itself.
        statuses = [built_stores.commands.book().status(c) for c in (taken, other)]
    assert statuses == ["applied", "voided"], "an answer outlived its gate"


@on_jumping_clock
async def test_an_answer_asked_of_a_closed_gate_answers_no_later_one_however_late_its_ack(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Its handler reads the first gate open, stalled until the next gate opened: its ack lands inside that gate.
    looping = threading.current_thread()
    async with opened_round(built_stores, offline, samples(3, "TRUE"), optimization=_AUTHORED) as ctx:
        hop, campaigns = ctx.cycle.session.hop, built_stores.campaigns
        await asyncio.to_thread(_started, built_stores, hop)
        holding = asyncio.create_task(operator_arms(ctx, []))
        assert await _gate_opened(built_stores, hop, holding), "the round took an answer before its gate opened"
        read_open, read_now = campaigns.run_state(hop), campaigns.run_state
        await _answer(built_stores, hop, "Taken.")
        await holding
        reading, released = threading.Event(), threading.Event()

        def stalled(*args: Any, **kwargs: Any) -> RunState:
            if threading.current_thread() is looping:
                return read_now(*args, **kwargs)
            reading.set()
            assert released.wait(_STALL_S), "the next gate never opened"
            return read_open

        with monkeypatch.context() as stalling:
            stalling.setattr(campaigns, "run_state", stalled)
            late = asyncio.create_task(_answer(built_stores, hop, "Late."))
            try:
                assert await asyncio.to_thread(reading.wait, _STALL_S), "the late answer's handler read no gate"
                with scoped(round=ctx.round_num + 1):
                    holding = asyncio.create_task(operator_arms(round_context(ctx.cycle, ctx.round_num + 1), []))
                assert await _gate_opened(built_stores, hop, holding), "the next gate opened on an answer of its own"
            finally:
                released.set()
            stale = await late
        try:
            answered = await _answer(built_stores, hop, "Next.")
        except PotterError as refused:
            pytest.fail(f"the next gate closed on an answer asked of the one before, refusing its own: {refused}")
        await holding
        statuses = [built_stores.commands.book().status(c) for c in (stale, answered)]
    assert statuses == ["voided", "applied"], "an answer asked of a closed gate answered the next"
