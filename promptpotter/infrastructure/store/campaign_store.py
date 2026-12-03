from __future__ import annotations

import logging
import os
import secrets
from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager
from itertools import groupby
from pathlib import Path, PurePosixPath
from typing import Any, Unpack

from pydantic import BaseModel

from promptpotter.domain.campaign import (
    Campaign,
    CampaignCycle,
    CampaignEdit,
    Group,
    LifecycleFilter,
)
from promptpotter.domain.campaign_config import LaidSpan
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_index import CycleIndex
from promptpotter.domain.cycle_line import CHAIN, CYCLE, Line, each_last, last
from promptpotter.domain.cycle_paths import (
    CycleDir,
    CycleHop,
    CyclePath,
    Subject,
    WorkspaceDir,
)
from promptpotter.domain.cycle_state import (
    ARM_ACTS,
    CAMPAIGN_REPLAYS_METERED,
    CYCLE_FACTS,
    CYCLE_HOLDS,
    CYCLE_INDEX,
    CYCLE_REPLAYS_METERED,
    OWN_ROUNDS,
    RESOLVED_RUN,
    RUN_LIMITS,
    STANDING_ROSTER,
    STANDING_ROUNDS,
    CycleHolds,
    CycleState,
    LedgerSpend,
    SpentSpan,
    StandingRounds,
    moves_index,
    spans_spend,
)
from promptpotter.domain.dashboard_rows import RunLimits
from promptpotter.domain.export import PromptExport, parse_prompt_export
from promptpotter.domain.money_fold import Money
from promptpotter.domain.phases import ProducerState, RunState, StopReason
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.error import ErrorRecord
from promptpotter.domain.records.lineage import (
    ArmAct,
    ArmActRecord,
    CycleMintedRecord,
    CycleSupersededRecord,
)
from promptpotter.domain.records.money import Hold, StandingBudgetRecord, claim_id
from promptpotter.domain.records.rounds import RoundEnteredRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.records.run_wiring import (
    PipelineRead,
    ResolvedRunRecord,
    ScoringLockedRecord,
)
from promptpotter.domain.spend import NOTHING_METERED, Budget, CeilingMeter
from promptpotter.domain.value_tree import ValueLeaf
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.holders import CycleHolder, holder_of
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.producer_lock import cycle_held, pass_held
from promptpotter.infrastructure.projections.live_dashboard import DashboardCheckout
from promptpotter.infrastructure.run_state import derive_run_state
from promptpotter.infrastructure.store.account_spend import workspace_bank
from promptpotter.infrastructure.store.account_trail import bank_before_removal
from promptpotter.infrastructure.store.command_log import CommandLog, Controls
from promptpotter.infrastructure.store.io import (
    claim_dir,
    make_dirs,
    rmtree_robust,
    take_lock,
    write_json,
    write_lock,
    write_lock_name,
    write_text,
)
from promptpotter.infrastructure.store.layout import (
    CampaignLayout,
    CycleLayout,
    SandboxOwner,
    campaign_cycle_dirs,
    campaign_root_dir_for,
    campaigns_root_dir_for,
    cycle_dir_for,
    cycle_ledgers,
    dataset_id_prefix,
    dataset_of_campaign_id,
    group_path,
    sandbox_owner_rows,
)
from promptpotter.infrastructure.store.read_model import (
    LedgerIndex,
    Moment,
    Projection,
    money_on,
    read_file,
    read_line,
    successor_of,
    supersede_line,
)
from promptpotter.infrastructure.store.session_pointer import (
    clear_active_pointer,
    read_active_pointer,
    swap_pointer,
)
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import (
    BadRequestError,
    ConflictError,
    FileKind,
    FileUnreadableError,
    NotFoundError,
)

logger = logging.getLogger(__name__)


