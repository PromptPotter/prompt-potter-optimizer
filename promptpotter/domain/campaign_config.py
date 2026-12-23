import functools
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Any, ClassVar, Literal, cast, get_args

from pydantic import BaseModel, Field, model_validator

from promptpotter.domain.arm_reading import DisplayMetric
from promptpotter.domain.arms import ArmState, Cut, Measured, Measuring, Proposed
from promptpotter.domain.bench import BenchTrigger, DatasetSplit
from promptpotter.domain.campaign import DeterminismClamp, StoppingRule
from promptpotter.domain.cell_rows import HardSampleOrder
from promptpotter.domain.fork import ConfigOverrides
from promptpotter.domain.judges import JudgeSpec
from promptpotter.domain.layer_fold import Folded, Lay, Layer, ScopedBy, fold_layers, laid_by, rules_of, wire_value
from promptpotter.domain.opt_search_point import NodePrompt
from promptpotter.domain.phase_acts import Coupling
from promptpotter.domain.pipeline_overlay import steers_disallowed_model
from promptpotter.domain.pipeline_params import (
    NODES_PATH,
    NodeCall,
    OperatorCall,
    PipelineParams,
    laid_calls,
    lay_nodes,
)
from promptpotter.domain.pipeline_schema import (
    ManifestNodeOverlay,
    NodeSearchNarrowing,
    ParamLayer,
    PipelineSchema,
    narrowing_of,
    running_only,
)
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.domain.records.run_wiring import BoundValue, EvaluatorBoundRecord, ResolvedRunRecord
from promptpotter.domain.round_ending import NotSeparatedStall
from promptpotter.domain.scoring import MAX_PASS_ROWS, GradedParts
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.errors import OperatorInputError

GateMode = Literal["strict", "off"]
ArmGateMode = Literal["off", "review", "author"]
# A scoring formula: the shipped datasets' longest is 59 characters.
_Formula = Annotated[str, Field(max_length=2048)]


class Estimand(StrEnum):
    """The statistical quantity a knob moves. **Declaration order IS presentation order** — the
    CLI config map and the webapp panel iterate this enum; never copy members into an ordering tuple."""

    SELECTION = "selection"
    DIFFICULTY = "difficulty"
    DISCRIMINATION = "discrimination"
    ABILITY = "ability"
    GATE = "gate"
    STOPPING = "stopping"
    CONTROLLER = "controller"
    SEARCH = "search"
    SPEND = "spend"
    DISPLAY = "display"


@dataclass(frozen=True, init=False)
class Knob:
    """``Annotated`` metadata declaring a knob; a field carrying one is a LEAF whatever its shape."""

    estimands: tuple[Estimand, ...]

    def __init__(self, *estimands: Estimand) -> None:
        object.__setattr__(self, "estimands", estimands)


class LivesConfig(StrictModel):
    """Improvement-banked round budget: banks a life each round that promotes an arm, loses one
    each round that does not. ``budget.rounds`` and spend stay the ceilings."""

    start: Annotated[int, Knob(Estimand.STOPPING, Estimand.SPEND)] = Field(
        ge=1, description="Lives a run starts with (a fully-stalling run does exactly this many rounds)."
    )
    cap: Annotated[int, Knob(Estimand.STOPPING, Estimand.SPEND)] = Field(
        ge=1, description="Bank ceiling — lives never exceed this no matter how long the improving streak runs."
    )

    @property
    def bank(self) -> tuple[int, int]:
        """``(start, cap)``, as ``domain/run_standing.py::stalls_left`` folds it."""
        return (self.start, self.cap)


class CallTarget(FrozenModel):
    """Where an optimizer's llm calls go: the provider and the model it serves."""

    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)


