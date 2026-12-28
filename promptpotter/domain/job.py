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


def launch_campaign(holder: JobHolder, hop: CycleHop | None) -> str | None:
    """The campaign a job runs on: its cycle's, or a fork's before its cut names one; ``None`` for
    a fresh mint and a job on no campaign."""
    if hop is not None:
        return hop.campaign_id
    return holder.campaign_id if isinstance(holder, CampaignLaunch) else None


def mints_campaign(holder: JobHolder, hop: CycleHop | None) -> bool:
    """Whether a job asked on *hop* opens a campaign of its own: a check-in's Start, which names no cycle yet, included,
    never a fork, which names its campaign, nor a resume."""
    return isinstance(holder, CampaignLaunch) and launch_campaign(holder, hop) is None


def cuts_cycle(holder: JobHolder) -> bool:
    """Whether a job of *holder* is a fork's, which cuts the cycle it runs."""
    return isinstance(holder, CampaignLaunch) and holder.campaign_id is not None


# Whose slot a job runs on: the machine's (a person's launch, a scoring pass), its spawner's (an L4 inner run, which
# never queues), or its host's (an embedded run, which schedules itself); a paid call runs on none.
Slot = Literal["machine", "spawner", "host"]
_RUN_ON: Mapping[Slot, str] = {"spawner": "an inner run", "host": "an embedded run"}

SlotStage = Literal[RunPhase.STARTING, RunPhase.RUNNING]


@dataclass(frozen=True)
class CampaignLaunch:
    """A campaign run on its *slot*: its hop is ``None`` until a fresh mint or a fork's cut lands it."""

    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra="forbid")

    dataset_name: str
    slot: Slot
    # The check-in a Start mints from; null for every other launch. Its draft is served at its stage.
    draft_id: str | None = None
    # The campaign a fork spends on before its cut names its cycle; null for every other launch.
    campaign_id: str | None = None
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
# PLANNING by the process started for it. Holding both, it is ADMITTED on no named cycle yet, then HELD on the one it
# names. Past its place it moves only by a `records/box.py::LAUNCH_MOVES` line, or its END.
LaunchState = enum.StrEnum("LaunchState", ["IN_LINE", "PLANNING", "ADMITTED", "HELD", "RUNNING", "ENDED"])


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
    # The cycle it holds: ``None`` until its LAND files its share and its claim there.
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
    # Whether it was asked to open a campaign (`mints_campaign`), off its asked line: its LAND names a hop either way.
    mints: bool = False
    producer_id: str = ""
    # Refused where no place is free, never put in line, as its asked line files it.
    no_wait: bool = False
    # Its own process holds it: no second one takes it.
    taken: bool = False

    @property
    def what(self) -> str:
        """What holds the slot, in words: every surface naming a job says it this way."""
        where = None if self.hop is None else f"{self.hop.campaign_id}/{self.hop.cycle_id}"
        match self.holder:
            case CampaignLaunch(dataset_name=dataset, label=str(label)):
                return f"root {label} on {where or dataset}"
            case CampaignLaunch(campaign_id=str(parent), slot="machine"):
                return where or f"a fork in {parent}"
            case CampaignLaunch(dataset_name=dataset, slot="machine"):
                return where or f"a new campaign on {dataset}"
            case CampaignLaunch(dataset_name=dataset, slot=slot):
                return f"{_RUN_ON[slot]} on {where or dataset}"
            case ScoringPass(pass_kind=pass_kind):
                return f"{pass_kind} on {where or 'the workspace'}"
            case PaidCall(bucket=bucket):
                return f"a {bucket} call"
            case _:
                assert_never(self.holder)

    def landed_on(self, workspace: WorkspaceDir, campaign_id: str) -> CycleHop | None:
        """The cycle it landed on in *campaign_id*: before its LAND a job holds no share of any campaign's ceiling."""
        hop = self.hop
        if hop is None or hop.campaign_id != campaign_id or not self.runs_in(workspace):
            return None
        return hop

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

    def launched_on(self, day: str) -> bool:
        return self.created_at.startswith(day)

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
        """Its reservation and its share bind the account and the campaign while this holds."""
        return self.admitted and not self.released

    @property
    def state(self) -> LaunchState:
        if self.released:
            return LaunchState.ENDED
        if self.stage is RunPhase.RUNNING:
            return LaunchState.RUNNING
        if not self.admitted:
            return LaunchState.IN_LINE if self.stage is RunPhase.QUEUED else LaunchState.PLANNING
        return LaunchState.ADMITTED if self.hop is None else LaunchState.HELD

    @property
    def holds_slot(self) -> bool:
        """A machine slot: what the machine's capacity and an account's concurrency count."""
        return self.holds_spend and self.holder.slot == "machine"

    @property
    def person_launch(self) -> bool:
        """A campaign launch on the machine's slot: what the concurrent and daily ceilings count."""
        return isinstance(self.holder, CampaignLaunch) and self.holder.slot == "machine"
