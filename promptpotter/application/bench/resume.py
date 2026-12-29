"""A resume asks the one validity question ``ab`` and an evaluator lens ask (`replay_mismatches`): decisions are a pure
function of a round's recorded measurements, so replay costs no LLM call."""

import asyncio
from collections.abc import Sequence
from typing import TYPE_CHECKING

from promptpotter.application.bench.fork import cut_run_fork
from promptpotter.application.mask.divergence import ReplayMismatch, replay_mismatches
from promptpotter.application.mask.record import MaskCycle
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CycleState, StandingRounds
from promptpotter.domain.fork import ForkSpec, ForkTrigger
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord
from promptpotter.domain.records.rounds import RoundEnteredRecord
from promptpotter.domain.round import Round
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.infrastructure.store.cycle_log import append
from promptpotter.shared.errors import ResumeDivergenceError

if TYPE_CHECKING:
    from promptpotter.application.bench.cycle import Cycle
    from promptpotter.application.optimizer_manifest import ManifestSelection
    from promptpotter.application.session import Session


def line_divergence(session: Session, rounds: Sequence[Round], standing: StandingRounds) -> ReplayMismatch | None:
    """The first of *rounds*, graded under the session's evaluator, that *replay_mismatches* refuses."""
    ascending = sorted(rounds, key=lambda rd: rd.round)
    line = MaskCycle(cycle_id=session.hop.cycle_id, rounds=ascending, standing=standing, optimizer=session.optimizer)
    return next((m for rd in line.rounds for m in replay_mismatches(line, rd)), None)


def _stale_generation(
    standing: StandingRounds, resumed_from_round: int, selected: ManifestSelection
) -> ReplayMismatch | None:
    """A walk banked by another optimizer or another prompt of its nodes is a divergence, which its
    replay would carry in unseen."""

    held = standing.at(resumed_from_round).proposed
    if held is None:
        return None
    recorded = (held.walked.manifest, held.walked.prompt_hashes)
    current = (selected.name, selected.prompt_hashes())
    if recorded == current:
        return None
    return ReplayMismatch(
        round_num=resumed_from_round,
        kind="stale_generation",
        recorded_outcome=list(recorded),
        current_outcome=list(current),
        inputs={"generated_from_round": resumed_from_round - 1},
        stands_on=None,
    )


async def resume_with_divergence_check(cycle: Cycle, mode: RunMode) -> CycleHop | None:
    """The cycle opens on the standing the last close of the line it continues stated, a fork's
    included; a fork is answered minted and untaken (`initialization/open_cycle.py::onto_fork` takes it)."""
    session = cycle.session
    campaign_store, hop = session.store.campaigns, session.hop
    # Decided on the round this run enters, before its rewind is written: a halt displaces nothing.
    rewind, accept = mode.from_round, mode.on_divergence == OnDivergence.ACCEPT
    resumed_from_round = (
        campaign_store.state(hop, CycleState.resumed_from_round)
        if rewind is None
        else campaign_store.rewind_enters(hop, rewind)
    )
    evaluator = session.evaluator
    prior = closed_rounds(session.store, hop, evaluator, before_round=resumed_from_round)
    cycle.replay_priors(prior)

    standing = campaign_store.standing_rounds(hop, moment=None)
    if rewind is not None:
        standing = standing.reopened(resumed_from_round, rewound=True)
    found = None if accept else _divergence(cycle, prior, standing, resumed_from_round)
    if found is not None and not found[1] and mode.on_divergence == OnDivergence.HALT:
        div = found[0]
        raise ResumeDivergenceError(
            round_num=div.round_num,
            kind=div.kind,
            recorded_outcome=div.recorded_outcome,
            current_outcome=div.current_outcome,
            diagnostics={"evaluator_id": evaluator.id},
        )
    done = [] if rewind is None else [(ArmAct.REWIND, resumed_from_round)]
    if rewind is not None:
        append(session.store, hop, RoundEnteredRecord(round=resumed_from_round, rewound=True))
    if accept:
        done.append((ArmAct.NO_DIVERGENCE_CHECK, resumed_from_round))
    if found is not None and not found[1]:
        # The operator's flag ran the line past a divergence it halts on.
        done.append((ArmAct.FORK_ON_DIVERGENCE, found[0].round_num))
    holder = campaign_store.holder(hop)
    command = None if holder is None else holder.job.command
    pressed = None if command is None else command.command_id
    acts = [ArmActRecord(act=act, round=at, command_id=pressed) for act, at in done]
    if found is not None:
        return await _branch(cycle, prior, found[0], acts)
    if acts:
        append(session.store, hop, *acts)
    return None


async def _branch(cycle: Cycle, prior: list[Round], div: ReplayMismatch, acts: list[ArmActRecord]) -> CycleHop:
    fork = await asyncio.to_thread(
        cut_run_fork,
        cycle.session,
        div.round_num,
        ForkSpec(trigger=ForkTrigger.SCORING_DIVERGENCE, reason=f"resume_divergence:{div.kind}"),
        acts=acts,
    )
    cycle.replay_priors([t for t in prior if t.round < div.round_num])
    return fork


def _divergence(
    cycle: Cycle, prior: list[Round], standing: StandingRounds, resumed_from_round: int
) -> tuple[ReplayMismatch, bool] | None:
    """The first divergence of the line, and whether this resume CAUSED it."""
    session = cycle.session
    div = line_divergence(session, prior, standing)
    if div is not None:
        return div, False
    # The round about to run has no round file, so the walk cannot visit it.
    stale = _stale_generation(standing, resumed_from_round, session.optimizer)
    return None if stale is None else (stale, True)
