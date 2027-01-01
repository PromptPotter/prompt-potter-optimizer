"""The folds of a cycle's ledger lines and the lines over them: pure, read through
`read_model.py::read_line`, which resolves each line's scope by its name."""

import copy
import sys
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Collection
from dataclasses import dataclass, field, replace
from functools import partial
from itertools import pairwise
from operator import attrgetter, methodcaller
from typing import Any, ClassVar, NamedTuple, assert_never, cast, get_args

from promptpotter.domain.activity import ActivityAt, ArmsHeld
from promptpotter.domain.arms import ArmState, Cut, GeneMatch, Measured, Measuring, Proposed, Skipped, arm_name
from promptpotter.domain.bench import Asking, BenchScore
from promptpotter.domain.change import drafts_of
from promptpotter.domain.cycle_index import CycleIndex, IndexRound
from promptpotter.domain.cycle_line import (
    CAMPAIGN,
    CAMPAIGN_WALKS,
    CHAIN,
    CYCLE,
    LINE_WALKS,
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
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.cycle_result import WallClock
from promptpotter.domain.dashboard_fold import DashboardFold, LiveDashboard
from promptpotter.domain.dashboard_rows import RoundHealth, moved_words
from promptpotter.domain.evaluator import role_ids
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.fork import ForkDirection
from promptpotter.domain.money_fold import Money, MoneyFold, filed, priced_by_round
from promptpotter.domain.narration import (
    Narrated,
    NarratedRecord,
    Narration,
    StandingArm,
    StandingArms,
    on_enclosing_ray,
    row_basis,
)
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phase_acts import InitClosed, InitOpened, MeasureOpened, RowsRan
from promptpotter.domain.phases import CampaignPhase, StopReason
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.decision import DecisionRecord
from promptpotter.domain.records.lineage import (
    ARM_ACT_INFO,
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
    PassGradedRecord,
    RaceStandingRecord,
    SampleScoredRecord,
)
from promptpotter.domain.records.provider import FlightRecord, FlightWaiting, ProviderEasedRecord, ProviderHoldRecord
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
    PayersRecord,
    ResolvedRunRecord,
    RunWiringRecord,
)
from promptpotter.domain.round import Election
from promptpotter.domain.round_audit import NodeBlock, RoundAudit, build_node_block
from promptpotter.domain.ruler import LevelSeries
from promptpotter.domain.run_standing import RunStanding
from promptpotter.domain.scoring import CellSheet, RoleWord, WalkedCell
from promptpotter.domain.spend import CYCLE_AXES, MONEY_AXES, Budget, LineKey, Spend
from promptpotter.domain.treatment import Treatment
from promptpotter.domain.verification import BenchPass, BenchPasses, VerifyReading
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.measurement_context import MeasurementRole


class _RunLimitsFold:
    """The limits patched in order of arrival, ``None`` before the first wiring; the campaign's
    ceiling is on the account's book (`CampaignStore.read_campaign_ceiling`). ``standing`` is the patches
    alone, which no wiring resets: no record stands no axis, which the empty record says."""

    def __init__(self) -> None:
        self._held, self._wired = Budget(), False
        self.standing = StandingBudgetRecord()

    def feed(self, record: RunWiringRecord | StandingBudgetRecord) -> None:
        if isinstance(record, RunWiringRecord):
            self._held, self._wired = record.budget, True
            return
        self.standing = self.standing.over(record)
        self._held = self._held.over(record.budget)

    def value(self) -> Budget | None:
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
    # The last bench a run or a held-out pass declared; none while a bench pass graded since has declared none.
    bench: BenchScore | None = None
    # The standing rounds a verify of its own graded: a fork stands on its parent's measurements, not its assurance.
    verifies: frozenset[int] = frozenset()
    updated_at: str = ""

    @property
    def verified(self) -> int | None:
        return max(self.verifies, default=None)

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
    | PassGradedRecord
)
_LIMITS = (RunWiringRecord, StandingBudgetRecord)
_Audited = LLMCallRecord | RoundClosedRecord | RoundWarningRecord | RunPhaseRecord
_AUDITED: RecordClasses = get_args(_Audited)


