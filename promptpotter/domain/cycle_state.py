"""The folds of a cycle's ledger lines and the lines over them: pure, read through
`read_model.py::read_line`, which resolves each line's scope by its name."""

import copy
import sys
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Iterable, Mapping
from dataclasses import replace
from functools import partial
from itertools import pairwise
from operator import attrgetter, methodcaller
from typing import Any, ClassVar, NamedTuple, assert_never, cast, get_args

from promptpotter.domain.activity import ActivityAt
from promptpotter.domain.arms import ArmState, Cut, GeneMatch, Measured, Measuring, Proposed, Skipped
from promptpotter.domain.bench import BenchReading, BenchScore
from promptpotter.domain.campaign_config import LivesConfig
from promptpotter.domain.cycle_index import CycleIndex, IndexRound
from promptpotter.domain.cycle_line import (
    ASKED_CHAIN,
    CAMPAIGN,
    CAMPAIGN_WALKS,
    CHAIN,
    CYCLE,
    OWN_RECORD,
    SUPERSEDE_LINE,
    EachOf,
    LastOf,
    LedgerFold,
    Line,
    NamedSpan,
    RecordClasses,
    enclosing,
    last,
    line_concat,
    line_union,
)
from promptpotter.domain.cycle_result import WallClock
from promptpotter.domain.dashboard_fold import DashboardFold, LiveDashboard
from promptpotter.domain.dashboard_rows import RoundHealth, RunLimits
from promptpotter.domain.evaluator import role_ids
from promptpotter.domain.fitness_fold import ArmFold, FoldBasis
from promptpotter.domain.money_fold import Money, MoneyFold, filed, priced_by_round
from promptpotter.domain.narration import Narrated, NarratedRecord, Narration, on_enclosing_ray, row_basis
from promptpotter.domain.paired_reading import ArmKey, PairedReading, RoundArm
from promptpotter.domain.phase_acts import CellFormula, InitClosed, InitOpened
from promptpotter.domain.phases import CampaignPhase, StopReason
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.decision import DecisionRecord
from promptpotter.domain.records.lineage import (
    ArmAct,
    ArmActRecord,
    CycleFinalRecord,
    CycleMintedRecord,
    CycleSupersededRecord,
    GeneSourcesRecord,
    LaunchClockRecord,
    SpawnedBy,
    SpawnedRecord,
)
from promptpotter.domain.records.llm_calls import LLMCallProgressRecord, LLMCallRecord
from promptpotter.domain.records.money import PricedKeyRecord, SentPart, StandingBudgetRecord, TokenUsageRecord
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.passes import (
    BenchScoredRecord,
    CellBeatRecord,
    FoldBasisRecord,
    OriginBenchPairedRecord,
    PassGradedRecord,
    SampleScoredRecord,
)
from promptpotter.domain.records.provider import FlightRecord, ProviderEasedRecord, ProviderHoldRecord
from promptpotter.domain.records.rounds import (
    ArmRecord,
    LevelSeriesRecord,
    RoundClosedRecord,
    RoundEnteredRecord,
    RoundProposedRecord,
    RoundWarningRecord,
    line_standing,
)
from promptpotter.domain.records.run_phase import ArmsGate, Ended, ErrorRecord, Paused, PhaseRecord, RunPhaseRecord
from promptpotter.domain.records.run_wiring import (
    BenchOpenFold,
    EvaluatorBoundRecord,
    ResolvedRunRecord,
    RunWiringRecord,
)
from promptpotter.domain.round import Election
from promptpotter.domain.round_audit import NodeBlock, RoundAudit, build_node_block
from promptpotter.domain.ruler import LevelSeries
from promptpotter.domain.run_standing import LivesReading, RunStanding, stalls_left
from promptpotter.domain.scoring import CellSheet, RoleWord, WalkedCell
from promptpotter.domain.spend import spend_slot
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.domain.treatment import Treatment
from promptpotter.domain.verification import BenchPass, BenchPasses, VerificationPass, VerifyReading
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.measurement_context import MeasurementRole


class _RunLimitsFold:
    """The limits patched in order of arrival, ``None`` before the first wiring; the campaign's
    ceiling is on the account's book (`CampaignStore.read_ceiling`). ``standing`` is the patches
    alone, which no wiring resets: no record stands no axis, which the empty record says."""

    def __init__(self) -> None:
        self._held, self._wired = RunLimits(), False
        self.standing = StandingBudgetRecord()

    def feed(self, record: RunWiringRecord | StandingBudgetRecord) -> None:
        held = self._held
        if isinstance(record, RunWiringRecord):
            limits = record.optimizer_limits
            self._held = RunLimits(budget=record.budget, overshoot=held.overshoot, optimizer=limits)
            self._wired = True
            return
        self.standing = self.standing.over(record)
        over = record.overshoot if "overshoot" in record.model_fields_set else held.overshoot
        budget = held.budget.over(record.budget)
        self._held = RunLimits(budget=budget, overshoot=over, optimizer=held.optimizer)

    def value(self) -> RunLimits | None:
        return self._held if self._wired else None


class CycleFacts(NamedTuple):
    minted: CycleMintedRecord | None = None
    ended: Ended | None = None
    ended_at: str | None = None
    # The ending the standing launch retired; a pause or an ending of its own clears it.
    resumed_ending: StopReason | None = None
    final: CycleFinalRecord | None = None
    superseded_by: str | None = None
    # Every fork whose take superseded this cycle, a line taken back since included.
    taken_forks: frozenset[str] = frozenset()
    error: ErrorRecord | None = None
    spawned_by: SpawnedBy | None = None
    # The last bench a run declared: its close's, which carries the run's own word on its ending.
    bench: BenchScore | None = None
    updated_at: str = ""

    @property
    def stop_reason(self) -> StopReason | None:
        """The standing ending's; ``None`` while the cycle runs or stands paused."""
        return None if self.ended is None else self.ended.stop_reason


_CycleFact = (
    CycleMintedRecord
    | CycleFinalRecord
    | CycleSupersededRecord
    | ArmActRecord
    | SpawnedRecord
    | RunPhaseRecord
    | PhaseRecord
    | RoundClosedRecord
    | ErrorRecord
    | BenchScoredRecord
)
_LIMITS = (RunWiringRecord, StandingBudgetRecord)
_Audited = LLMCallRecord | RoundClosedRecord | RoundWarningRecord | RunPhaseRecord
_AUDITED: RecordClasses = get_args(_Audited)


def _init_formula(record: PhaseRecord) -> CellFormula | None:
    match record.act:
        case InitOpened(formula=formula) | InitClosed(formula=formula):
            return formula
    return None


_FACTS: RecordClasses = get_args(_CycleFact)


def _fact(held: CycleFacts, record: _CycleFact) -> CycleFacts:
    match record:
        case CycleMintedRecord():
            held = held._replace(minted=record)
        case RunPhaseRecord(state=Ended() as ended):
            held = held._replace(ended=ended, ended_at=record.timestamp, resumed_ending=None)
        case RunPhaseRecord():
            paused = isinstance(record.state, Paused)
            ending = held.stop_reason if held.ended is not None else held.resumed_ending
            held = held._replace(
                ended=None,
                ended_at=None,
                resumed_ending=None if paused else ending,
                final=None,
                # A fork's pause of its parent lands after the parent is named superseded.
                superseded_by=held.superseded_by if paused else None,
                error=None,
            )
        case ErrorRecord():
            held = held._replace(error=record)
        case CycleFinalRecord():
            held = held._replace(final=record)
        case CycleSupersededRecord():
            successor = record.successor_cycle_id
            held = held._replace(superseded_by=successor, taken_forks=held.taken_forks | {successor})
        case SpawnedRecord():
            held = held._replace(spawned_by=record.spawned_by)
        case BenchScoredRecord():
            held = held._replace(bench=record.bench)
        case ArmActRecord() | PhaseRecord() | RoundClosedRecord():
            pass
        case _:
            assert_never(record)
    return held


