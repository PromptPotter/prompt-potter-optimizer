"""A scoring phase's one exit (`application/scoring/turns.py::phase_exit`): what it awaits, and what a raise
past the stop that ended the walk keeps of that stop, so the pause, refusal or crash stays in the traceback."""

import asyncio
from collections.abc import Coroutine
from typing import Any

import pytest

from promptpotter.application.scoring.turns import PhaseEnd, phase_exit
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.scoring import GradedCell


class _Phase:
    """A phase whose `land` or `bank` raises *at* its name; it logs each step the exit takes."""

    def __init__(self, raises: dict[str, BaseException]) -> None:
        self.cancels, self.raises, self.did = False, raises, list[str]()
        self.caught: dict[ArmKey, list[GradedCell]] = {}

    def _step(self, name: str) -> None:
        self.did.append(name)
        if (fault := self.raises.get(name)) is not None:
            raise fault

    def cancel_out(self) -> None:
        self._step("cancel_out")

    async def land(self) -> None:
        self._step("land")

    def bank(self) -> None:
        self._step("bank")

    def keep_cut(self) -> None:
        self._step("keep_cut")

    def discard(self) -> None:
        self._step("discard")


def _driven(exit_: Coroutine[Any, Any, PhaseEnd]) -> BaseException:
    """The exit run to its end with no event loop (nothing it awaits suspends): what it raised."""
    with pytest.raises(BaseException) as raised:
        exit_.send(None)
    return raised.value


def test_a_raise_from_land_keeps_the_stop_that_ended_the_walk_as_its_context() -> None:
    stop, fault = RuntimeError("paused"), OSError("the connector broke")
    phase = _Phase({"land": fault})
    assert _driven(phase_exit(phase, stop, keep_cut=False)) is fault
    assert fault.__context__ is stop, "the pause left the traceback"
    assert phase.did == ["land", "discard"], phase.did


def test_a_raise_from_bank_keeps_the_stop_that_ended_the_walk_as_its_context() -> None:
    stop, fault = RuntimeError("refused"), OSError("the archive refused")
    phase = _Phase({"bank": fault})
    assert _driven(phase_exit(phase, stop, keep_cut=False)) is fault
    assert fault.__context__ is stop, "the refusal left the traceback"
    assert phase.did == ["land", "bank", "discard"], phase.did


def test_a_second_cancel_inside_land_keeps_the_first_as_its_context() -> None:
    stop, again = asyncio.CancelledError("first"), asyncio.CancelledError("second")
    phase = _Phase({"land": again})
    assert _driven(phase_exit(phase, stop, keep_cut=False)) is again
    assert again.__context__ is stop, "the first cancel left the traceback"
    assert phase.did == ["cancel_out", "land", "discard"], phase.did


def test_a_closed_coroutine_awaits_nothing_its_calls_only_cancelled() -> None:
    stop, phase = GeneratorExit(), _Phase({})
    assert _driven(phase_exit(phase, stop, keep_cut=False)) is stop
    assert phase.did == ["discard"], f"a closed coroutine awaited: {phase.did}"
