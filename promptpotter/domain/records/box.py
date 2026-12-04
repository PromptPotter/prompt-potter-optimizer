"""The box's log (`holders.py::BoxLog`, `jobs/box.jsonl`): every launch's moves, its queued ask and how it ended,
the landing, and each periodic step's last pass, one line each and in order. A `Job` is the fold of its lines."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Annotated, Any, ClassVar, Literal, assert_never

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.domain.command_events import QueuedLaunch
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import Job, JobHolder, LaunchMove
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import FileKind, validation_reason


class Asked(FrozenModel):
    """A launch asked, with a slot (``STARTING``) or a place in the queue."""

    event: Literal["asked"] = "asked"
    job_id: str
    user_id: str
    principal_id: str
    workspace: str
    hop: CycleHop | None
    holder: JobHolder
    stage: LaunchStage
    at: str
    producer_id: str
    code_revision: str


class Queued(FrozenModel):
    """A queued launch's ask, filed once its command is acked: the job waits on it, its asker free to go. Its
    command's id rides the ask (`QueuedLaunch.command_id`)."""

    event: Literal["queued"] = "queued"
    job_id: str
    ask: QueuedLaunch


class Claimed(FrozenModel):
    """The queue's head took its slot for the process its claimer starts, still asked (`LaunchMove.CLAIM`)."""

    event: Literal["claimed"] = "claimed"
    job_id: str
    producer_id: str
    code_revision: str


class Adopted(FrozenModel):
    """The process that runs the job holds it from here: no lifecycle move, a new producer."""

    event: Literal["adopted"] = "adopted"
    job_id: str
    producer_id: str
    code_revision: str


class Admitted(FrozenModel):
    event: Literal["admitted"] = "admitted"
    job_id: str
    at: str


class Landed(FrozenModel):
    event: Literal["landed"] = "landed"
    job_id: str
    hop: CycleHop


class Started(FrozenModel):
    event: Literal["started"] = "started"
    job_id: str
    at: str


class Ended(FrozenModel):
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


LaunchLine = Claimed | Admitted | Landed | Started | Ended
BoxLine = Annotated[
    Asked | Queued | Claimed | Adopted | Admitted | Landed | Started | Ended | LandingClosed | StepPassed,
    Field(discriminator="event"),
]
BOX_LINE: TypeAdapter[BoxLine] = TypeAdapter(BoxLine)

# The line each `LAUNCH_MOVES` move appends.
MOVE_LINES: Mapping[LaunchMove, type[LaunchLine]] = {
    LaunchMove.CLAIM: Claimed,
    LaunchMove.ADMIT: Admitted,
    LaunchMove.LAND: Landed,
    LaunchMove.START: Started,
    LaunchMove.END: Ended,
}


def asked_job(line: Asked) -> Job:
    return Job(
        job_id=line.job_id,
        user_id=line.user_id,
        principal_id=line.principal_id,
        workspace=line.workspace,
        hop=line.hop,
        holder=line.holder,
        stage=line.stage,
        created_at=line.at,
        started_at=None,
        released_at=None,
        producer_id=line.producer_id,
        code_revision=line.code_revision,
    )


def moved(job: Job, line: LaunchLine | Adopted) -> Job:
    """THE fold clause of a job's line: what *job* reads past it."""
    match line:
        case Claimed() | Adopted():
            stage = RunPhase.STARTING if isinstance(line, Claimed) else job.stage
            return replace(job, stage=stage, producer_id=line.producer_id, code_revision=line.code_revision)
        case Admitted(at=at):
            return replace(job, admitted_at=at)
        case Landed(hop=hop):
            return replace(job, hop=hop)
        case Started(at=at):
            return replace(job, stage=RunPhase.RUNNING, started_at=at)
        case Ended(at=at):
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
    # Each queued job's filed ask, while it waits.
    asks: Mapping[str, QueuedLaunch]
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
    """The box log's line fold (`read_model.py::LineIndex`); `at_offset` is stamped before each line."""

    kind: ClassVar[FileKind] = FileKind.BOX_LOG
    at_offset = 0

    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._asks: dict[str, QueuedLaunch] = {}
        self._refusals: dict[str, Refusal] = {}
        self._faults: list[BoxFault] = []
        self._landing: str | None = None
        self._unswept: dict[str, tuple[str, ...]] = {}

    def feed(self, line: dict[str, Any]) -> None:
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
        elif isinstance(told, Asked):
            self._jobs[told.job_id] = asked_job(told)
        elif (job := self._jobs.get(told.job_id)) is None:
            self._faults.append(BoxFault(self.at_offset, told.job_id, f"{told.event} names no asked job"))
        elif isinstance(told, Queued):
            self._asks[told.job_id] = told.ask
        else:
            self._take(moved(job, told), told)

    def _take(self, job: Job, line: LaunchLine | Adopted) -> None:
        self._jobs[job.job_id] = job
        if not job.queued:
            self._asks.pop(job.job_id, None)
        if isinstance(line, Ended) and line.refusal is not None:
            self._refusals[job.job_id] = line.refusal

    def value(self) -> Box:
        return Box(
            jobs=dict(self._jobs),
            asks=dict(self._asks),
            refusals=dict(self._refusals),
            faults=tuple(self._faults),
            landing=self._landing,
            unswept={step: faults for step, faults in self._unswept.items() if faults},
        )
