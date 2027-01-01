"""What a launch wired and run init resolved: the run's wiring, its locked scoring, its resolved pipeline."""

from collections.abc import Mapping
from typing import Annotated, Any, ClassVar, Literal

from pydantic import Field

from promptpotter.domain.bench import BenchColumn
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.evaluator import BoundValue
from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.pipeline_params import NodeCall, OperatorCall, lay_nodes
from promptpotter.domain.pipeline_parsing import merge_node_blocks, parse_dataset_declaration
from promptpotter.domain.pipeline_schema import OUTPUT_CONTRACT_KEYS, ParamLayer, PipelineSchema
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import SpawnedBy
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.treatment import Treatment


class MovedDefault(FrozenModel):
    """One leaf this launch lays other than the launch before filed it; ``None`` where a side lays none."""

    path: str
    filed: Any
    now: Any


class DefaultsDrift(FrozenModel):
    """What the run's treatment lays that moved since the launch before, so this launch runs today's
    value under the same declaration, whose bench defaults it filed; filed at that launch alone."""

    # Each leaf of the optimizer's manifest (`RunWiringRecord.manifest_laid`) that moved.
    manifest: list[MovedDefault]
    # Each other part of the treatment that differs, of which no value is filed: a prompt hash, `behaviour`.
    parts: list[str]

    def moved(self) -> list[str]:
        """Each leaf that moved, filed → now, and each other part of the treatment that did."""
        return [*(f"{leaf.path}: {leaf.filed!r} → {leaf.now!r}" for leaf in self.manifest), *self.parts]


class BackendRevision(FrozenModel):
    """What a launch read of the backend's revision, beside the one its connector was written against."""

    expected: str
    # `None`: the backend answered with none, or could not be asked (`unread`).
    reported: str | None
    # Why it could not be asked: the failure's class alone, since its message names the backend's address.
    unread: str | None

    def drift(self) -> str | None:
        """``None`` where the backend runs the revision expected; else what differs, in a sentence."""
        if self.reported == self.expected:
            return None
        if self.unread is not None:
            said = f"its revision could not be read ({self.unread})"
        else:
            said = f"it reports revision {self.reported or 'none'}"
        return f"the backend's connector expects revision {self.expected}, and {said}"


# What a launch files of its optimizer's manifest is what it RAN (`optimizer_manifest.py::ManifestSelection.manifest_laid`):
# a row's prose, or its `optimizer` block, a permission, is no leaf, so a menu that moved is no drift.
_RanLeaf = Annotated[
    str,
    Field(pattern=r"^(nodes\.[^.]+\.(type|member|member_data)|knobs|pipelines|name|initial_population_walks)(\.|$)"),
]


class RunWiringRecord(CycleRecord):
    """LAST wins, over the whole chain: a fork stands on its parent's until its own lands."""

    record_type: Literal["run_wiring"] = "run_wiring"
    round_walk_cells_ceiling: int
    # DISPLAY only: seeds a surface's metric toggle; the selector decides on its own objective.
    display_metric: BenchColumn
    elects_on: str
    max_cells_in_flight: int
    measured_unit: MeasuredUnit
    # The optimizer's gateway node: every scoring pass of the run, the origin's included, runs as it.
    measurement_node: str
    # The launch's declared budget and its optimizer's own bounds; the standing patches lay over them.
    budget: Budget
    optimizer_limits: list[OptimizerLimit]
    # What the launch ran that its declaration did not state: its treatment, and by dotted path the
    # leaves of its optimizer's manifest (`ManifestSelection.manifest_laid`).
    treatment: Treatment
    manifest_laid: dict[_RanLeaf, Any]
    # `None`: nothing moved since the launch before (a mint has none).
    defaults_drift: DefaultsDrift | None
    # `None` where the connector checks no revision; a drift is served, never refused (`wiring.py`).
    backend_revision: BackendRevision | None
    # The outer work-item this launch was seated to measure (`run_handles.py::Spawner.seated_by`); `None`
    # outside an L4 seat. Each seat's own: one inner campaign is seated again by later outer asks.
    seated_by: SpawnedBy | None


