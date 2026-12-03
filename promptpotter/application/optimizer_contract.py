"""The optimizer plugin contract, below the bench: the two entry-point registries, one Protocol per
node type the bench walks a manifest through (`docs/developer/node-standard.md`), the round types and
knob types they trade. The built-in optimizers register from above (`optimizers/__init__.py`)."""

from __future__ import annotations

import functools
import json
import typing
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import (
    TYPE_CHECKING,
    Annotated,
    Any,
    ClassVar,
    Literal,
    NamedTuple,
    Protocol,
    assert_never,
    cast,
    runtime_checkable,
)

from pydantic import BaseModel, Field

from promptpotter.application.scoring.paired import RoundPairs
from promptpotter.application.scoring.race_protocol import RoundRace
from promptpotter.config.paths import PACKAGE_ROOT, optimizers_root
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.domain.arm_reading import DisplayMetric
from promptpotter.domain.arms import ArmPosition, Concluded, Proposal, Proposed, arm_end
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import ArmGateMode, CampaignConfig, Estimand, Knob
from promptpotter.domain.cell_fold import ScoreSummary
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.opt_search_point import OptSearchPoint, VariationMode
from promptpotter.domain.optimizer_state import StatePart, StateSlice
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
from promptpotter.domain.origin_panel import Decided, Reelection, RoundEnding
from promptpotter.domain.paired_reading import (
    ArmKey,
    PairedReading,
    ReadingState,
    ReadPair,
    UnreadPair,
)
from promptpotter.domain.phase_acts import StepFact
from promptpotter.domain.pipeline_params import lay_nodes
from promptpotter.domain.pipeline_schema import (
    INITIAL_POPULATION,
    MEMBER_KINDS,
    ManifestNodeOverlay,
    NodeKind,
    PipelineSchema,
)
from promptpotter.domain.pool import Access, DemoPool, Pool, PoolEntry
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.round import OptimizerFact, Round
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.stop import StopLoop
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
from promptpotter.shared.plugin_registry import Registry

if TYPE_CHECKING:
    import random

    from promptpotter.domain.connector import MeasuredUnit
    from promptpotter.domain.failures import RuntimeFailure, ValidationFailure
    from promptpotter.domain.fork import ForkDecline
    from promptpotter.domain.opt_search_point import EvidenceGrounding, Locus
    from promptpotter.domain.optimizer_state import RoundOutput
    from promptpotter.domain.optimizer_template import FilledPrompt
    from promptpotter.domain.paired_reading import RoundArm
    from promptpotter.domain.phase_acts import FitnessFact, StepClosed, StepOpened
    from promptpotter.domain.pipeline_schema import LocusKind, PipelineNode
    from promptpotter.domain.pool import BlockPool
    from promptpotter.domain.records import CycleRecord
    from promptpotter.domain.records.decision import DecisionInputs
    from promptpotter.domain.records.rounds import RoundClosedRecord
    from promptpotter.domain.ruler import AbilityReading, DeltaRuler
    from promptpotter.domain.scoring import GradedCell
    from promptpotter.domain.search_point import JobSearchPoint, TaskDecomposition
    from promptpotter.domain.value_tree import Delivery

# Gravest first: a pairing no run may take, an ill-defined statistic, a silent waste.
CouplingSeverity = Literal["refused", "collision", "inert"]


@dataclass(frozen=True)
class MemberCoupling:
    """``predicate`` is True in the VIOLATING combination; its third argument is the manifest file's knobs, before any overlay, its fourth the roster they run in. A ``refused`` one reads no bench knob, so every selection asks it (`optimizer_manifest.py::_select`), its config ``None``."""

    name: str
    knobs: tuple[str, ...]
    bench_knobs: tuple[str, ...]
    estimand: Estimand
    relation: str
    consequence: str
    severity: CouplingSeverity
    predicate: Callable[[CampaignConfig | None, Any, Any, SelectedOptimizer], bool]

    def __post_init__(self) -> None:
        assert self.severity != "refused" or not self.bench_knobs, (
            f"{self.name}: a refused coupling is asked at the selection, which reads no bench knob"
        )


