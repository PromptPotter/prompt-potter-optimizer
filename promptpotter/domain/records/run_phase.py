"""A phase's bracket and the runner's own declaration of the phase it is in."""

import re
from pathlib import PurePath
from typing import Annotated, ClassVar, Literal

from pydantic import Field

from promptpotter.domain.arms import Proposal
from promptpotter.domain.phase_acts import PhaseAct
from promptpotter.domain.phases import STOP_REASON_INFO, PauseCause, RunPhase, StopOutcome, StopReading, StopReason
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.spend_rollup import StopSpend
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import fault_said


class PhaseRecord(CycleRecord):
    """A phase's bracket; ``act`` is what the step said on it, worded at render."""

    record_type: Literal["phase"] = "phase"
    phase: str
    step: Literal["enter", "exit"]
    round: int | None = None
    act: PhaseAct | None = None


class Running(FrozenModel):
    run_phase: Literal[RunPhase.RUNNING] = RunPhase.RUNNING


class Paused(FrozenModel):
    run_phase: Literal[RunPhase.PAUSED] = RunPhase.PAUSED
    stop_reason: StopReason
    cause: PauseCause
    detail: str = ""


class Ended(FrozenModel):
    run_phase: Literal[RunPhase.TERMINAL] = RunPhase.TERMINAL
    stop_reason: StopReason
    # What said so, where the stop's raiser gave a reason: an optimizer's abort, a refused send.
    detail: str = ""


class ArmsGate(FrozenModel):
    run_phase: Literal[RunPhase.GATE] = RunPhase.GATE
    # What the hold offers to keep, in the order its act's `keep` indexes.
    drafts: list[Proposal] = Field(default_factory=list)
    # By draft id, the value each param it moves ran at in what it was made from, which the round's schema alone says;
    # a draft that moves none, or whose maker the round no longer held, is absent.
    ran_at: dict[str, dict[str, object]] = Field(default_factory=dict)


type DeclaredPhase = Annotated[Running | Paused | Ended | ArmsGate, Field(discriminator="run_phase")]


class RunPhaseRecord(CycleRecord):
    """The runner's own declaration: every other phase is derived off the last one, never said."""

    forks_inherit: ClassVar[bool] = False
    record_type: Literal["run_phase"] = "run_phase"
    state: DeclaredPhase
    spend: StopSpend | None = None

    @classmethod
    def stop(
        cls,
        stop_reason: StopReason,
        *,
        cause: PauseCause | None = None,
        detail: str = "",
        spend: StopSpend | None = None,
    ) -> RunPhaseRecord:
        if STOP_REASON_INFO[stop_reason].outcome is not StopOutcome.PAUSED:
            return cls(state=Ended(stop_reason=stop_reason, detail=detail), spend=spend)
        if cause is None:
            raise ValueError(f"a {stop_reason.value} stop pauses the cycle and names no cause")
        return cls(state=Paused(stop_reason=stop_reason, cause=cause, detail=detail), spend=spend)

    def stop_reading(self, raised_in: str | None) -> StopReading | None:
        """The stop it declares, as every door reads it, *raised_in* the site of the error filed before it
        (`cycle_state.py::DECLARED`); ``None`` where it declares none."""
        state = self.state
        return declared_stop(state, self.timestamp, raised_in) if isinstance(state, Paused | Ended) else None


def declared_stop(state: Paused | Ended, at: str, raised_in: str | None) -> StopReading:
    return StopReading(
        stop_reason=state.stop_reason,
        cause=state.cause if isinstance(state, Paused) else None,
        detail=state.detail,
        site=raised_in,
        at=at,
    )


_FRAME = re.compile(r'^  File "(?P<file>[^"]+)", line (?P<line>\d+), in (?P<function>.+)$', re.MULTILINE)


class ErrorRecord(CycleRecord):
    record_type: Literal["error"] = "error"
    # Exception class name — operator-facing diagnostic, never load-bearing for routing.
    kind: str
    # The exception's first non-blank line, else its class name; the lines after it are `detail`.
    message: str
    detail: str | None
    traceback: str | None = None
    stop_reason: StopReason
    round: int | None = None

    @classmethod
    def raised(
        cls,
        exc: BaseException,
        *,
        kind: str,
        stop_reason: StopReason,
        traceback: str | None = None,
        round: int | None = None,
    ) -> ErrorRecord:
        message, detail = fault_said(exc)
        return cls(kind=kind, message=message, detail=detail, traceback=traceback, stop_reason=stop_reason, round=round)

    @property
    def site(self) -> str | None:
        """The frame that raised, as its traceback files it: `function (file:line)`; ``None`` where it filed none."""
        frames = _FRAME.findall(self.traceback or "")
        if not frames:
            return None
        file, line, function = frames[-1]
        return f"{function} ({PurePath(file).name}:{line})"
