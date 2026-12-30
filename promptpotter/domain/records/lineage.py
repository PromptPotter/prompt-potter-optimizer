"""A cycle's lineage: its mint and start, the stop its runner banked, a supersede, an arm's act, its spawn."""

import enum
import os
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import ConfigDict, Field, model_validator

from promptpotter.domain.arms import GeneMatch
from promptpotter.domain.campaign_config import ConfigPatch
from promptpotter.domain.cycle_paths import ArmKey, sibling_cycle_id
from promptpotter.domain.cycle_result import CycleFinal, WallClock
from promptpotter.domain.fork import ForkSpec
from promptpotter.domain.opt_search_point import NodePrompt, Variation
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.pool import PoolEntry
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.spend import CapAxis
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.measurement_context import MeasurementRole


class CycleStart(StrictModel):
    """One cycle's own ask, as sent: a root's origin, a rebase's or a fork's edit. Laid over its parent's
    laid starts and what its cut read (`CycleConfig.laid`)."""

    model_config = ConfigDict(frozen=True)

    origin_prompts: dict[str, NodePrompt] = Field(
        default_factory=dict, description="C0's prompt loci, per prompt node; empty when the start carries no origin."
    )
    config: ConfigPatch = Field(
        default=ConfigPatch(),
        description="Laid over its campaign's config for this cycle only. Of `pipeline_overlay`, each node's keys lie over "
        "the forked candidate's: `null` clears a value, whichever layer set it, and is refused where that moves nothing.",
    )

    came_from: str | None = Field(
        default=None,
        description="The address a root's start was laid from, a root's or a candidate's; null from a dataset, and on "
        "a fork, whose mint names its parent.",
    )
    written: list[Variation] = Field(default_factory=list, description="Who wrote C0's prompts, each layer one edit.")


class CutRead(FrozenModel):
    """What an operator's fork read at its cut that no ledger of its line holds: its start lays over these."""

    candidate: RoundArm | None = Field(
        description="The parent's arm the ask named, whose prompts and node documents the start is laid over; "
        "null where it named none."
    )
    rounds: int | None = Field(
        description="The rounds its parent's cap had left, which an offshoot's start is capped by; null where "
        "the cut lifts its parent's rounds or the parent has no cap."
    )


class SpawnedBy(StrictModel):
    """The outer work-item an L4 inner cycle was spawned to measure; an arm's address places the run under its candidate."""

    round: int = Field(description="Outer round; 0 is the origin (C0).")
    individual_id: str | None = Field(
        default=None,
        description="The outer individual's `OptSearchPoint.id` — stable across rounds, and the "
        "outer ARM's key, whichever pass asked. Null outside a measured pass.",
    )
    role: MeasurementRole | None = Field(
        default=None,
        description="WHY this cell ran. A pass beside the arms (an overlap top-up) is spawned outside the round's shared order, and reading one as the individual's own panel cell makes a repaired round unreproducible. Null outside a measured pass.",
    )
    task: str = Field(
        description="The panel cell this run measured — the outer query, e.g. `justlogic/d234/seed-0`, spelled off what the cell IS (`inner/tasks.py::InnerTasks.query_of`), never its seat's id. The individual does NOT identify a run: every task runs for every individual, so one individual's spawns are as many as the panel has cells and are told apart only by this."
    )

    @property
    def arm(self) -> RoundArm | None:
        """The outer arm its seat measures, whichever pass asked; None outside a measured pass."""
        return None if self.individual_id is None else RoundArm(round=self.round, arm=ArmKey(self.individual_id))


class ArmAct(enum.StrEnum):
    """What a person did to a run by hand (decisions.md § 0013)."""

    REWIND = "rewind"
    FORK_ON_DIVERGENCE = "fork_on_divergence"
    NO_DIVERGENCE_CHECK = "no_divergence_check"
    FORK = "fork"
    SUBMIT_ARMS = "submit_arms"
    SKIP = "skip"
    SET_LIMITS = "set_limits"


class ArmActInfo(NamedTuple):
    # Whether its line is hands-on from its round, and out of its controlled comparison.
    marks: bool
    said: str


# An arms gate opens only where a start declared a person writes: a branch that declares it holds its own `FORK`.
ARM_ACT_INFO: dict[ArmAct, ArmActInfo] = {
    ArmAct.REWIND: ArmActInfo(True, "went back and ran again from round {round}"),
    ArmAct.FORK_ON_DIVERGENCE: ArmActInfo(True, "went on from round {round}, where its scores no longer match"),
    ArmAct.NO_DIVERGENCE_CHECK: ArmActInfo(True, "went on from round {round} with its scores unchecked"),
    ArmAct.FORK: ArmActInfo(True, "started this branch with a change"),
    ArmAct.SUBMIT_ARMS: ArmActInfo(False, "wrote the candidates of round {round}"),
    ArmAct.SKIP: ArmActInfo(True, "cut {arm} short in round {round}"),
    ArmAct.SET_LIMITS: ArmActInfo(False, "moved the {moved}"),
}


class ArmActRecord(CycleRecord):
    """ONE record per act, on the branch where it was done: a fork's in its mint."""

    record_type: Literal["arm_act"] = "arm_act"
    act: ArmAct
    # ``None`` on a moved limit, which is its campaign's.
    round: int | None = None
    # The press, whose filing says who and by which door (`command_events.py::CommandRecord`).
    command_id: str | None = None
    # The candidate a skip cut.
    arm: ArmKey | None = None
    # Of the arms an answer submitted, the drafts it changed and the ones it wrote whole.
    changed: int = 0
    wrote: int = 0
    # The caps armed before and after a moved limit.
    was: dict[CapAxis, float | None] = Field(default_factory=dict)
    now: dict[CapAxis, float | None] = Field(default_factory=dict)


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
    # What the paths it named kept of other campaigns' phrasings, read once; None runs its line's.
    blocks: tuple[PoolEntry, ...] | None = None
    # The acts of the person who asked the cut; none where a layer or the engine did.
    acts: tuple[ArmActRecord, ...] = ()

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
    """Banked by the cycle holding its line, at every launch end, a pause's included."""

    record_type: Literal["launch_clock"] = "launch_clock"
    started_at: str
    finished_at: str
    # Folded across every cycle of the line; only the runner knows a launch's endpoints.
    clock: WallClock


class CycleSupersededRecord(CycleRecord):
    """On the LEFT-BEHIND side of a supersede cut; a later ``running`` here takes the line back."""

    record_type: Literal["cycle_superseded"] = "cycle_superseded"
    successor_cycle_id: str


class GeneSourcesRecord(CycleRecord):
    """ONE record per round's proposal: each proposed arm's gene sources as the one matcher
    (`domain/arms.py::gene_sources`) read them off the line standing then, none where it matched none."""

    record_type: Literal["gene_sources"] = "gene_sources"
    round: int
    arms: dict[ArmKey, list[GeneMatch]]


class SpawnedRecord(CycleRecord):
    """Appended once, at its inner campaign's mint: that it is inner, the task it measures and who minted it. Who
    asks each later seat is that launch's `RunWiringRecord.seated_by`."""

    record_type: Literal["spawned"] = "spawned"
    spawned_by: SpawnedBy
