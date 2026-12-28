"""Who holds a resource. Every holder is a job, the fold of its lines in the box log (`BoxLog`), alive while it is
unreleased and its producer's OS lock is held; a cycle's holder is the job whose claim of it the account's book filed
last, while it is in flight on that cycle (a run moved onto a fork holds the fork alone), and its producer once
it STARTs (`CycleHolder.producing`): no hold of a cycle is taken beside its claim."""

from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import NamedTuple

from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import Job, ScoringPass
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.records.box import Box, BoxFault, BoxFold, BoxLine, JobAsked, told_line
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import filed_json
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.store.io import Appended
from promptpotter.infrastructure.store.read_model import Log, line_dict, line_view
from promptpotter.shared.errors import ConflictError


class BoxLog(Log[BoxLine]):
    """The box's one append-only log (`config/paths.py::BOX_LOG_FILE`), kept whole: no job's history is cut."""

    def __init__(self, jobs_dir: Path) -> None:
        super().__init__(jobs_dir / BOX_LOG_FILE, lambda row: filed_json(row).encode())

    def append(self, *rows: BoxLine, check: Callable[[], object] = lambda: None) -> Appended:
        """Refused whole, inside the write, where the fold cannot take a row (`records/box.py::told_line`): a line on
        the log the fold refuses was written past this door, and one torn by a crash blocks the fold (`_Feeder`)."""

        def taken() -> None:
            check()
            asked = set(self.box().jobs)
            for row in rows:
                told = told_line(line_dict(filed_json(row).encode()), asked)
                if isinstance(told, str):
                    raise ValueError(f"the box log refuses a line its fold cannot take: {told}")
                if isinstance(told, JobAsked):
                    asked.add(told.job_id)

        return super().append(*rows, check=taken)

    def box(self) -> Box:
        return line_view(self.path, BoxFold)


def read_box(jobs_dir: Path) -> Box:
    return BoxLog(jobs_dir).box()


def launched(jobs_dir: Path, command_id: str) -> bool:
    """Whether *command_id* asked a job that outlives its filer, waiting in line or taken by its own process, so a retry
    under its key answers it."""
    jobs = read_box(jobs_dir).jobs.values()
    asked = (job for job in jobs if job.command is not None and job.command.command_id == command_id)
    return any(job.on_disk or job.taken for job in asked)


def producer_alive(jobs_dir: Path, producer_id: str) -> bool:
    """An unstamped id reads as gone."""
    if not producer_id:
        return False
    try:
        path = producer_lock.producer_path(jobs_dir, producer_id)
    except ValueError:
        return False
    return producer_lock.held(path)


def held_faults(jobs_dir: Path, box: Box) -> list[BoxFault]:
    """*box*'s unreadable lines that hold, by the death rule `in_flight` reads a job by: its producer's lock."""
    return box.held_faults(partial(producer_alive, jobs_dir))


def in_flight(jobs_dir: Path, job: Job) -> bool:
    """THE death rule: a job holds while unreleased and its producer's lock is held, whichever
    process asks; no in-process task stands in for the lock. One that waits on disk
    outlives its asker and its promoter, until its own process takes it or the sweep expires it."""
    return job.on_disk or (not job.released and producer_alive(jobs_dir, job.producer_id))


def died(job: Job) -> ConflictError:
    """What a job's ending says where its producer died holding it: the one wording, read and filed by the sweep."""
    if not job.admitted:
        return ConflictError("its producer died while it waited, holding nothing")
    ran = "ended" if job.started_at else "held the cycle"
    return ConflictError(f"its producer died before its run {ran}")


def unsaid_ending(jobs_dir: Path, job: Job) -> Refusal | None:
    """What *job* ended on unsaid by its run, as its END line filed it; one unswept, as the sweep files it."""
    if job.refusal is not None:
        return job.refusal
    if job.released or in_flight(jobs_dir, job):
        return None
    return Refusal.of(died(job))


def hold_released(jobs_dir: Path, hold: str | None) -> bool:
    """The job *hold* names is no longer in flight: what frees its claim, its pauses and its money (`ChargeBook.money`)
    in the same read, its end filed or not. A job a box log line cannot be read for is a lease like any other, named by `machine-status` and counted as
    a slot, never held for good: it holds while the producer its line names holds (`Box.held_faults`)."""
    if hold is None:
        return False
    box = read_box(jobs_dir)
    if any(fault.job_id == hold for fault in held_faults(jobs_dir, box)):
        return False
    job = box.jobs.get(hold)
    return job is None or not in_flight(jobs_dir, job)


class CycleHolder(NamedTuple):
    job: Job

    @property
    def stage(self) -> LaunchStage | None:
        """A launch's, claimed before its run started; a pass reads by its job's START alone."""
        return None if self.scoring or self.job.stage is RunPhase.RUNNING else self.job.stage

    @property
    def run(self) -> Job | None:
        """The run's job, admitted and its spend held: what a ceiling of the cycle's binds. A
        launch still at its gate holds no money yet, so a change reads its admission as pending."""
        job = self.job
        if not (job.admitted and job.holds_spend) or self.scoring:
            return None
        return job

    @property
    def scoring(self) -> bool:
        return isinstance(self.job.holder, ScoringPass)

    @property
    def producing(self) -> bool:
        """Its job STARTed, a run or a pass: the cycle's producer, whose clocks grade its run state."""
        return self.job.stage is RunPhase.RUNNING


def holder_of(jobs_dir: Path, hop: CycleHop, claimer: str | None) -> CycleHolder | None:
    """Who holds *hop*'s cycle: *claimer*, the job whose claim of it the account's book filed last
    (`ChargeBook.claimer`), while it is in flight on it: a fork's claim moves its job off the parent."""
    job = None if claimer is None else read_box(jobs_dir).jobs.get(claimer)
    return CycleHolder(job) if job is not None and job.hop == hop and in_flight(jobs_dir, job) else None
