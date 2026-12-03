from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Any, Literal, NamedTuple, Self, get_args

from pydantic import Field, model_validator

from promptpotter.domain.bank import Sample, sample_key
from promptpotter.domain.origin_panel import Reelection
from promptpotter.domain.paired_reading import (
    READING_STATE_INFO,
    ArmName,
    CellSet,
    CellSetBasis,
    CellSetName,
    Estimate,
    MeasuredLift,
    PairedReading,
    ReadingState,
    ReadingStateKind,
    UnreadState,
)
from promptpotter.domain.phases import StopOutcome, StopReason, WalkEnd, stop_reason_outcome
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.scoring import CellGrade
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.errors import SERVED_STATUS
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded


class DatasetSplit(StrictModel):
    bench: int = Field(
        ge=0,
        description="Distinct samples the split ranks away from the search as the bench set, with "
        "every row that repeats one: no optimizer node ever reads one, and the headline is scored "
        "on them. A row the bank declares `held_out` is held out beside them, never counted here.",
    )
    demo: int = Field(
        ge=0,
        description="Distinct samples reserved as the demo pool — the rows an individual's "
        "`shots` name by `Sample.key`, rendered into its prompt as query and ground truth, never "
        "scored.",
    )
    tolerance: int = Field(
        ge=0,
        description="Bench rows a pass may end with no verdict on — a provider fault, or a cell "
        "the formula cannot grade — and still be a reading. Past it the pass reads nothing: a "
        "headline over a population other than the one sent is not the bench score.",
    )


def bench_split(sample_keys: Iterable[str]) -> CellSet:
    return CellSet.of(
        CellSetName.BENCH_SPLIT, CellSetBasis.DECLARED, list(sample_keys), dataset_hash=None
    )


@dataclass(frozen=True)
class BankPartition:
    split: DatasetSplit
    search: tuple[Sample, ...]
    bench: tuple[Sample, ...]
    demo: tuple[Sample, ...]

    @property
    def admitted_ids(self) -> frozenset[int]:
        return frozenset(s.id for s in self.search)

    @property
    def admitted_keys(self) -> frozenset[str]:
        """:attr:`admitted_ids` as the δ scale names them."""
        return frozenset(s.key for s in self.search)

    @property
    def bank(self) -> tuple[Sample, ...]:
        return (*self.search, *self.bench, *self.demo)

    @property
    def bench_rows(self) -> CellSet:
        return bench_split(s.key for s in self.bench)


def partition_bank(bank: Sequence[Sample], split: DatasetSplit, *, seed: int) -> BankPartition:
    """Ranks DISTINCT samples by *seed* and content, never their pin (an L4 instrument re-keys a
    cell, never its rank), so every copy lands on its sample's side."""
    declared = {s.key for s in bank if s.held_out}
    content = {s.key: s.model_dump(include={"query", "ground_truth", "question"}) for s in bank}
    rank = {
        k: (stable_hash([seed, sample_key(**c, source_pin=None)]), k) for k, c in content.items()
    }

    def ordered(rows: Iterable[Sample]) -> tuple[Sample, ...]:
        return tuple(sorted(rows, key=lambda s: rank[s.key]))

    if repeats := sorted(s.id for s in bank if not s.held_out and s.key in declared):
        raise ValueError(
            f"rows {repeats} repeat the content of a bench-only row, so one sample would sit on "
            "both sides of the split."
        )
    keys = sorted({s.key for s in bank} - declared, key=rank.__getitem__)
    held = split.bench + split.demo
    if held >= len(keys):
        raise ValueError(
            f"dataset_split holds out {held} of the {len(keys)} distinct samples it ranks in a "
            f"{len(bank)}-row bank (bench {split.bench}, demo {split.demo}), which leaves the "
            "search none to draw."
        )
    bench_keys = set(keys[: split.bench]) | declared
    demo_keys = set(keys[split.bench : held])
    if unlabelled := sorted(s.id for s in bank if s.key in demo_keys and s.ground_truth is None):
        raise ValueError(
            f"demo rows {unlabelled} carry no ground truth, so they cannot render as a shot: a "
            "verifier-graded bank declares no demo pool."
        )
    return BankPartition(
        split=split,
        search=ordered(s for s in bank if s.key not in bench_keys and s.key not in demo_keys),
        bench=tuple(s for s in bank if s.key in bench_keys),
        demo=tuple(s for s in bank if s.key in demo_keys),
    )


BenchSubject = Literal["origin", "selected"]