class StandingArm(NamedTuple):
    """One arm of one round as its records left it; ``fold`` is `Narration.fold`."""

    state: ArmState
    fold: ArmFold | None
    # Of its cells, those its race caught it up on (`Narration.caught`).
    caught: tuple[str, ...]
    # The live round's walk as its lines file it (`Narration.walked`): its rows, and the sample
    # ids its openers asked, in order; none once its round closes.
    rows: CellSheet
    asked: tuple[int, ...]


_Pass = tuple[int, str, MeasurementRole]


def _kept[V](held: Mapping[Any, V], keep: Callable[[int], bool]) -> dict[Any, V]:
    return {k: v for k, v in held.items() if keep(k if isinstance(k, int) else k[0])}


def _before[V](held: Mapping[Any, V], rnd: int | None) -> dict[Any, V]:
    return dict(held) if rnd is None else _kept(held, lambda n: n < rnd)


# The parts a rewind alone displaces: what was asked of a round stands past a plain re-entry.
_ASKED_PARTS = frozenset({"proposals", "submitted", "skipped", "reads"})


class StandingRounds(NamedTuple):
    # Each round's last close, `landed` at its offset.
    rounds: dict[int, RoundClosedRecord]
    proposals: dict[int, RoundProposedRecord]
    # The operator's answer at the arm gate, beside the drafts it answered and never over them.
    submitted: dict[int, RoundProposedRecord]
    # An individual is an arm of every round that walked it: ``(round, key)`` is the join.
    arms: dict[tuple[int, ArmKey], StandingArm]
    # Every pass no arm walks (a bench pass, an overlap top-up), its rows by the walk fill as an arm's.
    passes: dict[_Pass, CellSheet]
    # The δ scale's reading of the line at each close, banked beside it.
    series: dict[int, LevelSeries]
    # Keyed on the record's round STAMP, never ledger position: a round can close more than once.
    decisions: dict[int, list[DecisionRecord]]
    # The cells an operator's skip left a walk at, by ``(round, arm, walk)``: it stands as its
    # proposal does, past a re-entry.
    skipped: dict[tuple[int, ArmKey, int], int]
    # The ordinal each arm's next walk in its round opens on: one past the last its opener or a cell of it filed.
    walks: dict[tuple[int, ArmKey], int]
    # The open round's rows in the order its walks read them, which an ``arrival`` resume replays
    # (`turns.py::_ScoringPhase.filed_reads`): it stands past a re-entry, a leg that re-reads it extending it.
    reads: dict[int, list[tuple[ArmKey, int]]]
    # Each proposed arm's gene sources as its round's proposal filed them; no entry = none filed (unread).
    gene_sources: dict[tuple[int, ArmKey], list[GeneMatch]]
    # The treatment each round closed under: its launch's, kept as its first close filed it.
    treatments: dict[int, Treatment]
    # The closure id of the part each role read as the round closed, an earlier close's kept past a fork's cut.
    graded_under: dict[int, dict[RoleWord, str]]
    # The first round the chain entered: its root's, or on an own read, the ledger's own first.
    entered: int | None = None

    @classmethod
    def none(cls) -> StandingRounds:
        return cls._make((*({} for _ in cls._fields[:-1]), None))

    def displaced(self, entered: int | None, rewound: int | None) -> StandingRounds:
        parts: Iterable[tuple[str, Mapping[Any, Any]]] = zip(self._fields[:-1], self[:-1], strict=True)
        held = (_before(part, rewound if name in _ASKED_PARTS else entered) for name, part in parts)
        return StandingRounds._make((*held, self.entered))

    def walk(self, rnd: int, key: ArmKey) -> int:
        return self.walks.get((rnd, key), 0)

    def asked(self, rnd: int, key: ArmKey) -> tuple[int, ...]:
        """The sample ids *key*'s walks of *rnd* were asked so far, as their openers filed them."""
        return () if (arm := self.arms.get((rnd, key))) is None else arm.asked

    def file_walk(self, rnd: int, key: ArmKey, state: ArmState) -> None:
        """The walk *state* names is filed: the arm's next opens past it, and a skip stands on it alone."""
        if isinstance(state, Proposed):
            return
        self.walks[rnd, key] = state.walk + 1
        match state:
            case Cut(reason=Skipped(depth=depth)):
                self.skipped[rnd, key, state.walk] = depth
            case Cut() | Measured():
                self.skipped.pop((rnd, key, state.walk), None)

    def skip_at(self, rnd: int, key: ArmKey, walk: int) -> int | None:
        return self.skipped.get((rnd, key, walk))

    def walks_on(self, candidate_id: str) -> bool:
        """The round in flight has a walk of *candidate_id* open or to come: what a skip naming it cuts."""
        return any(
            key == candidate_id and rnd not in self.rounds and isinstance(arm.state, Proposed | Measuring)
            for (rnd, key), arm in self.arms.items()
            if not arm.state.invalid
        )

    def within(self, own: set[int], entered: int | None) -> StandingRounds:
        """The rounds in *own* alone: what one ledger of the chain ran or restated."""
        return StandingRounds._make((*(_kept(part, own.__contains__) for part in self[:-1]), entered))

    @property
    def last_closed(self) -> int | None:
        return max(self.rounds) if self.rounds else None

    def lives(self, config: LivesConfig | None) -> LivesReading | None:
        """The life bank the line leaves under the reader's *config*; ``None`` where none banks."""
        if config is None:
            return None
        line = [close for _, close in sorted(self.rounds.items())]
        return LivesReading(left=stalls_left(line, config.bank), cap=config.cap)

    @property
    def standing(self) -> RunStanding | None:
        """The line folded to its LATEST round, never to the last statement: what each close leaves."""
        return line_standing(self.rounds)

    @property
    def level_series(self) -> LevelSeries | None:
        # The run stands where its LATEST round's last statement says, whichever was stated last.
        return self.series.get(max(self.rounds)) if self.rounds else None

    @property
    def elections(self) -> dict[int, Election]:
        """Each close's: no entry = never elected; elected-and-crowned-nobody has no selected arm."""
        return {n: close.election for n, close in self.rounds.items()}

    @property
    def crowns(self) -> dict[int, ArmKey]:
        held = self.elections.items()
        return {n: key for n, election in held if (key := election.selected) is not None}

    @property
    def regraded(self) -> dict[int, list[RoleWord]]:
        """Each round closed with a role reading another part than the round before it, with those roles."""
        line = sorted(self.graded_under.items())
        parted = {n: [role for role in ids if ids[role] != was[role]] for (_, was), (n, ids) in pairwise(line)}
        return {n: roles for n, roles in parted.items() if roles}

    @property
    def treatment(self) -> Treatment | None:
        """The treatment the round that crowned the line's prompt closed under (`declared_selection`'s round)."""
        return self.treatments.get(max(self.crowns, default=-1))


def _walked_cell(scored: SampleScoredRecord) -> WalkedCell | None:
    return scored.result.address if scored.result.facts.sample_key else None


def _earliest(held: int | None, rnd: int | None) -> int | None:
    return min((n for n in (held, rnd) if n is not None), default=None)


