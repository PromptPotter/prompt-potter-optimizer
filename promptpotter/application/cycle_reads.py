import asyncio
import contextlib
import os
import threading
import time
from collections.abc import AsyncGenerator, AsyncIterator, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple

from pydantic import Field
from pydantic_core import to_json

from promptpotter.application.bench.export import best_prompt
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import by_hand
from promptpotter.application.exhibit import exhibit_marks, exhibit_stores, read_stores
from promptpotter.application.hierarchy_listing import (
    FoldedLogs,
    StoreSubject,
    account_version,
    machine_version,
    money_version,
    store_subject,
    store_version,
)
from promptpotter.application.hierarchy_subtree import subtree_cycle
from promptpotter.application.pipeline_resolve import resolved
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard, arms_at, served_dashboard
from promptpotter.application.views.render.export import ExportFile, ExportProvenance, export_file
from promptpotter.config.settings import APP_VERSION
from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.arms import ArmState
from promptpotter.domain.change import change_text, changed_from
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject
from promptpotter.domain.dashboard_rows import ServedArm
from promptpotter.domain.export import ExportTier
from promptpotter.domain.hierarchy import HierarchySteps
from promptpotter.domain.projection_envelope import ProjectionEnvelope
from promptpotter.domain.round import Election
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.projections.event_stream import CycleLedgerTail
from promptpotter.infrastructure.store.family_ray_queries import RayCursor, build_family_ray, decode_ray_cursor
from promptpotter.infrastructure.store.io import Listening, _wake, make_dirs
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.lineage_queries import Family, iter_family_cycles
from promptpotter.infrastructure.store.read_model import round_audits
from promptpotter.infrastructure.store.stores import Stores, inner_tree, press_words, resolve_cycle_path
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


def _not_found(hop: CycleHop) -> NotFoundError:
    return NotFoundError(f"Cycle '{hop.address}' not found")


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


def served_round(stores: Stores, hop: CycleHop, round_num: int) -> RoundView | None:
    # One series: a round no file holds yet (the dashboard's `unfiled`) is the fold's, merged here.
    state, standing = stores.campaigns.state(hop, lambda s: (s.dashboard(), s.value()))
    at, arms, held = arms_at(stores, hop), standing.at(round_num).arms, standing.through(round_num)
    who = press_words(stores)

    def served(reading: ArmReading, arm: ArmState, rank: int | None) -> ServedArm:
        return ServedArm.of(at(reading.arm).address, reading, arm, rank, changed_from(arm, held, who))

    if state is not None and state.unfiled() == round_num:
        live = [c.reading for c in state.line if c.reading.arm.round == round_num]
        candidates = [served(r, arms[r.arm.key].state, None) for r in live]
        return RoundView(round=round_num, election=None, candidates=candidates, headline=None, unfiled=True)
    evaluator = resolved(stores, stores.campaigns.campaign_cycle(hop)).evaluator
    closed = closed_round(stores, hop, round_num, evaluator, moment=None)
    if closed is None:
        return None
    return RoundView(
        round=closed.round,
        election=closed.election,
        candidates=[
            served(row.reading, closed.arms[row.reading.arm.key], row.rank)
            for row in closed.ranked()
            if row.reading.role.is_proposal
        ],
        headline=closed.headline,
        unfiled=False,
    )


def export_cycle(stores: Stores, path: CyclePath, tier: ExportTier) -> ExportFile:
    """Every surface's export: the served tree, the served dashboard and ``export.json``, read once."""
    cycle = view_cycle(stores, path)
    hop = cycle.hop
    at = cycle.stores.campaigns.campaign_cycle(hop)
    dash = served_dashboard(cycle.stores, hop)
    # A cycle that declared no wiring yet has no arm, so no count needs its unit.
    unit: MeasuredUnit = "sample"
    offset, line = None, {}
    if not isinstance(dash, WarmingDashboard):
        unit, offset, line = dash.measured_unit, dash.at_offset, {c.address: c for c in dash.line}
    entry = subtree_cycle(stores, path)
    rounds = cycle.stores.campaigns.standing_rounds(hop, moment=None)
    crowned = max(rounds.crowns, default=None)
    export, answered, candidate = cycle.stores.campaigns.read_export(hop), "", ""
    if export is not None and tier in ("curl", "preset"):
        ran, candidate = resolved(cycle.stores, at), rounds.rounds[export.measurement.round].head.label
        answered = f"in {(n := len(ran.schema.active_steps))} step{'s' * (n != 1)} on {ran.connector.name}"
    return export_file(
        tier,
        entry,
        line,
        ExportProvenance(
            tool_version=APP_VERSION,
            campaign_id=hop.campaign_id,
            cycle_id=hop.cycle_id,
            dataset_name=at.campaign.dataset_name,
            dataset_hash=at.campaign.declaration.spec.dataset_hash,
            treatment=rounds.treatment,
            models={} if crowned is None else rounds.rounds[crowned].head.individual.pipeline_params.models,
            ledger_offset=offset,
            by_hand=next(by_hand(cycle.stores, hop, named=False)),
        ),
        unit=unit,
        export=export,
        prompt=best_prompt(cycle.stores, at, alone=True) if tier == "prompt" else None,
        answered=answered,
        candidate=candidate,
        changed={
            key: " · ".join(filter(None, [change_text(moved), *(x.written.said for x in moved[:1] if x.written)]))
            for n, held in rounds.held.items()
            for key, arm in held.arms.items()
            for moved in [changed_from(arm.state, rounds.through(n), press_words(cycle.stores, named=False))]
        },
    )


