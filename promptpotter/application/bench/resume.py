"""A resume asks the one validity question ``ab`` and an evaluator lens ask (`replay_verdict`): decisions are a pure
function of a round's recorded measurements, so replay costs no LLM call."""

import asyncio
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

from promptpotter.application.bench.fork import cut_run_fork
from promptpotter.application.mask.divergence import ReplayMismatch, find_divergences, replay_verdict
from promptpotter.application.mask.load import replayed_under
from promptpotter.application.mask.record import MaskCycle, MaskRecord, MaskRound
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import RESUMED_FROM_ROUND, StandingRounds
from promptpotter.domain.fork import ForkSpec, ForkTrigger
from promptpotter.domain.records.decision import DecisionRecord
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.round import Round
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.shared.errors import ResumeDivergenceError
from promptpotter.shared.identity import SYSTEM_PRINCIPAL

if TYPE_CHECKING:
    from promptpotter.application.bench.cycle import Cycle
    from promptpotter.application.optimizer_manifest import ManifestSelection
    from promptpotter.application.session import Session


def line_divergence(
    session: Session, rounds: Sequence[Round], decisions: Mapping[int, list[DecisionRecord]]
) -> ReplayMismatch | None:
    """The first of *rounds*, graded under the session's evaluator, that *replay_verdict* refuses."""
    cid = session.hop.cycle_id
    line = MaskCycle(
        cycle_id=cid,
        rounds=[
            MaskRound(cycle_id=cid, round=t.round, round_data=t, decisions=decisions.get(t.round, [])) for t in rounds
        ],
        replay=replayed_under(session.optimizer),
    )
    found: list[ReplayMismatch] = []
    record = MaskRecord(cycles=[line])
    walked = find_divergences(record, replay_verdict(record, found))
    if not walked.divergences:
        return None
    at = walked.divergences[0].round
    return next(m for m in found if m.round_num == at)


def _stale_generation(
    standing: StandingRounds, resumed_from_round: int, selected: ManifestSelection
) -> ReplayMismatch | None:
    """A walk banked by another optimizer or another prompt of its nodes is a divergence, which its
    replay would carry in unseen."""

    held = standing.proposals.get(resumed_from_round)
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
        campaign_store.read(hop, RESUMED_FROM_ROUND) if rewind is None else campaign_store.rewind_enters(hop, rewind)
    )
    evaluator = session.evaluator_setup.evaluator
    prior = closed_rounds(session.store, hop, evaluator, before_round=resumed_from_round, moment=None)
    cycle.replay_priors(prior)

    standing = campaign_store.standing_rounds(hop, moment=None)
    if rewind is not None:
        standing = standing.displaced(resumed_from_round, resumed_from_round)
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
    if rewind is not None:
        campaign_store.rewind_to_round(hop, rewind)
        campaign_store.act(hop, ArmAct.REWIND)
    if accept:
        campaign_store.act(hop, ArmAct.NO_DIVERGENCE_CHECK)

    return None if found is None else await _branch(cycle, prior, *found)


async def _branch(cycle: Cycle, prior: list[Round], div: ReplayMismatch, caused: bool) -> CycleHop:
    session = cycle.session
    fork = await asyncio.to_thread(
        cut_run_fork,
        session,
        div.round_num,
        ForkSpec(
            trigger=ForkTrigger.SCORING_DIVERGENCE, reason=f"resume_divergence:{div.kind}", issued_by=SYSTEM_PRINCIPAL
        ),
    )
    if not caused:
        # The operator's flag ran the line past a divergence it halts on.
        session.store.campaigns.act(session.hop, ArmAct.FORK_ON_DIVERGENCE)
    cycle.replay_priors([t for t in prior if t.round < div.round_num])
    return fork


def _divergence(
    cycle: Cycle, prior: list[Round], standing: StandingRounds, resumed_from_round: int
) -> tuple[ReplayMismatch, bool] | None:
    """The first divergence of the line, and whether this resume CAUSED it."""
    session = cycle.session
    div = line_divergence(session, prior, standing.decisions)
    if div is not None:
        return div, False
    # The round about to run has no round file, so the walk cannot visit it.
    stale = _stale_generation(standing, resumed_from_round, session.optimizer)
    return None if stale is None else (stale, True)
