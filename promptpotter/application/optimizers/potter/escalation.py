"""A predicate is False when its signal is unavailable, so an early cycle falls through, never fires blind."""

import enum
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Self

from promptpotter.application.optimizer_contract import Lineage, NodeContext
from promptpotter.application.optimizers.potter.dispatch.bundle import StandOn
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    ForkProposal,
    StandingForkProposal,
    TerminateProposal,
)
from promptpotter.application.optimizers.potter.knobs import EscalationLadder, L1GenerateKnobs
from promptpotter.application.optimizers.potter.records import L1Layout, Ladder, LayerCounters, Recombination
from promptpotter.domain.arms import ArmState, is_leader_eligible
from promptpotter.domain.fork import ConfigOverrides, Declined, ForkDecline, ForkSpec, ForkTrigger, RebaseRequest
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.paired_reading import PairedReading, ReadPair
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_schema import ManifestNodeOverlay
from promptpotter.domain.records.decision import DecisionInputs
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Reelection, StallEffect
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.validators import ValidatorOutcome
from promptpotter.shared.identity import Principal


class NextAction(enum.StrEnum):
    CONTINUE = "continue"
    FIRE_L2 = "fire_l2"
    FIRE_L3 = "fire_l3"
    STOP_L3_PATIENCE = "stop_l3_patience"


@dataclass(frozen=True)
class EscalationEvent:
    next_action: NextAction
    rule: EscalationRule


class EscalationRule(enum.StrEnum):
    """Every name a decision below stamps on its `EscalationEvent`."""

    L1_ONLY_LADDER = "l1_only_ladder"
    L1_GENERATE_UNUSABLE = "l1_generate_unusable"
    L1_EVIDENCE_STARVED = "l1_evidence_starved"
    L1_CONTINUE = "l1_continue"
    L1_TO_L2 = "l1_to_l2"
    L2_WITHIN_PATIENCE = "l2_within_patience"
    L2_PATIENCE_SPENT = "l2_patience_spent"
    L3_PATIENCE_SPENT = "l3_patience_spent"
    L1_LAYOUT_REFUSED = "l1_layout_refused"
    L2_LANDED = "l2_landed"


def decide_escalation(
    *,
    l1_stall_count: int,
    l1_patience: int,
    escalation_ladder: EscalationLadder,
    l1_mandatory_breach: bool,
    l1_zero_candidates: bool,
    evidence_starved: bool,
) -> EscalationEvent:
    """Every rule above `l1_continue` preempts patience; `l1_only_ladder` preempts every FIRE_L2 below it.
    A starved evidence fires L2 and NEVER stops the loop here: the stop authority stays with the LLM tier."""
    if not escalation_ladder.fires_l2:
        return EscalationEvent(NextAction.CONTINUE, EscalationRule.L1_ONLY_LADDER)
    if l1_mandatory_breach or l1_zero_candidates:
        return EscalationEvent(NextAction.FIRE_L2, EscalationRule.L1_GENERATE_UNUSABLE)
    if evidence_starved:
        return EscalationEvent(NextAction.FIRE_L2, EscalationRule.L1_EVIDENCE_STARVED)
    if l1_stall_count < l1_patience:
        return EscalationEvent(NextAction.CONTINUE, EscalationRule.L1_CONTINUE)
    return EscalationEvent(NextAction.FIRE_L2, EscalationRule.L1_TO_L2)


def decide_climb(
    ladder: EscalationLadder, l2_stall: int, l2_patience: int, l3_stall: int, l3_patience: int | Unbounded
) -> EscalationEvent:
    if not ladder.fires_l3 or l2_stall < l2_patience:
        return EscalationEvent(NextAction.FIRE_L2, EscalationRule.L2_WITHIN_PATIENCE)
    if l3_patience == UNBOUNDED or l3_stall < l3_patience:
        return EscalationEvent(NextAction.FIRE_L3, EscalationRule.L2_PATIENCE_SPENT)
    return EscalationEvent(NextAction.STOP_L3_PATIENCE, EscalationRule.L3_PATIENCE_SPENT)


