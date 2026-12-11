"""The box's log (`holders.py::BoxLog`, `jobs/box.jsonl`): every launch's moves, its queued ask and how it ended,
the landing, and each periodic step's last pass, one line each and in order. A `Job` is the fold of its lines."""

from collections.abc import Callable, Container, Mapping
from dataclasses import dataclass, replace
from typing import Annotated, ClassVar, Literal, assert_never

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import HomeWorkspace, Job, JobHolder, LaunchCommand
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
    code_revision: str


class JobQueued(FrozenModel):
    """A queued launch's ask, filed once its command is acked: from here a freed slot promotes it, its asker free to
    go; the command it acts again is its asked line's (`Job.command`)."""

    event: Literal["queued"] = "queued"
    job_id: str


class JobClaimed(FrozenModel):
    """The queue's head took its slot for the process its claimer starts, still asked (`LaunchMove.CLAIM`)."""

    event: Literal["claimed"] = "claimed"
    job_id: str
    producer_id: str
    code_revision: str


class JobAdopted(FrozenModel):
    """The process that runs the job holds it from here: no lifecycle move, a new producer."""

    event: Literal["adopted"] = "adopted"
    job_id: str
    producer_id: str
    code_revision: str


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
    """Its release; *refusal* is the ending no run of it declared, *undone* what its exit could not do (a stop it
    failed to declare, a fork its withdrawal kept), filed in the same line (`JobRegistry.release`)."""

    event: Literal["ended"] = "ended"
    job_id: str
    at: str
    refusal: Refusal | None
    undone: str | None = None


class LandingClosed(FrozenModel):
    """Admission closed to every process not on *target*: the code the restarted box runs."""

    event: Literal["landing_closed"] = "landing_closed"
    target: str


class StepPassed(FrozenModel):
    """A periodic step's last pass, whole: a clean one (no faults) clears what an earlier one left."""

    event: Literal["step_passed"] = "step_passed"
    step: str
    faults: tuple[str, ...]


LaunchLine = JobClaimed | JobAdmitted | JobLanded | JobStarted | JobEnded
BoxLine = Annotated[
    JobAsked
    | JobQueued
    | JobClaimed
    | JobAdopted
    | JobAdmitted
    | JobLanded
    | JobStarted
    | JobEnded
    | LandingClosed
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
    if isinstance(told, JobAsked | LandingClosed | StepPassed) or told.job_id in asked:
        return told
    return f"{told.event} names no asked job"


def asked_job(line: JobAsked) -> Job:
    asked = dict(line)
    del asked["event"]
    return Job(**asked, started_at=None, released_at=None)


def moved(job: Job, line: LaunchLine | JobAdopted) -> Job:
    """THE fold clause of a job's line: what *job* reads past it."""
    match line:
        case JobClaimed() | JobAdopted():
            stage = RunPhase.STARTING if isinstance(line, JobClaimed) else job.stage
            return replace(job, stage=stage, producer_id=line.producer_id, code_revision=line.code_revision)
        case JobAdmitted(at=at, granted=granted):
            return replace(job, admitted_at=at, granted=granted)
        case JobLanded(hop=hop, granted=granted):
            return replace(job, hop=hop, granted=granted or job.granted)
        case JobStarted(at=at):
            return replace(job, stage=RunPhase.RUNNING, started_at=at)
        case JobEnded(at=at):
            return replace(job, released_at=at)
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
    refusals: Mapping[str, Refusal]
    # What each ended job's exit could not do (`JobEnded.undone`).
    undone: Mapping[str, str]
    faults: tuple[BoxFault, ...]
    landing: str | None
    unswept: Mapping[str, tuple[str, ...]]

    def faulted(self, job_id: str) -> bool:
        return any(fault.job_id == job_id for fault in self.faults)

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
        self._refusals: dict[str, Refusal] = {}
        self._undone: dict[str, str] = {}
        self._faults: list[BoxFault] = []
        self._landing: str | None = None
        self._unswept: dict[str, tuple[str, ...]] = {}

    def feed(self, line: dict[str, object]) -> None:
        told = told_line(line, self._jobs)
        if isinstance(told, str):
            self._faults.append(self._fault(line, told))
        elif isinstance(told, LandingClosed):
            self._landing = told.target
        elif isinstance(told, StepPassed):
            self._unswept[told.step] = told.faults
        elif isinstance(told, JobAsked):
            self._jobs[told.job_id] = asked_job(told)
        elif isinstance(told, JobQueued):
            self._asks.add(told.job_id)
        else:
            self._take(moved(self._jobs[told.job_id], told), told)

    def _fault(self, line: dict[str, object], why: str) -> BoxFault:
        named, producer = line.get("job_id"), line.get("producer_id")
        job_id = named if isinstance(named, str) else None
        if not isinstance(producer, str):
            producer = "" if job_id is None or (job := self._jobs.get(job_id)) is None else job.producer_id
        return BoxFault(self.at_offset, job_id, producer, why)

    def _take(self, job: Job, line: LaunchLine | JobAdopted) -> None:
        self._jobs[job.job_id] = job
        if not job.queued:
            self._asks.discard(job.job_id)
        if isinstance(line, JobEnded) and line.refusal is not None:
            self._refusals[job.job_id] = line.refusal
        if isinstance(line, JobEnded) and line.undone is not None:
            self._undone[job.job_id] = line.undone

    def value(self) -> Box:
        return Box(
            jobs=dict(self._jobs),
            asks=frozenset(self._asks),
            refusals=dict(self._refusals),
            undone=dict(self._undone),
            faults=tuple(self._faults),
            landing=self._landing,
            unswept={step: faults for step, faults in self._unswept.items() if faults},
        )
