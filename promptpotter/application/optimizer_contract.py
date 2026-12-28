"""The optimizer plugin contract, below the bench: the two entry-point registries, one Protocol per
node type the bench walks a manifest through (`docs/developer/node-standard.md`), the round types and
knob types they trade. The built-in optimizers register from above (`optimizers/__init__.py`)."""

import copy
import functools
import json
import math
import typing
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TYPE_CHECKING, Annotated, Any, ClassVar, Literal, NamedTuple, Protocol, cast, runtime_checkable

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, InstanceOf, ValidationError

from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.paired import RoundPairs
from promptpotter.application.scoring.race_protocol import RoundRace
from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.domain.arms import ArmPosition, Concluded, Proposal, Proposed, Replied, ReplyItem, arm_end
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import ArmGateMode, Estimand, Knob
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.evaluator import PartText
from promptpotter.domain.fitness_fold import ArmFold
from promptpotter.domain.opt_search_point import OptSearchPoint, VariationMode
from promptpotter.domain.optimizer_state import StatePart, StateSlice
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
from promptpotter.domain.paired_reading import ArmKey, PairedReading, ReadingState, ReadPair, UnreadPair
from promptpotter.domain.phase_acts import Coupling, StepFact
from promptpotter.domain.pipeline_params import lay_nodes, node_config_path
from promptpotter.domain.pipeline_schema import (
    INITIAL_POPULATION,
    MEMBER_KINDS,
    ManifestNodeOverlay,
    NodeKind,
    PipelineSchema,
)
from promptpotter.domain.pool import Access, DemoPool, Pool, PoolEntry
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import InRunCells, OptimizerFact, Round
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.round_ending import ChoiceRule, Decided, Reelection, RoundEnding, foremost
from promptpotter.domain.scoring import CellSheet, GradedParts
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.stop import StopLoop
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
from promptpotter.shared.plugin_registry import Registry

if TYPE_CHECKING:
    import random

    from promptpotter.domain.connector import MeasuredUnit
    from promptpotter.domain.evaluator import PartReading
    from promptpotter.domain.failures import RuntimeFailure, ValidationFailure
    from promptpotter.domain.fork import ForkDecline
    from promptpotter.domain.opt_search_point import EvidenceGrounding, Locus
    from promptpotter.domain.optimizer_state import RoundOutput
    from promptpotter.domain.optimizer_template import FilledPrompt
    from promptpotter.domain.paired_reading import RoundArm
    from promptpotter.domain.phase_acts import FitnessFact, StepClosed, StepOpened
    from promptpotter.domain.pipeline_schema import PipelineNode
    from promptpotter.domain.pool import BlockPool
    from promptpotter.domain.records import CycleRecord
    from promptpotter.domain.records.decision import DecisionInputs
    from promptpotter.domain.records.rounds import RoundClosedRecord
    from promptpotter.domain.ruler import AbilityReading, DeltaRuler, UnreadAbility
    from promptpotter.domain.scoring import GradedCell
    from promptpotter.domain.search_point import JobSearchPoint, TaskDecomposition
    from promptpotter.domain.value_tree import Delivery

# How many of the pipeline's prompt nodes a member writes: a `one` refuses any other roster before the mint.
PromptArity = Literal["none", "one", "each"]


class RewriteKnobs(StrictModel):
    rewrites: Annotated[str, Knob(Estimand.SEARCH)] = Field(
        min_length=1,
        description="Which loci of a prompt node the reply replaces. `prompt`: the whole prompt as one text — the "
        "model is shown every field rendered together, its reply lands in the field the node declares as its "
        "`prompt_info.rewrite_field` and the node's other open fields empty, as the papers' one-text prompts do. A "
        "field's name: that field alone — the model is shown it alone, and the child inherits every other locus from "
        "its first parent. Every prompt node the member rewrites leaves the field open, or the campaign is refused "
        "before it mints.",
    )


class ShotKnobs(StrictModel):
    k_max: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0, description="The most shots an individual this node writes may carry; 0 withdraws the demo pool from it."
    )


class LengthKnobs(StrictModel):
    length_budget: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=1,
        description=(
            "The most characters a child may lengthen or shorten its main parent's prompt by, "
            "summed over every field: a variant's edits and a crossover's donated loci alike, any "
            "child of the run; past it, either way, the child is refused. A parent is one "
            "generation from its own, so it also bounds the prompt every later call is shown."
        ),
    )


class ElectsOnKnobs(StrictModel):
    elects_on: Annotated[
        str, Knob(Estimand.SELECTION), PartText(scopes=frozenset({"cell"}), answers="number", bare=True)
    ] = Field(
        description="The campaign part, by name, the selector ranks on: its value on each cell an arm walked. A cell "
        "holding no value of it (a charged error on a part no role names) is absent, never 0."
    )


@dataclass(frozen=True)
class AccessKnob:
    """A reader's access to a pool is the value of one ``Access`` knob, its own or a consulted member's."""

    knobs: type[StrictModel]
    knob: str

    def access(self, selected: SelectedOptimizer, member: NodeMember) -> Access:
        return cast("Access", getattr(selected.reached_knobs(member, self.knobs), self.knob))


@dataclass(frozen=True)
class CountKnob:
    """Shots are taken by id or not at all: a count above zero is ``closed``, zero is ``off``."""

    knobs: type[StrictModel]
    knob: str

    def count(self, selected: SelectedOptimizer, member: NodeMember) -> int:
        return cast("int", getattr(selected.reached_knobs(member, self.knobs), self.knob))

    def access(self, selected: SelectedOptimizer, member: NodeMember) -> Access:
        return "closed" if self.count(selected, member) > 0 else "off"

    def coupling(self, selected: SelectedOptimizer, member: NodeMember) -> Coupling:
        """Inert where the campaign holds out no demo pool, read on the run's config; on the knob's
        owner's path, never the drawer's."""
        owner, shots = selected.knob_owner(member, self.knobs), self.count(selected, member)
        return Coupling(
            name=f"{owner}.{self.knob}_without_demo_pool",
            knobs=(".".join(node_config_path(owner, self.knob)), "dataset_split"),
            relation="An individual's shots are drawn from the demo pool `dataset_split.demo` holds out.",
            consequence=f"The campaign holds out no demo pool, so {member.name} writes no shot "
            f"and {owner}'s {self.knob} is inert.",
            severity="inert",
            predicate=lambda config, _facts: shots > 0 and config.dataset_split.demo == 0,
        )