_RoundStep = (
    CycleMintedRecord
    | RoundEnteredRecord
    | LevelSeriesRecord
    | DecisionRecord
    | RoundClosedRecord
    | RoundProposedRecord
    | ArmRecord
    | GeneSourcesRecord
    | SampleScoredRecord
    | FoldBasisRecord
    | RunPhaseRecord
    | ProviderHoldRecord
    | ProviderEasedRecord
)
_ROUND_STEPS: RecordClasses = get_args(_RoundStep)


class RayRow(NamedTuple):
    offset: int
    epoch: float
    ts: str
    row: Narrated
    # This ledger's previous step or heartbeat: what ends a silence, on this cycle or any after it.
    heard: float | None
    # The outer arm whose pass asked the launch it was written in, on a page an enclosing cycle's ray asked.
    host: RoundArm | None = None


class _Shared[T]:
    """An append-only run of values that a copy shares and never copies: each holder reads its own count of them, and
    one fed on past an end another holder fed past already keeps its own slice from there."""

    def __init__(self, run: list[T] | None = None, count: int = 0) -> None:
        self._run: list[T] = [] if run is None else run
        self._count = count

    def __deepcopy__(self, memo: dict[int, object]) -> _Shared[T]:
        return _Shared(self._run, self._count)

    def __len__(self) -> int:
        return self._count

    def __getitem__(self, at: int) -> T:
        return self._run[at]

    def append(self, value: T) -> None:
        if len(self._run) != self._count:
            self._run = self._run[: self._count]
        self._run.append(value)
        self._count += 1

    def span(self, start: int, stop: int) -> list[T]:
        return self._run[start:stop]


# What an enclosing cycle's ray shows of an inner one, worded by `CycleState.ray_page`: a provider hold is filed on
# its sender alone.
RAY_INNER_KINDS: frozenset[str] = frozenset(
    {"cycle_minted", "round_closed", "round_warning", "error", "provider_hold", "provider_eased"}
)


def _stamp(row: RayRow) -> tuple[float, float]:
    return row.epoch, row.offset


class _Ray:
    """The ray's rows of one ledger, whole and in `(epoch, offset)` order: every narrated line, and which of them an
    enclosing cycle's ray shows (the inner kinds). Its clock reads every line's stamp."""

    def __init__(self) -> None:
        self._rows: _Shared[RayRow] = _Shared()
        # Where each inner kind's row stands among them: a selection, never a second copy.
        self._inner: _Shared[int] = _Shared()
        # Each line's kind at its offset, none where no fold took the line (a blank one).
        self._kinds: _Shared[str | None] = _Shared()
        self._last_epoch: float | None = None
        self._last_ts = ""
        self._heard: float | None = None

    def feed(self, offset: int, record: CycleRecord, said: Narrated | None) -> None:
        for _ in range(len(self._kinds), offset):
            self._kinds.append(None)
        self._kinds.append(sys.intern(record.record_type))
        own = epoch_seconds(record.timestamp)
        if own is None or (self._last_epoch is not None and own < self._last_epoch):
            if self._last_epoch is None:
                # A fabricated epoch would sort below every outstanding cursor and mutate served windows.
                return
        else:
            self._last_epoch, self._last_ts = own, record.timestamp
        if said is None:
            # A wait's beat that says nothing takes no slot of a window; it only ends a silence.
            if isinstance(record, LLMCallProgressRecord | CellBeatRecord):
                self._heard = self._last_epoch
            return
        assert self._last_epoch is not None
        row = RayRow(offset, self._last_epoch, self._last_ts, said, self._heard)
        self._heard = self._last_epoch
        if record.record_type in RAY_INNER_KINDS:
            self._inner.append(len(self._rows))
        self._rows.append(row)

    def page(self, inner: bool, below: tuple[float, float] | None, keep: int | None) -> tuple[list[RayRow], bool]:
        """The newest *keep* rows (every row, with none) whose `(epoch, offset)` stands below *below* (the head, with
        none), the inner kinds' alone for an enclosing cycle's ray; and whether rows stand below the page."""
        run: _Shared[Any] = self._inner if inner else self._rows
        stamp = (lambda at: _stamp(self._rows[at])) if inner else _stamp
        stop = len(run) if below is None else bisect_left(run, below, 0, len(run), key=stamp)
        start = 0 if keep is None else max(0, stop - keep)
        held = run.span(start, stop)
        return ([self._rows[at] for at in held] if inner else held), start > 0

    def kinds_past(self, line: int) -> list[tuple[int, str]]:
        return [(at, kind) for at, kind in enumerate(self._kinds.span(line, len(self._kinds)), line) if kind]


class LineSaid(NamedTuple):
    """A line's narrated row, and whether it is a close of a round the fold closed already."""

    said: Narrated | None = None
    restated: bool = False


