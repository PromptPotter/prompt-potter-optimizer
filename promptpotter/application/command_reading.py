"""One command as every door reads it, by its id, off the account's log: where it stands in the words of an MCP task's
status, and for a launch each job it launched (its cycle's stop since the launch, worded by `STOP_REASON_INFO`, or how
its job left before any run). The host's task, the `command` read and the `cancel` of a launch read it here."""

from collections.abc import Iterator
from functools import partial
from typing import Literal, NamedTuple

from promptpotter.application.jobs.launcher.admission import PassStoppedError, resume_ask, waits_after
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.command_effects import LaunchedJob
from promptpotter.domain.command_events import CommandAckRecord, CommandRecord, CommandStatus, subject_of
from promptpotter.domain.command_kinds import CommandKind, NextAct, acts_filed, filable
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import HANDS, MOVED_LIMITS, Hand
from promptpotter.domain.job import Job, ScoringPass
from promptpotter.domain.phases import (
    RUN_PHASE_INFO,
    STOP_REASON_INFO,
    PauseCause,
    RunPhase,
    RunState,
    StopCategory,
    StopOutcome,
    StopReading,
    StopReason,
)
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.said import Said
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.campaign_store import CampaignWalk, UnreadRoot
from promptpotter.infrastructure.store.command_log import FILER_DIED, VoidCause
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, NotFoundError, PotterError

type TaskStatus = Literal["working", "input_required", "completed", "failed", "cancelled"]

# Past its run's end a task's status is how the run ended, and a pause the operator asked for is a
# cancel; a run held at a gate waits on its requester.
_ENDED: dict[StopOutcome, TaskStatus] = {
    StopOutcome.SUCCESS: "completed",
    StopOutcome.HALTED: "failed",
    StopOutcome.FAILED: "failed",
    StopOutcome.PAUSED: "failed",
}
# One job held or working holds the task open; past that, the worst ending speaks for it.
_PRECEDENCE: tuple[TaskStatus, ...] = ("input_required", "working", "failed", "cancelled", "completed")
TERMINAL = frozenset[TaskStatus]({"completed", "failed", "cancelled"})
# What a held task asks, the hold's own acts: one source with the run control's.
_HOLDING = RUN_PHASE_INFO[RunPhase.GATE].refusal
assert _HOLDING is not None, "a gate's hold names the act that answers it"
_HOLDING_ACTS = _HOLDING.next_acts


def _ended(what: str, ending: StopReason, stop: StopReading) -> tuple[TaskStatus, str, tuple[NextAct, ...]]:
    """*stop* in the words every door says it (`StopReading.said`), its raiser's own included."""
    info = STOP_REASON_INFO[ending]
    if stop.cause is PauseCause.STEP:
        return "completed", f"{what}: stepped its rounds. {info.next_step}", info.next_acts
    status = _ENDED[info.outcome]
    if info.outcome is StopOutcome.PAUSED and info.category is StopCategory.OPERATOR:
        status = "cancelled"
    return status, f"{what}: {stop.said}. {info.next_step}", info.next_acts


def hands_read(stores: Stores, *hops: CycleHop, named: bool = True) -> Iterator[list[tuple[Hand, Said]]]:
    """What people did by hand to each run of *hops*, one campaign's, oldest first: its chain's own acts, and each limit
    moved on the campaign, who and by which door off the press's filing. A name stays inside the account: a file handed
    out asks for none, and an exhibit's reader is told none."""
    campaigns = stores.campaigns
    limits, named = campaigns.read(hops[0], MOVED_LIMITS) if hops else [], named and campaigns.reaches is None
    for hop in hops:
        hands, read = [*campaigns.state(hop, HANDS), *limits], list[tuple[Hand, Said]]()
        book = stores.commands.book() if hands else None
        for hand in sorted(hands, key=lambda one: one.act.timestamp):
            filed = None if book is None or hand.act.command_id is None else book.filing(hand.act.command_id)
            who = filed.issued_by.display if filed is not None and named else "a person"
            through = None if filed is None else f"through {filed.through}"
            read.append((hand, Said(key=f"by_hand:{len(read)}", tone="quiet", label=f"{who} {hand.said}", sub=through)))
        yield read


