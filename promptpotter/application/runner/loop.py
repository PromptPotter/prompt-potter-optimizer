"""The loop of rounds, from the round the launch resumes at until a stop (`run_round_loop`). Round 0
is check-in's round (`origin.py::checkin_plan`): a tripped gate halts it unclosed, and fixing the
backend then resuming re-enters it as a holed round is re-entered, with no re-mint."""

from __future__ import annotations

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.origin import origin_gate
from promptpotter.application.run_stop import RUN_ENDS, budget_stop, kept_end, run_end
from promptpotter.application.runner.round import execute_round, post_round, round_context, run_init
from promptpotter.application.session import Session
from promptpotter.domain.cycle_state import RESUMED_FROM_ROUND
from promptpotter.domain.phases import PauseCause, StopReason
from promptpotter.domain.records.rounds import RoundEnteredRecord
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.run_scope import scoped

# Counted in ARMS, not rounds: a one-child optimizer gets as many proposals as a five-arm one.
HARD_CAP_ARMS: int = 500


def round_bounds(session: Session) -> int | None:
    """The standing budget laid on the run's span, and the round a stepped launch pauses at."""
    standing = session.store.campaigns.read_standing_budget(session.hop)
    session.span.lay_budget(standing.budget)
    return standing.pause_at_round


async def enter_round(cycle: Cycle, round_num: int) -> RunEnd | None:
    """One round entered, walked and closed: its cut, ceiling or raise read in its own scope."""
    with scoped(round=round_num):
        try:
            append_record(RoundEnteredRecord(round=round_num))
            walked = await execute_round(cycle, round_num)
            await post_round(cycle, walked)
            # A hold refusal cuts a round while the ceiling still reads clear: the cut speaks first.
            tripped = walked.cut or budget_stop(require_spend_book("a round boundary"))
        except RUN_ENDS as exc:
            cycle.unwind_unclosed()
            return run_end(exc)
        return None if tripped is None else run_end(tripped)


async def run_round_loop(cycle: Cycle) -> RunEnd:
    """The members initialize, then rounds run on: round 0, a closed one's replay past it; a
    concluding stop reads what the closed rounds kept."""
    end = await _rounds(cycle)
    return kept_end(cycle.closed_rounds, end)


async def _rounds(cycle: Cycle) -> RunEnd:
    round_num = cycle.session.store.campaigns.read(cycle.session.hop, RESUMED_FROM_ROUND)
    # Round 0 counts toward no cap and no step pause.
    clean_rounds = round_num - 1
    try:
        run_init(cycle, round_num)
        # A launch replaying round 0's close re-asks its gate, whose approval opens the bench.
        if cycle.closed_rounds:
            await origin_gate(round_context(cycle, 0), cycle.rounds[0], None)
        while True:
            pause_at = round_bounds(cycle.session)
            cap = cycle.session.span.run_budget().rounds
            if cap is not None and clean_rounds >= cap:
                return RunEnd(StopReason.ROUNDS_BUDGET)
            # Off the rounds on record, so a resume counts the arms its priors raced.
            if sum(len(rr.proposed) for rr in cycle.rounds) >= HARD_CAP_ARMS:
                return RunEnd(StopReason.HARD_CAP)
            if cycle.session.span.control.pause_requested():
                return RunEnd(StopReason.PAUSED)

            if pause_at is not None and clean_rounds >= pause_at:
                return RunEnd(StopReason.PAUSED, cause=PauseCause.STEP)

            ended = await enter_round(cycle, round_num)
            clean_rounds += 1
            if ended is not None:
                return ended
            round_num += 1

    except RUN_ENDS as exc:
        # Before the finalize reads a selection or banks a decision: the stop may sit inside a round.
        cycle.unwind_unclosed()
        return run_end(exc)