class OptimizationConfig(StrictModel):
    """The bench's own loop config, plus which optimizer runs and its overlay. An optimizer's knobs
    are its nodes' ``config`` in its manifest, never fields here."""

    optimizer: Annotated[str, Knob(Estimand.SEARCH)] = Field(
        min_length=1,
        description=(
            "The optimizer manifest this campaign runs — a directory under ``promptpotter/assets/optimizers/``. Every "
            "entry point selects it here; nothing selects it install-wide."
        ),
    )
    nodes: Annotated[dict[str, ManifestNodeOverlay], Knob(Estimand.SEARCH), ScopedBy("optimizer")] = Field(
        default_factory=dict,
        description=(
            "This campaign's overlay on the selected manifest, keyed by node name — ``{node: {config: {...}}}``, the "
            "shape a target pipeline's overlay takes. An optimizer's knobs and a paper's configuration ride here; each "
            "node validates its own knobs when the optimizer is selected."
        ),
    )
    call_target: Annotated[CallTarget, Knob(Estimand.SEARCH)] = Field(
        description=(
            "The provider and model every llm node of the optimizer calls, laid under each "
            "node's own ``config``: a node its manifest or ``nodes`` routes elsewhere keeps it."
        )
    )

    # Bound to the run: ``lives_no_headroom`` reads the budget it runs under, a run's own
    # (`Session.run_budget`), else the one it declares.
    couplings: ClassVar[tuple[Coupling, ...]] = (
        Coupling(
            name="fatal_fastpath_needs_degradation",
            knobs=("degradation_fatal_fastpath", "degradation_threshold"),
            relation="The fatal fast-path only runs while the degradation check is armed (degradation_threshold > 0).",
            consequence=(
                "degradation_fatal_fastpath is ON but degradation_threshold is 0, so the "
                "degradation check is disarmed and the fast-path never fires."
            ),
            severity="inert",
            predicate=lambda o, _: o.degradation_fatal_fastpath and o.degradation_threshold == 0,
        ),
        Coupling(
            name="lives_no_headroom",
            knobs=("lives.start", "budget"),
            relation="lives stops a stalling run early, but only when the bank can empty before the calendar cap does.",
            consequence=(
                "lives.start ≥ budget.rounds, so hearts can never run out first: the run stops on the calendar. Lower "
                "lives.start to brake a stalling run early, or raise budget.rounds to give it room."
            ),
            severity="inert",
            predicate=lambda o, f: (
                o.lives is not None
                and f.budget is not None
                and f.budget.rounds is not None
                and o.lives.start >= f.budget.rounds
            ),
        ),
    )

    arm_gate: Annotated[ArmGateMode, Knob(Estimand.GATE)] = Field(
        description=(
            "Hold every round, before any arm is measured, until the operator answers with the arms it measures "
            "(`submit-arms`). ``off`` (default) never holds. ``review``: the proposers run, their proposals are "
            "drafts, and the operator keeps any of them by index, adds arms of their own, or both. ``author``: no "
            "proposer runs and every arm is the operator's. An arm of theirs is an edit of the round's parent — prompt "
            "fields, a pipeline overlay — and is measured and elected like any other. The hold has no deadline; a "
            "pause ends it resumably, and a resume holds again unless an answer was already banked."
        )
    )

    budget: Annotated[Budget, Knob(Estimand.SPEND)] = Field(
        description=(
            "The campaign's own layer of the run's budget. ``usd`` / ``tokens`` bound the CAMPAIGN's cumulative spend "
            "(optimizer + backend), shared by its live cycles and checked at the next boundary; ``rounds`` caps one "
            "cycle's closed rounds after the origin (0 measures the origin and stops; ``unbounded`` leaves only "
            "``HARD_CAP_ARMS``); ``wall_clock_s`` bounds one launch, cutting a remote cell still open at its edge. A "
            "fork start, a standing ``set-limits`` and a launch flag each lay over it axis by axis, and the account "
            "admits the result whole or refuses the launch. An ``unbounded`` axis lifts; a null one clears. ``tokens`` "
            "is unset by default: a token is worth a different amount on every route, so set it only where a backend "
            "bills but reports no cost (``unpriced_tokens`` on the dashboard is the tell)."
        )
    )
    lives: LivesConfig | None = Field(
        None,
        description=(
            "Opt-in improvement-banked round budget ('hearts'), under any optimizer: +1 life per round whose stall "
            "`resets` (`Election.stall`), -1 per round it `counts`, banked up to ``cap``, and the run stops "
            "``lives_exhausted`` at 0. A round no arm of which reached the election banks nothing. ``None`` → "
            "``budget.rounds`` governs. It still caps from above, so a lives run wanting the full bank sets ``budget: "
            "{rounds: unbounded}``."
        ),
    )
    halt_at_fitness: Annotated[float | None, Knob(Estimand.STOPPING)] = Field(
        None,
        ge=0.0,
        le=1.0,
        description=(
            "Stop ``target_hit`` once the declared pick's level over the origin, on the origin's "
            "panel, reaches this at its paired interval's lower bound. ``None`` → no such stop. Refused on an arm of a head-to-head, which stops only on its "
            "record's rule."
        ),
    )
    not_separated_stall: Annotated[NotSeparatedStall, Knob(Estimand.STOPPING)] = Field(
        description=(
            "What a crown its round's draw does not separate from the adopted (its lift's interval spans zero, "
            "`RoundAdvance.NOT_SEPARATED`) does to the stall clock L1 patience, `rounds_without_advance` and the life "
            "bank read, for every optimizer: ``counts`` as a stall (under ``lives``, a life spent), ``resets`` it as "
            "an advance does (a life banked), or ``skips`` it. A crown is each selector's own; the bench re-judges "
            "none."
        )
    )
    degradation_threshold: Annotated[float, Knob(Estimand.STOPPING)] = Field(ge=0.0, le=1.0)
    degradation_fatal_fastpath: Annotated[bool, Knob(Estimand.STOPPING)] = Field(
        description=(
            "End a candidate at the first FATAL sample (a backend 4xx, content-filtered, structurally broken) without "
            "spending the rest of its budget. Active while the degradation check runs (`degradation_threshold` > 0); "
            "the rate-based check stays governed by that threshold. The bench's, run on every optimizer's arms."
        )
    )
    elimination_n_min: Annotated[int, Knob(Estimand.STOPPING, Estimand.ABILITY, Estimand.DIFFICULTY)] = Field(
        description="Minimum distinct samples before θ is read as ability: the δ ruler stays flat below it, and no "
        "eliminator cuts an arm (nor a selector crowns one) on fewer — the floor on n for a posterior to be meaningful."
    )

    panel_gate: Annotated[GateMode, Knob(Estimand.GATE)] = Field(
        description=(
            "Halt at the end of a round whose electable candidates carry HOLES — cells the loop attempted and got no "
            "measurement back from, or a spend or token ceiling left unbought — instead of electing a winner from a "
            "comparison whose arms ran different cell sets. ``strict`` (default) halts on any hole; ``off`` disarms, "
            "and a selector that can elect on a cut panel then does. The halt is resumable and the round is not "
            "persisted, so a ``start-run`` re-runs it once the bound that cut the cells has room: the cached "
            "candidates replay, the missing cells are re-measured, and the round decides on a complete panel. A PoBB "
            "elimination is NOT a hole (a rule stopped that arm on evidence) and neither is a classifier-deprecated "
            "sample."
        )
    )

    origin_gate: Annotated[GateMode, Knob(Estimand.GATE)] = Field(
        description=(
            "Halt after round 0 when the origin's degradation verdict is non-healthy, instead of optimizing against a "
            "broken floor — the common failure while bringing up a new connector. ``strict`` (default) halts on "
            "``critical`` or ``degraded``; ``off`` disarms the gate. Resuming re-measures the cells the origin lost "
            "and grades it again; an origin still unhealthy when resumed proceeds into the search."
        )
    )

    determinism: Annotated[DeterminismClamp | None, Knob(Estimand.SEARCH)] = Field(
        None,
        description=(
            "Pin the optimizer's decoding and its route so a re-run reproduces this campaign's trajectory and can name "
            "the host that produced each number. `None` (default) → every node runs at its own file settings and the "
            "gateway routes per call. An L4 inner cell is one caller among the rest: its panel's `inner_campaign` lays "
            "it as any campaign block does."
        ),
    )

    @property
    def stopping(self) -> StoppingRule:
        return StoppingRule(lives=None if self.lives is None else self.lives.model_dump(mode="json"))


