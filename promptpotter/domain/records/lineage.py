"""A cycle's lineage: its mint and start, the stop its runner banked, a supersede, an arm's act, its spawn."""

import enum
import os
from pathlib import Path
from typing import Any, Literal

from pydantic import ConfigDict, Field, field_serializer, model_validator

from promptpotter.domain.arms import GeneMatch
from promptpotter.domain.cycle_paths import sibling_cycle_id
from promptpotter.domain.cycle_result import CycleFinal, WallClock
from promptpotter.domain.fork import ConfigOverrides, ForkSpec
from promptpotter.domain.opt_search_point import CarriesSnippetVersions, NodePrompt
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.pipeline_schema import NodeConfigParam, ParamIntent
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.measurement_context import MeasurementRole


class CycleStart(CarriesSnippetVersions):
    """One cycle's own ask, as sent: a root's origin, a rebase's overrides, a fork's edit. Laid over its parent's
    laid starts and what its cut read (`CycleConfig.laid`)."""

    model_config = ConfigDict(frozen=True)

    origin_prompts: dict[str, NodePrompt] = Field(
        default_factory=dict, description="C0's prompt loci, per prompt node; empty when the start carries no origin."
    )
    pipeline_overlay: dict[str, dict[str, Any]] = Field(
        default_factory=dict,
        description="Per node, its keys laid over the forked candidate's: `null` drops the "
        "candidate's own value, so the layer below shows through.",
    )
    config_overrides: ConfigOverrides = Field(default_factory=ConfigOverrides)
    node_narrowing: dict[str, list[ParamIntent]] = Field(
        default_factory=dict,
        description="Per node, the rows as drawn; overrides the campaign's narrowing for this "
        "cycle only, and a node it does not name inherits.",
    )

    def prompt_texts(self) -> list[str]:
        return [text for prompt in self.origin_prompts.values() for text in prompt.fields.values()]

    @property
    def cleared(self) -> dict[str, dict[str, None]]:
        """The keys the start clears, as a patch of the node document it is laid over."""
        return {
            node: kept
            for node, keys in self.pipeline_overlay.items()
            if (kept := {k: v for k, v in keys.items() if v is None})
        }

    @property
    def laid(self) -> dict[str, dict[str, object]]:
        """The values the start sets, its clears apart."""
        return {
            node: kept
            for node, keys in self.pipeline_overlay.items()
            if (kept := {k: v for k, v in keys.items() if v is not None})
        }


class CutRead(FrozenModel):
    """What an operator's fork read at its cut that no ledger of its line holds: its start lays over these."""

    candidate: RoundArm | None = Field(
        description="The parent's arm the ask named, whose prompts and node documents the start is laid over; "
        "null where it named none."
    )
    rows: dict[str, list[NodeConfigParam]] = Field(
        description="Each node the ask narrows, as its parent's cycle served its rows to the asker."
    )
    rounds: int | None = Field(
        description="The rounds its parent's cap had left, which an offshoot's start is capped by; null where "
        "the cut lifts its parent's rounds or the parent has no cap."
    )

    @field_serializer("rows")
    def _rows_as_read(self, rows: dict[str, list[NodeConfigParam]]) -> dict[str, list[dict[str, object]]]:
        """A row's fields alone: what it derives for a surface (`NodeConfigParam.lockable`) is no input of its own."""
        return {
            node: [row.model_dump(mode="json", exclude=set(NodeConfigParam.model_computed_fields)) for row in served]
            for node, served in rows.items()
        }


class SpawnedBy(StrictModel):
    """The outer work-item an L4 inner cycle was spawned to measure; an arm's address places the run under its candidate."""

    round: int = Field(description="Outer round; 0 is the origin (C0).")
    individual_id: str | None = Field(
        default=None,
        description="The outer individual's `OptSearchPoint.id` — stable across rounds, and the "
        "outer ARM's key where `role` is an arm's. Null outside a measured pass.",
    )
    role: MeasurementRole | None = Field(
        default=None,
        description="WHY this cell ran. A pass beside the arms (an overlap top-up) is spawned outside the round's shared order, and reading one as the individual's own panel cell makes a repaired round unreproducible. Null outside a measured pass.",
    )
    cycle_id: str | None = Field(
        default=None,
        description="The outer cycle whose pass spawned it — the asker, which a fork moves off "
        "the cycle owning the inner tree. Null outside a measured pass.",
    )
    task: str = Field(
        description="The panel cell this run measured — the outer query, e.g. `justlogic/d234/seed-0`, spelled off what the cell IS (`inner/tasks.py::InnerTasks.query_of`), never its seat's id. The individual does NOT identify a run: every task runs for every individual, so one individual's spawns are as many as the panel has cells and are told apart only by this."
    )

    @property
    def arm(self) -> RoundArm | None:
        """The outer arm that asked, where an arm's pass did; any other pass names none."""
        if self.role is None or not PASSES[self.role].arm:
            return None
        if self.individual_id is None:
            return None
        return RoundArm(round=self.round, arm=ArmKey(self.individual_id))