# `manual`: only when asked (`held-out`); `at_end`: the origin at launch, the selection at the end;
# `every_adoption`: as `at_end`, the end grading every selection the line adopted.
BenchTrigger = Literal["manual", "at_end", "every_adoption"]


class PassStop(FrozenModel):
    """Why a bench pass holds fewer rows than it was sent on."""

    cause: StopReason | WalkEnd = Field(
        description="The walk's own end, or the run stop that cut the pass: a pause mid-walk, a "
        "spent budget before it was sent."
    )
    warning: str | None = Field(
        description="The backend's dominant warning, where errors ended the pass."
    )

    @property
    def state(self) -> ReadingState:
        """A pause leaves the pass owed, never faulted: a `start-run` sends it again."""
        paused = (
            isinstance(self.cause, StopReason)
            and stop_reason_outcome(self.cause) is StopOutcome.PAUSED
        )
        return ReadingState.PENDING if paused else ReadingState.PASS_STOPPED


BenchColumn = Literal["fitness", "composite"]

BENCH_HEADLINE: BenchColumn = "fitness"

COLUMN_GRADE: dict[BenchColumn, CellGrade] = {"fitness": "fitness", "composite": "objective"}


class OwnLevel(FrozenModel):
    """One individual's own level on one set of rows, in both columns; never one side of a pair."""

    fitness: Estimate | None = Field(
        description="Mean per-row fitness — the hit rate under a scorer that grades each row 0 "
        "or 1 — in the reading scorer's unit: a `rate` where its formula is one matcher's call."
    )
    composite: Estimate | None = Field(
        description="Under the reading scorer's formula, which charges cost and length — so it is "
        "never the change in the hit rate."
    )
    n: int = Field(
        description="Rows carrying a verdict — a miss the prompt caused included: the population "
        "both columns are read over."
    )

    def of(self, column: BenchColumn) -> Estimate | None:
        value: Estimate | None = getattr(self, column)
        return value


class BenchReading(OwnLevel):
    """One individual's bench pass, read under a named scorer."""

    arm: ArmName = Field(description="The arm graded, as its pass names it; round 0 is the origin.")
    reelection: Reelection | None = Field(
        description="Where a layer re-elected `arm` onto its round after its selector closed it: "
        "who, and why. Null on an arm its selector picked."
    )
    sp_hash: str = Field(description="The searchpoint scored — the archive's `prompt_fields_id`.")
    headline: BenchColumn = Field(description="Which column the headline reads.")
    level: Estimate | None = Field(
        description="The headline: this reading in its `headline` column, chosen here so no "
        "surface selects a column of its own. Stamped by :meth:`read` alone."
    )

    @classmethod
    def read(
        cls,
        own: OwnLevel,
        *,
        arm: ArmName,
        reelection: Reelection | None,
        sp_hash: str,
        headline: BenchColumn,
    ) -> Self:
        return cls(
            arm=arm,
            reelection=reelection,
            sp_hash=sp_hash,
            headline=headline,
            level=own.of(headline),
            fitness=own.fitness,
            composite=own.composite,
            n=own.n,
        )

    @property
    def graded_text(self) -> str:
        """THE wording of whom it graded: its arm, and who re-elected it there."""
        stated = self.reelection
        return self.arm.label + ("" if stated is None else f", re-elected by {stated.by.display}")

    @model_validator(mode="after")
    def _level_is_the_headline_column(self) -> Self:
        if self.level != self.of(self.headline):
            raise ValueError("a bench reading's level is its headline column's")
        return self


class PassOutcome(NamedTuple):
    state: ReadingState
    stop: PassStop | None
    scored: int
    expected: int
    reads_before: int | None


class LiveCycleRun(NamedTuple):
    selecting: bool
    # A scoring pass's own lock holds the cycle, a held-out pass's or a verify's.
    passing: bool
    # A bench pass's bracket stands open on the cycle, and a process still holds it.
    pass_open: bool
    ending: StopReason | None
    # ``RunStanding.selection``: the origin until a round selects, ``None`` until round 0 closes.
    selection: ArmName | None
    rounds_closed: int
    # ``RunStanding.reelection``: how a layer re-elected `selection`, where one did.
    reelection: Reelection | None


