"""A fork is a new CYCLE in the SAME campaign, flat under ``cycles/``, never nested under its parent."""

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from promptpotter.application.jobs.launcher.opening import land_job
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config, declared_config, drawn_partition
from promptpotter.application.session import run_stop_record
from promptpotter.domain.arms import arm_name
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CampaignConfig, ConfigPatch
from promptpotter.domain.change import forebears, taken_over
from promptpotter.domain.command_kinds import MINT_FRESH
from promptpotter.domain.command_payloads import OpenForkDraftPayload
from promptpotter.domain.cycle_config import CycleConfig, LaidSpan
from promptpotter.domain.cycle_paths import ArmKey, CycleDir, CycleHop, Subject, parent_address
from promptpotter.domain.cycle_state import StandingRounds
from promptpotter.domain.dashboard_rows import RunLimits
from promptpotter.domain.fork import ForkDirection, ForkRemainder, ForkSpec, ForkTrigger
from promptpotter.domain.opt_search_point import Variation
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import RunState, StopReason
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord, CutRead, CycleMintedRecord, CycleStart
from promptpotter.domain.records.money import StandingBudgetRecord
from promptpotter.domain.run_standing import closed_after_origin, line_reference
from promptpotter.domain.spend import Budget
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.cycle_log import append, declare_stop, mint_cycle
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, OperatorInputError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.session import Session


def fork_config(stores: Stores, parent: CampaignCycle, own: LaidSpan) -> CycleConfig:
    """What a fork of *parent* runs, laid before its cut as its mint will read back: the declaration under its parent's
    line and its *own* span, an operator's over what its cut read (`campaign_store.py::CampaignStore.cut_span`)."""
    return CycleConfig.laid(declared_config(stores, parent.campaign).config, [*cycle_config(stores, parent).spans, own])


def carried(stores: Stores, parent: CycleHop, *, lifts: int | None = None, copied: bool = False) -> Budget:
    """THE limits a cycle begun from *parent* keeps past what its line declares, axis by axis: money and tokens are the
    campaign's, given anew only to a *copied* one; rounds and clock are the cycle's own, as they stand on it. Where it
    asks afresh (an offshoot, a rebase), its rounds are what the cap has left past those it *lifts*."""
    campaigns, at = stores.campaigns, stores.campaigns.campaign_cycle(parent)
    stands = campaigns.read_standing_budget(parent).budget
    if copied:
        given = campaigns.given_ceiling(parent.campaign_id)
        return stands if given is None else stands.over(given.bound)
    cap = cycle_config(stores, at).config.optimization.budget.over(stands).rounds
    if lifts is None or (left := rounds_remainder(stores, parent, cap).rounds) is None:
        return stands
    return stands.over(Budget(rounds=max(lifts - 1, 0) + left))


def _sibling_id(root_cycle_id: str, parent: CycleHop, ask: ForkSpec) -> str:
    """Fixed length at any depth: the line is the `CycleMintedRecord` chain, never the id. The
    clock, at MICROSECOND resolution, is all that separates two forks of one parent."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return f"{root_cycle_id}_fork_{stable_hash([parent.cycle_id, ask.trigger, stamp], length=8)}"


def fork_edge(standing: StandingRounds, cut_round: int, named: RoundArm | None) -> RoundArm:
    """The parent CANDIDATE a fork branches from: *named* — a round's re-read named as the candidate it re-read — else
    the pick the parent's line stood on going into *cut_round*: its origin until an election crowned another."""
    if named is not None:
        arm = standing.at(named.round).arms.get(named.arm)
        if arm is None:
            raise OperatorInputError(f"round {named.round} of the parent holds no arm {named.arm}")
        if arm.state.invalid:
            raise OperatorInputError(
                f"{arm.state.label} of round {named.round} is a refused proposal, keyed by its "
                "position: it measured no individual to fork from"
            )
        if arm.state.role.is_proposal:
            return named
        if (position := arm.state.position) is None:
            raise OperatorInputError(
                f"round {named.round} re-read {named.arm}, which no round of the parent walked: "
                "name the candidate itself"
            )
        return RoundArm(round=position.round, arm=named.arm)
    # Off the announced arms: a line whose origin walk never closed still names its origin.
    walked = standing.at(0).arms.items()
    origin = next((key for key, arm in walked if arm.state.role is MeasurementRole.ORIGIN), None)
    if origin is None:
        raise ConflictError("the parent's line measured no origin to branch from", next_acts=(MINT_FRESH,))
    below = [close for r, close in sorted(standing.rounds.items()) if r < max(cut_round, 1)]
    return line_reference(below, origin=origin)


