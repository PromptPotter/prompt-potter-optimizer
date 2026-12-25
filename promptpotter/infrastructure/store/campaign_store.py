import logging
import os
import secrets
from collections.abc import Callable, Sequence
from contextlib import suppress
from functools import partial
from pathlib import Path, PurePosixPath
from typing import Any, ClassVar, Literal, NamedTuple, Unpack

from promptpotter.domain.campaign import CAMPAIGN_UNREAD, Campaign, CampaignCycle, CampaignEdit, LifecycleFilter
from promptpotter.domain.campaign_config import LaidSpan
from promptpotter.domain.command_events import CampaignRootRecord
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_index import CycleIndex
from promptpotter.domain.cycle_line import CHAIN, CYCLE, Line, NamedSpan, RecordClasses, each_last, last
from promptpotter.domain.cycle_paths import CycleDir, CycleHop, CyclePath, Subject, WorkspaceDir, sibling_cycle_id
from promptpotter.domain.cycle_state import (
    CYCLE_FACTS,
    CYCLE_INDEX,
    LABELS_DISPLACED,
    LINE_OWN_SPEND,
    OWN_ROUNDS,
    RESOLVED_RUN,
    RUN_LIMITS,
    STANDING_BUDGET,
    STANDING_ROUNDS,
    LedgerSpend,
    SpentSpan,
    StandingRounds,
    moves_index,
    spans_spend,
)
from promptpotter.domain.dashboard_rows import RunLimits
from promptpotter.domain.export import PromptExport, parse_prompt_export
from promptpotter.domain.hierarchy import UnreadableEntry
from promptpotter.domain.money_fold import Money
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.paired_reading import MemberAddress, ReadingState, ReadPair
from promptpotter.domain.phases import ProducerState, RunState, StopReason
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord, CutRead, CycleMintedRecord, CycleStart
from promptpotter.domain.records.money import Hold, StandingBudgetRecord
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.rounds import RoundClosedRecord, RoundEnteredRecord
from promptpotter.domain.records.run_phase import ErrorRecord, RunPhaseRecord
from promptpotter.domain.records.run_wiring import EvaluatorBoundRecord, PipelineRead, ResolvedRunRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_standing import LiftLevels, lift_levels
from promptpotter.domain.scoring import WalkedCell
from promptpotter.domain.spend import Amount, Budget, CeilingMeter
from promptpotter.domain.spend_rollup import FiledMeter
from promptpotter.domain.strict_model import filed_dump
from promptpotter.domain.value_tree import ValueLeaf
from promptpotter.infrastructure.holders import CycleHolder, holder_of, read_box
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.projections.live_dashboard import DashboardCheckout
from promptpotter.infrastructure.run_state import derive_run_state
from promptpotter.infrastructure.store.account_spend import workspace_bank
from promptpotter.infrastructure.store.account_trail import bank_before_removal
from promptpotter.infrastructure.store.command_log import CommandLog
from promptpotter.infrastructure.store.io import (
    claim_dir,
    make_dirs,
    remove_bare_dir,
    rmtree_robust,
    write_json,
    write_lock,
    write_text,
)
from promptpotter.infrastructure.store.layout import (
    CampaignLayout,
    CycleLayout,
    campaign_cycle_dirs,
    campaign_root_dir_for,
    campaigns_root_dir_for,
    cycle_dir_for,
    dataset_id_prefix,
    inner_tree_dir,
    inner_trees,
)
from promptpotter.infrastructure.store.read_model import (
    LedgerIndex,
    Moment,
    Projection,
    money_on,
    read_file,
    read_fold,
    read_line,
    read_spans,
    supersede_line,
)
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import (
    BadRequestError,
    ConflictError,
    FileKind,
    FileUnreadableError,
    NotFoundError,
    PotterError,
)

logger = logging.getLogger(__name__)


class CampaignWalk(NamedTuple):
    """THE walk of a store's campaigns: those it read, as asked, and every one it could not, whatever was asked
    (an unread manifest's dataset and lifecycle are unknown, so no filter drops it), by its directory's id."""

    readable: list[Campaign]
    unreadable: dict[str, PotterError]

    def read[V](self, campaign_id: str, read: Callable[[], V]) -> V | None:
        """*read* of one campaign's records: one that refuses it (`CAMPAIGN_UNREAD`) joins `unreadable`, hiding no other."""
        if campaign_id in self.unreadable:
            return None
        try:
            return read()
        except CAMPAIGN_UNREAD as exc:
            self.unreadable[campaign_id] = exc
            return None

    def entries(self) -> list[UnreadableEntry]:
        return [UnreadableEntry(campaign_id=cid, fault=str(fault)) for cid, fault in self.unreadable.items()]

    @property
    def foldable(self) -> list[Campaign]:
        """Those whose ledgers stand: a deleted one kept its results alone."""
        return [campaign for campaign in self.readable if campaign.lifecycle_status != "deleted"]


class UnreadRoot(NamedTuple):
    campaign_id: str
    fault: PotterError


class StandingRoots(NamedTuple):
    """A campaign's roots by their name in it: those whose manifest reads, oldest first, and those whose does not, which
    the account's log still names."""

    held: dict[str, Campaign]
    unread: dict[str, UnreadRoot]

    @property
    def ids(self) -> dict[str, str]:
        """Each name taken in it, and the campaign id that holds it."""
        held = {name: root.campaign_id for name, root in self.held.items()}
        return held | {name: root.campaign_id for name, root in self.unread.items()}


