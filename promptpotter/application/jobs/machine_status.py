from enum import StrEnum

from pydantic import Field

from promptpotter.application.jobs.interlock import ADMISSION_CLOSED_WORDS, AdmissionClosed
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.settings import settings
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.command_payloads import Act
from promptpotter.domain.cycle_paths import PROJECTS_DIR, CycleHop
from promptpotter.domain.job import Job, JobHolder, Slot, SlotStage
from promptpotter.domain.phases import QUEUE_STARTS_ITSELF, RunPhase
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.shared.identity import IdentityContext, acting_principal

_WHAT_DOC = (
    "The job in words (`Job.what`): a run's `campaign/cycle`, a mint's dataset, a fork's campaign, or a pass's verb "
    "and target."
)


class MachineJob(StrictModel):
    """One job in flight, whoever holds it, on the slot it runs on: a campaign run, a scoring pass, a paid call."""

    job_id: str
    what: str = Field(description=_WHAT_DOC)
    holder: JobHolder = Field(description="WHAT runs: a `campaign_launch`, a `scoring_pass` or a `paid_call`.")
    slot: Slot | None = Field(
        description="Whose slot it runs on: the `machine`'s, its `spawner`'s (an L4 inner run), its `host`'s (an "
        "embedded run); null for a paid call. Only `machine` counts in `occupied`."
    )
    cycle: CycleHop | None = Field(description="The cycle the job holds; null for a fresh mint or a cycle-less pass.")
    user: str = Field(description="user_id of the account whose job it is")
    mine: bool = Field(description="The CALLER's account holds it (a delegate's job is its owner's).")
    stage: SlotStage = Field(description="Where the holder is: still starting, or running.")
    started_at: str | None = Field(description="ISO time the holder started running; null while it is still starting")

    @property
    def said(self) -> Said:
        since = "still starting" if self.started_at is None else f"since {self.started_at}"
        return Said(key="running", tone="quiet", label="running:", value=self.what, sub=self.user, detail=since)

    @classmethod
    def of(cls, job: Job, *, account: str) -> MachineJob:
        holder, stage = job.holder, job.stage
        assert stage is not RunPhase.QUEUED, "a job in line is on no slot"
        return cls(
            stage=stage,
            job_id=job.job_id,
            what=job.what,
            holder=holder,
            slot=holder.slot,
            cycle=job.hop,
            user=job.user_id,
            mine=job.user_id == account,
            started_at=job.started_at,
        )


class MachineQueueEntry(StrictModel):
    """Always a launch: a scoring pass finding no slot waits in its own process, never queued."""

    job_id: str
    what: str = Field(description=_WHAT_DOC)
    cycle: CycleHop | None = Field(description="The cycle it will run; null where its lines name none.")
    mine: bool = Field(description="The CALLER asked it.")
    acts: list[Act] = Field(description="What the caller may do to it: its own launch withdrawn.")
    created_at: str
    position: int = Field(description="1-based place in the machine-wide drain order now, not a countdown.")
    after: str | None = Field(
        description="The campaign whose runs in flight end before it starts, as it brings no budget of its own; null "
        "where it waits for a slot alone."
    )

    @property
    def said(self) -> Said:
        since = f"since {self.created_at}"
        if self.after is not None:
            since += f", until the run on {self.after} ends: it brings no budget of its own"
        label = f"queued #{self.position}:"
        return Said(key="queued", tone="quiet", label=label, value=self.what, sub=self.job_id, detail=since)


def _refused(job: Job, refusal: Refusal) -> Said:
    """A launch the machine refused: the refusal in its own words, then what its exit could not do."""
    return Said(
        key="refused",
        tone="warn",
        label=f"refused {job.released_at or 'at an unknown time'}:",
        value=job.what,
        sub=job.job_id,
        detail="; ".join(filter(None, [refusal.message, job.undone])),
    )


class MachineNoticeKind(StrEnum):
    """What the machine's occupancy means for the caller's next launch: the `key` of its notice."""

    LANDING = "landing"
    QUEUED_NEXT = "queued_next"
    QUEUED = "queued"
    AT_LIMIT = "at_limit"
    FULL_YOURS = "full_yours"
    FULL = "full"
    FULL_UNSEEN = "full_unseen"


_QUEUES = "a launch will queue"

# (title, detail, tone); `{name}` stands for the `machine_notice` fact of that name; a closed admission's words are
# its answer's (`interlock.py::ADMISSION_CLOSED_WORDS`).
MACHINE_NOTICE_INFO: dict[MachineNoticeKind, tuple[str, str, Tone]] = {
    MachineNoticeKind.LANDING: ("{title}", "{words}", "warn"),
    MachineNoticeKind.QUEUED_NEXT: ("Queued — {what}, next in line", QUEUE_STARTS_ITSELF, "attention"),
    MachineNoticeKind.QUEUED: ("Queued — {what}, position {position}", QUEUE_STARTS_ITSELF, "attention"),
    MachineNoticeKind.AT_LIMIT: ("Your account runs as many campaigns as its limit allows", _QUEUES, "warn"),
    MachineNoticeKind.FULL_YOURS: ("Machine full — your run {what} is running", _QUEUES, "warn"),
    MachineNoticeKind.FULL: ("Machine full — {what} is running", _QUEUES, "warn"),
    MachineNoticeKind.FULL_UNSEEN: ("Machine full — another run is running", _QUEUES, "warn"),
}
assert MACHINE_NOTICE_INFO.keys() == set(MachineNoticeKind)


def _said(kind: MachineNoticeKind, **fields: object) -> Said:
    title, detail, tone = MACHINE_NOTICE_INFO[kind]
    return Said(key=kind.value, tone=tone, label=title.format(**fields), detail=detail.format(**fields))


