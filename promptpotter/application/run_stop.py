"""How a run ends: `run_end`, the ONE reading of the end a raise stops a run on, and the gates that
trip one. The words themselves are the domain's (`domain/phases.py::StopReason`)."""

from __future__ import annotations

import asyncio
import traceback
from collections.abc import Sequence
from typing import TYPE_CHECKING

from promptpotter.domain.account_words import refusal_words
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.phases import (
    ERROR_CATEGORY_INFO,
    STOP_REASON_INFO,
    PauseCause,
    StopCategory,
    StopOutcome,
    StopReason,
)
from promptpotter.domain.records.error import ErrorRecord
from promptpotter.domain.stop import RunEnd, StopLoop
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.shared.errors import (
    ErrorCategory,
    OptimizerTimeoutError,
    PayloadInvalidError,
    PromptCompositionError,
    ResumeDivergenceError,
    SendRefusedError,
)
from promptpotter.shared.statistics import anytime_level_lower

if TYPE_CHECKING:
    from promptpotter.domain.campaign_config import GateMode, OptimizationConfig
    from promptpotter.domain.round_health import DegradationHealth
    from promptpotter.domain.run_standing import RunStanding
    from promptpotter.domain.scoring import GradedCell
    from promptpotter.infrastructure.llm.spend_book import SpendBook


RUN_STOPS = (StopLoop, SendRefusedError)
# `SystemExit` and `GeneratorExit` still pass.
RUN_ENDS = (Exception, KeyboardInterrupt, asyncio.CancelledError)

_UNHELD = "the launch was interrupted before it held a run"


def _reason(exc: BaseException) -> StopReason:
    match exc:
        case StopLoop():
            return exc.reason
        case SendRefusedError() if (stop := ERROR_CATEGORY_INFO[exc.category].stops) is not None:
            return stop
        # A KeyboardInterrupt is the PAUSE FLAG's stop; an outer sample deadline cancels the same way.
        case KeyboardInterrupt() | asyncio.CancelledError():
            return StopReason.PAUSED
        case PromptCompositionError():
            return StopReason.RENDER_ERROR
        case ResumeDivergenceError():
            return StopReason.DIVERGED
        case PayloadInvalidError():
            return StopReason.INPUT_REFUSED
        case OptimizerTimeoutError():
            return StopReason.OPTIMIZER_TIMEOUT
        case _:
            return StopReason.CRASHED


def run_end(exc: BaseException, *, open_round: int | None = None, admitted: bool = True) -> RunEnd:
    """THE reading of the end *exc* raises: its stop, its own words (a `StopLoop`'s, a refused
    send's sentence), its error record where it failed, and the cancel still owed. A raise before
    its launch was *admitted* to a run is NOT_ADMITTED, its fault filed as the only words of why."""
    reason = _reason(exc) if admitted else StopReason.NOT_ADMITTED
    info = STOP_REASON_INFO[reason]
    if isinstance(exc, SendRefusedError):
        detail = refusal_words(exc)
    else:
        detail = exc.detail if isinstance(exc, StopLoop) else ""
    error = None
    if info.outcome is StopOutcome.FAILED or not admitted:
        trace = "".join(traceback.format_exception(exc)) if info.has_traceback else None
        error = ErrorRecord.raised(
            exc,
            kind=type(exc).__name__,
            stop_reason=reason,
            traceback=trace,
            round=current_round(),
        )
    cancelled = isinstance(exc, asyncio.CancelledError)
    return RunEnd(
        reason,
        detail=detail or ("" if admitted else _UNHELD),
        error=error,
        fork=exc.fork if isinstance(exc, StopLoop) else None,
        cause=PauseCause.CANCELLED if cancelled else PauseCause.INTERRUPT,
        open_round=open_round,
        owed=exc if cancelled else None,
    )


def is_budget_stop(reason: StopReason) -> bool:
    return STOP_REASON_INFO[reason].category is StopCategory.BUDGET


def budget_cut(exc: BaseException) -> StopLoop | None:
    """A budget stop as it travels on: a walk's own, or a refused send's, in its sentence."""
    if not isinstance(exc, RUN_STOPS) or not is_budget_stop(reason := _reason(exc)):
        return None
    return exc if isinstance(exc, StopLoop) else StopLoop(reason, detail=refusal_words(exc))


def budget_stop(book: SpendBook) -> StopLoop | None:
    """Read between samples and at a round boundary, in the book's count; a SEND is the book's."""
    refused = book.exhausted()
    if refused is None or (reason := ERROR_CATEGORY_INFO[refused].stops) is None:
        return None
    return StopLoop(reason, detail="" if reason is StopReason.WALL_CLOCK else book.counted_words())


def origin_gate_tripped(health: DegradationHealth, mode: GateMode) -> StopReason | None:
    if mode == "strict" and health.grade in ("degraded", "critical"):
        return StopReason.ORIGIN_GATE
    return None


def panel_gate_tripped(
    holed_rows: Sequence[GradedCell], cut: StopLoop | None, mode: GateMode
) -> StopLoop | None:
    """A budget's cut stops in its own words; every other hole in its holed rows' category and error:
    ``BACKEND_HOLE`` where one is the backend's, the hole a re-measure may heal, else ``PANEL_HOLE``."""
    if mode == "off":
        return None
    if cut is not None:
        return cut
    facts = [c.facts for c in holed_rows]
    if not (said := sorted({": ".join(filter(None, (f.error_category, f.error))) for f in facts})):
        return None
    # The first three: every door serves it, and an L4 outage holes every cell.
    more = f"; {len(said) - 3} more" if len(said) > 3 else ""
    server = any(f.error_category is ErrorCategory.SERVER for f in facts)
    reason = StopReason.BACKEND_HOLE if server else StopReason.PANEL_HOLE
    return StopLoop(reason, detail="; ".join(said[:3]) + more)


#: The ceiling stop's one-sided anytime-valid miss rate on the pick's origin-panel level.
_CEILING_ALPHA = 0.025


def standing_tripped(standing: RunStanding, optimization: OptimizationConfig) -> StopReason | None:
    """The ONE reading of whether *standing*'s round is the last: the close's stop, the adapter's
    skip and the controller's act all read it. The ceiling stop reads the pick's own level on the
    origin panel at its one-sided anytime-valid lower bound (``_CEILING_ALPHA``), valid at
    whichever round it is looked at; no pair, no stop."""
    if standing.lives is not None and standing.lives.spent:
        return StopReason.LIVES_EXHAUSTED
    target, read = optimization.halt_at_fitness, standing.vs_origin
    if target is None or read.state is not ReadingState.READ:
        return None
    floor = anytime_level_lower(read.headline.rate_b * read.b.n, read.b.n, _CEILING_ALPHA)
    if floor is not None and floor >= target:
        return StopReason.TARGET_HIT
    return None