def by_hand(stores: Stores, *hops: CycleHop, named: bool = True) -> Iterator[list[Said]]:
    """`hands_read` as every door lists it, the round the run is hands-on from first."""
    for read in hands_read(stores, *hops, named=named):
        marked = [hand.since for hand, _ in read if hand.marks]
        since = [Said(key="hands_on", tone="attention", label=f"Hands-on from round {min(marked)}")] if marked else []
        yield [*since, *(said for _, said in read)]


class ArmsHold(FrozenModel):
    """A launched job's cycle holding at its arms gate, the hold `submit-arms` answers: named by
    its declaration's stamp, since each round holds afresh, with the drafts it offers to keep."""

    hop: CycleHop
    held_at: str
    drafts: tuple[Said, ...]


class LaunchStanding(FrozenModel):
    """One launched job as its lines stand: whether its run STARTed, and the refusal its END line filed, whole
    (`JobEnded.refusal`), where it was one: a stop of its cycle files its words only."""

    job_id: str
    started: bool
    # The cycle it STARTed on, null until it did: a root one, since an inner run refuses every launch.
    address: str | None
    refusal: Refusal | None


def _refused(what: str, refusal: Refusal, *, stopped: bool, left: str = "") -> tuple[TaskStatus, str]:
    """A refusal's task status and its words, its code first; one that stopped its subject on request is a cancel,
    said bare."""
    if stopped:
        return "cancelled", f"{what}: {refusal.message}{left}"
    return "failed", f"{what}: {refusal.code}: {refusal.message}{left}"


class _JobRead(NamedTuple):
    status: TaskStatus
    said: str
    acts: tuple[NextAct, ...] = ()
    hold: ArmsHold | None = None
    refusal: Refusal | None = None


def _on_cycle(stores: Stores, jobs: JobRegistry, job: Job) -> _JobRead:
    """One job's task status, its words and the acts past them, with its cycle's hold while its run waits on an answer.
    No longer in flight, it reads as its cycle's stop since its launch, the refusal its END line filed, else as the
    ending its release filed (`Job.refusal`, what ended it unsaid by its run, its producer's death included), else as
    returned; what its exit could not do (`Job.undone`) is said beside each, and alone fails it."""
    state = None if (hop := job.hop) is None else stores.campaigns.run_state(hop)
    if jobs.in_flight(job):
        if hop is None or state is None or state.run_phase is not RunPhase.GATE:
            return _JobRead("working", f"{job.what}: {job.stage}")
        held = f"{job.what}: holding at a gate for its answer"
        return _JobRead(
            "input_required", held, _HOLDING_ACTS, ArmsHold(hop=hop, held_at=state.held_at, drafts=state.drafts)
        )
    stop = None if state is None else state.stop
    undone = job.undone
    left = "" if undone is None else f" ({undone})"
    if stop is not None and stop.stop_reason is not None and stop.at >= job.created_at:
        status, said, acts = _ended(job.what, stop.stop_reason, stop)
        # The refusal its run closed its cycle on, as its END line filed it: the stop's words keep no code.
        return _JobRead(status, said + left, acts, refusal=jobs.refusal(job))
    if (refusal := jobs.refusal(job)) is not None:
        read = _refused(job.what, refusal, stopped=job.withdrawn, left=left)
        return _JobRead(*read, refusal.next_acts, refusal=refusal)
    if undone is not None:
        return _JobRead("failed", f"{job.what}: {undone}")
    return _JobRead("completed", f"{job.what}: returned")