class CycleState:
    """THE fold of a cycle's ledger, started from its parent's at a fork's cut (`forked`): its own facts, the rounds its
    chain stands, each round's audit, the chat, the ray and the dashboard. `index.json`, the round files,
    `dashboard.json`, the audit read, the live frames' activity and the ray are views of it; a new ledger fact edits it.
    It reads every line's stamp, so it takes every kind."""

    records: ClassVar[RecordClasses] = tuple(RECORDS.registered().values())

    def __init__(self) -> None:
        self.at_offset = -1
        self._limits = _RunLimitsFold()
        # The rounds held now, never snapshotted: a view reads it at once and keeps none of it
        # (`value` fills in its arms).
        self.standing = StandingRounds.none()
        # The chain's last init formula, which a fork's own facts never restate.
        self.formula: CellFormula | None = None
        # Every round's arms and the run's holds: each narrated line is read once, here.
        self.narration = Narration()
        self._dashboard = DashboardFold()
        # Each round's held-out reading, the chain's, kept until its round is entered again.
        self._benched: dict[int, BenchReading] = {}
        # The round last entered (a fork's cut, a re-entry's round), the one cursor every part reads.
        self.live: int | None = None
        # Each round's labels the chain's rewound entries displaced (a fork's cut, a `--from` re-entry): a round run
        # again labels its arms on past them, whatever its line's head says since.
        self.labels_displaced: dict[int, int] = {}
        # How far the live leg has re-read its round's read order.
        self._reread = 0
        # The round of the line's first human act: a fork keeps its parent's below its cut.
        self.intervened_at: int | None = None
        # The treatment the chain's last launch ran: a close files it for its round, a fork's below its cut.
        self._ran_under: Treatment | None = None
        self._start_own()

    def _start_own(self) -> None:
        """The parts that are this ledger's alone, never its chain's."""
        self.facts = CycleFacts()
        self._limits.standing = StandingBudgetRecord()
        # The chat: the narration's latest status row and every other row said since.
        self._status: Narrated | None = None
        self._notices: list[Narrated] = []
        # Each round's optimizer calls and warnings, under the live round (round 0 before the first
        # entry; a call after a close is its round's), when it was entered and closed, and the rounds
        # that answer: closed, left for the next or stopped in (`audit`).
        self._calls: dict[int, dict[str, list[NodeBlock]]] = {}
        self._warned: dict[int, list[RoundWarningRecord]] = {}
        self._opened: dict[int, str] = {}
        self._closed: dict[int, str] = {}
        self._answers: set[int] = set()
        # What the line last fed says, which its index hands the readout beside the line.
        self.told = LineSaid()
        self._ray = _Ray()
        # Each of this ledger's launches by its wiring line's offset, and who asked its seat (`None` outside one).
        self._seats: list[tuple[int, SpawnedBy | None]] = []
        # The rounds this ledger ran or restated, and the first it entered.
        self._own: set[int] = set()
        self._own_entered: int | None = None
        # The standing launch's first entry, a rewind's or a fork's cut always: unset once it stops.
        self._launch_entered: int | None = None
        # The basis this ledger last filed, which its walks' rows fold under: a fork files its own.
        self.filed_basis: FoldBasis | None = None
        # Each round's cells this ledger's own closes bought (walked, no replay answering): a rewound
        # round buys again; a restatement buys nothing.
        self.bought: dict[int, int] = {}

    def forked(self) -> CycleState:
        """A fork's start, its parent's state at the cut: the chain's rounds, arms, holds, narration
        and dashboard carry on; its own facts, standing budget, audits, chat and ray start empty."""
        made = copy.deepcopy(self)
        made._start_own()
        return made

    def feed(self, record: CycleRecord) -> None:
        closes, live = self.standing.rounds, self.live
        restated = isinstance(record, RoundClosedRecord) and Narration.restates(record, closes, live)
        said = (
            self.narration.read(self.at_offset, cast("NarratedRecord", record), closes, live, self.filed_basis)
            if isinstance(record, Narration.records)
            else None
        )
        self.told = LineSaid(said, restated)
        if isinstance(record, RoundClosedRecord) and not restated:
            walked = record.cells.values()
            bought = sum(not replayed for walk in walked for _, _, replayed in walk)
            self.bought[record.round] = self.bought.get(record.round, 0) + bought
        if said is not None and said.lifetime == "status":
            self._status = said
        elif said is not None:
            self._notices = [*(n for n in self._notices if self.narration.lives(n)), said]
        self._ray.feed(self.at_offset, record, said)
        if isinstance(record, RunWiringRecord):
            self._seats.append((self.at_offset, record.seated_by))
            self._ran_under = record.treatment
        if isinstance(record, PhaseRecord) and (formula := _init_formula(record)) is not None:
            self.formula = formula
        # A cycle's last moment is its newest record's, whichever fold takes it.
        facts = self.facts._replace(updated_at=record.timestamp)
        self.facts = _fact(facts, cast("_CycleFact", record)) if isinstance(record, _FACTS) else facts
        if isinstance(record, ArmActRecord) and record.act.babysits:
            self._intervene()
        if isinstance(record, _LIMITS):
            self._limits.feed(record)
        if isinstance(record, _AUDITED):
            self._audit(cast("_Audited", record))
        if isinstance(record, _ROUND_STEPS):
            self._step(cast("_RoundStep", record))
        # A declared bench carries the line's readings, graded off passes a fork's own ledger never holds.
        benched = (
            (record.bench.origin, record.bench.selected)
            if isinstance(record, BenchScoredRecord)
            else (record.reading,)
            if isinstance(record, PassGradedRecord)
            else ()
        )
        for reading in benched:
            if isinstance(reading, BenchReading):
                self._benched[reading.arm.round] = reading
        self._dashboard.feed(record, self.live or 0, self.filed_basis)

    def _audit(self, record: _Audited) -> None:
        rnd = self.live or 0
        match record:
            case RoundClosedRecord():
                # A round stated again (a restatement) closes nothing; a close ends its audit,
                # fresh calls or none, and a round that called nothing has none.
                if record.round == rnd and rnd not in self._closed:
                    self._closed[rnd] = record.timestamp
                    self._answer(rnd)
            case RunPhaseRecord(state=Paused() | Ended()):
                self._answer(rnd)
                self._launch_entered = None
            case RunPhaseRecord():
                pass
            case LLMCallRecord():
                self._calls.setdefault(rnd, {}).setdefault(record.node, []).append(build_node_block(record))
            case RoundWarningRecord():
                self._warned.setdefault(rnd, []).append(record)
            case _:
                assert_never(record)

    def _answer(self, rnd: int) -> None:
        if rnd in self._calls or rnd in self._warned:
            self._answers.add(rnd)

    def audit(self, rnd: int) -> RoundAudit | None:
        """Round *rnd*'s audit, folded off this ledger alone: nothing is carried across a fork's
        cut. An open round answers once the run stops in it (``interrupted``)."""
        return self.closing_audit(rnd) if rnd in self._answers else None

    def closing_audit(self, rnd: int) -> RoundAudit | None:
        """Round *rnd*'s audit as its close reads it, every call it made landed and its close not yet;
        ``None`` where it made no call and warned nothing, as its close then answers."""
        if rnd not in self._calls and rnd not in self._warned:
            return None
        return RoundAudit(
            round=rnd,
            started_at=self._opened.get(rnd),
            finished_at=self._closed.get(rnd),
            nodes={node: list(calls) for node, calls in self._calls.get(rnd, {}).items()},
            warnings=list(self._warned.get(rnd, [])),
        )

    def chat(self) -> ActivityAt:
        """The chat as of the line last fed: what a live frame carries."""
        return ActivityAt.of(self.at_offset, self.narration, self.live, self._status, self._notices)

    def _step(self, record: _RoundStep) -> None:
        if isinstance(record, CycleMintedRecord):
            # A fork's mint is its rewound entry at its cut: the rounds below are its parent line's,
            # and a parent's act in the cut's round or past it lands in a round the fork re-runs.
            if (cut := record.cut_round) is not None:
                self._enter(cut, rewound=True, at=record.timestamp)
                if self.intervened_at is not None and self.intervened_at >= cut:
                    self.intervened_at = None
            if record.babysat:
                self._intervene()
            return
        if isinstance(record, FoldBasisRecord):
            self.filed_basis = record.basis
            return
        if isinstance(record, RunPhaseRecord | ProviderHoldRecord | ProviderEasedRecord):
            # The holds a declaration starts or stops: the narration's alone.
            return
        rnd = record.round
        if rnd is None:
            return
        self._own.add(rnd)
        held, offset = self.standing, self.at_offset
        match record:
            case RoundEnteredRecord():
                self._enter(rnd, rewound=record.rewound, at=record.timestamp)
            case LevelSeriesRecord():
                held.series[rnd] = record.series
            case DecisionRecord():
                held.decisions.setdefault(rnd, []).append(record)
            case RoundClosedRecord():
                self.narration.close(record, record.arms)
                held.rounds[rnd] = record.landed(offset)
                held.reads.pop(rnd, None)
                if self._ran_under is not None:
                    held.treatments.setdefault(rnd, self._ran_under)
                if self.filed_basis is not None and not self.told.restated:
                    held.graded_under[rnd] = role_ids(self.filed_basis.evaluator)
            case RoundProposedRecord():
                (held.submitted if record.submitted else held.proposals)[rnd] = record
            case ArmRecord():
                held.file_walk(rnd, record.arm, record.state)
            case GeneSourcesRecord():
                held.gene_sources.update({(rnd, key): sources for key, sources in record.arms.items()})
            case SampleScoredRecord():
                if (walking := record.arm) is not None:
                    self._read(held.reads.setdefault(rnd, []), (walking, record.position))
                    # A reference read of a walking arm announces nothing: its cells alone file its ordinal.
                    held.walks[rnd, walking] = max(held.walk(rnd, walking), (record.walk or 0) + 1)
                # An arm's cells are its narrated rows (`Narration.walked`); a pass's stand by the same fill.
                elif _walked_cell(record) is not None:
                    pass_ = (rnd, record.individual_id, record.role)
                    line = row_basis(self.filed_basis, record).sheet([record.result])
                    stood = held.passes.get(pass_)
                    # A fork grades its parent's pass again under its own evaluator: its sheet starts anew.
                    if stood is not None and stood.evaluator.id == line.evaluator.id:
                        line = stood.filled_from(line)
                    held.passes[pass_] = line
            case _:
                assert_never(record)

    def _enter(self, rnd: int, *, rewound: bool, at: str) -> None:
        """The one entry (a fork's mint enters its cut): every part reopens *rnd* and those past it."""
        self._answer(self.live or 0)
        if rewound:
            for walked, key in self.narration:
                state = self.narration.state(walked, key)
                spot = state.position
                if walked >= rnd and state.role.is_proposal and spot is not None and spot.round == walked:
                    self.labels_displaced[walked] = max(self.labels_displaced.get(walked, 0), spot.idx + 1)
            # A displaced round's audit is no round the cycle ran.
            for audited in (self._calls, self._warned, self._opened, self._closed):
                for n in [n for n in audited if n >= rnd]:
                    del audited[n]
            self._answers = {n for n in self._answers if n < rnd}
        self._closed.pop(rnd, None)
        # A round re-entered past its answer keeps when it was first entered.
        if rnd not in self._answers or rnd not in self._opened:
            self._opened[rnd] = at
        self.narration.enter(rnd, self.live)
        self._dashboard.enter(rnd)
        self._benched = _before(self._benched, rnd)
        held = self.standing
        self.standing = held.displaced(rnd, rnd if rewound else None)._replace(entered=_earliest(held.entered, rnd))
        self._own.add(rnd)
        self._own_entered = _earliest(self._own_entered, rnd)
        if rewound or self._launch_entered is None:
            self._launch_entered = rnd
        self.live = rnd
        self._reread = 0

    def _intervene(self) -> None:
        """A human act stands at the live round, a babysat mint's at its cut."""
        self.intervened_at = _earliest(self.intervened_at, self.live or 0)

    def _read(self, order: list[tuple[ArmKey, int]], call: tuple[ArmKey, int]) -> None:
        if order[self._reread : self._reread + 1] != [call]:
            del order[self._reread :]
            order.append(call)
        self._reread += 1

    def _standing_arm(self, rnd: int, key: ArmKey) -> StandingArm:
        return StandingArm(
            self.narration.state(rnd, key),
            self.narration.fold(rnd, key),
            self.narration.caught(rnd, key),
            *self.narration.walked(rnd, key),
        )

    @property
    def limits(self) -> RunLimits | None:
        return self._limits.value()

    @property
    def resumed_from_round(self) -> int:
        """The round the standing launch entered, else the next: round 0 on a line with no close."""
        entered = self._launch_entered
        return max(self.standing.rounds, default=-1) + 1 if entered is None else entered

    @property
    def standing_budget(self) -> StandingBudgetRecord:
        return self._limits.standing

    def value(self) -> StandingRounds:
        """A copy of the rounds standing, a closed round's arms as its close stated them."""
        held = self.standing
        parts = ({k: v.copy() if isinstance(v, dict | list) else v for k, v in part.items()} for part in held[:-1])
        return StandingRounds._make((*parts, held.entered))._replace(
            rounds=dict(sorted(held.rounds.items())), arms={at: self._standing_arm(*at) for at in self.narration}
        )

    def own_rounds(self) -> StandingRounds:
        """The rounds this ledger ran or restated, never those it stands on: a rebase fork stands on
        parent rounds it never closed."""
        return self.value().within(self._own, self._own_entered)

    def record_rounds(self) -> StandingRounds:
        """The cycle's own record, as the lineage tree reads it: a sibling fork's lifted rounds are
        its parent's, so its own; a cycle cut from ANOTHER tree, its chain's."""
        minted = self.facts.minted
        return self.value() if minted is not None and minted.cut_from_another_tree else self.own_rounds()

    def dashboard(self) -> LiveDashboard | None:
        """`dashboard.json`: ``None`` before the first `RunWiringRecord`."""
        held, live = self.standing, self.live or 0
        return self._dashboard.composed(
            self.narration,
            self.at_offset,
            held.rounds,
            held.level_series,
            live,
            formula=None if self.formula is None else self.formula.formula,
            graded_parts=None if self.filed_basis is None else self.filed_basis.evaluator.graded_parts,
            error=self.facts.error,
            nodes={node: list(calls) for node, calls in self._calls.get(live, {}).items()},
            bench=self._benched,
            regraded=held.regraded,
        )

    def lines_past(self, line: int) -> tuple[ActivityAt, list[tuple[int, str]]]:
        """The chat at this head and each line's kind from *line* on, by its offset: one head for both."""
        return self.chat(), self._ray.kinds_past(line)

    def ray_page(self, inner: bool, below: tuple[float, float] | None, keep: int | None) -> tuple[list[RayRow], bool]:
        """*inner*: asked by an enclosing cycle's ray, which words each line by the asker its launch's wiring line names
        (the lines before the ledger's first launch are that launch's); a launch that names no seat keeps its own
        words, since nothing is known of a host."""
        rows, dropped = self._ray.page(inner, below, keep)
        if inner and self._seats:
            at = [offset for offset, _ in self._seats]
            asked = [self._seats[max(bisect_right(at, row.offset) - 1, 0)][1] for row in rows]
            rows = [
                row
                if by is None
                else row._replace(row=row.row._replace(said=on_enclosing_ray(row.row, by)), host=by.arm)
                for row, by in zip(rows, asked, strict=True)
            ]
        return rows, dropped