def machine_notice(
    *,
    closed: AdmissionClosed | None,
    busy: bool,
    at_limit: bool,
    oldest: MachineJob | None,
    queue: list[MachineQueueEntry],
) -> Said | None:
    """What the machine's occupancy means for the CALLER: a closed admission refusing a launch, their own
    launch waiting, or a full machine or their account's run limit a launch would wait on."""
    if closed is not None:
        title, words = ADMISSION_CLOSED_WORDS[closed]
        return _said(MachineNoticeKind.LANDING, title=title, words=words)
    if (first := next((entry for entry in queue if entry.mine), None)) is not None:
        kind = MachineNoticeKind.QUEUED_NEXT if first.position == 1 else MachineNoticeKind.QUEUED
        return _said(kind, what=first.what, position=first.position)
    if not busy:
        return _said(MachineNoticeKind.AT_LIMIT) if at_limit else None
    # True of the caller's own slot too: their next launch queues behind it.
    if oldest is None:
        return _said(MachineNoticeKind.FULL_UNSEEN)
    kind = MachineNoticeKind.FULL_YOURS if oldest.mine else MachineNoticeKind.FULL
    return _said(kind, what=oldest.what)


class MachineStatusResponse(StrictModel):
    ceiling: int = Field(
        description="Campaigns the machine admits at once: the operator's `MACHINE_RUN_CAPACITY`, set in the server "
        "environment."
    )
    occupied: int = Field(description="Machine slots held machine-wide, whoever holds them; `running` may list fewer.")
    running: list[MachineJob] = Field(
        description="Its own jobs in flight, oldest first; all to the host or scope `all`."
    )
    queued: int = Field(description="Launches waiting for a slot, machine-wide; `queue` may list fewer, as `running`.")
    busy: bool = Field(
        description="True iff no machine slot is free past those the queue's heads take: a launch then queues."
    )
    queue: list[MachineQueueEntry] = Field(
        default_factory=list,
        description="Launches waiting, in drain order: the caller's; all to the host or scope `all`.",
    )
    refused: list[Said] = Field(description="Caller's refusals today, newest first: what, its job and why.")
    faults: list[Said] = Field(
        description="Each periodic step whose last pass left a fault (`unswept`), then each box log line no fold takes "
        "(`unloadable`: an `occupied` slot while it lives)."
    )
    notice: Said | None = Field(description="The NEXT launch's fact: a landing, `busy` or the caller's queue place.")

    @property
    def lines(self) -> list[Said]:
        """The whole read, a line each: the slots, what the next launch meets, then every job and fault named."""
        slots = Said(
            key="slots",
            tone="quiet",
            label=f"running {self.occupied} of {self.ceiling}, {self.queued} queued",
            sub="a slot is free" if self.notice is None else None,
        )
        jobs = [*(job.said for job in self.running), *(entry.said for entry in self.queue)]
        return [slots, *([] if self.notice is None else [self.notice]), *jobs, *self.refused, *self.faults]


def machine_status(jobs: JobRegistry, *, identity: IdentityContext) -> MachineStatusResponse:
    """Occupancy is not relative to who asks; which slots are NAMED is. Blocking: threadpool it."""
    principal_id = acting_principal(identity).id
    account, withdraw = str(identity.user_id), CommandKind.CANCEL_QUEUED
    # One being planned is starting, though it holds no slot yet: the line is what no process was started for.
    in_flight_jobs = [job for job in jobs.list_in_flight() if not job.in_line]
    in_flight = [MachineJob.of(job, account=account) for job in in_flight_jobs]
    sees_all = settings.MACHINE_STATUS_SCOPE == "all" or identity.host
    running = [one for one in in_flight if sees_all or one.mine]
    oldest = next((one for one in in_flight if one.slot == "machine"), None)
    occupied = jobs.occupied()
    # ONE ordering, the drain's own: numbering the caller's slice would read 1, 2, 3 to everyone.
    order = [job for job in jobs.queue_order() if job.in_line]
    busy = jobs.machine_full()
    promised = sum(job.person_launch and job.user_id == account for job in jobs.placed())
    workspace = tenant_workspace(jobs.jobs_dir.parent / PROJECTS_DIR, str(identity.tenant_id))
    queue = [
        MachineQueueEntry(
            job_id=job.job_id,
            what=job.what,
            cycle=job.hop,
            mine=mine,
            acts=[Act(kind=withdraw, sends={"job_id": job.job_id}, label="Cancel", doing="Cancelling…")]
            if mine and withdraw in filable(identity)
            else [],
            created_at=job.created_at,
            position=index,
            after=job.hop.campaign_id if job.hop and any(one.job_id in job.after for one in in_flight_jobs) else None,
        )
        for index, job in enumerate(order, 1)
        if (mine := job.principal_id == principal_id) or sees_all
    ]
    return MachineStatusResponse(
        ceiling=settings.MACHINE_RUN_CAPACITY,
        occupied=occupied,
        running=running,
        queued=len(order),
        busy=busy,
        queue=queue,
        faults=[
            Said(key=key, tone="warn", label=key, value=fault)
            for key, held in (("unswept", jobs.unswept), ("unloadable", jobs.unloadable))
            for fault in (held() if sees_all else [])
        ],
        # Named only where the caller may see the machine's oldest slot.
        notice=machine_notice(
            closed=jobs.admission_closed(),
            busy=busy,
            at_limit=jobs.account_full(account, workspace, promised),
            oldest=oldest if oldest in running else None,
            queue=queue,
        ),
        refused=[
            _refused(job, refused)
            # `list_launched_today` answers newest first.
            for job in jobs.list_launched_today()
            if job.principal_id == principal_id and (refused := jobs.refusal(job))
        ],
    )
