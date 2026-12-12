"""What was done in one workspace, read off its consent trail, command log and ledgers; `account_spend.py` reads what it cost."""

from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, NamedTuple, assert_never

from promptpotter.domain.command_events import CommandStatus, draft_of, subject_of
from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject, WorkspaceDir
from promptpotter.domain.records.run_phase import Ended, Paused, RunPhaseRecord, declared_stop
from promptpotter.domain.records.workspace import AccountEventRecord, BankedStop, TombstoneRecord
from promptpotter.domain.visit_device import Device
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.account_spend import workspace_bank
from promptpotter.infrastructure.store.io import DRAFTS_DIR
from promptpotter.infrastructure.store.layout import inner_trees
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.user_store import UserStore
from promptpotter.shared.clock import epoch_seconds, utcnow_iso

if TYPE_CHECKING:
    from promptpotter.infrastructure.store.stores import Stores


RUN_STOPPED = "run_stopped"


class TrailLine(NamedTuple):
    at: str
    what: str
    # Where a command was addressed (campaign/cycle, blank on the workspace); what an account event
    # or a consent line carried; a run's stop is its address, then why.
    subject: str
    # The acting principal: a delegate's own id on a line in its delegator's workspace; blank on a stop.
    actor: str
    # The campaign a command acted on, blank on the workspace, a draft and an account event.
    campaign_id: str
    # What a sign-in or an opening came from; unset on every other line.
    device: Device | None = None


class _TrailView(NamedTuple):
    lines: tuple[TrailLine, ...]
    # The ledger's own pauses and ends, of which `BankedStop.of` keeps the abnormal: its cycle's to address.
    stops: tuple[RunPhaseRecord, ...]


class _Trail:
    records: ClassVar[RecordClasses] = (AccountEventRecord, RunPhaseRecord, TombstoneRecord)

    def __init__(self) -> None:
        self._found: list[TrailLine] = []
        self._stops: list[RunPhaseRecord] = []

    def feed(self, record: AccountEventRecord | RunPhaseRecord | TombstoneRecord) -> None:
        match record:
            case RunPhaseRecord(state=Paused() | Ended()):
                self._stops.append(record)
            case AccountEventRecord():
                self._found.append(TrailLine(record.timestamp, record.event, record.subject, record.user_id, ""))
            case TombstoneRecord():
                self._found.extend(_stop_line(record.inside, stop) for stop in record.stops)
            case RunPhaseRecord():
                pass
            case _:
                assert_never(record)

    def value(self) -> _TrailView:
        return _TrailView(tuple(self._found), tuple(self._stops))


# A roster is per PROCESS (`LedgerIndex._screened`): once a read names this one, every ledger that
# process appends to keeps its run stops (`_CheckpointedTail._hold_kept`). The admin bot, the `trail` verb and a
# delete pay that.
LedgerIndex.readers(_Trail)


def _where(subject: Subject) -> str:
    """A cycle as the trail names it: under the campaign whose inner tree holds it."""
    where = f"{subject.campaign_id}/{subject.cycle_id}"
    return f"{subject.inside[-1].campaign_id}>{where}" if subject.inside else where


def _stop_line(inside: CyclePath, stop: BankedStop) -> TrailLine:
    subject = Subject.of((*inside, stop.hop))
    said = f"{_where(subject)}: {declared_stop(stop.state, stop.at, None).said}"
    return TrailLine(stop.at, RUN_STOPPED, said, "", subject.root_campaign_id)


def _cycle_stops(hop: CycleHop, ledger: Path) -> list[BankedStop]:
    stops = LedgerIndex.of(ledger).view(_Trail).stops
    return [stop for record in stops if (stop := BankedStop.of(hop, record))]


def _command_line(spelled: str, at: str, what: str, actor: str) -> TrailLine:
    """A cycle's command is addressed as its cycle, in the inner-tree chain above it; a draft's as
    one; a campaign's and the workspace's as nothing."""
    if (draft_id := draft_of(spelled)) is not None:
        return TrailLine(at, what, f"{DRAFTS_DIR}/{draft_id}", actor, "")
    subject = subject_of(spelled)
    if subject is None or not subject.cycle_id:
        return TrailLine(at, what, "", actor, "")
    return TrailLine(at, what, _where(subject), actor, subject.root_campaign_id)


def command_what(kind: str, status: CommandStatus | None, refused: bool) -> str:
    """A command as the trail names it: its kind where it acted, stands or still acts; else how it ended short of that,
    so no such ask reads as its act: `refused` (its refusal kept), `failed` (its act raised past any refusal), `voided`
    (no run took it) or `cancelled` (stopped, or its process died before it ended)."""
    if status == "rejected":
        return f"{kind} {'refused' if refused else 'failed'}"
    return f"{kind} {status}" if status in ("voided", "cancelled") else kind


def workspace_lines(stores: Stores) -> Iterator[TrailLine]:
    """Unordered: the account's consent trail and command log, the workspace's own ledgers, then the
    cycles of every inner tree it owns."""
    campaigns = stores.campaigns
    yield from (
        TrailLine(line.at, line.event, line.subject, line.user_id, "", line.device)
        for line in UserStore(campaigns.workspace).consent_trail()
    )
    book = stores.commands.book()
    for spelled, command in book.lines():
        end = book.end(command.command_id)
        what = command_what(command.kind, book.status(command.command_id), end is not None and end.refusal is not None)
        yield _command_line(spelled, command.timestamp, what, command.issued_by.id)
    yield from LedgerIndex.of(CycleEventLog.workspace_path(campaigns.workspace)).view(_Trail).lines
    for campaign_id in campaigns.list_campaign_ids():
        for hop in campaigns.campaign_cycle_hops(campaign_id):
            yield from (_stop_line((), stop) for stop in _cycle_stops(hop, campaigns.ledger(hop)))
    for _, owner in inner_trees(campaigns.workspace.parent):
        if owner is not None:
            inner_store = campaigns.in_inner_tree(owner)
            for hop in inner_store.cycle_hops():
                stops = _cycle_stops(hop, inner_store.ledger(hop))
                yield from (_stop_line(inner_store.inside, stop) for stop in stops)


def bank_before_removal(*, workspace: WorkspaceDir, ledgers: dict[CycleHop, Path], subject: Subject) -> None:
    """A campaign destroyer's one bank (archiving keeps the rows), filed at *subject*'s address, whose inner-tree chain
    holds the *ledgers*; a tombstone already standing is a crashed delete's, kept for the retry. It is the delete's commit
    (`WorkspaceBank.deleted`). What its sends and replays metered is the account's book's, which no delete reaches."""
    if subject in workspace_bank(workspace).subjects:
        return
    stops = (stop for hop, ledger in ledgers.items() for stop in _cycle_stops(hop, ledger))
    CycleEventLog.open_workspace(workspace).append(TombstoneRecord.banking(subject, stops, utcnow_iso()))


def in_time_order(lines: Iterable[TrailLine]) -> list[TrailLine]:
    """A stamp that will not parse sorts first rather than costing the read."""
    return sorted(lines, key=lambda line: epoch_seconds(line.at) or 0.0)
