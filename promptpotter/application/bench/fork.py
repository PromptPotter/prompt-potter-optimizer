"""A fork is a new CYCLE in the SAME campaign, flat under ``cycles/``, never nested under its parent."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from promptpotter.application.jobs.launcher.admission import next_launch_budget
from promptpotter.application.jobs.launcher.opening import land_job
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config, declared_config, drawn_partition, permitted_models
from promptpotter.application.session import run_stop_record
from promptpotter.domain.arms import arm_name
from promptpotter.domain.campaign import CampaignCycle, ceiling_meter
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig, ConfigPatch
from promptpotter.domain.command_kinds import MINT_FRESH
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_config import CycleConfig, LaidSpan
from promptpotter.domain.cycle_paths import CycleDir, CycleHop, parent_address
from promptpotter.domain.cycle_state import StandingRounds
from promptpotter.domain.dashboard_rows import RunLimits
from promptpotter.domain.fork import ForkDirection, ForkRemainder, ForkSpec, ForkTrigger
from promptpotter.domain.layer_fold import Layer, fold_layers
from promptpotter.domain.money_admit import forked
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.phases import RunState, StopReason
from promptpotter.domain.pipeline_overlay import steers_disallowed_model
from promptpotter.domain.records.lineage import CutRead, CycleMintedRecord, CycleStart
from promptpotter.domain.records.money import StandingBudgetRecord
from promptpotter.domain.run_standing import closed_after_origin, line_reference
from promptpotter.domain.spend import CYCLE_AXES, Budget, HeldBudget
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, OperatorInputError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.session import Session


def fork_config(stores: Stores, parent: CampaignCycle, start: CycleStart | None, cut: CutRead | None) -> CycleConfig:
    """What a fork of *parent* under *start* runs, laid before its cut as its mint will read back: the declaration
    under its parent's line and its own start, an operator's over what its *cut* read."""
    if start is None or cut is None:
        own = LaidSpan(start=start)
    else:
        own = stores.campaigns.cut_span(parent.hop, start, cut, moment=None)
    return CycleConfig.laid(declared_config(stores, parent.campaign).config, [*cycle_config(stores, parent).spans, own])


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
    start: CycleStart | None = None,
    cut: CutRead | None = None,
) -> CycleHop:
    """``fork_from_round`` is how many parent rounds the cut lifts, recorded as its ``cut_round``; *ask* is filed as
    given. Answers the fork minted and untaken: `opening.py::supersede_parent` takes it."""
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
    # Decided before anything is written: a refusal here leaves no minted, unstamped child.
    # The babysit act its launch's verdict judged (outside what *parent*'s line permits), or a line
    # steered outside what its campaign's root permits, which every fork of it carries.
    at = CampaignCycle(campaign, parent.cycle_id)
    laid = fork_config(stores, at, start, cut)
    steered = steers_disallowed_model(permitted_models(stores, at), laid.spans[-1].edit)
    babysat = steered or laid.steers_outside(permitted_models(stores, campaign.root_cycle))
    parent_dir = campaign_store.cycle_dir(parent)
    new_dir = campaign_store.cycle_dir(child)
    if new_dir.exists():
        raise FileExistsError(f"forked cycle dir already exists: {new_dir}")
    # The fork's first record: the cut, its edge, the start and the babysat stamp (decisions.md § 0005) land
    # as one fact. It adopts its parent's lines as they stand; a parent still running appends past them.
    campaign_store.mint_cycle(
        child,
        CycleMintedRecord(
            parent=parent_address(new_dir, parent_dir),
            forked_at_offset=CycleEventLog.open(CycleDir(parent_dir)).next_offset,
            cut_round=fork_from_round,
            from_candidate=edge,
            fork=ask,
            start=start,
            cut=cut,
            babysat=babysat,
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
) -> CycleHop:
    """THE in-run cut, a rebase's and a divergence's, under the run's admission gate with its job
    landed on the child and the parent's REBASED stop filed, as `launching.py::_Fork.cut` cuts an
    operator's: no set-limits between them re-shares the campaign without the fork, and no sweep or
    launch reads the parent unheld and unended. Its share is what the line has left, since
    *session*'s metered spend is the campaign's. A rebase's start is what the line has left under what it *rebased*;
    it names no `origin_prompts`, since it replays its origin from the parent's round."""
    held = session.run_grant()
    stores, parent = session.store, session.hop
    job_registry = JobRegistry.attach(stores.jobs_dir)
    with job_registry.admission_gate():
        job = job_registry.get(held.job_id)
        if job is None:
            raise RuntimeError(f"a run forks only on its own job, and {held.job_id} is gone")
        start = None
        if rebased is not None:
            left = Budget(rounds=fork_remainder(stores, parent).past_cut(fork_from_round).rounds).model_dump()
            asked = [Layer("left", {"optimization": {"budget": left}}), Layer("rebased", rebased.stated)]
            laid_as_one = fold_layers(CAMPAIGN_RULE, asked, as_patch=True).document
            start = CycleStart(config=ConfigPatch.model_validate(laid_as_one))
        fork = cut_fork(stores, parent, fork_from_round, ask, named=named, start=start)
        claim = stores.campaigns.claim(parent, job.job_id)
        if claim is None:
            raise RuntimeError(f"job {job.job_id} runs on {parent} with no claim of it filed")
        spent = stores.campaigns.metered_under(stores.campaigns.ledger(parent), ceiling_meter(session.purpose)).at_bound
        # What stands on the line now, a set-limits past the launch's admission included, less an axis its start names,
        # and what its step has left, past the rounds the fork lifts.
        standing = stores.campaigns.read_standing_budget(parent)
        laid = frozenset[str]() if start is None else start.config.budget.named
        cycle, overshoot, step = standing.budget.only(CYCLE_AXES - laid), standing.overshoot, standing.pause_at_round
        if step is not None:
            closed = stores.campaigns.standing_rounds(parent, moment=None).last_closed or 0
            step += max(fork_from_round - 1, 0) - closed
        if cycle.named or overshoot or step is not None:
            stands = StandingBudgetRecord(budget=cycle, overshoot=overshoot, pause_at_round=step)
            stores.campaigns.append(fork, stands)
        share, kept = forked(claim, spent)
        land_job(stores, job_registry, job.job_id, fork, share, claim.part)
        end = RunEnd(StopReason.REBASED, detail=rebased_detail(stores, parent, fork))
        stores.campaigns.declare_stop(parent, run_stop_record(session, end, job_id=job.job_id))
        # Past the stop, which files the share the run had.
        stores.charges.file(kept)
    return fork


