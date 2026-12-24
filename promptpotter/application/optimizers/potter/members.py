import itertools
from collections.abc import Collection, Mapping, Sequence
from types import MappingProxyType
from typing import Any, ClassVar, Literal, cast

from pydantic import BaseModel

from promptpotter.application import optimizer_contract
from promptpotter.application.intelligence.adaptive_queue_mechanism import covered_prefix, stratum_shares
from promptpotter.application.optimizer_contract import (
    Bounds,
    Calls,
    CheckResult,
    Children,
    ClosingRound,
    CycleRead,
    Draw,
    Lineage,
    MeasuredRound,
    NodeContext,
    OptimizerPhase,
    Parent,
    Parts,
    Progress,
    PromptArity,
    Proposals,
    Replay,
    ReviewStat,
    RoundSamples,
    Ruler,
    SelectedOptimizer,
    Selection,
    Steer,
)
from promptpotter.application.optimizers.descriptors import round_samples, stat_fact
from promptpotter.application.optimizers.potter.dispatch.bundle import SCHEMA_RENAME_INSTRUCTION, injection_registry
from promptpotter.application.optimizers.potter.dispatch.facade import (
    VIEW_READS,
    VIEW_SEES,
    DispatchHub,
    PotterView,
    l1_overrides,
)
from promptpotter.application.optimizers.potter.dispatch.injections.registry import LayoutNode
from promptpotter.application.optimizers.potter.dispatch.layout import (
    L1_CRITIQUE_LAYOUT,
    L1_GENERATE_LAYOUT,
    L2_CONTEXT_LAYOUT,
    L3_PLAN_LAYOUT,
    LayoutValidationResult,
    NodeLayoutSpec,
    steered_layout,
)
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    L1CritiqueOutput,
    L1GenerateOutput,
    L1Variant,
    L2ContextOutput,
    L2RecombiningOutput,
    L3PlanOutput,
    build_l2_response_model,
    build_l3_response_model,
    control_alone,
    proposed_fork,
    proposed_terminate,
)
from promptpotter.application.optimizers.potter.election import elect_on_pairings
from promptpotter.application.optimizers.potter.escalation import (
    EscalationReading,
    EscalationRule,
    Fire,
    L2EscalationTrigger,
    L3EscalationTrigger,
    LadderAsk,
    NextAction,
    PotterPhase,
    TransitionResult,
    as_read_by,
    ask_l2_escalation,
    bank_round,
    decide_escalation,
    decide_heal,
    l2_fired,
    l3_fired,
    rebase_request,
)
from promptpotter.application.optimizers.potter.knobs import (
    AdaptiveQueueKnobs,
    CellStrata,
    ElectionKnobs,
    EscalationKnobs,
    L1GenerateKnobs,
    TranscriptKnobs,
)
from promptpotter.application.optimizers.potter.l1 import (
    critique_facts,
    distil_critique,
    propose_l1_population,
    review_reading,
    yield_facts,
)
from promptpotter.application.optimizers.potter.records import (
    L1Layout,
    L1Readout,
    L2Memory,
    L3Memory,
    Ladder,
    Recombination,
)
from promptpotter.application.optimizers.potter.validators import l3_plan_breaches
from promptpotter.application.optimizers.race import PBestTest, Race
from promptpotter.domain.arms import Replied
from promptpotter.domain.bank import Sample
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.failures import OptimizerPromptParseError, ValidationReason
from promptpotter.domain.fork import Declined, RebaseRequest
from promptpotter.domain.opt_search_point import VariationMode
from promptpotter.domain.optimizer_state import Critique, StatePart
from promptpotter.domain.phase_acts import CountFact, SettingsFact, StepClosed, StepOpened, TextFact
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_schema import SCHEMA_RENAME_PARAM, NodeKind
from promptpotter.domain.pool import BlockPool, DemoPool, Pool
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.results_health import evidence_starved_node
from promptpotter.domain.round import OptimizerFact, Round
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.domain.scoring import CellSheet, GradedParts
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.stop import StopLoop
from promptpotter.domain.strict_model import StrictModel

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
        read = ctx.read(Lineage).line_reads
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


