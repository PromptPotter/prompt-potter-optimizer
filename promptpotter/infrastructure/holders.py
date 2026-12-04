"""Who holds a resource. Every holder is a job, the fold of its lines in the box log (`BoxLog`), alive while it is
unreleased and its producer's OS lock is held; a cycle's holder is the job whose claim of it the account's book filed
last, and its run's own hold is the cycle lock, the one hold a process outside the registry can take."""

from pathlib import Path
from typing import NamedTuple

from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.domain.job import Job, ScoringPass
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.records.box import BOX_LINE, Box, BoxFold, BoxLine
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.store.log import Log
from promptpotter.infrastructure.store.read_model import line_view


class BoxLog(Log[BoxLine]):
    """The box's one append-only log (`config/paths.py::BOX_LOG_FILE`), kept whole: no job's history is cut."""

    def __init__(self, jobs_dir: Path) -> None:
        super().__init__(jobs_dir / BOX_LOG_FILE, BOX_LINE.dump_json)

    def box(self) -> Box:
        return line_view(self.path, BoxFold)


def read_box(jobs_dir: Path) -> Box:
    return BoxLog(jobs_dir).box()


def producer_alive(jobs_dir: Path, producer_id: str) -> bool:
    """An unstamped id reads as gone."""
    if not producer_id:
        return False
    try:
        path = producer_lock.producer_path(jobs_dir, producer_id)
    except ValueError:
        return False
    return producer_lock.held(path)


def in_flight(jobs_dir: Path, job: Job, box: Box) -> bool:
    """THE death rule: a job holds while unreleased and its producer's lock is held, whichever
    process asks; no in-process task stands in for the lock. A queued one whose ask is filed
    waits on disk, its asker gone or not, until a free slot promotes it or the sweep expires it."""
    if job.released:
        return False
    if job.queued and job.job_id in box.asks:
        return True
    return producer_alive(jobs_dir, job.producer_id)


def hold_released(jobs_dir: Path, hold: str | None) -> bool:
    """The job *hold* names is no longer in flight: what frees its claim, its pauses and its money (`ChargeBook.money`)
    in the same read, its end filed or not. A hold no job names (the cycle lock alone) ends only at its run boundary's
    void. A job a box log line cannot be read for is a lease like any other, named by `machine-status` and counted as
    a slot (`Box.held_faults`), never held for good: one whose ask is unreadable has no open line."""
    if hold is None:
        return False
    box = read_box(jobs_dir)
    job = box.jobs.get(hold)
    return job is None or not in_flight(jobs_dir, job, box)


class CycleHolder(NamedTuple):
    # ``None``: the cycle lock is held, and no live job claimed the cycle last.
    job: Job | None

    @property
    def stage(self) -> LaunchStage | None:
        """A launch's, claimed before its run started; a pass reads by its lock alone."""
        job = self.job
        if job is None or isinstance(job.holder, ScoringPass) or job.stage is RunPhase.RUNNING:
            return None
        return RunPhase.QUEUED if job.queued else RunPhase.STARTING

    @property
    def run(self) -> Job | None:
        """The run's job, admitted and its spend held: what a ceiling of the cycle's binds. A
        launch still at its gate holds no money yet, so a change reads its admission as pending."""
        job = self.job
        if job is None or not (job.admitted and job.holds_spend) or isinstance(job.holder, ScoringPass):
            return None
        return job


def holder_of(jobs_dir: Path, cycle_dir: Path, claimer: str | None) -> CycleHolder | None:
    """Who holds the cycle: *claimer*, the job whose claim of it the account's book filed last
    (`ChargeBook.claimer`), while it is in flight; else its run, while the cycle lock is held."""
    box = read_box(jobs_dir)
    job = None if claimer is None else box.jobs.get(claimer)
    if job is not None and in_flight(jobs_dir, job, box):
        return CycleHolder(job)
    return CycleHolder(None) if producer_lock.cycle_held(cycle_dir) else None