class BenchOpenFold:
    """A bench pass's bracket: open from its enter to its exit, or to the next launch's wiring,
    so a pass that died inside it reads closed once its run is launched again."""

    records: ClassVar[tuple[type[CycleRecord], ...]] = (PhaseRecord, RunWiringRecord)

    def __init__(self) -> None:
        self._open = False

    def feed(self, record: PhaseRecord | RunWiringRecord) -> None:
        if isinstance(record, RunWiringRecord):
            self._open = False
        elif record.phase == CampaignPhase.BENCH:
            self._open = record.step == "enter"

    def value(self) -> bool:
        return self._open


class EvaluatorBoundRecord(CycleRecord):
    """Appended as an evaluator's ``rows=origin`` aggregates first read their rows, keyed by what each reads, the parts
    it names written out (`compiler.py::compile_evaluator`): a later compile of the line reads these values, never the
    rows again, until a part one names is replaced."""

    record_type: Literal["evaluator_bound"] = "evaluator_bound"
    values: dict[str, BoundValue]


class PayersRecord(CycleRecord):
    """Every key its run pays on from here (`CampaignConfig.keys`), as a resume named them (`StartRunPayload.keys`)."""

    record_type: Literal["payers"] = "payers"
    keys: dict[str, str]


class MintLaid(FrozenModel):
    """What a mint lays of its read (`wiring.py::laid_session`), which every cycle it binds keeps
    (`session.py::Launch.bound`): an account leaving the tier, or its dataset framed anew, moves no minted run."""

    # The free tier's launch defaults (`free_tier.py::free_tier_overlay`).
    free_tier_overlay: dict[str, NodeCall] = Field(default_factory=dict)
    # Per knob by its dotted config path, a bench knob's or an optimizer node's, the last layer
    # that set it; `default` where none did.
    stamps: dict[str, ParamLayer] = Field(default_factory=dict)
    # The campaign's task framing, frozen: every render of its points splices it. Empty where it runs unframed, and
    # required: a line that files none is refused, never read as unframed.
    framing: TaskDecomposition


class PipelineRead(FrozenModel):
    """What run init read: the served pipeline with the dataset's definition laid on."""

    declaration: dict[str, Any]
    # The definition's half of that read, which a campaign outliving its dataset dir still folds.
    dataset_overlay: dict[str, OperatorCall]
    # The connector endpoint it named (`DatasetDefinition.endpoint`); `None`: the connector's one.
    endpoint: str | None = None
    laid: MintLaid
    # What an L4 cell's inner campaigns send on: each place of the outer's keys that pays them, and the provider.
    inner_places: tuple[tuple[str, str], ...] = ()

    def laying(self, laid: MintLaid) -> PipelineRead:
        return self.model_copy(update={"laid": laid})

    def declared_schema(self, *overlays: Mapping[str, Mapping[str, object]]) -> PipelineSchema:
        """The chain as declared, before a line narrows it or a node is laid on its route, each node under the answer
        contract *overlays* lay on it: its fields are the axes it declares."""
        nodes, laid = self.declaration.get("nodes") or {}, lay_nodes(*overlays, as_patch=True)
        contracts = {
            n: {"config": {k: c[k] for k in OUTPUT_CONTRACT_KEYS if k in c}} for n, c in laid.items() if n in nodes
        }
        return parse_dataset_declaration({**self.declaration, "nodes": merge_node_blocks(nodes, contracts)})


class ResolvedRunRecord(CycleRecord):
    """What a run init resolved, read over the chain: the read LAST wins, the roster FIRST."""

    record_type: Literal["resolved_run"] = "resolved_run"
    read: PipelineRead
    # The roster this launch resolved, filed whole (its panel model's every default), so a key stated at its default is
    # one left unsaid; a connector that only NAMES it can move it under its name, and the chain's first stands.
    experiment: dict[str, Any] | None
    # What the resolution read of a model card: the floor it laid per node (`Resolution.model_floors`).
    model_floors: dict[str, NodeCall]
    # This launch resolved a roster other than the one standing (the chain's first `experiment`), which still stands:
    # its rows are not comparable to the earlier ones; an L4 panel's as its seats resolve or, where `standing_refusal`
    # stands, as its document differs (`Session.record_resolved_run`).
    panel_moved: bool
    # What the standing roster answered when this launch asked it to resolve for the compare `panel_moved` reads: a
    # fault the launch files and its readout says, the compare unknown. ``None``: unasked, or it resolved.
    standing_refusal: Refusal | None = None