# How many of the pipeline's prompt nodes a member writes: a `one` refuses any other roster before the mint.
PromptArity = Literal["none", "one", "each"]


class Omittable:
    """``Annotated`` metadata on a knob an install's manifest may omit (its shadow of an older
    shipped one): the code default is its one source, and no shipped manifest declares it."""


class RewriteKnobs(StrictModel):
    rewrites: Annotated[str, Knob(Estimand.SEARCH)] = Field(
        min_length=1,
        description="Which loci of a prompt node the reply replaces. `prompt`: the whole prompt "
        "as one text — the model is shown every field rendered together, its reply lands in the "
        "field the node declares as its `prompt_info.rewrite_field` and the node's other open "
        "fields empty, as the papers' one-text prompts do. A field's name: that field alone — "
        "the model is shown it alone, and the child inherits every other locus from its first "
        "parent. Every prompt node the member rewrites leaves the field open, or the campaign is "
        "refused before it mints.",
    )


class ShotKnobs(StrictModel):
    k_max: Annotated[int, Knob(Estimand.SEARCH)] = Field(
        ge=0,
        description="The most shots an individual this node writes may carry; 0 withdraws the "
        "demo pool from it.",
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
    def arms_per_round(self) -> int: ...
    @property
    def selector(self) -> Selector: ...

    def knobs(self, name: str) -> StrictModel: ...
    def knobs_of[T: StrictModel](self, name: str, kind: type[T]) -> T: ...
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
    def parent(self) -> OptSearchPoint: ...
    @property
    def origin(self) -> OptSearchPoint: ...
    @property
    def population(self) -> Sequence[OptSearchPoint]: ...
    def parents(self, child: OptSearchPoint) -> list[OptSearchPoint]:
        """The individuals *child*'s lineage names: population members first, else arms a closed round measured."""

    @property
    def measured(self) -> tuple[OptSearchPoint, ...]:
        """The campaign's measured individuals as a pool."""

    def theta(self, individual_id: str) -> float | None:
        """θ on ONE scale over every cell the pool holds of it, so any two compare."""

    @property
    def rounds(self) -> Sequence[Round]:
        """Sealed: a round's optimizer state opens only through ``recall`` / ``slice``, which check what the node declares."""

    def stood_on_reading(self, at: RoundArm) -> PairedReading:
        """*at*'s arm (`b`) over the arm the line stands on (`a`), on the cells both hold."""

    def reelected(
        self, at: RoundArm, reelection: Reelection, reading: ReadPair
    ) -> RoundClosedRecord:
        """Round *at* restated as ending ``reelected`` on its arm, on the *reading* it stood on."""

    def branch_round(self, *, changing: bool) -> int | ForkDecline:
        """The closed round a fork of this line stands on (UCB over the campaign's lineage), else why none may."""


class Parent(CycleRead, Protocol):
    @property
    def point(self) -> JobSearchPoint: ...
    @property
    def own_rows(self) -> CellSheet: ...
    @property
    def fitness(self) -> FitnessFact | None:
        """What the parent SCORED the round it last ended on, in its scorer's unit, never a θ
        reading; ``None`` is unmeasured."""

    async def measure(self, individual_id: str, cells: list[Sample]) -> CellSheet: ...


class AxisMemory(Protocol):
    """What the campaign's axis memory says of the axes its rounds moved (`intelligence/indexes/axis.py::AxisIndex`)."""

    def peaked_axes(self) -> frozenset[str]: ...
    def digest(self, *, only: LocusKind | None) -> dict[str, str] | None: ...


class Ruler(CycleRead, Protocol):
    @property
    def delta_ruler(self) -> DeltaRuler | None:
        """The δ scale the round's election reads, its parent line's rows left out; ``None`` is cold."""

    def frontier(self, sheet: CellSheet) -> AbilityReading | None:
        """*sheet*'s θ on that scale."""

    @property
    def axes(self) -> AxisMemory | None: ...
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
        """This cycle's, in the meter's units; a FLOOR while unpriced tokens are outstanding."""


class Transcript(NamedTuple):
    heading: str
    text: str


class Target(CycleRead, Protocol):
    """The pipeline the run measures, as the bench resolved it."""

    def transcript(self, cell: GradedCell) -> Transcript | None:
        """What a row's run said: an L4 cell's inner campaign, read where it ran and once per
        reader, else the model's reasoning."""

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
    @property
    def prompt_delivery(self) -> Delivery: ...
    def graded(self, cells: Iterable[GradedCell]) -> CellSheet:
        """*cells* as a sheet of the session's scorer, the one every row a member holds was graded by."""

    @property
    def cell_formula(self) -> str: ...
    @property
    def matcher(self) -> str | None: ...
    def pack_entries(self, names: Sequence[str]) -> dict[str, PoolEntry]:
        """The entries of packs *names* in the run's account that the run admits, by content id."""

    def runtime_failures(self) -> list[RuntimeFailure]: ...
    def earned_blocks(self) -> Mapping[str, tuple[str, ...]]:
        """By prompt field, the blocks runs sharing the origin's answer space measured as a lift."""

    @property
    def nodes_ran(self) -> frozenset[str] | None:
        """Each node a graded cell's run banked a call of; ``None`` where no cell files that fact
        (unobserved, never "no node ran")."""


class Calls(CycleRead, Protocol):
    """Its own node's model, called under the run's ledger and reuse cache."""

    @classmethod
    def refusal(cls, member: NodeMember) -> str | None:
        return None if member.kind is NodeKind.LLM else "only an llm node calls a model"

    def prompt(self, node: str | None = None) -> OptimizerPromptTemplate:
        """The one text *node* (its own, unnamed) runs under the cycle's selection."""

    def levers(self, node: str | None = None) -> dict[str, Any]:
        """*node*'s (its own, unnamed) levers as the round's selection laid them."""

    async def ask(self, prompt: str, idx: int | None = None) -> str: ...
    async def answer[M: BaseModel](
        self,
        reply: type[M],
        filled: FilledPrompt,
        *,
        response_schema: dict[str, Any] | None = None,
    ) -> M:
        """Its own template filled with *filled*, bound to *reply* or raised as one parse failure."""

    async def ask_each(self, prompts: Mapping[int, str]) -> list[str]:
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
        hosted_by: str | None = None,
    ) -> Proposal:
        """*overlay* lays config over the FIRST parent's. *hosted_by* names the LLM node whose reply decided the child."""

    def edit(
        self,
        proposal: Proposal,
        *,
        prompt_loci: Mapping[Locus, Any] | None = None,
        overlay: dict[str, dict[str, Any]] | None = None,
        take: Mapping[Locus, int] | None = None,
        changes_description: str | None = None,
    ) -> Proposal:
        """*overlay* lays config over the proposal's own; *take* names each locus's donor by position in its parents."""