def _init_formula(record: PhaseRecord) -> str | None:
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
        case PassGradedRecord(reading=VerifyReading(), verification=taken):
            held = held._replace(verifies=held.verifies | {taken.arm.round})
        case PassGradedRecord(verification=BenchPass()):
            held = held._replace(bench=None)
        case ArmActRecord() | PhaseRecord() | RoundClosedRecord() | PassGradedRecord():
            pass
        case _:
            assert_never(record)
    return held


@dataclass(slots=True)
class StandingRound:
    """One round of the chain: what was asked of it, and what it ran since it was last entered."""

    number: int
    # Its last close, `landed` at its offset, and the δ scale's reading banked beside it.
    close: RoundClosedRecord | None = None
    series: LevelSeries | None = None
    proposed: RoundProposedRecord | None = None
    # The operator's answer at the arm gate, beside the drafts it answered and never over them.
    submitted: RoundProposedRecord | None = None
    # The cells an operator's skip left a walk at, by its arm and ordinal.
    skipped: dict[tuple[ArmKey, int], int] = field(default_factory=dict)
    # How many labels its rewound entries displaced: run again, it labels its arms on past them.
    labels: int = 0
    # Every arm that walked it, an individual walked in two rounds one of each.
    arms: dict[ArmKey, StandingArm] = field(default_factory=dict)
    # Every pass no arm walks (a bench pass), its rows by the walk fill as an arm's.
    passes: dict[tuple[str, MeasurementRole], CellSheet] = field(default_factory=dict)
    # Each proposed arm's gene sources as its proposal filed them; no entry = none filed (unread).
    sources: dict[ArmKey, list[GeneMatch]] = field(default_factory=dict)
    # Stamped with the round, never placed by the ledger: a round can close more than once.
    decisions: list[DecisionRecord] = field(default_factory=list)
    # How its last measure's rows ran.
    rows_ran: RowsRan | None = None
    # Its launch's, kept as its first close filed it.
    treatment: Treatment | None = None
    # The closure id of the part each role read as it closed, an earlier close's kept past a fork's cut.
    graded_under: dict[RoleWord, str] | None = None

    def entered(self, *, rewound: bool) -> StandingRound:
        """THE entry rule, for the round entered and each past it: nothing it ran stands, and a rewind (a fork's cut)
        drops what was asked of it too."""
        if not rewound:
            asked = StandingRound(self.number, proposed=self.proposed, submitted=self.submitted, labels=self.labels)
            return replace(asked, skipped=self.skipped)
        spots = [arm.state.position for arm in self.arms.values() if arm.state.role.is_proposal]
        past = (spot.idx + 1 for spot in spots if spot is not None and spot.round == self.number)
        return StandingRound(self.number, labels=max(self.labels, *past, 0))

    def arms_by(self, step: Callable[[StandingArm], StandingArm]) -> StandingRound:
        return replace(self, arms={key: step(arm) for key, arm in self.arms.items()})

    def handed(self) -> StandingRound:
        """A copy no later line moves, a closed round's arms without the rows its close states."""
        held = self.arms_by(StandingArm.handed)
        held.skipped, held.sources, held.passes = {**self.skipped}, {**self.sources}, {**self.passes}
        held.decisions = [*self.decisions]
        return held


