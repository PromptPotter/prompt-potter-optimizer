"""A phase act's facts, said once on its `PhaseRecord`; every renderer words them at render."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Any, ClassVar, Literal

from pydantic import Field
from pydantic.json_schema import SkipJsonSchema

from promptpotter.domain.bench import BenchSubject
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fitness_fold import ArmFold
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.paired_reading import ArmName, Estimate
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.verification import VerifyStrategy
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded


class CellFormula(FrozenModel):
    """What a cell's worth is read by, the text of the `composite` role's part, and whether it says more than the
    `fitness` role's part."""

    formula: str
    overridden: bool

    @classmethod
    def of(cls, evaluator: Evaluator) -> CellFormula:
        formula = evaluator.text("composite")
        return cls(formula=formula, overridden=formula.strip() != evaluator.part("fitness"))


class RoundOverBank(FrozenModel):
    check: Literal["sp_budget_exceeds_dataset"] = "sp_budget_exceeds_dataset"
    asked: int
    bank: int

    @property
    def title(self) -> str:
        return f"per-round eval budget ({self.asked}) exceeds bank size ({self.bank})"

    @property
    def detail(self) -> str:
        m = self.bank
        return (
            f"The bank (full train split) has only {m} samples, so every round scores on all {m} and the sampler has "
            f"nothing to select from. Lower its per-round budget to below {m}, or grow the dataset."
        )


class OptimizerBelowTarget(FrozenModel):
    check: Literal["optimizer_below_target"] = "optimizer_below_target"
    optimizer: str
    bigger: tuple[str, ...]

    @property
    def title(self) -> str:
        return f"optimizer LLM ({self.optimizer}) is smaller than the target ({', '.join(self.bigger)})"

    @property
    def detail(self) -> str:
        return (
            "The optimizer is the strong model that improves the pipeline; running it on a model "
            "smaller than the target it optimizes is usually an accidental inversion. Raise the "
            "proposing node's `model` — in the manifest under `promptpotter/assets/optimizers/`, "
            "or this campaign's `optimization.nodes` — to a larger tier."
        )


# Gravest first: a pairing no run may take, an ill-defined statistic, a silent waste.
CouplingSeverity = Literal["refused", "collision", "inert"]


@dataclass(frozen=True)
class CouplingFacts:
    """What a coupling reads beside its model's own value (a ``couplings`` ClassVar on the model, in names relative
    to it): the manifest's declared value of that model (``None`` for the run config's) and the optimizer selection
    (`optimizer_contract.py::SelectedOptimizer`, above this layer)."""

    declared: Any
    selection: Any


class Coupling(FrozenModel):
    """Knobs whose combination a run cannot honour; ``predicate`` is True when violated."""

    check: Literal["config_coupling"] = "config_coupling"
    name: str
    severity: CouplingSeverity
    knobs: tuple[str, ...]
    relation: str
    consequence: str
    predicate: SkipJsonSchema[Callable[[Any, CouplingFacts], bool] | None] = Field(
        default=None, exclude=True, repr=False
    )

    def violated(self, own: object, facts: CouplingFacts) -> bool:
        assert self.predicate is not None, f"{self.name} is a record's: it asks nothing"
        return self.predicate(own, facts)

    @property
    def title(self) -> str:
        return f"config coupling [{self.severity}]: {', '.join(self.knobs)}"

    @property
    def detail(self) -> str:
        return f"{self.relation} {self.consequence}"