@dataclass(frozen=True)
class ShotCap:
    """The bench seat's draw: as many shots as any proposer of the round may draw (``SelectedOptimizer.shot_cap``)."""

    def access(self, selected: SelectedOptimizer, _member: NodeMember) -> Access:
        return "closed" if selected.shot_cap > 0 else "off"


# A manifest member's draw: one knob sets it.
KnobDraw = AccessKnob | CountKnob
Draw = KnobDraw | ShotCap


class SelectedOptimizer(Protocol):
    """The optimizer selection a member runs in, as a member reads it; the bench's is
    `optimizer_manifest.py::ManifestSelection`."""

    @property
    def name(self) -> str: ...
    @property
    def member_nodes(self) -> tuple[str, ...]:
        """The members its plan walks, closed under what each consults or fires, in declared order."""

    @property
    def shot_cap(self) -> int:
        """The most shots an operator's arm may carry: the most any proposer of a round may draw."""

    @property
    def initial_sources(self) -> frozenset[str]:
        """What made an arm one `rows=initial` reads: each `initial_population` node's `node_source`."""

    @property
    def arms_per_round(self) -> int: ...
    @property
    def selector(self) -> Selector: ...

    def member(self, name: str) -> NodeMember: ...
    def knobs(self, name: str) -> StrictModel: ...
    def knobs_of[T: StrictModel](self, name: str, kind: type[T]) -> T: ...
    def roster_one(self, member: type) -> str:
        """The row of the ONE roster member of class *member* (`NodeContext.row`)."""

    def knob_owner(self, member: NodeMember, kind: type[StrictModel]) -> str: ...
    def declared_knobs(self, name: str) -> StrictModel:
        """*name*'s knobs as its manifest declares them, before any overlay."""

    @property
    def couplings(self) -> tuple[Coupling, ...]:
        """Each shot count's coupling (`CountKnob.coupling`), in roster order."""

    def reached_knobs[T: StrictModel](self, member: NodeMember, kind: type[T]) -> T:
        """*member*'s own where they are a *kind*, else the ONE consulted member's."""


# The face a member types against: `NodeContext` and the reads it names in `sees`, each a
# Protocol here and implemented by the bench (`bench/node_context.py`), so a member imports no bench.
class CycleRead(Protocol):
    """A typed read a member names in ``sees``, refused at load where ``refusal`` names why; ``NodeContext.read`` hands it over."""

    @classmethod
    def refusal(cls, _member: NodeMember) -> str | None:
        return None


class Lineage(CycleRead, Protocol):
    @property
    def parent(self) -> OptSearchPoint:
        """The line's parent (`run_standing.py::line_reference`): what a proposer mutates."""

    @property
    def adopted(self) -> OptSearchPoint:
        """The declared pick (`run_standing.py::declared_selection`): what a round's arms are read against."""

    @property
    def origin(self) -> OptSearchPoint: ...
    @property
    def population(self) -> Sequence[OptSearchPoint]: ...
    def parents(self, child: OptSearchPoint) -> list[OptSearchPoint]:
        """The individuals *child*'s lineage names: population members first, else arms a closed round measured."""

    @property
    def measured(self) -> tuple[OptSearchPoint, ...]:
        """The campaign's measured individuals as a pool."""

    def own_rows(self, individual_id: str) -> CellSheet:
        """Each sample's latest cell of the individual ITSELF across the line's rounds, never another's."""

    @property
    def lift_levels(self) -> Mapping[str, float]:
        """Each measured individual's level on the line's paired-lift ladder (`run_standing.py::lift_levels`),
        in fitness units, 0 where the ladder starts; one absent sits on a rung never read."""

    @property
    def rounds(self) -> Sequence[Round]:
        """Sealed: a round's optimizer state opens only through ``recall`` / ``slice``, which check what the node declares."""

    @property
    def line_reads(self) -> Mapping[str, int]:
        """Each search row the line read, in the order last read (`bench/line.py::line_reads`)."""

    def stood_on_reading(self, at: RoundArm) -> PairedReading:
        """*at*'s arm (`b`) over the arm the line stands on (`a`), on the cells both hold."""

    def reelected(self, at: RoundArm, reelection: Reelection, reading: ReadPair) -> RoundClosedRecord:
        """Round *at* restated as ending ``reelected`` on its arm, on the *reading* it stood on."""

    def branch_round(self, *, changing: bool) -> int | ForkDecline:
        """The closed round a fork of this line stands on (UCB over the campaign's lineage), else why none may."""


class Dropped(CycleRead, Protocol):
    def rounds(self) -> Sequence[Round]:
        """The rounds a cut left off the line, sealed and oldest first (`bench/line.py::dropped_rounds`): paid for,
        so an arm of theirs is tried, and none is stood on. A read of its own: only a member that asks pays for it."""


class Parent(CycleRead, Protocol):
    @property
    def point(self) -> JobSearchPoint: ...
    @property
    def fitness(self) -> FitnessFact | None:
        """What the parent SCORED the round it last ended on, in its fitness part's unit, never a θ
        reading; ``None`` is unmeasured."""

    async def measure(self, individual_id: str, cells: list[Sample]) -> CellSheet: ...


class Ruler(CycleRead, Protocol):
    @property
    def delta_ruler(self) -> DeltaRuler | None:
        """The δ scale the round's election reads, its parent line's rows left out; ``None`` is cold."""

    def frontier(self, sheet: CellSheet) -> AbilityReading | UnreadAbility | None:
        """*sheet*'s θ on that scale, or the absence that says why none stands; ``None`` where none is scored."""

    @property
    def position_of(self) -> Mapping[str, int]: ...


class Bounds(CycleRead, Protocol):
    @property
    def elimination_n_min(self) -> int: ...
    @property
    def admission(self) -> float | None: ...
    @property
    def budget_rounds(self) -> int | None: ...
    def spend_cap_usd(self) -> float | None:
        """This cycle's share of the campaign's ceiling, which ``spend_used_usd`` counts toward."""

    def spend_used_usd(self) -> float:
        """What that share's stop has counted (`SpendCount.counted`), its bench set-aside included; unknown raises."""


class Transcript(NamedTuple):
    heading: str
    text: str


