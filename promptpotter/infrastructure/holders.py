"""Who holds a resource. Every holder is a job, alive while it is unreleased and its producer's OS
lock is held; a cycle names its holder by the last `Hold` on its ledger, and its run's own hold is
the cycle lock, the one hold a process outside the registry can take."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, NamedTuple, assert_never

from pydantic import ValidationError

from promptpotter.config.paths import ENDED_JOBS_DIR, QUEUED_JOBS_DIR, REFUSED_JOBS_DIR
from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_paths import validate_path_component
from promptpotter.domain.job import JOB_ADAPTER, Job, ScoringPass
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.records.money import Hold
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.store.io import open_text_robust
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.shared.errors import (
    FileKind,
    FileUnreadableError,
    NotFoundError,
    validation_reason,
)


def job_path(jobs_dir: Path, job_id: str) -> Path:
    try:
        return jobs_dir / f"{validate_path_component(job_id)}.json"
    except ValueError:
        # Names no file a registry could hold, so no job: refused as any absent one is.
        raise NotFoundError(f"no job {job_id!r}") from None


def queued_path(jobs_dir: Path, job_id: str) -> Path:
    """Where a queued job's ask is filed (`command_events.py::QueuedLaunch`)."""
    return job_path(jobs_dir, job_id).parent / QUEUED_JOBS_DIR / f"{job_id}.json"


def refused_path(jobs_dir: Path, job_id: str) -> Path:
    """Where a job's release files the ending no run of it declared (`JobRegistry.release`)."""
    return job_path(jobs_dir, job_id).parent / REFUSED_JOBS_DIR / f"{job_id}.json"


def ended_path(jobs_dir: Path, job_id: str) -> Path:
    """Where a released job is kept once no count reads it (`JobRegistry._persist`)."""
    return job_path(jobs_dir, job_id).parent / ENDED_JOBS_DIR / f"{job_id}.json"


def read_job(path: Path, staged: bytes | None = None) -> Job | None:
    """``None``: no such job, or one deleted since the listing; a file that does not load raises.
    *staged* reads as the file's bytes."""
    raw: str | bytes
    if staged is not None:
        raw = staged
    else:
        try:
            with open_text_robust(path) as fh:
                raw = fh.read()
        except FileNotFoundError:
            return None
    try:
        return JOB_ADAPTER.validate_json(raw)
    except ValidationError as exc:
        raise FileUnreadableError(
            FileKind.JOB, path=str(path), reason=validation_reason(exc, shown=1)
        ) from exc


def producer_alive(jobs_dir: Path, producer_id: str) -> bool:
    """An unstamped id reads as gone."""
    if not producer_id:
        return False
    try:
        path = producer_lock.producer_path(jobs_dir, producer_id)
    except ValueError:
        return False
    return producer_lock.held(path)


def in_flight(jobs_dir: Path, job: Job) -> bool:
    """THE death rule: a job holds while unreleased and its producer's lock is held, whichever
    process asks; no in-process task stands in for the lock. A queued one whose ask is filed
    waits on disk, its asker gone or not, until a free slot promotes it or the sweep expires it."""
    if job.released:
        return False
    if job.queued and queued_path(jobs_dir, job.job_id).is_file():
        return True
    return producer_alive(jobs_dir, job.producer_id)


def hold_released(jobs_dir: Path, hold: str | None) -> bool:
    """The job *hold* names is no longer in flight. A hold no job names (the cycle lock alone)
    ends only at its run boundary's void."""
    if hold is None:
        return False
    job = read_job(job_path(jobs_dir, hold))
    return job is None or not in_flight(jobs_dir, job)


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
        if (
            job is None
            or not (job.admitted and job.holds_spend)
            or isinstance(job.holder, ScoringPass)
        ):
            return None
        return job


class _CycleHold(NamedTuple):
    """The last job's hold on the cycle, and whether a run declared itself since."""

    hold: Hold
    declared: bool


class _HoldFold:
    records: ClassVar[RecordClasses] = (Hold, RunPhaseRecord)

    def __init__(self) -> None:
        self._found: _CycleHold | None = None

    def feed(self, record: Hold | RunPhaseRecord) -> None:
        match record:
            case RunPhaseRecord():
                if self._found is not None:
                    self._found = self._found._replace(declared=True)
            # A campaign's ceiling, drawing on nothing, claims no cycle.
            case Hold() if record.parent is not None:
                self._found = _CycleHold(record, declared=False)
            case Hold():
                pass
            case _:
                assert_never(record)

    def value(self) -> _CycleHold | None:
        return self._found


LedgerIndex.readers(_HoldFold)


def claim_on(ledger: Path) -> str | None:
    """The job whose hold *ledger* names last: its cycle's claim, live or ended."""
    held = LedgerIndex.of(ledger).view(_HoldFold)
    return None if held is None else held.hold.hold_id


def holder_of(jobs_dir: Path, cycle_dir: Path) -> CycleHolder | None:
    """Who holds the cycle: the live job whose hold its ledger names last, until that job's run
    declares itself; from then on, while the cycle lock is held."""
    held = LedgerIndex.of(CycleLayout(cycle_dir).ledger).view(_HoldFold)
    job = None if held is None else read_job(job_path(jobs_dir, held.hold.hold_id))
    job = job if job is not None and in_flight(jobs_dir, job) else None
    if job is not None and held is not None and not held.declared:
        return CycleHolder(job, declared=False)
    return CycleHolder(job, declared=True) if producer_lock.cycle_held(cycle_dir) else None
