"""Two ``new`` calls on an unchanged declaration share the root cycle id and origin score, then diverge."""

from collections.abc import Sequence
from typing import Annotated, Any, Literal, NamedTuple, TypedDict, assert_never

from pydantic import Field

from promptpotter.domain.bench import DatasetSplit, PassRefusal
from promptpotter.domain.campaign_config import ConfigPatch
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.paired_reading import CellSet
from promptpotter.domain.pipeline_params import CellIdentity
from promptpotter.domain.pipeline_schema import ParamLayer
from promptpotter.domain.records.lineage import LaunchClockRecord
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.scoring import ScoringFormulaError
from promptpotter.domain.spend import Budget, CeilingMeter
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.treatment import Treatment
from promptpotter.shared.errors import (
    ConflictError,
    DatasetAccessError,
    FileUnreadableError,
    NotFoundError,
    OlderReleaseError,
    PayloadInvalidError,
)
from promptpotter.shared.worded import Worded

# What one campaign's own data refuses its read with: a run set aside, a file or a definition unread, an evaluator that
# no longer compiles, an optimizer this install no longer holds. Any other exception is a defect and propagates.
CAMPAIGN_UNREAD = (
    OlderReleaseError,
    DatasetAccessError,
    FileUnreadableError,
    PayloadInvalidError,
    ScoringFormulaError,
    NotFoundError,
)


class BenchSet(FrozenModel):
    """The bench set and grader behind a headline; two compare only where `graded_apart` names nothing."""

    # `instrument_of`: the id a pair refuses two members across.
    instrument_id: str
    dataset_hash: str
    split: DatasetSplit | None
    bench_rows: CellSet
    # `pipeline_resolve.py::Resolution.grading_id`.
    evaluator_id: str
    models: dict[str, str]
    origin: str


def bench_set_of(drawn: PartitionRecord, *, evaluator_id: str, models: dict[str, str], origin: str) -> BenchSet:
    return BenchSet(
        instrument_id=drawn.instrument_id,
        dataset_hash=drawn.dataset_hash,
        split=drawn.split,
        bench_rows=drawn.bench_rows,
        evaluator_id=evaluator_id,
        models=models,
        origin=origin,
    )


def graded_apart(graded: Sequence[tuple[BenchSet, CellIdentity]]) -> list[str]:
    """THE rule of what makes two bench headlines two quantities, asked by the mint before money and by every read:
    each `BenchSet` field *graded* disagrees on, less the origin, a factor a comparison may vary. Cells of another
    identity are another instrument's."""
    if not graded:
        return []
    first, identity = graded[0]
    moved = {f for ran, _ in graded for f in BenchSet.model_fields if getattr(ran, f) != getattr(first, f)}
    if any(held != identity for _, held in graded):
        moved.add("instrument_id")
    return [f for f in BenchSet.model_fields if f in moved and f != "origin"]


def most_share[T](each: Sequence[T], declared: T) -> T:
    """What most of *each*, oldest first, hold alike; a tie goes to the *declared*, else to the oldest's."""
    return max(dict.fromkeys((declared, *each)), key=each.count)


# A root's label as its start asks it, or the name of the campaign it is filed under.
RootName = Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")]


class Optimize(FrozenModel):
    """Every measurement and steer on disk is admissible."""

    kind: Literal["optimize"] = "optimize"


class Compare(FrozenModel):
    """A fenced search: it reads only what a fresh run would, and of the tenant ruler this version plus its own lines."""

    kind: Literal["compare"] = "compare"
    # The version its campaign's standing roots hold at its mint; ``None`` where a landing found none filed.
    ruler_version: int | None = Field(ge=0)


# What a run is FOR (decisions.md § 0009), declared once: every scope, stamp and meter derives from it.
Purpose = Annotated[Optimize | Compare, Field(discriminator="kind")]


class RunSpec(FrozenModel):
    """What a run runs, before what it is FOR: one patch, holding what a layer named and never a default restated,
    beside ``bench_defaults``, the defaults it is a delta over as they stood when it was declared, so an edited default
    moves no declared run — its optimizer's are its campaign's ``Treatment``."""

    dataset_hash: str = Field(min_length=1)
    # Its identity contributions derive from it and the dataset.
    connector: str = Field(min_length=1)
    config: ConfigPatch
    # `defaults.yaml`'s campaign, every knob it held then at its value.
    bench_defaults: dict[str, Any]

    @property
    def whole_budget(self) -> Budget:
        """Its bounds alone: an axis the declaration clears off the defaults runs with none."""
        axes = {**self.bench_defaults["optimization"]["budget"], **self.config.block("optimization", "budget")}
        return Budget.model_validate(axes)


class RunDeclaration(FrozenModel):
    """What a campaign, an L4 seat and a compared root each ARE: its spec and its purpose."""

    spec: RunSpec
    # What fences its search; the campaign it is filed under is no part of it (`CampaignRootRecord`).
    purpose: Purpose


