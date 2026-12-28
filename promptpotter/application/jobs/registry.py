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
from promptpotter.application.jobs.capacity import run_limit
from promptpotter.application.jobs.interlock import (
    ADMISSION_CLOSED_WORDS,
    AdmissionClosed,
    AdmissionGate,
    admission_closed,
)
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.job import CampaignLaunch, Job, JobHolder, LaunchCommand, LaunchState, under_home
from promptpotter.domain.phases import LaunchStage, RunPhase
from promptpotter.domain.records.box import (
    LAUNCH_MOVES,
    Box,
    JobAdopted,
    JobAsked,
    JobEnded,
    JobOffered,
    JobQueued,
    LaunchMove,
    StepPassed,
    asked_job,
    moved,
)
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.spend import HeldBudget
from promptpotter.infrastructure.holders import BoxLog, died, held_faults, in_flight, producer_alive, unsaid_ending
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.producer_lock import this_producer
from promptpotter.infrastructure.store.io import Listening
from promptpotter.infrastructure.store.user_store import UserStore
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
        return cls(jobs_dir, capacity=settings.MACHINE_RUN_CAPACITY)

    def __init__(self, jobs_dir: Path, *, capacity: int) -> None:
        self.jobs_dir = jobs_dir
        # Made by its first write (a line, a lock), never here: a landing's plan reads it and writes nothing.
        self._log = BoxLog(jobs_dir)
        # Every thread's and process's, reentrant: under `admission_gate`, `release` retakes it.
        self._gate = AdmissionGate.over(jobs_dir)
        self._capacity = capacity

    def _box(self) -> Box:
        return self._log.box()

    def _producer(self) -> str:
        # Not at construction: the token takes a process-lifetime lock, and a reader is no producer.
        return this_producer(self.jobs_dir)

    def refuse_closed(self, holder: JobHolder) -> None:
        """A deploy holds only a job that starts its own process from the tree; a live run's own ask is admitted."""
        closed = self.admission_closed()
        if closed is AdmissionClosed.OTHER_KEY or (closed is AdmissionClosed.DEPLOY and holder.slot == "machine"):
            _title, words = ADMISSION_CLOSED_WORDS[closed]
            raise UnavailableError(f"{words.capitalize()}. Nothing was started.", code="landing")

    def asking(
        self,
        *,
        user_id: str,
        principal_id: str,
        workspace: WorkspaceDir,
        hop: CycleHop | None,
        holder: JobHolder,
        command: LaunchCommand | None = None,
        no_wait: bool = True,
    ) -> JobAsked:
        """A job's first line as it waits, unfiled: what its place is asked on (`placed`) and `ask` files."""
        return JobAsked(
            job_id=secrets.token_hex(8),
            user_id=user_id,
            principal_id=principal_id,
            workspace=under_home(workspace),
            hop=hop,
            holder=holder,
            command=command,
            created_at=utcnow_iso(),
            producer_id=self._producer(),
            no_wait=no_wait,
            granted=None,
        )

    def ask(self, line: JobAsked, granted: HeldBudget | None) -> Job:
        """*line* filed, past the money of the place it is *granted*, or while it waits a claim alone: that is filed
        first, so a line lost between leaves holds of no job."""
        with self.admission_gate():
            self._log.append(asked := JobAsked(**{**dict(line), "granted": granted}))
        return asked_job(asked)

    @contextmanager
    def admission_gate(self, *, launching: bool = False) -> Iterator[None]:
        """Every ceiling read belongs inside: outside, two admissions read one free slot and take it."""
        with self._gate.held(launching=launching):
            yield

    def occupied(self) -> int:
        """Slots held machine-wide: every live slot, and each job a box log line cannot be read for while that line's
        producer holds."""
        box = self._box()
        unreadable = {fault.slot for fault in held_faults(self.jobs_dir, box)}
        return len(self._live(box, lambda j: j.holds_slot, user_id=None)) + len(unreadable)

    def placed(self, asking: Sequence[Job] = ()) -> list[Job]:
        """THE rule of a place, every door's: which jobs one is free for now. Those that wait come first, least-served
        first, then *asking*, asked together. On the machine's slot each takes a free one and a launch stays under its
        account's run limit, every place given before it counted; a closed admission gives none. Any other slot is its
        spawner's or its host's to give."""
        with self.admission_gate():
            free = 0 if self.admission_closed() is not None else max(0, self._capacity - self.occupied())
            placed: list[Job] = []
            promised: Counter[str] = Counter()
            for job in (*self.queue_order(), *asking):
                if job.holder.slot == "machine":
                    given = promised[job.user_id]
                    if not free or (job.person_launch and self.account_full(job.user_id, self._workspace(job), given)):
                        continue
                    free -= 1
                    promised[job.user_id] += job.person_launch
                placed.append(job)
            return placed

    def machine_full(self) -> bool:
        """Whether a launch asked now waits for a machine slot: none is free past those the jobs that wait take."""
        with self.admission_gate():
            return self.occupied() + len(self.placed()) >= self._capacity

    def account_full(self, user_id: str, workspace: WorkspaceDir, promised: int = 0) -> bool:
        """Whether *user_id*'s launches running, and *promised* more, reach its run limit (`capacity.py::run_limit`):
        its next launch then waits in line until one of them ends."""
        running = sum(j.person_launch for j in self.list_running(user_id=user_id))
        return running + promised >= run_limit(user_id, UserStore(workspace).load())

    def queue_order(self) -> list[Job]:
        """The jobs that hold no place yet, least-served first, then as asked: plain FIFO lets one account's burst push
        everyone else behind it."""
        held = Counter(j.user_id for j in self.list_running())
        waiting = self._live(self._box(), lambda j: j.placeless, user_id=None)
        return sorted(waiting, key=lambda j: held[j.user_id])

    def promote(self) -> None:
        """What frees a slot (a release, the sweep, a deploy's end) or asks a launch that waits promotes, never a waiter's
        clock: each `_due` leaves the line in this process's name (`JobOffered`) and is started in its own process, which
        takes it (`adopt`); until then it waits on disk, so a promoter gone first loses none: the sweep puts it back. A
        start refused stops the rest, as this machine refuses it again."""
        for job_id in self._due():
            with self.admission_gate():
                if not self.known(job_id).in_line:
                    continue
                self._log.append(JobOffered(job_id=job_id, producer_id=self._producer()))
            if not self.start(job_id):
                return

    def start(self, job_id: str) -> bool:
        """THE start of a job's own process (`worker.py`), the queue's head a freed slot promotes and a job that took
        its slot at its ask alike, off the gate, this process waiting at its exit for the answer (`untaken`). Its words
        until it lands are its own: one dying before it takes its job is refused with its last words, and from its LAND
        its log is its cycle's (`worker.py::work`). ``False`` where no process started, the job ended with why."""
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

        def answered(code: int | None) -> None:
            with said:
                if code is not None:
                    failed = ConflictError(f"refused before its admission{_last_words(said)}") if code else None
                    self.untaken(job_id, failed)

        spawning.on_answer(child, job_id, answered)
        return True

    def untaken(self, job_id: str, refused: BaseException | None) -> None:
        """Where *job_id*'s process left it untaken: clean (*refused* ``None``), by this process's offer or by the process
        itself, its place gone, the job waits on and is promoted again, as a slot freed meanwhile skipped it; failing, the
        job ended with *refused*. One another process took is that one's to end."""
        with self.admission_gate():
            job = self.known(job_id)
            if refused is not None and (job.on_disk or self.holds(job_id)):
                self._end(job_id, refused)
            elif refused is None and job.state is LaunchState.PLANNING and job.producer_id == self._producer():
                self._log.append(JobQueued(job_id=job_id))
            else:
                return
        self.promote()

    async def until[T](self, take: Callable[[Box], T | None]) -> T:
        """What *take* first answers of the box, read now and again at each line appended: how a job waits on
        another's line (a start's root on the root before it, a terminal on its roots' ends), never on a clock. Its
        waiter stands inside `reaper.py::deaths_swept`, so a dead producer's END is filed at its death."""
        return await Listening().until(lambda: take(self._box()), self._log.path)

    def _due(self) -> list[str]:
        """Whom of the line to start: each a place is free for, and one that does not wait, which its claim refuses."""
        with self.admission_gate():
            if self.admission_closed() is not None:
                return []
            placed = self.placed()
            return [job.job_id for job in self.queue_order() if job.in_line and (job.no_wait or job in placed)]

    def _workspace(self, job: Job) -> WorkspaceDir:
        return job.runs_under(self.jobs_dir.parent)

    def cancel_queued(self, job_id: str, why: ConflictError | None = None) -> Job | None:
        """The job withdrawn; ``None`` where it waits no longer. Whose act it is, the caller asks."""
        with self.admission_gate():
            job = self.get(job_id)
            if job is None or not job.placeless:
                return None
            self._end(job_id, why or _withdrawn("withdrawn from the queue"))
            return job

    def withdraw(self, job_id: str) -> bool:
        """The one stop of a launch no cycle's pause reaches: queued, or holding no cycle yet, it is ENDED here, so its
        process admits, mints and starts nothing past this line (`LAUNCH_MOVES`). ``False`` where it holds a cycle or
        has ended."""
        with self.admission_gate():
            if self.cancel_queued(job_id) is None:
                if (job := self.get(job_id)) is None or job.released or job.hop is not None:
                    return False
                self._end(job_id, _withdrawn("stopped on request before it held a cycle"))
        self.promote()
        return True

    def refuse_withdrawn(self, job_id: str) -> None:
        """Raises the END a stop on request filed on *job_id*, asked by the process that acts it: a `withdraw` comes
        from outside it."""
        if (refusal := self.known(job_id).refusal) is not None and refusal.code == "command_cancelled":
            raise RefusalError(refusal)

    def move(self, line: LaunchMove) -> None:
        """THE one writer of a launch's phase short of its END (`release`), every door's: *line* from a state its
        `LAUNCH_MOVES` row names; any other raises, the caller's bug."""
        # Read and appended under the gate: a move read outside it lands on a job another move changed.
        with self.admission_gate():
            if (job := self.known(line.job_id)).state not in LAUNCH_MOVES[type(line)]:
                raise RuntimeError(f"job {job.job_id} is {job.state}: no {line.event} line from there")
            self._log.append(line)

    def adopt(self, job_id: str) -> Job | None:
        """The job as this process took it, still waiting or holding its place; ``None`` where it is not this process's to
        take: another took it, or it read dead, holding nothing from then on. One that waits takes its place and its
        money on its plan (`admission.py::claim_place`)."""
        with self.admission_gate():
            if (job := self.get(job_id)) is None or not self.in_flight(job) or job.taken:
                return None
            self._log.append(adopted := JobAdopted(job_id=job_id, producer_id=self._producer()))
            return moved(job, adopted)

    def adopt_here(self, job_id: str) -> None:
        """A job its own asker runs, taken where it holds its place or is due one (`_due`); else it waits in line for a
        process of its own, as any other door's (`holds`)."""
        with self.admission_gate():
            if self.known(job_id).admitted or job_id in self._due():
                self.adopt(job_id)

    def admission_closed(self) -> AdmissionClosed | None:
        return admission_closed(self.jobs_dir)

    def holding_a_landing_to(self, key: str) -> list[Job]:
        """The jobs a landing to *key* waits on: none where it moves no shape (*key* is this code's), else every job
        holding spend or planning to, since its process goes on writing this code's shapes. Read under the admission
        gate, so an ask that read the deploy lock free has filed its line before this answers."""
        if key == landing_key():
            return []
        with self.admission_gate():
            return self._live(self._box(), lambda j: j.taken or j.holds_spend, user_id=None)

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
        """Ends the job. A raise past its START while it holds (an interrupt a launch stopped on request,
        `_withdrawn`, is none) is a refusal filed whole on its ended line beside its cycle's stop (`stops`); one before
        its START or past its producer is that line's alone, so no reader finds it released unsaid
        (`run_state.py::derive_run_state`), beside what its exit could not do (*undone*). Its slot promotes."""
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

    def refusal(self, job: Job) -> Refusal | None:
        """`holders.py::unsaid_ending` on this box."""
        return unsaid_ending(self.jobs_dir, job)

    def launched_by(self, command_id: str, *, principal_id: str) -> list[Job]:
        """Each job *principal_id*'s command asked, in the order asked, as filed: whether one is still in flight is
        `in_flight`'s."""
        return [
            self.known(job.job_id)
            for job in self._box().jobs.values()
            if job.command is not None and job.command.command_id == command_id and job.principal_id == principal_id
        ]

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
        """Whether this process ends *job_id* (`opening.py::Opening`'s exit): none where it waits for a process of its own,
        or another adopted it since."""
        job = self._box().jobs.get(job_id)
        return job is not None and not job.on_disk and job.producer_id == self._producer()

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

    def list_in_flight(self, *, user_id: str | None = None) -> list[Job]:
        return self._live(self._box(), lambda _: True, user_id=user_id)

    def in_flight(self, job: Job) -> bool:
        """`holders.py::in_flight` on this box: what every live listing reads, and the quota."""
        return in_flight(self.jobs_dir, job)

    def _holds(self, job: Job, box: Box) -> bool:
        """What the sweep leaves standing: a job in line or whose producer holds, or one a line cannot be read for while
        the producer that line names does (`Box.held_faults`)."""
        faulted = any(fault.job_id == job.job_id for fault in held_faults(self.jobs_dir, box))
        return faulted or job.in_line or producer_alive(self.jobs_dir, job.producer_id)

    def _live(self, box: Box, wanted: Callable[[Job], bool], *, user_id: str | None) -> list[Job]:
        """As asked: each unreleased job *wanted* whose producer holds, none a box log line cannot be read for."""
        return [
            j
            for j in box.jobs.values()
            if not j.released
            and user_id in (None, j.user_id)
            and wanted(j)
            and not box.faulted(j.job_id)
            and in_flight(self.jobs_dir, j)
        ]

    def list_launched_today(self, *, user_id: str | None = None) -> list[Job]:
        today = utcnow_iso()[:10]
        return [j for j in self.list_all(user_id=user_id) if _counted_on(j, today)]

    def draft_starts(self, *, user_id: str) -> dict[str, LaunchStage]:
        return {
            job.holder.draft_id: job.stage
            for job in self.list_in_flight(user_id=user_id)
            if isinstance(job.holder, CampaignLaunch)
            and job.holder.draft_id is not None
            and job.stage is not RunPhase.RUNNING
        }

    def reap_orphans(self) -> None:
        """The sweep's (`reaper.py::sweep`): a death the lock observed, swept as it falls where a waiter stands
        (`reaper.py::deaths_swept`). Its scan is off the gate, which takes each orphan alone, asked again."""
        waited_from = iso_z(datetime.now(UTC) - timedelta(seconds=settings.QUEUE_MAX_WAIT_S))
        box = self._box()
        for job in [j for j in box.jobs.values() if not j.released]:
            # A launch queued past the longest wait ends there, by nobody's act: nothing ran or was spent.
            if job.in_line and job.created_at < waited_from and not box.faulted(job.job_id):
                waited = f"no slot freed for it in {settings.QUEUE_MAX_WAIT_S / 3600:g} h, so it left the queue"
                self.cancel_queued(job.job_id, ConflictError(waited, code="queue_expired"))
                continue
            if self._holds(job, box):
                continue
            with self.admission_gate():
                # Asked again: an adoption since the scan moved it to a live producer.
                now = self._box()
                if self._holds(job := now.jobs.get(job.job_id, job), now):
                    continue
                if job.on_disk:
                    # Its promoter died before its process took it.
                    self._log.append(JobQueued(job_id=job.job_id))
                else:
                    self._end(job.job_id, died(job))
        # A slot a dead producer held, or a landing reopened, is the queue's head's.
        self.promote()