class CommandReading(FrozenModel):
    """A command read afresh off the account's log: where it stands, in the words of its task
    status, at the address the dispatcher resolved and filed it on; a launch's jobs, each at the
    cycle it holds now (``None`` for a command launching none)."""

    command_id: str
    kind: str
    subject: str
    # The API token that filed it; ``None`` for a session or the terminal.
    token_id: str | None
    status: TaskStatus
    said: str
    # The acts past what it says, as the stop or refusal it ended on names them.
    next_acts: tuple[NextAct, ...]
    created_at: str
    last_updated_at: str
    launches: list[LaunchedJob] | None
    # Each launched cycle holding for its answer, in launch order.
    holds: list[ArmsHold]
    # Each launched job as its lines stand, in launch order; empty for a command launching none.
    standings: list[LaunchStanding]


class OwnedCommand(FrozenModel):
    """A command on the account's log: its filing and the status event that last moved it."""

    filed: CommandRecord
    end: CommandAckRecord | None
    # `CommandBook.status`: a filing with no end reads ``cancelled`` once its filer is gone, and a wait files that end
    # (`dispatcher.py::filer_outlived`).
    status: CommandStatus
    # Why it reads `voided` before an ack says so (`CommandBook.void_cause`); null otherwise.
    void_cause: VoidCause | None


def owned_command(stores: Stores, command_id: str) -> OwnedCommand:
    """*command_id* as the account's log holds it, whoever in the account filed it: a read is gated
    by tenancy; another account's log holds none of it."""
    book = stores.commands.book()
    filed, status = book.filing(command_id), book.status(command_id)
    if filed is None or status is None:
        raise NotFoundError(f"no command {command_id!r}")
    return OwnedCommand(filed=filed, end=book.end(command_id), status=status, void_cause=book.void_cause(command_id))


def ended_refusal(stores: Stores, jobs: JobRegistry, command_id: str) -> PotterError | None:
    """What a door answering for a command raises once it ended: the refusal its end kept, or why it was dropped."""
    owned = owned_command(stores, command_id)
    match owned.end:
        case CommandAckRecord(refusal=Refusal() as refusal):
            return RefusalError(refusal)
        case CommandAckRecord(status="rejected", detail=detail):
            return ConflictError(f"{owned.filed.kind}: {detail}", code="command_rejected")
    # The book's status, never the end's: a press its run released untaken still ends `accepted` until a
    # boundary voids it, and a filing whose filer died has no end.
    if owned.status not in ("cancelled", "voided"):
        return None
    said = read_command(stores, jobs, command_id).said
    return ConflictError(said, code="command_cancelled" if owned.status == "cancelled" else "command_voided")


def launched_jobs(jobs: JobRegistry, owned: OwnedCommand) -> list[Job]:
    """Each job a launch command launched: none for any other, nor for a refused one, whose jobs were withdrawn."""
    if owned.status == "rejected":
        return []
    return jobs.launched_by(owned.filed.command_id, principal_id=owned.filed.issued_by.id)


class StandingRoot(NamedTuple):
    root: Campaign
    # Its line's cycle now, and how that one runs.
    live: CycleHop
    state: RunState

    @property
    def in_flight(self) -> bool:
        return self.state.producer.attached


class CampaignRoots(NamedTuple):
    """Every root of a campaign by its name there, one whose records could not be read apart."""

    standing: dict[str, StandingRoot]
    unread: dict[str, UnreadRoot]


def roots_read(stores: Stores, campaign_name: str) -> CampaignRoots:
    """THE reading of *campaign_name*'s roots: its verdict and every surface serving it read it."""
    walk = CampaignWalk([], {})

    def stands(root: Campaign) -> StandingRoot:
        live = stores.campaigns.live_cycle(root.root_hop)
        return StandingRoot(root, live, stores.campaigns.run_state(live))

    held, unread = stores.campaigns.roots(campaign_name)
    read = {name: walk.read(root.campaign_id, partial(stands, root)) for name, root in held.items()}
    standing = {name: one for name, one in read.items() if one is not None}
    named = {root.campaign_id: name for name, root in held.items()}
    unread |= {named[at]: UnreadRoot(at, fault) for at, fault in walk.unreadable.items()}
    return CampaignRoots(standing, unread)


