from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Literal, NamedTuple, Self, TypedDict, Unpack, get_args

from pydantic import Field, computed_field, model_validator

from promptpotter.domain.bank import Sample, sample_key
from promptpotter.domain.paired_reading import (
    READING_STATE_INFO,
    ArmName,
    CellSet,
    CellSetBasis,
    CellSetName,
    Estimate,
    MeasurandUnit,
    MeasuredLift,
    PairedReading,
    ReadingState,
    ReadingStateKind,
    ReadPair,
    UnreadPair,
    UnreadState,
    lift_text,
)
from promptpotter.domain.phases import (
    STOP_REASON_INFO,
    WALK_END_WORDS,
    StopOutcome,
    StopReason,
    WalkEnd,
    stop_reason_outcome,
)
from promptpotter.domain.round_ending import Reelection
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import RoleScope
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
        description="Distinct samples reserved as the demo pool — the rows an individual's `shots` name by "
        "`Sample.key`, rendered into its prompt as query and ground truth, never scored.",
    )
    validation: int = Field(
        ge=0,
        description="Distinct samples ranked away from the search after the bench set and the demo pool, so "
        "neither moves: a gate's held-out set no optimizer node ever reads or draws from. Nothing reads "
        "them until a gate names them.",
    )
    tolerance: int = Field(
        ge=0,
        description="Bench rows a pass may end with no verdict on — a provider fault, or a cell "
        "the formula cannot grade — and still be a reading. Past it the pass reads nothing: a "
        "headline over a population other than the one sent is not the bench score.",
    )