# The lines that move which rounds stand: a view of them re-reads the fold at each.
MOVES_ROUNDS = (RoundEnteredRecord, RoundClosedRecord)


def moves_index(record: CycleRecord) -> bool:
    """Whether *record* moves a cycle's index (`CYCLE_INDEX`): a fact its fold takes, or a round that stands."""
    if isinstance(record, PhaseRecord):
        return _init_formula(record) is not None
    return isinstance(record, (*_FACTS, *MOVES_ROUNDS))


_Naming = SampleScoredRecord | RoundClosedRecord | PassGradedRecord


class _Answers:
    """Every answer a ledger names — a slotted walk's (a catch-up's among them), a close's rows, a
    verify pass's — displaced rounds included: what a campaign has walked, read through the extractors
    `line_walks` reads what STANDS through, so memory holds all evidence; and the part its walks
    bought, never replayed: an answer's id is minted per filing, so one ledger buys it."""

    records: ClassVar[RecordClasses] = get_args(_Naming)

    def __init__(self) -> None:
        self._found: set[str] = set()
        self._bought: set[str] = set()
        self._frozen: frozenset[str] | None = frozenset()

    def feed(self, record: _Naming) -> None:
        match record:
            case SampleScoredRecord():
                walked = [] if (cell := _walked_cell(record)) is None else [cell]
            case RoundClosedRecord():
                walks = record.walks()
                walked = [cell for walk in walks for cell in walk.cells]
            case PassGradedRecord(verification=banked):
                walked = banked.cells
            case _:
                assert_never(record)
        self._bought.update(answer for _, answer, replayed in walked if not replayed)
        named = [answer for _, answer, _ in walked]
        if not self._found.issuperset(named):
            self._found.update(named)
            self._frozen = None

    def value(self) -> frozenset[str]:
        # A fenced task reads it once per population, so it is frozen once per change.
        if self._frozen is None:
            self._frozen = frozenset(self._found)
        return self._frozen

    def bought(self) -> frozenset[str]:
        return frozenset(self._bought)


class VerifyLedger(NamedTuple):
    graded: dict[ArmKey, tuple[VerificationPass, VerifyReading]]
    # EVERY graded pass, oldest first: a later one buys other cells and retires none.
    passes: list[VerificationPass]