class Target(CycleRead, Protocol):
    """The pipeline the run measures, as the bench resolved it."""

    def transcript(self, cell: GradedCell) -> Transcript | None:
        """What a row's run said: an L4 cell's inner campaign, read where it ran and once per
        reader, else the model's reasoning, else, where it kept none apart, its whole reply."""

    @property
    def schema(self) -> PipelineSchema: ...
    @property
    def prompt_node(self) -> PipelineNode:
        """The ONE prompt node a ``prompt_arity: one`` member rewrites; ``preflight.py::refuse_unfit_pipeline`` refused any other roster before the mint."""

    @property
    def framing(self) -> TaskDecomposition: ...
    @property
    def demo_split(self) -> tuple[Sample, ...]:
        """The demo partition whole, which resolves the shots an individual already holds; a reader draws through ``drawn``."""

    @property
    def measured_unit(self) -> MeasuredUnit: ...
    def prompt_delivery(self, individual: OptSearchPoint) -> Delivery:
        """Read off *individual*'s own params: they choose how its prompt reaches the model."""
        ...

    def graded(self, cells: Iterable[GradedCell]) -> CellSheet:
        """*cells* as a sheet of the session's evaluator, the one every row a member holds was graded by."""

    @property
    def composite_text(self) -> str | None:
        """The text of the session's `composite` part, where it reads more than its `fitness` part; ``None`` where
        the two are one number."""
        ...

    @property
    def contract_rows(self) -> tuple[str, ...]: ...
    def runtime_failures(self) -> list[RuntimeFailure]: ...
    def earned_blocks(self) -> Mapping[str, tuple[str, ...]]:
        """By prompt field, the blocks runs sharing the origin's answer space measured as a lift."""

    @property
    def nodes_ran(self) -> frozenset[str] | None:
        """Each node a graded cell's run banked a call of; ``None`` where no cell files that fact
        (unobserved, never "no node ran")."""


class Parts(CycleRead, Protocol):
    """A knob's text of the campaign's evaluator read on the round (`compiler.py::CompiledExpression`): the one way a
    member reads a number it gates on, never a statistic of its own."""

    def references(self, text: str, arm: ArmKey) -> dict[str, tuple[ArmKey, CellSheet]]:
        """Each open selection *text* reads a reference of, resolved for *arm* (`parent`, its one lineage parent), with
        the cells this round holds of it now, which `read` reads; one that filed none raises."""

    def read(
        self,
        text: str,
        arm: ArmKey,
        cells: Iterable[GradedCell],
        *,
        rival: Iterable[GradedCell] | None = None,
        walked: Mapping[ArmKey, Sequence[GradedCell]] | None = None,
    ) -> PartReading:
        """*text* over *arm*'s *cells*, graded by the session's evaluator: against the rows this round filed for each
        reference it reads (one that filed none raises: an unread reference is no reading of "no gain"), the *rival*
        cells its race hands, and `initial`'s rows (`round.py::initial_round`): a closed round's off the line, the live
        round's off the cells its race *walked* (a ledger line states no length), absent where none stand."""

    def read_field(
        self,
        text: str,
        field: Mapping[ArmKey, Iterable[GradedCell]],
        adopted: Iterable[GradedCell] | None,
        *,
        admission: float | None = None,
    ) -> dict[ArmKey, PartReading]:
        """*text* once over a *field* of members by arm, each against the *adopted* pick's cells, graded by the
        session's evaluator (`compiler.py::CompiledExpression.read_field`) at the reader's *admission*."""


class Calls(CycleRead, Protocol):
    """Its own node's model, called under the run's ledger and reuse cache."""

    @classmethod
    def refusal(cls, member: NodeMember) -> str | None:
        return None if isinstance(member, LlmNode) else "only an llm node calls a model"

    def prompt(self, node: str | None = None) -> OptimizerPromptTemplate:
        """The one text *node* (its own, unnamed) runs under the cycle's selection."""

    def levers(self, node: str | None = None) -> dict[str, Any]:
        """*node*'s (its own, unnamed) levers as the round's selection laid them."""

    async def ask(self, prompt: str, idx: int | None = None) -> Replied[str]: ...
    async def answer[M: BaseModel](
        self, reply: type[M], filled: FilledPrompt, *, response_schema: dict[str, Any] | None = None
    ) -> Replied[M]:
        """Its own template filled with *filled*, bound to *reply* or raised as one parse failure."""

    async def ask_each(self, prompts: Mapping[int, str]) -> list[Replied[str]]:
        """Every send lands before one's refusal is raised; a refused send is re-asked alone, into the room really left."""


class Children(CycleRead, Protocol):
    """The ONE way a child is written, so the bench admits it as it is made."""

    @classmethod
    def refusal(cls, member: NodeMember) -> str | None:
        return None if hasattr(member, "variation_mode") else "only a proposer writes a child"

    def child(
        self,
        parents: Sequence[OptSearchPoint],
        *,
        overlay: dict[str, dict[str, Any]] | None = None,
        failures: Sequence[ValidationFailure] = (),
        take: Mapping[Locus, int] | None = None,
        prompt_loci: Mapping[Locus, Any] | None = None,
        changes_description: str = "",
        evidence_grounding: EvidenceGrounding | None = None,
        targets_rows: Sequence[int] = (),
        built_from: Sequence[ReplyItem] = (),
    ) -> Proposal:
        """*overlay* lays config over the FIRST parent's; *built_from* names the reply items that wrote it."""

    def edit(
        self,
        proposal: Proposal,
        *,
        prompt_loci: Mapping[Locus, Any] | None = None,
        overlay: dict[str, dict[str, Any]] | None = None,
        take: Mapping[Locus, int] | None = None,
        changes_description: str | None = None,
        built_from: Sequence[ReplyItem] = (),
    ) -> Proposal:
        """*overlay* lays config over the proposal's own; *take* names each locus's donor by position in its
        parents; *built_from* is appended to the proposal's."""


class Replay(CycleRead, Protocol):
    """What a resume re-derives as the run first did: its seeded draws and its decisions."""

    def rng(self, tag: str = "") -> random.Random: ...
    def decide[O](self, inputs: DecisionInputs, outcome: O) -> O:
        """A resume re-derives it only where *inputs* is ``Replayed``; else it is archived."""


class Progress(CycleRead, Protocol):
    """What the operator watches it do: its phases and its race's standing."""

    def phase(self, phase: str, step: Literal["enter", "exit"], act: StepOpened | StepClosed) -> None: ...
    def race_standing(self, snapshot: RaceSnapshot) -> None: ...


class RoundPanel(CycleRead, Protocol):
    def block(self) -> list[Sample]:
        """The first block of the cells the round's sampler drew, in its order."""


