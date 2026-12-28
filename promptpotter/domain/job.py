import enum
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, ClassVar, Literal, assert_never

from pydantic import ConfigDict, Field

from promptpotter.domain.command_kinds import Door
from promptpotter.domain.cycle_paths import INNER_TREES_DIR, PROJECTS_DIR, CycleHop, WorkspaceDir
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import HeldBudget
from promptpotter.shared.identity import Asker
from promptpotter.shared.measurement_context import MeasurementRole

# Whose slot a job runs on: the machine's (a person's launch, a scoring pass), its spawner's (an L4 inner run, which
# never queues), or its host's (an embedded run, which schedules itself); a paid call runs on none.
Slot = Literal["machine", "spawner", "host"]
_RUN_ON: Mapping[Slot, str] = {"spawner": "an inner run", "host": "an embedded run"}

SlotStage = Literal[RunPhase.STARTING, RunPhase.RUNNING]


@dataclass(frozen=True)
class CampaignLaunch:
    """A campaign run on its *slot*."""

    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra="forbid")

    dataset_name: str
    slot: Slot
    # The label its root was asked under, whatever its campaign calls it since; null where its start named no root.
    label: str | None = None
    kind: Literal["campaign_launch"] = "campaign_launch"


@dataclass(frozen=True)
class ScoringPass:
    """A paid pass scoring outside any run: its hop is the cycle it scores, or none at all."""

    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra="forbid")

    # Each kind is its own rate bucket.
    pass_kind: MeasurementRole
    kind: Literal["scoring_pass"] = "scoring_pass"
    slot: ClassVar[Slot] = "machine"


@dataclass(frozen=True)
class PaidCall:
    """One LLM call outside any run, a check-in's turn: a hold, never a slot."""

    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra="forbid")

    kind: Literal["paid_call"] = "paid_call"
    # Its rate bucket.
    bucket: ClassVar[str] = "turn"
    slot: ClassVar[None] = None


# Where a launch stands, read off its job's lines (`Job.state`). Holding neither place nor money, it is IN_LINE, or in
# PLANNING by the process started for it; holding both, it is ADMITTED. Past its place it moves only by a
# `records/box.py::LAUNCH_MOVES` line, or its END.
LaunchState = enum.StrEnum("LaunchState", ["IN_LINE", "PLANNING", "ADMITTED", "RUNNING", "ENDED"])


@dataclass(frozen=True)
class LaunchCommand:
    """The command a launch acts for: which (its payload names the run mode), who asked and by which door, never a
    credential nor what the asker was let do, which its account answers again in the job's own process
    (`identity/accounts.py::identity_of_asker`)."""

    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra="forbid")

    command_id: str
    asker: Asker
    door: Door


JobHolder = Annotated[CampaignLaunch | ScoringPass | PaidCall, Field(discriminator="kind")]

# A job's workspace as its asked line files it: its POSIX path under the home, an account's (`projects/<tenant>`) or an
# L4 inner tree's (`.inner/<owner path>/<tenant>`: one segment, whatever named it, since the log keeps a job past its
# tree), so a home that moved (a restored backup, a landing's clone) still reads it. Nothing else is admitted, at the
# write and at the fold.
_HOME_WORKSPACE = (
    rf"^({re.escape(PROJECTS_DIR)}|{re.escape(INNER_TREES_DIR)}/[A-Za-z0-9_.~-]+)/[A-Za-z0-9_.-]*[A-Za-z0-9_-]$"
)
HomeWorkspace = Annotated[str, Field(pattern=_HOME_WORKSPACE)]


def under_home(workspace: WorkspaceDir) -> str:
    """*workspace* as a `HomeWorkspace`, cut where its own shape says its home ends: an inner tree's part lies three
    directories under its home, an account's two. A directory that is neither is refused by the line it would file."""
    parts = workspace.parts
    return "/".join(parts[-3:] if parts[-3:-2] == (INNER_TREES_DIR,) else parts[-2:])