class StandingRounds(NamedTuple):
    # By number, one a rewind alone left standing included: it holds its labels, and no arm.
    held: dict[int, StandingRound]
    # The first round the chain entered: its root's, or on an own read, the ledger's own first.
    entered: int | None = None

    def at(self, rnd: int) -> StandingRound:
        return self.held.get(rnd) or StandingRound(rnd)

    def through(self, rnd: int) -> dict[str, ArmState]:
        """Every arm of the rounds up to *rnd* by its individual's id, each at its first walk: a round breeds from its
        own arms too."""
        found: dict[str, ArmState] = {}
        for n in sorted(n for n in self.held if n <= rnd):
            for arm in self.held[n].arms.values():
                found.setdefault(arm.state.individual.id, arm.state)
        return found

    def reopened(self, rnd: int, *, rewound: bool) -> StandingRounds:
        """As an entry into *rnd* leaves them: the rounds before it keep all but their arms' rows."""
        held = {
            n: held.entered(rewound=rewound) if n >= rnd else held.arms_by(StandingArm.emptied)
            for n, held in self.held.items()
        }
        return StandingRounds(held, _earliest(self.entered, rnd))

    def walk(self, rnd: int, key: ArmKey) -> int:
        """The ordinal *key*'s next walk in *rnd* opens on."""
        return 0 if (arm := self.at(rnd).arms.get(key)) is None else arm.walk

    def asked(self, rnd: int, key: ArmKey) -> tuple[int, ...]:
        """The sample ids *key*'s walks of *rnd* were asked so far, as their openers filed them."""
        return () if (arm := self.at(rnd).arms.get(key)) is None else arm.asked

    @property
    def answered(self) -> set[str]:
        """The presses whose arms stand banked."""
        banked = (held.submitted for held in self.held.values() if held.submitted is not None)
        return {answer.command_id for answer in banked if answer.command_id is not None}

    def walks_on(self, candidate_id: str) -> bool:
        """The round in flight has a walk of *candidate_id* open or to come: what a skip naming it cuts."""
        walked = (held.arms.get(ArmKey(candidate_id)) for held in self.held.values() if held.close is None)
        return any(
            arm is not None and not arm.state.invalid and isinstance(arm.state, Proposed | Measuring) for arm in walked
        )

    def within(self, own: set[int], entered: int | None) -> StandingRounds:
        """The rounds in *own* alone: what one ledger of the chain ran or restated."""
        return StandingRounds({n: held for n, held in self.held.items() if n in own}, entered)

    @property
    def rounds(self) -> dict[int, RoundClosedRecord]:
        """Each closed round's last close, by number."""
        return {n: held.close for n, held in sorted(self.held.items()) if held.close is not None}

    @property
    def last_closed(self) -> int | None:
        return max(self.rounds, default=None)

    @property
    def standing(self) -> RunStanding | None:
        """The line folded to its LATEST round, never to the last statement: what each close leaves."""
        return line_standing(self.rounds)

    @property
    def level_series(self) -> LevelSeries | None:
        # The run stands where its LATEST round's last statement says, whichever was stated last.
        return None if (last := self.last_closed) is None else self.at(last).series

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
        line = [(n, ids) for n, held in sorted(self.held.items()) if (ids := held.graded_under) is not None]
        parted = {n: [role for role in ids if ids[role] != was[role]] for (_, was), (n, ids) in pairwise(line)}
        return {n: roles for n, roles in parted.items() if roles}

    @property
    def treatment(self) -> Treatment | None:
        """The treatment the round that crowned the line's prompt closed under (`declared_selection`'s round)."""
        return self.at(max(self.crowns, default=-1)).treatment


def _walked_cell(scored: SampleScoredRecord) -> WalkedCell | None:
    return scored.result.facts.address if scored.result.facts.sample_key else None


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
# The lines that move an arm of their round, or are told off its arms.
_ARMED = (ArmRecord, SampleScoredRecord, RoundClosedRecord, RaceStandingRecord, DecisionRecord)
# The acts that made a line go on: what follows one is there because of it, whatever round the line goes back to after.
_WENT_ON = {ArmAct.REWIND, ArmAct.FORK, ArmAct.FORK_ON_DIVERGENCE, ArmAct.NO_DIVERGENCE_CHECK, ArmAct.SET_LIMITS}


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


