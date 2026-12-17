import asyncio
import secrets
import tempfile
from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from contextlib import ExitStack, contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import IO

from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.capacity import resolve_run_capacity
from promptpotter.application.jobs.interlock import (
    ADMISSION_CLOSED_WORDS,
    AdmissionClosed,
    AdmissionGate,
    admission_closed,
)
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.job import (
    LAUNCH_MOVES,
    CampaignLaunch,
    Job,
    JobHolder,
    LaunchCommand,
    LaunchMove,
    LaunchMoveError,
    under_home,
)
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.records.box import (
    Box,
    JobAdmitted,
    JobAdopted,
    JobAsked,
    JobClaimed,
    JobEnded,
    JobLanded,
    JobQueued,
    JobStarted,
    LaunchLine,
    StepPassed,
    asked_job,
    moved,
)
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import HeldBudget
from promptpotter.infrastructure.holders import BoxLog, held_faults, in_flight
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.producer_lock import this_producer
from promptpotter.infrastructure.store.io import rung_until
from promptpotter.shared.clock import iso_z, utcnow_iso
from promptpotter.shared.errors import (
    ConflictError,
    FileKind,
    FileUnreadableError,
    PotterError,
    ServerFaultError,
    UnavailableError,
)

# How much of what a promoted process said before it died its refusal keeps.
_LAST_WORDS_BYTES = 2000


def _counted_on(job: Job, day: str) -> bool:
    """What the daily quota counts: a campaign launch of *day*; a scoring pass is load, never one."""
    return job.launched_on(day) and job.person_launch


def _died(job: Job) -> ConflictError:
    if not job.admitted:
        # Its money may have been filed before its admit line: that hold ended with its producer (`hold_released`).
        return ConflictError("its producer died before its admission was stamped, any hold it filed ending with it")
    ran = "ended" if job.started_at else "held the cycle"
    return ConflictError(f"its producer died before its run {ran}")


def _last_words(said: IO[bytes]) -> str:
    """The tail of what a process wrote to its log before it died, as one line."""
    said.seek(0, 2)
    said.seek(max(0, said.tell() - _LAST_WORDS_BYTES))
    words = " ".join(said.read().decode("utf-8", "replace").split())
    return f": {words}" if words else ""


def launch_interrupted(exc: BaseException) -> bool:
    """Someone ASKED the launch to stop; neither type is visible to ``except Exception``."""
    return isinstance(exc, KeyboardInterrupt | asyncio.CancelledError)


def _withdrawn(said: str) -> ConflictError:
    """A launch stopped on request before it started, which reads as a cancel, never a failure
    (`command_reading.py::_on_cycle`)."""
    return ConflictError(said, code="command_cancelled")