def upload_bench(distinct: int) -> int:
    """The bench an upload of *distinct* samples opens with: a fifth, at most 100, and none below 100 samples."""
    return min(distinct // 5, 100) if distinct >= 100 else 0


def bench_split(sample_keys: Iterable[str], dataset_hash: str) -> CellSet:
    """The bench split of the bank *dataset_hash* names (`PartitionRecord.dataset_hash`, the one record of a bank)."""
    return CellSet.of(CellSetName.BENCH_SPLIT, CellSetBasis.DECLARED, list(sample_keys), dataset_hash=dataset_hash)


@dataclass(frozen=True)
class BankPartition:
    split: DatasetSplit
    search: tuple[Sample, ...]
    bench: tuple[Sample, ...]
    demo: tuple[Sample, ...]
    validation: tuple[Sample, ...]

    @property
    def admitted_ids(self) -> frozenset[int]:
        return frozenset(s.id for s in self.search)

    @property
    def admitted_keys(self) -> frozenset[str]:
        """:attr:`admitted_ids` as the δ scale names them."""
        return frozenset(s.key for s in self.search)

    @property
    def bank(self) -> tuple[Sample, ...]:
        return (*self.search, *self.bench, *self.demo, *self.validation)


def partition_bank(bank: Sequence[Sample], split: DatasetSplit, *, seed: int) -> BankPartition:
    """Ranks DISTINCT samples by *seed* and content, never their pin (an L4 instrument re-keys a
    cell, never its rank), so every copy lands on its sample's side. The demo pool ranks first: a larger bench holds
    out no row a prompt found on the smaller one quotes."""
    declared = {s.key for s in bank if s.held_out}
    content = {s.key: s.model_dump(include={"query", "ground_truth", "question"}) for s in bank}
    rank = {k: (stable_hash([seed, sample_key(**c, source_pin=None)]), k) for k, c in content.items()}

    def ordered(rows: Iterable[Sample]) -> tuple[Sample, ...]:
        return tuple(sorted(rows, key=lambda s: rank[s.key]))

    if repeats := sorted(s.id for s in bank if not s.held_out and s.key in declared):
        raise OperatorInputError(
            f"rows {repeats} repeat the content of a bench-only row, so one sample would sit on "
            "both sides of the split.",
            code="pipeline_config_invalid",
        )
    keys = sorted({s.key for s in bank} - declared, key=rank.__getitem__)
    held = split.demo + split.bench
    unsearched = held + split.validation
    if unsearched >= len(keys):
        raise OperatorInputError(
            f"dataset_split holds out {unsearched} of the {len(keys)} distinct samples it ranks in a {len(bank)}-row "
            f"bank (bench {split.bench}, demo {split.demo}, validation {split.validation}), which leaves the search "
            "none to draw.",
            code="pipeline_config_invalid",
        )
    demo_keys = set(keys[: split.demo])
    bench_keys = set(keys[split.demo : held]) | declared
    validation_keys = set(keys[held:unsearched])
    unsearched_keys = bench_keys | demo_keys | validation_keys
    if unlabelled := sorted(s.id for s in bank if s.key in demo_keys and s.ground_truth is None):
        raise OperatorInputError(
            f"demo rows {unlabelled} carry no ground truth, so they cannot render as a shot: a "
            "verifier-graded bank declares no demo pool.",
            code="pipeline_config_invalid",
        )
    return BankPartition(
        split=split,
        search=ordered(s for s in bank if s.key not in unsearched_keys),
        bench=tuple(s for s in bank if s.key in bench_keys),
        demo=tuple(s for s in bank if s.key in demo_keys),
        validation=tuple(s for s in bank if s.key in validation_keys),
    )


BenchSubject = Literal["origin", "selected"]

# `manual`: only when asked (`held-out`); `at_end`: the origin at launch, the selection at the end;
# `every_adoption`: as `at_end`, the end grading every selection the line adopted.
BenchTrigger = Literal["manual", "at_end", "every_adoption"]


class PassStop(FrozenModel):
    """Why a bench pass holds fewer rows than it was sent on."""

    cause: StopReason | WalkEnd = Field(description="The walk's own end, or the run stop that cut the pass.")
    warning: str | None = Field(description="The backend's dominant warning, where errors ended the pass.")

    @property
    def state(self) -> ReadingState:
        """A pause leaves the pass owed, never faulted: a `start-run` sends it again."""
        paused = isinstance(self.cause, StopReason) and stop_reason_outcome(self.cause) is StopOutcome.PAUSED
        return ReadingState.PENDING if paused else ReadingState.PASS_STOPPED

    @property
    def said(self) -> str:
        cause = self.cause
        return WALK_END_WORDS[cause] if isinstance(cause, WalkEnd) else STOP_REASON_INFO[cause].label


# The roles a level is shown in, each its part of the campaign's evaluator (`scoring.py::GradedParts`).
type BenchColumn = Literal["fitness", "composite"]


class BenchColumnInfo(NamedTuple):
    label: str
    glyph: str
    title: str
    unit: MeasurandUnit


#: IN PICK ORDER — the tiebreak where the elected column is not among those shown.
BENCH_COLUMN_INFO: Worded[BenchColumn, BenchColumnInfo] = Worded(
    {
        "fitness": BenchColumnInfo(
            "fitness",
            "ƒ",
            "Mean per-cell fitness under the scoring formula, over the candidate's measured subset (subset-relative).",
            "score",
        ),
        "composite": BenchColumnInfo(
            "composite",
            "∑",
            "The composite part of the campaign's evaluator (equals fitness under the defaults map).",
            "score",
        ),
    }
)
if set(BENCH_COLUMN_INFO) != set(get_args(BenchColumn.__value__)):
    raise RuntimeError("BENCH_COLUMN_INFO is out of step with BenchColumn (domain/bench.py)")

BENCH_HEADLINE: BenchColumn = "fitness"


class OwnLevel(FrozenModel):
    """One individual's own level on one set of rows, in both columns; never one side of a pair."""

    fitness: Estimate | None = Field(description="Mean per-row fitness in the reading evaluator's fitness part's unit.")
    composite: Estimate | None = Field(description="Under the formula, which charges cost and length: never hit rate.")
    n: int = Field(description="Rows carrying a verdict, a prompt-caused miss included: both columns' population.")

    def role(self, role: BenchColumn) -> Estimate | None:
        return self.fitness if role == "fitness" else self.composite


class BenchReading(OwnLevel):
    """One individual's bench pass, read under a named evaluator."""

    arm: ArmName = Field(description="The arm graded, as its pass names it; round 0 is the origin.")
    reelection: Reelection | None = Field(description="Who re-elected `arm` past its selector, and why; else null.")
    sp_hash: str = Field(description="The searchpoint scored — the archive's `prompt_fields_id`.")
    headline: BenchColumn = Field(description="Which column the headline reads.")
    level: Estimate | None = Field(description="The headline: this reading in its `headline` column, chosen here.")

    @classmethod
    def read(
        cls, own: OwnLevel, *, arm: ArmName, reelection: Reelection | None, sp_hash: str, headline: BenchColumn
    ) -> Self:
        return cls(
            arm=arm,
            reelection=reelection,
            sp_hash=sp_hash,
            headline=headline,
            level=own.role(headline),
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
        if self.level != self.role(self.headline):
            raise ValueError("a bench reading's level is its headline column's")
        return self


class PassOutcome(NamedTuple):
    state: ReadingState
    stop: PassStop | None
    scored: int
    expected: int
    reads_before: int | None


class PairedOutcomes(NamedTuple):
    """A line whose two passes both read, so its pair stands on them."""

    origin: PassOutcome
    selected: PassOutcome
    origin_reading: BenchReading
    selected_reading: BenchReading
    vs_origin: PairedReading


class UnpairedOutcomes(NamedTuple):
    """A line with no pair: a pass read nothing, or the selection's is not banked (`None`). Both
    passes reading here is refused by `UnreadBench`'s state."""

    origin: PassOutcome
    selected: PassOutcome | None
    readings: tuple[BenchReading | None, BenchReading | None]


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
    # ``RunStanding.search_usd``: USD incurred at the last close; ``None`` until round 0 closes or unpriced (never 0).
    search_usd: float | None


class PassRefusal(StrEnum):
    """Why a pass on the cycle cannot be asked for now: a held-out pass's, or a verify's."""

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
            "An archived or deleted campaign scores nothing more; restore an archived one to grade its line."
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
        PassRefusal.ORIGIN_UNSCORED: ("The origin has not been scored, so there is no reference to grade against."),
        PassRefusal.GRADED: "The line's selection is already graded.",
        PassRefusal.NO_SELECTION: "No round closed past the origin, so there is no selection to grade.",
        PassRefusal.READ_ONLY: "You read this run; asking for its passes is not yours.",
    }
)
assert PASS_REFUSAL_INFO.keys() == set(PassRefusal)


