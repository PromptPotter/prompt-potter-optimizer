import itertools
from collections.abc import Collection, Mapping, Sequence
from types import MappingProxyType
from typing import ClassVar, Literal

from pydantic import BaseModel

from promptpotter.application import optimizer_contract
from promptpotter.application.intelligence.adaptive_queue_mechanism import covered_prefix, stratum_shares
from promptpotter.application.optimizer_contract import (
    Bounds,
    Calls,
    Children,
    ClosingRound,
    CycleRead,
    Draw,
    Lineage,
    LlmNode,
    MeasuredRound,
    NodeContext,
    OptimizerPhase,
    Parent,
    Parts,
    Progress,
    PromptArity,
    Proposals,
    Replay,
    RoundSamples,
    Ruler,
    SelectedOptimizer,
    Selection,
    Steer,
)
from promptpotter.application.optimizers.potter.dispatch.bundle import WriterAsks
from promptpotter.application.optimizers.potter.dispatch.facade import (
    VIEW_READS,
    VIEW_SEES,
    DispatchHub,
    PotterView,
    l1_overrides,
    renderers,
)
from promptpotter.application.optimizers.potter.dispatch.injections.panels import tried_edits
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    L2_NOTE_LENGTH,
    L3_NOTE_LENGTH,
    L3_PLAN_LENGTH,
    L3_RATIONALE_LENGTH,
    L1CritiqueOutput,
    L2ContextOutput,
    L2RecombiningOutput,
    L3PlanOutput,
    LayerControls,
    Length,
    build_l2_response_model,
    build_l3_response_model,
    control_alone,
)
from promptpotter.application.optimizers.potter.election import elect_on_pairings
from promptpotter.application.optimizers.potter.escalation import (
    EscalationReading,
    EscalationRule,
    Fire,
    L2EscalationTrigger,
    L3EscalationTrigger,
    NextAction,
    PotterPhase,
    TransitionResult,
    as_read_by,
    ask_l2_escalation,
    bank_round,
    decide_escalation,
    l2_fired,
    l3_fired,
    rebase_request,
)
from promptpotter.application.optimizers.potter.knobs import (
    AdaptiveQueueKnobs,
    CellStrata,
    ElectionKnobs,
    EscalationKnobs,
    L1CritiqueKnobs,
    L1GenerateKnobs,
    L2ContextKnobs,
    L3PlanKnobs,
)
from promptpotter.application.optimizers.potter.l1 import (
    critique_facts,
    distil_critique,
    propose_l1_population,
    review_facts,
    yield_facts,
)
from promptpotter.application.optimizers.potter.records import L1Readout, L2Memory, L3Memory, Ladder, Recombination
from promptpotter.application.optimizers.potter.validators import l3_plan_breaches
from promptpotter.application.optimizers.race import PBestTest, Race
from promptpotter.application.optimizers.round_values import round_samples, stat_fact
from promptpotter.domain.arms import Replied
from promptpotter.domain.bank import Sample
from promptpotter.domain.failures import ReplyParseError, ValidationReason
from promptpotter.domain.fork import Declined, RebaseRequest
from promptpotter.domain.opt_search_point import VariationMode
from promptpotter.domain.optimizer_state import Critique, StatePart
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
from promptpotter.domain.phase_acts import CountFact, SettingsFact, StepClosed, StepOpened, TextFact
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.pool import DemoPool, Pool
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.results_health import evidence_starved_node
from promptpotter.domain.round import OptimizerFact, Round
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.stop import StopLoop
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.units import numbered

# The most blocks a round's draw is read in (`docs/methods/candidate-elimination.md` § The θ rule).
DRAW_BLOCKS = 10


def _strata(pool: list[Sample], by: CellStrata) -> list[list[Sample]]:
    """In first-seen order; `none` is the pool whole."""
    if by == "none":
        return [pool]
    out: dict[str, list[Sample]] = {}
    for s in pool:
        out.setdefault(s.measured_dataset or "", []).append(s)
    return list(out.values())


def unseen_prefix(ordered: Sequence[Sample], read: Mapping[str, int], budget: int) -> list[Sample]:
    """*budget* rows of *ordered*, the never-read first, then the longest unread,
    each tier covered (`covered_prefix`) in its own order."""

    def last_read(s: Sample) -> int:
        return read.get(s.key, -1)

    picked: list[Sample] = []
    for _, tier in itertools.groupby(sorted(ordered, key=last_read), last_read):
        picked += covered_prefix(list(tier), budget - len(picked))
    return picked


