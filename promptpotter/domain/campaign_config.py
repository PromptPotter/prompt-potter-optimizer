import re
import types
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from enum import StrEnum
from functools import cache
from typing import Annotated, Any, ClassVar, Literal, NamedTuple, Union, get_args, get_origin

from pydantic import (
    BaseModel,
    Field,
    GetJsonSchemaHandler,
    JsonValue,
    SerializerFunctionWrapHandler,
    create_model,
    model_serializer,
    model_validator,
)
from pydantic.fields import FieldInfo
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

from promptpotter.domain.bank import sample_tag
from promptpotter.domain.bench import BenchColumn, BenchTrigger, DatasetSplit
from promptpotter.domain.cell_rows import HardSampleOrder
from promptpotter.domain.layer_fold import Folded, Layer, ScopedBy, Unbounded, fold_layers, is_block, rules_of, value_at
from promptpotter.domain.phase_acts import Coupling
from promptpotter.domain.pipeline_params import NEEDED, CallPatch, OperatorPatch
from promptpotter.domain.pipeline_schema import LOCKED_AT_START, KeyLock, ManifestNodeOverlay, PipelineSchema, closing
from promptpotter.domain.scoring import MAX_PASS_ROWS, CellSheet, GradedParts
from promptpotter.domain.spend import LIFTABLE, LIFTED, Budget
from promptpotter.domain.strict_model import FrozenModel, StrictModel, as_read

GateMode = Literal["strict", "off"]
ArmGateMode = Literal["off", "review", "author"]
# A scoring formula: the shipped datasets' longest is 59 characters.
FormulaText = Annotated[str, Field(max_length=16384)]
_Level = Annotated[float, Field(ge=0.0, le=1.0)]


class Estimand(StrEnum):
    """The statistical quantity a knob moves. **Declaration order IS presentation order** — the
    CLI config map and the webapp panel iterate this enum; never copy members into an ordering tuple."""

    SELECTION = "selection"
    DIFFICULTY = "difficulty"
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


class StoppingRule(FrozenModel):
    """What stops a run short of its budget, so no arm outlasts another on a stall."""

    lives: dict[str, int] | None