class Replay(CycleRead, Protocol):
    """What a resume re-derives as the run first did: its seeded draws and its decisions."""

    def rng(self, tag: str = "") -> random.Random: ...
    def decide[O](self, inputs: DecisionInputs, outcome: O) -> O:
        """A resume re-derives it only where *inputs* is ``Replayed``; else it is archived."""


class Progress(CycleRead, Protocol):
    """What the operator watches it do: its phases and its race's standing."""

    def phase(
        self, phase: str, step: Literal["enter", "exit"], act: StepOpened | StepClosed
    ) -> None: ...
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

    def fire(self, member: type) -> NodeContext:
        """The context a fired member runs under, its own, declared by this controller's ``fires``."""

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
    def name(self) -> str: ...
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
    couplings: ClassVar[tuple[MemberCoupling, ...]] = ()
    # `{row: count}` of declared surface no manifest shows, which `complexity_ledger` sums.
    priced_surface: ClassVar[Mapping[str, int]] = MappingProxyType({})

    @property
    def consults(self) -> frozenset[type]:
        """The members whose knobs it reads (`NodeContext.knobs`), and nothing else of theirs."""
        return frozenset()

    def limits(self, _selected: SelectedOptimizer) -> tuple[OptimizerLimit, ...]:
        return ()

    def round_facts(
        self, _selected: SelectedOptimizer, _round_result: Round
    ) -> list[OptimizerFact]:
        """Read off the round file ALONE; the close stamps the roster's as ``Round.optimizer_facts``."""
        return []

    def refuse_pipeline(self, _schema: PipelineSchema) -> None:
        """Raise where the pipeline holds nothing this member can edit."""
        return None

    def complete(self) -> None:
        """Run where every registry completes (``maintenance/landing.py::complete_registries``)."""
        return None


