"""The loop of rounds, from the round the launch resumes at until a stop (`run_round_loop`). Round 0
is check-in's round (`origin.py::checkin_plan`): a tripped gate halts it unclosed, and fixing the
backend then resuming re-enters it as a holed round is re-entered, with no re-mint."""

from __future__ import annotations

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.origin import origin_gate
from promptpotter.application.run_stop import RUN_ENDS, budget_stop, run_end
from promptpotter.application.runner.round import execute_round, post_round, round_context, run_init
from promptpotter.application.session import Session
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.phases import PauseCause, StopReason
from promptpotter.domain.records.rounds import RoundEnteredRecord
from promptpotter.domain.stop import RunEnd, StopLoop
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.run_scope import scoped

# Counted in ARMS, not rounds: a one-child optimizer gets as many proposals as a five-arm one.
HARD_CAP_ARMS: int = 500


def round_bounds(session: Session, config: CampaignConfig) -> tuple[CampaignConfig, int | None]:
    """The config under the standing budget, and the round a stepped launch pauses at."""
    standing = session.store.campaigns.read_standing_budget(session.hop)
    budget = config.optimization.budget.over(standing.budget)
    if budget != config.optimization.budget:
        config = config.model_copy(
            update={"optimization": config.optimization.model_copy(update={"budget": budget})}
        )
    return config, standing.pause_at_round


async def enter_round(cycle: Cycle, round_num: int) -> StopLoop | None:
    """One round entered, walked and closed: the cut or the ceiling its boundary stops on."""
    with scoped(round=round_num):
        append_record(RoundEnteredRecord(round=round_num))
        walked = await execute_round(cycle, round_num)
        await post_round(cycle, walked, cycle.session)
        # A hold refusal cuts a round while the ceiling still reads clear, so the cut speaks first.
        return walked.cut or budget_stop(require_spend_book("a round boundary"))


async def run_round_loop(
    cycle: Cycle,
    config: CampaignConfig,
    session: Session,
) -> RunEnd:
    """The members initialize, then rounds run on: round 0, a closed one's replay past it."""
    round_num = session.state.resumed_from_round
    # Round 0 counts toward no cap and no step pause.
    clean_rounds = round_num - 1
    try:
        run_init(cycle, round_num)
        # A launch replaying round 0's close re-asks its gate, whose approval opens the bench.
        if cycle.closed_rounds:
            await origin_gate(round_context(cycle, 0), cycle.rounds[0], None)
        while True:
            # SET on the config every reader holds, not merely compared: a moved cap reads one way.
            bounded, pause_at = round_bounds(session, config)
            if bounded is not config:
                config = cycle.config = bounded
            cap = config.optimization.budget.rounds
            if cap is not None and clean_rounds >= cap:
                return RunEnd(StopReason.ROUNDS_BUDGET)
            # Off the rounds on record, so a resume counts the arms its priors raced.
            if sum(len(rr.proposed) for rr in cycle.rounds) >= HARD_CAP_ARMS:
                return RunEnd(StopReason.HARD_CAP)
            if session.span.control.pause_requested():
                return RunEnd(StopReason.PAUSED)

            if pause_at is not None and clean_rounds >= pause_at:
                return RunEnd(StopReason.PAUSED, cause=PauseCause.STEP)

            tripped = await enter_round(cycle, round_num)
            clean_rounds += 1
            if tripped is not None:
                return run_end(tripped)
            round_num += 1

    except RUN_ENDS as exc:
        # Before the finalize reads a selection or banks a decision: the stop may sit inside a round.
        cycle.unwind_unclosed()
        return run_end(exc)