class CycleIndexProjection(Projection):
    """`index.json`'s one writer: *hop*'s index (`CampaignStore.load`), rewritten at each record
    that moves it, its chain read at each, since a fork's mint is what lays its prefix."""

    derives = "index.json"

    def __init__(self, store: CampaignStore, hop: CycleHop) -> None:
        self._store, self._hop = store, hop

    def feed(self, record: CycleRecord) -> None:
        index = self._store.load(self._hop, moment=None) if moves_index(record) else None
        if index is not None:
            write_json(self._store.layout(self._hop).manifest, index.model_dump(mode="json"))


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
        # The account's, shared by every sandbox under it: what was asked, of every subject.
        self._commands = commands
        # The account's, shared alike: each campaign's ceiling and each claim of a cycle.
        self._charges = charges
        # The L4 sandbox chain this store sits in, outermost first: ``()`` is the account's own.
        self.inside = inside
        # The one campaign a follower's account reads (`account.py::Account.reaches`); a
        # sandbox's inner ids are content-addressed, so it narrows the account's own level alone.
        self._reaches = None if inside else reaches

    def _reached(self, campaign_id: str) -> bool:
        return self._reaches is None or campaign_id == self._reaches

    @property
    def workspace(self) -> WorkspaceDir:
        return self._base_dir

    @property
    def inner(self) -> bool:
        """An L4 inner run's sandbox: every cycle under it answers every run verb for itself."""
        return bool(self.inside)

    def in_sandbox(self, sandbox: Path, owner: SandboxOwner) -> CampaignStore:
        """This account's store inside *owner*'s inner *sandbox*, a sibling of the tenant tree."""
        return CampaignStore(
            WorkspaceDir(sandbox / self._base_dir.name),
            self._jobs_dir,
            self._commands,
            self._charges,
            (*self.inside, owner.hop),
        )

    def subject(self, hop: CycleHop) -> Subject:
        return Subject.of((*self.inside, hop))

    def inbox(self, hop: CycleHop) -> Controls:
        return self._commands.book().controls(self.subject(hop))

    def run_state(self, hop: CycleHop, *, own_job: str | None = None) -> RunState:
        cycle_dir, inbox = self.cycle_dir(hop), self.inbox(hop)
        state = derive_run_state(cycle_dir, inbox, self._jobs_dir, own_job=own_job)
        return state._replace(inner=self.inner, runs_on=successor_of(self.cycle_dir(hop)))

    def void_inbox(self, hop: CycleHop, *, sparing: str | None = None) -> None:
        """A run boundary: what the cycle's loop was asked and never took stands no more, less
        what stands for the hold *sparing* names (a launch's own)."""
        detail = "run boundary" if sparing is None else "the launch"
        self._commands.void(self.subject(hop), f"{detail} of {hop.cycle_id}", sparing=sparing)

    def declare_stop(
        self, hop: CycleHop, stop: RunPhaseRecord, *, error: ErrorRecord | None = None
    ) -> None:
        """THE stop of a cycle, its run's own included: its ending, then its run boundary."""
        # Error first, so no reader finds the ending without it.
        self.append(hop, *([] if error is None else [error]), stop)
        self.void_inbox(hop)

    def declare_ended(self, hop: CycleHop, reason: StopReason) -> bool:
        """Ends a minted cycle no producer holds on *reason*, where it has not ended; a vanished
        producer's only where its run is still owed, read under the lock (a pause since stands)."""
        layout = self.layout(hop)
        lock = layout.producer_lock

        def ends(*, own_hold: bool) -> bool:
            facts = self.read(hop, CYCLE_FACTS, moment=None)
            if facts.minted is None or facts.ended is not None:
                return False
            if reason is not StopReason.PRODUCER_VANISHED:
                return True
            run = derive_run_state(layout.cycle_dir, Controls(), self._jobs_dir, own_hold=own_hold)
            return run.producer.state is ProducerState.SILENT

        # A held cycle's producer declares its own stop; asked first, so no caller waits out a live
        # hold, and the whole scan is read before the lock, so a resume never waits it out.
        if producer_lock.held(lock) or not ends(own_hold=False) or not producer_lock.take(lock):
            return False
        try:
            # Asked again off the index the first read built: only the lines since are parsed.
            if not ends(own_hold=True):
                return False
            self.declare_stop(hop, RunPhaseRecord.stop(reason))
            return True
        finally:
            producer_lock.release(lock)

    def mark_superseded(self, hop: CycleHop, successor_cycle_id: str) -> bool:
        # The relation always lands; the ending only where none stands, or it replaces why it ended.
        self.append(hop, CycleSupersededRecord(successor_cycle_id=successor_cycle_id))
        return self.declare_ended(hop, StopReason.REBASED)

    def mark_producer_vanished(self, hop: CycleHop) -> bool:
        """A cycle whose producer went with its run owed (`ProducerState.SILENT`) ends
        PRODUCER_VANISHED, at its run boundary."""
        return self.run_state(hop).producer.state is ProducerState.SILENT and self.declare_ended(
            hop, StopReason.PRODUCER_VANISHED
        )

    def campaign_root_dir(self, campaign_id: str) -> Path:
        return campaign_root_dir_for(self._base_dir, campaign_id)

    def claim_campaign_id(self, dataset_name: str) -> str:
        """A mint's first write: drawn again until it takes a campaign dir exclusively and names no
        deleted campaign nor one the account's charges name, which outlive every landing's wipe."""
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
        at = (
            self.campaign_root_dir(hop.campaign_id)
            if line.over.of_campaign
            else self.cycle_dir(hop)
        )
        return read_line(at, line, moment=moment)

    def append(self, hop: CycleHop, *records: CycleRecord) -> int | None:
        """*hop*'s, a run's own declarations included, through `ledger.py::append_record`: each
        record lands under a one-shot hold of the cycle's `index.json` (and, for a run phase, its
        `dashboard.json`), joining a run's in this process."""
        cycle_dir = CycleDir(self.cycle_dir(hop))
        phase = any(isinstance(record, RunPhaseRecord) for record in records)
        return append_record(
            *records,
            on=cycle_dir,
            projecting=(
                CycleIndexProjection(self, hop),
                *((DashboardCheckout(cycle_dir),) if phase else ()),
            ),
        )

    def _read_declared[M: (Campaign, Group)](self, path: Path, model: type[M]) -> M | None:
        return read_file(path, model.model_validate_json, FileKind.MANIFEST)

    def load_campaign(self, campaign_id: str) -> Campaign | None:
        """Its tombstone IS the delete: a delete torn after it reads deleted, whatever the manifest
        says."""
        if not self._reached(campaign_id):
            return None
        campaign = self._read_declared(self._manifest_path(campaign_id), Campaign)
        if campaign is None or not workspace_bank(self._base_dir).deleted(campaign_id):
            return campaign
        return campaign.model_copy(update={"lifecycle_status": "deleted"})

    def campaign(self, campaign_id: str) -> Campaign:
        """THE read of a campaign a caller acts on. The tenant directory is the owner: another
        account's campaign is in another directory, so it is NOT FOUND, never forbidden."""
        if (campaign := self.load_campaign(campaign_id)) is None:
            raise NotFoundError(f"campaign not found: {campaign_id}")
        return campaign

    def cycle_hops(self) -> list[CycleHop]:
        root = campaigns_root_dir_for(self._base_dir)
        dirs = root.iterdir() if root.is_dir() else ()
        ids = sorted(p.name for p in dirs if p.is_dir() and self._reached(p.name))
        return [hop for campaign_id in ids for hop in self.campaign_cycle_hops(campaign_id)]

    def iter_campaign_dirs(self) -> list[Path]:
        """Archived included: archiving must not free daily spend-cap budget."""
        root = campaigns_root_dir_for(self._base_dir)
        if not root.exists():
            return []
        return sorted(
            p
            for p in root.iterdir()
            if self._reached(p.name) and CampaignLayout(p).manifest.is_file()
        )

    def campaign_cycle_dirs(self, campaign_id: str) -> list[Path]:
        return campaign_cycle_dirs(self.campaign_root_dir(campaign_id))

    def campaign_cycle_hops(self, campaign_id: str) -> list[CycleHop]:
        return [
            CycleHop(campaign_id=campaign_id, cycle_id=d.name)
            for d in self.campaign_cycle_dirs(campaign_id)
        ]

    def metered_spend(self, campaign_id: str, meter: CeilingMeter) -> Budget:
        """Each bill filed under the campaign, a deleted cycle's too (`Money.filed`); each cycle's
        OWN replays once (a fork's prefix is its parent's), and what a deleted cycle's metered."""
        root = self.campaign_root_dir(campaign_id)
        bank = workspace_bank(self._base_dir)
        counted = self._billed_metered(root, meter).plus(
            bank.replays_metered.get((campaign_id, meter), NOTHING_METERED)
        )
        if bank.deleted(campaign_id):
            return counted
        return read_line(root, CAMPAIGN_REPLAYS_METERED)[meter].plus(counted)

    def cycle_metered(self, hop: CycleHop, meter: CeilingMeter) -> Budget:
        billed = self._billed_metered(self.ledger(hop), meter)
        return billed.plus(self.read(hop, CYCLE_REPLAYS_METERED)[meter])

    def _billed_metered(self, root: Path, meter: CeilingMeter) -> Budget:
        """What the bills filed under *root* meter, its L4 inner runs' by their spawner."""
        held = self._charges.held_on(root)
        return money_on(self._charges.path).filings_under(held).metered[meter]

    def spend(
        self, hop: CycleHop, line: Line[Money, list[SpentSpan]], *, moment: Moment | None = None
    ) -> LedgerSpend:
        """*line*'s spend at *hop*, each send priced by its bill on the account's charges, read
        after the ledger: a send's bill is booked before its line lands."""
        spans = self.read(hop, line, moment=moment)
        return spans_spend(spans, money_on(self._charges.path))

    def iter_cycle_ledgers(self) -> list[Path]:
        return [ledger for at in self.iter_campaign_dirs() for ledger in cycle_ledgers(at)]

    def create_campaign(self, campaign: Campaign) -> Path:
        """Never over one it holds: a second root would orphan every line banked under the first."""
        path = self._manifest_path(campaign.campaign_id)
        if path.exists():
            raise ConflictError(
                f"campaign {campaign.campaign_id} exists; a mint never re-roots it",
                code="campaign_exists",
            )
        make_dirs(path.parent)
        write_json(path, campaign.model_dump(mode="json"))
        return path

    def load_group(self, group_id: str) -> Group | None:
        return self._read_declared(group_path(self._base_dir, group_id), Group)

    @contextmanager
    def group_held(self, group_id: str) -> Iterator[Group | None]:
        """The standing group, held against every other act on *group_id* for the block: what one
        act pays toward, declares and mints under it, no other plans past. Never waited on, since
        the block pays: a second act is refused before its first paid call."""
        path = group_path(self._base_dir, group_id)
        lock = take_lock(path.with_name(write_lock_name(path.name)), wait_s=0)
        if lock is None:
            raise ConflictError(
                f"another act is minting arms of head-to-head {group_id}; nothing was minted, so "
                "retry once it ends",
                code="head_to_head_busy",
            )
        try:
            yield self.load_group(group_id)
        finally:
            lock.release()

    def declare_group(self, group: Group) -> None:
        write_json(group_path(self._base_dir, group.group_id), group.model_dump(mode="json"))

    def update_campaign(self, campaign_id: str, **changes: Unpack[CampaignEdit]) -> None:
        """Read and replaced under the manifest's write lock: a label rename racing an archive
        loses neither."""
        path = self._manifest_path(campaign_id)
        with write_lock(path):
            write_json(
                path, self.campaign(campaign_id).model_copy(update=changes).model_dump(mode="json")
            )

    def list_campaign_ids(self) -> list[str]:
        return sorted(p.name for p in self.iter_campaign_dirs())

    def dataset_names(self, campaign_ids: Iterable[str] | None = None) -> list[str]:
        """Each dataset a campaign here (of *campaign_ids*, where named) names, read off the ids:
        no manifest is loaded."""
        held = self.list_campaign_ids() if campaign_ids is None else campaign_ids
        return sorted({dataset_of_campaign_id(cid) for cid in held})

    def list_campaigns(
        self,
        dataset_name: str | None = None,
        *,
        lifecycle: LifecycleFilter = "active",
    ) -> list[Campaign]:
        out: list[Campaign] = []
        for cid in self.list_campaign_ids():
            # A survey: one manifest this build cannot read must not hide the account's others.
            try:
                campaign = self.load_campaign(cid)
            except FileUnreadableError as exc:
                logger.warning("%s", exc)
                continue
            if campaign is None:
                continue
            if dataset_name and campaign.dataset_name != dataset_name:
                continue
            if lifecycle != "all" and campaign.lifecycle_status != lifecycle:
                continue
            out.append(campaign)
        return out

    def run_held_cycles(self) -> list[CycleHop]:
        """Each cycle a run's process holds (its producer lock, no pass's): lock probes alone, no
        ledger read, since a follower polls it."""
        return [
            hop
            for hop in self.cycle_hops()
            if cycle_held(cycle_dir := self.cycle_dir(hop)) and not pass_held(cycle_dir)
        ]

    def _release_pointer(self, campaign_id: str) -> None:
        """No cycle of *campaign_id* is taken: its command asked under `opening.py::destroying`."""
        active = read_active_pointer(self._base_dir)
        if active is not None and active.campaign_id == campaign_id:
            clear_active_pointer(self._base_dir)

    def archive_campaign(self, campaign_id: str) -> bool:
        if self.load_campaign(campaign_id) is None:
            return False
        self._release_pointer(campaign_id)
        self.update_campaign(campaign_id, lifecycle_status="archived")
        return True

    def unarchive_campaign(self, campaign_id: str) -> bool:
        campaign = self.load_campaign(campaign_id)
        # Never a `deleted` one: its spend is already banked, so what it spent next reaches no ledger.
        if campaign is None or campaign.lifecycle_status != "archived":
            return False
        self.update_campaign(campaign_id, lifecycle_status="active")
        return True

    def _bank(
        self,
        store: CampaignStore,
        hops: list[CycleHop],
        *,
        subject: Subject,
        replays_metered: dict[CeilingMeter, Budget],
    ) -> None:
        bank_before_removal(
            workspace=self._base_dir,
            ledgers={hop: store.ledger(hop) for hop in hops},
            subject=subject,
            replays_metered=replays_metered,
        )

    def _campaign_metered_bank(self, campaign_id: str) -> None:
        # What its rows' replays metered, never the banked part: that is a tombstone already.
        self._bank(
            self,
            self.campaign_cycle_hops(campaign_id),
            subject=Subject(campaign_id),
            replays_metered=read_line(
                self.campaign_root_dir(campaign_id), CAMPAIGN_REPLAYS_METERED
            ),
        )

    def delete_campaign(
        self,
        campaign_id: str,
        *,
        keep_results: bool,
        inner_sandbox_root: Path | None = None,
    ) -> bool:
        """Its spend banked, its pointer and sandboxes gone, then its tree; a keepsake's tree stays
        for its owner to strip (`data_root.py::strip_to_keepsake`)."""
        campaign_dir = self.campaign_root_dir(campaign_id)
        if not campaign_dir.is_dir():
            return False
        # A keepsake keeps its manifest, so one this build cannot read refuses before the bank.
        # With no manifest nothing lists it deleted, and its rows would count beside the bank.
        keepsake = keep_results and self.load_campaign(campaign_id) is not None
        self._release_pointer(campaign_id)
        self._campaign_metered_bank(campaign_id)
        # Before the tree goes, keyed by owner: a retry of a delete torn anywhere finds them all.
        if inner_sandbox_root is not None:
            for sandbox, owner in sandbox_owner_rows(inner_sandbox_root):
                if isinstance(owner, SandboxOwner) and (owner.tenant_id, owner.campaign_id) == (
                    self._base_dir.name,
                    campaign_id,
                ):
                    self.delete_inner_sandbox(sandbox, owner=owner)
        if not keepsake:
            rmtree_robust(campaign_dir)
        return True

    def delete_inner_sandbox(self, sandbox: Path, *, owner: SandboxOwner) -> None:
        """Each inner campaign banked inside *owner*, the cycle whose sandbox it is: inner ids are
        content-addressed and repeat across sandboxes. Metered nothing of the outer ceiling: its
        bills are filed on the outer's ledger (`Hold.spawned`), and the outer's replays line folded
        every inner replay, which its delete banked."""
        if not sandbox.exists():
            return
        inner = self.in_sandbox(sandbox, owner)
        for campaign_id, hops in groupby(inner.cycle_hops(), key=lambda hop: hop.campaign_id):
            self._bank(
                inner,
                list(hops),
                subject=Subject(campaign_id, inside=(owner.hop,)),
                replays_metered=CAMPAIGN_REPLAYS_METERED.start(),
            )
        rmtree_robust(sandbox)

    def load(self, hop: CycleHop, *, moment: Moment | None) -> CycleIndex | None:
        return self.read(hop, CYCLE_INDEX, moment=moment)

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

    def arm_acts(self, campaign_id: str) -> list[ArmAct]:
        """Off every cycle of the campaign: the arm is the campaign, whichever line an act ran on."""
        return read_line(self.campaign_root_dir(campaign_id), ARM_ACTS)

    def standing_rounds(self, hop: CycleHop, *, moment: Moment | None) -> StandingRounds:
        return self.read(hop, STANDING_ROUNDS, moment=moment)

    def rewind_enters(self, hop: CycleHop, after_round: int) -> int:
        if not self.ledger(hop).exists():
            raise NotFoundError(f"cycle {hop.cycle_id!r} has no ledger on disk")
        last = self.standing_rounds(hop, moment=None).last_closed
        if last is None or after_round > last:
            held = "none" if last is None else f"0..{last}"
            raise BadRequestError(
                f"round {after_round} is not one the ledger completed: its completed rounds are "
                f"{held}",
                next_acts=(NextAct(kind=CommandKind.START_RUN),),
            )
        return after_round + 1

    def rewind_to_round(self, hop: CycleHop, after_round: int) -> None:
        entered = self.rewind_enters(hop, after_round)
        self.append(hop, RoundEnteredRecord(round=entered, rewound=True))

    def write_export(self, hop: CycleHop, export: PromptExport) -> None:
        """`bench/export.py::ExportProjection` writes it off the ledger as the run drains."""
        write_text(self.layout(hop).export, export.to_json())

    def read_export(self, hop: CycleHop) -> PromptExport | None:
        """An export this build does not read is refused as one, by its path."""
        return read_file(
            self.layout(hop).export, lambda raw: parse_prompt_export(raw.decode()), FileKind.EXPORT
        )

    def line(self, hop: CycleHop, *, moment: Moment | None = None) -> list[CycleHop]:
        """The supersede chain from *hop*; *moment* walks it as it stood then."""
        line = supersede_line(self.cycle_dir(hop), moment)
        return [CycleHop(campaign_id=hop.campaign_id, cycle_id=d.name) for d in line]

    def line_to(self, hop: CycleHop) -> list[CycleHop]:
        """The supersede chain ending at *hop*, oldest first: `line` walked back."""
        out = [hop]
        while (index := self.load(out[0], moment=None)) is not None and (
            parent := index.parent_cycle_id
        ) is not None:
            up = CycleHop(campaign_id=hop.campaign_id, cycle_id=parent)
            if successor_of(self.cycle_dir(up)) != out[0].cycle_id:
                break
            out.insert(0, up)
        return out

    def live_cycle(self, hop: CycleHop, *, moment: Moment | None = None) -> CycleHop:
        return self.line(hop, moment=moment)[-1]

    def holder(self, hop: CycleHop) -> CycleHolder | None:
        return holder_of(self._jobs_dir, self.cycle_dir(hop))

    def campaign_cycles(self, campaign_id: str | None = None) -> list[tuple[CycleHop, CycleIndex]]:
        """Each cycle (of *campaign_id*, where named) whose ledger folds to an index."""
        hops = self.cycle_hops() if campaign_id is None else self.campaign_cycle_hops(campaign_id)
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
        """*hop*'s root's stub forks, never the active cycle; which of them a run or a pass holds
        is the application's to ask (`opening.py::deletable_stubs`)."""
        root_id = self.campaign(hop.campaign_id).root_cycle_id
        active = read_active_pointer(self._base_dir)
        return [
            fork
            for fork, index in self.campaign_cycles(hop.campaign_id)
            if index.parent_cycle_id == root_id
            and fork != active
            and self._stub_deletion_blocked(fork) is None
        ]

    def try_delete_stub_cycle(self, hop: CycleHop) -> tuple[bool, str]:
        blocked = self._stub_deletion_blocked(hop)
        if blocked is not None:
            return False, blocked
        cycle_dir = self.cycle_dir(hop)
        # After the refusal, before the rmtree: an origin-scored stub already paid for round 0.
        self._bank(
            self,
            [hop],
            subject=Subject(hop.campaign_id, hop.cycle_id),
            replays_metered=self.read(hop, CYCLE_REPLAYS_METERED),
        )
        rmtree_robust(cycle_dir)
        return True, ""

    def cleanup_stub_fork_if_empty(self, hop: CycleHop) -> tuple[bool, str]:
        """An active stub hands the pointer to the parent its mint names; one cut from another tree
        names no cycle here, so the pointer is cleared."""
        workspace = self.workspace
        index = self.load(hop, moment=None)
        parent_cycle_id = None if index is None else index.parent_cycle_id
        parent = (
            None
            if parent_cycle_id is None
            else CycleHop(campaign_id=hop.campaign_id, cycle_id=parent_cycle_id)
        )
        was_active = swap_pointer(workspace, hop, parent)
        try:
            deleted, reason = self.try_delete_stub_cycle(hop)
        except (OSError, FileUnreadableError) as exc:
            logger.warning("Stub cleanup raised for %s: %s", hop.cycle_id, exc)
            if was_active:
                swap_pointer(workspace, parent, hop)
            return False, str(exc)
        if not deleted and was_active:
            swap_pointer(workspace, parent, hop)
            logger.info(
                "Stub cleanup skipped for %s (%s); active pointer restored", hop.cycle_id, reason
            )
        elif deleted:
            logger.info("Stub fork cleaned up: %s (parent=%s)", hop.cycle_id, parent_cycle_id)
        return deleted, reason

    def last[R: CycleRecord](self, hop: CycleHop, record: type[R]) -> R | None:
        """The chain's last *record*, or the cycle's OWN where the record says a fork never inherits it."""
        return self.read(hop, last(record, CHAIN if record.forks_inherit else CYCLE))

    def read_laid_spans(self, hop: CycleHop) -> list[LaidSpan]:
        """One per ledger of *hop*'s chain, its root's first: a child's lays over its parent's."""
        minted = self.read(hop, each_last(CycleMintedRecord, CHAIN))
        locks = self.read(hop, each_last(ScoringLockedRecord, CHAIN))
        return [
            LaidSpan(start=None if record is None else record.start, scoring_lock=lock)
            for record, lock in zip(minted, locks, strict=True)
        ]

    def read_standing_budget(self, hop: CycleHop) -> StandingBudgetRecord:
        """Read live by the book at each send, so a running change binds its next one."""
        return LedgerIndex.of(self.ledger(hop)).live(CycleState).standing_budget

    def holds(self, hop: CycleHop) -> CycleHolds:
        return self.read(hop, CYCLE_HOLDS)

    def file_holder(self, hop: CycleHop, job_id: str) -> None:
        """THE job holding *hop*'s cycle, filed on its ledger unless it holds it already."""
        held = self.holds(hop).holder
        if held is None or held.hold_id != job_id:
            self.append(hop, Hold.holder(job_id))

    def cycle_claim(self, hop: CycleHop, job_id: str, share: Budget) -> Hold:
        """*job_id*'s claim of *hop*'s cycle at *share*, the line the account's book files it as."""
        return Hold.claim(job_id, self._charges.held_on(self.ledger(hop)), share)

    def claim(self, hop: CycleHop, job_id: str) -> Hold | None:
        """*job_id*'s claim of *hop*'s cycle at its latest bound on the account's book, held or
        not: what its run's line claimed of its campaign's ceiling."""
        claimed = claim_id(job_id, self._charges.held_on(self.ledger(hop)))
        return money_on(self._charges.path).holds.get(claimed)

    def ceiling_of(self, campaign_id: str) -> str:
        """The hold a campaign that still stands files its ceiling as (`Hold.ceiling`), under the
        admission gate every destroyer takes."""
        return self._charges.held_on(self.campaign_root_dir(self.campaign(campaign_id).campaign_id))

    def read_ceiling(self, campaign_id: str) -> Hold | None:
        """The campaign's ceiling, which every cycle of it reads, off the account's book: keyed by
        its directory, since an L4 sandbox's campaign ids repeat on its owner's book."""
        root = self._charges.held_on(self.campaign_root_dir(campaign_id))
        return money_on(self._charges.path).holds.get(root)

    def read_campaign_ceiling(self, campaign: Campaign) -> Budget:
        """The money axes its ceiling names; none names none."""
        ceiling = self.read_ceiling(campaign.campaign_id)
        return Budget() if ceiling is None else ceiling.bound

    def campaign_cycle(self, hop: CycleHop) -> CampaignCycle:
        return CampaignCycle(self.campaign(hop.campaign_id), hop.cycle_id)

    def armed_budget(self, at: CampaignCycle) -> Budget:
        """The axes an operator named: the campaign's money and its cycle's own."""
        return self.read_campaign_ceiling(at.campaign).over(
            self.read_standing_budget(at.hop).budget
        )

    def run_limits(self, at: CampaignCycle, *, offset: int | None = None) -> RunLimits | None:
        """The cycle's fold to *offset*, its campaign's ceiling laid over; ``None`` before its first
        wiring."""
        moment = None if offset is None else Moment(self.ledger(at.hop), offset)
        folded = self.read(at.hop, RUN_LIMITS, moment=moment)
        if folded is None:
            return None
        return folded.model_copy(
            update={"budget": folded.budget.over(self.read_campaign_ceiling(at.campaign))}
        )

    def write_resolved_run(
        self,
        hop: CycleHop,
        read: PipelineRead,
        *,
        experiment: BaseModel | None,
        model_floors: dict[str, dict[str, Any]],
    ) -> None:
        """Appended whenever this launch resolves other than the chain holds: a moved panel is
        banked as such, the landed roster standing (the readout says it at INIT's exit)."""
        doc = None if experiment is None else experiment.model_dump(mode="json", exclude_unset=True)
        standing = self.read(hop, STANDING_ROSTER)
        held = None if standing is None else standing.experiment
        record = ResolvedRunRecord(
            read=read,
            experiment=doc if held is None else held,
            model_floors=model_floors,
            moved_panel=doc if held is not None and doc not in (None, held) else None,
        )
        last = self.read(hop, RESOLVED_RUN)
        if last is None or last.model_dump(exclude={"timestamp"}) != record.model_dump(
            exclude={"timestamp"}
        ):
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
            lines += [
                f"  {leaf.path} ({leaf.kind}){'' if leaf.mutable else ' PINNED'}" for leaf in group
            ]
        lines.append("")
        write_text(self.layout(hop).optimized_surface, "\n".join(lines))