@dataclass(frozen=True)
class CheckResult:
    """Scored, never gating."""

    check_id: str
    passed: bool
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
    check_ids: tuple[str, ...]
    verdict: ReviewStat | None
    stats: tuple[ReviewStat, ...]


@dataclass(frozen=True)
class OptimizerPhase:
    phase: str
    node: str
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
    # ``None`` where the node answers in free text; else ``build_optimizer_schemas.py`` writes its schema.
    response_model: ClassVar[type[BaseModel] | None] = None
    # Set where its call runs outside the manifest's ``default``.
    phase: ClassVar[OptimizerPhase | None] = None
    # The steer's roster: the config keys it lays mid-run (`Steer`), by the node it lays them on.
    steers: ClassVar[Mapping[str, frozenset[str]]] = {}
    # Config keys beyond the call keys and prompt fields an overlay of this node may lay, by JSON type.
    outer_levers: ClassVar[Mapping[str, str]] = {}

    def resolved_levers(self, _declared: Mapping[str, Any]) -> dict[str, Any]:
        """Its laid levers as they RESOLVE, the one form its render and the inner cell's identity read."""
        return {}

    def bounded_steer(self, _knobs: StrictModel, steer: Mapping[str, Any]) -> dict[str, Any]:
        """A steer onto this node as a round lays it, bounded by its unsteered *_knobs*."""
        return dict(steer)

    def lever_refusals(self, _declared: Mapping[str, Any]) -> list[str]:
        """Why its laid levers cannot render, which selection refuses (`optimizer_manifest.py::_select`)."""
        return []

    def unknown_slots(self, _template: OptimizerPromptTemplate) -> set[str]:
        """The ``{{slot}}`` names its running template holds and its call never fills, which selection refuses."""
        return set()


@dataclass(frozen=True)
class RoundOpening:
    """The walk's lead's facts on its round, by name, as a step's (`StepOpened.facts`)."""

    facts: dict[str, StepFact | None]
    arms: int | None
    replayed: bool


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
    def walked(self) -> tuple[tuple[Proposer, ...], tuple[Proposer, ...], bool]:
        """The seeds and proposers that walk, and whether the operator's seat takes the arms after them: under ``author``, in their place."""
        match self.gate:
            case "off":
                return self.seeds, self.proposers, False
            case "review":
                return self.seeds, self.proposers, True
            case "author":
                return (), (), True
            case unreachable:
                assert_never(unreachable)

    @property
    def steps(self) -> tuple[NodeMember, ...]:
        """``walked`` in the order ``runner/round.py::propose_population`` walks it."""
        seeds, proposers, seated = self.walked
        return (*seeds, *proposers, *((OPERATOR_SEAT,) if seated else ()))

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
        return next((m.name for m in self.members if m.kind is NodeKind.LLM), None)


# Generated by `scripts/offline_run.py` from each built-in optimizer's `BehaviourTrace` and
# re-derived by the gate's offline run, which is red on a diff: never hand-edited.
BEHAVIOUR_KEYS_FILE = PACKAGE_ROOT / "assets" / "behaviour_keys.json"
# A committed corpus a reader opens, never a dump: its writer refuses past it.
ESTIMATOR_CORPUS_MAX_BYTES = 1_000_000


class BehaviourKeys(FrozenModel):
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

    @property
    def cell_estimator(self) -> str:
        """What reads an L4 cell's number (`InnerCells.estimator`): the L4 leg's inner behaviour in its world."""
        return stable_hash([self.estimator, self.world])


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
    order: list[Sample]
    block_size: int
    # The rest of the sampler's pool, its crowning cells dropped: what a race may take past `order`.
    pool: Sequence[Sample] = ()

    @property
    def walked(self) -> list[Sample]:
        """Every row a walk opens on; it takes ``len(order)`` of them, in the order its race chooses."""
        return [*self.order, *self.pool]

    def read_on(self, rows: Mapping[ArmKey, CellSheet]) -> list[Sample]:
        """``cells``, then each row of the pool an arm took past them: what the round reads a reference on."""
        taken = {cell.key for sheet in rows.values() for cell in sheet}
        return [*self.cells, *(s for s in self.pool if s.key in taken)]