class PassRefusal(StrEnum):
    """Why a pass on the cycle cannot be asked for now: a held-out pass's, or a verify's
    (`verify_admission` reads the shared ones)."""

    INNER = "inner"
    NO_MANIFEST = "no_manifest"
    HELD_ELSEWHERE = "held_elsewhere"
    # The campaign's own refusals, every run's and pass's on it, read off it and its dataset's
    # definition alone (`admission.py::campaign_refusal`): admission refuses with the same word.
    NOT_ACTIVE = "campaign_not_active"
    # Its dataset resolves to no definition naming a connector: gone, unoffered, or unreadable.
    DEFINITION_UNREAD = "definition_unread"
    # Its dataset's definition now names another connector than the one it was minted on.
    CONNECTOR_MOVED = "connector_moved"
    NO_HOLDOUT = "no_holdout"
    IN_FLIGHT = "in_flight"
    SELECTING = "selecting"
    ORIGIN_UNSCORED = "origin_unscored"
    GRADED = "graded"
    NO_SELECTION = "no_selection"
    # Its reader may not file the pass's kind (`command_kinds.py::filable`): offered nowhere.
    READ_ONLY = "read_only"


PASS_REFUSAL_INFO: Worded[PassRefusal, str] = Worded(
    {
        PassRefusal.INNER: "An inner run is one cell of its outer campaign; no command grades its line.",
        PassRefusal.NO_MANIFEST: "This campaign has no manifest on disk.",
        PassRefusal.HELD_ELSEWHERE: (
            "Another cycle (`held_by`) holds this campaign's line, and the bench grades the "
            "campaign's result. Ask for that cycle."
        ),
        PassRefusal.NOT_ACTIVE: (
            "An archived or deleted campaign scores nothing more; restore an archived one to "
            "grade its line."
        ),
        PassRefusal.DEFINITION_UNREAD: (
            "This campaign's dataset no longer reads as a definition naming a connector, so "
            "nothing grades its line until it does."
        ),
        PassRefusal.CONNECTOR_MOVED: (
            "This campaign's dataset now names another connector than the one it was minted on, "
            "so its line grades on neither. Point the dataset back, or start a fresh campaign."
        ),
        PassRefusal.NO_HOLDOUT: READING_STATE_INFO[ReadingState.NO_HOLDOUT].sentence,
        PassRefusal.IN_FLIGHT: "A pass is scoring this cycle now; its reading lands when it ends.",
        PassRefusal.SELECTING: "The run is still selecting. Pause it or let it end first.",
        PassRefusal.ORIGIN_UNSCORED: (
            "The origin has not been scored, so there is no reference to grade against."
        ),
        PassRefusal.GRADED: "The line's selection is already graded.",
        PassRefusal.NO_SELECTION: "No round closed past the origin, so there is no selection to grade.",
        PassRefusal.READ_ONLY: "You read this run; asking for its passes is not yours.",
    }
)
assert PASS_REFUSAL_INFO.keys() == set(PassRefusal) <= SERVED_STATUS.keys()


class PassAdmission(FrozenModel):
    """Whether asking for a pass on the cycle would be admitted now: a verify's answer whole."""

    can_run: bool = Field(
        description="Whether the pass is admitted now. Every entry point reads this one answer."
    )
    refusal: PassRefusal | None = Field(description="Why not, exactly where `can_run` is false.")

    @model_validator(mode="after")
    def _refusal_fits(self) -> Self:
        if self.can_run is (self.refusal is not None):
            raise ValueError("a refusal is given exactly where the pass cannot be asked for")
        return self


def verify_admission(
    *,
    inner: bool,
    refused: PassRefusal | None,
    run: LiveCycleRun,
    files: bool,
) -> PassAdmission:
    """Read before the verify's own pass holds the cycle, so any pass's lock is one in flight;
    *files* is whether its reader may file a verify (`command_kinds.py::filable`)."""
    refusal = (
        PassRefusal.READ_ONLY
        if not files
        else PassRefusal.INNER
        if inner
        else refused
        if refused is not None
        else PassRefusal.IN_FLIGHT
        if run.passing
        else PassRefusal.SELECTING
        if run.selecting
        else None
    )
    return PassAdmission(can_run=refusal is None, refusal=refusal)


class _BenchStanding(PassAdmission):
    """Where a campaign's bench stands, and whether asking for its pass would be admitted."""

    offered: bool = Field(
        description="Whether the grade control shows: admitted, or a pass still waited on. "
        "Never on an inner run, whose line no command grades."
    )
    subject: BenchSubject | None = Field(
        description="Whose pass `state` names, where one pass decides it."
    )
    held_by: str | None = Field(
        description="The cycle holding the campaign's line, where that is another one."
    )
    stop: PassStop | None
    scored: int | None
    expected: int | None
    reads_before: int | None = Field(
        description="Individuals the archive had graded on these held-out rows when the "
        "selection's pass was sent: each one chosen off a headline spent the holdout. `None` "
        "where no pass of the selection stands."
    )