class AdaptiveQueue(optimizer_contract.Sampler):
    """ONE order every arm walks: shared prefixes keep paired stats comparable."""

    name: str = "adaptive_queue"
    kind: ClassVar[NodeKind] = NodeKind.SAMPLER
    knobs: ClassVar[type[StrictModel]] = AdaptiveQueueKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Bounds, Lineage, Ruler, Replay})
    size_knob: ClassVar[str | None] = "sp_budget_round"
    reads_unseen: ClassVar[bool] = True

    def drawn(self, knobs: AdaptiveQueueKnobs, _search: int, _pipeline: str) -> optimizer_contract.DrawSize:
        # Unclamped: a budget above the search split is the finding preflight reports. Its block is the
        # draw's own share: `elimination_n_min`, which can only raise it, is the bench's and read at the draw.
        return optimizer_contract.DrawSize(knobs.sp_budget_round, max(1, knobs.sp_budget_round // DRAW_BLOCKS))

    def draw(self, ctx: NodeContext, pool: list[Sample]) -> RoundSamples:
        knobs = ctx.knobs(AdaptiveQueueKnobs)
        # The line's unseen rows first, then the longest unread: no crown reads a row the line was
        # selected on while the split holds one it never read.
        read = ctx.read(Lineage).line_reads()
        # No outcome and no ability choose a cell, so the walks and the election read one draw.
        # A cold ruler keeps the bank's order, whose shared cells warm it fastest.
        resubset = knobs.per_round_resubset and ctx.read(Ruler).delta_ruler is not None
        rng = ctx.read(Replay).rng()

        def pick(stratum: list[Sample], budget: int) -> list[Sample]:
            return unseen_prefix(rng.sample(stratum, len(stratum)) if resubset else stratum, read, budget)

        strata = _strata(pool, knobs.strata)
        shares = stratum_shares([len(s) for s in strata], knobs.sp_budget_round)
        picks = [pick(s, n) for s, n in zip(strata, shares, strict=True) if n]
        # The strata interleave, so a prefix a cut stops at reads each as evenly as the draw can.
        cells = [cell for at in itertools.zip_longest(*picks) for cell in at if cell is not None]
        # PoBB reads the field a block at a time, never before the depth it may first cut at.
        return round_samples(cells, max(ctx.read(Bounds).elimination_n_min, len(cells) // DRAW_BLOCKS))

    def round_facts(self, _selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        drawn = {cell.key for sheet in closing.round.held_rows.cells.values() for cell in sheet}
        seen = len(drawn & closing.line_reads.keys())
        return [stat_fact("seen_rows", "draw rows the line had read", str(seen), float(seen))]


class PanelNode(LlmNode):
    """A call reading the panels its row's `knobs.py::PanelKnobs` set names."""

    name: str
    # What its template's own text may name, each filled by its call.
    slots: ClassVar[frozenset[str]] = frozenset()

    def unknown_slots(self, template: OptimizerPromptTemplate) -> set[str]:
        return template.unknown_slots(self.slots)

    def complete(self) -> None:
        renderers()


class L1Generate(PanelNode, optimizer_contract.Proposer):
    """Writes elements of one prompt node, each whole, `n_variants` asks of one request."""

    name: str = "l1_generate"
    prompt_arity: ClassVar[PromptArity] = "open"
    proposes: ClassVar[optimizer_contract.Proposing] = "opens"
    variation_mode: ClassVar[VariationMode] = "llm"
    knobs: ClassVar[type[StrictModel]] = L1GenerateKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({L1Readout})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls, Children}
    # Every view member reads the pools through this draw (`NodeContext.drawn`), so L2 lays out what L1 is shown.
    draws: ClassVar[Mapping[type[Pool], Draw]] = MappingProxyType(
        {DemoPool: optimizer_contract.CountKnob(L1GenerateKnobs, "k_max")}
    )
    slots: ClassVar[frozenset[str]] = frozenset(WriterAsks._fields)

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({AdaptiveQueue, Escalation, PairedElection})

    def arms(self, selected: SelectedOptimizer) -> int:
        knobs = selected.knobs_of(self.name, L1GenerateKnobs)
        # L2 names the recombined children, so a ladder that never fires it adds none.
        ladder = selected.knobs_of(selected.roster_one(Escalation), EscalationKnobs).escalation_ladder
        return knobs.n_variants + (knobs.recombine if ladder.fires_l2 else 0)

    def questions_shown(self, selected: SelectedOptimizer, search: int, race: int) -> int:
        most = selected.knobs_of(self.name, L1GenerateKnobs).questions_shown
        # Two races stay where that still shows enough questions to find a rule in.
        shown = min(most, search - 2 * race)
        shown = shown if shown >= 40 else min(most, search - race)
        # Under 20 the writer would read fewer than it does of a table too small to split, and the start be read on them.
        return shown if shown >= min(most, 20) else 0

    def opening(self, ctx: NodeContext, bench: optimizer_contract.RoundOpening) -> optimizer_contract.RoundOpening:
        prior = ctx.round_num - 1
        critiqued = ctx.round_num > 0 and bool(ctx.recall(Critique, ctx.round_num).readout)
        # A round the critique failed is said: the generate below runs without one.
        critique = "critique from round" if critiqued else "no critique from round"
        return optimizer_contract.RoundOpening(
            facts={
                "L1 stalled rounds": CountFact(value=ctx.slice(Ladder).l1_stall_count),
                "L2 after stalled rounds": CountFact(value=ctx.knobs(EscalationKnobs).l1_patience),
                critique: CountFact(value=prior) if prior >= 0 else None,
            },
            arms=bench.arms,
            replayed=bench.replayed,
        )

    def round_facts(self, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        # A roster with no L2 reads no L2 block.
        l2_row = next((n for n in selected.member_nodes if isinstance(selected.member(n), L2Context)), None)
        searched = [(rr, audit) for rr, audit in zip(closing.line, closing.audits, strict=True) if rr.round > 0]
        rounds, audits = [rr for rr, _ in searched], [audit for _, audit in searched]
        return [*yield_facts(closing.round), *review_facts(rounds, audits, l2_row)]

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        return await propose_l1_population(ctx)


class PairedElection(optimizer_contract.Selector):
    name: str = "paired_election"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR
    knobs: ClassVar[type[StrictModel]] = ElectionKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Parts, Replay})

    def admission(self, selected: SelectedOptimizer) -> float:
        return selected.knobs_of(self.name, ElectionKnobs).admission

    def covered(self, _selected: SelectedOptimizer, cells: CellSheet, adopted: Collection[str]) -> int:
        """The cells the adopted answered too: all its pairing can read."""
        return sum(1 for cell in cells if cells.scored(cell) and cell.key in adopted)

    def select(self, ctx: NodeContext, measured: MeasuredRound) -> Selection:
        return elect_on_pairings(ctx, measured)


class L1Critique(PanelNode, optimizer_contract.Adapter):
    """The round's critique of the round before; a malformed response is re-run (`round.py::open_round`)."""

    name: str = "l1_critique"
    knobs: ClassVar[type[StrictModel]] = L1CritiqueKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({Critique})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls}
    response_model: ClassVar[type[BaseModel] | None] = L1CritiqueOutput
    slots: ClassVar[frozenset[str]] = frozenset(
        {"critique_axes", "critique_notes", "critique_notes_key", "sentence_words"}
    )

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({AdaptiveQueue, Escalation, L1Generate, PairedElection})

    def round_facts(self, _selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        return critique_facts(closing.round)

    async def adapt(self, ctx: NodeContext) -> None:
        ctx.emit(await distil_critique(ctx, ctx.row(L1Generate)))


class L2Context(PanelNode):
    name: str = "l2_context"
    knobs: ClassVar[type[StrictModel]] = L2ContextKnobs
    layer_id: ClassVar[Literal["L2", "L3"]] = "L2"
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({L2Memory, Steer})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls, Progress}
    response_model: ClassVar[type[BaseModel] | None] = L2ContextOutput
    # Each slot saying how long a text may be.
    lengths: ClassVar[Mapping[str, Length]] = MappingProxyType({"note_words": L2_NOTE_LENGTH})
    slots: ClassVar[frozenset[str]] = frozenset({"cause", *lengths})
    phase: ClassVar[OptimizerPhase] = OptimizerPhase(phase=PotterPhase.REFINE_STRATEGY, activity="refining strategy")
    steers: ClassVar[Mapping[type, frozenset[str]]] = {L1Generate: frozenset({"temperature", "n_variants", "panels"})}

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({AdaptiveQueue, Escalation, L1Generate, PairedElection})

    def reply_model(self, view: PotterView) -> type[L2ContextOutput]:
        return build_l2_response_model(
            view.recombination_offer,
            terminating=view.terminate_offer is not None,
            forking=view.rebase_offered,
            stand_on=tuple(view.reelect_offer),
            tried=bool(tried_edits(view)),
        )

    def parse(self, ctx: NodeContext, replied: Replied[L2ContextOutput]) -> TransitionResult:
        raw = replied.said
        named = raw.recombinations if isinstance(raw, L2RecombiningOutput) else []
        return TransitionResult(
            rationale=raw.note,
            steer=raw.l1_overrides.model_dump(exclude_none=True),
            controls=LayerControls.of(raw),
            recombinations=[
                Recombination.model_validate({**spec.model_dump(), "source": replied.item(f"recombinations.{i}")})
                for i, spec in enumerate(named[: ctx.knobs(L1GenerateKnobs).recombine])
            ],
            # The round the view renders for, as the next round's L1 reads it.
            for_round=ctx.read(Lineage).rounds[-1].round + 1,
        )

    def land(self, ctx: NodeContext, result: TransitionResult) -> None:
        if result.steer:
            ctx.put(ctx.slice(Steer).onto(ctx.row(L1Generate), result.steer))
        ctx.put(
            ctx.slice(L2Memory).model_copy(
                update={
                    "note": result.rationale,
                    "recombinations": result.recombinations,
                    "for_round": result.for_round,
                }
            )
        )

    def record(self, ladder: Ladder, fire: Fire) -> Ladder:
        return l2_fired(ladder, fire.ask.l2)

    def enter_act(self, ctx: NodeContext, fire: Fire) -> StepOpened:
        steered = l1_overrides(ctx.slice(Steer), ctx.row(L1Generate))
        stalled = rounds_without_advance(ctx.read(Lineage).rounds)
        return StepOpened(
            node=self.name,
            activity=self.phase.activity,
            facts={
                "fire": CountFact(value=ctx.slice(Ladder).l2.fires + 1),
                "rule": TextFact(value=fire.causes[0]),
                "L1 stalled rounds": CountFact(value=stalled),
                "parent fitness": ctx.read(Parent).fitness,
                "l1_overrides": SettingsFact(value=steered) if steered else None,
            },
        )

    def exit_act(self, ctx: NodeContext, result: TransitionResult) -> StepClosed:
        return StepClosed(
            facts={
                "param changes": CountFact(value=len(l1_overrides(ctx.slice(Steer), ctx.row(L1Generate)))),
                "L1 panels": CountFact(value=len(result.steer["panels"])) if "panels" in result.steer else None,
                "decided": TextFact(value=result.rationale),
            },
            audit=self.name,
        )


class L3Plan(PanelNode):
    name: str = "l3_plan"
    knobs: ClassVar[type[StrictModel]] = L3PlanKnobs
    layer_id: ClassVar[Literal["L2", "L3"]] = "L3"
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({L3Memory})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls, Progress}
    response_model: ClassVar[type[BaseModel] | None] = L3PlanOutput
    lengths: ClassVar[Mapping[str, Length]] = MappingProxyType(
        {"plan_words": L3_PLAN_LENGTH, "note_words": L3_NOTE_LENGTH, "rationale_words": L3_RATIONALE_LENGTH}
    )
    slots: ClassVar[frozenset[str]] = frozenset({"cause", *lengths})
    phase: ClassVar[OptimizerPhase] = OptimizerPhase(phase=PotterPhase.MODIFY_PLAN, activity="replanning")

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({AdaptiveQueue, Escalation, L1Generate, PairedElection})

    def reply_model(self, view: PotterView) -> type[L3PlanOutput]:
        return build_l3_response_model(
            terminating=view.terminate_offer is not None,
            forking=view.rebase_offered,
            stand_on=tuple(view.reelect_offer),
        )

    def parse(self, ctx: NodeContext, replied: Replied[L3PlanOutput]) -> TransitionResult:
        raw = replied.said
        alone = control_alone(raw)
        return TransitionResult(
            rationale=raw.rationale,
            plan=None if alone else raw.plan,
            l3_note=raw.note,
            l3_guard_breaches=[] if alone else l3_plan_breaches(raw.plan, prior_plan=ctx.slice(L3Memory).plan),
            controls=LayerControls.of(raw),
        )

    def land(self, ctx: NodeContext, result: TransitionResult) -> None:
        if result.plan is not None:
            ctx.put(L3Memory(plan=result.plan, note=result.l3_note, guard_breaches=list(result.l3_guard_breaches)))

    def record(self, _ladder: Ladder, fire: Fire) -> Ladder:
        return l3_fired(fire.ask.l3)

    def enter_act(self, ctx: NodeContext, fire: Fire) -> StepOpened:
        return StepOpened(
            node=self.name,
            activity=self.phase.activity,
            facts={
                "fire": CountFact(value=ctx.slice(Ladder).l3.fires + 1),
                "rule": TextFact(value=fire.causes[0]),
                "L2 stalled rounds": CountFact(value=fire.ask.l2.stall_count),
                "plan": TextFact(value=ctx.slice(L3Memory).plan),
            },
        )

    def exit_act(self, _ctx: NodeContext, result: TransitionResult) -> StepClosed:
        return StepClosed(
            facts={
                "plan": None if result.plan is None else TextFact(value=result.plan),
                "decided": TextFact(value=result.rationale),
            },
            audit=None,
        )


async def _run_transition[L: (L2Context, L3Plan)](
    layer: L, ctx: NodeContext, fire: Fire
) -> tuple[TransitionResult, RebaseRequest | Declined | None] | None:
    """The layer under its own context (`NodeContext.fire`), with the fork its proposal asks, or
    why none may; ``None`` when the output never parsed."""
    ctx.read(Progress).phase(layer.phase.phase, "enter", layer.enter_act(ctx, fire))
    # The prompt reports the verdict that asked for it, which lands only if this fire does.
    view = PotterView(ctx, as_read_by(ctx.slice(Ladder), fire.ask), ctx.row(L1Generate))
    try:
        words = {slot: str(length.words) for slot, length in layer.lengths.items()}
        filled = DispatchHub.fill(view, cause=fire.said, **words)
        result = layer.parse(ctx, await ctx.read(Calls).answer(layer.reply_model(view), filled))
    except ReplyParseError as parse_err:
        # Unhandled it kills the cycle, and under L4 that voids a whole outer sample.
        ctx.record(
            RoundWarningRecord(
                kind="layer_parse_failure",
                severity="error",
                message=(
                    f"{layer.name} returned unusable output "
                    f"({'empty/truncated' if parse_err.is_empty else 'schema-noncompliant'}) "
                    "— the prior framing was kept and the loop continues."
                ),
                round=ctx.round_num,
                detail={"node": layer.name, "layer": layer.layer_id, **parse_err.warning_detail()},
            )
        )
        ctx.read(Progress).phase(layer.phase.phase, "exit", StepClosed(facts={}, audit=None))
        return None

    layer.land(ctx, result)
    proposal = result.controls.fork_proposal
    fork = None if proposal is None else rebase_request(ctx, layer.layer_id, proposal, view.reelect_offer)
    closed = layer.exit_act(ctx, result)
    if isinstance(fork, Declined):
        assert proposal is not None
        # The step's own record names the proposal and why no node took it; the readout prints it.
        declined = TextFact(value=f"{proposal.reason} — {fork.text}")
        closed = StepClosed(facts={**closed.facts, "fork declined": declined}, audit=closed.audit)
    ctx.read(Progress).phase(layer.phase.phase, "exit", closed)
    return result, fork


async def _fire_layer[L: (L2Context, L3Plan)](ctx: NodeContext, fired: type[L], fire: Fire) -> None:
    """The ladder is the controller's: it banks the fire once the layer landed, before the
    layer-control channel, where terminate outranks rebase."""
    layer, layer_ctx = ctx.fire(fired)
    landed = await _run_transition(layer, layer_ctx, fire)
    if landed is None:
        return
    result, fork = landed
    ctx.put(layer.record(ctx.slice(Ladder), fire))
    # Present only where the reply schema offered it (`PotterView.terminate_offer`); never a
    # stand-in reason: a blank stop is not a decision.
    if (stop := result.controls.terminate_proposal) is not None and (reason := stop.reason.strip()):
        raise StopLoop(StopReason.OPTIMIZER_ABORT, detail=f"{layer.layer_id}: {reason}")
    if isinstance(fork, RebaseRequest):
        # The runner words its stop once the fork is cut (`bench/fork.py::rebased_detail`).
        raise StopLoop(StopReason.REBASED, fork=fork)


class Escalation(optimizer_contract.Controller):
    name: str = "escalation"
    kind: ClassVar[NodeKind] = NodeKind.CONTROLLER
    knobs: ClassVar[type[StrictModel]] = EscalationKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({L1Readout, Ladder})
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({Ladder})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Ruler, Bounds, Replay})
    fires: ClassVar[frozenset[type]] = frozenset({L2Context, L3Plan})

    def comes_in(self, selected: SelectedOptimizer) -> Mapping[type, str]:
        knobs = selected.knobs_of(self.name, EscalationKnobs)
        said: dict[type, str] = {}
        if knobs.escalation_ladder.fires_l2:
            said[L2Context] = f"after {numbered(knobs.l1_patience, 'round')} without a gain"
        if knobs.escalation_ladder.fires_l3:
            said[L3Plan] = f"after L2 came {numbered(knobs.l2_patience, 'time')} without a gain"
        return said

    def bank_round(self, ctx: NodeContext, round_result: Round) -> str | None:
        knobs = ctx.knobs(EscalationKnobs)
        ladder = bank_round(ctx.slice(Ladder), round_result.election.stall)
        ctx.put(ladder)
        return decide_escalation(
            l1_stall_count=ladder.l1_stall_count,
            l1_patience=knobs.l1_patience,
            escalation_ladder=knobs.escalation_ladder,
            # Structural, not a stall: heals L2 now instead of burning l1_patience rounds.
            l1_mandatory_breach=any(
                vf.reason == ValidationReason.DROPPED_MANDATORY_PLACEHOLDER
                for arm in round_result.proposed.values()
                for vf in arm.validation_failures
            ),
            # The same structural fault on every reply of the round, so it rides `l1_parse_failure`.
            l1_zero_candidates=(ctx.recall(L1Readout, round_result.round).l1_parse_failure is not None),
            # The stamped grade's own rates, so routing and verdict cannot diverge.
            evidence_starved=(evidence_starved_node(round_result.health.node_failure_rates) is not None),
        )

    async def act(self, ctx: NodeContext, cause: str) -> None:
        opt = ctx.knobs(EscalationKnobs)
        ask = ask_l2_escalation(
            ctx.slice(Ladder),
            rounds=ctx.read(Lineage).rounds,
            escalation_ladder=opt.escalation_ladder,
            l2_patience=opt.l2_patience,
            l3_patience=opt.l3_patience,
        )

        # Recorded fired or not.
        replay = ctx.read(Replay)
        replay.decide(
            L2EscalationTrigger(reading=EscalationReading.read(ask.l2, patience=opt.l2_patience, rule=cause)),
            ask.next_action == NextAction.FIRE_L2,
        )

        if ask.next_action == NextAction.FIRE_L2:
            await _fire_layer(ctx, L2Context, Fire((EscalationRule(cause),), ask))
            return
        spent = EscalationRule.L2_PATIENCE_SPENT
        fires = ask.next_action == NextAction.FIRE_L3
        reading = EscalationReading.read(ask.l3, patience=opt.l3_patience, rule=spent)
        replay.decide(L3EscalationTrigger(reading=reading), fires)
        if fires:
            await _fire_layer(ctx, L3Plan, Fire((spent, EscalationRule(cause)), ask))
        elif stop := ask.stop_reason:
            raise StopLoop(stop)


MEMBERS = (
    AdaptiveQueue(),
    L1Generate(),
    Race(PBestTest),
    PairedElection(),
    L1Critique(),
    Escalation(),
    L2Context(),
    L3Plan(),
)