class L1Generate(LayoutNode, optimizer_contract.Proposer):
    name: str = "l1_generate"
    prompt_arity: ClassVar[PromptArity] = "each"
    proposes: ClassVar[optimizer_contract.Proposing] = "opens"
    variation_mode: ClassVar[VariationMode] = "llm"
    knobs: ClassVar[type[StrictModel]] = L1GenerateKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({L1Readout})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls, Children}
    # Every view member reads the pools through this draw (`NodeContext.drawn`), so L2 lays out what L1 is shown.
    draws: ClassVar[Mapping[type[Pool], Draw]] = MappingProxyType(
        {
            BlockPool: optimizer_contract.AccessKnob(L1GenerateKnobs, "block_access"),
            DemoPool: optimizer_contract.CountKnob(L1GenerateKnobs, "k_max"),
        }
    )
    response_model: ClassVar[type[BaseModel] | None] = L1GenerateOutput
    layout_spec: ClassVar[NodeLayoutSpec] = L1_GENERATE_LAYOUT
    priced_surface: ClassVar[Mapping[str, int]] = {"injections": len(injection_registry())}

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({AdaptiveQueue, Escalation, PairedElection})

    @property
    def lever_schemas(self) -> Mapping[str, dict[str, Any]]:
        """L2 steers this node's panels, so its one lever is its output schema's names, a closed map."""
        return {
            SCHEMA_RENAME_PARAM: {
                "type": "object",
                "description": SCHEMA_RENAME_INSTRUCTION,
                "properties": {f: {"type": "string"} for f in L1Variant.model_fields},
                "additionalProperties": False,
            }
        }

    def resolved_levers(self, declared: Mapping[str, Any]) -> dict[str, Any]:
        """Its steered layout, and its rename with each wire name stripped (empty renames none)."""
        laid = super().resolved_levers(declared)
        rename = declared.get(SCHEMA_RENAME_PARAM)
        if not isinstance(rename, Mapping):
            return laid if rename is None else {**laid, SCHEMA_RENAME_PARAM: rename}
        stripped = {f: w.strip() if isinstance(w, str) else w for f, w in rename.items()}
        return {**laid, SCHEMA_RENAME_PARAM: stripped} if stripped else laid

    def lever_refusals(self, declared: Mapping[str, Any]) -> list[str]:
        """A rename the emission and the parse twin cannot both apply, which would fail every parse."""
        rename = self.resolved_levers(declared).get(SCHEMA_RENAME_PARAM)
        if rename is None:
            return super().lever_refusals(declared)
        if not isinstance(rename, Mapping):
            return [f"{SCHEMA_RENAME_PARAM} is no field-to-name map"]
        fields = set(L1Variant.model_fields)
        holders: dict[str, list[str]] = {field: [field] for field in sorted(fields - set(rename))}
        refused: list[str] = []
        for field, wire in rename.items():
            if field not in fields:
                refused.append(f"{SCHEMA_RENAME_PARAM} renames {field!r}, no L1 variant field")
            elif not isinstance(wire, str) or not wire.isidentifier() or wire == field:
                refused.append(f"{SCHEMA_RENAME_PARAM} renames {field!r} to {wire!r}, no new identifier")
            else:
                holders.setdefault(wire, []).append(field)
        for wire, held in holders.items():
            if len(held) > 1:
                refused.append(f"{SCHEMA_RENAME_PARAM} names {wire!r} for {', '.join(map(repr, held))}")
        return [*super().lever_refusals(declared), *refused]

    def bounded_steer(self, knobs: StrictModel, steer: Mapping[str, Any]) -> dict[str, Any]:
        """L2's `n_variants`, capped at `n_variants_steer_cap` times the knob's."""
        held = cast("L1GenerateKnobs", knobs)
        if "n_variants" not in steer:
            return dict(steer)
        cap = held.n_variants * held.n_variants_steer_cap
        return {**steer, "n_variants": min(int(steer["n_variants"]), cap)}

    def arms(self, selected: SelectedOptimizer) -> int:
        knobs = selected.knobs_of(self.name, L1GenerateKnobs)
        # An unfired host writes no child.
        ladder = selected.knobs_of(selected.roster_one(Escalation), EscalationKnobs).escalation_ladder
        # The knob names the hosting member by its library name.
        hosted = knobs.recombination_host == L1Generate.name or ladder.fires_l2
        return knobs.n_variants + (knobs.recombine if hosted else 0)

    def opening(self, ctx: NodeContext, bench: optimizer_contract.RoundOpening) -> optimizer_contract.RoundOpening:
        knobs = ctx.knobs(L1GenerateKnobs)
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
            arms=knobs.n_variants + knobs.recombine,
            replayed=bench.replayed,
        )

    def round_facts(self, selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        # A roster with no L2 reads no L2 block.
        l2_row = next((n for n in selected.member_nodes if isinstance(selected.member(n), L2Context)), None)
        return [*yield_facts(closing.round), *review_facts(closing, selected.roster_one(L1Generate), l2_row)]

    async def propose(self, ctx: NodeContext, _proposals: Proposals) -> Proposals:
        return await propose_l1_population(ctx, self.layout_spec)


def review_facts(closing: ClosingRound, l1_row: str, l2_row: str | None) -> list[OptimizerFact]:
    """The review of the line's searched rounds through this close (`l1.py::review_reading`), each audit block read
    at its member's row: this round's behaviour checks, round 1's conformance verdict, and the line's stats as they
    stand here. The round carries the stats because each folds the line through it, so the last standing close is
    the cycle's reading at any stop or cut."""
    searched = [(rr, audit) for rr, audit in zip(closing.line, closing.audits, strict=True) if rr.round > 0]
    if not searched:
        return []
    rounds, audits = [rr for rr, _ in searched], [audit for _, audit in searched]
    review = review_reading(rounds, audits, context_object=framing_asks(closing.framing), l1_row=l1_row, l2_row=l2_row)
    facts = [check_fact(check) for check in review.checks[-1]]
    if closing.round.round == 1 and review.verdict is not None:
        facts.append(review_stat_fact("round_1_conformance", review.verdict))
    return [*facts, *(review_stat_fact(stat.name, stat) for stat in review.stats)]


def framing_asks(framing: TaskDecomposition) -> list[str]:
    """What the campaign's framing asks of the pipeline, each check's `context_object`."""
    asked = (framing.pipeline_purpose, framing.optimization_goals, framing.key_challenges)
    return [ask for ask in asked if ask.strip()]


def check_fact(check: CheckResult) -> OptimizerFact:
    """One behaviour check, scored and never gating: its value 1 where it passed, 0 where not, none where the
    round asked nothing of it."""
    mark = {True: "✓", False: "✗", None: "—"}[check.passed]
    value = None if check.passed is None else float(check.passed)
    return stat_fact(f"check_{check.check_id}", f"behaviour check {check.check_id}", f"{mark} {check.evidence}", value)


def review_stat_fact(key: str, stat: ReviewStat) -> OptimizerFact:
    """A stat of the review; NOT MEASURED (``None``) reads as a dash and serves no value."""
    if stat.value is None:
        return stat_fact(key, stat.name, "—", None)
    value = None if isinstance(stat.value, str) else float(stat.value)
    return stat_fact(key, stat.name, format(stat.value, stat.spec), value)


class PairedElection(optimizer_contract.Selector):
    name: str = "paired_election"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR
    knobs: ClassVar[type[StrictModel]] = ElectionKnobs
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Parts, Replay})

    def elects_on(self, selected: SelectedOptimizer, _graded: GradedParts) -> str:
        return selected.knobs_of(self.name, ElectionKnobs).elects_on

    def pools_parent(self, selected: SelectedOptimizer) -> bool:
        return selected.knobs_of(self.name, ElectionKnobs).pools_parent

    def admission(self, selected: SelectedOptimizer) -> float:
        return selected.knobs_of(self.name, ElectionKnobs).admission

    def covered(self, _selected: SelectedOptimizer, cells: CellSheet, adopted: Collection[str]) -> int:
        """The cells the adopted answered too: all its pairing can read (`election.py::covered`)."""
        return sum(1 for cell in cells if cells.scored(cell) and cell.key in adopted)

    def select(self, ctx: NodeContext, measured: MeasuredRound) -> Selection:
        return elect_on_pairings(ctx, measured)