def decide_heal(ladder: EscalationLadder, *, l1_layout_refused: bool) -> EscalationEvent:
    if ladder.fires_l3 and l1_layout_refused:
        return EscalationEvent(NextAction.FIRE_L3, EscalationRule.L1_LAYOUT_REFUSED)
    return EscalationEvent(NextAction.CONTINUE, EscalationRule.L2_LANDED)


class PotterPhase(enum.StrEnum):
    REFINE_STRATEGY = "refine_strategy"
    MODIFY_PLAN = "modify_plan"


@dataclass(frozen=True, kw_only=True)
class LadderAsk:
    """L3's gate is read on every ask and binds only past L2's patience; each layer as the ask read
    it off the ladder it asks of, its ``entered_round`` ``None`` only on a heal's unseeded layer."""

    next_action: NextAction
    l2: LayerCounters
    l3: LayerCounters

    @property
    def stop_reason(self) -> StopReason | None:
        return StopReason.OPTIMIZER_EXHAUSTED if self.next_action is NextAction.STOP_L3_PATIENCE else None

    @classmethod
    def held(cls, ladder: Ladder) -> Self:
        """A heal's: no gate read it, so it fires L3 on the counters the ladder holds."""
        return cls(next_action=NextAction.FIRE_L3, l2=ladder.l2, l3=ladder.l3)


def bank_round(ladder: Ladder, stall: StallEffect) -> Ladder:
    match stall:
        case StallEffect.RESETS:
            return ladder.model_copy(update={"l1_stall_count": 0})
        case StallEffect.COUNTS:
            return ladder.model_copy(update={"l1_stall_count": ladder.l1_stall_count + 1})
        case StallEffect.STARTS | StallEffect.SKIPS:
            return ladder


def _read_layer(layer: LayerCounters, rounds: Sequence[Round]) -> LayerCounters:
    """The stall stream L1 patience and the lives read: a layer's first read only seeds it, a RESETS round past its entry resets it, any other ask stalls it."""
    now = max(rr.round for rr in rounds)
    entered = layer.entered_round
    if entered is None:
        stall, entered = layer.stall_count, now
    elif any(rr.round > entered and rr.election.stall is StallEffect.RESETS for rr in rounds):
        stall, entered = 0, now
    else:
        stall = layer.stall_count + 1
    return LayerCounters(fires=layer.fires, stall_count=stall, entered_round=entered)


def ask_l2_escalation(
    ladder: Ladder,
    *,
    rounds: Sequence[Round],
    escalation_ladder: EscalationLadder,
    l2_patience: int,
    l3_patience: int | Unbounded,
) -> LadderAsk:
    """A fire that never parsed leaves the counters where the ledger has them."""
    l2 = _read_layer(ladder.l2, rounds)
    l3 = _read_layer(ladder.l3, rounds)
    climb = decide_climb(escalation_ladder, l2.stall_count, l2_patience, l3.stall_count, l3_patience)
    return LadderAsk(next_action=climb.next_action, l2=l2, l3=l3)


def as_read_by(ladder: Ladder, ask: LadderAsk) -> Ladder:
    read = {"l2": ask.l2}
    if ask.next_action is not NextAction.FIRE_L2:
        read["l3"] = ask.l3
    return ladder.model_copy(update=read)


def _fired(read: LayerCounters) -> LayerCounters:
    return LayerCounters(fires=read.fires + 1, stall_count=read.stall_count, entered_round=read.entered_round)


def l2_fired(ladder: Ladder, read: LayerCounters) -> Ladder:
    return ladder.model_copy(update={"l1_stall_count": 0, "l2": _fired(read)})


def l3_fired(read: LayerCounters) -> Ladder:
    """L3 starts the ladder below it afresh."""
    return Ladder(l3=_fired(read))


