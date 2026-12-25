"""The end of a run as ONE value (`RunEnd`), the signal a raised stop carries to it (`StopLoop`), and
what a cycle's one close answers beside it (`CycleResult`). Which stop an end is, is decided once:
`application/run_stop.py::run_end`; where it is declared, once: `runner/entry.py::close_cycle`."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from promptpotter.domain.bench import BenchScore
from promptpotter.domain.cycle_result import CycleFinal
from promptpotter.domain.phases import PauseCause, StopReason
from promptpotter.domain.ruler import LevelSeries
from promptpotter.domain.run_standing import LiftLevels, RoundClocks
from promptpotter.domain.spend_rollup import SpendRollup

if TYPE_CHECKING:
    from promptpotter.domain.fork import RebaseRequest
    from promptpotter.domain.records.run_phase import ErrorRecord
    from promptpotter.shared.errors import PotterError


class StopLoop(Exception):  # noqa: N818 — control-flow signal, not an error
    def __init__(
        self, reason: StopReason, *, unmeasured: int | None = None, fork: RebaseRequest | None = None, detail: str = ""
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
    ledger asked it; ``owed`` the cancel still owed to its asker, re-raised past the close; ``refused`` the refusal it
    stopped on, never re-raised: its job's END line files it (`opening.py::Opening.refused`)."""

    reason: StopReason
    detail: str = ""
    error: ErrorRecord | None = None
    fork: RebaseRequest | None = None
    cause: PauseCause = PauseCause.INTERRUPT
    owed: BaseException | None = field(default=None, compare=False)
    refused: PotterError | None = field(default=None, compare=False)


@dataclass(frozen=True)
class CycleResult:
    """What a cycle's close answers: the end the loop returned (`run_stop.py::run_end`), the final
    it banked, and what the cycle's folds read at the close."""

    end: RunEnd
    final: CycleFinal
    # The LINE's, origin-exclusive: every round its cycles ran, a rebase's discarded ones included; then those since a
    # person last cut it, which `spend` is the bill of.
    n_rounds_after_origin: int
    n_asked_rounds: int
    # The round the line ran on from at that cut (`PersonCut.round`); `None` where no person cut it.
    asked_from: int | None
    # `run_standing.py::round_clocks` over the cycle's own rounds past the origin.
    clocks: RoundClocks
    bench: BenchScore
    # The individual each round ended on, never the proposals; `None` on a cycle that never started.
    level_series: LevelSeries | None
    # The line's paired-lift ladder (`campaign_store.py::CampaignStore.lift_levels`); `None` on a cycle that never started.
    lift_levels: LiftLevels | None
    spend: SpendRollup
