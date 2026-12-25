import asyncio
import os
import threading
import time
from collections.abc import AsyncGenerator, AsyncIterator
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import Field
from pydantic_core import to_json

from promptpotter.application.caller import Caller
from promptpotter.application.exhibit import exhibit_marks, exhibit_stores, read_stores
from promptpotter.application.hierarchy_listing import (
    FoldedLogs,
    account_version,
    machine_version,
    store_logs,
    store_subject,
    store_version,
)
from promptpotter.application.hierarchy_subtree import subtree_cycle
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
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject
from promptpotter.domain.cycle_state import DASHBOARD
from promptpotter.domain.dashboard_rows import ServedArm
from promptpotter.domain.export import ExportTier
from promptpotter.domain.hierarchy import HierarchySteps
from promptpotter.domain.projection_envelope import ProjectionEnvelope
from promptpotter.domain.round import Election, Round
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.projections.event_stream import CycleLedgerTail
from promptpotter.infrastructure.store.family_ray_queries import RayCursor, build_family_ray, decode_ray_cursor
from promptpotter.infrastructure.store.io import Listening, make_dirs
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.lineage_queries import Family, iter_family_cycles
from promptpotter.infrastructure.store.read_model import Moment, round_audits
from promptpotter.infrastructure.store.stores import Stores, inner_tree, resolve_cycle_path
from promptpotter.shared.errors import BadRequestError, FileUnreadableError, NotFoundError

# The least between two feed sends: a run that writes without pause moves each subject once per floor.
_FEED_FLOOR_S = 2.0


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
    evaluator = resolved(stores, at).evaluator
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


class CycleFrame(ProjectionEnvelope):
    """A cycle's line on the feed: a snapshot's `payload` is the served dashboard; a record frame's is null."""

    address: str = Field(description="The address of the cycle whose line it is.")
    payload: ServedDashboard | WarmingDashboard | None


class FrameStamp(StrictModel):
    """What every frame of a stream carries beside its body: an `EventSource` reads no header."""

    contract: str = Field(description="The served contract (`X-Served-Contract`), compared as a fetch's answer is.")


class StampedEnvelope(CycleFrame, FrameStamp):
    """A cycle's line as the stream serves it."""


async def stamped_frames(frames: AsyncIterator[StrictModel], contract: str) -> AsyncIterator[str]:
    """Each frame as a stream serves it: its body and the contract its door serves, written as every
    fetch's answer is (a NaN is `null`: a browser's `JSON.parse` refuses `NaN`)."""
    stamp = FrameStamp(contract=contract).model_dump()
    async for frame in frames:
        yield to_json(frame.model_dump(mode="json") | stamp, inf_nan_mode="null").decode()


# Each subject an answer folded, at a version taken before it folded, so a frame re-asks only the reads that stood
# behind it (`webapp/lib/read-cache.ts`); on a command's ack, each its write moved.
FEED_VERSIONS_HEADER = "X-Feed-Versions"


# This process's name, which a version and every validator it answers carry: a restart counts afresh.
SERVING_PROCESS = os.urandom(8).hex()


class FeedVersion(FrozenModel):
    """Only moves forward: `n` is its owner's count of moves at the subject's last, so a subject a walk finds again
    resumes past every version it was served; another `process` is a restart, never older."""

    process: str
    n: int


class FeedFrame(StrictModel):
    """One subject moved: re-ask every read whose answer names it. A hint, never the body."""

    subject: str = Field(description="An opaque name, which an answer's versions are keyed by (`X-Feed-Versions`).")
    version: FeedVersion


class StampedFeedFrame(FeedFrame, FrameStamp):
    """A feed frame as the stream serves it."""


type _Reader = tuple[CommandKind, ...]