def taken_arm(standing: StandingRounds, parent: CycleHop, edge: RoundArm) -> list[Variation]:
    """The layer of a start that takes the prompts of *parent*'s arm *edge*."""
    arm = standing.at(edge.round).arms[edge.arm].state
    at = Subject.of((parent,))._replace(round=edge.round, candidate_id=edge.arm).address
    return taken_over(at, arm.label, forebears(arm.individual, standing.through(edge.round)))


def rebased_detail(stores: Stores, parent: CycleHop, fork: CycleHop) -> str:
    """The parent's REBASED stop's detail: the fork its line continues on and the arm it stands
    on, as its mint holds them."""
    minted = stores.campaigns.last(fork, CycleMintedRecord)
    assert minted is not None and minted.fork is not None and minted.from_candidate is not None, "a cut mints its fork"
    by, reason, at = minted.fork.layer or "system", minted.fork.reason, minted.from_candidate
    # The parent's own: a fork cut at run init holds no round yet.
    close = stores.campaigns.standing_rounds(parent, moment=None).rounds[at.round]
    stood = arm_name(at.arm, close.arms[at.arm], at.round).label
    return f"forked at round {minted.cut_round} onto {fork.cycle_id}, standing on {stood}, by {by}: {reason}"


def cut_fork(
    stores: Stores,
    parent: CycleHop,
    fork_from_round: int,
    ask: ForkSpec,
    *,
    named: RoundArm | None = None,
    own: LaidSpan,
    acts: Sequence[ArmActRecord] = (),
) -> CycleHop:
    """``fork_from_round`` is how many parent rounds the cut lifts, recorded as its ``cut_round``; *ask* and the *acts*
    of the person who asked it are filed as given. Answers the fork minted and untaken: `opening.py::supersede_parent` takes it."""
    campaign_store = stores.campaigns
    direction = ask.direction
    # Only a superseding cut continues the parent's line, so only it lifts the parent's rounds.
    if direction is not ForkDirection.SUPERSEDE and fork_from_round != 0:
        raise ValueError(
            f"cut_fork({ask.trigger.value}) branches from the origin and lifts no parent "
            f"round, so fork_from_round must be 0; got {fork_from_round}"
        )
    drawn_partition(campaign_store, parent)
    standing = campaign_store.standing_rounds(parent, moment=None)
    # A rewind in place refuses past its last close (`rewind_enters`); so does the cut.
    if (
        direction is ForkDirection.SUPERSEDE
        and fork_from_round > (-1 if standing.last_closed is None else standing.last_closed) + 1
    ):
        raise OperatorInputError(
            f"round {fork_from_round}: the parent's completed rounds are "
            f"{'none' if standing.last_closed is None else f'0..{standing.last_closed}'}"
        )
    edge = fork_edge(standing, fork_from_round, named)
    campaign = campaign_store.campaign(parent.campaign_id)
    child = parent.model_copy(update={"cycle_id": _sibling_id(campaign.root_cycle_id, parent, ask)})
    # Laid before anything is written: a refusal here leaves no minted child.
    fork_config(stores, CampaignCycle(campaign, parent.cycle_id), own)
    parent_dir = campaign_store.cycle_dir(parent)
    new_dir = campaign_store.cycle_dir(child)
    if new_dir.exists():
        raise FileExistsError(f"forked cycle dir already exists: {new_dir}")
    # The fork's first record, one fact. It adopts its parent's lines as they stand; a parent still running appends past them.
    mint_cycle(
        stores,
        child,
        CycleMintedRecord(
            parent=parent_address(new_dir, parent_dir),
            forked_at_offset=CycleEventLog.open(CycleDir(parent_dir)).next_offset,
            cut_round=fork_from_round,
            from_candidate=edge,
            fork=ask,
            start=own.start,
            cut=own.cut,
            blocks=own.blocks,
            acts=tuple(acts),
        ),
    )
    return child


