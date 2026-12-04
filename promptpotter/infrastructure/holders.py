"""Who holds a resource. Every holder is a job, the fold of its lines in the box log (`BoxLog`), alive while it is
unreleased and its producer's OS lock is held; a cycle names its holder by the last `Hold` on its ledger, and its
run's own hold is the cycle lock, the one hold a process outside the registry can take."""

from pathlib import Path
from typing import NamedTuple

from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.domain.cycle_state import CYCLE_HOLDS
from promptpotter.domain.job import Job, ScoringPass
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.records.box import BOX_LINE, Box, BoxFold, BoxLine
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.store.log import Log
from promptpotter.infrastructure.store.read_model import LineIndex, read_line


class BoxLog(Log[BoxLine]):
    """The box's one append-only log (`config/paths.py::BOX_LOG_FILE`), kept whole: no job's history is cut."""

    def __init__(self, jobs_dir: Path) -> None:
        super().__init__(jobs_dir / BOX_LOG_FILE, BOX_LINE.dump_json)

    def box(self) -> Box:
        return LineIndex.of(self.path, (BoxFold,)).view(BoxFold)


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
    void; one a box log line cannot be read for is held, as no job is known dead for it (`Box.faults`)."""
    if hold is None:
        return False
    box = read_box(jobs_dir)
    if box.faulted(hold):
        return False
    job = box.jobs.get(hold)
    return job is None or not in_flight(jobs_dir, job, box)


class CycleHolder(NamedTuple):
    # ``None``: the cycle lock is held, and no live job's hold names the cycle.
    job: Job | None
    # Its run declared itself since: the cycle lock is its hold from then on.
    declared: bool

    @property
    def stage(self) -> LaunchStage | None:
        """A launch's, claimed before its run holds the cycle; a pass reads by its lock alone."""
        if self.declared or self.job is None or isinstance(self.job.holder, ScoringPass):
            return None
        return RunPhase.QUEUED if self.job.queued else RunPhase.STARTING

    @property
    def run(self) -> Job | None:
        """The run's job, admitted and its spend held: what a ceiling of the cycle's binds. A
        launch still at its gate holds no money yet, so a change reads its admission as pending."""
        job = self.job
        if job is None or not (job.admitted and job.holds_spend) or isinstance(job.holder, ScoringPass):
            return None
        return job


def holder_of(jobs_dir: Path, cycle_dir: Path) -> CycleHolder | None:
    """Who holds the cycle: the live job whose hold its ledger names last, until that job's run
    declares itself; from then on, while the cycle lock is held."""
    held, box = read_line(cycle_dir, CYCLE_HOLDS), read_box(jobs_dir)
    job = None if held.holder is None else box.jobs.get(held.holder.hold_id)
    job = job if job is not None and in_flight(jobs_dir, job, box) else None
    if job is not None and not held.declared:
        return CycleHolder(job, declared=False)
    return CycleHolder(job, declared=True) if producer_lock.cycle_held(cycle_dir) else None
