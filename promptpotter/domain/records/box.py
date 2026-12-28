"""The box's log (`holders.py::BoxLog`, `jobs/box.jsonl`): every launch's moves, its queued ask and how it ended,
and each periodic step's last pass, one line each and in order. A `Job` is the fold of its lines."""

from collections.abc import Callable, Container, Mapping
from dataclasses import dataclass, replace
from typing import Annotated, ClassVar, Literal, assert_never

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.job import (
    CampaignLaunch,
    HomeWorkspace,
    Job,
    JobHolder,
    LaunchCommand,
    LaunchState,
    mints_campaign,
)
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import HeldBudget
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import FileKind, validation_reason


class JobAsked(FrozenModel):
    """A launch asked: with its slot and what it is *granted*, or waiting for both, its asker free to go: from here a
    freed slot promotes it."""

    event: Literal["asked"] = "asked"
    job_id: str
    user_id: str
    principal_id: str
    workspace: HomeWorkspace
    hop: CycleHop | None
    holder: JobHolder
    command: LaunchCommand | None
    created_at: str
    producer_id: str
    no_wait: bool
    granted: HeldBudget | None


class JobQueued(FrozenModel):
    """A launch back in line: the process started for it left it untaken or found its place gone, or its promoter died
    before one took it."""

    event: Literal["queued"] = "queued"
    job_id: str


class JobOffered(FrozenModel):
    """A launch out of the line, its promoter's until the process it starts for it takes it."""

    event: Literal["offered"] = "offered"
    job_id: str
    producer_id: str


class JobClaimed(FrozenModel):
    """A waiting launch's place, and what it is *granted* with it (`admission.py::claim_place`)."""

    event: Literal["claimed"] = "claimed"
    job_id: str
    granted: HeldBudget


class JobAdopted(FrozenModel):
    """The process that runs the job is its producer from here, one still waiting included: no lifecycle move."""

    event: Literal["adopted"] = "adopted"
    job_id: str
    producer_id: str


class JobLanded(FrozenModel):
    """A launch onto the cycle its mint or its cut named, or a running one onto the fork it rebased on."""

    event: Literal["landed"] = "landed"
    job_id: str
    hop: CycleHop


class JobStarted(FrozenModel):
    event: Literal["started"] = "started"
    job_id: str
    at: str


class JobEnded(FrozenModel):
    """Its release; *refusal* is its job's raise, whole (a declared stop keeps its words), *undone* what its exit could
    not do (a stop it failed to declare, a fork its withdrawal kept), filed in the same line (`JobRegistry.release`)."""

    event: Literal["ended"] = "ended"
    job_id: str
    at: str
    refusal: Refusal | None
    undone: str | None = None


class StepPassed(FrozenModel):
    """A periodic step's last pass, whole: a clean one (no faults) clears what an earlier one left."""

    event: Literal["step_passed"] = "step_passed"
    step: str
    faults: tuple[str, ...]


LaunchMove = JobClaimed | JobLanded | JobStarted
# THE launch lifecycle short of its END: the states each move leaves from.
LAUNCH_MOVES: Mapping[type[LaunchMove], tuple[LaunchState, ...]] = {
    JobClaimed: (LaunchState.PLANNING,),
    JobLanded: (LaunchState.ADMITTED, LaunchState.RUNNING),
    JobStarted: (LaunchState.ADMITTED, LaunchState.HELD),
}
BoxLine = Annotated[
    JobAsked | JobQueued | JobOffered | JobClaimed | JobAdopted | JobLanded | JobStarted | JobEnded | StepPassed,
    Field(discriminator="event"),
]
BOX_LINE: TypeAdapter[BoxLine] = TypeAdapter(BoxLine)


def told_line(line: Mapping[str, object], asked: Container[str]) -> BoxLine | str:
    """THE fold's reading of a line, read after the jobs *asked* before it: the line it takes, or why it cannot take it.
    `BoxFold.feed` reads by it, and `holders.py::BoxLog.append` refuses by it, so no such line is written."""
    try:
        told = BOX_LINE.validate_python(line)
    except ValidationError as exc:
        return validation_reason(exc, shown=1)
    if isinstance(told, JobAsked | StepPassed) or told.job_id in asked:
        return told
    return f"{told.event} names no asked job"


def asked_job(line: JobAsked) -> Job:
    asked = dict(line)
    del asked["event"]
    asked["stage"] = RunPhase.QUEUED if line.granted is None else RunPhase.STARTING
    return Job(**asked, started_at=None, released_at=None, mints=mints_campaign(line.holder, line.hop))