class CampaignConfig(StrictModel):
    sp_budget_origin: Annotated[int, Knob(Estimand.SELECTION)] = Field(
        ge=1,
        le=MAX_PASS_ROWS,
        description="Origin eval budget — how many bank samples the origin (C0) is scored on at check-in. The bench's, "
        "whatever the optimizer: a round's own panel is its sampler's knob. Wide because origin breadth is the one "
        "breadth that is nearly free: θ_origin is the term EVERY delta subtracts, and its rows are content-addressed "
        "cache replayed into every candidate arm, fork and resume — paid once per config. Candidate breadth is paid "
        "per candidate, per round. Every comparison downstream is matched by sample key or θ-space, so an origin "
        "scored on a superset stays like-for-like. A bank smaller than this scores on the whole bank (`sample_dataset` "
        "is a prefix slice) — not an error.",
    )
    origin_panel_cells: Annotated[int | None, Knob(Estimand.SPEND)] = Field(
        None,
        ge=0,
        le=MAX_PASS_ROWS,
        description="How many of each benchmark's cells the origin panel holds — the fixed set every pick is read "
        "against C0 on, each member of the best-so-far line bought the cells of it its walks lack. It is cut from "
        "the cells the origin's "
        "own round measured, so it may not exceed ``sp_budget_origin``. Unset holds as many as a round after the "
        "first walks; 0 buys and reads nothing. A monitor's size: it decides nothing a run elects, so it is no part "
        "of a cycle's measured address.",
    )
    origin_replicates: Annotated[int | None, Knob(Estimand.SPEND)] = Field(
        None,
        ge=2,
        description="The noise floor: once round 0 closes, the origin is re-scored this many "
        "times fresh on the rows it recorded, and the spread of those composites is served "
        "beside the recorded level as the run's own run-to-run noise. Each replicate pays a "
        "call per row; the loop decides nothing on it. Unset sends no replicate.",
    )
    exclude_nodes: Annotated[list[str], Knob(Estimand.SEARCH)] = Field(default_factory=list)
    task_framing: Annotated[Literal["committed", "off"], Knob(Estimand.SEARCH)] = Field(
        description="Which task framing every target render splices in. `committed` (default) runs under the front "
        "matter of the dataset's `task.md`, which the first mint decomposes from its body when none is committed yet. "
        "`off` runs UNFRAMED on purpose — the ablation arm — even where framing exists, and the campaign manifest "
        "keeps the delta, so the result never reads as a framed one."
    )
    pipeline_overlay: Annotated[dict[str, Annotated[OperatorCall, Lay.CALL]], Knob(Estimand.SEARCH)] = Field(
        default_factory=dict
    )
    optimizer_narrowing: Annotated[dict[str, NodeSearchNarrowing], Knob(Estimand.SEARCH)] = Field(
        default_factory=dict,
        description="Per-node declaration over the dataset's optimizer search space — the per-campaign param-lock + "
        "value-space lever beside `exclude_nodes` (whole node). `provider`/`route_order` are always locked. "
        "**`param_keys` SUBSETS the config axes, `prompt_fields_held` holds the prompt fields it names, and "
        "`param_allowed_values` REPLACES** (`PipelineSchema.narrow`, applied at pipeline setup): a campaign may only "
        "close axes the dataset opened, but the value space is its own statement — which is what lets an operator ADD "
        "a model or a reasoning rung no `dataset.yaml::pipeline` on disk carries. `param_allowed_values['model']` is "
        "also the ONE permitted model set: what the optimizer may pick, and what a human fork may steer to without "
        "tainting the branch. A steer outside it is a `campaign.babysit` act — warned + its cells capped at B (`steer_verdict`, "
        "asked when a fork's start is parsed). Nothing declared for a node = nothing sanctioned there, the restrictive "
        "default.",
    )
    evaluator: Annotated[dict[str, _Formula], Knob(Estimand.GATE)] = Field(
        description="The campaign's evaluator: one map of named parts, each an expression over a cell's bindings and "
        "the parts it names, compiled once per run. `graded_parts` names which part plays each role."
    )
    graded_parts: Annotated[GradedParts, Knob(Estimand.GATE)] = Field(
        description="Which evaluator part each role reads: `fitness` (a cell's score, a number per cell), "
        "`composite` (what selection ranks) and `hit` (a cell's 0/1 hit)."
    )
    judges: Annotated[dict[str, JudgeSpec], Knob(Estimand.GATE)] = Field(
        default_factory=dict,
        description="LLM-as-judge graders for datasets whose answer is free text, where no deterministic matcher can "
        "grade a cell. Each value names a registered judge (`promptpotter.judges`) and the models to run it on; its "
        "verdict is banked as a per-sample observation the `evaluator`'s parts read. **The KEY is the name a part "
        "reads, not the judge's name** — so one cell can carry several graded terms, which is what a multi-step schema "
        "(retrieve -> ground -> answer) is, and two terms may run the same rubric on different models without one "
        "verdict landing on top of the other. Declaration order is the step order. Swapping a judge invalidates every "
        "verdict taken under the old one, so a resume must run divergence detection rather than carry them forward. "
        "**Their models are declared here and inherited from nowhere** — not from the permitted model set, not from "
        "the pipeline's node config, not from the optimizer's own LLMs. A judge is a ruler, and a ruler that moved "
        "with whatever the search was last steered to would not be one.",
    )
    display_metric: Annotated[DisplayMetric, Knob(Estimand.DISPLAY)] = Field(
        description="Which fitness number the operator's round and candidate views display first (lineage node value, "
        "Best tile, sidebar). DISPLAY config, not search state — the optimizer's selector decides on its own "
        "objective, and the campaign's headline is the bench score; this only picks the number the human READS, "
        "client-overridable per session. `ability` shows θ where the selector stamps one, and fitness where it stamps "
        "none; under a per-round resubset fitness is subset-relative, so `ability` leads. Rides the "
        "`composite_formula` serve path to `dashboard.json::display_metric`; never on `OptSearchPoint`."
    )
    hard_sample_order: Annotated[HardSampleOrder, Knob(Estimand.DISPLAY)] = Field(
        description="Which key ranks the hard-sample leaderboard — the heatmap, the table and the `readout.log` "
        "heatmap, which all read ONE served rank. `info_gain` sorts by the queue mechanism's acquisition score "
        "(`pick_value`: decision-information gain + δ learning gain) read on the cycle's ruler at the frontier's "
        "stamped ability, contested-at-the-frontier samples first; `difficulty` sorts by the ruler's δ_s alone, "
        "hardest first, and is what a scope with no stamped ability (dataset scope) is served whatever this says. "
        "DISPLAY config: it picks the order the human READS and never what the engine scores, which is "
        "the round's draw (`AdaptiveQueue.draw`). Client-overridable per session, like `display_metric`."
    )
    dataset_split: Annotated[DatasetSplit, Knob(Estimand.SELECTION)] = Field(
        description="How run init partitions the bank into the search split every optimizer draw "
        "reads, the held-out bench set the headline is scored on, a demo pool, and a validation set no "
        "optimizer draws from. The zero split holds out only the rows the bank declares `held_out`."
    )
    run_seed: Annotated[int, Knob(Estimand.SELECTION)] = Field(
        description="The run's one seed. It seeds which rows fall where and the order the search pool reads in: each "
        "row ranks by this and its content (`Sample.key`), never its slot, so a reordered bank holds out the same rows "
        "and reads them in the same order; it keys every draw the optimizer makes (`Cycle.rng`). An L4 seat seeds its "
        "solver node from it too."
    )
    bench_trigger: Annotated[BenchTrigger, Knob(Estimand.SPEND)] = Field(
        description="When the line's bench passes are sent — each a cell per bench row, the ranked "
        "`dataset_split.bench` and every bench-only row the bank declares. `manual` (default): a launch sends none and "
        "sets nothing aside for one; the operator asks for the headline (`held-out`), which grades the origin and the "
        "selection as they then stand. `at_end`: the origin's pass at launch, its price set aside under the ceiling, "
        "and the selection's once the run ends. `every_adoption`: as `at_end`, and the end grades every selection the "
        "line adopted, one pass each, so the line's held-out curve reads. No round is graded on the bench, so no "
        "selection reads the test set. An arm of a head-to-head is minted `at_end` where this says `manual`: its "
        "comparison is the bench score."
    )

    optimization: OptimizationConfig

    @model_validator(mode="after")
    def _excluded_nodes_unconfigured(self) -> CampaignConfig:
        if dropped := set(self.exclude_nodes) & {*self.optimizer_narrowing, *self.pipeline_overlay}:
            raise ValueError(f"exclude_nodes drops {sorted(dropped)}, which a narrowing or overlay sets")
        return self

    @model_validator(mode="after")
    def _origin_measures_its_panel(self) -> CampaignConfig:
        if (cells := self.origin_panel_cells) is not None and cells > self.sp_budget_origin:
            raise ValueError(
                f"origin_panel_cells {cells} exceeds sp_budget_origin {self.sp_budget_origin}: "
                "the panel is cut from the cells the origin's round measures"
            )
        return self

    def overlaid[N: str](self, *layers: Layer[N]) -> CampaignConfig:
        """*layers* laid over the keys this config's own layers set."""
        under: Folded[N] = Folded(self.model_dump(mode="json", exclude_unset=True))
        laid = fold_layers(CAMPAIGN_RULE, layers, under=under)
        return CampaignConfig.model_validate(laid.document)