class RunsWithParam(StrictModel):
    """One setting a campaign's root cycle runs with, and the layer that chose it."""

    node: str
    key: str = Field(description="The config grid's own param key (`NodeConfigParam.key`)")
    value: Any
    source: ParamLayer


class VendorModels(StrictModel):
    """The models of one vendor that a campaign's root cycle runs."""

    vendor: str = Field(description="Who trained them: the model id's namespace, lowercased, suffix dropped.")
    models: list[str] = Field(description="Full ids, de-duplicated, routing suffix kept: it routes and bills.")


class CampaignRunsWith(StrictModel):
    """What a campaign's root cycle runs with — the root's pipeline resolution, cut to settings."""

    params: list[RunsWithParam] = Field(description="Scalar settings in active-step order, `model` included")
    vendors: list[VendorModels] = Field(description="Every model in `params`, grouped by vendor in first-seen order")
    optimizer: str = Field(description="The optimizer manifest the root cycle runs")
    budget_rounds: int | None = Field(description="The declared `budget.rounds`: 0 origin only, null no rounds axis")


def ceiling_meter(purpose: Purpose) -> CeilingMeter:
    match purpose:
        case Optimize():
            return "bill"
        case Compare():
            return "search_incurred"
        case _:
            assert_never(purpose)


def worked_seconds(launches: Sequence[LaunchClockRecord]) -> float | None:
    """Less each launch's gates, a human's, and the time its cells were not allowed to spend."""
    worked = [
        max(0.0, run.clock.elapsed_s - run.clock.gate_s - (run.clock.unworked_s or 0.0))
        for run in launches
        if run.clock.elapsed_s is not None
    ]
    return sum(worked) if worked else None


# What a minted campaign's manifest stores: a manifest is written at Start, so an open check-in
# has none (the listing serves it as `domain/hierarchy.py::UnstartedCampaign`).
type LifecycleStatus = Literal["active", "archived", "deleted"]
LIFECYCLE_STATUS_LABELS: Worded[LifecycleStatus, str] = Worded(
    {"active": "Active", "archived": "Archived", "deleted": "Deleted"}
)
type LifecycleFilter = Literal["active", "archived", "deleted", "all"]
# What a listing filter picks: a stored lifecycle, or the open check-ins no manifest holds.
type ListingLifecycle = Literal["unstarted", "active", "archived", "deleted", "all"]


type CampaignRefusalCode = Literal["campaign_not_active", "definition_unread", "connector_moved"]


class CampaignRefusedError(ConflictError):
    """Every run and pass on its campaign is refused; its code is `refusal`'s. A job it ends reads
    refused however late it is asked (`jobs/registry.py::JobRegistry.release`)."""

    def __init__(self, code: CampaignRefusalCode, message: str) -> None:
        super().__init__(message, code=code)
        self.refusal = PassRefusal(code)


class CampaignEdit(TypedDict, total=False):
    label: str
    dataset_name: str
    # Never `deleted`: a delete is its tombstone (`WorkspaceBank.deleted`), which the load serves.
    lifecycle_status: Literal["active", "archived"]


class Campaign(FrozenModel):
    """Identity, declaration and visibility INTENT only, never run state."""

    campaign_id: str
    dataset_name: str
    # What an operator calls it, free text: it keys nothing (a root's name in its campaign: `CampaignRootRecord.name`).
    label: str = ""
    created_at: str
    root_cycle_id: str
    # The ORIGIN's content: two declarations on one origin share it, never their root.
    root_content_hash: str
    treatment: Treatment
    declaration: RunDeclaration
    # Filed at the mint, never edited: the number its seeds draw under (`Cycle.rng`), counted per origin
    # and treatment in its campaign (`CampaignRootRecord.draw`); ``None`` draws under its run seed alone.
    draw: int | None = Field(None, ge=1)
    lifecycle_status: LifecycleStatus = "active"

    @property
    def root_hop(self) -> CycleHop:
        """Re-pairing at a call site risks another campaign's root: siblings share a ``root_cycle_id``."""
        return CycleHop(campaign_id=self.campaign_id, cycle_id=self.root_cycle_id)

    @property
    def root_cycle(self) -> CampaignCycle:
        return CampaignCycle(self, self.root_cycle_id)

    @property
    def connector(self) -> str:
        """FROZEN at mint: a campaign outlives its dataset dir, so re-pointing a slug must not re-kind it."""
        return self.declaration.spec.connector

    @property
    def active(self) -> bool:
        """An archived or deleted campaign (a torn delete among them) runs and scores nothing more."""
        return self.lifecycle_status == "active"

    @property
    def origin_id(self) -> str:
        return self.root_content_hash


class CampaignCycle(NamedTuple):
    """A launch's address: the campaign its door loaded and a cycle of it, the hop derived."""

    campaign: Campaign
    cycle_id: str

    @property
    def hop(self) -> CycleHop:
        return CycleHop(campaign_id=self.campaign.campaign_id, cycle_id=self.cycle_id)
