"""How a run ends: `run_end`, the ONE reading of the end a raise stops a run on, and the gates that
trip one. The words themselves are the domain's (`domain/phases.py::StopReason`)."""

import asyncio
import traceback
from collections.abc import Sequence
from dataclasses import replace
from typing import TYPE_CHECKING

from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.domain.account_words import refusal_words
from promptpotter.domain.paired_reading import ReadPair
from promptpotter.domain.phases import (
    ERROR_CATEGORY_INFO,
    REFUSAL_STOPS,
    STOP_REASON_INFO,
    PauseCause,
    StopCategory,
    StopOutcome,
    StopReason,
)
from promptpotter.domain.records.run_phase import ErrorRecord
from promptpotter.domain.results_health import health_reading
from promptpotter.domain.run_standing import declared_selection, pick_line
from promptpotter.domain.stop import RunEnd, StopLoop
from promptpotter.domain.units import numbered
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.shared.errors import (
    OptimizerTimeoutError,
    PayloadInvalidError,
    PotterError,
    PromptCompositionError,
    ResumeDivergenceError,
    SendRefusedError,
)
from promptpotter.shared.statistics import anytime_level_lower

if TYPE_CHECKING:
    from promptpotter.domain.campaign_config import CampaignConfig, GateMode
    from promptpotter.domain.round import Round
    from promptpotter.domain.scoring import CellSheet


RUN_STOPS = (StopLoop, SendRefusedError)
# `SystemExit` and `GeneratorExit` still pass.
RUN_ENDS = (Exception, KeyboardInterrupt, asyncio.CancelledError)


def _reason(exc: BaseException) -> StopReason:
    match exc:
        case StopLoop():
            return exc.reason
        case SendRefusedError() if (stop := ERROR_CATEGORY_INFO[exc.category].refuses) is not None:
            return stop
        # A KeyboardInterrupt is the PAUSE FLAG's stop; an outer sample deadline cancels the same way.
        case KeyboardInterrupt() | asyncio.CancelledError():
            return StopReason.PAUSED
        case PromptCompositionError():
            return StopReason.RENDER_ERROR
        case ResumeDivergenceError():
            return StopReason.DIVERGED
        case PayloadInvalidError():
            return REFUSAL_STOPS[exc.author]
        case OptimizerTimeoutError():
            return StopReason.OPTIMIZER_TIMEOUT
        case _:
            return StopReason.CRASHED


def run_end(exc: BaseException) -> RunEnd:
    """THE reading of the end *exc* raises: its stop, its own words (a `StopLoop`'s, a refused
    send's sentence, a failure's message), its error record where it failed, the cancel
    still owed, and the refusal it stopped on (a stop's own raise, `RUN_STOPS`, is none). The cap a ceiling stop
    names is its record's (`session.py::run_stop_record`)."""
    info = STOP_REASON_INFO[reason := _reason(exc)]
    error = None
    if info.outcome is StopOutcome.FAILED:
        error = ErrorRecord.raised(
            exc,
            kind=type(exc).__name__,
            stop_reason=reason,
            traceback="".join(traceback.format_exception(exc)) if info.has_traceback else None,
            round=current_round(),
        )
    detail = exc.detail if isinstance(exc, StopLoop) else error.message if error else ""
    if isinstance(exc, SendRefusedError):
        detail = refusal_words(exc)
    cancelled = isinstance(exc, asyncio.CancelledError)
    return RunEnd(
        reason,
        detail=detail,
        error=error,
        fork=exc.fork if isinstance(exc, StopLoop) else None,
        cause=PauseCause.CANCELLED if cancelled else PauseCause.INTERRUPT,
        owed=exc if cancelled else None,
        refused=exc if isinstance(exc, PotterError) and not isinstance(exc, RUN_STOPS) else None,
    )


def kept_end(rounds: Sequence[Round], end: RunEnd) -> RunEnd:
    """*end* with what its closed *rounds* say to try next; one that concludes a search whose rounds past
    the origin each ended on their parent is `NOTHING_KEPT`, counting what they measured."""
    info = STOP_REASON_INFO[end.reason]
    past = [rr for rr in rounds if rr.round > 0]
    concluded = info.outcome is StopOutcome.SUCCESS and info.grades_selection
    limited = any(act.field.startswith("budget.") for act in info.next_acts)
    if not past or not (concluded or limited):
        return end
    kept = len(pick_line(rounds)) > 1
    end = replace(end, next_step=end.next_step or _next_step(rounds[0], past, limited=limited, kept=kept))
    if kept or not concluded:
        return end
    tested = sum(rr.candidates_scored for rr in past)
    said = f"{tested} candidate(s) tested over {len(past)} closed round(s) past the origin, none elected"
    return replace(end, reason=StopReason.NOTHING_KEPT, detail=f"{said} ({end.detail or info.label.lower()})")