class Hand(NamedTuple):
    """One act of a person on a line from its round *since* on, its candidate named as that round stood."""

    act: ArmActRecord
    # What they did, after their name.
    said: str
    since: int

    @classmethod
    def of(cls, act: ArmActRecord, arm: StandingArm | None = None, gate: ArmsGate | None = None) -> Hand:
        cut = "a candidate" if arm is None or act.arm is None else arm_name(act.arm, arm.state, act.round or 0).label
        said = ARM_ACT_INFO[act.act].said
        if act.changed and gate is not None:
            wrote = f" and wrote {act.wrote} more" if act.wrote else ""
            said = f"changed {act.changed} of {len(gate.drafts)} drafts{wrote} in round {{round}}"
        elif gate is not None and gate.drafts and not act.wrote:
            said = f"left out some of the {len(gate.drafts)} drafts of round {{round}}"
        return cls(act, said.format(round=act.round, arm=cut, moved=moved_words(act.was, act.now)), act.round or 0)

    @classmethod
    def limits(cls, act: ArmActRecord, axes: Collection[str]) -> list[Hand]:
        """*act*'s move of the caps on *axes*, none where it moved none of them: the money caps are the campaign's, and
        rounds and clock the line's own."""
        was, now = ({axis: cap for axis, cap in caps.items() if axis in axes} for caps in (act.was, act.now))
        return [cls.of(act.model_copy(update={"was": was, "now": now}))] if was != now else []

    @property
    def marks(self) -> bool:
        return ARM_ACT_INFO[self.act.act].marks