class PassAdmission(FrozenModel):
    """Whether asking for a pass on the cycle would be admitted now: a verify's answer whole."""

    can_run: bool = Field(description="Whether the pass is admitted now. Every entry point reads this one answer.")
    refusal: PassRefusal | None = Field(description="Why not, exactly where `can_run` is false.")

    @model_validator(mode="after")
    def _refusal_fits(self) -> Self:
        if self.can_run is (self.refusal is not None):
            raise ValueError("a refusal is given exactly where the pass cannot be asked for")
        return self


def verify_admission(*, inner: bool, refused: PassRefusal | None, run: LiveCycleRun, files: bool) -> PassAdmission:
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


class BenchLineFacts(TypedDict):
    """What `bench_score` reads of a line beside its passes."""

    trigger: BenchTrigger
    bench_size: int
    on_live_cycle: bool
    inner: bool
    # The campaign's own refusal: admission refuses a pass with the same word.
    refused: PassRefusal | None
    held_by: str | None
    run: LiveCycleRun
    # Whether its reader may file the pass (`command_kinds.py::filable`): else it is offered none.
    files: bool


class CostAbsence(StrEnum):
    """Why a bench lift carries no price."""

    NO_LIFT = "no_lift"
    SEARCH_PARTS_UNPRICED = "search_parts_unpriced"
    ZERO_SPEND = "zero_spend"