def write_export(export: ExportFile, root: Path) -> None:
    """The CLI's `--out`: a file a person names is no run data, so it follows their umask, not 0600."""
    make_dirs(root)
    (root / export.file).write_bytes(export.text.encode("utf-8"))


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
    """Only moves forward: `n` is its owner's count of moves at the subject's last; another `process` is a restart,
    never older."""

    process: str
    n: int


class FeedFrame(StrictModel):
    """One subject moved: re-ask every read whose answer names it. A hint, never the body."""

    subject: str = Field(description="An opaque name, which an answer's versions are keyed by (`X-Feed-Versions`).")
    version: FeedVersion


class StampedFeedFrame(FeedFrame, FrameStamp):
    """A feed frame as the stream serves it."""


type _Reader = tuple[CommandKind, ...]


class _Count(NamedTuple):
    """One count, begun *at*: each subject's stats as *found*, its version, and what they folded."""

    at: float
    found: dict[str, tuple[object, ...]]
    said: dict[str, FeedVersion]
    folded: FoldedLogs


@dataclass
class _Owned:
    """One account's count of moves over each subject its reads named, so one `n` says all a page was told; and per
    reader (the kinds it files) the last count. A reader's first is past every move, so a grant moves its versions; a
    subject first named moves none. Counted under its lock, one write moves a subject once for each reader."""

    moves: int = 0
    named: set[StoreSubject] = field(default_factory=set)
    held: dict[_Reader, _Count] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)


def _store_found(stores: Stores, exhibit: Stores | None, subject: StoreSubject) -> FoldedLogs:
    """One gone or not the caller's is a version of its own, so its page asks and meets the 404."""
    if (owner := exhibit if subject.exhibit else stores) is not None:
        with contextlib.suppress(FileNotFoundError, NotFoundError):
            return store_version(inner_tree(owner, subject.inside), subject.campaign_id)
    return FoldedLogs((subject,))


# Keyed by the account's store, so every reader of the account shares one count.
_OWNED: dict[Path, _Owned] = {}


def _owned(stores: Stores) -> tuple[_Owned, _Reader]:
    return _OWNED.setdefault(stores.base_dir, _Owned()), filable(stores.identity)


def stood_versions(stores: Stores) -> dict[str, FeedVersion]:
    """What a read says it stood on: the feed's last count, or a new one where that is past its floor. A count from
    before a write only has the read asked again, never passed over."""
    owned, reader = _owned(stores)
    last = owned.held.get(reader)
    return last.said if last and time.monotonic() - last.at < _FEED_FLOOR_S else feed_versions(stores)


def feed_versions(stores: Stores, named: Iterable[StoreSubject | str] = ()) -> dict[str, FeedVersion]:
    """Each subject the caller's reads named, *named* among them from now on, at its version, counted now."""
    owned, _ = _owned(stores)
    if new := {subject for subject in named if isinstance(subject, StoreSubject)} - owned.named:
        with owned.lock:
            owned.named |= new
        # Each page's stream hears their logs from here.
        _wake(None)
    return _feed_read(stores).said


def _feed_read(stores: Stores) -> _Count:
    """`feed_versions`' count: pages asking at once share the first begun after they asked."""
    (owned, reader), asked = _owned(stores), time.monotonic()
    with owned.lock:
        if (last := owned.held.get(reader)) is not None and last.at > asked:
            return last
        begun, exhibit = time.monotonic(), exhibit_stores(stores)
        owned.named |= {store_subject(one) for one in (stores, exhibit) if one is not None}
        logs = [_store_found(stores, exhibit, subject) for subject in owned.named]
        logs += account_version(stores), money_version(stores), machine_version(stores)
        found = {str(subject): log.version for log in logs for subject in log.subjects}
        was, said = ({}, {}) if last is None else (last.found, dict(last.said))
        for subject in (one for one in found if one not in was or was[one] != found[one]):
            owned.moves += last is None or subject in was
            said[subject] = FeedVersion(process=SERVING_PROCESS, n=owned.moves)
        folded = FoldedLogs.of((*logs, FoldedLogs((), marks=exhibit_marks(stores))))
        owned.held[reader] = count = _Count(begun, found, said, folded)
        return count