class CycleState:
    """THE fold of a cycle's ledger, started from its parent's at a fork's cut (`forked`): its own facts, the rounds its
    chain stands, each round's audit, the chat, the ray and the dashboard. `index.json`, the round files,
    `dashboard.json`, the audit read, the live frames' activity and the ray are views of it; a new ledger fact edits it.
    It reads every line's stamp, so it takes every kind."""

    records: ClassVar[RecordClasses] = tuple(RECORDS.registered().values())
    # What the lists and the tree read of each cycle, kept beside it as it is kept: none of them opens it again.
    parts: ClassVar[tuple[Callable[[CycleState], Any], ...]]

    def __init__(self) -> None:
        self._limits = _RunLimitsFold()
        # The rounds held now, never snapshotted: a view reads it at once and keeps none of it.
        self.standing = StandingRounds({})
        # The chain's last init formula, which a fork's own facts never restate.
        self.formula: str | None = None
        # The run's holds and each narrated line's words, read once, here.
        self.narration = Narration()
        self._dashboard = DashboardFold()
        # The round last entered (a fork's cut, a re-entry's round), the one cursor every part reads.
        self.live: int | None = None
        # What people did to the chain by hand, oldest first, less what they did in a round gone since (`_enter`).
        self.hands: list[Hand] = []
        # The treatment the chain's last launch ran: a close files it for its round, a fork's below its cut.
        self._ran_under: Treatment | None = None
        self._start_own()

    def _start_own(self) -> None:
        """The parts that are this ledger's alone, never its chain's."""
        self.at_offset = -1
        self._facts = CycleFacts()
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
        # The wait on a cell its own walk last filed.
        self._waiting: FlightWaiting | None = None
        # The basis this ledger last filed, which its walks' rows fold under: a fork files its own.
        self.filed_basis: FoldBasis | None = None
        # Each round's cells this ledger's own closes bought (walked, no replay answering): a rewound
        # round buys again; a restatement buys nothing.
        self.bought: dict[int, int] = {}
        # Each row a round closed on, a rewound round's too: whoever wrote after it may have read it.
        self.asked: set[str] = set()

    def forked(self) -> CycleState:
        """A fork's start, its parent's state at the cut: the chain's rounds, arms, holds, narration
        and dashboard carry on; its own facts, standing budget, audits, chat and ray start empty."""
        made = copy.copy(self)
        made._limits = copy.copy(self._limits)
        made._start_own()
        return copy.deepcopy(made)

    def feed(self, record: CycleRecord) -> None:
        live, closed = self.live, record if isinstance(record, RoundClosedRecord) else None
        closes = {} if closed is None else self.standing.rounds
        restated, said = closed is not None and Narration.restates(closed, closes, live), None
        if isinstance(record, Narration.records):
            arms = self._round(rnd).arms if isinstance(record, _ARMED) and (rnd := record.round) is not None else {}
            narrated, moved = cast("NarratedRecord", record), self._moved(record, arms)
            said = self.narration.read(
                self.at_offset, narrated, arms, moved, closes, live, self.filed_basis, self.standing.through
            )
            arms.update(moved)
        self.told = LineSaid(said, restated)
        if closed is not None and not restated:
            walked = closed.cells.values()
            bought = sum(not at.replayed for walk in walked for at in walk)
            self.bought[closed.round] = self.bought.get(closed.round, 0) + bought
            self.asked.update(closed.positions)
        if said is not None and said.lifetime == "status":
            self._status = said
        elif said is not None:
            self._notices = [*(n for n in self._notices if self.narration.lives(n)), said]
        self._ray.feed(self.at_offset, record, said)
        if isinstance(record, RunWiringRecord):
            self._seats.append((self.at_offset, record.seated_by))
            self._ran_under = record.treatment
        if isinstance(record, PhaseRecord):
            self.formula = _init_formula(record) or self.formula
            if isinstance(record.act, MeasureOpened):
                self._round(live or 0).rows_ran = record.act.rows
        # A cycle's last moment is its newest record's, whichever fold takes it.
        facts = self._facts._replace(updated_at=max(self._facts.updated_at, record.timestamp))
        self._facts = _fact(facts, cast("_CycleFact", record)) if isinstance(record, _FACTS) else facts
        if isinstance(record, FlightRecord | RunPhaseRecord):
            self._waiting = record.waiting if isinstance(record, FlightRecord) else None
        if isinstance(record, ArmActRecord) and record.round is None:
            self.hands += Hand.limits(record, CYCLE_AXES)
        if isinstance(record, ArmActRecord) and record.round is not None:
            arm = None if record.arm is None else self.standing.at(record.round).arms.get(record.arm)
            self.hands.append(Hand.of(record, arm, self.narration.gate))
        if isinstance(record, _LIMITS):
            self._limits.feed(record)
        if isinstance(record, _AUDITED):
            self._audit(cast("_Audited", record))
        if isinstance(record, _ROUND_STEPS):
            self._step(cast("_RoundStep", record))
        self._dashboard.feed(record, self.live or 0, self.filed_basis)

    def _round(self, rnd: int) -> StandingRound:
        """Round *rnd* to write on."""
        held = self.standing.held[rnd] = self.standing.at(rnd)
        return held

    def _moved(self, record: CycleRecord, arms: StandingArms) -> dict[ArmKey, StandingArm]:
        """The arms *record* moves off its round's *arms*, as it leaves them."""
        match record:
            case ArmRecord():
                return {record.arm: (arms.get(record.arm) or StandingArm(record.state)).announced(record)}
            case SampleScoredRecord(arm=key) if key is not None:
                if (held := arms.get(key)) is None:
                    raise LookupError(
                        f"a round {record.round} cell names arm {key}, which its own cycle file never "
                        "announced: the SSE tail and the ray fold one file, so each file announces its arms"
                    )
                return {key: held.took(record, row_basis(self.filed_basis, record))}
            case RoundClosedRecord():
                stated = record.arms.items()
                return {key: (arms.get(key) or StandingArm(state)).stated(record, key) for key, state in stated}
        return {}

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
        return ActivityAt.of(self.at_offset, self.narration, self._status, self._notices, self.arms_held())

    def arms_held(self) -> ArmsHeld | None:
        """The arms gate standing now, what its drafts changed read off the rounds."""
        gate, live = self.narration.gate, self.live
        return None if gate is None else ArmsHeld(live, drafts_of(gate.drafts, self.standing.through(live or 0)))

    def _step(self, record: _RoundStep) -> None:
        if isinstance(record, CycleMintedRecord):
            # A fork's mint is its rewound entry at its cut: the rounds below are its parent line's. An offshoot has none.
            if (cut := record.cut_round) is not None:
                self._enter(cut, rewound=True, at=record.timestamp)
            if record.fork is not None and record.fork.direction is ForkDirection.OFFSHOOT:
                self.hands = []
            self.hands += map(Hand.of, record.acts)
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
        if isinstance(record, RoundEnteredRecord):
            self._enter(rnd, rewound=record.rewound, at=record.timestamp)
            return
        held = self._round(rnd)
        match record:
            case LevelSeriesRecord():
                held.series = record.series
            case DecisionRecord():
                held.decisions.append(record)
            case RoundClosedRecord():
                held.close = record.landed(self.at_offset)
                held.treatment = held.treatment or self._ran_under
                if self.filed_basis is not None and not self.told.restated:
                    held.graded_under = role_ids(self.filed_basis.evaluator)
            case RoundProposedRecord(submitted=True):
                held.submitted = record
            case RoundProposedRecord():
                held.proposed = record
            case ArmRecord(arm=key, state=Cut(reason=Skipped(depth=depth), walk=walk)):
                held.skipped[key, walk] = depth
            case ArmRecord(arm=key, state=Cut(walk=walk) | Measured(walk=walk)):
                held.skipped.pop((key, walk), None)
            case ArmRecord():
                pass
            case GeneSourcesRecord():
                held.sources.update(record.arms)
            case SampleScoredRecord():
                # An arm's cells are its rows (`_moved`); a pass's stand by the same fill.
                if record.arm is None and _walked_cell(record) is not None:
                    pass_ = (record.individual_id, record.role)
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
            # A displaced round's audit is no round the cycle ran.
            for audited in (self._calls, self._warned, self._opened, self._closed):
                for n in [n for n in audited if n >= rnd]:
                    del audited[n]
            self._answers = {n for n in self._answers if n < rnd}
            self._facts = self._facts._replace(verifies=frozenset(n for n in self._facts.verifies if n < rnd))
            stay = [hand for hand in self.hands if hand.since < rnd or hand.act.act in _WENT_ON]
            self.hands = [hand._replace(since=min(hand.since, rnd)) for hand in stay]
        self._closed.pop(rnd, None)
        # A round re-entered past its answer keeps when it was first entered.
        if rnd not in self._answers or rnd not in self._opened:
            self._opened[rnd] = at
        self.narration.enter(rnd, self.live)
        self.standing = self.standing.reopened(rnd, rewound=rewound)
        self._own.add(rnd)
        self._own_entered = _earliest(self._own_entered, rnd)
        if rewound or self._launch_entered is None:
            self._launch_entered = rnd
        self.live = rnd

    def _read(self) -> dict[int, StandingRound]:
        """The rounds, each arm with its fold, kept: a reader folds a walking arm once per row it takes."""
        for held in self.standing.held.values():
            held.arms = {key: arm.read() for key, arm in held.arms.items()}
        return self.standing.held

    def facts(self) -> CycleFacts:
        """The cycle's own: its mint, its standing stop and end, its failure and its final."""
        return self._facts

    def run_standing(self) -> RunStanding | None:
        return self.standing.standing

    def asking(self) -> Asking | None:
        """What its score waits on: round 0's walk until it closes, then the bench pass in flight."""
        if not self.standing.rounds:
            for arm in self._read().get(0, StandingRound(0)).arms.values():
                if not isinstance(state := arm.state, Proposed):
                    walked = 0 if arm.fold is None else arm.fold.walked
                    return Asking(state.label, walked, state.expected_samples, None)
            return None
        tests = (c for c in self._dashboard.checks.values() if c.kind is MeasurementRole.BENCH)
        return next((Asking(c.arm.label, c.scored, c.rows, c.level) for c in tests if c.state == "running"), None)

    def waiting_since(self) -> float | None:
        return None if self._waiting is None else self._waiting.since

    def limits(self) -> Budget | None:
        """A fork stands on its parent's wiring and patches until its own."""
        return self._limits.value()

    def resumed_from_round(self) -> int:
        """The round the standing launch entered, else the next: round 0 on a line with no close."""
        entered = self._launch_entered
        return max(self.standing.rounds, default=-1) + 1 if entered is None else entered

    def standing_budget(self) -> StandingBudgetRecord:
        """The cycle's own patches alone, which no fork inherits."""
        return self._limits.standing

    def value(self) -> StandingRounds:
        """A copy of the rounds standing, a closed round's arms without the rows its close states."""
        return self.standing._replace(held={n: held.handed() for n, held in sorted(self._read().items())})

    def own_rounds(self) -> StandingRounds:
        """The rounds this ledger ran or restated, never those it stands on: a rebase fork stands on
        parent rounds it never closed."""
        return self.value().within(self._own, self._own_entered)

    def record_rounds(self) -> StandingRounds:
        """The cycle's own record, as the lineage tree reads it: a sibling fork's lifted rounds are
        its parent's, so its own; a cycle cut from ANOTHER tree, its chain's."""
        minted = self._facts.minted
        return self.value() if minted is not None and minted.cut_from_another_tree else self.own_rounds()

    def dashboard(self) -> LiveDashboard | None:
        """`dashboard.json`: ``None`` before the first `RunWiringRecord`."""
        rounds, held, live = self._read(), self.standing, self.live or 0
        return self._dashboard.composed(
            {n: held.arms for n, held in rounds.items()},
            self.narration.longest_hold,
            self.at_offset,
            held.rounds,
            held.level_series,
            live,
            formula=self.formula,
            graded_parts=None if self.filed_basis is None else self.filed_basis.evaluator.graded_parts,
            error=self._facts.error,
            nodes={node: list(calls) for node, calls in self._calls.get(live, {}).items()},
            rows_ran={n: held.rows_ran for n, held in rounds.items()},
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
    """Whether *record* moves a cycle's index (`index_of`): a fact its fold takes, or a round that stands."""
    if isinstance(record, PhaseRecord):
        return _init_formula(record) is not None
    return isinstance(record, (*_FACTS, *MOVES_ROUNDS))


class StandingCloses:
    """The rounds a cycle's chain stands, by their closes alone: what a pool drawn on another campaign reads, whose
    cells it never folds."""

    records: ClassVar[RecordClasses] = (CycleMintedRecord, RoundEnteredRecord, RoundClosedRecord)

    def __init__(self) -> None:
        self._standing = StandingRounds({})

    def forked(self) -> StandingCloses:
        """Its parent's rounds at the cut, shared: a line replaces them, and writes on none."""
        return copy.copy(self)

    def __deepcopy__(self, memo: dict[int, object]) -> StandingCloses:
        return self.forked()

    def feed(self, record: CycleMintedRecord | RoundEnteredRecord | RoundClosedRecord) -> None:
        held = self._standing
        if isinstance(record, RoundClosedRecord):
            closed = StandingRound(record.round, close=record)
            self._standing = held._replace(held=held.held | {record.round: closed})
        elif (rnd := record.cut_round if isinstance(record, CycleMintedRecord) else record.round) is not None:
            self._standing = held.reopened(rnd, rewound=True)

    def value(self) -> dict[int, RoundClosedRecord]:
        return self._standing.rounds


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
        self._bought.update(at.answer for at in walked if not at.replayed)
        named = [at.answer for at in walked]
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


# Every graded held-out pass of either kind, oldest first; a reader keys it `(kind, arm.key)`.
_Verification = EachOf(PassGradedRecord)


class LedgerSpend(NamedTuple):
    spend: Spend[LineKey]
    by_round: dict[int, Spend[LineKey]]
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
    # Where the error filed just before *last* raised (`cycle_log.py::declare_stop` files the error first).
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
# Every money cap a person moved on any branch, which bounds the campaign.
MOVED_LIMITS: Line[list[ArmActRecord], list[Hand]] = Line(
    EachOf(ArmActRecord),
    list,
    lambda held, own, _: [*held, *(hand for act in own if act.round is None for hand in Hand.limits(act, MONEY_AXES))],
    CAMPAIGN,
)
# Each cycle's OWN appends: a launch banks on the cycle holding the line as it ends.
LAUNCH_CLOCKS = line_concat(EachOf(LaunchClockRecord), SUPERSEDE_LINE)


class LedgerClock:
    """The wall clock a ledger reached at each line: its stamps' running maximum, which a line no fold takes holds."""

    records: ClassVar[RecordClasses] = CycleState.records

    def __init__(self) -> None:
        self.at_offset = -1
        self._at: list[float] = []

    def feed(self, record: CycleRecord) -> None:
        last = self._at[-1] if self._at else float("-inf")
        own = epoch_seconds(record.timestamp)
        self._at.extend([last] * (self.at_offset - len(self._at)))
        self._at.append(last if own is None else max(last, own))

    def value(self) -> tuple[float, ...]:
        return tuple(self._at)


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


def index_of(own: CycleState) -> Callable[..., CycleIndex] | None:
    """A cycle's `index.json` but its name (`read_model.py::read_index`), ``None`` before its own mint. Its own facts are
    its own ledger's; its rounds and formula stand over its chain."""
    facts, standing = own.facts(), own.value()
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
        fitness_formula=own.formula,
        superseded_by=facts.superseded_by,
        taken_forks=sorted(facts.taken_forks),
        rounds=[IndexRound(round=n, health=RoundHealth.of(close)) for n, close in standing.rounds.items()],
        standing=standing.standing,
    )


