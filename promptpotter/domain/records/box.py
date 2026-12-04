"""The box's log (`holders.py::BoxLog`, `jobs/box.jsonl`): every launch's moves, its queued ask and how it ended,
the landing, and each periodic step's last pass, one line each and in order. A `Job` is the fold of its lines."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Annotated, ClassVar, Literal, assert_never

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import Job, JobHolder, LaunchCommand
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
    workspace: str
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
    """Its release; *refusal* is the ending no run of it declared, filed in the same line (`JobRegistry.release`)."""

    event: Literal["ended"] = "ended"
    job_id: str
    at: str
    refusal: Refusal | None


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
    """A line the fold could not take: never dropped, its job (where it names one) held and counted as a slot."""

    offset: int
    job_id: str | None
    why: str

    def said(self) -> str:
        return f"box log line {self.offset + 1}{'' if self.job_id is None else f' (job {self.job_id})'}: {self.why}"


@dataclass(frozen=True)
class Box:
    jobs: Mapping[str, Job]
    # Each queued job whose ask is filed, while it waits.
    asks: frozenset[str]
    refusals: Mapping[str, Refusal]
    faults: tuple[BoxFault, ...]
    landing: str | None
    unswept: Mapping[str, tuple[str, ...]]

    def faulted(self, job_id: str) -> bool:
        return any(fault.job_id == job_id for fault in self.faults)

    def held_faults(self) -> int:
        """The slots the unreadable lines hold: each one whose job is not read ended since."""
        unnamed = sum(1 for fault in self.faults if fault.job_id is None)
        return unnamed + len({f.job_id for f in self.faults if f.job_id is not None and not self._ended(f.job_id)})

    def _ended(self, job_id: str) -> bool:
        return (job := self.jobs.get(job_id)) is not None and job.released


class BoxFold:
    """The box log's line fold (`read_model.py::line_view`); `at_offset` is stamped before each line. A line that is
    not JSON blocks it from that line on (`read_model.py::_Feeder`); one that fails its schema is a counted fault."""

    kind: ClassVar[FileKind] = FileKind.BOX_LOG
    at_offset = 0

    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._asks: set[str] = set()
        self._refusals: dict[str, Refusal] = {}
        self._faults: list[BoxFault] = []
        self._landing: str | None = None
        self._unswept: dict[str, tuple[str, ...]] = {}

    def feed(self, line: dict[str, object]) -> None:
        named = line.get("job_id")
        job_id = named if isinstance(named, str) else None
        try:
            told = BOX_LINE.validate_python(line)
        except ValidationError as exc:
            self._faults.append(BoxFault(self.at_offset, job_id, validation_reason(exc, shown=1)))
            return
        if isinstance(told, LandingClosed):
            self._landing = told.target
        elif isinstance(told, StepPassed):
            self._unswept[told.step] = told.faults
        elif isinstance(told, JobAsked):
            self._jobs[told.job_id] = asked_job(told)
        elif (job := self._jobs.get(told.job_id)) is None:
            self._faults.append(BoxFault(self.at_offset, told.job_id, f"{told.event} names no asked job"))
        elif isinstance(told, JobQueued):
            self._asks.add(told.job_id)
        else:
            self._take(moved(job, told), told)

    def _take(self, job: Job, line: LaunchLine | JobAdopted) -> None:
        self._jobs[job.job_id] = job
        if not job.queued:
            self._asks.discard(job.job_id)
        if isinstance(line, JobEnded) and line.refusal is not None:
            self._refusals[job.job_id] = line.refusal

    def value(self) -> Box:
        return Box(
            jobs=dict(self._jobs),
            asks=frozenset(self._asks),
            refusals=dict(self._refusals),
            faults=tuple(self._faults),
            landing=self._landing,
            unswept={step: faults for step, faults in self._unswept.items() if faults},
        )