class DeterminismClamp(StrictModel):
    """What a campaign PINS on every optimizer call — how the draw is made and which host makes
    it. Applied last, so it beats the node's file config and any per-call override alike."""

    temperature: float | None = Field(
        None,
        ge=0.0,
        le=2.0,
        description=(
            "Sampling temperature EVERY optimizer node runs at, overriding its own — including "
            "`l1_generate`'s `temperature`, the dominant run-to-run noise source. "
            "`None` (default) leaves each node the value its pipeline file declares."
        ),
    )
    route_order: dict[str, list[str]] | None = Field(
        None,
        description=(
            "Per model, the upstream HOSTS behind the gateway, in order, every optimizer call to that model is routed "
            "to (each a host's `tag` on the gateway's price list, or the part before its `/`; any other "
            "spelling is refused by name). A route names one model's hosts, so a call to a model it does not key keeps its own. Hosts of "
            "one model disagree systematically, so an unpinned route makes a measurement whose producer nothing can "
            "name. `None` (default) lets the gateway re-rank per call."
        ),
    )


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
                and 0 < f.budget.rounds <= o.lives.start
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
            "(optimizer + backend), asked before every call;``rounds`` caps one "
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
    halt_at_fitness: Annotated[_Level | None, LIFTABLE, Knob(Estimand.STOPPING)] = Field(
        None,
        description=(
            "Stop ``target_hit`` once the adopted prompt's own fitness (its composite under an answer time) reaches this at its lower bound, read on "
            "the rounds that measured it again after it won; before one did, no stop. A layer's ``unbounded`` states no such stop, "
            "over one a layer below declares. Refused on a root of a comparison, which stops only on its record's rule."
        ),
    )
    degradation_threshold: Annotated[float, Knob(Estimand.STOPPING)] = Field(
        ge=0.0,
        le=1.0,
        description=(
            "End a candidate at this share of degraded samples, or at its first fatal one (a backend 4xx, structurally "
            "broken); 0 disables both. The bench's, run on every optimizer's arms."
        ),
    )
    elimination_n_min: Annotated[int, Knob(Estimand.STOPPING, Estimand.ABILITY, Estimand.DIFFICULTY)] = Field(
        description="Minimum distinct samples before θ is read as ability: the δ ruler stays flat below it, and no "
        "eliminator cuts an arm (nor a selector crowns one) on fewer — the floor on n for a posterior to be meaningful."
    )

    panel_gate: Annotated[GateMode, Knob(Estimand.GATE)] = Field(
        description=(
            "Halt at the end of a round whose electable candidates carry HOLES — cells the loop attempted and got no "
            "measurement back from, or no grade a role or the election reads (its grader's ask failed, its reply held "
            "no grade, a term is absent), or a spend or token ceiling left unbought — instead of electing a winner from a "
            "comparison whose arms ran different cell sets. ``strict`` (default) halts on any hole; ``off`` disarms, "
            "and a selector that can elect on a cut panel then does. The halt is resumable and the round is not "
            "persisted, so a ``start-run`` re-runs it once the bound that cut the cells has room: the cached "
            "candidates replay, the missing cells are re-measured, and the round decides on a complete panel, or names "
            "the cells that answered and still hold no grade, without those that lack the part it elects on. A PoBB "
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
    origin_panel_cells: Annotated[int, Knob(Estimand.SPEND)] = Field(
        ge=0,
        le=MAX_PASS_ROWS,
        description="Asks each new winner, once, up to this many extra rows (per benchmark), the origin's own, to show "
        "its lift on the same rows; the start's estimate shows the total. No decision reads it. An origin asked fewer "
        "gives all of its rows. `0` asks none, and shows a lift only where the winner's rounds held every origin row.",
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
    pipeline_overlay: Annotated[dict[str, OperatorPatch], Knob(Estimand.SEARCH)] = Field(default_factory=dict)
    optimizer_narrowing: Annotated[dict[str, dict[str, KeyLock]], Knob(Estimand.SEARCH)] = Field(
        default_factory=dict,
        description="Per node and key, a lock over the dataset's optimizer search space, beside `exclude_nodes` "
        "(whole node). **`open` is the switch, `allowed` the values it may take**, a REPLACEMENT of the dataset's "
        "own list, which is what lets an operator ADD a model or a reasoning rung no `dataset.yaml::pipeline` on "
        "disk carries. `model` and `reasoning_effort` are closed and every other key open where nothing is said; "
        "`provider`/`route_order` are always locked, and a key the dataset does not offer opens nowhere. `model`'s "
        "`allowed` is also the ONE permitted model set: what the optimizer may pick, and what a human fork may "
        "steer to without tainting the branch. A steer outside it is a `campaign.babysit` act — warned + its cells "
        "capped at B (`steer_verdict`, asked when a fork's start is parsed). No list for a node = nothing "
        "sanctioned there, the restrictive default.",
    )
    evaluator: Annotated[dict[str, FormulaText], Knob(Estimand.GATE)] = Field(
        description="The campaign's evaluator: one map of named parts, each an expression over a cell's bindings and "
        "the parts it names, compiled once per run. `graded_parts` names which part plays each role."
    )
    graded_parts: Annotated[GradedParts, Knob(Estimand.GATE)] = Field(
        description="Which evaluator part each role reads: `fitness` (a cell's score, a number per cell), "
        "`composite` (what selection ranks) and `hit` (a cell's 0/1 hit)."
    )
    display_metric: Annotated[BenchColumn, Knob(Estimand.DISPLAY)] = Field(
        description="Which fitness number the operator's round and candidate views display first (lineage node value, "
        "Best tile, sidebar). DISPLAY config, not search state — the optimizer's selector decides on the part its "
        "`elects_on` names, and the campaign's headline is the bench score; this only picks the column the human "
        "READS, client-overridable per session. Rides the `composite_formula` serve path to "
        "`ServedDashboard.display_metric`; never on `OptSearchPoint`."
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
        "`dataset_split.bench` and every bench-only row the bank declares. `manual` (default): a launch sends none "
        "and sets nothing aside for one; the operator asks for the headline (`held-out`), which grades the origin and "
        "the selection as they then stand. `at_end`: the origin's pass at launch, its price set aside under the "
        "ceiling, and the selection's once the run ends, over as many of those rows as a quarter of the USD cap pays "
        "for in every pass. `every_adoption`: as `at_end`, and the end grades every selection the line adopted, one "
        "pass each, so the line's held-out curve reads. No round is graded on the bench, so no selection reads the "
        "test set. A root of a comparison is minted `at_end` where this says `manual`: its comparison is the bench "
        "score."
    )
    keys: Annotated[dict[str, str], Knob(Estimand.SPEND)] = Field(
        default_factory=dict,
        description="Which key pays, by place: a provider (`openrouter`), a part of the campaign (`optimizer`, "
        "`backend` its answers, `judge` its graders), or one node (`optimizer/l1_generate`, `backend/solve`); the "
        "nearest naming a key of the call's provider pays. A key is `provider` or `provider/name` as the account "
        "holds it, `provider/host` the box's; one not held refuses the start and the send. An L4's `backend` pays its "
        "inner campaigns. A start files one for each provider: the account's default, else its first, else the box's.",
    )

    optimization: OptimizationConfig

    def searched(
        self, schema: PipelineSchema, *, runs: Mapping[str, Mapping[str, object]] | None = None
    ) -> PipelineSchema:
        """*schema* as this config lets a search move it, `LOCKED_AT_START` under its own locks (*runs*:
        `PipelineSchema.narrow`)."""
        start = schema.narrow({n.name: closing(LOCKED_AT_START) for n in schema.declared_nodes})
        return start.narrow(self.optimizer_narrowing, runs=runs)

    @model_validator(mode="after")
    def _excluded_nodes_unconfigured(self) -> CampaignConfig:
        if dropped := set(self.exclude_nodes) & {*self.optimizer_narrowing, *self.pipeline_overlay}:
            raise ValueError(f"exclude_nodes drops {sorted(dropped)}, which a narrowing or overlay sets")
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


class _Patch(FrozenModel):
    """A patch of a document: it dumps the keys it states, a ``null`` the clear, and no other."""

    @model_serializer(mode="wrap")
    def _stated(self, dump: SerializerFunctionWrapHandler) -> dict[str, JsonValue]:
        return {key: value for key, value in dump(self).items() if key in self.model_fields_set}

    @classmethod
    def __get_pydantic_json_schema__(cls, core: CoreSchema, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        return handler(as_read(core))


@cache
def patch_of(model: type[BaseModel]) -> Any:
    """*model*'s fields, each left out at will, so only the fold is read whole: a ``null`` clears one *model* can be
    without, and no other takes it, so a knob's "none" (`LIFTABLE`, a budget axis's `LIFTED`) is a word here."""
    fields: dict[str, Any] = {}
    for name, info in model.model_fields.items():
        lifts = [m for m in info.metadata if m in (LIFTABLE, LIFTED)]
        bounds = [m for m in info.metadata if m not in lifts and not isinstance(m, Knob)]
        annotation: Any = Annotated[_partial_of(info.annotation), *bounds, FieldInfo()]
        said = FieldInfo(description=info.description)
        needs = [] if type(None) in get_args(info.annotation) else [NEEDED]
        fields[name] = (Annotated[(annotation | Unbounded if lifts else annotation) | None, *needs, said], None)
    return create_model(f"_{model.__name__}Fields", __base__=_Patch, **fields)


def _partial_of(annotation: object) -> Any:
    """*annotation* with each model but a call's patch as its partial, and each mapping's value clearable unless it is a
    block: a list is laid whole."""
    origin, args = get_origin(annotation), get_args(annotation)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation if annotation is CallPatch else patch_of(annotation)
    if origin is Annotated:
        return Annotated[_partial_of(args[0]), *args[1:]]
    if origin in (Union, types.UnionType):
        return Union[tuple(_partial_of(a) for a in args)]  # noqa: UP007
    if origin is not dict:
        return annotation
    value = _partial_of(args[1]) | None
    return types.GenericAlias(dict, (args[0], Annotated[value, NEEDED] if is_block(args[1]) else value))


class ConfigPatch(patch_of(CampaignConfig)):  # type: ignore[misc]
    """THE change of a campaign's config, by `CampaignConfig`'s own paths, at every door and in every record: a layer of
    `CAMPAIGN_RULE`'s fold, which alone is read whole. A knob it does not name (a retired one) refuses."""

    @property
    def stated(self) -> dict[str, Any]:
        """The layer it is."""
        return dict(self.model_dump(mode="json"))

    def __reduce__(self) -> tuple[Any, ...]:
        """By what it states: `patch_of`'s classes go by no name a pickle finds."""
        return type(self).model_validate, (self.stated,)

    def block(self, *at: str) -> dict[str, Any]:
        """What it states under *at*; empty where it says nothing there."""
        return value_at(self.stated, at) or {}

    @property
    def budget(self) -> Budget:
        return Budget.model_validate(self.block("optimization", "budget"))


class _Door(NamedTuple):
    # Each path it sets, everything under it included.
    sets: tuple[str, ...]
    # Where any other path is set.
    elsewhere: str


# Who may set what: a mint, a definition's file, an embedded run and a teleprompter set any path.
MAY_SET: dict[Literal["check-in", "root", "fork", "rebase"], _Door] = {
    "check-in": _Door(
        (
            *(name for name in CampaignConfig.model_fields if name != "optimization"),
            *(f"optimization.{name}" for name in ("optimizer", "nodes", "call_target", "arm_gate", "halt_at_fitness")),
        ),
        "a budget is the start's own `budget`, any other loop knob the `campaign` block of the dataset's file",
    ),
    "root": _Door(
        ("optimization.optimizer", "optimization.nodes", "optimization.arm_gate"),
        "every root runs its act's budget to its end, on its act's config: set it there",
    ),
    "fork": _Door(
        ("pipeline_overlay", "optimizer_narrowing", "evaluator", "optimization.nodes", "keys"),
        "a fork's budget is its own `budget`, and any other knob a new campaign's",
    ),
    "rebase": _Door(
        ("evaluator", "optimization.nodes", "optimization.budget.rounds", "optimization.budget.wall_clock_s"),
        "money bounds the campaign, and any other knob is a new campaign's",
    ),
}


def refuse_past(door: Literal["check-in", "root", "fork", "rebase"], config: ConfigPatch) -> ConfigPatch:
    """*config*, refused by the first path *door* does not set (`MAY_SET`)."""
    sets, elsewhere = MAY_SET[door]

    def strays(laid: Mapping[str, object], at: str) -> Iterator[str]:
        for key, value in laid.items():
            if (path := f"{at}{key}") in sets:
                continue
            if isinstance(value, Mapping) and any(own.startswith(f"{path}.") for own in sets):
                yield from strays(value, f"{path}.")
            else:
                yield path

    if (stray := next(strays(config.stated, ""), None)) is not None:
        raise ValueError(f"a {door} sets no `config.{stray}`: {elsewhere}")
    return config


def timed_text(fitness: str, within_s: float) -> str:
    """The composite under an answer time, never under half, so no slow right answer falls to a wrong one."""
    return f"{fitness} * keep(latency, 0.5, {within_s:g})"


class RunGoal(FrozenModel):
    right: float = Field(description="The share right the run stops at (`halt_at_fitness`); 1 where it states no stop.")
    within_s: float | None = Field(description="The seconds an answer keeps its full score, 3/4 at twice; null: any.")
    formula: str | None = Field(description="The composite's text where a person wrote their own; it stands over both.")

    @classmethod
    def of(cls, config: CampaignConfig) -> RunGoal:
        parts, halt = config.graded_parts, config.optimization.halt_at_fitness
        text = config.evaluator.get(parts.composite, parts.fitness)
        timed = re.fullmatch(rf"{re.escape(parts.fitness)} \* keep\(latency, 0\.5, (\d+\.?\d*)\)", text)
        own = None if timed or parts.fitness in {text, parts.composite} else text
        return cls(right=1.0 if halt is None else halt, within_s=float(timed[1]) if timed else None, formula=own)

    @property
    def said(self) -> str:
        speed = "any speed" if self.within_s is None else f"within {self.within_s:g} s"
        return f"{self.right * 100:g} % right, {speed if self.formula is None else f'scored by {self.formula}'}"

    def met(self, rows: CellSheet, position_of: Mapping[str, int]) -> str:
        """Which of *rows* kept the answer time, each as it was measured; one that carries no time is not counted."""
        took = {position_of[k]: s for k, cell in rows.by_key().items() if (s := cell.facts.cost_s) is not None}
        late = [f"{sample_tag(k)} ({s:.1f} s)" for k, s in sorted(took.items()) if self.within_s and s > self.within_s]
        kept = f"goal {self.said}: {len(took) - len(late)} of {len(took)} rows in time"
        return f"{kept}, late: {', '.join(late)}" if late else kept