class ReadBench(_BenchStanding):
    state: Literal[ReadingState.READ]


class UnreadBench(_BenchStanding):
    state: UnreadState


type BenchStatus = Annotated[ReadBench | UnreadBench, Field(discriminator="state")]


def bench_status(
    *,
    trigger: BenchTrigger,
    bench_size: int,
    on_live_cycle: bool,
    inner: bool,
    refused: PassRefusal | None,
    held_by: str | None,
    origin: PassOutcome | None,
    selected: PassOutcome | None,
    run: LiveCycleRun,
    files: bool,
) -> BenchStatus:
    """*refused* is the campaign's own refusal, the one admission refuses a pass with; *files* is
    whether its reader may file the pass (`command_kinds.py::filable`): else it is offered none."""
    subject: BenchSubject | None = None
    decided: PassOutcome | None = None
    outcome = None if run.ending is None else stop_reason_outcome(run.ending)
    unsent = (
        ReadingState.NOT_ASKED
        if trigger == "manual"
        else ReadingState.PENDING
        if outcome is None or outcome is StopOutcome.PAUSED
        else ReadingState.RUN_FAILED
        if outcome is StopOutcome.FAILED
        else ReadingState.NOT_ASKED
    )
    if not on_live_cycle:
        state = ReadingState.HELD_ELSEWHERE
    elif not bench_size:
        state = ReadingState.NO_HOLDOUT
    elif origin is None:
        state = unsent
    elif origin.state is not ReadingState.READ:
        state, subject, decided = origin.state, "origin", origin
    elif selected is None:
        # No round past the origin selected anyone, so no selection's pass is owed: only a failed
        # run says more.
        nothing_selected = unsent is not ReadingState.RUN_FAILED and not run.rounds_closed
        state = ReadingState.NO_SELECTION if nothing_selected else unsent
    else:
        state, decided = selected.state, selected
        subject = None if state is ReadingState.READ else "selected"

    refusal: PassRefusal | None = None
    if not files:
        refusal = PassRefusal.READ_ONLY
    elif inner:
        refusal = PassRefusal.INNER
    elif not on_live_cycle:
        refusal = PassRefusal.NO_MANIFEST if held_by is None else PassRefusal.HELD_ELSEWHERE
    elif refused is not None:
        refusal = PassRefusal(refused.value)
    elif not bench_size:
        refusal = PassRefusal.NO_HOLDOUT
    elif run.pass_open:
        refusal = PassRefusal.IN_FLIGHT
    elif run.selecting:
        refusal = PassRefusal.SELECTING
    elif run.selection is None:
        refusal = PassRefusal.ORIGIN_UNSCORED
    elif state is ReadingState.READ:
        refusal = PassRefusal.GRADED
    elif state is ReadingState.NO_SELECTION:
        refusal = PassRefusal.NO_SELECTION
    offered = refusal is None or (not inner and files and state.kind is ReadingStateKind.WAITING)
    standing: dict[str, Any] = {
        "can_run": refusal is None,
        "refusal": refusal,
        "offered": offered,
        "subject": subject,
        "held_by": held_by,
        "stop": None if decided is None else decided.stop,
        "scored": None if decided is None else decided.scored,
        "expected": None if decided is None else decided.expected,
        "reads_before": None if selected is None else selected.reads_before,
    }
    if state is ReadingState.READ:
        return ReadBench(state=state, **standing)
    return UnreadBench(state=state, **standing)


class CostAbsence(StrEnum):
    """Why a bench lift carries no price."""

    NO_LIFT = "no_lift"
    UNPRICED_TOKENS = "unpriced_tokens"
    ZERO_SPEND = "zero_spend"


COST_ABSENCE_WORDS: Worded[CostAbsence, str] = Worded(
    {
        CostAbsence.NO_LIFT: "no lift to price",
        CostAbsence.UNPRICED_TOKENS: "search tokens unpriced",
        CostAbsence.ZERO_SPEND: "no search spend",
    }
)


class LiftCost(FrozenModel):
    """The headline lift per USD its SEARCH incurred, or why there is none."""

    lift_per_usd: float | None = Field(
        description="Priced on INCURRED spend, never the bill — a replayed cell is billed "
        "nothing, which would price arriving second — and never on the bench's own pass."
    )
    absent: CostAbsence | None

    @model_validator(mode="after")
    def _one_side(self) -> Self:
        if (self.lift_per_usd is None) is (self.absent is None):
            raise ValueError("a lift is priced, or says why it is not")
        return self

    @classmethod
    def of(cls, vs_origin: PairedReading, usd: float | None) -> LiftCost:
        """*usd* is what the search incurred, `None` on unpriced search tokens."""
        if vs_origin.state is not ReadingState.READ:
            return cls(lift_per_usd=None, absent=CostAbsence.NO_LIFT)
        if usd is None or usd <= 0.0:
            unpriced = CostAbsence.UNPRICED_TOKENS if usd is None else CostAbsence.ZERO_SPEND
            return cls(lift_per_usd=None, absent=unpriced)
        return cls(lift_per_usd=vs_origin.headline.estimate.value / usd, absent=None)