class NodeContext(Protocol):
    """Its own identity and one accessor per declaration; any other need is a ``CycleRead`` it names in ``sees``. Nothing here hands out the cycle, its session, a store, the manifest or the config."""

    @property
    def node(self) -> str: ...
    def read[R: CycleRead](self, kind: type[R]) -> R: ...
    @property
    def round_num(self) -> int: ...
    def knobs[T: StrictModel](self, kind: type[T]) -> T:
        """Its own where they are a *kind*, else the ONE consulted member's."""

    def fire[M](self, member: type[M]) -> tuple[M, NodeContext]:
        """The roster's member of class *member*, declared by this controller's ``fires``, and the context it runs under, its own."""

    def row(self, member: type) -> str:
        """The row of the ONE roster member of class *member*, which this member declares (``consults``, ``steers``)."""

    def slice[S: StateSlice](self, kind: type[S]) -> S: ...
    def put(self, value: StateSlice) -> None: ...
    def recall[O: RoundOutput](self, kind: type[O], round_num: int) -> O: ...
    def emit(self, output: RoundOutput) -> None:
        """Onto this context's round, banked at its walk and its close."""

    def record(self, *records: CycleRecord) -> None:
        """Onto the run's ledger (`infrastructure/ledger.py::append_record`)."""

    def access(self, kind: type[Pool]) -> Access:
        """Its own draw's, else the ONE consulted drawer's (`ManifestSelection.draw_owner`)."""

    @typing.overload
    def drawn(self, kind: type[DemoPool]) -> tuple[Sample, ...]: ...
    @typing.overload
    def drawn(self, kind: type[BlockPool]) -> tuple[PoolEntry, ...]: ...
    def drawn(self, kind: type[Pool]) -> tuple[Any, ...]:
        """Its own draw, else the ONE consulted drawer's view of *kind*."""