@dataclass(frozen=True)
class DrawSize:
    """A walk's ``RoundSamples`` as counted BEFORE any round runs: no ``cells`` where the search split holds none."""

    cells: int
    block_size: int
    # The most rows of ``RoundSamples.pool`` a race may take past ``order``, as ``pool`` defaults.
    pool: int = 0


@dataclass(frozen=True)
class Proposals:
    """The round's ARMS; the population carried between rounds is ``Selection.ranked``, a ``Survivor`` cutting it."""

    proposals: list[Proposal]

    @property
    def individuals(self) -> list[OptSearchPoint]:
        return [p.individual for p in self.proposals]

    def arms(self, round_num: int) -> dict[ArmKey, Proposed]:
        """An individual proposed twice is one arm, at its first slot."""
        arms: dict[ArmKey, Proposed] = {}
        for idx, p in enumerate(self.proposals):
            arms.setdefault(
                p.key(round_num, idx),
                Proposed(
                    role=MeasurementRole.PANEL,
                    position=ArmPosition(round=round_num, idx=idx, total=len(self.proposals)),
                    individual=p.individual,
                    overlay=p.overlay,
                    validation_failures=p.validation_failures,
                ),
            )
        return arms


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
    parent: ReadArm
    # Every arm as the round files it, its walk's rows whole: the panel in slot order, then each reference.
    filed: dict[ArmKey, ReadArm]
    # Each filed arm's fold of those rows (`domain/fitness_fold.py::arm_folds`); none for an arm refused before a cell.
    folds: dict[ArmKey, ScoreSummary]
    # Each arm (`b`) over the individual it was judged against (`a`).
    vs_reference: dict[ArmKey, PairedReading]
    electable: list[ArmKey]
    coverage_floor: int
    cut: StopLoop | None
    # The origin panel's sample key by slot; `on_panel` holds each member's rows there beside its draw.
    origin_panel: dict[int, str]
    on_panel: dict[str, CellSheet]
    # Each arm and the parent as the race read them (`Round.raced`): what θ is fit on.
    raced: dict[ArmKey, CellSheet]
    # What a selector reads a pair of `raced` under in decision scope.
    pairs: RoundPairs

    @property
    def labels(self) -> dict[ArmKey, str]:
        return {key: arm.label for key, arm in self.arms.items()}


@dataclass(frozen=True)
class Selection:
    """``leading`` is the selector's own, never re-ranked downstream; ``ending`` says how the round
    ends on it (`Election.ending`)."""

    leading: ArmKey | None
    # `adopted` is check-in's alone (`origin.py::CheckInSeat`), which no arm ran against.
    ending: Decided | Literal[RoundEnding.ADOPTED]
    # The arms that entered the election, which a selector narrowing `MeasuredRound.electable` counts.
    electable: int
    # What the selector keeps, best first: the next population, cut by a survival node where the
    # walk names one (`Survivor`), else whole.
    ranked: Sequence[OptSearchPoint]
    # The reading it decided on: a pair it read, or a ranking it decided by (`UnreadPair.ranked`).
    deciding_pair: PairedReading | None = None