class JobRegistry:
    """The box log's one writer (`holders.py::BoxLog`): no process reaps another's live job without proving its
    producer gone."""

    @classmethod
    def attach(cls, jobs_dir: Path) -> JobRegistry:
        return cls(jobs_dir, capacity=resolve_run_capacity)

    def __init__(self, jobs_dir: Path, *, capacity: Callable[[int], int]) -> None:
        self.jobs_dir = jobs_dir
        # Made by its first write (a line, a lock), never here: a landing's plan reads it and writes nothing.
        self._log = BoxLog(jobs_dir)
        # Every thread's and process's, reentrant: under `admission_gate`, `release` retakes it.
        self._gate = AdmissionGate.over(jobs_dir)
        self._capacity = capacity

    def capacity(self, live: int) -> int:
        """The slots the machine admits with *live* held."""
        return self._capacity(live)

    def _box(self) -> Box:
        return self._log.box()

    def _producer(self) -> str:
        # Not at construction: the token takes a process-lifetime lock, and a reader is no producer.
        return this_producer(self.jobs_dir)

    def create(
        self,
        *,
        user_id: str,
        principal_id: str,
        workspace: WorkspaceDir,
        hop: CycleHop | None,
        holder: JobHolder,
        command: LaunchCommand | None = None,
        stage: LaunchStage = RunPhase.STARTING,
    ) -> Job:
        """A launch ASKED: with a slot (``STARTING``) or a place in the queue."""
        with self.admission_gate():
            # A deploy holds only a job that starts its own process from the tree; a live run's own ask is admitted.
            closed = self.admission_closed()
            if closed is AdmissionClosed.OTHER_KEY or (closed is AdmissionClosed.DEPLOY and holder.slot == "machine"):
                _title, words = ADMISSION_CLOSED_WORDS[closed]
                raise UnavailableError(f"{words.capitalize()}. Nothing was started.", code="landing")
            asked = JobAsked(
                job_id=secrets.token_urlsafe(12),
                user_id=user_id,
                principal_id=principal_id,
                workspace=under_home(workspace),
                hop=hop,
                holder=holder,
                command=command,
                stage=stage,
                created_at=utcnow_iso(),
                producer_id=self._producer(),
            )
            self._log.append(asked)
        return asked_job(asked)

    @contextmanager
    def admission_gate(self, *, launching: bool = False) -> Iterator[None]:
        """Every ceiling read belongs inside: outside, two admissions read one free slot and take it."""
        with self._gate.held(launching=launching):
            yield

    def request_slot(
        self,
        *,
        user_id: str,
        principal_id: str,
        workspace: WorkspaceDir,
        holder: JobHolder,
        hop: CycleHop | None = None,
        command: LaunchCommand | None = None,
    ) -> Job:
        """Count, capacity and write stay under the gate with no ``await`` between them: only a job on the machine's
        slot queues, as only it counts."""
        with self.admission_gate():
            queues = holder.slot == "machine" and not self.has_room(1)
            stage: LaunchStage = RunPhase.QUEUED if queues else RunPhase.STARTING
            return self.create(
                user_id=user_id,
                principal_id=principal_id,
                workspace=workspace,
                hop=hop,
                holder=holder,
                command=command,
                stage=stage,
            )

    def occupied(self) -> int:
        """Slots held machine-wide: every live slot, and each job a box log line cannot be read for while that line's
        producer holds."""
        box = self._box()
        unreadable = {fault.slot for fault in held_faults(self.jobs_dir, box)}
        return len(self._live(box, lambda j: j.holds_slot, user_id=None)) + len(unreadable)

    def has_room(self, count: int) -> bool:
        """Whether *count* slots asked together all start now; ask it under the gate that takes them."""
        with self.admission_gate():
            live = self.occupied()
            return all(live + i < self._capacity(live + i) for i in range(count))

    def file_ask(self, job_id: str) -> None:
        """A queued launch's ask, filed on its job once its command is acked: from here the
        job waits on the box log, its asker free to go (`holders.py::in_flight`)."""
        with self.admission_gate():
            if (job := self._box().jobs.get(job_id)) is not None and job.queued:
                self._log.append(JobQueued(job_id=job_id))

    def queue_order(self) -> list[Job]:
        """Least-served first: plain FIFO lets one account's burst push everyone else behind it."""
        held = Counter(j.user_id for j in self.list_running())
        return sorted(self.list_queued(), key=lambda j: (held[j.user_id], j.created_at, j.job_id))

    def promote(self) -> None:
        """What frees a slot (a release, the sweep) promotes, never a waiter's clock. Off the gate:
        the process it starts takes it. The rest wait for the next promotion where a start is refused, as a start
        this machine refused it refuses again."""
        while (job_id := self._claim_head()) is not None and self.start(job_id):
            pass

    def start(self, job_id: str) -> bool:
        """THE start of a job's own process (`worker.py`), the queue's head a freed slot promotes and a job that took
        its slot at its ask alike, off the gate. Its words until it lands are its own: one dying before it adopts its
        job is refused with its last words, and from its LAND its log is its cycle's (`worker.py::work`). ``False``
        where no process started, the job ended with why."""
        with ExitStack() as unstarted:
            said = unstarted.enter_context(tempfile.TemporaryFile())
            try:
                child = spawning.start(job_id, log=said)
            except OSError as refused:
                # Its asker or claimer lives on, so no lease ends it: ended here, with why.
                with self.admission_gate():
                    self._end(job_id, ConflictError(f"its process did not start: {refused}"))
                return False
            # Its adoption's word closes it.
            unstarted.pop_all()

        def unadopted(took: bool) -> None:
            with said:
                if not took:
                    self.release(job_id, ConflictError(f"refused before its admission{_last_words(said)}"))

        # This process may exit first, and the sweep then ends a job never taken.
        spawning.on_adoption(child, job_id, unadopted)
        return True

    async def until[T](self, take: Callable[[Box], T | None]) -> T:
        """What *take* first answers of the box, read now and again at each line appended: how a job waits on
        another's line (a head-to-head's arm on the arm before it, a terminal on its arms' ends), never on a clock."""
        return await rung_until(lambda: take(self._box()), self._log.path)

    def _claim_head(self) -> str | None:
        # A deploy or a landing past this code holds the queue: what it promotes starts on the tree it reads.
        with self.admission_gate():
            if not self.has_room(1) or self.admission_closed() is not None:
                return None
            asks = self._box().asks
            for job in self.queue_order():
                if job.job_id in asks:
                    self.move(job.job_id, LaunchMove.CLAIM)
                    return job.job_id
        return None

    def cancel_queued(self, job_id: str) -> Job | None:
        """The job withdrawn; ``None`` where it is no longer queued. Whose act it is, the caller asks."""
        with self.admission_gate():
            job = self.get(job_id)
            if job is None or not job.queued:
                return None
            self._end(job_id, _withdrawn("withdrawn from the queue"))
            return job

    def move(
        self, job_id: str, move: LaunchMove, *, hop: CycleHop | None = None, granted: HeldBudget | None = None
    ) -> Job | None:
        """THE one writer of a launch's phase, every door's: *move* by its `LAUNCH_MOVES` row, a LAND onto *hop*, an
        ADMIT or a LAND filing what its admission *granted*.
        ``None`` where the job is gone, or an END finds it ended (once: a queue waiter waking on a job already
        ended raises into a second release); an undeclared move raises `LaunchMoveError`."""
        line: LaunchLine
        match move:
            case LaunchMove.CLAIM:
                # The claimer holds it until the process it starts adopts it.
                line = JobClaimed(job_id=job_id, producer_id=self._producer())
            case LaunchMove.ADMIT:
                line = JobAdmitted(job_id=job_id, at=utcnow_iso(), granted=granted)
            case LaunchMove.LAND:
                assert hop is not None, "a launch lands on a cycle"
                line = JobLanded(job_id=job_id, hop=hop, granted=granted)
            case LaunchMove.START:
                line = JobStarted(job_id=job_id, at=utcnow_iso())
            case LaunchMove.END:
                line = JobEnded(job_id=job_id, at=utcnow_iso(), refusal=None)
        return self._moved(move, line)

    def _moved(self, move: LaunchMove, line: LaunchLine) -> Job | None:
        # Read and appended under the gate: a move read outside it lands on a job another move changed.
        sources, targets = LAUNCH_MOVES[move]
        with self.admission_gate():
            job = self.get(line.job_id)
            if job is None or (move is LaunchMove.END and job.released):
                return None
            if job.state not in sources:
                raise LaunchMoveError(f"job {job.job_id} is {job.state}: no {move} from there")
            if (after := moved(job, line)).state not in targets:
                raise LaunchMoveError(f"job {job.job_id}: {move} from {job.state} reads {after.state}")
            self._log.append(line)
            return after

    def adopt(self, job_id: str) -> Job | None:
        """The job as this process adopted it; ``None`` where it is no longer in flight: a job
        read dead held nothing from then on, so none comes back."""
        with self.admission_gate():
            if (job := self.get(job_id)) is None or not self.in_flight(job):
                return None
            self._log.append(adopted := JobAdopted(job_id=job_id, producer_id=self._producer()))
            return moved(job, adopted)

    def admission_closed(self) -> AdmissionClosed | None:
        return admission_closed(self.jobs_dir)

    def holding_a_landing_to(self, key: str) -> list[Job]:
        """The jobs a landing to *key* waits on: none where it moves no shape (*key* is this code's), else every job
        holding spend, since a step rewrites what a live run writes. Read under the admission gate, so an ask that
        read the deploy lock free has filed its line before this answers."""
        if key == landing_key():
            return []
        with self.admission_gate():
            return self.list_holding_spend()

    def stops(self, job_id: str, ended: BaseException) -> CycleHop | None:
        """The cycle whose stop the raise *ended* declares, asked by the job's exit before its release
        (`opening.py::Opening`), off its lines alone: a started launch's cycle (`Job.hop`), for a raise that is no
        interrupt, which its runner declares, none surfacing between a run's START and the region that declares it
        (`runner/entry.py::run_job`). Before its START a job's ending is its ended line's alone (`release`): its cycle
        keeps the stop it had."""
        job = self.get(job_id)
        if job is None or job.released or not isinstance(job.holder, CampaignLaunch):
            return None
        return None if self._refused(job) or launch_interrupted(ended) else job.hop

    def _refused(self, job: Job) -> bool:
        return job.started_at is None or not self.in_flight(job)

    def release(self, job_id: str, ended: BaseException | None = None, *, undone: str | None = None) -> None:
        """Ends the job. A raise no cycle's stop declares (`stops`: before its START, an interrupt there a launch
        stopped on request, `_withdrawn`; past its producer) is filed on its ended line, so no reader finds it released
        unsaid (`run_state.py::derive_run_state`), beside what its exit could not do (*undone*). Its slot promotes the
        queue's head."""
        with self.admission_gate():
            self._end(job_id, ended, undone)
        self.promote()

    def _end(self, job_id: str, ended: BaseException | None, undone: str | None = None) -> None:
        """`release` under the gate it holds. A job a line cannot be read for ends as far as its lines fold."""
        job = self._box().jobs.get(job_id)
        if job is None or job.released:
            return
        said = None
        if ended is not None and self._refused(job):
            if launch_interrupted(ended):
                ended = _withdrawn("stopped on request before it started")
            said = Refusal.of(ended if isinstance(ended, PotterError) else ServerFaultError(str(ended)))
        elif isinstance(ended, PotterError):
            # The refusal that stamped its cycle's stop: the stop keeps its words, this line its code and details.
            said = Refusal.of(ended)
        self._log.append(JobEnded(job_id=job_id, at=utcnow_iso(), refusal=said, undone=undone))

    def undone(self, job_id: str) -> str | None:
        """What *job_id*'s exit could not do, as its ended line filed it."""
        return self._box().undone.get(job_id)

    def refusal(self, job_id: str) -> Refusal | None:
        """What *job_id* ended on unsaid by its run, as filed; one unswept, as the sweep files it."""
        box = self._box()
        if (filed := box.refusals.get(job_id)) is not None:
            return filed
        if (job := box.jobs.get(job_id)) is None or job.released or in_flight(self.jobs_dir, job, box):
            return None
        return Refusal.of(_died(job))

    def launched_by(self, job_ids: Sequence[str], *, principal_id: str) -> list[Job] | None:
        """Each of *job_ids* as *principal_id* launched it; ``None`` where any is unknown or another's launch. Read
        as filed: whether one is still in flight is `in_flight`'s."""
        jobs = [self.get(job_id) for job_id in job_ids]
        known = [job for job in jobs if job is not None and job.principal_id == principal_id]
        return None if not job_ids or len(known) != len(jobs) else known

    def get(self, job_id: str) -> Job | None:
        """``None``: no such job; one a box log line cannot be read for raises, as no fold of it is whole."""
        box = self._box()
        if box.faulted(job_id):
            why = "; ".join(fault.said() for fault in box.faults if fault.job_id == job_id)
            raise FileUnreadableError(FileKind.BOX_LOG, path=str(self._log.path), reason=why)
        return box.jobs.get(job_id)

    def known(self, job_id: str) -> Job:
        """*job_id* as its lines read now, under the gate its caller holds; one gone raises."""
        if (job := self.get(job_id)) is None:
            raise RuntimeError(f"job {job_id} is gone from the box log")
        return job

    def holds(self, job_id: str) -> bool:
        """Whether this process ends *job_id* (`opening.py::Opening`'s exit): neither queued for its own process (its
        QUEUED line) nor claimed or adopted by another producer since."""
        box = self._box()
        job = box.jobs.get(job_id)
        return job is not None and job_id not in box.asks and job.producer_id == self._producer()

    def list_all(self, *, user_id: str | None = None) -> list[Job]:
        """Every job the box log holds, released ones included, newest first."""
        box = self._box()
        out = [j for j in box.jobs.values() if user_id in (None, j.user_id) and not box.faulted(j.job_id)]
        return sorted(out, key=lambda j: j.created_at, reverse=True)

    def unloadable(self) -> list[str]:
        """Each box log line no fold takes: its job is left out of every listing and counted as a held slot."""
        return [fault.said() for fault in self._box().faults]

    def unswept(self) -> list[str]:
        return [f"{step}: {fault}" for step, faults in sorted(self._box().unswept.items()) for fault in faults]

    def record_pass(self, step: str, faults: Sequence[str]) -> None:
        """*step*'s last pass, whole, appended only where it changes what the box reads: a clean one clears
        what an earlier one left, and a pass like the last appends nothing."""
        if self._box().unswept.get(step, ()) != tuple(faults):
            self._log.append(StepPassed(step=step, faults=tuple(faults)))

    def list_running(self, *, user_id: str | None = None) -> list[Job]:
        """A plain read: a job whose producer is gone is left out, never released."""
        return self._live(self._box(), lambda j: j.holds_slot, user_id=user_id)

    def list_holding_spend(self, *, user_id: str | None = None) -> list[Job]:
        return self._live(self._box(), lambda j: j.holds_spend, user_id=user_id)

    def list_queued(self, *, user_id: str | None = None) -> list[Job]:
        return self._live(self._box(), lambda j: j.queued, user_id=user_id)

    def in_flight(self, job: Job) -> bool:
        """`holders.py::in_flight` over this box: what every live listing reads, and the quota."""
        return in_flight(self.jobs_dir, job, self._box())

    def _holds(self, job: Job, box: Box) -> bool:
        """What the sweep leaves standing: a job in flight, or one a line cannot be read for while the producer that
        line names holds (`Box.held_faults`)."""
        faulted = any(fault.job_id == job.job_id for fault in held_faults(self.jobs_dir, box))
        return faulted or in_flight(self.jobs_dir, job, box)

    def _live(self, box: Box, wanted: Callable[[Job], bool], *, user_id: str | None) -> list[Job]:
        """Oldest first: each unreleased job *wanted* whose producer holds, none a box log line cannot be read for."""
        live = [
            j
            for j in box.jobs.values()
            if not j.released
            and user_id in (None, j.user_id)
            and wanted(j)
            and not box.faulted(j.job_id)
            and in_flight(self.jobs_dir, j, box)
        ]
        return sorted(live, key=lambda j: (j.created_at, j.job_id))

    def list_launches(self, *, user_id: str | None = None) -> list[Job]:
        """Campaign launches in flight, queued included: what an account's concurrency limit holds."""
        return [j for j in (*self.list_running(user_id=user_id), *self.list_queued(user_id=user_id)) if j.person_launch]

    def list_launched_today(self, *, user_id: str | None = None) -> list[Job]:
        today = utcnow_iso()[:10]
        return [j for j in self.list_all(user_id=user_id) if _counted_on(j, today)]

    def draft_starts(self, *, user_id: str) -> dict[str, LaunchStage]:
        starts: dict[str, LaunchStage] = {}
        for job in self._live(self._box(), lambda j: not j.released, user_id=user_id):
            if not isinstance(job.holder, CampaignLaunch) or job.holder.draft_id is None:
                continue
            if job.stage in (RunPhase.QUEUED, RunPhase.STARTING):
                starts[job.holder.draft_id] = job.stage
        return starts

    def reap_orphans(self) -> None:
        """The sweep's (`reaper.py::sweep`): a death the lock observed, which no reader waits on.
        Its scan is off the gate, which takes each orphan alone, asked again."""
        waited_from = iso_z(datetime.now(UTC) - timedelta(seconds=settings.QUEUE_MAX_WAIT_S))
        box = self._box()
        for job in [j for j in box.jobs.values() if not j.released]:
            # A launch queued past the longest wait is withdrawn: nothing ran or was spent.
            if job.queued and job.created_at < waited_from and not box.faulted(job.job_id):
                self.cancel_queued(job.job_id)
                continue
            if self._holds(job, box):
                continue
            with self.admission_gate():
                # JobAsked again: an adoption since the scan moved it to a live producer.
                if not self._holds((now := self._box()).jobs.get(job.job_id) or job, now):
                    self._end(job.job_id, _died(job))
        # A slot a dead producer held, or a landing reopened, is the queue's head's.
        self.promote()