# Every campaign document's rule, a partial's included: `CampaignConfig`'s declared per key.
CAMPAIGN_RULE = rules_of(CampaignConfig)


def refuse_code_defaults(root: type[BaseModel]) -> None:
    """A knob anywhere in *root*'s tree defaults in `defaults.yaml` or nowhere: a code default, a
    factory's value included, would be a second source for one number. Only an absence passes."""
    if defaulted := sorted(
        f"{model.__name__}.{name}"
        for model in _nested_models(root, {})
        for name, field in model.model_fields.items()
        if not field.is_required()
        and field.get_default(call_default_factory=True, validated_data={}) not in (None, [], {})
    ):
        raise RuntimeError(f"{defaulted} default in code: `defaults.yaml` is a knob's one default.")


def _nested_models(annotation: object, seen: dict[type[BaseModel], None]) -> dict[type[BaseModel], None]:
    annotation = getattr(annotation, "__value__", annotation)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        if annotation not in seen:
            seen[annotation] = None
            for field in annotation.model_fields.values():
                _nested_models(field.annotation, seen)
    else:
        for arg in get_args(annotation):
            _nested_models(arg, seen)
    return seen


refuse_code_defaults(CampaignConfig)


def start_layer(overrides: ConfigOverrides) -> Layer[str]:
    """A fork's delta: an ``evaluator`` mapping is laid part by part, as the ``evaluator:<name>=<expression>`` lens."""
    return Layer("start", _started(overrides))