@dataclass(frozen=False)
class Job:
    """The fold of its lines in the box log (`records/box.py::BoxFold`), which keeps it past its release: the daily
    launch quota counts it. It holds what the quota, a landing and the live listings read, and how its release ended
    it (`released_at`, `refusal`, `undone`); a run's own declared stop is its cycle's."""

    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra="forbid")

    job_id: str
    user_id: str
    # WHO launched it, never the account: a delegate shares its owner's `user_id`.
    principal_id: str
    # The store its hop names a cycle in: an L4 inner tree repeats content-addressed campaign ids.
    workspace: HomeWorkspace
    # The cycle it holds, which stands before a launch is asked; ``None`` for a paid call and a pass on no cycle.
    hop: CycleHop | None
    # WHAT holds (or waits for) the slot, or the spend alone.
    holder: JobHolder
    # The command a launch acts for; ``None`` for a pass, a paid call, an inner or an embedded run.
    command: LaunchCommand | None
    stage: LaunchStage | Literal[RunPhase.RUNNING]
    created_at: str
    started_at: str | None
    # A release is its own act, never a fourth stage: `stage` stays where the launch got to.
    released_at: str | None
    # The ending no run of it declared, as its END line filed it.
    refusal: Refusal | None = None
    # What its exit could not do, as its END line filed it.
    undone: str | None = None
    # What it was granted with its place, as its asked or its CLAIM line filed it; ``None`` while it waits for both.
    granted: HeldBudget | None = None
    # Whether it was asked to open a campaign of its own, as its asked line files it.
    mints: bool = False
    # The campaign whose runs in flight end before it starts, as its asked line files it.
    after: str | None = None
    producer_id: str = ""
    # Its own process holds it: no second one takes it.
    taken: bool = False

    @property
    def what(self) -> str:
        """What holds the slot, in words: every surface naming a job says it this way."""
        where = None if self.hop is None else f"{self.hop.campaign_id}/{self.hop.cycle_id}"
        match self.holder:
            case CampaignLaunch(label=str(label)):
                return f"root {label} on {where}"
            case CampaignLaunch(slot="machine"):
                return f"{where}"
            case CampaignLaunch(slot=slot):
                return f"{_RUN_ON[slot]} on {where}"
            case ScoringPass(pass_kind=pass_kind):
                return f"{pass_kind} on {where or 'the workspace'}"
            case PaidCall(bucket=bucket):
                return f"a {bucket} call"
            case _:
                assert_never(self.holder)

    def follows(self, job: Job) -> bool:
        """Whether it waits for *job* to end, which holds a cycle of the campaign it starts *after*."""
        on = None if job.hop is None else job.hop.campaign_id
        return self.after is not None and (self.after, self.workspace) == (on, job.workspace)

    def runs_in(self, workspace: WorkspaceDir) -> bool:
        """Whether *workspace*, a directory of the home whose box log holds this job, is the one it runs in."""
        return under_home(workspace) == self.workspace

    def runs_under(self, home: Path) -> WorkspaceDir:
        """Its workspace on the root at *home*, whichever home its line was filed in."""
        return WorkspaceDir(home / self.workspace)

    @property
    def admitted(self) -> bool:
        """It holds its place and its money: before this, a failure is a refusal."""
        return self.granted is not None

    @property
    def released(self) -> bool:
        return self.released_at is not None

    @property
    def withdrawn(self) -> bool:
        """Stopped on request before it started: its asker's own act, a cancel and no refusal."""
        return self.started_at is None and self.refusal is not None and self.refusal.code == "command_cancelled"

    @property
    def in_line(self) -> bool:
        """It waits for a slot, and no process was started for it."""
        return self.state is LaunchState.IN_LINE

    @property
    def placeless(self) -> bool:
        """It holds neither place nor money yet: in line, or being planned."""
        return self.in_line or self.state is LaunchState.PLANNING

    @property
    def on_disk(self) -> bool:
        """It waits on disk alone, whoever asked it or started a process for it: none has taken it."""
        return self.placeless and not self.taken

    @property
    def holds_spend(self) -> bool:
        """What it took of the coupon and its claim bind the account and the campaign while this holds."""
        return self.admitted and not self.released

    @property
    def state(self) -> LaunchState:
        if self.released:
            return LaunchState.ENDED
        if self.stage is RunPhase.RUNNING:
            return LaunchState.RUNNING
        if self.admitted:
            return LaunchState.ADMITTED
        return LaunchState.IN_LINE if self.stage is RunPhase.QUEUED else LaunchState.PLANNING

    @property
    def holds_slot(self) -> bool:
        """A machine slot: what the machine's capacity and an account's concurrency count."""
        return self.holds_spend and self.holder.slot == "machine"

    @property
    def person_launch(self) -> bool:
        """A campaign launch on the machine's slot: what the concurrent and daily ceilings count."""
        return isinstance(self.holder, CampaignLaunch) and self.holder.slot == "machine"
