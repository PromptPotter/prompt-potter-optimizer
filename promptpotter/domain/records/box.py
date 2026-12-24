"""The box's log (`holders.py::BoxLog`, `jobs/box.jsonl`): every launch's moves, its queued ask and how it ended,
and each periodic step's last pass, one line each and in order. A `Job` is the fold of its lines."""

from collections.abc import Callable, Container, Mapping
from dataclasses import dataclass, replace
from typing import Annotated, ClassVar, Literal, assert_never

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.job import CampaignLaunch, HomeWorkspace, Job, JobHolder, LaunchCommand, mints_campaign
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import HeldBudget
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import FileKind, validation_reason


class JobAsked(FrozenModel):
    """A launch asked, with a slot (``STARTING``) or a place in the queue."""

    event: Literal["asked"] = "asked"
    job_id: str
    user_id: str
    principal_id: str
    workspace: HomeWorkspace
    hop: CycleHop | None
    holder: JobHolder
    command: LaunchCommand | None
    stage: LaunchStage
    created_at: str
    producer_id: str


class JobQueued(FrozenModel):
    """A queued launch's ask, filed once its command is acked, and again where a process offered it left it untaken:
    from here a freed slot promotes it, its asker free to go; the command it acts again is its asked line's
    (`Job.command`)."""

    event: Literal["queued"] = "queued"
    job_id: str


class JobOffered(FrozenModel):
    """A queued launch offered to the process its promoter starts, the promoter's while it lives and the process has
    not answered: no promotion offers it again meanwhile."""

    event: Literal["offered"] = "offered"
    job_id: str
    producer_id: str


class JobClaimed(FrozenModel):
    """A queued launch taken from the queue by its own process, its slot with it (`LaunchMove.CLAIM`)."""

    event: Literal["claimed"] = "claimed"
    job_id: str
    producer_id: str


class JobAdopted(FrozenModel):
    """The process that runs the job holds it from here: no lifecycle move, a new producer."""

    event: Literal["adopted"] = "adopted"
    job_id: str
    producer_id: str


class JobAdmitted(FrozenModel):
    """*granted* is what its admission granted a run or a pass; ``None`` on a paid call's, which grants no run."""

    event: Literal["admitted"] = "admitted"
    job_id: str
    at: str
    granted: HeldBudget | None


class JobLanded(FrozenModel):
    """*granted* is its admission decided again on the cycle it lands on; ``None`` where a running launch lands on its
    fork, its grant unmoved."""

    event: Literal["landed"] = "landed"
    job_id: str
    hop: CycleHop
    granted: HeldBudget | None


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


LaunchLine = JobClaimed | JobAdmitted | JobLanded | JobStarted | JobEnded
BoxLine = Annotated[
    JobAsked
    | JobQueued
    | JobOffered
    | JobClaimed
    | JobAdopted
    | JobAdmitted
    | JobLanded
    | JobStarted
    | JobEnded
    | StepPassed,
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
    return Job(**asked, started_at=None, released_at=None, mints=mints_campaign(line.holder, line.hop))


def moved(job: Job, line: LaunchLine | JobAdopted) -> Job:
    """THE fold clause of a job's line: what *job* reads past it."""
    match line:
        case JobClaimed() | JobAdopted():
            stage = RunPhase.STARTING if isinstance(line, JobClaimed) else job.stage
            return replace(job, stage=stage, producer_id=line.producer_id)
        case JobAdmitted(at=at, granted=granted):
            return replace(job, admitted_at=at, granted=granted)
        case JobLanded(hop=hop, granted=granted):
            return replace(job, hop=hop, granted=granted or job.granted)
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
    # Each queued job whose ask is filed, while it waits.
    asks: frozenset[str]
    # The producer each waiting job is offered to, while unanswered (`JobOffered`).
    offered: Mapping[str, str]
    # Each job a worker took, claimed from the queue or adopted: no second worker takes it.
    taken: frozenset[str]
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
        self._asks: set[str] = set()
        self._offered: dict[str, str] = {}
        self._taken: set[str] = set()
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
        elif isinstance(told, JobQueued):
            self._asks.add(told.job_id)
            self._offered.pop(told.job_id, None)
        elif isinstance(told, JobOffered):
            self._offered[told.job_id] = told.producer_id
        else:
            if isinstance(told, JobClaimed | JobAdopted):
                self._taken.add(told.job_id)
            self._take(moved(self._jobs[told.job_id], told))

    def _fault(self, line: dict[str, object], why: str) -> BoxFault:
        named, producer = line.get("job_id"), line.get("producer_id")
        job_id = named if isinstance(named, str) else None
        if not isinstance(producer, str):
            producer = "" if job_id is None or (job := self._jobs.get(job_id)) is None else job.producer_id
        return BoxFault(self.at_offset, job_id, producer, why)

    def _take(self, job: Job) -> None:
        self._jobs[job.job_id] = job
        if not job.queued:
            self._asks.discard(job.job_id)
            self._offered.pop(job.job_id, None)

    def value(self) -> Box:
        return Box(
            jobs=dict(self._jobs),
            asks=frozenset(self._asks),
            offered=dict(self._offered),
            taken=frozenset(self._taken),
            faults=tuple(self._faults),
            unswept={step: faults for step, faults in self._unswept.items() if faults},
        )
