import asyncio
import os
import threading
from collections.abc import AsyncGenerator, AsyncIterator
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import Field
from pydantic_core import to_json

from promptpotter.application.caller import Caller
from promptpotter.application.exhibit import exhibit_stores, read_stores
from promptpotter.application.hierarchy_listing import account_version, store_version
from promptpotter.application.hierarchy_subtree import subtree_cycle
from promptpotter.application.jobs.machine_status import machine_version
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import resolved
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard, served_dashboard
from promptpotter.application.views.render.export import ExportFiles, ExportProvenance, export_files
from promptpotter.config.settings import APP_VERSION
from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject, encode_cycle_path
from promptpotter.domain.cycle_state import DASHBOARD
from promptpotter.domain.dashboard_rows import ServedArm
from promptpotter.domain.export import ExportTier
from promptpotter.domain.hierarchy import HierarchySteps
from promptpotter.domain.projection_envelope import ProjectionEnvelope
from promptpotter.domain.round import Election, Round
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.landed import landing_of
from promptpotter.infrastructure.projections.event_stream import CycleLedgerTail
from promptpotter.infrastructure.store.dataset_access import definition_names, definition_version
from promptpotter.infrastructure.store.family_ray_queries import (
    RayCursor,
    build_family_ray,
    decode_ray_cursor,
    ray_validator_parts,
)
from promptpotter.infrastructure.store.io import make_dirs
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.lineage_queries import FamilyCycle, iter_family_cycles
from promptpotter.infrastructure.store.read_model import Moment, round_audits
from promptpotter.infrastructure.store.stores import Stores, inner_tree, resolve_cycle_path
from promptpotter.shared.errors import BadRequestError, NotFoundError

_TAIL_POLL_INTERVAL_S = 0.5
_FEED_TICK_S = 2.0


@dataclass(frozen=True)
class ViewedCycle:
    """``stores`` is the LEAF's own — an inner tree's at depth — so every read below is the plain one."""

    stores: Stores
    # The whole address from the caller's own tree, which `stores` — the leaf's — cannot give back.
    path: CyclePath
    dir: Path

    @property
    def hop(self) -> CycleHop:
        return self.path[-1]

    def moment(self, at: int | None) -> Moment | None:
        return None if at is None else Moment(CycleLayout(self.dir).ledger, at)


def _not_found(hop: CycleHop) -> NotFoundError:
    return NotFoundError(f"Cycle '{hop.campaign_id}/{hop.cycle_id}' not found")


def view_cycle(stores: Stores, path: CyclePath) -> ViewedCycle:
    """404 where no such cycle stands — never the warming answer of one still at check-in."""
    leaf_stores, leaf = resolve_cycle_path(stores, path)
    cycle_dir = cycle_dir_for(leaf_stores.base_dir, leaf)
    if not cycle_dir.is_dir():
        raise _not_found(leaf)
    return ViewedCycle(leaf_stores, path, cycle_dir)


def round_audit(cycle: ViewedCycle, round_num: int) -> RoundAudit | None:
    """``None`` where the ledger holds none: a round still open, or one that ran no optimizer call."""
    [audit] = round_audits(cycle.dir, [round_num])
    return audit


class RoundView(StrictModel):
    """One round as a surface reads it, filed or not yet (`unfiled`): its arms and its verdict."""

    round: int
    election: Election | None
    candidates: list[ServedArm] = Field(description="The round's own arms: filed in rank order, else as announced.")
    headline: ArmReading | None = Field(description="The arm the round ENDED on (`election.ended_on`), read.")
    unfiled: bool = Field(description="No file holds it yet: its arms stream in, with no election or headline.")


def _closed(stores: Stores, at: CampaignCycle, round_num: int, *, moment: Moment | None) -> Round | None:
    evaluator = resolved(stores, at.campaign.root_cycle).evaluator
    return closed_round(stores, at.hop, round_num, evaluator, moment=moment)


def served_round(stores: Stores, hop: CycleHop, round_num: int, *, moment: Moment | None) -> RoundView | None:
    # One series: a round no file holds yet (the dashboard's `unfiled`) is the fold's, merged here.
    state = stores.campaigns.read(hop, DASHBOARD, moment=moment)
    if state is not None and state.unfiled() == round_num:
        return RoundView(
            round=round_num, election=None, candidates=[*state.current_round.candidates], headline=None, unfiled=True
        )
    campaign = stores.campaigns.campaign(hop.campaign_id)
    closed = _closed(stores, CampaignCycle(campaign, hop.cycle_id), round_num, moment=moment)
    if closed is None:
        return None
    return RoundView(
        round=closed.round,
        election=closed.election,
        candidates=[
            ServedArm.of(row.reading, closed.arms[row.reading.arm.key], row.rank)
            for row in closed.ranked()
            if row.reading.role.is_proposal
        ],
        headline=closed.headline,
        unfiled=False,
    )