class NodeMember(Protocol):
    """Every edge to another member is declared here, and ``optimizer_manifest.py::_open_edges`` closes them before a mint; a member subclassing it states only what it holds."""

    @property
    def name(self) -> str:
        """Its row's name on a built member (`built`), its library name on the registered entry (its class's)."""

    @property
    def kind(self) -> NodeKind: ...

    knobs: ClassVar[type[StrictModel]] = StrictModel
    prompt_arity: ClassVar[PromptArity] = "none"
    reads: ClassVar[frozenset[type[StatePart]]] = frozenset()
    writes: ClassVar[frozenset[type[StatePart]]] = frozenset()
    # Every read beyond its own state, knobs and pools it is handed (`NodeContext.read`).
    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset()
    # The pools it draws from, each under the draw that sets its access; read only through `NodeContext.drawn`.
    draws: ClassVar[Mapping[type[Pool], Draw]] = MappingProxyType({})
    # What a row's `member_data` is, where the entry is made of data: `built` validates by it, the landing key hashes it.
    made_of: ClassVar[type[StrictModel] | None] = None
    # Its call states the task, so a start holding no word of one is refused (`mint.py::refuse_untasked`).
    asks_task: ClassVar[bool] = False

    def built(self, node: str, data: Mapping[str, Any] | None) -> NodeMember:
        """This member under row *node*'s name; a row stating `member_data` for a member made of none is refused by its path."""
        if data is not None:
            raise OperatorInputError(
                f"nodes.{node}.member_data: member {self.name!r} is made of no data; state none.",
                code="optimizer_roster_open",
            )
        built = copy.copy(self)
        vars(built)["name"] = node
        return built

    @property
    def consults(self) -> frozenset[type]:
        """The members whose knobs it reads (`NodeContext.knobs`) or whose row it addresses (`NodeContext.row`)."""
        return frozenset()

    @property
    def lever_schemas(self) -> Mapping[str, dict[str, Any]]:
        """The keys it renders beyond its knobs, call keys and prompt fields, which its row may declare as levers
        (`optimizer.param_keys`), each by its wire schema (a JSON Schema whose `type` is the key's)."""
        return {}

    def resolved_levers(self, _laid: Mapping[str, Any]) -> dict[str, Any]:
        """Its laid `lever_schemas` keys as they RESOLVE, the one form its render and the inner cell's identity read."""
        return {}

    def lever_refusals(self, _laid: Mapping[str, Any]) -> list[str]:
        """Why its laid levers cannot render, which selection refuses (`optimizer_manifest.py::_select`)."""
        return []

    def limits(self, _selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        return ()

    def round_facts(self, _selected: SelectedOptimizer, _closing: ClosingRound) -> list[OptimizerFact]:
        """Read off the closing round and what its close read beside it; the close stamps the
        roster's as ``Round.optimizer_facts``."""
        return []

    def refuse_pipeline(self, _schema: PipelineSchema) -> None:
        """Raise where the pipeline holds nothing this member can edit."""
        return None

    def complete(self) -> None:
        """Run where every registry completes (``maintenance/landing.py::complete_registries``)."""
        return None


@dataclass(frozen=True)
class CheckResult:
    """Scored, never gating; ``passed`` is ``None`` where the round asked nothing of the check."""

    check_id: str
    passed: bool | None
    evidence: str


@dataclass(frozen=True)
class ReviewStat:
    """``value`` ``None`` is NOT MEASURED and renders as a dash."""

    name: str
    value: float | str | None
    spec: str = ""


@dataclass(frozen=True)
class ReviewReading:
    """Every list holds one entry per round."""

    checks: list[list[CheckResult]]
    verdict: ReviewStat | None
    stats: tuple[ReviewStat, ...]


@dataclass(frozen=True)
class ClosingRound:
    """A round at its close, with what the close read once beside it (`runner/round.py::close_round`)."""

    round: Round
    line: Sequence[Round]
    """The line's rounds through this one: the origin first, this one last."""
    audits: Sequence[RoundAudit | None]
    """One per round of ``line``; ``None`` where the round made no optimizer call."""
    line_reads: Mapping[str, int]
    """The rows the line had read before this round opened (`Lineage.line_reads`)."""
    framing: TaskDecomposition


@dataclass(frozen=True)
class OptimizerPhase:
    phase: str
    activity: str


class Steer(StateSlice, kind="steer"):
    """What a steering member (`LlmNode.steers`) laid on other nodes' config, by node, in the shape
    the campaign's overlay takes: the round's selection lays it last, never the cycle's config."""

    nodes: dict[str, ManifestNodeOverlay] = Field(default_factory=dict)

    def onto(self, node: str, config: Mapping[str, Any]) -> Steer:
        laid = lay_nodes({n: o.config for n, o in self.nodes.items()}, {node: config})
        return Steer(nodes={n: ManifestNodeOverlay(config=cfg) for n, cfg in laid.items()})


class LlmNode(NodeMember):
    kind: ClassVar[NodeKind] = NodeKind.LLM
    # ``None`` where the node answers in free text; else its row's reply schema (`optimizer_manifest.py::reply_schema`).
    response_model: ClassVar[type[BaseModel] | None] = None
    # Set where its call runs outside the manifest's ``default``.
    phase: ClassVar[OptimizerPhase | None] = None
    # The steer's roster: the config keys it lays mid-run (`Steer`), by the class of the member it lays them on,
    # whose ONE row the roster holds (`NodeContext.row`).
    steers: ClassVar[Mapping[type, frozenset[str]]] = {}

    def bounded_steer(self, _knobs: StrictModel, steer: Mapping[str, Any]) -> dict[str, Any]:
        """A steer onto this node as a round lays it, bounded by its unsteered *_knobs*."""
        return dict(steer)

    def unknown_slots(self, _template: OptimizerPromptTemplate) -> set[str]:
        """The ``{{slot}}`` names its running template holds and its call never fills, which selection refuses."""
        return set()


@dataclass(frozen=True)
class RoundOpening:
    """The walk's lead's facts on its round, by name, as a step's (`StepOpened.facts`)."""

    facts: dict[str, StepFact | None]
    arms: int | None
    replayed: bool


class WalkedMembers(NamedTuple):
    """The seeds and proposers that walk, and whether the operator's seat takes the arms after them."""

    seeds: tuple[Proposer, ...]
    proposers: tuple[Proposer, ...]
    seated: bool


@dataclass(frozen=True)
class RoundWalk:
    """``pipeline`` makes the round's arms; ``seeds`` walk ahead of it into the population it reads; ``gate`` says what of it walks."""

    pipeline: str
    seeds: tuple[Proposer, ...]
    proposers: tuple[Proposer, ...]
    gate: ArmGateMode

    @property
    def members(self) -> tuple[Proposer, ...]:
        return (*self.seeds, *self.proposers)

    @property
    def walked(self) -> WalkedMembers:
        """Under ``author`` the operator's seat takes the arms in their place."""
        if self.gate == "author":
            return WalkedMembers((), (), seated=True)
        return WalkedMembers(self.seeds, self.proposers, seated=self.gate == "review")

    @property
    def steps(self) -> tuple[NodeMember, ...]:
        """``walked`` in the order ``runner/round.py::propose_population`` walks it."""
        walked = self.walked
        return (*walked.seeds, *walked.proposers, *((OPERATOR_SEAT,) if walked.seated else ()))

    @property
    def seeding(self) -> bool:
        return bool(self.seeds) or self.pipeline == INITIAL_POPULATION

    @property
    def lead(self) -> Proposer:
        """The proposer making the round's arms, which states its opening; a seed ahead of it does not."""
        return self.proposers[0]

    @property
    def proposer(self) -> str | None:
        """Its first llm node, whose model the round's opening names; none walks check-in's round."""
        return next((m.name for m in self.members if isinstance(m, LlmNode)), None)


# Generated by `scripts/offline_run.py` from each built-in optimizer's `BehaviourTrace` and
# re-derived by the gate's offline run, which is red on a diff: never hand-edited.
BEHAVIOUR_KEYS_FILE = PACKAGE_ROOT / "assets" / "behaviour_keys.json"
# A committed corpus a reader opens, never a dump: its writer refuses past it.
ESTIMATOR_CORPUS_MAX_BYTES = 1_000_000


class BehaviourKeys(FrozenModel):
    # The world the fingerprints and the estimator were measured in, read by their regeneration
    # alone (`offline_run.py::behaviour_keys`), which drops held fingerprints from another world;
    # no key hashes it.
    world: str
    # By built-in optimizer: the hash of its straight run's trace in `world` and of its member
    # packages' code that run cannot vouch for (`offline_run.py::unrun`).
    fingerprints: dict[str, str]
    # The hash of the L4 leg's inner campaigns in `world`, never its outer's own half: of
    # `estimator_corpus`, the file beside this one holding them, so the key names its input.
    estimator: str
    estimator_corpus: str

    @classmethod
    def held(cls) -> BehaviourKeys:
        keys = cls.model_validate_json(BEHAVIOUR_KEYS_FILE.read_bytes())
        _corpus_held(keys.estimator_corpus, keys.estimator)
        return keys


@functools.cache
def _corpus_held(corpus: str, estimator: str) -> None:
    """Once per process per key, not per read: the writer rewrites the corpus and its key together,
    so a key that once hashed its file vouches for it."""
    text = (BEHAVIOUR_KEYS_FILE.parent / corpus).read_bytes()
    if len(text) >= ESTIMATOR_CORPUS_MAX_BYTES:
        raise ValueError(f"{corpus} holds {len(text):,} bytes, past its bound")
    if stable_hash(json.loads(text)) != estimator:
        raise ValueError(f"{corpus} is not what estimator {estimator} hashes")


@dataclass(frozen=True)
class RoundSamples:
    """The parent's re-score reads ``cells``; the walks read ``order``, a block closing every ``block_size``."""

    cells: list[Sample]
    # What every walk opens on, in the order its race may reorder (`race.py::Test.decide`).
    order: list[Sample]
    block_size: int


@dataclass(frozen=True)
class DrawSize:
    """A walk's ``RoundSamples`` as counted BEFORE any round runs: no ``cells`` where the search split holds none."""

    cells: int
    block_size: int


@dataclass(frozen=True)
class Proposals:
    """The round's ARMS; the population carried between rounds is ``Selection.ranked``, a ``Survivor`` cutting it."""

    proposals: list[Proposal]

    @property
    def individuals(self) -> list[OptSearchPoint]:
        return [p.individual for p in self.proposals]

    def arms(self, round_num: int, held: int) -> dict[ArmKey, Proposed]:
        """Its position counts on from the *held* labels of the round its chain displaced
        (`campaign_store.py::CampaignStore.labels_held`), its total their far end."""
        total = held + len(self.proposals)
        return {
            p.key(round_num, idx): Proposed(
                role=MeasurementRole.PANEL,
                position=ArmPosition(round=round_num, idx=held + idx, total=total),
                individual=p.individual,
                overlay=p.overlay,
                validation_failures=p.validation_failures,
                built_from=p.built_from,
            )
            for idx, p in enumerate(self.proposals)
        }


@dataclass(frozen=True)
class ReadArm:
    """An individual read on a round's cells as a reference: an arm of that round, with its rows."""

    key: ArmKey
    state: Concluded
    rows: CellSheet

    @property
    def individual(self) -> OptSearchPoint:
        return self.state.individual


@dataclass(frozen=True)
class MeasuredRound:
    """A selector keeps from ``electable`` alone; ``cut`` is a budget stop on whose short panels the round still elects."""

    # The panel, in slot order.
    arms: dict[ArmKey, Concluded]
    rows: dict[ArmKey, CellSheet]
    # The declared pick, re-read on the round's draw: every arm's `vs_reference` pairs against it.
    adopted: ReadArm
    # Every arm as the round files it, its walk's rows whole: the panel in slot order, then each reference.
    filed: dict[ArmKey, ReadArm]
    # Each filed arm's fold of those rows (`domain/fitness_fold.py::arm_folds`); none for an arm refused before a cell.
    folds: dict[ArmKey, ArmFold]
    # Each arm (`b`) over the individual it was judged against (`a`).
    vs_reference: dict[ArmKey, PairedReading]
    electable: list[ArmKey]
    coverage_floor: int
    cut: StopLoop | None
    # Each arm and the adopted as the race read them: what θ is fit on.
    raced: dict[ArmKey, CellSheet]
    # What a selector reads a pair of `raced` under in decision scope.
    pairs: RoundPairs


@dataclass(frozen=True)
class Selection:
    """``leading`` is the selector's own, never re-ranked downstream; ``ending`` says how the round
    ends on it (`Election.ending`)."""

    leading: ArmKey | None
    # `adopted` is check-in's alone (`origin.py::CheckInSeat`), which no arm ran against.
    ending: Decided | Literal[RoundEnding.ADOPTED]
    # The arms the election read (`Election.electable`): `MeasuredRound.electable`, or a selector's narrowing of it.
    electable: list[ArmKey]
    # What the selector keeps, best first: the next population, cut by a survival node where the
    # walk names one (`Survivor`), else whole.
    ranked: Sequence[OptSearchPoint]
    # The reading it decided on: a pair it read, or a ranking it decided by (`UnreadPair.ranked_by`).
    deciding_pair: PairedReading | None = None
    # The rule that set each other arm behind `leading` (`Election.behind`).
    behind: dict[ArmKey, ChoiceRule] = field(default_factory=dict)
    # The admission its crown read at (`Election.crowned_at`); a selector whose crown reads at none names none.
    crowned_at: float | None = None


class Sampler(NodeMember, Protocol):
    @property
    def reads_unseen(self) -> bool:
        """Whether its draw reads rows the line never read first (`potter/members.py::unseen_prefix`), a promise a
        line keeps only while its origin and every round's draw fit the search split (`inner/tasks.py::overrun_split`)."""
        return False

    @property
    def size_knob(self) -> str | None:
        """What a caller sizing the panel from outside (an L4 per-round count) writes; ``None`` where no one knob does."""

    def drawn(self, knobs: Any, search: int, pipeline: str) -> DrawSize:
        """The panel a walk of *pipeline* asks for under *knobs*; ``ManifestSelection.round_walk_cells_ceiling`` bounds each walk off it."""

    def seed(self, _ctx: NodeContext, _pool: list[Sample]) -> None:
        """At run init, on the search split: the state its draws read and never write."""
        return None

    def draw(self, ctx: NodeContext, pool: list[Sample]) -> RoundSamples: ...


# What a proposer does with the proposals it is handed: `opens` ignores them and makes the round's
# arms, so it walks first alone; `adds` appends arms to them; `edits` rewrites them and adds none.
Proposing = Literal["opens", "adds", "edits"]


class Proposer(NodeMember, Protocol):
    """Each takes the proposals the one before it returned; the walk's first is handed none."""

    @property
    def proposes(self) -> Proposing:
        """A manifest is refused at load on a walk whose first neither opens nor adds, or that opens later."""

    @property
    def variation_mode(self) -> VariationMode:
        """How it makes a child, which every child it writes records."""

    def arms(self, _selected: SelectedOptimizer) -> int:
        """The arms it adds to its walk, whose arms are the sum and a round's the most of any walk it runs alone; an editor of arms another made adds none."""
        return 0

    def parent_read(self, _panel: DrawSize) -> int:
        """The cells of *panel* it reads the parent on (``Parent.measure``)."""
        return 0

    def opening(self, _ctx: NodeContext, bench: RoundOpening) -> RoundOpening:
        """Asked of the walk's ``lead``: the bench's own, *bench*, unless it keeps a reading of its own."""
        return bench

    async def propose(self, ctx: NodeContext, proposals: Proposals) -> Proposals: ...


@dataclass(frozen=True)
class RaceSnapshot:
    """``p_best`` is a scalar about ``current`` ALONE: a snapshot answers no round-wide question."""

    p_best: float
    current: ArmKey
    n_samples: int
    paired_breakdown: dict[ArmKey, float]


class Eliminator(NodeMember, Protocol):
    @property
    def abort_lenses(self) -> Mapping[str, frozenset[str]]:
        """Each ``abort:<variant>`` the mask's lens offers, by the ``Elimination.context["gate"]`` values it switches off."""

    @property
    def stop_disqualifies(self) -> bool:
        """False where a stop only ends the buying of an arm, which its selector may still read; True takes it out of ``MeasuredRound.electable``."""

    def race(self, ctx: NodeContext, panel: RoundSamples) -> RoundRace: ...


class Selector(NodeMember, Protocol):
    def elects_on(self, selected: SelectedOptimizer, graded: GradedParts) -> str:
        """The campaign part, by name, ``select`` elects on: a knob's (`ElectsOnKnobs`), or the part *graded* gives the
        role it pairs on."""

    def adopted_cells(self, _ctx: NodeContext, panel: RoundSamples, _rows: Mapping[ArmKey, CellSheet]) -> list[Sample]:
        """The cells the bench re-scores the adopted on: all an arm's lift against it can pair on."""
        return panel.cells

    def adopted_read(self, panel: DrawSize) -> int:
        """The most cells ``adopted_cells`` names that no arm's walk buys."""
        return panel.cells

    def admission(self, _selected: SelectedOptimizer) -> float | None:
        """The confidence its crown reads a separation at, which a race's leader lock-in stops at; ``None`` locks none in."""
        return None

    def covered(self, _selected: SelectedOptimizer, cells: CellSheet, _adopted: Collection[str]) -> int:
        """The cells of an arm the round's coverage floor counts, so whether ``select`` can read it at all (a cut round
        none clears is unwound): every scored one, *adopted* holding the cells the adopted answered."""
        return len({cell.key for cell in cells if cells.scored(cell)})

    def select(self, ctx: NodeContext, measured: MeasuredRound) -> Selection: ...


class RankedCells(StateSlice, kind="ranked_cells"):
    """The cells a round's arms rank on, where its optimizer fixes them: one that lacks any is unread."""

    # Sample keys, in the order every round walks them.
    keys: list[str] = Field(default_factory=list)


class RankedWinner(Replayed, kind="ranked_winner"):
    """Every ranking selector's election, filed by the backbone: a replay reads the round's rows and its `RankedCells`."""

    # In walk order, the incumbent never among them.
    arms: list[ArmKey]
    # ``None`` where none stands: the round's best is crowned over no one.
    incumbent: ArmKey | None
    elects_on: str
    # Whether an arm is read on its cells of the line's earlier rounds too.
    whole_line: bool

    def decide(
        self, rows: Mapping[ArmKey, CellSheet], on: StateSlice | None
    ) -> tuple[ArmKey | None, ArmKey | None, dict[ArmKey, ChoiceRule]]:
        """The arm that leads, the arm crowned and what set each other behind: the best is crowned strictly above the
        incumbent's level, the first walked on a tie; a tie never advances, nor does an incumbent no cell reads."""
        cells = on.keys if isinstance(on, RankedCells) else None
        read = {key: at for key in rows if (at := ranked_level(self.elects_on, rows[key], cells)) is not None}
        leading, behind = foremost([key for key in self.arms if key in read], {"ranking": read})
        bar = -math.inf if self.incumbent is None else read.get(self.incumbent, math.inf)
        return leading, None if leading is None or read[leading] <= bar else leading, behind

    def replay(self, ctx: ReplayContext) -> ArmKey | None:
        rd = ctx.round_data
        before = [rr for rr in ctx.line if rr.round < rd.round] if self.whole_line else []
        held = InRunCells([*before, rd])
        rows = {key: held.sheet(key) for key in rd.arms}
        return self.decide(rows, rd.closed_state.slices.get(RankedCells.kind))[1]

    def stands_on(self, outcome: object) -> str | None:
        return cast("str | None", outcome)


def ranked_level(elects_on: str, rows: CellSheet, cells: Sequence[str] | None) -> float | None:
    """The mean of *elects_on* on *cells*, ``None`` where one is missing; on every cell held where none are named."""
    held = compile_expression(elects_on, source="elects_on").cells(rows)
    read = list(held) if cells is None else cells
    return sum(held[key] for key in read) / len(read) if read and held.keys() >= set(read) else None


@dataclass(frozen=True)
class Ranking:
    """What a ranking selector hands the backbone, which reads the levels and crowns (`RankedWinner`)."""

    elects_on: str
    # This round's arms that may win, in walk order.
    arms: Sequence[ArmKey]
    # What it keeps, best first (`Selection.ranked`).
    ranked: Sequence[OptSearchPoint]
    # False where the arms replace the incumbent, whatever it reads.
    incumbent_stands: bool = True
    whole_line: bool = False


class RankingSelector(Selector, Protocol):
    """A peer's selector: it ranks, and the backbone owns the crown, the tie rule, the hold and their record."""

    sees: ClassVar[frozenset[type[CycleRead]]] = frozenset({Lineage, Replay})

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking: ...

    def select(self, ctx: NodeContext, measured: MeasuredRound) -> Selection:
        ranking, incumbent = self.rank(ctx, measured), measured.adopted.key
        inputs = RankedWinner(
            arms=[key for key in ranking.arms if key != incumbent],
            incumbent=incumbent if ranking.incumbent_stands else None,
            elects_on=ranking.elects_on,
            whole_line=ranking.whole_line,
        )
        rows = {key: read.rows for key, read in measured.filed.items()}
        if ranking.whole_line:
            rows = {key: ctx.read(Lineage).own_rows(key).merged(own) for key, own in rows.items()}
        on = ctx.slice(RankedCells) if RankedCells in self.reads else None
        leading, crowned, behind = inputs.decide(rows, on)
        ctx.read(Replay).decide(inputs, crowned)
        return Selection(
            leading=leading,
            ending=RoundEnding.HELD if crowned is None else RoundEnding.CROWNED,
            electable=measured.electable,
            ranked=ranking.ranked,
            # Decided by its ranking: the race's pairing is not what decided it.
            deciding_pair=UnreadPair(state=ReadingState.RANKED, scope=RoleScope.DECISION, ranked_by=self.name),
            behind=behind,
        )


def eliminated_arms(round_result: Round) -> int:
    """The round's arms its race cut."""
    return sum(1 for arm in round_result.proposed.values() if arm_end(arm) == "eliminated")


class Survivor(NodeMember, Protocol):
    """Survival, walked after the selector: what of its ranking the next round carries."""

    def survive(self, ctx: NodeContext, ranked: Sequence[OptSearchPoint]) -> Sequence[OptSearchPoint]: ...


@runtime_checkable
class Initializer(NodeMember, Protocol):
    """A manifest's `run_init` walk: each writes its pool once, before round 0's adapters read it."""

    @property
    def pool(self) -> type[Pool]: ...

    def active(self, selected: SelectedOptimizer) -> list[str]: ...

    def held(self, demo: Sequence[Sample] | None) -> list[PoolEntry]:
        """The entries an ``active`` path may name, given the demo split a mint draws; ``None`` at load, which knows none."""

    def refusal(self, selected: SelectedOptimizer, closed: bool, demo: Sequence[Sample] | None) -> str | None:
        """At load with *demo* ``None``, again before the mint."""

    def initialize(self, ctx: NodeContext) -> None: ...


class Adapter(NodeMember, Protocol):
    """Opens a round, writing onto it off the round before; raises where it lands nothing, re-run until the round halts (`runner/round.py::open_round`)."""

    async def adapt(self, ctx: NodeContext) -> None: ...


class Controller(NodeMember, Protocol):
    """Whether the run STOPS is the bench's (``application/run_stop.py::standing_tripped``); ``act`` may still raise ``StopLoop``."""

    @property
    def fires(self) -> frozenset[type]:
        """The members it runs, each under its own context (``NodeContext.fire``)."""

    def bank_round(self, ctx: NodeContext, round_result: Round) -> str | None:
        """Bank the round at its close into its own state; the rule its close carries, ``None`` where none acts."""

    async def act(self, ctx: NodeContext, cause: str) -> None:
        """On the next round's opening, under its context, on the rule the round before banked."""


class OperatorSeat(NodeMember):
    """The arm gate's seat, the bench's own and no manifest's: an operator's arm is a child it admits as any other (`runner/round.py::author_arm`)."""

    name: ClassVar[str] = "operator_seat"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    variation_mode: ClassVar[VariationMode] = "operator"
    draws: ClassVar[Mapping[type[Pool], Draw]] = MappingProxyType({DemoPool: ShotCap()})


OPERATOR_SEAT = OperatorSeat()


ENTRY_POINT_GROUP = "promptpotter.optimizer_nodes"
"""Published, keyed by the name a manifest row's `member` says: renaming it un-registers every plugin at once."""


def _member_kind(kind: NodeKind) -> NodeKind:
    if kind not in MEMBER_KINDS | {NodeKind.LLM}:
        raise ValueError(f"a member's kind is an llm node's or one of {sorted(MEMBER_KINDS)}")
    return kind


class _MemberShape(BaseModel):
    """A member's declarations as types; `_validate` then checks the rules between them."""

    model_config = ConfigDict(strict=True, extra="forbid", from_attributes=True, arbitrary_types_allowed=True)
    name: Annotated[str, Field(min_length=1)]
    kind: Annotated[NodeKind, AfterValidator(_member_kind)]
    knobs: type[StrictModel]
    prompt_arity: PromptArity
    reads: frozenset[type[StatePart]]
    writes: frozenset[type[StatePart]]
    sees: frozenset[type]
    consults: frozenset[type]
    draws: Mapping[type[Pool], InstanceOf[AccessKnob] | InstanceOf[CountKnob]]


def _validate(obj: object, origin: str) -> NodeMember:
    where = f"optimizer node member {getattr(obj, 'name', None)!r} [{origin}]"
    if isinstance(obj, type):
        raise RuntimeError(f"{where}: a member is an instance, never its class.")
    try:
        shape = _MemberShape.model_validate(obj)
    except ValidationError as exc:
        raise RuntimeError(f"{where}: {exc}") from exc
    sees, draws, knobs = shape.sees, shape.draws, shape.knobs
    if unregistered := [k.__name__ for k in (*shape.reads, *shape.writes, *draws) if not k.__dict__.get("kind")]:
        raise RuntimeError(f"{where}: {unregistered} name no registered `kind`.")
    if unread := [s.__name__ for s in sees if CycleRead not in s.__mro__[1:]]:
        raise RuntimeError(f"{where}: `sees` names {unread}, which are no CycleRead kinds.")
    member = typing.cast("NodeMember", obj)
    if refused := sorted(why for kind in member.sees if (why := kind.refusal(member)) is not None):
        raise RuntimeError(f"{where}: " + "; ".join(refused) + ".")
    reached = {knobs, *(getattr(c, "knobs", None) for c in shape.consults)}
    if not all(d.knobs in reached and d.knob in d.knobs.model_fields for d in draws.values()):
        raise RuntimeError(f"{where}: each draw names a knob of its own or a consulted member's knobs.")
    if Children in sees and Lineage not in sees and DemoPool not in draws:
        raise RuntimeError(
            f"{where}: a child's shots are granted by the `DemoPool` its writer draws or what its "
            "parents hold (`Lineage`), and it declares neither."
        )
    if defaulted := sorted(n for n, f in knobs.model_fields.items() if not f.is_required()):
        raise RuntimeError(
            f"{where}: knobs {defaulted} carry a default. The manifest declares every value, so a code default would "
            "be a second source for one number."
        )
    return member


# The built-ins import this module, so they register from above, where every registry completes
# (`maintenance/landing.py::complete_registries`).
NODE_MEMBERS = Registry(ENTRY_POINT_GROUP, tuple, _validate)


def llm_nodes() -> Mapping[str, LlmNode]:
    return {name: found for name, found in NODE_MEMBERS.table.items() if isinstance(found, LlmNode)}


def unfit_pipeline(selected: SelectedOptimizer, schema: PipelineSchema, connector: str) -> str | None:
    """Why *selected* cannot write the prompt nodes *connector* declares in *schema*, asked before
    a mint spends; ``None`` where it can."""
    prompt_nodes = schema.prompt_nodes()
    if not any(n.open_prompt_fields for n in prompt_nodes) and not any(schema.node_param_keys().values()):
        prompts = (
            "every prompt field is held"
            if prompt_nodes
            else f"no node it runs {list(schema.running)} declares a prompt"
        )
        return (
            f"this campaign leaves its optimizer nothing to edit: {prompts} and no config axis is "
            "open on any node, so each variant would be a no-op. Open one: "
            "`optimizer_narrowing.<node>.<key>.open=true`."
        )
    roster = [node.name for node in prompt_nodes]
    for name in selected.member_nodes:
        arity = selected.member(name).prompt_arity
        if arity == "one" and len(prompt_nodes) != 1:
            return (
                f"optimizer {selected.name!r} node {name!r} rewrites the pipeline's one prompt "
                f"node, and this pipeline's chain has {len(roster)}: {roster}."
            )
        knobs = selected.knobs(name)
        if arity == "none" or not isinstance(knobs, RewriteKnobs):
            continue
        for node in prompt_nodes:
            if knobs.rewrites != "prompt":
                slot: str | None = knobs.rewrites
            elif (slot := node.prompt_info.rewrite_field if node.prompt_info else None) is None:
                return (
                    f"optimizer {selected.name!r} node {name!r} rewrites node {node.name!r}'s whole prompt, and "
                    f"connector {connector!r} declares no field it lands in (`prompt_info.rewrite_field`)."
                )
            if slot not in node.open_prompt_fields:
                return (
                    f"optimizer {selected.name!r} node {name!r} writes {slot!r} into node {node.name!r} on connector "
                    f"{connector!r}, which {'holds' if slot in node.prompt_fields else 'does not declare'} it — set "
                    f"`{'.'.join(node_config_path(name, 'rewrites'))}` to an open field."
                )
    return None