HANDS = attrgetter("hands")
CycleState.parts = (index_of, HANDS, CycleState.limits, CycleState.standing_budget, CycleState.facts)
_Span = tuple[float, float]
_CallSpan = tuple[str, str, float, float]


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


class SpentSpan(NamedTuple):
    """One ledger's money as a line files it, and whether it is an L4 inner one its root files."""

    money: Money
    enclosed: bool


# Each spend line reads a cycle with its L4 inner cycles (`enclosing`): a send is filed once, and
# priced by its bill on the account's book (`CampaignStore.spend`).
LEDGER_SPEND: Line[Money, list[SpentSpan]] = Line(
    MoneyFold, list, lambda held, own, span: [*held, SpentSpan(filed(own, span), span.enclosed)], enclosing(CHAIN)
)
# Every cycle's spend read whole: what the line has paid.
LINE_SPEND = replace(LEDGER_SPEND, over=enclosing(SUPERSEDE_LINE))


def spans_spend(spans: list[SpentSpan], book: Money) -> LedgerSpend:
    """A spend line's read, its sends priced off the account's *book*: its rounds not clamped by
    a rewind, since a round measured twice cost money both times."""
    priced = [priced_by_round(span.money, book, enclosed=span.enclosed) for span in spans]
    by_round = {
        n: Spend.sum(rounds[n] for rounds in priced if n in rounds)
        for n in sorted({n for rounds in priced for n in rounds})
    }
    return LedgerSpend(
        Spend.sum(by_round.values()),
        by_round,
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
# The rows every round of a line asked, by key, those its rebases left and those an offshoot stands on included.
LINE_ASKED: Line[set[str], set[str]] = Line(
    CycleState, set, lambda held, own, _: held | own, LINE_WALKS, read=lambda state: state.asked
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


# Every fold of a cycle's ledger here: `read_model.py` declares them on the ledger index roster.
CYCLE_FOLDS = (
    LastOf(CycleMintedRecord),
    LastOf(PartitionRecord),
    LastOf(RunWiringRecord),
    LastOf(EvaluatorBoundRecord),
    LastOf(PayersRecord),
    LastOf(ResolvedRunRecord),
    LedgerClock,
    EachOf(ArmActRecord),
    EachOf(LaunchClockRecord),
    CycleState,
    StandingCloses,
    _Answers,
    _Verification,
    BenchOpenFold,
    _PricedKeys,
    _Timeline,
)