def _next_step(origin: Round, past: Sequence[Round], *, limited: bool, kept: bool) -> str:
    """Why the search got no further and what helps, the loudest first; empty where its rounds prove nothing."""
    start, last = origin.start, past[-1]
    if last.health.cause == "unscoreable" and (unread := health_reading(last.round, last.health)) is not None:
        return unread.advice
    if limited and last.improved:
        return f"Round {last.round} still found a better prompt: raise the limit to go on."
    if start is not None and start.hits >= max(9 * start.misses, 1):
        return f"The start got {numbered(start.hits, 'question')} right and {start.misses} wrong: start a campaign on harder ones."
    if kept:
        return ""
    pairs = (rr.vs_reference(key) for rr in past for key in rr.proposed)
    lifts = [pair.headline for pair in pairs if isinstance(pair, ReadPair)]
    best = max(lifts, key=lambda lift: lift.estimate.value, default=None)
    if best is not None and best.estimate.value > 0 and not best.separated:
        gained = f"The best new prompt gained {best.estimate.point} on {numbered(best.estimate.n, 'question')}"
        return f"{gained}, no more than luck can give. Start a campaign that asks more questions."
    if best is not None and best.estimate.value < 0:
        said = "Every new prompt that could be compared did worse than the one it was made to beat. On a new campaign,"
        return f"{said} say more in the task about what makes an answer right, or try another optimizer or model."
    return ""


def is_budget_stop(reason: StopReason) -> bool:
    return STOP_REASON_INFO[reason].category is StopCategory.BUDGET


def budget_cut(exc: BaseException) -> StopLoop | None:
    """A budget stop as it travels on: a walk's own, or a refused send's, in its sentence."""
    if not isinstance(exc, RUN_STOPS) or not is_budget_stop(reason := _reason(exc)):
        return None
    return exc if isinstance(exc, StopLoop) else StopLoop(reason, detail=refusal_words(exc))


def clock_stop(book: SpendBook) -> StopLoop | None:
    left = book.clock_left()
    return None if left is None or left > 0.0 else StopLoop(StopReason.WALL_CLOCK)


def budget_stop(book: SpendBook) -> StopLoop | None:
    """Read with none of its reader's calls out; a SEND is the book's. Its words are its close's."""
    refused = book.exhausted()
    if refused is None or (reason := ERROR_CATEGORY_INFO[refused].refuses) is None:
        return clock_stop(book)
    return StopLoop(reason)


def panel_gate_tripped(holed: Sequence[CellSheet], cut: StopLoop | None, mode: GateMode) -> StopLoop | None:
    """A budget's cut stops in its own words; every other hole in its *holed* rows' words (`CellSheet.fault`),
    an errored one's category before them: that category's own stop (``ErrorCategoryInfo.holes``), else ``PANEL_HOLE``."""
    if mode == "off":
        return None
    if cut is not None:
        return cut
    facts = [c.facts for sheet in holed for c in sheet]
    if not (said := sorted({": ".join(filter(None, (c.facts.error_category, s.fault(c)))) for s in holed for c in s})):
        return None
    # The first three: every door serves it, and an L4 outage holes every cell.
    more = f"; {len(said) - 3} more" if len(said) > 3 else ""
    holes = (ERROR_CATEGORY_INFO[f.error_category].holes for f in facts if f.error_category)
    reason = next((stop for stop in holes if stop is not None), StopReason.PANEL_HOLE)
    return StopLoop(reason, detail="; ".join(said[:3]) + more)


#: The ceiling stop's one-sided anytime-valid miss rate on the adopted pick's re-read level.
_CEILING_ALPHA = 0.025


def ceiling_floor(rounds: Sequence[Round], config: CampaignConfig) -> tuple[float | None, int]:
    """The adopted pick's level at its one-sided anytime-valid lower bound (``_CEILING_ALPHA``), pooled over
    its own cells on the rounds that re-read it after its crowning: draws the line had not read, so no
    selection rode them; read as the pick is, on the goal's lead. ``None`` before a re-read; beside it, the cells."""
    pick, lead = declared_selection(rounds), config.goal.lead(config.graded_parts.fitness)
    selected = pick.election.selected
    assert selected is not None
    read = compile_expression(lead, source="goal's lead").cells
    reread = [v for rr in rounds if rr.round > pick.round for v in read(rr.rows(selected)).values()]
    return anytime_level_lower(sum(reread), len(reread), _CEILING_ALPHA), len(reread)


def standing_tripped(rounds: Sequence[Round], config: CampaignConfig) -> StopReason | None:
    """Whether the last of *rounds* is the last, by the `ceiling_floor`, valid at whichever round it is looked at; no
    re-read, no stop, and none at a goal of 1, which no lower bound reaches."""
    floor, _ = ceiling_floor(rounds, config)
    return StopReason.TARGET_HIT if floor is not None and floor >= config.goal.right else None
