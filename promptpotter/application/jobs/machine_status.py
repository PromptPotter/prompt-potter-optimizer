from __future__ import annotations

from enum import StrEnum

from pydantic import Field

from promptpotter.application.jobs.capacity import SlotBound
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import EmbeddedRun, InnerRun, Job, PaidCall, SlotHolder, SlotStage
from promptpotter.domain.phases import QUEUE_STARTS_ITSELF, RunPhase
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.io import stamp_of
from promptpotter.shared.identity import IdentityContext, acting_principal

_WHAT_DOC = "The job in words (`Job.what`): a run's `campaign/cycle`, a mint's dataset, or a pass's verb and target."


class MachineSlot(StrictModel):
    """One held slot, whoever holds it: a campaign run or a paid verb's scoring pass."""

    job_id: str
    what: str = Field(description=_WHAT_DOC)
    holder: SlotHolder = Field(description="WHAT holds the slot: a `campaign_launch` or a `scoring_pass`.")
    cycle: CycleHop | None = Field(description="The cycle the job holds; null for a fresh mint or a cycle-less pass.")
    user: str = Field(description="user_id of the account whose job holds the slot")
    mine: bool = Field(description="The CALLER's account holds it (a delegate's job is its owner's).")
    stage: SlotStage = Field(description="Where the holder is: still starting, or running.")
    started_at: str | None = Field(description="ISO time the holder started running; null while it is still starting")

    @classmethod
    def of(cls, job: Job, *, account: str) -> MachineSlot:
        holder, stage = job.holder, job.stage
        assert not isinstance(holder, EmbeddedRun | InnerRun | PaidCall), "holds no slot"
        assert stage is not RunPhase.QUEUED, "a queued job holds no slot"
        return cls(
            stage=stage,
            job_id=job.job_id,
            what=job.what,
            holder=holder,
            cycle=job.hop,
            user=job.user_id,
            mine=job.user_id == account,
            started_at=job.started_at,
        )


class MachineQueueEntry(StrictModel):
    """Always a launch: a scoring pass finding no slot is refused, never queued."""

    job_id: str
    what: str = Field(description=_WHAT_DOC)
    created_at: str
    position: int = Field(description="1-based place in the machine-wide drain order now, not a countdown.")


class MachineRefusal(StrictModel):
    job_id: str
    what: str = Field(description=_WHAT_DOC)
    released_at: str | None = Field(description="When the launch was refused; null where no release was stamped")
    reason: str = Field(description="The refusal, in the words the launch's own error carried")


class MachineNoticeKind(StrEnum):
    """What the machine's occupancy means for the caller's next launch: the `key` of its notice."""

    LANDING = "landing"
    QUEUED_NEXT = "queued_next"
    QUEUED = "queued"
    FULL_YOURS = "full_yours"
    FULL = "full"
    FULL_UNSEEN = "full_unseen"


_QUEUES = "a launch will queue"

# (title, detail, tone); `{name}` stands for the `machine_notice` fact of that name.
MACHINE_NOTICE_INFO: dict[MachineNoticeKind, tuple[str, str, Tone]] = {
    MachineNoticeKind.LANDING: ("Landing new code", "a launch is refused until the box restarts on {commit}", "warn"),
    MachineNoticeKind.QUEUED_NEXT: ("Queued — {what}, next in line", QUEUE_STARTS_ITSELF, "attention"),
    MachineNoticeKind.QUEUED: ("Queued — {what}, position {position}", QUEUE_STARTS_ITSELF, "attention"),
    MachineNoticeKind.FULL_YOURS: ("Machine full — your run {what} is running", _QUEUES, "warn"),
    MachineNoticeKind.FULL: ("Machine full — {what} is running", _QUEUES, "warn"),
    MachineNoticeKind.FULL_UNSEEN: ("Machine full — another run is running", _QUEUES, "warn"),
}
assert MACHINE_NOTICE_INFO.keys() == set(MachineNoticeKind)


def _said(kind: MachineNoticeKind, **fields: object) -> Said:
    title, detail, tone = MACHINE_NOTICE_INFO[kind]
    return Said(key=kind.value, tone=tone, label=title.format(**fields), detail=detail.format(**fields))


