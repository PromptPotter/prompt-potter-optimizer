"""A resume asks the one validity question ``ab`` asks (`replay_verdict`): decisions are a pure
function of a round's recorded measurements, so replay costs no LLM call."""

import asyncio
from collections.abc import Iterator, Mapping, Sequence
from typing import TYPE_CHECKING, Any

from promptpotter.application.bench.fork import cut_run_fork
from promptpotter.application.mask.divergence import Verdict, VerdictOutcome, find_divergences
from promptpotter.application.mask.record import MaskCycle, MaskRecord, MaskRound
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import RESUMED_FROM_ROUND, StandingRounds
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fork import ForkSpec, ForkTrigger
from promptpotter.domain.records.decision import DecisionRecord, ReplayContext, Replayed
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.round import Round, RoundRows
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import ResumeDivergenceError
from promptpotter.shared.identity import SYSTEM_PRINCIPAL

if TYPE_CHECKING:
    from promptpotter.application.bench.cycle import Cycle
    from promptpotter.application.optimizer_manifest import ManifestSelection
    from promptpotter.application.session import Session


class ReplayMismatch(FrozenModel):
    """Evidence, not a departure point: where a branch stops carrying over is a *divergence*."""

    round_num: int
    kind: str
    recorded_outcome: Any
    current_outcome: Any
    inputs: dict[str, Any]
    # `Replayed.stands_on` of `current_outcome`: the one-step counterfactual's arm.
    stands_on: str | None


def _iter_mismatches(ctx: ReplayContext) -> Iterator[ReplayMismatch]:
    for rec in ctx.decisions:
        if not isinstance(rec.inputs, Replayed):
            continue
        current = rec.inputs.replay(ctx)
        if current != rec.outcome:
            yield ReplayMismatch(
                round_num=ctx.round_data.round,
                kind=rec.kind,
                recorded_outcome=rec.outcome,
                current_outcome=current,
                inputs=rec.inputs.model_dump(mode="json"),
                stands_on=rec.inputs.stands_on(current),
            )


def replay_all_mismatches(
    round_data: Round, decisions: list[DecisionRecord], line: Sequence[Round], made_initial: frozenset[str]
) -> list[ReplayMismatch]:
    return list(_iter_mismatches(ReplayContext(round_data, decisions, tuple(line), made_initial)))


def _regraded(rd: Round, evaluator: Evaluator) -> Round:
    """Every row set: a replayer reads an individual across them, and a sheet holds one evaluator."""

    def under[K: str](sheets: dict[K, CellSheet]) -> dict[K, CellSheet]:
        return {
            key: evaluator.sheet((cell.facts for cell in sheet), sheet.unanswered()) for key, sheet in sheets.items()
        }

    rows = rd.held_rows
    regraded = RoundRows(cells=under(rows.cells))
    return rd.model_copy(update={"sheets": regraded})


def _identity(rd: Round, current: Mapping[str, str]) -> list[ReplayMismatch]:
    """Asked PER ROUND so an edit to the optimizer forks from where it bites."""
    recorded = rd.closed_state.prompt_hashes
    moved = sorted(n for n, h in recorded.items() if current.get(n) != h)
    if not moved:
        return []
    return [
        ReplayMismatch(
            round_num=rd.round,
            kind=f"optimizer_identity:{','.join(moved)}",
            recorded_outcome={n: recorded[n] for n in moved},
            current_outcome={n: current.get(n) for n in moved},
            inputs={"nodes": moved},
            stands_on=None,
        )
    ]


def replay_verdict(
    session: Session, optimizer: ManifestSelection, sink: list[ReplayMismatch], lines: Mapping[str, Sequence[Round]]
) -> Verdict:
    """THE validity check, a resume's and ``ab``'s alike: a round stands while the optimizer that produced it is the one
    loaded and every decision it recorded re-derives off its rows, each re-graded under the current evaluator, beside
    its cycle's whole line (*lines*, by cycle id), regraded alike."""
    evaluator = session.evaluator_setup.evaluator
    current, made_initial = optimizer.prompt_hashes(), optimizer.initial_sources
    regraded = {cid: [_regraded(rd, evaluator) for rd in rounds] for cid, rounds in lines.items()}

    def verdict(rnd: MaskRound) -> VerdictOutcome:
        if rnd.round_data is None:
            return VerdictOutcome(diverged=False)
        line = regraded.get(rnd.cycle_id, [])
        rd = next((held for held in line if held.round == rnd.round), None) or _regraded(rnd.round_data, evaluator)
        found = [*_identity(rd, current), *replay_all_mismatches(rd, rnd.decisions, line, made_initial)]
        if not found:
            return VerdictOutcome(diverged=False)
        sink.extend(found)
        alternative = next((m.stands_on for m in found if m.stands_on is not None and m.stands_on in rd.proposed), None)
        return VerdictOutcome(diverged=True, alternative_candidate_id=alternative)

    return verdict


def line_divergence(
    session: Session,
    optimizer: ManifestSelection,
    rounds: Sequence[Round],
    decisions: Mapping[int, list[DecisionRecord]],
) -> ReplayMismatch | None:
    """The first round of one line *replay_verdict* refuses, walked as ``ab`` walks a campaign."""
    cid = session.hop.cycle_id
    line = MaskCycle(
        cycle_id=cid,
        rounds=[
            MaskRound(cycle_id=cid, round=t.round, round_data=t, decisions=decisions.get(t.round, [])) for t in rounds
        ],
    )
    found: list[ReplayMismatch] = []
    walked = find_divergences(MaskRecord(cycles=[line]), replay_verdict(session, optimizer, found, {cid: rounds}))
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
    div = line_divergence(session, session.optimizer, prior, standing.decisions)
    if div is not None:
        return div, False
    # The round about to run has no round file, so the walk cannot visit it.
    stale = _stale_generation(standing, resumed_from_round, session.optimizer)
    return None if stale is None else (stale, True)