COST_ABSENCE_WORDS: Worded[CostAbsence, str] = Worded(
    {
        CostAbsence.NO_LIFT: "no lift to price",
        CostAbsence.SEARCH_PARTS_UNPRICED: "search parts unpriced",
        CostAbsence.ZERO_SPEND: "no search spend",
    }
)


class LiftCost(FrozenModel):
    """The headline lift per USD its SEARCH incurred, or why there is none."""

    lift_per_usd: float | None = Field(description="Priced on INCURRED search spend, never the bill nor the bench's.")
    absent: CostAbsence | None

    @model_validator(mode="after")
    def _one_side(self) -> Self:
        if (self.lift_per_usd is None) is (self.absent is None):
            raise ValueError("a lift is priced, or says why it is not")
        return self

    @classmethod
    def of(cls, lift: float | None, usd: float | None) -> LiftCost:
        """*lift* is the headline lift, `None` where none was read; *usd* is what the search incurred, `None` where
        a search part went at no price."""
        if lift is None:
            return cls(lift_per_usd=None, absent=CostAbsence.NO_LIFT)
        if usd is None or usd <= 0.0:
            unpriced = CostAbsence.SEARCH_PARTS_UNPRICED if usd is None else CostAbsence.ZERO_SPEND
            return cls(lift_per_usd=None, absent=unpriced)
        return cls(lift_per_usd=lift / usd, absent=None)


def unread_bench(state: ReadingState) -> Said:
    """A bench not read, or read on another cycle: its state worded."""
    info = READING_STATE_INFO[state]
    tone: Tone = "warn" if info.fault else "quiet"
    return Said(key="bench", tone=tone, label="bench", value=info.label, detail=info.sentence)


def held_out_command(campaign_id: str) -> str:
    """The verb that asks for *campaign_id*'s held-out pass, as a terminal types it."""
    return f"held-out --campaign {campaign_id}"


class _BenchScore(PassAdmission):
    """The headline: the selection and the origin, scored on a bench set no optimizer node read; where the
    campaign's bench stands, and whether asking for its pass would be admitted."""

    bench_size: int
    evaluator_id: str = Field(description="The grader every number here was read under; another grader re-reads.")
    headline: BenchColumn = Field(description="Which column the headline reads; `vs_origin.headline` is its lift.")
    offered: bool = Field(description="Whether the grade control shows: admitted, or a pass waited on; never inner.")
    subject: BenchSubject | None = Field(description="Whose pass `state` names, where one pass decides it.")
    held_by: str | None = Field(description="The cycle holding the campaign's line, where that is another one.")
    stop: PassStop | None
    scored: int | None
    expected: int | None
    reads_before: int | None = Field(description="Individuals graded on these rows before the selection's pass.")
    vs_origin: PairedReading = Field(description="`selected` over `origin`, paired on the bench rows both scored.")
    cost: LiftCost

    @computed_field(description="SERVED: `cost.lift_per_usd` in its lift's word; null beside it.")  # type: ignore[prop-decorator]
    @property
    def lift_per_usd_text(self) -> str | None:
        per, pair = self.cost.lift_per_usd, self.vs_origin
        return None if per is None or not isinstance(pair, ReadPair) else lift_text(per, pair.headline.measurand.unit)


class ReadBench(_BenchScore):
    state: Literal[ReadingState.READ]
    origin: BenchReading = Field(description="The origin's own level.")
    selected: BenchReading = Field(description="The selection's level, the headline.")

    @property
    def said(self) -> Said:
        """THE headline's text on every surface: both levels, each column's lift, whom and on how many rows."""
        lifts = [
            f"{' '.join(lift.measurand.parts)} {lift.estimate.text}"
            for role in get_args(BenchColumn.__value__)
            if (lift := self.vs_origin.lift(role)) is not None
        ]
        return Said(
            key="bench",
            tone="quiet",
            label=f"bench {self.headline}",
            value=" → ".join("—" if r.level is None else r.level.point for r in (self.origin, self.selected)),
            sub=f"lift {' · '.join(lifts) or '—'}",
            detail=f"origin → {self.selected.graded_text}, {self.selected.n} of {self.bench_size} held-out rows",
        )