def export_cycle(stores: Stores, path: CyclePath, tier: ExportTier) -> ExportFiles:
    """Every surface's export: the served tree, the served dashboard and ``export.json``, read once."""
    cycle = view_cycle(stores, path)
    hop = cycle.hop
    campaign = cycle.stores.campaigns.campaign(hop.campaign_id)
    dash = served_dashboard(cycle.stores, hop)
    # A cycle that declared no wiring yet has no arm, so no count needs its unit.
    unit: MeasuredUnit = "sample"
    offset = None
    if not isinstance(dash, WarmingDashboard):
        unit, offset = dash.measured_unit, dash.at_offset
    entry = subtree_cycle(stores, path)
    standing = entry.facts.standing
    selection = None if standing is None else standing.selection
    closed = (
        None
        if selection is None
        else _closed(cycle.stores, CampaignCycle(campaign, hop.cycle_id), selection.round, moment=None)
    )
    arm = None if closed is None or selection is None else closed.arms.get(selection.key)
    models = {} if arm is None else arm.individual.pipeline_params.models
    no_export = "this cycle has none: it is written when the cycle ends with a round closed"
    export = cycle.stores.campaigns.read_export(hop)
    return export_files(
        tier,
        entry,
        ExportProvenance(
            tool_version=APP_VERSION,
            campaign_id=hop.campaign_id,
            cycle_id=hop.cycle_id,
            dataset_name=campaign.dataset_name,
            dataset_hash=campaign.declaration.spec.dataset_hash,
            treatment=cycle.stores.campaigns.standing_rounds(hop, moment=None).treatment,
            models=models,
            ledger_offset=offset,
        ),
        unit=unit,
        export=export,
        no_export=no_export,
    )


def write_export(files: ExportFiles, root: Path) -> None:
    """The CLI's `--out`: a file a person names is no run data, so it follows their umask, not 0600."""
    for rel, text in files.files.items():
        make_dirs((root / rel).parent)
        (root / rel).write_bytes(text.encode("utf-8"))


async def _signed_ticks(caller: Caller, every_s: float) -> AsyncIterator[None]:
    """A stream's ticks while its caller stands: each re-reads the carrier it opened on, so a
    revoke, a logout or an expiry ends the stream within one tick."""
    while await asyncio.to_thread(caller.still_signed):
        yield
        await asyncio.sleep(every_s)


class CycleFrame(ProjectionEnvelope):
    """A cycle tail's frame: a snapshot's `payload` is the served dashboard; a record frame's is null."""

    address: str = Field(description="The address of the cycle whose stream it is.")
    payload: ServedDashboard | WarmingDashboard | None


def _batch(tail: CycleLedgerTail, cycle: ViewedCycle) -> list[CycleFrame]:
    """The tail's next batch under the landing the root stands in now. A snapshot names the head its tail met, and the
    dashboard, read after it, holds at least that head: a line landing between the two is in the dashboard and is the
    tail's next frame too, a re-ask, never a line missed."""
    address = Subject.of(cycle.path).address
    return [
        CycleFrame(
            **dict(frame),
            address=address,
            payload=served_dashboard(cycle.stores, cycle.hop) if frame.kind == "stream_snapshot" else None,
        )
        for frame in tail.read_new(landing_of(cycle.stores.jobs_dir))
    ]


async def cycle_event_frames(
    caller: Caller, cycle: ViewedCycle, since: int | None, landing: str | None
) -> AsyncGenerator[CycleFrame]:
    """With no cursor, or one of another landing, a snapshot first; with one of the root's landing, the lines past it."""
    tail = CycleLedgerTail(cycle.dir, cycle.hop.cycle_id, filable(cycle.stores.identity), since, landing)
    for frame in await asyncio.to_thread(_batch, tail, cycle):
        yield frame
    async for _ in _signed_ticks(caller, _TAIL_POLL_INTERVAL_S):
        if not await asyncio.to_thread(_still_reads, caller, cycle):
            return
        for frame in await asyncio.to_thread(_batch, tail, cycle):
            yield frame