# instruction/problem_description are task-specific; the reply form is its evaluator's (`matchers.py::reply_form`).
_REUSABLE_FIELDS: frozenset[str] = frozenset({"persona", "task_intent", "thinking_style"})
assert set(PROMPT_FIELDS) >= _REUSABLE_FIELDS


def _credible_lift(reading: ReadPair) -> float | None:
    """Fitness, never the composite: blocks pool across campaigns, each pricing cells its own way."""
    lift = reading.on_whole_set
    if lift is None or lift.estimate.ci_lo is None or lift.estimate.ci_lo <= 0:
        return None
    return lift.estimate.value


class _Earned(NamedTuple):
    """An arm's credible lift over the individual it was READ against: a round's arms may have several parents."""

    arm: MemberAddress
    reference_id: str
    lift: float


class RoundEarned(NamedTuple):
    """What a closed round earned (`earned_blocks.py` pools it): its credible lifts in slot order, the cells it walked
    (one a sample, none where no lift asks its answer space), and its individuals' reusable texts, which any round's
    lift may be read against."""

    lifts: tuple[_Earned, ...]
    walked: tuple[WalkedCell, ...]
    texts: dict[str, dict[Locus, str]]

    @classmethod
    def of(cls, closed: RoundClosedRecord) -> RoundEarned:
        lifts = tuple(
            _Earned(reading.b.address, reading.a.address.individual_id, lift)
            for key in closed.proposed
            if (reading := closed.vs_reference(key)) is not None
            and reading.state is ReadingState.READ
            and (lift := _credible_lift(reading)) is not None
        )
        walked = {cell[0]: cell for cells in closed.cells.values() for cell in cells} if lifts else {}
        texts = {
            arm.individual.id: {
                Locus(node, field): text
                for node, prompt in arm.individual.prompts.items()
                for field, text in prompt.fields.items()
                if field in _REUSABLE_FIELDS
            }
            for arm in closed.arms.values()
        }
        return cls(lifts, tuple(walked.values()), texts)


type RoundsEarned = dict[int, RoundEarned]


def _below(rounds: RoundsEarned, entered: int | None) -> RoundsEarned:
    return {n: held for n, held in rounds.items() if entered is None or n < entered}


class EarnedRounds:
    """What each round a ledger closed earned, by its last close standing: said once, in the ledger's checkpoint, so a
    start opens no old campaign's rounds."""

    records: ClassVar[RecordClasses] = (CycleMintedRecord, RoundEnteredRecord, RoundClosedRecord)

    def __init__(self) -> None:
        self._rounds: RoundsEarned = {}
        # The first round this ledger entered: its parent's rounds stand below it alone.
        self._entered: int | None = None

    def feed(self, record: CycleMintedRecord | RoundEnteredRecord | RoundClosedRecord) -> None:
        if isinstance(record, RoundClosedRecord):
            self._rounds[record.round] = RoundEarned.of(record)
            return
        # A fork's mint enters its cut.
        entered = record.cut_round if isinstance(record, CycleMintedRecord) else record.round
        if entered is not None:
            self._rounds = _below(self._rounds, entered)
            self._entered = entered if self._entered is None else min(self._entered, entered)

    def value(self) -> tuple[int | None, RoundsEarned]:
        return self._entered, dict(self._rounds)


LedgerIndex.readers(EarnedRounds)


def _stand(held: RoundsEarned, own: tuple[int | None, RoundsEarned], _: NamedSpan) -> RoundsEarned:
    entered, rounds = own
    return _below(held, entered) | rounds


# What each round standing on a cycle's chain earned.
EARNED: Line[tuple[int | None, RoundsEarned], RoundsEarned] = Line(EarnedRounds, dict, _stand, CHAIN)


class CycleIndexProjection(Projection):
    """`index.json`'s one writer: *hop*'s index (`CampaignStore.load`), rewritten at each record
    that moves it, its chain read at each, since a fork's mint is what lays its prefix."""

    derives = "index.json"

    def __init__(self, store: CampaignStore, hop: CycleHop) -> None:
        self._store, self._hop = store, hop

    def feed(self, record: CycleRecord) -> None:
        index = self._store.load(self._hop, moment=None) if moves_index(record) else None
        if index is not None:
            write_json(self._store.layout(self._hop).manifest, filed_dump(index))