def _started(overrides: ConfigOverrides) -> dict[str, Any]:
    optimization: dict[str, Any] = {}
    if overrides.budget.named:
        optimization["budget"] = overrides.budget.model_dump(mode="json", exclude_unset=True)
    if overrides.nodes:
        optimization["nodes"] = {n: o.model_dump(mode="json") for n, o in overrides.nodes.items()}
    patch: dict[str, Any] = {"optimization": optimization} if optimization else {}
    if overrides.evaluator:
        patch["evaluator"] = overrides.evaluator
    return patch


class LaidSpan(FrozenModel):
    """One ledger of a cycle's chain: its own start as asked, and the ``rows=origin`` values it bound. A fork's start
    is laid over what its cut read: the mint's own (*cut*) and its parent's span as it stood then (*candidate*, the
    arm the ask named; *declared*, the pipeline its chain recorded)."""

    start: CycleStart | None
    bound: EvaluatorBoundRecord | None = None
    cut: CutRead | None = None
    candidate: ArmState | None = None
    declared: PipelineSchema | None = None

    @classmethod
    def at_cut(
        cls, start: CycleStart, cut: CutRead, candidate: ArmState | None, resolved: ResolvedRunRecord | None
    ) -> LaidSpan:
        """A fork's *start* over what its *cut* read, *candidate* and its chain's *resolved* run as they stood then:
        the pipeline that run declared is read only where the start lays a value or the candidate walked."""
        declared = None
        if resolved is not None and (start.laid or not isinstance(candidate, Proposed | None)):
            declared = resolved.read.declared_schema()
        return cls(start=start, cut=cut, candidate=candidate, declared=declared)

    @property
    def walked(self) -> Measuring | Cut | Measured | None:
        """Its named candidate, where it ran a config of its own: a proposal never did."""
        return None if isinstance(self.candidate, Proposed) else self.candidate

    @property
    def origin_prompts(self) -> dict[str, NodePrompt]:
        """C0's prompts as the start states them, over its named candidate's."""
        if self.start is None:
            return {}
        return {**(self.candidate.individual.prompts if self.candidate else {}), **self.start.origin_prompts}

    @functools.cached_property
    def typed(self) -> dict[str, NodeCall]:
        """Each value the start sets, in its param's declared type, as every door sends it
        (`layer_fold.py::wire_value`)."""
        typed: dict[str, NodeCall] = {}
        for node, cfg in (self.start.laid if self.start is not None else {}).items():
            assert self.declared is not None, "a start that steers is laid on the pipeline its chain declared"
            declared = self.declared.get_node(node)
            if declared is None:
                names = ", ".join(n.name for n in self.declared.declared_nodes) or "(none)"
                raise OperatorInputError(f"payload.start steers no node called {node!r}; nodes: {names}")
            params: dict[str, object] = {}
            for param, value in cfg.items():
                kind = declared.param_types.get(param)
                if kind is None:
                    known = ", ".join(sorted(declared.param_types)) or "(none)"
                    raise OperatorInputError(f"payload.start: {node!r} carries no {param!r}; params: {known}")
                if isinstance(value, str):
                    try:
                        value = wire_value(value, text=kind == "string")
                    except ValueError as exc:
                        raise OperatorInputError(
                            f"payload.start steers {node}.{param}, declared {kind}: {exc}"
                        ) from None
                params[param] = value
            typed[node] = OperatorInputError.validating(NodeCall, params, under=("start", "pipeline_overlay", node))
        return typed

    @functools.cached_property
    def narrowing(self) -> dict[str, NodeSearchNarrowing]:
        """The rows the ask drew, frozen on the rows its cut was served; a value it sets outside them refuses."""
        if self.start is None or not self.start.node_narrowing:
            return {}
        rows = self.cut.rows if self.cut is not None else {}
        try:
            narrowing = {n: narrowing_of(rows.get(n, []), asked) for n, asked in self.start.node_narrowing.items()}
        except ValueError as exc:
            raise OperatorInputError(f"payload.start.node_narrowing invalid: {exc}") from exc
        for node, call in self.typed.items():
            allowed = narrowing[node].param_allowed_values if node in narrowing else {}
            for param, value in call.laid_keys().items():
                if param in allowed and str(value) not in allowed[param]:
                    raise OperatorInputError(
                        f"payload.start steers {node}.{param}={value!r} outside its own node_narrowing {allowed[param]}"
                    )
        return narrowing

    @functools.cached_property
    def runs(self) -> dict[str, dict[str, Any]]:
        """Each node's config the start itself lays: its named candidate's documents, where it walked, under the edit."""
        if self.start is None:
            return {}
        documents = PipelineParams.model_validate(walked.resolved_params).laid_nodes if (walked := self.walked) else {}
        return lay_nodes(documents, self.start.cleared, laid_calls(self.typed))

    def over(self, held: Mapping[str, Mapping[str, object]]) -> dict[str, dict[str, object]]:
        """*held*, the node documents its line's starts laid, under this start: a named candidate's documents stand
        whole over them, their cleared keys showing the layer below; an edit naming none patches *held* itself."""
        if self.start is None:
            return {node: dict(cfg) for node, cfg in held.items()}
        if self.walked is not None:
            return lay_nodes(held, self.runs)
        return lay_nodes(held, self.start.cleared, laid_calls(self.typed))

    def _narrowed(self, held: Mapping[str, object]) -> dict[str, object]:
        """Its narrowing with each value it runs declared at the head of what *held*'s nodes permit: without it the
        fork runs ``model=X`` beside a permitted set that excludes X."""
        declared = dict(self.narrowing)
        permitted = self._permitted(held) if self.runs else {}
        for node, cfg in self.runs.items():
            listed = permitted.get(node, {})
            own = declared.get(node)
            values = dict(own.param_allowed_values) if own else {}
            for param, value in cfg.items():
                if param in values or (param != "model" and param not in listed):
                    continue
                steered = str(value)
                values[param] = [steered, *(v for v in listed.get(param) or () if v != steered)]
            if values:
                declared[node] = (own or NodeSearchNarrowing()).model_copy(update={"param_allowed_values": values})
        # A typed narrowing's unset part narrows nothing here: laid null, it would clear the fold's.
        return {"optimizer_narrowing": {n: v.model_dump(mode="json", exclude_none=True) for n, v in declared.items()}}

    def _permitted(self, held: Mapping[str, object]) -> dict[str, dict[str, list[str]]]:
        """What each node permits under *held*, the config its parent's line laid."""
        assert self.declared is not None, "a start that runs a node's config is laid on the pipeline its chain declared"
        narrowed = cast("Mapping[str, object]", held.get("optimizer_narrowing") or {})
        below = {n: NodeSearchNarrowing.model_validate(v) for n, v in narrowed.items()}
        excluded = cast("Iterable[str]", held.get("exclude_nodes") or ())
        schema = running_only(self.declared, exclude=excluded).narrow(below)
        return {n.name: dict(n.param_allowed_values) for n in schema.declared_nodes if n.param_allowed_values}

    def layers(self) -> list[Layer[str]]:
        layers: list[Layer[str]] = []
        if (start := self.start) is not None:
            overrides = start.config_overrides
            if self.cut is not None and self.cut.rounds is not None:
                # A rounds axis the ask names wins, ``0`` and a lift included.
                capped = Budget(rounds=self.cut.rounds).over(overrides.budget)
                overrides = overrides.model_copy(update={"budget": capped})
            layers += [start_layer(overrides), Layer("start", self._narrowed)]
        return layers


