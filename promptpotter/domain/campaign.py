"""Two ``new`` calls on an unchanged declaration share the root cycle id and origin score, then diverge."""

import random
from collections.abc import Sequence
from typing import Annotated, Any, Literal, NamedTuple, TypedDict, assert_never

from pydantic import Field

from promptpotter.domain.bench import DatasetSplit, PassRefusal
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.paired_reading import CellSet
from promptpotter.domain.pipeline_params import CellIdentity, PipelineParams
from promptpotter.domain.pipeline_schema import ParamLayer
from promptpotter.domain.records.lineage import LaunchClockRecord
from promptpotter.domain.scoring import ScoringFormulaError
from promptpotter.domain.spend import Budget, CeilingMeter
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.treatment import Treatment
from promptpotter.shared.errors import (
    ConflictError,
    DatasetAccessError,
    FileUnreadableError,
    NotFoundError,
    PayloadInvalidError,
)
from promptpotter.shared.worded import Worded

# What one campaign's own data refuses its read with: a file or a definition unread, an evaluator that no longer
# compiles, an optimizer this install no longer holds. Any other exception is a defect and propagates.
CAMPAIGN_UNREAD = (DatasetAccessError, FileUnreadableError, PayloadInvalidError, ScoringFormulaError, NotFoundError)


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


def bench_set_of(
    *,
    dataset_hash: str,
    split: DatasetSplit | None,
    bench_rows: CellSet,
    evaluator_id: str,
    instrument_id: str,
    origin_params: PipelineParams | None,
    origin: str,
) -> BenchSet:
    return BenchSet(
        instrument_id=instrument_id,
        dataset_hash=dataset_hash,
        split=split,
        bench_rows=bench_rows,
        evaluator_id=evaluator_id,
        models={} if origin_params is None else origin_params.models,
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
    seed: int | None = Field(
        None,
        description=(
            "The seed each optimizer call's own sampling seed is drawn off, so concurrent asks stay distinct draws; "
            "every call whose provider sends a seed sends its draw. Temperature 0 pins the distribution and not the "
            "draw, so without a seed the provider is still free to sample differently on identical input. It rides "
            "`hash_call`, so two campaigns differing only here bank separate replies rather than serving one "
            "campaign's answer under the other's name. `None` (default) draws each call's seed off the run seed."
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


def run_clamp(clamp: DeterminismClamp | None, draw: int | None) -> DeterminismClamp | None:
    """The clamp a run draws and sends under. A comparison's roots declare one seed, so a
    root's *draw* enters it: else N roots of one treatment make one draw and read as a tight interval. Roots of one
    draw share it (common random numbers), so a pair's difference carries no draw-to-draw noise."""
    if clamp is None or clamp.seed is None or draw is None:
        return clamp
    seed = random.Random(f"{clamp.seed}:{draw}").getrandbits(31)
    return clamp.model_copy(update={"seed": seed})


class Environment(FrozenModel):
    """What the target runs on and is graded by, behind ``connector``, whose identity contributions
    derive from it and the dataset: ``target`` is its node models', host pins', chain's, framing's
    and grader's fold patch over the defaults (``null`` clears), as ``RunSpec.loop`` is the loop's."""

    connector: str = Field(min_length=1)
    target: dict[str, Any]


class RunSpec(FrozenModel):
    """What a run runs, before what it is FOR: every part is what a layer named, never a default
    restated, beside ``bench_defaults``, the defaults it is a delta over as they stood when it was
    declared, so an edited default moves no declared run — its optimizer's are its campaign's ``Treatment``."""

    dataset_hash: str = Field(min_length=1)
    run_seed: int | None
    # The loop's fold patch over the defaults (`null` clears), less the budget and the run seed.
    loop: dict[str, Any]
    # Only the axes that differ from the default.
    budget: Budget
    environment: Environment
    # `defaults.yaml`'s campaign, every knob it held then at its value.
    bench_defaults: dict[str, Any]

    @property
    def whole_budget(self) -> Budget:
        """Its bounds alone: an axis the declaration lifts off the defaults runs with none."""
        laid = Budget.model_validate(self.bench_defaults["optimization"]["budget"]).over(self.budget)
        return laid.only(axis for axis in laid.named if getattr(laid, axis) is not None)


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
    # Filed at the mint, never edited: the number its seeds draw under (`run_clamp`, `Cycle.rng`), counted per origin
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
        return self.declaration.spec.environment.connector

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