class UnreadBench(_BenchScore):
    state: UnreadState
    origin: BenchReading | None = Field(description="The origin's own level; `None` where its pass read nothing.")
    selected: BenchReading | None = Field(description="The selection's level; `None` where its pass read nothing.")


type BenchScore = Annotated[ReadBench | UnreadBench, Field(discriminator="state")]


def bench_said(bench: BenchScore, campaign_id: str) -> Said:
    """*campaign_id*'s bench in words, every surface's. One waited on says who sends its pass: one runs now, the run's
    end does, or nobody until it is asked for by its command, named wherever its reader may type it. An origin no other
    prompt stands beside says it stands alone."""
    own = bench.origin
    alone = bench.state is ReadingState.NO_SELECTION or bench.selected == own
    if alone and own is not None and own.level is not None:
        label, sub = f"origin's bench {bench.headline}", "no other prompt is selected to compare"
        detail = f"{own.graded_text}, {own.n} of {bench.bench_size} held-out rows"
        return Said(key="bench", tone="quiet", label=label, value=own.level.point, sub=sub, detail=detail)
    if isinstance(bench, ReadBench):
        return bench.said
    refused = "" if bench.refusal is None else PASS_REFUSAL_INFO[bench.refusal]
    ask = f"`python -m promptpotter {held_out_command(campaign_id)}`"
    if bench.refusal is PassRefusal.IN_FLIGHT:
        value, detail = "running", refused
    elif bench.state is ReadingState.PENDING:
        value, detail = "comes at the end", "The run grades it when it ends."
        detail += f" To have it now: {ask}." if bench.can_run else ""
    elif bench.state is ReadingState.NOT_ASKED:
        value, detail = "not asked for", f"{f'Ask for it: {ask}. ' if bench.offered else ''}{refused}".strip()
    else:
        return unread_bench(bench.state)
    return Said(key="bench", tone="quiet", label="bench", value=value, detail=detail)


class _Standing(TypedDict):
    bench_size: int
    evaluator_id: str
    headline: BenchColumn
    can_run: bool
    refusal: PassRefusal | None
    offered: bool
    subject: BenchSubject | None
    held_by: str | None
    stop: PassStop | None
    scored: int | None
    expected: int | None
    reads_before: int | None
    vs_origin: PairedReading
    cost: LiftCost