def is_node_knob(path: tuple[str, ...]) -> bool:
    """An optimizer node's config key (`pipeline_params.py::node_config_path`)."""
    return len(path) == 5 and path[:2] == NODES_PATH


class CycleConfig(FrozenModel):
    """What one cycle runs: its chain's spans laid in order over the declaration, each child's over
    its parent's, so no reader lays a part of one again. Built by ``laid`` alone."""

    config: CampaignConfig
    # One per ledger of the cycle's chain, its root's first and its own last.
    spans: tuple[LaidSpan, ...]
    start_overlay: dict[str, dict[str, Any]]
    # Each path a start of the line laid.
    start_laid: frozenset[tuple[str, ...]]

    @classmethod
    def laid(cls, declared: CampaignConfig, spans: Sequence[LaidSpan]) -> CycleConfig:
        under: Folded[str] = Folded(declared.model_dump(mode="json", exclude_unset=True))
        folded = fold_layers(CAMPAIGN_RULE, [layer for span in spans for layer in span.layers()], under=under)
        return cls(
            config=CampaignConfig.model_validate(folded.document),
            spans=tuple(spans),
            start_overlay=functools.reduce(lambda held, span: span.over(held), spans, {}),
            start_laid=frozenset(p for p, layer in folded.stamps.items() if layer == "start"),
        )

    def steers_outside(self, permitted: Mapping[str, NodeSearchNarrowing]) -> bool:
        """The babysit act (decisions.md § 0005): a start of the line steers outside what the nodes *permitted*."""
        return any(steers_disallowed_model(permitted, laid_calls(span.typed)) for span in self.spans)

    def stamps(self, recorded: Mapping[str, ParamLayer]) -> dict[tuple[str, ...], ParamLayer]:
        """The layer that last set each knob, by its config path: a start of the line, else the
        one *recorded* at the mint (`run_wiring.py::MintLaid.stamps`)."""
        starts: dict[tuple[str, ...], ParamLayer] = dict.fromkeys(self.start_laid, "start")
        laid = {path: layer for path, layer in starts.items() if is_node_knob(path)}
        for dotted, layer in recorded.items():
            path = tuple(dotted.split("."))
            laid.setdefault(path, laid_by(CAMPAIGN_RULE, starts, path) or layer)
        return laid

    @property
    def bound(self) -> dict[str, BoundValue]:
        """Each ``rows=origin`` aggregate's value as its line bound it, a later span's over an earlier's."""
        return {k: v for span in self.spans if span.bound is not None for k, v in span.bound.values.items()}

    def binding(self, values: Mapping[str, BoundValue]) -> CycleConfig:
        """Itself with *values* bound on its own ledger, whose last record states every value its line holds."""
        *above, own = self.spans
        held = own.model_copy(update={"bound": EvaluatorBoundRecord(values={**self.bound, **values})})
        return self.model_copy(update={"spans": (*above, held)})

    @property
    def own_start(self) -> CycleStart | None:
        """The start the cycle's own ledger holds; ``None`` where it wrote none."""
        return self.spans[-1].start if self.spans else None

    @property
    def origin(self) -> LaidSpan | None:
        """The last span whose start stated C0's prompts: a child that states none runs its parent's."""
        return next((span for span in reversed(self.spans) if span.origin_prompts), None)