class Sampler(NodeMember, Protocol):
    @property
    def size_knob(self) -> str | None:
        """What a caller sizing the panel from outside (an L4 per-round count) writes; ``None`` where no one knob does."""

    def drawn(self, knobs: Any, search: int, pipeline: str) -> DrawSize:
        """The panel a walk of *pipeline* asks for under *knobs*; ``SelectedOptimizer.round_walk_cells_ceiling`` bounds each walk off it."""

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
    @property
    def elects_on(self) -> DisplayMetric:
        """The scoreboard column ``select`` elects on — the nearest the bench serves where its objective is its own."""

    @property
    def elects_partial(self) -> bool:
        """Whether ``select`` CAN elect on panels a budget stop cut short; whether the round MAY is ``panel_gate``'s. Neither, and the cut round is unwound."""

    def parent_cells(
        self, _ctx: NodeContext, panel: RoundSamples, rows: Mapping[ArmKey, CellSheet]
    ) -> list[Sample]:
        """The cells the bench re-scores the parent on: all an arm's lift against it can pair on."""
        return panel.read_on(rows)

    def parent_read(self, panel: DrawSize) -> int:
        """The most of *panel*'s cells ``parent_cells`` names that no arm's walk buys."""
        return panel.cells

    def admission(self, _selected: SelectedOptimizer) -> float | None:
        """The ``P(θ_arm > θ_parent)`` ``select`` promotes at, which a race's leader lock-in stops at; ``None`` locks none in."""
        return None

    def covered(
        self, _selected: SelectedOptimizer, cells: CellSheet, _parent: Collection[str]
    ) -> int:
        """The cells of an arm the round's coverage floor counts, so whether ``select`` can read it
        at all (a cut round none clears is unwound): every scored one, *parent* holding the cells
        the parent answered."""
        return len({cell.key for cell in cells if cell.scored})

    def select(self, ctx: NodeContext, measured: MeasuredRound) -> Selection: ...


@dataclass(frozen=True)
class Ranking:
    """A ranking selector's reading of its round, on its own objective: the backbone crowns off it
    (`RankingSelector.select`)."""

    # Every candidate it keeps, by id, on the score its crown ranks: the incumbent where read.
    standing: Mapping[ArmKey, float]
    # This round's arms it read, in walk order, on that score: a held round leads with the best.
    arms: Mapping[ArmKey, float]
    # What it keeps, best first (`Selection.ranked`).
    ranked: Sequence[OptSearchPoint]


class RankingSelector(Selector, Protocol):
    """A peer's selector: it ranks, and the backbone owns the crown, the tie rule and the hold."""

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking: ...

    def select(self, ctx: NodeContext, measured: MeasuredRound) -> Selection:
        """The top of the standing is crowned where it is this round's arm, the first walked on a
        tie. A tie never advances: the incumbent at the top holds, as does a round none stands in.
        A held round leads with its best arm but the incumbent, the first walked on a tie."""
        ranking, incumbent = self.rank(ctx, measured), measured.parent.key
        top = max(ranking.standing.values(), default=None)
        leaders = {cid for cid, score in ranking.standing.items() if score == top}
        crown = (
            None
            if incumbent in leaders
            else next((key for key in ranking.arms if key in leaders), None)
        )
        if leaders and incumbent not in leaders and crown is None:
            raise ValueError(
                f"{self.name}: the best standing is neither the incumbent nor this round's"
            )
        challengers = {key: s for key, s in ranking.arms.items() if key != incumbent}
        return Selection(
            leading=crown or max(challengers, key=challengers.__getitem__, default=None),
            ending=RoundEnding.HELD if crown is None else RoundEnding.CROWNED,
            electable=len(measured.electable),
            ranked=ranking.ranked,
            # Decided by its ranking: the race's pairing is not what decided it.
            deciding_pair=UnreadPair.of(
                ReadingState.RANKED, scope=RoleScope.DECISION, ranked_by=self.name
            ),
        )


def eliminated_arms(round_result: Round) -> int:
    """The round's arms its race cut."""
    return sum(1 for arm in round_result.proposed.values() if arm_end(arm) == "eliminated")


class Survivor(NodeMember, Protocol):
    """Survival, walked after the selector: what of its ranking the next round carries."""

    def survive(
        self, ctx: NodeContext, ranked: Sequence[OptSearchPoint]
    ) -> Sequence[OptSearchPoint]: ...


class MintFacts(NamedTuple):
    """What a pool is refused against before a mint, and nothing at load knows."""

    demo: Sequence[Sample]
    admits: frozenset[Presumption]
    shelf: PackShelf