class CycleMintedRecord(CycleRecord):
    """One per cycle's own ledger, after only the lines it adopted, and its first own fact: a chain
    is walked off it alone. A cycle runs every start its chain's mints hold, root first."""

    record_type: Literal["cycle_minted"] = "cycle_minted"
    # The parent's cycle dir relative to this one's, POSIX-separated: `../<id>` for a sibling.
    parent: str | None = None
    forked_at_offset: int | None = None
    # The first round the fork runs itself: every round below it is its parent's line's.
    cut_round: int | None = None
    # The parent arm the fork branches from: the one its asker named, else the pick the parent's line stood on.
    from_candidate: RoundArm | None = None
    fork: ForkSpec | None = None
    start: CycleStart | None = None
    cut: CutRead | None = None
    # decisions.md § 0005: its start steers outside the permitted narrowing, an act the line holds.
    babysat: bool = False

    @model_validator(mode="after")
    def _fork_is_whole(self) -> CycleMintedRecord:
        parts = (self.parent, self.forked_at_offset, self.cut_round, self.from_candidate, self.fork)
        if any(p is None for p in parts) and any(p is not None for p in parts):
            raise ValueError("a fork carries its parent, forked_at_offset, cut_round, from_candidate and fork together")
        if self.cut is not None and (self.fork is None or self.start is None):
            raise ValueError("what a cut read is its fork's, laid under its start")
        return self

    def parent_cycle_dir(self, cycle_dir: Path) -> Path | None:
        """The ONE resolution of the parent this record names, from the dir of the cycle it mints."""
        return None if self.parent is None else Path(os.path.normpath(cycle_dir / self.parent))

    @property
    def cut_from_another_tree(self) -> bool:
        """A fork whose parent is no sibling: its chain's rounds are its own record."""
        return self.parent is not None and sibling_cycle_id(self.parent) is None


class CycleFinalRecord(CycleRecord):
    """Banked only where the cycle's own runner stops it; a later ``running`` retires it."""

    record_type: Literal["cycle_final"] = "cycle_final"
    final: CycleFinal


class LaunchClockRecord(CycleRecord):
    """Banked by the cycle holding the campaign's line, at every launch end, a pause's included."""

    record_type: Literal["launch_clock"] = "launch_clock"
    started_at: str
    finished_at: str
    # Folded across every cycle of the line; only the runner knows a launch's endpoints.
    clock: WallClock


class CycleSupersededRecord(CycleRecord):
    """On the LEFT-BEHIND side of a supersede cut; a later ``running`` here takes the line back."""

    record_type: Literal["cycle_superseded"] = "cycle_superseded"
    successor_cycle_id: str


class ArmAct(enum.StrEnum):
    """An act on an arm, admitted like on any campaign; on a head-to-head's arm it is the arm's
    exit, from which its line reads uncontrolled (decisions.md § 0009)."""

    REWIND = "rewind"
    FORK_ON_DIVERGENCE = "fork_on_divergence"
    NO_DIVERGENCE_CHECK = "no_divergence_check"
    FORK = "fork"
    SUBMIT_ARMS = "submit_arms"
    SKIP = "skip"
    SET_LIMITS = "set_limits"

    @property
    def babysits(self) -> bool:
        """decisions.md § 0005: an act inside the loop makes the cycle babysat for good."""
        return self in (ArmAct.SUBMIT_ARMS, ArmAct.SKIP)


class ArmActRecord(CycleRecord):
    """ONE record per act, on the arm's own line and never a fork's, so deleting the fork leaves
    it standing: the arm's exit and, where the act `babysits`, the cycle's intervention."""

    record_type: Literal["arm_act"] = "arm_act"
    act: ArmAct


class GeneSourcesRecord(CycleRecord):
    """ONE record per round's proposal: each proposed arm's gene sources as the one matcher
    (`domain/arms.py::gene_sources`) read them off the line standing then, none where it matched none."""

    record_type: Literal["gene_sources"] = "gene_sources"
    round: int
    arms: dict[ArmKey, list[GeneMatch]]


class SpawnedRecord(CycleRecord):
    """Appended at every open, so the last names the work-item the cycle last measured for."""

    record_type: Literal["spawned"] = "spawned"
    spawned_by: SpawnedBy
