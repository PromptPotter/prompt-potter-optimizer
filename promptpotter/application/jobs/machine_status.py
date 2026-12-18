from enum import StrEnum

from pydantic import Field

from promptpotter.application.jobs.capacity import SlotBound
from promptpotter.application.jobs.interlock import ADMISSION_CLOSED_WORDS, AdmissionClosed
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import PROJECTS_DIR, CycleHop
from promptpotter.domain.job import Job, JobHolder, Slot, SlotStage
from promptpotter.domain.phases import QUEUE_STARTS_ITSELF, RunPhase
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.io import stamp_of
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

    @classmethod
    def of(cls, job: Job, *, account: str) -> MachineJob:
        holder, stage = job.holder, job.stage
        assert stage is not RunPhase.QUEUED, "a queued job is in flight on no slot"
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
    """Always a launch: a scoring pass finding no slot is refused, never queued."""

    job_id: str
    what: str = Field(description=_WHAT_DOC)
    mine: bool = Field(description="The CALLER asked it, so the caller may withdraw it (`cancel-queued`).")
    created_at: str
    position: int = Field(description="1-based place in the machine-wide drain order now, not a countdown.")


class MachineRefusal(StrictModel):
    job_id: str
    what: str = Field(description=_WHAT_DOC)
    released_at: str | None = Field(description="When the launch was refused; null where no release was stamped")
    reason: str = Field(
        description="The refusal, in the words the launch's own error carried, then what its exit could not do"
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
    capacity: int = Field(description="Campaigns the machine admits now: `ceiling`, lowered while the throttle stalls.")
    ceiling: int = Field(description="The operator's `MACHINE_RUN_CAPACITY`, set in the server environment.")
    bound: SlotBound | None = Field(description="`throttle` while `capacity` is below `ceiling`; else null.")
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
    refused: list[MachineRefusal] = Field(default_factory=list, description="Caller's refusals today, newest first.")
    unloadable: list[str] = Field(
        default_factory=list, description="Each box log line no fold takes and why: an `occupied` slot while it lives."
    )
    unswept: list[str] = Field(default_factory=list, description="Each periodic step whose last pass left a fault.")
    notice: Said | None = Field(description="The NEXT launch's fact: a landing, `busy` or the caller's queue place.")


def machine_version(jobs: JobRegistry) -> tuple[object, ...]:
    """The same for every reader of the machine: the jobs dir's stamp (a box log line), why admission is closed and
    the capacity,
    beside the producers its live jobs stand on, whose death no write marks."""
    return (
        stamp_of(jobs.jobs_dir),
        *(job.job_id for job in jobs.list_holding_spend()),
        jobs.admission_closed(),
        jobs.capacity(jobs.occupied()),
    )


def machine_status(jobs: JobRegistry, *, identity: IdentityContext) -> MachineStatusResponse:
    """Occupancy is not relative to who asks; which slots are NAMED is. Blocking: threadpool it."""
    principal_id = acting_principal(identity).id
    account = str(identity.user_id)
    in_flight = [MachineJob.of(job, account=account) for job in jobs.list_holding_spend()]
    sees_all = settings.MACHINE_STATUS_SCOPE == "all" or identity.host
    running = [one for one in in_flight if sees_all or one.mine]
    oldest = next((one for one in in_flight if one.slot == "machine"), None)
    occupied = jobs.occupied()
    capacity = jobs.capacity(occupied)
    # ONE ordering, the drain's own: numbering the caller's slice would read 1, 2, 3 to everyone.
    order = jobs.queue_order()
    busy = jobs.machine_full()
    workspace = tenant_workspace(jobs.jobs_dir.parent / PROJECTS_DIR, str(identity.tenant_id))
    queue = [
        MachineQueueEntry(job_id=job.job_id, what=job.what, mine=mine, created_at=job.created_at, position=index)
        for index, job in enumerate(order, 1)
        if (mine := job.principal_id == principal_id) or sees_all
    ]
    ceiling = settings.MACHINE_RUN_CAPACITY
    return MachineStatusResponse(
        capacity=capacity,
        ceiling=ceiling,
        bound=SlotBound.THROTTLE if capacity < ceiling else None,
        occupied=occupied,
        running=running,
        queued=len(order),
        busy=busy,
        queue=queue,
        unloadable=jobs.unloadable() if sees_all else [],
        unswept=jobs.unswept() if sees_all else [],
        # Named only where the caller may see the machine's oldest slot.
        notice=machine_notice(
            closed=jobs.admission_closed(),
            busy=busy,
            at_limit=jobs.account_full(account, workspace),
            oldest=oldest if oldest in running else None,
            queue=queue,
        ),
        refused=[
            MachineRefusal(
                job_id=job.job_id,
                what=job.what,
                released_at=job.released_at,
                reason="; ".join(filter(None, [refused.message, job.undone])),
            )
            # `list_launched_today` answers newest first.
            for job in jobs.list_launched_today()
            if job.principal_id == principal_id and (refused := jobs.refusal(job))
        ],
    )