@dataclass
class TransitionResult:
    # The layer's own, whole; empty where it gave none.
    rationale: str
    steer: dict[str, Any] = field(default_factory=dict)
    # None where L3 answered a control alone: the standing plan stays.
    plan: str | None = None
    l3_note: str = ""
    axis_targeted: str = ""
    l1_layout: L1Layout | None = None
    # The L3 force-trigger reads this, never the L2 guard breaches, which also carry SOFT reports.
    l1_layout_refused: bool = False
    l2_guard_breaches: list[ValidatorOutcome] = field(default_factory=list)
    l3_guard_breaches: list[ValidatorOutcome] = field(default_factory=list)
    fork_proposal: ForkProposal | None = None
    terminate_proposal: TerminateProposal | None = None
    # L2's as a recombination host: the children the next round's L1 adds, and that round.
    recombinations: list[Recombination] = field(default_factory=list)
    for_round: int | None = None


@dataclass(frozen=True)
class Fire:
    cause: str
    # A heal's is `LadderAsk.held`: it answers a refused L2 edit, not a stall, and spends no L3 patience.
    ask: LadderAsk

    @property
    def heal(self) -> bool:
        return self.cause == EscalationRule.L1_LAYOUT_REFUSED


def stand_decline(arm: ArmState, reading: PairedReading) -> Declined | None:
    """A re-election stands on an arm that may lead (`is_leader_eligible`) and reads, on the cells it shares with
    the arm the line stands on, no lower than it."""
    if not is_leader_eligible(arm):
        return Declined(ForkDecline.CUT)
    if not isinstance(reading, ReadPair):
        return Declined(ForkDecline.UNPAIRED, reading.state.value)
    if reading.headline.estimate.value < 0:
        return Declined(ForkDecline.BELOW, reading.decided_text)
    return None


def rebase_request(
    ctx: NodeContext, layer_id: str, proposal: ForkProposal, offer: Mapping[str, StandOn], generate: str
) -> RebaseRequest | Declined:
    """*generate* is `l1_generate`'s row, whose rename an unlock lays."""
    lineage = ctx.read(Lineage)
    # The round it fired off, closed before the opening it fires in.
    round_num = lineage.rounds[-1].round
    unlock = proposal.unlock_schema_field_rename and not (ctx.knobs(L1GenerateKnobs).schema_field_rename)
    reason = proposal.reason or f"{layer_id} fork_proposal"
    issued_by = Principal(f"{layer_id}/round_{round_num}", layer_id)
    hangs_from: RoundClosedRecord | None = None
    # The parse closed `stand_on` on the offer (`schemas.py::fork_proposal_model`).
    stand_on = proposal.stand_on if isinstance(proposal, StandingForkProposal) else ""
    if stand_on:
        at, reading = offer[stand_on]
        branch: int | ForkDecline = at.round
        held = next(rr for rr in lineage.rounds if rr.round == at.round)
        # Standing on the arm its round ended on forks off it; any other arm is a re-election.
        if held.election.ended_on != at.arm:
            if (declined := stand_decline(held.arms[at.arm], reading)) is not None:
                return declined
            assert isinstance(reading, ReadPair), "a declined reading never re-elects"
            stated = Reelection(by=issued_by, reason=reason, displaced=held.election.selector_ending)
            hangs_from = lineage.reelected(at, stated, reading)
    else:
        branch = lineage.branch_round(changing=unlock)
    if isinstance(branch, ForkDecline):
        return Declined(branch)

    return RebaseRequest(
        fork_from_round=branch + 1,
        ask=ForkSpec(trigger=ForkTrigger.OPTIMIZER_REBASE, reason=reason, issued_by=issued_by),
        config_overrides=(
            ConfigOverrides(nodes={generate: ManifestNodeOverlay(config={"schema_field_rename": True})})
            if unlock
            else None
        ),
        hangs_from=hangs_from,
    )


class EscalationReading(FrozenModel):
    patience: int | Unbounded
    fires: int
    stall_count: int
    entered_round: int | None
    rule: str

    @classmethod
    def read(cls, layer: LayerCounters, *, patience: int | Unbounded, rule: str) -> Self:
        return cls(patience=patience, rule=rule, **layer.model_dump())


# Archived, never replayed: each folds the cycle's escalation history, which no replay holds.
class L2EscalationTrigger(DecisionInputs, kind="l2_escalation_trigger"):
    reading: EscalationReading


class L3EscalationTrigger(DecisionInputs, kind="l3_escalation_trigger"):
    reading: EscalationReading
    heal: bool
    l2_guard_breaches: list[str]