def _still_reads(caller: Caller, cycle: ViewedCycle) -> bool:
    """The caller still reads this cycle from the tenant it opened on (`exhibit.py::read_stores`):
    a follower whose "Try & learn" went off reads its own, where the exhibit is not found."""
    root = read_stores(caller.stores, cycle.path[0].campaign_id)
    return root.tenant_id == cycle.stores.tenant_id


class FrameStamp(StrictModel):
    """What every frame of a stream carries beside its body: an `EventSource` reads no header."""

    contract: str = Field(description="The served contract (`X-Served-Contract`), compared as a fetch's answer is.")


class StampedEnvelope(CycleFrame, FrameStamp):
    """A cycle tail's frame as the stream serves it."""


async def stamped_frames(frames: AsyncIterator[StrictModel], contract: str) -> AsyncIterator[str]:
    """Each frame as a stream serves it: its body and the contract its door serves, written as every
    fetch's answer is (a NaN is `null`: a browser's `JSON.parse` refuses `NaN`)."""
    stamp = FrameStamp(contract=contract).model_dump()
    async for frame in frames:
        yield to_json(frame.model_dump(mode="json") | stamp, inf_nan_mode="null").decode()


# A read names its subject, by prefix, and answers the versions it stood on: taken before its body,
# so a frame re-asks only the reads that stood on another (`webapp/lib/read-cache.ts`).
FEED_SUBJECT_HEADER = "X-Feed-Subject"
FEED_VERSIONS_HEADER = "X-Feed-Versions"
_STORE = "store:"
# The host's exhibit a follower reads: every hop path holds `::`, so no store's subject is it.
_EXHIBIT = f"{_STORE}exhibit"


# This process's name, which a version and every validator it answers carry: a restart counts afresh.
SERVING_PROCESS = os.urandom(8).hex()


class FeedVersion(FrozenModel):
    """Only moves forward: `n` is its owner's count of moves at the subject's last, so a subject a walk finds again
    resumes past every version it was served; another `process` is a restart, never older."""

    process: str
    n: int


class FeedFrame(StrictModel):
    """One subject moved: re-ask every read that names it. A hint, never the body."""

    subject: str = Field(description="`account`, `machine`, or `store:` and a store's hops.")
    version: FeedVersion


class StampedFeedFrame(FeedFrame, FrameStamp):
    """A feed frame as the stream serves it."""


type _Reader = tuple[CommandKind, ...]


@dataclass
class _Owned:
    """One owner's count of moves, and each subject of it the last read found, per reader (the kinds it files, which its
    reads' offers stand on), at its stats and `n`: one no read finds any more leaves. A reader's first read counts past
    every move, so a grant moves its versions. Its subjects are stat'ed and counted under its own lock, so one write
    moves a subject once for each reader; each store's inner trees are kept at the version they were found at, so an
    unmoved store is never walked. A follower's count holds the exhibit it reads beside its own stores."""

    moves: int = 0
    held: dict[tuple[_Reader, str], tuple[tuple[object, ...], int]] = field(default_factory=dict)
    trees: dict[str, tuple[tuple[object, ...], list[Stores]]] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def stores_found(self, stores: Stores, named: str) -> dict[str, tuple[object, ...]]:
        """Each store subject *named* covers, at its stats; one deleted under the read is gone,
        never a raise: the command whose ack reads it was already filed."""
        subject = f"{_STORE}{encode_cycle_path(stores.campaigns.inside)}"
        try:
            stats = store_version(stores)
            if (kept := self.trees.get(subject)) is None or kept[0] != stats:
                hops = stores.campaigns.cycle_hops()
                kept = self.trees[subject] = (stats, [inner_tree(stores, (hop,)) for hop in hops])
        except FileNotFoundError, NotFoundError:
            self.trees.pop(subject, None)
            return {}
        found = {subject: stats} if subject.startswith(named) else {}
        for inner in kept[1]:
            if inner.base_dir.is_dir():
                found |= self.stores_found(inner, named)
        return found

    def counted(self, reader: _Reader, named: str, found: dict[str, tuple[object, ...]]) -> dict[str, FeedVersion]:
        mine = [s for r, s in self.held if r == reader]
        for gone in [s for s in mine if s.startswith(named) and s not in found]:
            del self.held[reader, gone]
        for subject, stats in found.items():
            if (was := self.held.get((reader, subject))) is None or was[0] != stats:
                self.moves += 1
                self.held[reader, subject] = (stats, self.moves)
        return {s: FeedVersion(process=SERVING_PROCESS, n=self.held[reader, s][1]) for s in found}