def machine_notice(
    *, landing: str | None, busy: bool, oldest: MachineSlot | None, queue: list[MachineQueueEntry]
) -> Said | None:
    """What the machine's occupancy means for the CALLER: a landing refusing every launch, their own
    launch waiting, or a full machine a launch would wait on."""
    if landing is not None:
        return _said(MachineNoticeKind.LANDING, commit=landing[:12])
    if queue:
        # Ordered and scoped to the caller: the first entry IS their place.
        first = queue[0]
        kind = MachineNoticeKind.QUEUED_NEXT if first.position == 1 else MachineNoticeKind.QUEUED
        return _said(kind, what=first.what, position=first.position)
    if not busy:
        return None
    # True of the caller's own slot too: their next launch queues behind it.
    if oldest is None:
        return _said(MachineNoticeKind.FULL_UNSEEN)
    kind = MachineNoticeKind.FULL_YOURS if oldest.mine else MachineNoticeKind.FULL
    return _said(kind, what=oldest.what)


class MachineStatusResponse(StrictModel):
    capacity: int = Field(description="Campaigns the machine admits now: `ceiling`, lowered while the throttle stalls.")
    ceiling: int = Field(description="The operator's `MACHINE_RUN_CAPACITY`, set in the server environment.")
    bound: SlotBound | None = Field(description="`throttle` while `capacity` is below `ceiling`; else null.")
    occupied: int = Field(description="Slots held machine-wide, whoever holds them; `running` may list fewer.")
    running: list[MachineSlot] = Field(
        description="The held slots this caller may see, oldest first: every slot under `MACHINE_STATUS_SCOPE=all` "
        "or to the host, else the caller's own."
    )
    queued: int = Field(description="Launches waiting for a slot, machine-wide; `queue` lists the caller's own.")
    busy: bool = Field(description="True iff `occupied` reaches `capacity`: a launch then queues.")
    queue: list[MachineQueueEntry] = Field(
        default_factory=list, description="The CALLER's own waiting launches, oldest first."
    )
    refused: list[MachineRefusal] = Field(
        default_factory=list, description="The CALLER's own launches refused today, newest first."
    )
    unloadable: list[str] = Field(
        default_factory=list, description="Each job file no count includes, with why it does not load."
    )
    unswept: list[str] = Field(
        default_factory=list, description="Each periodic step whose last pass left a fault, with what."
    )
    notice: Said | None = Field(
        description="A landing, `busy` or the caller's place in `queue`: a fact about the NEXT launch; else null."
    )


def machine_version(jobs: JobRegistry) -> tuple[object, ...]:
    """The same for every reader of the machine: the jobs dir's stamp (a job's move, the live index,
    an unswept step), the landing and the capacity, beside the producers its live jobs stand on,
    whose death no write marks."""
    return (
        stamp_of(jobs.jobs_dir),
        *(job.job_id for job in jobs.list_holding_spend()),
        jobs.landing(),
        jobs.capacity(len(jobs.list_running())),
    )


def machine_status(jobs: JobRegistry, *, identity: IdentityContext) -> MachineStatusResponse:
    """Occupancy is not relative to who asks; which slots are NAMED is. Blocking: threadpool it."""
    principal_id = acting_principal(identity).id
    account = str(identity.user_id)
    held = [MachineSlot.of(job, account=account) for job in jobs.list_running()]
    sees_all = settings.MACHINE_STATUS_SCOPE == "all" or identity.host
    running = [slot for slot in held if sees_all or slot.mine]
    capacity = jobs.capacity(len(held))
    # ONE ordering, the drain's own: numbering the caller's slice would read 1, 2, 3 to everyone.
    order = jobs.queue_order()
    busy = len(held) >= capacity
    queue = [
        MachineQueueEntry(job_id=job.job_id, what=job.what, created_at=job.created_at, position=index)
        for index, job in enumerate(order, 1)
        if job.principal_id == principal_id
    ]
    ceiling = settings.MACHINE_RUN_CAPACITY
    return MachineStatusResponse(
        capacity=capacity,
        ceiling=ceiling,
        bound=SlotBound.THROTTLE if capacity < ceiling else None,
        occupied=len(held),
        running=running,
        queued=len(order),
        busy=busy,
        queue=queue,
        unloadable=jobs.unloadable() if sees_all else [],
        unswept=jobs.unswept() if sees_all else [],
        # Named only where the caller may see the machine's oldest slot.
        notice=machine_notice(
            landing=jobs.landing(), busy=busy, oldest=held[0] if held and held[0] in running else None, queue=queue
        ),
        refused=[
            MachineRefusal(job_id=job.job_id, what=job.what, released_at=job.released_at, reason=refused.message)
            # `list_launched_today` answers newest first.
            for job in jobs.list_launched_today()
            if job.principal_id == principal_id and (refused := jobs.refusal(job.job_id))
        ],
    )
