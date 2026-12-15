"""What a launch wired and run init resolved: the run's wiring, its locked scoring, its resolved pipeline."""

from typing import Any, ClassVar, Literal

from pydantic import Field

from promptpotter.domain.arm_reading import DisplayMetric
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.pipeline_params import NodeCall, OperatorCall
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import ParamLayer, PipelineSchema
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.treatment import Treatment


class MovedDefault(FrozenModel):
    """One leaf today's defaults lay other than the mint filed it; ``None`` where a side lays none."""

    path: str
    filed: Any
    now: Any


class DefaultsDrift(FrozenModel):
    """Something the run's declaration is a delta over moved since it was declared, so the launch
    runs today's value under the same declaration."""

    # The bench's defaults, leaf by leaf (`ResolvedRunRecord.default_laid` against today's); ``None``:
    # the mint filed no value, so what moved is unknown, never nothing.
    bench: list[MovedDefault] | None
    # The optimizer's whole treatment, which differs by arm by design.
    declared: Treatment
    running: Treatment

    def moved(self) -> list[str]:
        """Each bench leaf that moved, filed → now, and each part of the treatment that did."""
        bench = (
            ["bench defaults unknown (minted before a mint filed them)"]
            if self.bench is None
            else [f"{leaf.path}: {leaf.filed!r} → {leaf.now!r}" for leaf in self.bench]
        )
        parts = [p for p in Treatment.model_fields if getattr(self.declared, p) != getattr(self.running, p)]
        return [*bench, *parts]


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


class RunWiringRecord(CycleRecord):
    """LAST wins, over the whole chain: a fork stands on its parent's until its own lands."""

    record_type: Literal["run_wiring"] = "run_wiring"
    round_walk_cells_ceiling: int
    # DISPLAY only: seeds a surface's metric toggle; the selector decides on its own objective.
    display_metric: DisplayMetric
    elects_on: DisplayMetric
    max_cells_in_flight: int
    measured_unit: MeasuredUnit
    # The optimizer's gateway node: every scoring pass of the run, the origin's included, runs as it.
    measurement_node: str
    # The launch's declared budget and its optimizer's own bounds; the standing patches lay over them.
    budget: Budget
    optimizer_limits: list[OptimizerLimit]
    # `None` on a mint's record: nothing has moved since the declaration was made.
    defaults_drift: DefaultsDrift | None
    # `None` where the connector checks no revision; a drift is served, never refused (`wiring.py`).
    backend_revision: BackendRevision | None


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


class ScoringLockedRecord(CycleRecord):
    """Appended once, as the origin is scored under dials; a config already locked appends none."""

    record_type: Literal["scoring_locked"] = "scoring_locked"
    declared: dict[str, str]
    locked: dict[str, str]


class MintLaid(FrozenModel):
    """What a mint lays of its read (`pipeline_resolve.py::laid_config`), which every cycle it
    binds keeps (`session.py::Launch.bound`): an account leaving the tier moves no minted run."""

    # The free tier's launch defaults (`free_tier.py::free_tier_overlay`).
    free_tier_overlay: dict[str, NodeCall] = Field(default_factory=dict)
    # Per knob by its dotted config path, a bench knob's or an optimizer node's, the last layer
    # that set it; `default` where none did.
    stamps: dict[str, ParamLayer] = Field(default_factory=dict)


class PipelineRead(FrozenModel):
    """What run init read: the served pipeline with the dataset's definition laid on."""

    declaration: dict[str, Any]
    # The definition's half of that read, which a campaign outliving its dataset dir still folds.
    dataset_overlay: dict[str, OperatorCall]
    # The connector endpoint it named (`DatasetDefinition.endpoint`); `None`: the connector's one.
    endpoint: str | None = None
    laid: MintLaid = Field(default_factory=MintLaid)

    def declared_schema(self) -> PipelineSchema:
        """The chain as declared, before a line narrows it or a node is laid on its route."""
        return parse_pipeline_response(self.declaration)


class ResolvedRunRecord(CycleRecord):
    """What a run init resolved, read over the chain: the read LAST wins, the roster FIRST."""

    record_type: Literal["resolved_run"] = "resolved_run"
    read: PipelineRead
    # The roster a connector only NAMES can move under its name; the one every round measured stands.
    experiment: dict[str, Any] | None
    # What the resolution read of a model card: the floor it laid per node (`Resolution.model_floors`).
    model_floors: dict[str, NodeCall]
    # By dotted path, the value of each leaf the defaults laid at the mint (`authored.py::default_laid`),
    # FIRST wins; ``None``: minted before a mint filed them, so a resume's bench drift reads unknown.
    default_laid: dict[str, Any] | None
    # The roster this launch resolved where it differs from the one standing, which still stands:
    # its rows are not comparable to the earlier ones. ``None``: the launch resolved the standing one.
    moved_panel: dict[str, Any] | None = None