@dataclass
class _Owned:
    """One account's count of moves over every subject its reads may fold, the machine's beside its own, so one `n` says
    all a page was told; and each the last read found, per reader (the kinds it files, which its reads' offers stand
    on), at its stats and `n`: one no read finds any more leaves. A reader's first read counts past
    every move, so a grant moves its versions. Its subjects are stat'ed and counted under its own lock, so one write
    moves a subject once for each reader; each store's inner trees are kept at the version they were found at, so an
    unmoved store is never walked. A follower's count holds the exhibit it reads, and its inner trees, beside its own."""

    moves: int = 0
    held: dict[tuple[_Reader, str], tuple[tuple[object, ...], int]] = field(default_factory=dict)
    trees: dict[str, tuple[tuple[object, ...], list[Stores]]] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def stores_found(self, stores: Stores) -> tuple[dict[str, tuple[object, ...]], list[FoldedLogs]]:
        """The store's subject and each inner tree's under it, at its stats, and what each folded; one deleted under
        the read is gone, never a raise (the command whose ack reads it was already filed), its logs still heard."""
        subject = store_subject(stores)
        try:
            folded = store_version(stores)
            stats = folded.version
            if (kept := self.trees.get(subject)) is None or kept[0] != stats:
                hops = stores.campaigns.cycle_hops()
                kept = self.trees[subject] = (stats, [inner_tree(stores, (hop,)) for hop in hops])
        except FileNotFoundError, NotFoundError:
            self.trees.pop(subject, None)
            return {}, [store_logs(stores)]
        found, logs = {subject: stats}, [folded]
        for inner in kept[1]:
            # Heard where it would appear: a cell opens it long after its cycle was filed.
            logs.append(FoldedLogs((), marks=(inner.base_dir,)))
            if inner.base_dir.is_dir():
                below, named = self.stores_found(inner)
                found |= below
                logs += named
        return found, logs

    def counted(self, reader: _Reader, found: dict[str, tuple[object, ...]]) -> dict[str, FeedVersion]:
        for gone in [s for r, s in self.held if r == reader and s not in found]:
            del self.held[reader, gone]
        for subject, stats in found.items():
            if (was := self.held.get((reader, subject))) is None or was[0] != stats:
                self.moves += 1
                self.held[reader, subject] = (stats, self.moves)
        return {s: FeedVersion(process=SERVING_PROCESS, n=self.held[reader, s][1]) for s in found}


# Keyed by the registry and the account's store, so every reader of the account shares one count.
_OWNED: dict[str, _Owned] = {}


def feed_versions(stores: Stores, jobs: JobRegistry) -> dict[str, FeedVersion]:
    """Each subject the caller's reads may fold, by its name (`FoldedLogs.subjects`), at its version, counted from
    its writers' stamps, per the kinds its reader files."""
    return _feed_read(stores, jobs)[0]


def _feed_read(stores: Stores, jobs: JobRegistry) -> tuple[dict[str, FeedVersion], FoldedLogs]:
    """`feed_versions`, and what they folded, with what turns the exhibit on or off for the caller."""
    reader, owned = filable(stores.identity), _OWNED.setdefault(f"{jobs.jobs_dir}\x1f{stores.base_dir}", _Owned())
    with owned.lock:
        found, logs = owned.stores_found(stores)
        if (exhibit := exhibit_stores(stores)) is not None:
            shown, named = owned.stores_found(exhibit)
            found |= shown
            logs += named
        for own in (account_version(stores), machine_version(jobs)):
            found |= dict.fromkeys(own.subjects, own.version)
            logs.append(own)
        versions = owned.counted(reader, found)
    return versions, FoldedLogs.of((*logs, FoldedLogs((), marks=exhibit_marks(stores))))


def versions_said(versions: dict[str, FeedVersion]) -> str:
    """`FEED_VERSIONS_HEADER`'s one spelling."""
    return to_json(versions).decode()


def feed_moves_said(stores: Stores, jobs: JobRegistry, stood: dict[str, FeedVersion]) -> str:
    """What a command's write moved past *stood*, its versions before it (`read-cache.ts::reached`)."""
    return versions_said({s: v for s, v in feed_versions(stores, jobs).items() if stood.get(s) != v})