def bench_score(
    passes: PairedOutcomes | UnpairedOutcomes | None,
    /,
    *,
    evaluator_id: str,
    usd: float | None,
    cell_set: CellSet | None,
    instrument_id: str | None,
    **line: Unpack[BenchLineFacts],
) -> BenchScore:
    """THE constructor of a line's bench. *passes* is ``None`` where the line banked none; only a pair reads,
    and only on its live cycle. *usd* is what the search incurred (`LiftCost.of`); *cell_set* and
    *instrument_id* name what an unpaired line's `UnreadPair` tried."""
    run, held_by = line["run"], line["held_by"]
    subject: BenchSubject | None = None
    decided: PassOutcome | None = None
    selected = None if passes is None else passes.selected
    outcome = None if run.ending is None else stop_reason_outcome(run.ending)
    unsent = (
        ReadingState.NOT_ASKED
        if line["trigger"] == "manual"
        else ReadingState.PENDING
        if outcome is None or outcome is StopOutcome.PAUSED
        else ReadingState.RUN_FAILED
        if outcome is StopOutcome.FAILED
        else ReadingState.NOT_ASKED
    )
    if not line["on_live_cycle"]:
        state = ReadingState.HELD_ELSEWHERE
    elif not line["bench_size"]:
        state = ReadingState.NO_HOLDOUT
    elif passes is None:
        state = unsent
    elif passes.origin.state is not ReadingState.READ:
        state, subject, decided = passes.origin.state, "origin", passes.origin
    elif selected is None:
        # No round past the origin selected anyone, so no selection's pass is owed: only a failed run says more.
        nothing_selected = unsent is not ReadingState.RUN_FAILED and not run.rounds_closed
        state = ReadingState.NO_SELECTION if nothing_selected else unsent
    else:
        state, decided = selected.state, selected
        subject = None if state is ReadingState.READ else "selected"
    if state is ReadingState.PENDING:
        # A pass a pause cut is owed by whoever sends the line's next one, as if it was never sent.
        state = unsent

    refusal: PassRefusal | None = None
    inner, files = line["inner"], line["files"]
    if run.pass_open and line["on_live_cycle"]:
        refusal = PassRefusal.IN_FLIGHT
    elif not files:
        refusal = PassRefusal.READ_ONLY
    elif inner:
        refusal = PassRefusal.INNER
    elif not line["on_live_cycle"]:
        refusal = PassRefusal.NO_MANIFEST if held_by is None else PassRefusal.HELD_ELSEWHERE
    elif line["refused"] is not None:
        refusal = line["refused"]
    elif not line["bench_size"]:
        refusal = PassRefusal.NO_HOLDOUT
    elif run.selecting:
        refusal = PassRefusal.SELECTING
    elif run.selection is None:
        refusal = PassRefusal.ORIGIN_UNSCORED
    elif state is ReadingState.READ:
        refusal = PassRefusal.GRADED
    elif state is ReadingState.NO_SELECTION:
        refusal = PassRefusal.NO_SELECTION
    offered = refusal is None or (not inner and files and state.kind is ReadingStateKind.WAITING)

    def standing(vs_origin: PairedReading) -> _Standing:
        return _Standing(
            bench_size=line["bench_size"],
            evaluator_id=evaluator_id,
            headline=BENCH_HEADLINE,
            can_run=refusal is None,
            refusal=refusal,
            offered=offered,
            subject=subject,
            held_by=held_by,
            stop=None if decided is None else decided.stop,
            scored=None if decided is None else decided.scored,
            expected=None if decided is None else decided.expected,
            reads_before=None if selected is None else selected.reads_before,
            vs_origin=vs_origin,
            cost=LiftCost.of(vs_origin.headline.estimate.value if isinstance(vs_origin, ReadPair) else None, usd),
        )

    if isinstance(passes, PairedOutcomes):
        pair = standing(passes.vs_origin)
        if state is ReadingState.READ:
            return ReadBench(state=state, origin=passes.origin_reading, selected=passes.selected_reading, **pair)
        return UnreadBench(state=state, origin=passes.origin_reading, selected=passes.selected_reading, **pair)
    if state is ReadingState.READ:
        raise ValueError("a bench reads only as a pair of passes that both read")
    origin, chosen = (None, None) if passes is None else passes.readings
    unpaired = UnreadPair(state=state, cell_set=cell_set, scope=RoleScope.BENCH, instrument_id=instrument_id)
    return UnreadBench(state=state, origin=origin, selected=chosen, **standing(unpaired))


class BenchCurve(FrozenModel):
    """A line's held-out curve: per budget round the standing selection's bench headline, and its area."""

    state: ReadingState = Field(description="`read`, or the first unread pass's state, in the order they stood.")
    origin: float | None = Field(description="The origin's headline on its pass; null where it read nothing.")
    levels: list[float | None] = Field(description="Per budget round, the standing selection's headline; null unread.")
    # Per row, the selection's grade averaged over rounds less the origin's: one paired t over rows all passes scored.
    area: MeasuredLift | None = Field(description="Null exactly where `state` is not `read`; never adopting reads 0.")
    rows: dict[str, list[float | None]] = Field(description="By `Sample.key`: origin's grade, then the selection's.")

    @model_validator(mode="after")
    def _area_where_read(self) -> Self:
        if (self.area is None) is (self.state is ReadingState.READ):
            raise ValueError("a curve holds its area exactly where it reads")
        return self