@runtime_checkable
class Initializer(NodeMember, Protocol):
    """A manifest's `run_init` walk: each writes its pool once, before round 0's adapters read it."""

    @property
    def pool(self) -> type[Pool]: ...

    def starting_content(
        self, selected: SelectedOptimizer, admits: frozenset[Presumption], shelf: PackShelf
    ) -> object:
        """What it can seed from beside the run's own data, which ``Treatment.behaviour`` hashes: only what ``active`` keeps of what *admits* lets in off *shelf*."""

    def active(self, selected: SelectedOptimizer) -> list[str]: ...

    def packs(self, selected: SelectedOptimizer) -> list[str] | None:
        """The block packs its pool draws from, in draw order; ``None`` where it draws from no shelf."""

    def held(self, selected: SelectedOptimizer, mint: MintFacts | None) -> list[PoolEntry]:
        """The entries an ``active`` path may name: at load with no *mint*, every one any run admits."""

    def refusal(
        self, selected: SelectedOptimizer, closed: bool, mint: MintFacts | None
    ) -> str | None:
        """At load with ``mint`` ``None``, again before the mint."""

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


@runtime_checkable
class Reviewer(NodeMember, Protocol):
    """The member whose reading the readout's review prints; a roster holds at most one, and none says N/A."""

    def review(
        self,
        rounds: list[Round],
        audits: list[RoundAudit | None],
        *,
        context_object: list[str],
    ) -> ReviewReading: ...


class OperatorSeat(NodeMember):
    """The arm gate's seat, the bench's own and no manifest's: an operator's arm is a child it admits as any other (`runner/round.py::author_arm`)."""

    name: ClassVar[str] = "operator_seat"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    variation_mode: ClassVar[VariationMode] = "operator"
    draws: ClassVar[Mapping[type[Pool], Draw]] = MappingProxyType({DemoPool: ShotCap()})


OPERATOR_SEAT = OperatorSeat()


ENTRY_POINT_GROUP = "promptpotter.optimizer_nodes"
"""Published, keyed by manifest node name: renaming it un-registers every plugin at once."""

_MEMBER_KINDS = MEMBER_KINDS | {NodeKind.LLM}


def _validate(obj: object, origin: str) -> NodeMember:
    name = getattr(obj, "name", None)
    if isinstance(obj, type) or not isinstance(name, str) or not name:
        raise RuntimeError(
            f"[{origin}] resolved to {obj!r}: a member is an instance naming the manifest node it "
            "answers in `name`."
        )
    where = f"optimizer node member {name!r} [{origin}]"
    if getattr(obj, "kind", None) not in _MEMBER_KINDS:
        raise RuntimeError(f"{where}: kind must be one of {sorted(_MEMBER_KINDS)}.")
    knobs = getattr(obj, "knobs", None)
    if not (isinstance(knobs, type) and issubclass(knobs, StrictModel)):
        raise RuntimeError(f"{where}: `knobs` must be a StrictModel subclass.")
    if getattr(obj, "prompt_arity", None) not in typing.get_args(PromptArity):
        raise RuntimeError(
            f"{where}: `prompt_arity` must be one of {typing.get_args(PromptArity)}."
        )
    for declared in ("reads", "writes"):
        parts = getattr(obj, declared, None)
        if not isinstance(parts, frozenset) or not all(
            isinstance(s, type) and issubclass(s, StatePart) and s.__dict__.get("kind")
            for s in parts
        ):
            raise RuntimeError(
                f"{where}: `{declared}` must be a frozenset of registered StatePart kinds."
            )
    sees = getattr(obj, "sees", None)
    if not isinstance(sees, frozenset) or not all(
        isinstance(s, type) and CycleRead in s.__mro__[1:] for s in sees
    ):
        raise RuntimeError(f"{where}: `sees` must be a frozenset of CycleRead kinds.")
    member = typing.cast("NodeMember", obj)
    if refused := sorted(why for kind in sees if (why := kind.refusal(member)) is not None):
        raise RuntimeError(f"{where}: " + "; ".join(refused) + ".")
    consults = getattr(obj, "consults", None)
    if not isinstance(consults, frozenset) or not all(isinstance(c, type) for c in consults):
        raise RuntimeError(f"{where}: `consults` must be a frozenset of member classes.")
    reached = {knobs, *(getattr(c, "knobs", None) for c in consults)}
    draws = getattr(obj, "draws", None)
    if not isinstance(draws, Mapping) or not all(
        isinstance(pool, type)
        and issubclass(pool, Pool)
        and pool.__dict__.get("kind")
        and isinstance(draw, KnobDraw)
        and draw.knobs in reached
        and draw.knob in draw.knobs.model_fields
        for pool, draw in draws.items()
    ):
        raise RuntimeError(
            f"{where}: `draws` must map registered Pool kinds to an AccessKnob or CountKnob "
            "naming a knob of its own or a consulted member's knobs."
        )
    if Children in sees and Lineage not in sees and DemoPool not in draws:
        raise RuntimeError(
            f"{where}: a child's shots are granted by the `DemoPool` its writer draws or what its "
            "parents hold (`Lineage`), and it declares neither."
        )
    if defaulted := sorted(
        n
        for n, f in knobs.model_fields.items()
        if not f.is_required() and not any(isinstance(m, Omittable) for m in f.metadata)
    ):
        raise RuntimeError(
            f"{where}: knobs {defaulted} carry a default. The manifest declares every value, so "
            "a code default would be a second source for one number."
        )
    return member