# Every graded held-out pass of either kind, oldest first; a reader keys it `(kind, arm.key)`.
_Verification = EachOf(PassGradedRecord)


class LedgerSpend(NamedTuple):
    spend: SpendRollup
    by_round: dict[int, SpendRollup]
    calls: int
    worked_s: float


class _PricedKeys:
    records: ClassVar[RecordClasses] = (PricedKeyRecord,)

    def __init__(self) -> None:
        self._keys: set[str] = set()

    def feed(self, record: PricedKeyRecord) -> None:
        self._keys.add(record.priced_key)

    def value(self) -> frozenset[str]:
        return frozenset(self._keys)


class Timeline(NamedTuple):
    """The timed facts the wall clock reads, each led by its record's stamp, in ledger order."""

    phases: list[tuple[float, str, int | None, str]]
    gates: list[tuple[float, bool]]
    closes: list[tuple[float, int]]
    # ``(landed, kind, node, sent)`` per billed send.
    calls: list[tuple[float, str, str, float]]
    unworked: list[tuple[float, float]]


_Clocked = PhaseRecord | RunPhaseRecord | RoundClosedRecord | TokenUsageRecord | SampleScoredRecord


class _Timeline:
    records: ClassVar[RecordClasses] = get_args(_Clocked)

    def __init__(self) -> None:
        self._held = Timeline([], [], [], [], [])

    def feed(self, record: _Clocked) -> None:
        if (at := epoch_seconds(record.timestamp)) is None:
            return
        held = self._held
        match record:
            case PhaseRecord():
                held.phases.append((at, record.phase, record.round, record.step))
            case RunPhaseRecord():
                held.gates.append((at, isinstance(record.state, ArmsGate)))
            case RoundClosedRecord():
                held.closes.append((at, record.round))
            case TokenUsageRecord(money=SentPart(kind=kind)) if (sent := epoch_seconds(record.sent_at)) is not None:
                held.calls.append((at, kind, record.node, sent))
            case SampleScoredRecord():
                facts = record.result.facts
                if not facts.cached and (seconds := facts.pipeline.unworked_s) is not None:
                    held.unworked.append((at, seconds))
            case TokenUsageRecord():
                pass
            case _:
                assert_never(record)

    def value(self) -> Timeline:
        return Timeline._make(list(part) for part in self._held)


class StandingRoster(NamedTuple):
    """The roster every round measured: the chain's FIRST, and the cycle whose ledger landed it."""

    cycle_id: str
    experiment: dict[str, Any]


def _roster_then(held: StandingRoster | None, own: list[ResolvedRunRecord], span: NamedSpan) -> StandingRoster | None:
    if held is not None:
        return held
    first = next((record.experiment for record in own if record.experiment is not None), None)
    return None if first is None else StandingRoster(span.cycle_id, first)


# What run init resolved: the chain's LAST read.
RESOLVED_RUN = last(ResolvedRunRecord, CHAIN)
STANDING_ROSTER: Line[list[ResolvedRunRecord], StandingRoster | None] = Line(
    EachOf(ResolvedRunRecord), lambda: None, _roster_then, CHAIN
)


class LaunchWiring(NamedTuple):
    """The chain's last launch's wiring, and the cycle whose ledger filed it: the run a resume resumes (a fork that
    never launched resumes the run it was cut from)."""

    cycle_id: str
    wiring: RunWiringRecord


LAUNCH_WIRING: Line[RunWiringRecord | None, LaunchWiring | None] = Line(
    cast("Callable[[], LedgerFold[Any, RunWiringRecord | None]]", LastOf(RunWiringRecord)),
    lambda: None,
    lambda held, own, span: held if own is None else LaunchWiring(span.cycle_id, own),
    CHAIN,
)


class Declared(NamedTuple):
    last: RunPhaseRecord | None
    # Where the error filed just before *last* raised (`CampaignStore.declare_stop` files the error first).
    raised_in: str | None


class _DeclaredFold:
    """A ledger's last declaration, and the site of the error its run filed before declaring it."""

    records: RecordClasses = (ErrorRecord, RunPhaseRecord)

    def __init__(self) -> None:
        self._held = Declared(None, None)
        self._raised: str | None = None

    def feed(self, record: ErrorRecord | RunPhaseRecord) -> None:
        if isinstance(record, ErrorRecord):
            self._raised = record.site
            return
        self._held, self._raised = Declared(record, self._raised), None

    def value(self) -> Declared:
        return self._held


DECLARED: Line[Declared, Declared] = Line(
    _DeclaredFold, lambda: Declared(None, None), lambda held, own, _: held if own.last is None else own, CYCLE
)
# Every act that ran the campaign's arm off its declared comparison, oldest first.
ARM_ACTS: Line[list[ArmAct], list[ArmAct]] = Line(
    EachOf(ArmActRecord),
    list,
    lambda held, own, _: [*held, *own],
    CAMPAIGN,
    read=lambda acts: [record.act for record in acts.value()],
)
# Each origin bench pairing the campaign's lines filed, by the other campaign and the evaluator it was read under: a later
# filing of one pair stands over an earlier.
ORIGIN_PAIRINGS: Line[list[OriginBenchPairedRecord], dict[tuple[str, str], PairedReading]] = Line(
    EachOf(OriginBenchPairedRecord),
    dict,
    lambda held, own, _: held | {(record.other, record.part_id): record.reading for record in own},
    CAMPAIGN,
)
# Each cycle's OWN appends: a launch banks on the cycle holding the line as it ends.
LAUNCH_CLOCKS = line_concat(EachOf(LaunchClockRecord), SUPERSEDE_LINE)


class Liveness(NamedTuple):
    progressed_at: float | None = None
    waiting_since: float | None = None


class LedgerClock:
    """The wall clock a ledger reached at each line (its stamps' running maximum, which a line no
    fold takes holds), and its `liveness`, which a heartbeat proves alive, never progressed."""

    records: ClassVar[RecordClasses] = CycleState.records

    def __init__(self) -> None:
        self.at_offset = -1
        self._at: list[float] = []
        self.liveness = Liveness()

    def feed(self, record: CycleRecord) -> None:
        last = self._at[-1] if self._at else float("-inf")
        own = epoch_seconds(record.timestamp)
        self._at.extend([last] * (self.at_offset - len(self._at)))
        self._at.append(last if own is None else max(last, own))
        if own is not None and not isinstance(record, LLMCallProgressRecord | CellBeatRecord):
            self.liveness = self.liveness._replace(progressed_at=own)
        if isinstance(record, FlightRecord | RunPhaseRecord):
            waiting = record.waiting if isinstance(record, FlightRecord) else None
            since = None if waiting is None else waiting.since
            self.liveness = self.liveness._replace(waiting_since=since)

    def value(self) -> tuple[float, ...]:
        return tuple(self._at)


# The cycle's OWN progress, which a producer holding it is graded by.
CYCLE_LIVENESS = Line(LedgerClock, Liveness, lambda _held, own, _: own, CYCLE, attrgetter("liveness"))


GRADED_PASSES = line_concat(_Verification, CHAIN)


def _bench_then(held: BenchPasses | None, own: list[PassGradedRecord], _: NamedSpan) -> BenchPasses | None:
    for view in own:
        taken = view.verification
        if taken.kind != MeasurementRole.BENCH or not isinstance(taken, BenchPass):
            continue
        if view.subject == "selected":
            if held is not None:
                held = held.with_selection(taken, view.refusal)
        elif held is None or held.origin != taken:
            # A different origin pass is a new reference: no earlier selection pairs on it.
            held = BenchPasses(
                tolerance=view.tolerance or 0,
                origin=taken,
                reserve_usd=view.reserve_usd,
                reserve_tokens=view.reserve_tokens,
                selections={},
                refused={},
            )
    return held