def cut_operator_fork(stores: Stores, payload: ForkCyclePayload, cut: CutRead) -> CycleHop:
    """The operator's cut: its mint files the start as *payload* sent it, beside what its cut read (*cut*,
    `launching.py::cut_read`)."""
    hop = payload.hop
    keep, at = payload.keep_rounds, payload.round
    ask = ForkSpec(
        trigger=ForkTrigger.OPERATOR_REWIND if keep else ForkTrigger.OPERATOR_STEERED,
        reason=payload.reason
        or (
            f"operator-applied from round {at} of {hop.cycle_id}"
            if keep
            else f"operator-steered fork from {hop.cycle_id}"
        ),
    )
    return cut_fork(stores, hop, at if keep else 0, ask, named=named_candidate(payload), start=payload.start, cut=cut)


def named_candidate(payload: ForkCyclePayload) -> RoundArm | None:
    if not payload.candidate_id:
        return None
    return RoundArm(round=payload.round, arm=ArmKey(payload.candidate_id))


def stand_held_budget(stores: Stores, hop: CycleHop, held: HeldBudget) -> None:
    """This cycle's own axes; its money is the campaign's, filed at its admission's LAND, its hold the job's."""
    cycle = held.standing.only(CYCLE_AXES)
    if stores.campaigns.read_standing_budget(hop).budget != cycle:
        stores.campaigns.append(hop, StandingBudgetRecord(budget=cycle))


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
        return limits.model_copy(update={"budget": next_launch_budget(config, stores=stores, at=at)})
    return limits


def rounds_remainder(stores: Stores, hop: CycleHop, limits: RunLimits | None) -> ForkRemainder:
    return ForkRemainder.of(
        rounds_closed=closed_after_origin(list(stores.campaigns.standing_rounds(hop, moment=None).rounds)),
        rounds=None if limits is None else limits.budget.rounds,
    )


def fork_remainder(stores: Stores, hop: CycleHop) -> ForkRemainder:
    at = stores.campaigns.campaign_cycle(hop)
    config = cycle_config(stores, at).config
    return rounds_remainder(stores, hop, binding_run_limits(stores, at, config, stores.campaigns.run_state(hop)))
