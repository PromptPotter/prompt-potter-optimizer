"""The signal a raised stop ends a run on; the gates that trip one are `application/run_stop.py`'s."""

from __future__ import annotations

from typing import TYPE_CHECKING

from promptpotter.domain.phases import StopReason

if TYPE_CHECKING:
    from promptpotter.domain.fork import RebaseRequest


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