BENCH_PASSES: Line[list[PassGradedRecord], BenchPasses | None] = Line(
    _Verification, lambda: None, _bench_then, SUPERSEDE_LINE
)


BENCH_READINGS: Line[list[PassGradedRecord], dict[tuple[int, ArmKey], BenchReading]] = Line(
    _Verification,
    dict,
    lambda held, own, _: (
        held
        | {
            (view.reading.arm.round, view.reading.arm.key): view.reading
            for view in own
            if view.verification.kind == MeasurementRole.BENCH and isinstance(view.reading, BenchReading)
        }
    ),
    OWN_RECORD,
)


def _own[V](_held: V, own: V, _span: NamedSpan) -> V:
    return own


# A `CycleState` line reads ONE span, the cycle's own ledger, whose state is its chain's.
STANDING_ROUNDS: Line[StandingRounds, StandingRounds] = Line(CycleState, StandingRounds.none, _own, CYCLE)
OWN_ROUNDS = replace(STANDING_ROUNDS, read=methodcaller("own_rounds"))
RECORD_ROUNDS = replace(STANDING_ROUNDS, read=methodcaller("record_rounds"))
DASHBOARD: Line[LiveDashboard | None, LiveDashboard | None] = Line(
    CycleState, lambda: None, _own, CYCLE, read=methodcaller("dashboard")
)
# A fork stands on its parent's wiring and patches until its own.
RUN_LIMITS: Line[RunLimits | None, RunLimits | None] = Line(
    CycleState, lambda: None, _own, CYCLE, read=attrgetter("limits")
)
# The cycle's own patches alone, which no fork inherits.
STANDING_BUDGET: Line[StandingBudgetRecord, StandingBudgetRecord] = Line(
    CycleState, StandingBudgetRecord, _own, CYCLE, read=attrgetter("standing_budget")
)
RESUMED_FROM_ROUND: Line[int, int] = Line(CycleState, int, _own, CYCLE, read=attrgetter("resumed_from_round"))
LABELS_DISPLACED: Line[dict[int, int], dict[int, int]] = Line(
    CycleState, dict, _own, CYCLE, read=lambda state: dict(state.labels_displaced)
)


def _index_of(own: CycleState) -> Callable[..., CycleIndex] | None:
    """The index of the cycle its span names. A cycle's own facts are its own ledger's; its rounds and formula stand over
    its chain."""
    facts, standing, formula = own.facts, own.value(), own.formula
    minted = facts.minted
    if minted is None:
        return None
    return partial(
        CycleIndex,
        created_at=minted.timestamp,
        updated_at=facts.updated_at,
        parent=minted.parent,
        forked_at_offset=minted.forked_at_offset,
        cut_round=minted.cut_round,
        from_candidate=minted.from_candidate,
        fork=minted.fork,
        spawned_by=facts.spawned_by,
        composite_formula=None if formula is None else formula.formula,
        intervened_at=own.intervened_at,
        superseded_by=facts.superseded_by,
        taken_forks=sorted(facts.taken_forks),
        rounds=[
            IndexRound(
                round=n,
                fitness=None if (fold := close.fold) is None else fold.value("fitness"),
                health=RoundHealth.of(close),
            )
            for n, close in standing.rounds.items()
        ],
        elects_on=standing.elections[max(standing.elections)].elects_on if standing.elections else None,
        standing=standing.standing,
    )


# A cycle's own facts: its mint, its standing stop and end, its failure and its final.
CYCLE_FACTS: Line[CycleFacts, CycleFacts] = Line(CycleState, CycleFacts, _own, CYCLE, read=attrgetter("facts"))

# A cycle's `index.json`: ``None`` before its own mint.
CYCLE_INDEX: Line[Callable[..., CycleIndex] | None, CycleIndex | None] = Line(
    CycleState,
    lambda: None,
    lambda _held, own, span: None if own is None else own(cycle_id=span.cycle_id),
    CYCLE,
    read=_index_of,
)


_Span = tuple[float, float]
_CallSpan = tuple[str, str, float, float]


def _verify_then(held: VerifyLedger, own: list[PassGradedRecord], _: NamedSpan) -> VerifyLedger:
    for view in own:
        # A pass with no reading verified no round: a refused one sent nothing, an unscoreable one read nothing.
        if view.verification.kind == MeasurementRole.VERIFY and isinstance(view.reading, VerifyReading):
            held.graded[view.verification.arm.key] = view.verification, view.reading
            held.passes.append(view.verification)
    return held


# Read on a cycle's own ledger: a fork inherits its parent's measurements, not its assurance.
VERIFY_LEDGER: Line[list[PassGradedRecord], VerifyLedger] = Line(
    _Verification, lambda: VerifyLedger({}, []), _verify_then, CYCLE
)


def _phase_spans(
    phases: list[tuple[float, str, int | None, str]], optimizer_phases: frozenset[str]
) -> list[tuple[str, float, float]]:
    brackets = {p.value for p in CampaignPhase} | optimizer_phases
    open_at: dict[tuple[str, int | None], float] = {}
    out: list[tuple[str, float, float]] = []
    for at, phase, rnd, event in phases:
        if phase not in brackets:
            continue
        if event == "enter":
            open_at[(phase, rnd)] = at
        elif event == "exit" and (entered := open_at.pop((phase, rnd), None)) is not None:
            out.append((phase, entered, max(entered, at)))
    return out


def _gate_spans(gates: list[tuple[float, bool]], *, until: float | None) -> list[_Span]:
    out: list[_Span] = []
    opened: float | None = None
    for at, opens in gates:
        if opened is not None:
            out.append((opened, max(opened, at)))
            opened = None
        if opens:
            opened = at
    # An abandoned gate (abort, vanished producer) closes at *until*: it was held that long.
    if opened is not None and until is not None:
        out.append((opened, max(opened, until)))
    return out


def _call_spans(calls: list[tuple[float, str, str, float]], *, opened: float | None) -> list[_CallSpan]:
    out: list[_CallSpan] = []
    for at, kind, node, sent in calls:
        # A bill is stamped when it LANDS, so the span ends at its record and starts at its send.
        start = sent if opened is None else max(sent, opened)
        if start < at:
            out.append((kind, node, start, at))
    return out


def _merged(spans: list[_Span]) -> list[_Span]:
    out: list[_Span] = []
    for start, end in sorted(spans):
        if out and start <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], end))
        else:
            out.append((start, end))
    return out


def _unbracketed_call_seconds(calls: list[_CallSpan], covered: list[_Span]) -> dict[str, dict[str, float]]:
    events = sorted(
        [(start, 1, (bucket, node)) for bucket, node, start, _ in calls]
        + [(end, -1, (bucket, node)) for bucket, node, _, end in calls]
    )
    active: dict[tuple[str, str], int] = {}
    out: dict[str, dict[str, float]] = {}
    cursor, prev = 0, None
    for at, delta, key in events:
        running = sum(active.values())
        if prev is not None and running and at > prev:
            while cursor < len(covered) and covered[cursor][1] <= prev:
                cursor += 1
            free, j = at - prev, cursor
            while j < len(covered) and covered[j][0] < at:
                free -= min(covered[j][1], at) - max(covered[j][0], prev)
                j += 1
            for (bucket, node), n in active.items() if free > 0 else ():
                by_node = out.setdefault(bucket, {})
                by_node[node] = by_node.get(node, 0.0) + free * n / running
        active[key] = active.get(key, 0) + delta
        if not active[key]:
            del active[key]
        prev = at
    return out