# Keyed by what owns a subject (the account's store; the registry and the account's limit for
# `machine`), so every reader of it shares one count.
_OWNED: dict[str, _Owned] = {}


def _offered_definitions(stores: Stores) -> tuple[object, ...]:
    """Each definition the account is offered, its own then the install's, at its files' stats: an authored tier has no
    writer, so a hand edit moves no stamp, and the listing that offers one no campaign names stands on `account`."""
    if not stores.holds_account:
        return ()
    install = stores.root.install_datasets_root
    names = {*stores.tenant_datasets.list_slugs(), *(definition_names(install) if install.is_dir() else ())}
    return tuple(definition_version(stores, name) for name in sorted(names))


def feed_versions(stores: Stores, jobs: JobRegistry, named: str = "") -> dict[str, FeedVersion]:
    """Each subject *named* covers, by prefix (every one by default), at its version, counted from
    its writers' stamps, never a walk, per the kinds its reader files."""
    owner, reader = str(stores.base_dir), filable(stores.identity)
    versions: dict[str, FeedVersion] = {}
    stored = named.startswith(_STORE) or _STORE.startswith(named)
    if stored or "account".startswith(named):
        owned = _OWNED.setdefault(owner, _Owned())
        with owned.lock:
            found = owned.stores_found(stores, named) if stored else {}
            if _EXHIBIT.startswith(named) and (exhibit := exhibit_stores(stores)) is not None:
                found[_EXHIBIT] = store_version(exhibit)
            if "account".startswith(named):
                found["account"] = (*account_version(stores), *_offered_definitions(stores))
            versions |= owned.counted(reader, named, found)
    if "machine".startswith(named):
        machined = _OWNED.setdefault(f"{jobs.jobs_dir}\x1f{owner}", _Owned())
        with machined.lock:
            versions |= machined.counted(reader, named, {"machine": machine_version(jobs)})
    return versions


def feed_versions_said(stores: Stores, jobs: JobRegistry, named: str = "") -> str:
    """What a read stands on: each subject one of *named*'s `,`-joined prefixes covers."""
    stood = {s: v for prefix in named.split(",") for s, v in feed_versions(stores, jobs, prefix).items()}
    return to_json(stood).decode()


def feed_moves_said(stores: Stores, jobs: JobRegistry, stood: dict[str, FeedVersion]) -> str:
    """What a command's write moved past *stood*, its versions before it (`read-cache.ts::reached`)."""
    moved = feed_versions(stores, jobs)
    return to_json({s: v for s, v in moved.items() if stood.get(s) != v}).decode()


async def feed_frames(caller: Caller) -> AsyncIterator[FeedFrame]:
    """Every subject once, then each move: the server writes every ledger, so it says what moved."""
    sent: dict[str, FeedVersion] = {}
    async for _ in _signed_ticks(caller, _FEED_TICK_S):
        moved = await asyncio.to_thread(feed_versions, caller.stores, caller.jobs)
        for subject, version in moved.items():
            if sent.get(subject) != version:
                sent[subject] = version
                yield FeedFrame(subject=subject, version=version)


@dataclass(frozen=True)
class FamilyRay:
    """Opened, not yet read: a matching ``validator`` lets the caller skip the ledger reads."""

    cycles: list[FamilyCycle]
    limit: int
    before: str | None
    cursor: RayCursor | None

    @property
    def validator(self) -> tuple[object, ...]:
        return ray_validator_parts(self.cycles, limit=self.limit, before=self.before)

    def window(self) -> HierarchySteps:
        return build_family_ray(self.cycles, limit=self.limit, before=self.cursor)


def open_family_ray(stores: Stores, path: CyclePath, *, limit: int, before: str | None) -> FamilyRay:
    """``before`` is a prior window's ``cursor_prev``; a mangled one is refused, never read as the head."""
    try:
        cursor = decode_ray_cursor(before)
    except ValueError as exc:
        raise BadRequestError(str(exc)) from exc
    cycles = iter_family_cycles(stores, path)
    leaf = cycles[0].path[-1]
    if not cycle_dir_for(cycles[0].store.base_dir, leaf).is_dir():
        raise _not_found(leaf)
    return FamilyRay(cycles, limit, before, cursor)