def cut_run_fork(
    session: Session,
    fork_from_round: int,
    ask: ForkSpec,
    *,
    named: RoundArm | None = None,
    rebased: ConfigPatch | None = None,
    acts: Sequence[ArmActRecord] = (),
) -> CycleHop:
    """THE in-run cut, a rebase's and a divergence's, under the run's admission gate with its job landed on the child
    and the parent's REBASED stop filed: no sweep or launch reads the parent unheld and unended. Its purse is its run's, so no money moves. A rebase's start is what it *rebased*, under the rounds the line has left;
    it names no `origin_prompts`, since it replays its origin from the parent's round."""
    held = session.run_grant()
    stores, parent = session.store, session.hop
    job_registry = JobRegistry.attach(stores.jobs_dir)
    with job_registry.admission_gate():
        job = job_registry.get(held.job_id)
        if job is None:
            raise RuntimeError(f"a run forks only on its own job, and {held.job_id} is gone")
        keeps = carried(stores, parent, lifts=None if rebased is None else fork_from_round)
        start = CycleStart(config=rebased or ConfigPatch())
        own = LaidSpan(start=start, cut=CutRead(candidate=None, budget=keeps))
        fork = cut_fork(stores, parent, fork_from_round, ask, named=named, own=own, acts=acts)
        claim = stores.campaigns.claim(parent, job.job_id)
        if claim is None:
            raise RuntimeError(f"job {job.job_id} runs on {parent} with no claim of it filed")
        # The run goes on under its overshoot rule and what its step has left, past the rounds the fork lifts.
        standing = stores.campaigns.read_standing_budget(parent)
        overshoot, step = standing.overshoot, standing.pause_at_round
        if step is not None:
            closed = stores.campaigns.standing_rounds(parent, moment=None).last_closed or 0
            step += max(fork_from_round - 1, 0) - closed
        if overshoot or step is not None:
            append(stores, fork, StandingBudgetRecord(overshoot=overshoot, pause_at_round=step))
        land_job(stores, job_registry, job.job_id, fork, claim.bound)
        end = RunEnd(StopReason.REBASED, detail=rebased_detail(stores, parent, fork))
        declare_stop(stores, parent, run_stop_record(session, end, job_id=job.job_id))
    return fork


def cut_operator_fork(stores: Stores, payload: OpenForkDraftPayload, own: LaidSpan, command_id: str) -> CycleHop:
    """The operator's cut, on its *own* span as `fork_draft.py::fork_lay` laid it, asked by *command_id*."""
    hop = payload.hop
    keep, at = payload.keep_rounds, payload.round
    cut = at if keep else 0
    ask = ForkSpec(
        trigger=ForkTrigger.OPERATOR_REWIND if keep else ForkTrigger.OPERATOR_STEERED,
        reason=payload.reason
        or (
            f"operator-applied from round {at} of {hop.cycle_id}"
            if keep
            else f"operator-steered fork from {hop.cycle_id}"
        ),
    )
    act = ArmActRecord(act=ArmAct.REWIND if keep else ArmAct.FORK, round=cut, command_id=command_id)
    return cut_fork(stores, hop, cut, ask, named=named_candidate(payload), own=own, acts=[act])


def named_candidate(payload: OpenForkDraftPayload) -> RoundArm | None:
    if not payload.candidate_id:
        return None
    return RoundArm(round=payload.round, arm=ArmKey(payload.candidate_id))


def binding_run_limits(
    stores: Stores, at: CampaignCycle, config: CampaignConfig | None, run: RunState
) -> RunLimits | None:
    """``None`` on a cycle that has declared no wiring yet."""
    limits = stores.campaigns.run_limits(at)
    return None if limits is None else next_launch_limits(stores, at, config, run, limits)


def next_launch_limits(
    stores: Stores, at: CampaignCycle, config: CampaignConfig | None, run: RunState, limits: RunLimits
) -> RunLimits:
    """A next launch keeps the run's optimizer limits under the budget it would be admitted at."""
    if config is not None and not run.producer.appending:
        return limits.model_copy(update={"budget": config.optimization.budget.over(stores.campaigns.armed_budget(at))})
    return limits


def rounds_remainder(stores: Stores, hop: CycleHop, cap: int | None) -> ForkRemainder:
    closed = closed_after_origin(list(stores.campaigns.standing_rounds(hop, moment=None).rounds))
    return ForkRemainder.of(rounds_closed=closed, rounds=cap)