class L1Critique(LayoutNode, optimizer_contract.Adapter):
    """The round's critique of the round before; a malformed response is re-run (`round.py::open_round`)."""

    name: str = "l1_critique"
    knobs: ClassVar[type[StrictModel]] = TranscriptKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({Critique})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls}
    response_model: ClassVar[type[BaseModel] | None] = L1CritiqueOutput
    layout_spec: ClassVar[NodeLayoutSpec] = L1_CRITIQUE_LAYOUT

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({AdaptiveQueue, Escalation, L1Generate, PairedElection})

    def round_facts(self, _selected: SelectedOptimizer, closing: ClosingRound) -> list[OptimizerFact]:
        return critique_facts(closing.round)

    async def adapt(self, ctx: NodeContext) -> None:
        ctx.emit(await distil_critique(ctx, ctx.row(L1Generate), self.layout_spec))


class L2Context(LayoutNode):
    name: str = "l2_context"
    layer_id: ClassVar[Literal["L2", "L3"]] = "L2"
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({L2Memory, Steer})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls, Progress}
    response_model: ClassVar[type[BaseModel] | None] = L2ContextOutput
    layout_spec: ClassVar[NodeLayoutSpec] = L2_CONTEXT_LAYOUT
    phase: ClassVar[OptimizerPhase] = OptimizerPhase(phase=PotterPhase.REFINE_STRATEGY, activity="refining strategy")
    steers: ClassVar[Mapping[type, frozenset[str]]] = {L1Generate: frozenset({"temperature", "n_variants", "layout"})}

    @property
    def consults(self) -> frozenset[type]:
        return frozenset({AdaptiveQueue, Escalation, L1Generate, PairedElection})

    def reply_model(self, view: PotterView) -> type[L2ContextOutput]:
        return build_l2_response_model(
            view.silent_l1_panels,
            view.recombination_offer(L2Context.name),
            terminating=view.terminate_offer is not None,
            forking=view.rebase_offered,
            stand_on=tuple(view.reelect_offer),
        )

    def parse(self, ctx: NodeContext, replied: Replied[L2ContextOutput]) -> TransitionResult:
        raw = replied.said
        steer, accepted, layout_result = l2_steer(raw, ctx.read(Calls).levers(ctx.row(L1Generate)))
        named = raw.recombinations if isinstance(raw, L2RecombiningOutput) else []
        return TransitionResult(
            rationale=raw.rationale,
            steer=steer,
            axis_targeted=raw.axis_targeted,
            l1_layout=accepted,
            l1_layout_refused=not layout_result.is_valid,
            l2_guard_breaches=list(layout_result.outcomes),
            fork_proposal=proposed_fork(raw),
            terminate_proposal=proposed_terminate(raw),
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
                    "guard_breaches": list(result.l2_guard_breaches),
                    "recombinations": result.recombinations,
                    "for_round": result.for_round if result.recombinations else None,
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
                "rule": TextFact(value=fire.cause),
                "L1 stalled rounds": CountFact(value=stalled),
                "parent fitness": ctx.read(Parent).fitness,
                "l1_overrides": SettingsFact(value=steered) if steered else None,
            },
        )

    def exit_act(self, ctx: NodeContext, result: TransitionResult) -> StepClosed:
        return StepClosed(
            facts={
                "param changes": CountFact(value=len(l1_overrides(ctx.slice(Steer), ctx.row(L1Generate)))),
                # An edit's whole layout, as the panels it places.
                "l1_layout panels": None
                if result.l1_layout is None
                else CountFact(value=len(result.l1_layout.all_placeholders())),
                "axis": TextFact(value=result.axis_targeted) if result.axis_targeted else None,
                "decided": TextFact(value=result.rationale),
            },
            audit=self.name,
        )