def versions_said(versions: dict[str, FeedVersion]) -> str:
    """`FEED_VERSIONS_HEADER`'s one spelling."""
    return to_json(versions).decode()


def feed_moves_said(stores: Stores, stood: dict[str, FeedVersion]) -> str:
    """What a command's write moved past *stood*, its versions before it (`read-cache.ts::reached`)."""
    return versions_said({s: v for s, v in feed_versions(stores).items() if stood.get(s) != v})


@dataclass
class _Page:
    """What one page is told at each wake: every subject moved past the version it *stood* on, `_FEED_FLOOR_S` apart at
    least and no write heard for them between, and the lines of the cycle at *path* past its *since*, as they land."""

    caller: Caller
    path: CyclePath | None
    since: int | None
    stood: FeedVersion | None
    tail: tuple[ViewedCycle, CycleLedgerTail] | None = None
    folded: FoldedLogs = field(default_factory=lambda: FoldedLogs(()))
    due: float = 0.0

    def read(self, *, rung: bool) -> tuple[list[FeedFrame | CycleFrame], FoldedLogs] | None:
        """The next frames and what moves them; ``None`` once the caller's sign-in, heard as the logs are, is gone."""
        if (stands := self.caller.still_signed()) is None:
            return None
        lines, moves = self._lines(), self._moves(rung=rung)
        marks = stands.files if self.tail is None else (*stands.files, CycleLayout(self.tail[0].dir).ledger)
        return [*lines, *moves], FoldedLogs.of((self.folded, FoldedLogs((), marks=marks, until=stands.until)))

    def _lines(self) -> list[CycleFrame]:
        """Found anew at each wake: a cycle the caller does not read (not minted yet, deleted, an exhibit it follows no
        more), or that no longer loads, has no lines and leaves the moves standing. A snapshot's dashboard is read after
        its head: a line landing between the two is in it and the next frame too, never missed."""
        if self.path is None:
            return []
        try:
            cycle = view_cycle(read_stores(self.caller.stores, self.path[0].campaign_id), self.path)
            if self.tail is None or self.tail[0].dir != cycle.dir:
                kinds = filable(cycle.stores.identity)
                self.tail = cycle, CycleLedgerTail(cycle.dir, cycle.path, kinds, self.since)
                self.since = None
            return [
                CycleFrame(
                    **dict(line) | {"activity": line.activity.worded(cycle.stores.campaigns.keys_said)},
                    address=Subject.of(cycle.path).address,
                    payload=served_dashboard(cycle.stores, cycle.hop) if line.kind == "stream_snapshot" else None,
                )
                for line in self.tail[1].read_new()
            ]
        except NotFoundError, FileUnreadableError:
            self.tail = None
            return []

    def _moves(self, *, rung: bool) -> list[FeedFrame]:
        """In the order they were counted, so the last one a page read is its cursor over them all. A write that moved
        none starts the floor too: another campaign's bill wakes every page."""
        if (now := time.time()) < self.due:
            return []
        count = _feed_read(self.caller.stores)
        moved = [
            FeedFrame(subject=subject, version=version)
            for subject, version in sorted(count.said.items(), key=lambda held: held[1].n)
            if self.stood is None or version.process != self.stood.process or version.n > self.stood.n
        ]
        self.due = now + _FEED_FLOOR_S if moved or (rung and not self.due) else 0.0
        self.folded = FoldedLogs((), until=self.due) if self.due else count.folded
        if moved:
            self.stood = moved[-1].version
        return moved


async def feed_frames(
    caller: Caller, path: CyclePath | None = None, *, since: int | None = None, stood: FeedVersion | None = None
) -> AsyncGenerator[FeedFrame | CycleFrame]:
    """A page's one stream (`_Page`), read at each write to what it stands on and at the instant that moves with none. A
    log first named is listened to and read again before the wait, so a write under the read is never missed."""
    page = _Page(caller, path, since, stood)
    heard: tuple[Path, ...] = ()
    unheard: set[Path] = set()
    with Listening() as wait:
        while (got := await asyncio.to_thread(page.read, rung=not unheard)) is not None:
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
        # An inner tree is named whole: any campaign of it is the family's.
        named = (store_subject(c.store, None if c.depth else c.path[-1].campaign_id) for c in cycles)
        return FoldedLogs(
            tuple(dict.fromkeys(named)), files=tuple(cycle.store.campaigns.ledger(cycle.path[-1]) for cycle in cycles)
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