class CampaignStore:
    def __init__(
        self,
        base_dir: WorkspaceDir,
        jobs_dir: Path,
        commands: CommandLog,
        charges: ChargeBook,
        inside: CyclePath = (),
        reaches: str | None = None,
    ):
        self._base_dir = base_dir
        # The machine's: a cycle's holder is one of its jobs.
        self._jobs_dir = jobs_dir
        # The account's, shared by every inner tree under it: what was asked, of every subject.
        self._commands = commands
        # The account's, shared alike: each campaign's ceiling and each claim of a cycle.
        self._charges = charges
        # The L4 inner-tree chain this store sits in, outermost first: ``()`` is the account's own.
        self.inside = inside
        # The one campaign a follower's account reads (`account.py::Account.reaches`); an
        # inner tree's inner ids are content-addressed, so it narrows the account's own level alone.
        self._reaches = None if inside else reaches

    def _reached(self, campaign_id: str) -> bool:
        return self._reaches is None or campaign_id == self._reaches

    @property
    def workspace(self) -> WorkspaceDir:
        return self._base_dir

    @property
    def inner(self) -> bool:
        """An L4 inner run's inner tree: every cycle under it answers every run verb for itself."""
        return bool(self.inside)

    def in_inner_tree(self, owner: CyclePath) -> CampaignStore:
        """The account's store in the inner tree *owner* (a cycle's full path) owns, beside the account's tree: a
        reclaim's, read off the registry (`layout.py::inner_trees`), whose owner may be gone, so the walk
        (`stores.py::inner_tree`) would refuse it."""
        return CampaignStore(
            WorkspaceDir(inner_tree_dir(self._base_dir.parent, owner) / self._base_dir.name),
            self._jobs_dir,
            self._commands,
            self._charges,
            owner,
        )

    def subject(self, hop: CycleHop) -> Subject:
        return Subject.of((*self.inside, hop))

    def campaign_address(self, campaign_id: str) -> str:
        """Its path: the cycle whose inner tree holds it, then its id, which sibling inner trees repeat."""
        return Subject(campaign_id, inside=self.inside).address

    def run_state(self, hop: CycleHop, *, own_job: str | None = None) -> RunState:
        cycle_dir, inbox = self.cycle_dir(hop), self._commands.book().controls(self.subject(hop))
        state = derive_run_state(cycle_dir, hop, inbox, self._jobs_dir, self.claimer(hop), own_job=own_job)
        # Where the line runs NOW, past every rebase since, never the next hop alone.
        live = self.live_cycle(hop)
        return state._replace(inner=self.inner, runs_on=None if live == hop else live.cycle_id)

    def settle_inbox(self, hop: CycleHop, *, sparing: str | None = None) -> None:
        """A run boundary: what the cycle's loop was asked and never took is settled, less what stands for the hold
        *sparing* names (a launch's own). An answer the run banked is applied (the bank names its press, and the run
        took the arms before it could ack), the rest voided."""
        detail = "run boundary" if sparing is None else "the launch"
        untaken = self._commands.book().untaken(self.subject(hop), sparing=sparing)
        if not untaken:
            return
        answered = {r.command_id for r in self.standing_rounds(hop, moment=None).submitted.values()}
        banked = set(untaken) & {c for c in answered if c is not None}
        for command_id in banked:
            self._commands.ack(command_id, "applied", "its arms were banked before its run ended")
        self._commands.void([c for c in untaken if c not in banked], f"{detail} of {hop.cycle_id}")

    def declare_stop(self, hop: CycleHop, stop: RunPhaseRecord, *, error: ErrorRecord | None = None) -> None:
        """THE stop of a cycle, its run's own included: its ending, then its run boundary."""
        # Error first, so no reader finds the ending without it.
        self.append(hop, *([] if error is None else [error]), stop)
        self.settle_inbox(hop)

    def declare_ended(self, hop: CycleHop, reason: StopReason) -> bool:
        """Ends a minted cycle on *reason*, where it has not ended; a vanished producer's only where its run is still
        owed (a pause since stands). Its caller asks first that no producer holds it (`holders.py::holder_of`)."""
        facts = self.read(hop, CYCLE_FACTS, moment=None)
        if facts.minted is None or facts.ended is not None:
            return False
        if reason is StopReason.PRODUCER_VANISHED and self.run_state(hop).producer.state is not ProducerState.SILENT:
            return False
        self.declare_stop(hop, RunPhaseRecord.stop(reason))
        return True

    def campaign_root_dir(self, campaign_id: str) -> Path:
        return campaign_root_dir_for(self._base_dir, campaign_id)

    def claim_campaign_id(self, dataset_name: str) -> str:
        """A mint's first write: drawn again until it takes a campaign dir exclusively and names no
        deleted campaign nor one the account's charges name, so no bill reads as a new campaign's."""
        prefix = dataset_id_prefix(dataset_name) if dataset_name else "campaign"
        bank = workspace_bank(self._base_dir)
        charged = {PurePosixPath(ledger) for ledger in money_on(self._charges.path).ledgers}
        while True:
            campaign_id = f"{prefix}__{secrets.token_hex(3)}"
            held = self._charges.held_on(self.campaign_root_dir(campaign_id))
            if bank.deleted(campaign_id) or any(ledger.is_relative_to(held) for ledger in charged):
                continue
            try:
                claim_dir(self.campaign_root_dir(campaign_id))
            except FileExistsError:
                continue
            return campaign_id

    def cycle_dir(self, hop: CycleHop) -> Path:
        return cycle_dir_for(self._base_dir, hop)

    def _manifest_path(self, campaign_id: str) -> Path:
        return CampaignLayout(self.campaign_root_dir(campaign_id)).manifest

    def layout(self, hop: CycleHop) -> CycleLayout:
        return CycleLayout(self.cycle_dir(hop))

    def ledger(self, hop: CycleHop) -> Path:
        return self.layout(hop).ledger

    def read[V, L](self, hop: CycleHop, line: Line[V, L], *, moment: Moment | None = None) -> L:
        """THE keyed read of a line at *hop*: the ledgers answering are the line's own scope's."""
        return read_line(self._line_at(hop, line), line, moment=moment)

    def _line_at(self, hop: CycleHop, line: Line[Any, Any]) -> Path:
        return self.campaign_root_dir(hop.campaign_id) if line.over.of_campaign else self.cycle_dir(hop)

    def append(self, hop: CycleHop, *records: CycleRecord) -> None:
        """*hop*'s, a run's own declarations included, through `ledger.py::append_record`: each
        record lands under a one-shot hold of the cycle's `index.json` (and, for a run phase, its
        `dashboard.json`), joining a run's in this process."""
        cycle_dir = CycleDir(self.cycle_dir(hop))
        phase = any(isinstance(record, RunPhaseRecord) for record in records)
        append_record(
            *records,
            on=cycle_dir,
            projecting=(CycleIndexProjection(self, hop), *((DashboardCheckout(cycle_dir),) if phase else ())),
        )

    def load_campaign(self, campaign_id: str) -> Campaign | None:
        """Its tombstone IS the delete: a delete torn after it reads deleted, whatever the manifest says."""
        if not self._reached(campaign_id):
            return None
        campaign = read_file(self._manifest_path(campaign_id), Campaign.model_validate_json, FileKind.MANIFEST)
        if campaign is None or not workspace_bank(self._base_dir).deleted(campaign_id):
            return campaign
        return campaign.model_copy(update={"lifecycle_status": "deleted"})

    def campaign(self, campaign_id: str) -> Campaign:
        """THE read of a campaign a caller acts on or reads the records of: a deleted one kept its results alone."""
        if (campaign := self.kept_campaign(campaign_id)).lifecycle_status == "deleted":
            raise NotFoundError(f"campaign {campaign_id} is deleted")
        return campaign

    def kept_campaign(self, campaign_id: str) -> Campaign:
        """A campaign as a listing names it, a deleted one's row too. The tenant directory is the owner: another
        account's campaign is in another directory, so it is NOT FOUND, never forbidden."""
        if (campaign := self.load_campaign(campaign_id)) is None:
            raise NotFoundError(f"campaign not found: {campaign_id}")
        return campaign

    def _campaign_dir_ids(self) -> list[str]:
        """Each campaign directory it reaches, by id, a manifest's or not (`list_campaign_ids` reads manifested ones)."""
        root = campaigns_root_dir_for(self._base_dir)
        dirs = root.iterdir() if root.is_dir() else ()
        return sorted(p.name for p in dirs if p.is_dir() and self._reached(p.name))

    def cycle_hops(self) -> list[CycleHop]:
        return [hop for campaign_id in self._campaign_dir_ids() for hop in self.campaign_cycle_hops(campaign_id)]

    def iter_campaign_dirs(self) -> list[Path]:
        """Archived included: archiving must not free daily spend-cap budget."""
        root = campaigns_root_dir_for(self._base_dir)
        if not root.exists():
            return []
        return sorted(p for p in root.iterdir() if self._reached(p.name) and CampaignLayout(p).manifest.is_file())

    def campaign_cycle_dirs(self, campaign_id: str) -> list[Path]:
        return campaign_cycle_dirs(self.campaign_root_dir(campaign_id))

    def campaign_cycle_hops(self, campaign_id: str) -> list[CycleHop]:
        return [CycleHop(campaign_id=campaign_id, cycle_id=d.name) for d in self.campaign_cycle_dirs(campaign_id)]

    def metered_spend(self, campaign_id: str, meter: CeilingMeter) -> Amount:
        """What each priced send and replay filed under the campaign meters, a deleted cycle's too (`Money.filed`)."""
        return self._metered(self.campaign_root_dir(campaign_id), meter).billed

    def unreported_usd(self, campaign_id: str, meter: CeilingMeter) -> float | None:
        """Beside `metered_spend`, its unread replays and unpriced calls at their bounds; ``None`` where one has none."""
        return self._metered(self.campaign_root_dir(campaign_id), meter).unreported_usd

    def filed_nothing(self, campaign_id: str) -> bool:
        """No send was held and no replay filed under the campaign, one never minted included."""
        held = self._charges.held_on(self.campaign_root_dir(campaign_id))
        return not any(ledger.startswith(f"{held}/") for ledger in money_on(self._charges.path).filed)

    def cycle_metered(self, hop: CycleHop, meter: CeilingMeter) -> Amount:
        return self._metered(self.ledger(hop), meter).admitted

    def _metered(self, root: Path, meter: CeilingMeter) -> FiledMeter:
        """What the sends and replays filed under *root* meter, its L4 inner runs' by their spawner."""
        held = self._charges.held_on(root)
        return money_on(self._charges.path).filings_under(held).metered[meter]

    def spend(self, hop: CycleHop, line: Line[Money, list[SpentSpan]], *, moment: Moment | None = None) -> LedgerSpend:
        """*line*'s spend at *hop*, each send priced by its bill on the account's charges, read
        after the ledger: a send's bill is booked before its line lands, so its price is fixed, and each ledger's fold
        banks it as it is read (`LedgerIndex.bank`), so what is kept of a ledger is its rounds' sums."""
        spans = line.start()
        for span, own in read_spans(self._line_at(hop, line), line, moment=moment):
            if not span.since and (book := money_on(self._charges.path)).prices(own):
                LedgerIndex.of(span.path).bank(span.until, book)
                own = read_fold(span, line.fold, line.read)
            spans = line.then(spans, own, span.named)
        return spans_spend(spans, money_on(self._charges.path))

    def search_incurred_usd(self, hop: CycleHop) -> float | None:
        """What the search on *hop*'s line has incurred, an L4 inner run's off the account's book, so no close folds an
        inner ledger; ``None`` where a part's price is unknown."""
        own, book = self.spend(hop, LINE_OWN_SPEND).spend, money_on(self._charges.path)
        ledgers = [self._charges.held_on(self.ledger(on)) for on in self.line(hop)]
        return own.search_incurred_usd(*(book.filings_under(ledger).nested for ledger in ledgers))

    def create_campaign(self, campaign: Campaign) -> Path:
        """Never over one it holds: a second root would orphan every line banked under the first."""
        path = self._manifest_path(campaign.campaign_id)
        if path.exists():
            raise ConflictError(
                f"campaign {campaign.campaign_id} exists; a mint never re-roots it", code="campaign_exists"
            )
        make_dirs(path.parent)
        write_json(path, filed_dump(campaign))
        return path

    def root_subject(self, campaign_id: str) -> Subject:
        return Subject(campaign_id, inside=self.inside)

    def standing(self, root: Campaign) -> CampaignRootRecord | None:
        """The line *root* stands in a campaign by, off the account's log; ``None`` where it stands in none."""
        return self._commands.book().standing_root(self.root_subject(root.campaign_id))

    def roots(self, campaign_name: str) -> StandingRoots:
        """The roots standing in *campaign_name*: one its log names and no manifest does (its mint cut short, or its
        delete done) stands in none."""
        book, walk, deleted = (
            self._commands.book(),
            self.walk_campaigns(lifecycle="all"),
            workspace_bank(self._base_dir),
        )

        def named(campaign_id: str) -> str | None:
            line = book.standing_root(self.root_subject(campaign_id))
            return line.name if line is not None and line.campaign_name == campaign_name else None

        listed = sorted(walk.foldable, key=lambda root: root.created_at)
        return StandingRoots(
            {name: root for root in listed if (name := named(root.campaign_id)) is not None},
            {
                name: UnreadRoot(at, fault)
                for at, fault in walk.unreadable.items()
                if (name := named(at)) is not None and not deleted.deleted(at)
            },
        )

    def hold_campaign(self, campaign_name: str, job_id: str) -> str:
        """*job_id*'s hold of the name *campaign_name* on the account's book, under the admission gate its caller holds:
        what one act pays toward, declares and mints under it, no other plans past. Never waited on, since the act
        pays: a second act is refused while another job's claim of it holds on the account's money
        (`ChargeBook.money`), before its first paid call. The hold's id."""
        holder, money = self._charges.claimer_of(campaign_name), self._charges.money()
        theirs = None if holder in (None, job_id) else money.of_subject("campaign_name", campaign_name, holder)
        if theirs is not None and theirs.hold_id in money.open:
            raise ConflictError(
                f"another act is minting roots of {campaign_name}; nothing was minted, so retry once it ends",
                code="campaign_busy",
                details={"job_id": holder},
            )
        held = money.refiling(Hold.campaign_name(job_id, campaign_name))
        self._charges.file(held)
        return held.hold_id

    def update_campaign(self, campaign_id: str, **changes: Unpack[CampaignEdit]) -> None:
        """Read and replaced under the manifest's write lock: a label rename racing an archive loses neither."""
        path = self._manifest_path(campaign_id)
        with write_lock(path):
            write_json(path, filed_dump(self.kept_campaign(campaign_id).model_copy(update=changes)))

    def list_campaign_ids(self) -> list[str]:
        return sorted(p.name for p in self.iter_campaign_dirs())

    def walk_campaigns(self, dataset_name: str | None = None, *, lifecycle: LifecycleFilter = "active") -> CampaignWalk:
        walk = CampaignWalk([], {})
        for cid in self.list_campaign_ids():
            if (campaign := walk.read(cid, partial(self.load_campaign, cid))) is None:
                continue
            if dataset_name and campaign.dataset_name != dataset_name:
                continue
            if lifecycle != "all" and campaign.lifecycle_status != lifecycle:
                continue
            walk.readable.append(campaign)
        return walk

    def list_campaigns(
        self, dataset_name: str | None = None, *, lifecycle: LifecycleFilter = "active"
    ) -> list[Campaign]:
        """The campaigns a reader folds over: an unreadable or deleted one enters no fold, and is listed by every
        listing (`walk_campaigns`)."""
        return self.walk_campaigns(dataset_name, lifecycle=lifecycle).foldable

    def fold_surveyed(self) -> None:
        """What a start surveys of every campaign (`earned_blocks.py::CampaignSurvey`) folded, so its checkpoints can be
        filed; an unreadable ledger is each survey's own to say."""
        for campaign in self.list_campaigns(lifecycle="all"):
            for hop in self.campaign_cycle_hops(campaign.campaign_id):
                with suppress(FileUnreadableError):
                    self.last(hop, PartitionRecord)
                    self.read(hop, EARNED)

    def move_lifecycle(self, campaign_id: str, status: Literal["active", "archived"]) -> None:
        """Never a deleted one's: its spend is already banked, so what it spent next reaches no ledger."""
        if self.campaign(campaign_id).lifecycle_status != status:
            self.update_campaign(campaign_id, lifecycle_status=status)

    def _bank(self, store: CampaignStore, hops: list[CycleHop], *, subject: Subject) -> None:
        bank_before_removal(workspace=self._base_dir, ledgers={hop: store.ledger(hop) for hop in hops}, subject=subject)

    def _release_ceiling(self, store: CampaignStore, campaign_id: str) -> None:
        """*store*'s campaign's ceiling released on the account's book, after its tombstone (`_bank`), so a torn
        delete's retry finds it still filed; *store* is passed since inner campaign ids repeat across trees."""
        if (ceiling := store.read_ceiling(campaign_id)) is not None:
            self._charges.release(ceiling.hold_id)

    def delete_campaign(self, campaign_id: str, *, keep_results: bool) -> bool:
        """Its spend banked and its ceiling released, its inner trees gone, then its tree; a keepsake's tree stays
        for its owner to strip (`data_root.py::strip_to_keepsake`), its ceiling released all the same."""
        campaign_dir = self.campaign_root_dir(campaign_id)
        if not campaign_dir.is_dir():
            return False
        # A keepsake keeps its manifest, so one this build cannot read refuses before the bank.
        # With no manifest nothing lists it deleted, and its rows would count beside the bank.
        keepsake = keep_results and self.load_campaign(campaign_id) is not None
        self._bank(self, self.campaign_cycle_hops(campaign_id), subject=Subject(campaign_id))
        self._release_ceiling(self, campaign_id)
        # Before the tree goes, each inner tree under it, read off the registry by the owner its name spells: a retry of
        # a delete torn anywhere finds them all. An inner tree's own campaigns are reclaimed with their owner's.
        if not self.inside:
            for _, owner in inner_trees(self._base_dir.parent):
                if owner is not None and owner[0].campaign_id == campaign_id:
                    self.delete_inner_tree(owner)
        if not keepsake:
            rmtree_robust(campaign_dir)
        return True

    def delete_inner_tree(self, owner: CyclePath) -> None:
        """Each inner campaign of this account's part of *owner*'s inner tree, by its directory, banked where it holds a
        cycle and its ceiling released, a cycleless one's too; then that part, then the tree once no account's part is
        left. What it metered of the outer ceiling is on the account's book, filed on the outer's ledger
        (`Hold.spawned`)."""
        inner = self.in_inner_tree(owner)
        if not inner.workspace.exists():
            return
        for campaign_id in inner._campaign_dir_ids():
            if hops := inner.campaign_cycle_hops(campaign_id):
                self._bank(inner, hops, subject=Subject(campaign_id, inside=owner))
            self._release_ceiling(inner, campaign_id)
        rmtree_robust(inner.workspace)
        remove_bare_dir(inner.workspace.parent)

    def load(self, hop: CycleHop, *, moment: Moment | None) -> CycleIndex | None:
        return self.read(hop, CYCLE_INDEX, moment=moment)

    def lift_levels(self, hop: CycleHop) -> LiftLevels:
        """The line's paired-lift ladder, its one reader, off its closes: a fork's hold its parent's below its cut, so no
        later parent round moves a level."""
        closes = self.standing_rounds(hop, moment=None).rounds
        return lift_levels(closes[n] for n in sorted(closes))

    def mint_cycle(self, hop: CycleHop, minted: CycleMintedRecord | None = None) -> None:
        """THE mint, idempotent by content: a re-mint of what stands is a no-op, another refuses.
        *minted* defaults to a root's, with no seed, which makes its campaign; a fork's answers its
        campaign's delete."""
        minted = minted or CycleMintedRecord()
        if minted.parent is None:
            make_dirs(self.campaign_root_dir(hop.campaign_id))
        make_dirs(self.cycle_dir(hop))
        held = self.read(hop, CYCLE_FACTS, moment=None).minted
        if held is None:
            self.append(hop, minted)
        elif held != minted.model_copy(update={"timestamp": held.timestamp}):
            raise ConflictError(
                f"cycle {hop.cycle_id} is minted already, on another seed or cut",
                code="cycle_minted_otherwise",
                next_acts=(NextAct(kind=CommandKind.FORK_CYCLE),),
            )

    def act(self, hop: CycleHop, act: ArmAct) -> None:
        """decisions.md § 0009: every act on an arm is admitted; *hop* is the arm's own line."""
        self.append(hop, ArmActRecord(act=act))

    def standing_rounds(self, hop: CycleHop, *, moment: Moment | None) -> StandingRounds:
        return self.read(hop, STANDING_ROUNDS, moment=moment)

    def rewind_enters(self, hop: CycleHop, after_round: int) -> int:
        if not self.ledger(hop).exists():
            raise NotFoundError(f"cycle {hop.cycle_id!r} has no ledger on disk")
        last = self.standing_rounds(hop, moment=None).last_closed
        if last is None or after_round > last:
            held = "none" if last is None else f"0..{last}"
            raise BadRequestError(
                f"round {after_round} is not one the ledger completed: its completed rounds are {held}",
                next_acts=(NextAct(kind=CommandKind.START_RUN),),
            )
        return after_round + 1

    def rewind_to_round(self, hop: CycleHop, after_round: int) -> None:
        entered = self.rewind_enters(hop, after_round)
        self.append(hop, RoundEnteredRecord(round=entered, rewound=True))

    def read_export(self, hop: CycleHop) -> PromptExport | None:
        """An export this build does not read is refused as one, by its path."""
        return read_file(self.layout(hop).export, lambda raw: parse_prompt_export(raw.decode()), FileKind.EXPORT)

    def line(self, hop: CycleHop, *, moment: Moment | None = None) -> list[CycleHop]:
        """The supersede chain from *hop*; *moment* walks it as it stood then."""
        line = supersede_line(self.cycle_dir(hop), moment)
        return [CycleHop(campaign_id=hop.campaign_id, cycle_id=d.name) for d in line]

    def labels_held(self, hop: CycleHop, round_num: int) -> int:
        """How many of *round_num*'s labels *hop*'s chain displaced at its rewound entries (`CycleState`'s), so a
        round run again labels its arms on from them."""
        return self.read(hop, LABELS_DISPLACED).get(round_num, 0)

    def live_cycle(self, hop: CycleHop, *, moment: Moment | None = None) -> CycleHop:
        return self.line(hop, moment=moment)[-1]

    def holder(self, hop: CycleHop) -> CycleHolder | None:
        return holder_of(self._jobs_dir, hop, self.claimer(hop))

    def campaign_cycles(self, campaign_id: str) -> list[tuple[CycleHop, CycleIndex]]:
        """Each cycle of *campaign_id* whose ledger folds to an index."""
        hops = self.campaign_cycle_hops(campaign_id)
        return [(hop, index) for hop in hops if (index := self.load(hop, moment=None)) is not None]

    def _stub_deletion_blocked(self, hop: CycleHop) -> str | None:
        """What makes *hop* no stub; whether a run or a pass holds it is asked of each delete under
        the admission gate (`opening.py::destroying`)."""
        cycle_dir = self.cycle_dir(hop)
        index = self.load(hop, moment=None)
        if index is None:
            return "not on disk"
        if index.minted_as == "root":
            return "family root — deletion is for sibling stubs only"
        own = self.read(hop, OWN_ROUNDS).rounds
        if own:
            return f"closed {len(own)} round(s) of its own — cycle ran real work"
        here = Path(os.path.normpath(cycle_dir))
        for other in self.campaign_cycle_dirs(hop.campaign_id):
            minted = read_line(other, CYCLE_FACTS).minted
            if minted is not None and minted.parent_cycle_dir(other) == here:
                return f"has descendant {other.name}"
        return None

    def stub_forks(self, hop: CycleHop) -> list[CycleHop]:
        """*hop*'s root's stub forks, never the latest launch's cycle (`records/box.py::Box.latest_launch`); which of
        them a run or a pass holds is the application's to ask (`opening.py::deletable_stubs`)."""
        root_id = self.kept_campaign(hop.campaign_id).root_cycle_id
        latest = read_box(self._jobs_dir).latest_launch(self.workspace)
        return [
            fork
            for fork, index in self.campaign_cycles(hop.campaign_id)
            if index.parent_cycle_id == root_id and fork != latest and self._stub_deletion_blocked(fork) is None
        ]

    def try_delete_stub_cycle(self, hop: CycleHop) -> tuple[bool, str]:
        blocked = self._stub_deletion_blocked(hop)
        if blocked is not None:
            return False, blocked
        cycle_dir = self.cycle_dir(hop)
        # After the refusal, before the rmtree: an origin-scored stub already paid for round 0.
        self._bank(self, [hop], subject=Subject(hop.campaign_id, hop.cycle_id))
        rmtree_robust(cycle_dir)
        return True, ""

    def cleanup_stub_fork_if_empty(self, hop: CycleHop) -> tuple[bool, str]:
        """A stub the latest launch held names nothing once it goes (`cycle_addressing.py::latest_launch` reads its
        dir); it never hands the latest launch to its parent."""
        index = self.load(hop, moment=None)
        parent_cycle_id = None if index is None else index.parent_cycle_id
        try:
            deleted, reason = self.try_delete_stub_cycle(hop)
        except (OSError, FileUnreadableError) as exc:
            logger.warning("Stub cleanup raised for %s: %s", hop.cycle_id, exc)
            return False, str(exc)
        if not deleted:
            logger.info("Stub cleanup skipped for %s (%s)", hop.cycle_id, reason)
        else:
            logger.info("Stub fork cleaned up: %s (parent=%s)", hop.cycle_id, parent_cycle_id)
        return deleted, reason

    def last[R: CycleRecord](self, hop: CycleHop, record: type[R]) -> R | None:
        """The chain's last *record*, or the cycle's OWN where the record says a fork never inherits it."""
        return self.read(hop, last(record, CHAIN if record.forks_inherit else CYCLE))

    def read_laid_spans(self, hop: CycleHop) -> list[LaidSpan]:
        """One per ledger of *hop*'s chain, its root's first: a child's lays over its parent's, a fork's over what
        its cut read of its parent's span (`cut_span`)."""
        minted = self.read(hop, each_last(CycleMintedRecord, CHAIN))
        bound = self.read(hop, each_last(EvaluatorBoundRecord, CHAIN))
        spans: list[LaidSpan] = []
        for record, values in zip(minted, bound, strict=True):
            if record is None or record.start is None or record.cut is None:
                spans.append(LaidSpan(start=None if record is None else record.start, bound=values))
                continue
            parent_id = sibling_cycle_id(record.parent)
            assert record.forked_at_offset is not None and parent_id is not None, "a fork's mint names its sibling cut"
            parent = hop.model_copy(update={"cycle_id": parent_id})
            cut = Moment(self.ledger(parent), record.forked_at_offset - 1)
            span = self.cut_span(parent, record.start, record.cut, moment=cut)
            spans.append(span.model_copy(update={"bound": values}))
        return spans

    def cut_span(self, parent: CycleHop, start: CycleStart, cut: CutRead, *, moment: Moment | None) -> LaidSpan:
        """A fork's *start* over what its *cut* read: the mint's own, and *parent*'s line as of *moment* (``None``:
        as it stands, before the cut). Every read of a fork's parent is as of its cut."""
        named, candidate = cut.candidate, None
        if (
            named is not None
            and (arm := self.standing_rounds(parent, moment=moment).arms.get((named.round, named.arm))) is not None
        ):
            candidate = arm.state
        return LaidSpan.at_cut(start, cut, candidate, self.read(parent, RESOLVED_RUN, moment=moment))

    def read_standing_budget(self, hop: CycleHop) -> StandingBudgetRecord:
        """Read live by the book at each send, so a running change binds its next one."""
        return self.read(hop, STANDING_BUDGET)

    def claimer(self, hop: CycleHop) -> str | None:
        """The job whose claim of *hop*'s cycle the account's book filed last: its holder while in
        flight (`holders.py::holder_of`)."""
        return self._charges.claimer(self.ledger(hop))

    def claim(self, hop: CycleHop, job_id: str) -> Hold | None:
        """*job_id*'s claim of *hop*'s cycle at its latest bound on the account's book, held or
        not: what its run's line claimed of its campaign's ceiling."""
        return money_on(self._charges.path).of_subject("cycle", self._charges.held_on(self.ledger(hop)), job_id)

    def read_ceiling(self, campaign_id: str) -> Hold | None:
        """The campaign's ceiling, which every cycle of it reads, off the account's book: found by
        its directory, since an L4 inner tree's campaign ids repeat on its owner's book."""
        return money_on(self._charges.path).of_subject(
            "campaign", self._charges.held_on(self.campaign_root_dir(campaign_id))
        )

    def read_campaign_ceiling(self, campaign: Campaign) -> Budget:
        """The money axes its ceiling names; none names none."""
        ceiling = self.read_ceiling(campaign.campaign_id)
        return Budget() if ceiling is None else ceiling.bound

    def campaign_cycle(self, hop: CycleHop) -> CampaignCycle:
        return CampaignCycle(self.campaign(hop.campaign_id), hop.cycle_id)

    def armed_budget(self, at: CampaignCycle) -> Budget:
        """The axes an operator named: the campaign's money and its cycle's own."""
        return self.read_campaign_ceiling(at.campaign).over(self.read_standing_budget(at.hop).budget)

    def run_limits(self, at: CampaignCycle, *, offset: int | None = None) -> RunLimits | None:
        """The cycle's fold to *offset*, its campaign's ceiling laid over; ``None`` before its first wiring."""
        moment = None if offset is None else Moment(self.ledger(at.hop), offset)
        folded = self.read(at.hop, RUN_LIMITS, moment=moment)
        if folded is None:
            return None
        return folded.model_copy(update={"budget": folded.budget.over(self.read_campaign_ceiling(at.campaign))})

    def write_resolved_run(
        self,
        hop: CycleHop,
        read: PipelineRead,
        *,
        experiment: dict[str, Any] | None,
        panel_moved: bool,
        standing_refusal: Refusal | None,
        model_floors: dict[str, NodeCall],
    ) -> None:
        """Appended whenever this launch resolves other than the chain holds: its own roster, whether it moved off
        the standing one, or what the standing roster refused (`Session.record_resolved_run`); the chain's first
        roster stands (`STANDING_ROSTER`; the readout says either at INIT's exit)."""
        last = self.read(hop, RESOLVED_RUN)
        record = ResolvedRunRecord(
            read=read,
            experiment=experiment,
            model_floors=model_floors,
            panel_moved=panel_moved,
            standing_refusal=standing_refusal,
        )
        if last is None or last.model_dump(exclude={"timestamp"}) != record.model_dump(exclude={"timestamp"}):
            self.append(hop, record)

    def write_optimized_surface(self, hop: CycleHop, leaves: Sequence[ValueLeaf]) -> None:
        by_delivery: dict[str, list[ValueLeaf]] = {}
        for leaf in leaves:
            by_delivery.setdefault(leaf.delivery, []).append(leaf)
        lines = [
            "What this cycle optimizes: its axes, derived at run init from the pipeline's value tree.",
            "The values they hold are this cycle's resolved_run record. A may-not-arrive channel",
            "reaches the model only if it opens the artifact carrying the value.",
        ]
        for delivery in sorted(by_delivery):
            group = by_delivery[delivery]
            caveat = " · may-not-arrive" if group[0].may_not_arrive else ""
            lines += ["", f"{delivery} — {group[0].visibility}{caveat}"]
            lines += [f"  {leaf.path} ({leaf.kind}){'' if leaf.mutable else ' PINNED'}" for leaf in group]
        lines.append("")
        write_text(self.layout(hop).optimized_surface, "\n".join(lines))