def _works(stores: Stores, jobs: JobRegistry, filed: CommandRecord) -> str:
    """What a command with no end yet does: a pass waits for its place until it holds its cycle."""
    if filed.kind in {CommandKind.HELD_OUT, CommandKind.VERIFY_CANDIDATE} and (on := subject_of(filed.subject)):
        at = stores.campaigns.campaign_cycle(CycleHop(campaign_id=on.campaign_id, cycle_id=on.cycle_id))
        after, live = waits_after(stores, resume_ask(stores, at)), jobs.list_in_flight()
        if not any(isinstance(job.holder, ScoringPass) and job.hop == at.hop for job in live):
            if ahead := [job.what for job in live if job.job_id in after]:
                return f"waits for {' and '.join(ahead)} to end, on its campaign's ceiling"
            if jobs.machine_full():
                return "waits for a free run slot"
    return "running"


def read_command(stores: Stores, jobs: JobRegistry, command_id: str) -> CommandReading:
    owned = owned_command(stores, command_id)
    filed, end = owned.filed, owned.end
    updated = filed.timestamp if end is None else end.timestamp
    status: TaskStatus
    acts: tuple[NextAct, ...] = ()
    holds: list[ArmsHold] = []
    standings: list[LaunchStanding] = []
    # The acts and holds its reader may answer, by the dispatcher's own rule.
    kinds = filable(stores.identity)
    answers = CommandKind.SUBMIT_ARMS in kinds
    launched = launched_jobs(jobs, owned)
    if launched:
        read = [_on_cycle(stores, jobs, job) for job in launched]
        holds = [job.hold for job in read if job.hold is not None and answers]
        standings = [
            LaunchStanding(
                job_id=j.job_id,
                started=j.started_at is not None,
                address=None if j.started_at is None or j.hop is None else j.hop.address,
                refusal=r.refusal,
            )
            for j, r in zip(launched, read, strict=True)
        ]
        status = next(s for s in _PRECEDENCE if s in {job.status for job in read})
        said = "; ".join(job.said for job in read)
        acts = tuple(dict.fromkeys(act for job in read for act in job.acts))
        updated = max([updated, *(j.released_at or j.started_at or j.created_at for j in launched)])
    elif end is None and owned.status == "cancelled":
        status, said = "cancelled", f"{filed.kind}: {FILER_DIED}"
    elif end is None:
        status, said = "working", f"{filed.kind}: {_works(stores, jobs, filed)}"
    else:
        match end.status:
            case "accepted" if owned.void_cause is not None:
                status = "cancelled"
                match owned.void_cause:
                    case "hold_released":
                        said = f"{filed.kind}: its run released the cycle untaken"
                    case "later_press":
                        said = f"{filed.kind}: a later look-ahead press ended it"
            case "accepted":
                status, said = "working", f"{filed.kind}: accepted, standing for its loop"
            case "applied":
                status, said = "completed", f"{filed.kind}: answered"
            case "voided" | "cancelled":
                status, said = "cancelled", f"{filed.kind}: {end.detail or end.status}"
            case "rejected" if end.refusal is not None:
                refusal = end.refusal
                status, said = _refused(filed.kind, refusal, stopped=refusal.code == PassStoppedError.code)
                acts = refusal.next_acts
            case "rejected":
                status, said = "failed", f"{filed.kind}: {end.detail}"
    return CommandReading(
        command_id=command_id,
        kind=filed.kind,
        subject=filed.subject,
        token_id=filed.token_id,
        status=status,
        said=said,
        next_acts=acts_filed(acts, kinds),
        created_at=filed.timestamp,
        last_updated_at=updated,
        launches=[LaunchedJob.of(job) for job in launched] or None,
        holds=holds,
        standings=standings,
    )
