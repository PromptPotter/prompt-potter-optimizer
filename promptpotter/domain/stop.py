"""The end of a run as ONE value (`RunEnd`), and the signal a raised stop carries to it (`StopLoop`).
Which stop an end is, is decided once: `application/run_stop.py::run_end`."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from promptpotter.domain.phases import PauseCause, StopReason

if TYPE_CHECKING:
    from promptpotter.domain.fork import RebaseRequest
    from promptpotter.domain.records.error import ErrorRecord


class StopLoop(Exception):  # noqa: N818 — control-flow signal, not an error
    def __init__(
        self,
        reason: StopReason,
        *,
        unmeasured: int | None = None,
        fork: RebaseRequest | None = None,
        detail: str = "",
    ) -> None:
        if (reason is StopReason.REBASED) != (fork is not None):
            raise ValueError("a REBASED stop, and only one, carries the fork it asks for")
        self.reason = reason
        # Why its raiser stopped, in its own words: its run-phase record's `detail`.
        self.detail = detail
        # Cells of the walk this stop left unmeasured, where the raiser is a walk.
        self.unmeasured = unmeasured
        self.fork = fork
        super().__init__(reason.value)


@dataclass(frozen=True)
class RunEnd:
    """How a run ended, as every door that closes it reads it. ``cause`` is a pause's, where no
    ledger asked it; ``open_round`` the round it cut, ``None`` at a boundary; ``owed`` the cancel
    still owed to its asker, re-raised past the close."""

    reason: StopReason
    detail: str = ""
    error: ErrorRecord | None = None
    fork: RebaseRequest | None = None
    cause: PauseCause = PauseCause.INTERRUPT
    open_round: int | None = None
    owed: BaseException | None = field(default=None, compare=False)