def _round_ended_seconds(closes: list[tuple[float, int]], *, opened: float | None) -> dict[str, float]:
    if opened is None:
        return {}
    out: dict[str, float] = {}
    for at, rnd in closes:
        # FIRST close wins: round 0 closes again at ruler warm, and a rewind re-runs a round.
        out.setdefault(str(rnd), max(0.0, at - opened))
    return out


def _unworked_seconds(unworked: list[tuple[float, float]]) -> float | None:
    # ``None``, never 0.0, where no cell carried an envelope: nothing watched for a suspend.
    return sum(max(0.0, seconds) for _, seconds in unworked) if unworked else None


def _launched[F: tuple[Any, ...]](
    held: list[Timeline], part: Callable[[Timeline], list[F]], opened: float | None
) -> list[F]:
    # A resumed ledger holds earlier launches; the endpoints are THIS launch's, so only its facts fold.
    facts = (fact for timeline in held for fact in part(timeline))
    return sorted((fact for fact in facts if opened is None or fact[0] >= opened), key=lambda f: f[0])


WALKED_ANSWERS = line_union(_Answers, CAMPAIGN_WALKS)
# What a cycle's own ledger bought: a fork's walks of its parent's span are its parent's.
BOUGHT_ANSWERS = replace(line_union(_Answers, CYCLE), read=methodcaller("bought"))
PRICED_KEYS = line_union(_PricedKeys, CAMPAIGN)


class PersonCut(NamedTuple):
    """Where a person last cut a cycle: the round it runs from, and its ledger's line there."""

    round: int
    offset: int


class _PersonCutFold:
    records: ClassVar[RecordClasses] = (CycleMintedRecord, RoundEnteredRecord)

    def __init__(self) -> None:
        self.at_offset = 0
        self._cut: PersonCut | None = None

    def feed(self, record: CycleMintedRecord | RoundEnteredRecord) -> None:
        if isinstance(record, RoundEnteredRecord):
            # In place: a resume's `--from`, which a person alone sends.
            cut = record.round if record.rewound else None
        else:
            by_person = record.fork is not None and record.fork.trigger.by_person
            cut = record.cut_round if by_person else None
        if cut is not None:
            self._cut = PersonCut(cut, self.at_offset)

    def value(self) -> PersonCut | None:
        return self._cut


PERSON_CUT: Line[PersonCut | None, PersonCut | None] = Line(
    _PersonCutFold, lambda: None, lambda held, own, _: own or held, CYCLE
)
# The last a person cut the line at, which `ASKED_SPEND` bills it since.
ASKED_CUT = replace(PERSON_CUT, over=CHAIN)


class SpentSpan(NamedTuple):
    """One ledger's money as a line files it, and whether it is an L4 inner one its root files."""

    money: Money
    enclosed: bool


# Each spend line reads a cycle with its L4 inner cycles (`enclosing`): a send is filed once, and
# priced by its bill on the account's book (`spans_by_round`, `CampaignStore.spend`).
LEDGER_SPEND: Line[Money, list[SpentSpan]] = Line(
    MoneyFold, list, lambda held, own, span: [*held, SpentSpan(filed(own, span), span.enclosed)], enclosing(CHAIN)
)
# That since a person last cut the line: what the run they asked for has paid.
ASKED_SPEND = replace(LEDGER_SPEND, over=enclosing(ASKED_CHAIN))
# Every cycle's spend read whole: what the line has paid.
LINE_SPEND = replace(LEDGER_SPEND, over=enclosing(SUPERSEDE_LINE))
# That but its L4 inner runs', which the account's book files on it as each bill lands (`Filed.nested`).
LINE_OWN_SPEND = replace(LEDGER_SPEND, over=SUPERSEDE_LINE)


def spans_spend(spans: list[SpentSpan], book: Money) -> LedgerSpend:
    """A spend line's read, its sends priced off the account's *book*: its rounds not clamped by
    a rewind, since a round measured twice cost money both times."""
    by_round: dict[int, SpendRollup] = {}
    for span in spans:
        for n, rollup in priced_by_round(span.money, book, enclosed=span.enclosed).items():
            spend_slot(by_round, n, SpendRollup).absorb(rollup)
    spend = SpendRollup()
    for rollup in by_round.values():
        spend.absorb(rollup)
    return LedgerSpend(
        spend,
        dict(sorted(by_round.items())),
        sum(span.money.calls for span in spans),
        sum(span.money.worked_s for span in spans),
    )


# Like the spend beside it, a round measured twice bought its cells both times.
LINE_CELLS_BY_ROUND: Line[dict[int, int], dict[int, int]] = Line(
    CycleState,
    dict,
    lambda held, own, _: {n: held.get(n, 0) + own.get(n, 0) for n in sorted({*held, *own})},
    SUPERSEDE_LINE,
    read=lambda state: dict(state.bought),
)
# This launch's clock over the line's ledgers.
TIMELINES: Line[Timeline, list[Timeline]] = Line(_Timeline, list, lambda held, own, _: [*held, own], SUPERSEDE_LINE)
CYCLE_TIMELINES = replace(TIMELINES, over=CYCLE)


def wall_clock_of(
    timelines: list[Timeline], *, started_at: str, finished_at: str, optimizer_phases: frozenset[str]
) -> WallClock:
    """The endpoints are the RUNNER's: the ledger's first record is already past ``init_services``."""
    opened, closed = epoch_seconds(started_at), epoch_seconds(finished_at)
    elapsed = None if opened is None or closed is None else max(0.0, closed - opened)
    phases = _phase_spans(_launched(timelines, lambda t: t.phases, opened), optimizer_phases)
    gates = _gate_spans(_launched(timelines, lambda t: t.gates, opened), until=closed)
    calls = _call_spans(_launched(timelines, lambda t: t.calls, opened), opened=opened)
    covered = _merged([(start, end) for _, start, end in phases] + gates)
    phase_s: dict[str, float] = {}
    for phase, start, end in phases:
        phase_s[phase] = phase_s.get(phase, 0.0) + end - start
    worked_s: dict[str, dict[str, float]] = {}
    for bucket, node, start, end in calls:
        by_node = worked_s.setdefault(bucket, {})
        by_node[node] = by_node.get(node, 0.0) + end - start
    unbracketed = _unbracketed_call_seconds(calls, covered)
    held = sum(end - start for start, end in covered)
    held += sum(s for by_node in unbracketed.values() for s in by_node.values())
    return WallClock(
        elapsed_s=elapsed,
        phase_s=phase_s,
        worked_s=worked_s,
        unbracketed_call_s=unbracketed,
        round_ended_s=_round_ended_seconds(_launched(timelines, lambda t: t.closes, opened), opened=opened),
        gate_s=sum(end - start for start, end in gates),
        unattributed_s=None if elapsed is None else max(0.0, elapsed - held),
        unworked_s=_unworked_seconds(_launched(timelines, lambda t: t.unworked, opened)),
    )


# Every screened fold of a cycle: `read_model.py` declares them on the ledger index roster.
SCREENED = (
    LastOf(CycleMintedRecord),
    LastOf(PartitionRecord),
    LastOf(RunPhaseRecord),
    LastOf(RunWiringRecord),
    LastOf(EvaluatorBoundRecord),
    LastOf(ResolvedRunRecord),
    LedgerClock,
    EachOf(ArmActRecord),
    EachOf(LaunchClockRecord),
    CycleState,
    _Answers,
    _Verification,
    BenchOpenFold,
    _PricedKeys,
    _Timeline,
)
