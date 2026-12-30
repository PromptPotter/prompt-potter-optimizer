"""A predicate is False when its signal is unavailable, so an early cycle falls through, never fires blind."""

import enum
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Self

from promptpotter.application.optimizer_contract import Lineage, NodeContext
from promptpotter.application.optimizers.potter.dispatch.bundle import StandOn
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    ForkProposal,
    LayerControls,
    StandingForkProposal,
)
from promptpotter.application.optimizers.potter.knobs import EscalationLadder, L1GenerateKnobs
from promptpotter.application.optimizers.potter.records import Ladder, LayerCounters, Recombination
from promptpotter.domain.arms import ArmState, is_leader_eligible
from promptpotter.domain.campaign_config import ConfigPatch
from promptpotter.domain.fork import Declined, ForkDecline, ForkSpec, ForkTrigger, RebaseRequest
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.paired_reading import PairedReading, ReadPair
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.decision import DecisionInputs
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Reelection, StallEffect
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.validators import ValidatorOutcome
from promptpotter.shared.identity import Principal
from promptpotter.shared.worded import Worded


class NextAction(enum.StrEnum):
    FIRE_L2 = "fire_l2"
    FIRE_L3 = "fire_l3"
    STOP_L3_PATIENCE = "stop_l3_patience"


class EscalationRule(enum.StrEnum):
    """Every cause a layer fires on."""

    L1_GENERATE_UNUSABLE = "l1_generate_unusable"
    L1_EVIDENCE_STARVED = "l1_evidence_starved"
    L1_EDITS_ALIKE = "l1_edits_alike"
    L1_TO_L2 = "l1_to_l2"
    L2_PATIENCE_SPENT = "l2_patience_spent"


#: What each cause tells the layer it fires.
CAUSE_SAID: Worded[EscalationRule, str] = Worded(
    {
        EscalationRule.L1_GENERATE_UNUSABLE: "L1's last reply, or a variant of it, could not be used: L1 VALIDATION "
        "FAILURES says what was wrong with it.",
        EscalationRule.L1_EVIDENCE_STARVED: "A pipeline node failed on almost every row of the last round, so its "
        "scores say little about its edits: see PIPELINE NODE FAILURES.",
        EscalationRule.L1_EDITS_ALIKE: "Every edit of the last round aimed at one cluster of a critique that named "
        "others.",
        EscalationRule.L1_TO_L2: "L1 has gone as many rounds without a crown as its patience allows.",
        EscalationRule.L2_PATIENCE_SPENT: "L2 has steered L1 as often as its patience allows and no crown came of it.",
    },
    covers=EscalationRule,
)


def edits_alike(edits: Iterable[ArmState], clusters: Sequence[Collection[int]]) -> bool:
    """Whether every edit aims inside ONE of the failure *clusters* its critique named beside others; one naming no
    row aims at nothing known, so it is like none."""
    aims = [edit.individual.lineage.targets_rows for edit in edits]
    if len(aims) < 2 or len(clusters) < 2 or not all(aims):
        return False
    return any(all(set(cluster).issuperset(rows) for rows in aims) for cluster in clusters)


def decide_escalation(
    *,
    l1_stall_count: int,
    l1_patience: int,
    escalation_ladder: EscalationLadder,
    l1_mandatory_breach: bool,
    l1_zero_candidates: bool,
    evidence_starved: bool,
    l1_edits_alike: bool,
) -> EscalationRule | None:
    """What fires L2, none where L1 goes on; every rule above `l1_to_l2` preempts patience.
    A starved evidence fires L2 and NEVER stops the loop here: the stop authority stays with the LLM tier."""
    if not escalation_ladder.fires_l2:
        return None
    if l1_mandatory_breach or l1_zero_candidates:
        return EscalationRule.L1_GENERATE_UNUSABLE
    if evidence_starved:
        return EscalationRule.L1_EVIDENCE_STARVED
    if l1_edits_alike:
        return EscalationRule.L1_EDITS_ALIKE
    return None if l1_stall_count < l1_patience else EscalationRule.L1_TO_L2


def decide_climb(
    ladder: EscalationLadder, l2_stall: int, l2_patience: int, l3_stall: int, l3_patience: int | Unbounded
) -> NextAction:
    if not ladder.fires_l3 or l2_stall < l2_patience:
        return NextAction.FIRE_L2
    if l3_patience == UNBOUNDED or l3_stall < l3_patience:
        return NextAction.FIRE_L3
    return NextAction.STOP_L3_PATIENCE


class PotterPhase(enum.StrEnum):
    REFINE_STRATEGY = "refine_strategy"
    MODIFY_PLAN = "modify_plan"


@dataclass(frozen=True, kw_only=True)
class LadderAsk:
    """L3's gate is read on every ask and binds only past L2's patience; each layer as the ask read
    it off the ladder it asks of."""

    next_action: NextAction
    l2: LayerCounters
    l3: LayerCounters

    @property
    def stop_reason(self) -> StopReason | None:
        return StopReason.OPTIMIZER_EXHAUSTED if self.next_action is NextAction.STOP_L3_PATIENCE else None


def bank_round(ladder: Ladder, stall: StallEffect) -> Ladder:
    match stall:
        case StallEffect.RESETS:
            return ladder.model_copy(update={"l1_stall_count": 0})
        case StallEffect.COUNTS:
            return ladder.model_copy(update={"l1_stall_count": ladder.l1_stall_count + 1})
        case StallEffect.STARTS | StallEffect.SKIPS:
            return ladder


def _read_layer(layer: LayerCounters, rounds: Sequence[Round]) -> LayerCounters:
    """The stall stream L1 patience reads: a layer's first read only seeds it, a RESETS round past its entry resets it, any other ask stalls it."""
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
    return LadderAsk(next_action=climb, l2=l2, l3=l3)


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
    # The layer's own, whole; empty where it gave none. L2's is the `note` L1 reads.
    rationale: str
    steer: dict[str, Any] = field(default_factory=dict)
    # None where L3 answered a control alone: the standing plan stays.
    plan: str | None = None
    l3_note: str = ""
    l3_guard_breaches: list[ValidatorOutcome] = field(default_factory=list)
    controls: LayerControls = field(default_factory=LayerControls)
    # L2's as a recombination host: the children the next round's L1 adds.
    recombinations: list[Recombination] = field(default_factory=list)
    # The round L2 wrote for.
    for_round: int | None = None


@dataclass(frozen=True)
class Fire:
    """The rules a layer fires on, the one that fires it first and, for L3, the one that asked for a layer after it."""

    causes: tuple[EscalationRule, ...]
    ask: LadderAsk

    @property
    def said(self) -> str:
        return " ".join(CAUSE_SAID[cause] for cause in self.causes)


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
            by = Principal(f"{layer_id}/round_{round_num}", layer_id)
            stated = Reelection(by=by, reason=reason, displaced=held.election.selector_ending)
            hangs_from = lineage.reelected(at, stated, reading)
    else:
        branch = lineage.branch_round(changing=unlock)
    if isinstance(branch, ForkDecline):
        return Declined(branch)

    return RebaseRequest(
        fork_from_round=branch + 1,
        ask=ForkSpec(trigger=ForkTrigger.OPTIMIZER_REBASE, reason=reason, layer=layer_id),
        config=ConfigPatch.model_validate(
            {"optimization": {"nodes": {generate: {"config": {"schema_field_rename": True}}}}} if unlock else {}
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