# The built-ins import this module, so they register from above, where every registry completes
# (`maintenance/landing.py::complete_registries`).
NODE_MEMBERS = Registry(ENTRY_POINT_GROUP, tuple, _validate)


MANIFEST_ENTRY_POINT_GROUP = "promptpotter.optimizer_manifests"
"""Published, keyed by manifest name: renaming it un-registers every plugin at once."""


class ManifestDir(NamedTuple):
    # What `optimization.optimizer` selects.
    name: str
    directory: Path


def _validate_manifest(obj: object, origin: str) -> ManifestDir:
    if not isinstance(obj, ManifestDir) or not obj.name or not obj.directory.is_dir():
        raise RuntimeError(
            f"[{origin}] resolved to {obj!r}: an optimizer manifest is a `ManifestDir` naming "
            "what `optimization.optimizer` selects and the directory holding its pipeline.yaml."
        )
    return obj


def _manifests() -> Iterator[tuple[str, object]]:
    for directory in sorted(optimizers_root().iterdir()):
        if (directory / "pipeline.yaml").is_file():
            yield str(directory), ManifestDir(directory.name, directory)


MANIFESTS = Registry(MANIFEST_ENTRY_POINT_GROUP, _manifests, _validate_manifest)


def llm_nodes() -> Mapping[str, LlmNode]:
    return {name: found for name, found in NODE_MEMBERS.table.items() if isinstance(found, LlmNode)}


def unfit_pipeline(
    selected: SelectedOptimizer, schema: PipelineSchema, connector: str
) -> str | None:
    """Why *selected* cannot write the prompt nodes *connector* declares in *schema*, asked before
    a mint spends; ``None`` where it can."""
    prompt_nodes = schema.prompt_nodes()
    if not any(n.open_prompt_fields for n in prompt_nodes) and not any(
        schema.node_param_keys().values()
    ):
        prompts = (
            "every prompt field is held"
            if prompt_nodes
            else f"no node it runs {list(schema.running)} declares a prompt"
        )
        return (
            f"this campaign leaves its optimizer nothing to edit: {prompts} and no config axis is "
            "open on any node, so each variant would be a no-op. Open a prompt field "
            "(`prompt_fields_held`) or a config axis (`param_keys`) in `optimizer_narrowing`."
        )
    roster = [node.name for node in prompt_nodes]
    for name in selected.member_nodes:
        arity = NODE_MEMBERS.get(name).prompt_arity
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
                    f"optimizer {selected.name!r} node {name!r} rewrites node {node.name!r}'s "
                    f"whole prompt, and connector {connector!r} declares no field it lands in "
                    "(`prompt_info.rewrite_field`)."
                )
            if slot not in node.open_prompt_fields:
                return (
                    f"optimizer {selected.name!r} node {name!r} writes {slot!r} into node "
                    f"{node.name!r} on connector {connector!r}, which "
                    f"{'holds' if slot in node.prompt_fields else 'does not declare'} it — set "
                    f"`optimization.nodes.{name}.config.rewrites` to an open field."
                )
    return None