@dataclass
class _Page:
    """What one page is told at each wake: every subject moved past the version it *stood* on, `_FEED_FLOOR_S` apart at
    least, and the lines of the cycle at *path* past its *since*, as they land."""

    caller: Caller
    path: CyclePath | None
    since: int | None
    stood: FeedVersion | None
    tail: tuple[ViewedCycle, CycleLedgerTail] | None = None
    folded: FoldedLogs = field(default_factory=lambda: FoldedLogs(()))
    due: float = 0.0

    def read(self) -> tuple[list[FeedFrame | CycleFrame], FoldedLogs] | None:
        """The next frames and what moves them; ``None`` once the caller's sign-in, heard as the logs are, no longer
        stands: a revoke, a logout, an expiry."""
        if (stands := self.caller.still_signed()) is None:
            return None
        lines, moves = self._lines(), self._moves()
        marks = stands.files if self.tail is None else (*stands.files, CycleLayout(self.tail[0].dir).ledger)
        wakes = FoldedLogs((), marks=marks, until=stands.until)
        floor = FoldedLogs((), until=self.due if self.due > time.time() else None)
        return [*lines, *moves], FoldedLogs.of((self.folded, wakes, floor))

    def _lines(self) -> list[CycleFrame]:
        """The cycle is found anew at each wake. One the caller does not read (not minted yet, deleted, an exhibit it
        follows no more), or that no longer loads, has no lines and leaves the moves standing: its own reads, which a
        move re-asks, say why, and the write that brings it back wakes the page. A snapshot names the head its tail met,
        and the dashboard, read after it, holds at least that head: a line landing between the two is in the dashboard
        and is the tail's next frame too, a re-ask, never a line missed."""
        if self.path is None:
            return []
        try:
            cycle = view_cycle(read_stores(self.caller.stores, self.path[0].campaign_id), self.path)
            if self.tail is None or self.tail[0].dir != cycle.dir:
                kinds = filable(cycle.stores.identity)
                self.tail = cycle, CycleLedgerTail(cycle.dir, cycle.hop.cycle_id, kinds, self.since)
                self.since = None
            address = Subject.of(cycle.path).address
            return [
                CycleFrame(
                    **dict(line),
                    address=address,
                    payload=served_dashboard(cycle.stores, cycle.hop) if line.kind == "stream_snapshot" else None,
                )
                for line in self.tail[1].read_new()
            ]
        except NotFoundError, FileUnreadableError:
            self.tail = None
            return []

    def _moves(self) -> list[FeedFrame]:
        """In the order they were counted, so the last one a page read is its cursor over them all."""
        if (now := time.time()) < self.due:
            return []
        versions, self.folded = _feed_read(self.caller.stores, self.caller.jobs)
        stood = self.stood
        moved = sorted(
            (
                FeedFrame(subject=subject, version=version)
                for subject, version in versions.items()
                if stood is None or version.process != stood.process or version.n > stood.n
            ),
            key=lambda frame: frame.version.n,
        )
        if moved:
            self.stood, self.due = moved[-1].version, now + _FEED_FLOOR_S
        return moved


async def feed_frames(
    caller: Caller, path: CyclePath | None = None, *, since: int | None = None, stood: FeedVersion | None = None
) -> AsyncGenerator[FeedFrame | CycleFrame]:
    """A page's one stream (`_Page`): its frames now, then at each write to what they stand on and at the instant that
    moves with no write, never on a clock. A log first named is listened to and read again before the wait, so a write
    under the read is never missed."""
    page = _Page(caller, path, since, stood)
    heard: tuple[Path, ...] = ()
    with Listening() as wait:
        while (got := await asyncio.to_thread(page.read)) is not None:
            frames, folded = got
            for frame in frames:
                yield frame
            logs = folded.logs
            if not (unheard := set(logs).difference(heard)):
                await wait.rung(folded.until)
            try:
                wait.listen(*logs)
            except FileNotFoundError:
                # A definition's directory outside the data root went: the next read names what stands.
                if unheard:
                    raise
                logs, page.due = (), 0.0
            heard = logs


@dataclass(frozen=True)
class FamilyRay:
    """Opened, not yet read: its ledgers unmoved, the caller skips the read."""

    family: Family
    limit: int
    cursor: RayCursor | None

    @property
    def folds(self) -> FoldedLogs:
        """Each cycle's ledger, a deep window's as the head's: immutability would bet against a backdated append."""
        cycles = self.family.cycles
        return FoldedLogs(
            tuple({store_subject(cycle.store): None for cycle in cycles}),
            files=tuple(cycle.store.campaigns.ledger(cycle.path[-1]) for cycle in cycles),
        )

    def window(self) -> HierarchySteps:
        return build_family_ray(self.family, limit=self.limit, before=self.cursor)


def open_family_ray(stores: Stores, path: CyclePath, *, limit: int, before: str | None) -> FamilyRay:
    """``before`` is a prior window's ``cursor_prev``; a mangled one is refused, never read as the head."""
    try:
        cursor = decode_ray_cursor(before)
    except ValueError as exc:
        raise BadRequestError(str(exc)) from exc
    family = iter_family_cycles(stores, path)
    leaf = family.cycles[0].path[-1]
    if not cycle_dir_for(family.cycles[0].store.base_dir, leaf).is_dir():
        raise _not_found(leaf)
    return FamilyRay(family, limit, cursor)