class Unframed(FrozenModel):
    """``chosen``: `task_framing: off`, the framing ablation; else no framing was written."""

    check: Literal["unframed"] = "unframed"
    chosen: bool

    @property
    def title(self) -> str:
        if self.chosen:
            return "running UNFRAMED on purpose — `task_framing: off`"
        return "no task framing — L1 will not be told what this dataset is"

    @property
    def detail(self) -> str:
        if self.chosen:
            return (
                "The framing ablation: no target render splices the dataset's task framing and "
                "l1_generate's task_intent slot renders as the static template alone. Compare "
                "this run only against framed runs of the same dataset, never pool with them."
            )
        return (
            "`task_context` carries every field the operator wrote about the task, and it is the only panel feeding "
            "l1_generate's task_intent slot. Empty, that slot renders as the static template alone: the generator "
            "proposes edits knowing the failing samples and nothing about what the pipeline is for. Ship a `task.md` "
            "in the dataset's definition — the first mint decomposes its body — or give the mint a task text."
        )


class CapUnderRound(FrozenModel):
    """A USD cap under what one round's arm walks may plausibly cost: a cell at what the archive says one billed, else at
    its models' listed prices. The most a cell may cost is the spend book's to hold, never this note's to say."""

    check: Literal["spend_cap_below_round"] = "spend_cap_below_round"
    optimizer: str
    cap: float
    need: float
    cells: int
    search: int
    price: float
    billed: bool

    @property
    def title(self) -> str:
        return f"spend cap {usd_text(self.cap)} is under what one round's arm walks can cost ({usd_text(self.need)})"

    @property
    def detail(self) -> str:
        priced = f"a cell should cost about {usd_text(self.price)} at the listed prices, none having billed yet"
        if self.billed:
            priced = f"a cell of this dataset has billed {usd_text(self.price)} on these models"
        return (
            f"One round's arm walks of {self.optimizer} can measure up to {self.cells} cells off the {self.search} search "
            f"rows, and {priced}, so a full round is expected to cost {usd_text(self.need)} and this run to stop "
            "on `spend_budget` inside round 1 unless an eliminator cuts arms short. Raise its `budget.usd`, or narrow "
            "the round in `optimization.nodes`."
        )


class OriginAlreadyRun(FrozenModel):
    """Other campaigns that send the same origin over the same connector: how their backend answered is not read."""

    check: Literal["origin_already_run"] = "origin_already_run"
    campaigns: tuple[str, ...]

    @property
    def title(self) -> str:
        return f"same origin as {', '.join(self.campaigns)}"

    @property
    def detail(self) -> str:
        return (
            "Each sends what this campaign sends for its origin, to the same connector. To go on with one of them, resume "
            "it: that is refused where its backend or its settings moved since."
        )


class NoRanker(FrozenModel):
    """The converse is deliberately not warned: a ranker with no labels is no fault."""

    check: Literal["no_terminal_ranker"] = "no_terminal_ranker"
    title: ClassVar[str] = "the pipeline has no terminal ranker"
    detail: ClassVar[str] = (
        "No node emits a ranked list, so every sample will score NO_RESULT against a real "
        "label: check node_role on the final node."
    )


class BlocksNeverDrawn(FrozenModel):
    check: Literal["blocks_never_drawn"] = "blocks_never_drawn"
    pool: int
    # The prompt field of each block no search here writes, and the unknown names of each one left.
    closed: tuple[str, ...]
    unfilled: tuple[str, ...]

    @property
    def title(self) -> str:
        return f"{len(self.closed) + len(self.unfilled)} of the {self.pool} blocks of its pool can never be drawn"

    @property
    def detail(self) -> str:
        fields, names = (", ".join(dict.fromkeys(said)) for said in (self.closed, self.unfilled))
        why = [f"{len(self.closed)} for a prompt field this run does not write ({fields})"] * bool(self.closed)
        why += [f"{len(self.unfilled)} naming a column the dataset does not give ({names})"] * bool(self.unfilled)
        return f"{', '.join(why)}."


PreflightNote = Annotated[
    RoundOverBank
    | OptimizerBelowTarget
    | Coupling
    | Unframed
    | CapUnderRound
    | OriginAlreadyRun
    | NoRanker
    | BlocksNeverDrawn,
    Field(discriminator="check"),
]