class GradedBench(NamedTuple):
    origin: BenchReading
    selected: BenchReading


def unread_bench(state: ReadingState) -> Said:
    """A bench not read, or read on another cycle: its state worded."""
    info = READING_STATE_INFO[state]
    tone: Tone = "warn" if info.fault else "quiet"
    return Said(key="bench", tone=tone, label="bench", value=info.label, detail=info.sentence)


class BenchScore(FrozenModel):
    """The headline: the selection and the origin, scored on a bench set no optimizer node read."""

    bench_size: int
    scorer_id: str = Field(
        description="The grader every number here was read under. A stored copy is a cache of that "
        "reading: a reader under another grader reads the passes again, never this."
    )
    headline: BenchColumn = Field(
        description="Which column the headline reads; `vs_origin.headline` is its lift."
    )
    status: BenchStatus
    origin: BenchReading | None = Field(
        description="The origin's own level; `None` where its pass read nothing."
    )
    selected: BenchReading | None = Field(
        description="The selection's own level — the headline. `None` where its pass read nothing."
    )
    vs_origin: PairedReading = Field(
        description="`selected` over `origin`, paired on the bench rows both scored. "
        "`same_individual` where the origin is the selection: nothing was compared."
    )
    cost: LiftCost

    @model_validator(mode="after")
    def _read_holds_both(self) -> Self:
        if self.status.state is ReadingState.READ and (
            self.origin is None or self.selected is None
        ):
            raise ValueError("a bench that reads holds the origin's level and the selection's")
        return self

    @property
    def graded(self) -> GradedBench | None:
        """The ONE test of whether a bench carries a headline: both levels, exactly where it read."""
        if self.status.state is not ReadingState.READ:
            return None
        assert self.origin is not None and self.selected is not None
        return GradedBench(self.origin, self.selected)

    def lift(self, column: BenchColumn) -> MeasuredLift | None:
        return self.vs_origin.lift(COLUMN_GRADE[column])

    @property
    def said(self) -> Said:
        """THE headline's text on every surface: both levels, each column's lift (`—` where the
        selection is the origin: one pass read twice compares nothing), whom and on how many rows."""
        graded = self.graded
        if graded is None:
            return unread_bench(self.status.state)
        origin, selected = graded
        lifts = [
            f"{column} {lift.estimate.text}"
            for column in get_args(BenchColumn)
            if (lift := self.lift(column)) is not None
        ]
        return Said(
            key="bench",
            tone="quiet",
            label=f"bench {self.headline}",
            value=" → ".join("—" if r.level is None else r.level.point for r in (origin, selected)),
            sub=f"lift {' · '.join(lifts) or '—'}",
            detail=f"origin → {selected.graded_text}, {selected.n} of {self.bench_size} held-out rows",
        )


class BenchCurve(FrozenModel):
    """A line's held-out curve: per round of its budget, the standing selection's headline on the
    bench rows, and its area, paired row by row with the origin's."""

    state: ReadingState = Field(
        description="`read`, or why the area reads nothing: the first unread pass of the origin "
        "and each standing selection, in the order they stood."
    )
    origin: float | None = Field(
        description="The origin's headline on its pass; null where it read nothing."
    )
    levels: list[float | None] = Field(
        description="Per round of the line's round budget, the standing selection's headline, "
        "the last held forward; null where its pass read nothing or was never sent."
    )
    area: MeasuredLift | None = Field(
        description="Per bench row, the standing selection's grade averaged over the budget's "
        "rounds less the origin's, one paired t over the rows every pass scored. Null exactly "
        "where `state` is not `read`; a line that never adopted reads 0."
    )
    rows: dict[str, list[float | None]] = Field(
        description="By `Sample.key`: the origin's headline grade, then the standing selection's "
        "per round; null where unscored."
    )

    @model_validator(mode="after")
    def _area_where_read(self) -> Self:
        if (self.area is None) is (self.state is ReadingState.READ):
            raise ValueError("a curve holds its area exactly where it reads")
        return self
