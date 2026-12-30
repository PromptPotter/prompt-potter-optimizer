"""A fork is a new CYCLE in the SAME campaign, flat under ``cycles/``, never nested under its parent."""

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from promptpotter.application.jobs.launcher.opening import land_job
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import drawn_partition, fork_edge, run_start
from promptpotter.application.session import run_stop_record
from promptpotter.domain.arms import arm_name
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CampaignConfig, ConfigPatch
from promptpotter.domain.command_payloads import OpenForkDraftPayload
from promptpotter.domain.cycle_config import LaidSpan
from promptpotter.domain.cycle_paths import ArmKey, CycleDir, CycleHop, parent_address
from promptpotter.domain.dashboard_rows import RunLimits
from promptpotter.domain.fork import ForkDirection, ForkSpec, ForkTrigger
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import RunState, StopReason
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord, CycleMintedRecord, CycleStart
from promptpotter.domain.records.money import StandingBudgetRecord
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.cycle_log import append, declare_stop, mint_cycle
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.hashing import stable_hash

if TYPE_CHECKING:
    from promptpotter.application.session import Session


def _sibling_id(root_cycle_id: str, parent: CycleHop, ask: ForkSpec) -> str:
    """Fixed length at any depth: the line is the `CycleMintedRecord` chain, never the id. The
    clock, at MICROSECOND resolution, is all that separates two forks of one parent."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return f"{root_cycle_id}_fork_{stable_hash([parent.cycle_id, ask.trigger, stamp], length=8)}"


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
        at, lifts = CampaignCycle(session.campaign, parent.cycle_id), None if rebased is None else fork_from_round
        begun = run_start(stores, at, lifts=lifts).laying(CycleStart(config=rebased or ConfigPatch()))
        fork = cut_fork(stores, parent, fork_from_round, ask, named=named, own=begun.own, acts=acts)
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