class InitOpened(FrozenModel):
    """The formula rides here so the mask editor has one to reference DURING origin scoring."""

    act: Literal["init_opened"] = "init_opened"
    warnings: tuple[PreflightNote, ...] = ()
    formula: CellFormula


class CountFact(FrozenModel):
    kind: Literal["count"] = "count"
    value: int


class FitnessFact(FrozenModel):
    kind: Literal["fitness"] = "fitness"
    value: Estimate


def fold_fitness(fold: ArmFold | None) -> FitnessFact | None:
    """``None`` is unmeasured."""
    fitness = None if fold is None else fold.role("fitness")
    return None if fitness is None else FitnessFact(value=fitness)


class InitClosed(FrozenModel):
    """``resumed_from_round`` is the NEXT L1 round; ``cached_rounds`` counts round artifacts."""

    act: Literal["init_closed"] = "init_closed"
    origin_fitness: FitnessFact | None
    cycle_id: str
    samples: int
    bench_samples: int
    resumed_from_round: int
    cached_rounds: int
    framing_keys: int
    formula: CellFormula


class TextFact(FrozenModel):
    """Whole, as banked: a rule's name, a plan, a rationale; empty is one none gave."""

    kind: Literal["text"] = "text"
    value: str


class SettingsFact(FrozenModel):
    """Knobs to their values, unjoined: a temperature stays a number."""

    kind: Literal["settings"] = "settings"
    value: dict[str, int | float | str]


# A step's fact, by its kind, which its renderer words; ``None`` is unmeasured, never said.
type StepFact = Annotated[CountFact | FitnessFact | TextFact | SettingsFact, Field(discriminator="kind")]


class ProposeOpened(FrozenModel):
    """``facts`` are the walk's lead's (``RoundOpening``)."""

    act: Literal["propose_opened"] = "propose_opened"
    node: str
    # Null where no rounds axis binds; 0 is origin only.
    budget_rounds: int | None
    # The round the parent last ended, whose head it is: its prompt and its level are that round's.
    parent_round: int
    arms: int | None
    facts: dict[str, StepFact | None]
    model: str | None


class ProposeClosed(FrozenModel):
    """Its candidates are the round's `ArmRecord`s, appended with it."""

    act: Literal["propose_closed"] = "propose_closed"
    replayed: bool


# The row choice a round's race ran: ``cold`` is ``informative`` on a ruler that tells every row
# alike, so the sampler's order ran.
RowsRan = Literal["random", "informative", "cold"]

ROWS_RAN_LABELS: Worded[RowsRan, str] = Worded(
    {
        "random": "in the sampler's order",
        "informative": "by expected information",
        "cold": "in the sampler's order (informative, on a cold ruler)",
    }
)


class MeasureOpened(FrozenModel):
    act: Literal["measure_opened"] = "measure_opened"
    candidates: int
    cells: int
    rows: RowsRan


class PassOpened(FrozenModel):
    """Every ``sample_scored`` up to the matching exit is one of its rows; round 0 is the origin."""

    act: Literal["pass_opened"] = "pass_opened"
    verification: MeasurementRole
    # A bench pass's place on the line; `None` on a verify.
    subject: BenchSubject | None
    arm: ArmName
    sp_hash: str
    rows: int
    strategy: VerifyStrategy | None


class StepOpened(FrozenModel):
    """An optimizer step's facts on its fire, by name: generic, so an optimizer stays a plugin."""

    act: Literal["step_opened"] = "step_opened"
    node: str
    activity: str
    facts: dict[str, StepFact | None]


class StepClosed(FrozenModel):
    """``facts`` is empty where the step adopted nothing; ``audit`` names the node whose call the
    round's audit holds."""

    act: Literal["step_closed"] = "step_closed"
    facts: dict[str, StepFact | None]
    audit: str | None


type PhaseAct = Annotated[
    InitOpened | InitClosed | ProposeOpened | ProposeClosed | MeasureOpened | PassOpened | StepOpened | StepClosed,
    Field(discriminator="act"),
]