def l2_steer(
    raw: L2ContextOutput, levers: Mapping[str, Any]
) -> tuple[dict[str, Any], L1Layout | None, LayoutValidationResult]:
    """L2's steer onto `l1_generate` off its reply, on the *levers* its round laid; filtered here,
    since a landed steer rides every later fire, and its layout judged (`steered_layout`)."""
    steer: dict[str, Any] = {
        key: value
        for key, value in raw.l1_overrides.model_dump(exclude_none=True).items()
        if key in L2Context.steers[L1Generate]
    }
    layout, result = steered_layout(L1Generate.layout_spec, raw.l1_layout, levers)
    if layout is not None:
        # Whole, never the edit: a move lands relative to where each panel then sat.
        steer["layout"] = L1Generate.layout_spec.edit(layout)
    return steer, layout, result


class L3Plan(LayoutNode):
    name: str = "l3_plan"
    layer_id: ClassVar[Literal["L2", "L3"]] = "L3"
    reads: ClassVar[frozenset[type[StatePart]]] = VIEW_READS
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({L3Memory})
    sees: ClassVar[frozenset[type[CycleRead]]] = VIEW_SEES | {Calls, Progress}
    response_model: ClassVar[type[BaseModel] | None] = L3PlanOutput
    layout_spec: ClassVar[NodeLayoutSpec] = L3_PLAN_LAYOUT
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
        if control_alone(raw):
            return TransitionResult(
                rationale="", fork_proposal=proposed_fork(raw), terminate_proposal=proposed_terminate(raw)
            )
        failures = l3_plan_breaches(raw.plan, prior_plan=ctx.slice(L3Memory).plan)
        return TransitionResult(
            rationale=raw.rationale,
            plan=raw.plan,
            l3_note=raw.note,
            l3_guard_breaches=failures,
            fork_proposal=proposed_fork(raw),
            terminate_proposal=proposed_terminate(raw),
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
                "rule": TextFact(value=fire.cause),
                "L2 stalled rounds": None if fire.heal else CountFact(value=fire.ask.l2.stall_count),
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
    generate = ctx.row(L1Generate)
    view = PotterView(ctx, as_read_by(ctx.slice(Ladder), fire.ask), generate, layer.layout_spec)
    calls = ctx.read(Calls)
    filled = DispatchHub.fill(calls.prompt(), view)
    try:
        result = layer.parse(ctx, await calls.answer(layer.reply_model(view), filled))
    except OptimizerPromptParseError as parse_err:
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
    proposal = result.fork_proposal
    fork = None if proposal is None else rebase_request(ctx, layer.layer_id, proposal, view.reelect_offer, generate)
    closed = layer.exit_act(ctx, result)
    if isinstance(fork, Declined):
        assert proposal is not None
        # The step's own record names the proposal and why no node took it; the readout prints it.
        declined = TextFact(value=f"{proposal.reason} — {fork.text}")
        closed = StepClosed(facts={**closed.facts, "fork declined": declined}, audit=closed.audit)
    ctx.read(Progress).phase(layer.phase.phase, "exit", closed)
    return result, fork


async def _fire_layer[L: (L2Context, L3Plan)](ctx: NodeContext, fired: type[L], fire: Fire) -> TransitionResult | None:
    """The ladder is the controller's: it banks the fire once the layer landed, before the
    layer-control channel, where terminate outranks rebase."""
    layer, layer_ctx = ctx.fire(fired)
    landed = await _run_transition(layer, layer_ctx, fire)
    if landed is None:
        return None
    result, fork = landed
    ctx.put(layer.record(ctx.slice(Ladder), fire))
    # Present only where the reply schema offered it (`PotterView.terminate_offer`); never a
    # stand-in reason: a blank stop is not a decision.
    if result.terminate_proposal is not None and (reason := result.terminate_proposal.reason.strip()):
        raise StopLoop(StopReason.OPTIMIZER_ABORT, detail=f"{layer.layer_id}: {reason}")
    if isinstance(fork, RebaseRequest):
        # The runner words its stop once the fork is cut (`bench/fork.py::rebased_detail`).
        raise StopLoop(StopReason.REBASED, fork=fork)
    return result


class Escalation(optimizer_contract.Controller):
    name: str = "escalation"
    kind: ClassVar[NodeKind] = NodeKind.CONTROLLER
    knobs: ClassVar[type[StrictModel]] = EscalationKnobs
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset({L1Readout, Ladder})
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset({Ladder})
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Ruler, Bounds, Replay})
    fires: ClassVar[frozenset[type]] = frozenset({L2Context, L3Plan})
    priced_surface: ClassVar[Mapping[str, int]] = {"escalation_rules": len(EscalationRule)}

    def limits(self, selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        esc = selected.knobs_of(self.name, EscalationKnobs)
        patiences = [
            ("l1_patience", "L1 patience", esc.l1_patience),
            ("l2_patience", "L2 patience", esc.l2_patience),
            ("l3_patience", "L3 patience", esc.l3_patience),
        ]
        return tuple(
            OptimizerLimit(node=self.name, knob=knob, label=label, value=value, integer=True)
            for knob, label, value in patiences
        )

    def bank_round(self, ctx: NodeContext, round_result: Round) -> str | None:
        knobs = ctx.knobs(EscalationKnobs)
        ladder = bank_round(ctx.slice(Ladder), round_result.election.stall)
        event = decide_escalation(
            l1_stall_count=ladder.l1_stall_count,
            l1_patience=knobs.l1_patience,
            escalation_ladder=knobs.escalation_ladder,
            # Structural, not a stall: heals L2 now instead of burning l1_patience rounds.
            l1_mandatory_breach=any(
                vf.reason == ValidationReason.DROPPED_MANDATORY_PLACEHOLDER
                for arm in round_result.proposed.values()
                for vf in arm.validation_failures
            ),
            # The same structural fault with an empty panel, so it rides `l1_parse_failure`.
            l1_zero_candidates=(ctx.recall(L1Readout, round_result.round).l1_parse_failure is not None),
            # The stamped grade's own rates, so routing and verdict cannot diverge.
            evidence_starved=(evidence_starved_node(round_result.health.node_failure_rates) is not None),
        )
        ctx.put(ladder)
        return event.rule if event.next_action == NextAction.FIRE_L2 else None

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

        breaches: list[str] = []
        if ask.next_action == NextAction.FIRE_L2:
            result = await _fire_layer(ctx, L2Context, Fire(cause, ask))
            refused = result is not None and result.l1_layout_refused
            heal = decide_heal(opt.escalation_ladder, l1_layout_refused=refused)
            if heal.next_action is not NextAction.FIRE_L3:
                return
            assert result is not None
            fire = Fire(heal.rule, LadderAsk.held(ctx.slice(Ladder)))
            breaches = [o.validator_id for o in result.l2_guard_breaches]
        elif ask.next_action is NextAction.CONTINUE:
            return
        else:
            fire = Fire(EscalationRule.L2_PATIENCE_SPENT, ask)

        reading = EscalationReading.read(fire.ask.l3, patience=opt.l3_patience, rule=fire.cause)
        fires = fire.ask.next_action == NextAction.FIRE_L3
        replay.decide(L3EscalationTrigger(reading=reading, heal=fire.heal, l2_guard_breaches=breaches), fires)
        if fires:
            await _fire_layer(ctx, L3Plan, fire)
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