def moved(job: Job, line: LaunchMove | JobQueued | JobOffered | JobAdopted | JobEnded) -> Job:
    """THE fold clause of a job's line: what *job* reads past it."""
    match line:
        case JobQueued():
            return replace(job, stage=RunPhase.QUEUED, taken=False)
        case JobOffered(producer_id=producer) | JobAdopted(producer_id=producer):
            return replace(job, stage=RunPhase.STARTING, producer_id=producer, taken=isinstance(line, JobAdopted))
        case JobClaimed(granted=granted):
            return replace(job, granted=granted)
        case JobLanded(hop=hop):
            return replace(job, hop=hop)
        case JobStarted(at=at):
            return replace(job, stage=RunPhase.RUNNING, started_at=at)
        case JobEnded(at=at, refusal=refusal, undone=undone):
            return replace(job, released_at=at, refusal=refusal, undone=undone)
        case _:
            assert_never(line)


@dataclass(frozen=True)
class BoxFault:
    """A line the fold could not take: never dropped, its job (where it names one) held and counted as a slot while
    *producer_id* holds, the producer the line names, else its job's as read before it ("" where neither is known)."""

    offset: int
    job_id: str | None
    producer_id: str
    why: str

    @property
    def slot(self) -> str | int:
        """The one slot its lines hold: its job's, else its own line's."""
        return self.offset if self.job_id is None else self.job_id

    def said(self) -> str:
        return f"box log line {self.offset + 1}{'' if self.job_id is None else f' (job {self.job_id})'}: {self.why}"


@dataclass(frozen=True)
class Box:
    jobs: Mapping[str, Job]
    faults: tuple[BoxFault, ...]
    unswept: Mapping[str, tuple[str, ...]]

    def faulted(self, job_id: str) -> bool:
        return any(fault.job_id == job_id for fault in self.faults)

    def latest_launch(self, workspace: WorkspaceDir) -> CycleHop | None:
        """The cycle the newest started campaign launch in *workspace* last landed on (a mint, a resume, a fork, a seat
        and a rebase onto its fork alike), log order breaking a tie; ``None`` where none started there."""
        started = [
            (job.started_at, at, job.hop)
            for at, job in enumerate(self.jobs.values())
            if isinstance(job.holder, CampaignLaunch)
            and job.started_at is not None
            and job.hop is not None
            and job.runs_in(workspace)
        ]
        return max(started, key=lambda held: held[:2], default=(None, 0, None))[2]

    def held_faults(self, alive: Callable[[str], bool]) -> list[BoxFault]:
        """The unreadable lines that hold: each whose job is not read ended since, while the producer it names is
        *alive* (`holders.py::producer_alive`), so one whose producer is gone holds nothing, as a readable job's."""
        return [fault for fault in self.faults if alive(fault.producer_id) and not self._ended(fault.job_id)]

    def _ended(self, job_id: str | None) -> bool:
        return job_id is not None and (job := self.jobs.get(job_id)) is not None and job.released


class BoxFold:
    """The box log's line fold (`read_model.py::line_view`); `at_offset` is stamped before each line. A line that is
    not JSON blocks it from that line on (`read_model.py::_Feeder`); one `told_line` refuses is a counted fault, which
    only a line written past `BoxLog.append` can be."""

    kind: ClassVar[FileKind] = FileKind.BOX_LOG
    at_offset = 0

    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._faults: list[BoxFault] = []
        self._unswept: dict[str, tuple[str, ...]] = {}

    def feed(self, line: dict[str, object]) -> None:
        told = told_line(line, self._jobs)
        if isinstance(told, str):
            self._faults.append(self._fault(line, told))
        elif isinstance(told, StepPassed):
            self._unswept[told.step] = told.faults
        elif isinstance(told, JobAsked):
            self._jobs[told.job_id] = asked_job(told)
        else:
            self._jobs[told.job_id] = moved(self._jobs[told.job_id], told)

    def _fault(self, line: dict[str, object], why: str) -> BoxFault:
        named, producer = line.get("job_id"), line.get("producer_id")
        job_id = named if isinstance(named, str) else None
        if not isinstance(producer, str):
            producer = "" if job_id is None or (job := self._jobs.get(job_id)) is None else job.producer_id
        return BoxFault(self.at_offset, job_id, producer, why)

    def value(self) -> Box:
        return Box(
            jobs=dict(self._jobs),
            faults=tuple(self._faults),
            unswept={step: faults for step, faults in self._unswept.items() if faults},
        )
