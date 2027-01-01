from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from enum import StrEnum
from functools import cached_property, partial
from typing import TYPE_CHECKING, Literal, NamedTuple, Self, get_args

from pydantic import Field, computed_field, model_validator

from promptpotter.domain.bank import Sample, sample_key
from promptpotter.domain.money_text import usd_said
from promptpotter.domain.paired_reading import (
    READING_STATE_INFO,
    ArmName,
    CellSet,
    CellSetBasis,
    CellSetName,
    Estimate,
    PairedReading,
    ReadingState,
    ReadingStateKind,
    ReadPair,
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
from promptpotter.domain.said import Said
from promptpotter.domain.scoring import GradedParts
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.units import level_text, lift_number, lift_text, numbered
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    from promptpotter.domain.run_standing import RunStanding


class DatasetSplit(StrictModel):
    bench: int = Field(
        ge=0,
        description="The test set: how many distinct questions are ranked into it, with every row that repeats "
        "one. No optimizer node ever reads one, and the final result is read on them. A row the dataset "
        "declares `held_out` joins them, never counted here.",
    )
    demo: int = Field(
        ge=0,
        description="Distinct samples reserved as the demo pool — the rows an individual's `shots` name by "
        "`Sample.key`, rendered into its prompt as query and ground truth, never scored.",
    )
    tolerance: int = Field(
        ge=0,
        description="Test questions a pass may end with no verdict on — a provider fault, or a cell "
        "the formula cannot grade — and still be a reading. Past it the pass reads nothing: a "
        "result over other questions than those sent is not the final one.",
    )


def upload_bench(distinct: int) -> int:
    """The bench an upload of *distinct* samples opens with: a fifth, at most 100, and none below 100 samples."""
    return min(distinct // 5, 100) if distinct >= 100 else 0


# The most of a run's budget its held-out passes take: past a quarter, each round the search loses buys the reading
# a point or two of error.
HELD_OUT_SHARE = 0.25


def bench_split(sample_keys: Iterable[str]) -> CellSet:
    return CellSet.of(CellSetName.BENCH_SPLIT, CellSetBasis.DECLARED, list(sample_keys))


@dataclass(frozen=True)
class BankPartition:
    split: DatasetSplit
    # Every row the bench and the demo pool leave, ranked: what a run learns from, `shown` or raced.
    training: tuple[Sample, ...]
    bench: tuple[Sample, ...]
    demo: tuple[Sample, ...]
    shown_ids: frozenset[int] = frozenset()

    @cached_property
    def search(self) -> tuple[Sample, ...]:
        """What the races ask."""
        return tuple(s for s in self.training if s.id not in self.shown_ids)

    @cached_property
    def shown(self) -> tuple[Sample, ...]:
        """What a writer reads, its right answers beside it, so no race asks one."""
        return tuple(s for s in self.training if s.id in self.shown_ids)

    @property
    def opening(self) -> tuple[Sample, ...]:
        """What the start prompt is asked: written before any writer read a row, it spends none a race could ask."""
        return self.shown or self.search

    @property
    def admitted_keys(self) -> frozenset[str]:
        """The rows the δ scale reads a level on."""
        return frozenset(s.key for s in self.search)

    @property
    def bank(self) -> tuple[Sample, ...]:
        return (*self.training, *self.bench, *self.demo)

    @cached_property
    def answered(self) -> frozenset[str]:
        """Its training questions that hold a right answer, which alone a writer is shown."""
        return frozenset(s.question_key for s in self.training if s.ground_truth is not None)

    def showing(self, questions: int, *, read: frozenset[str]) -> BankPartition:
        """It with *questions* of its `answered` set aside for a writer: each one *read* by a run before, however many,
        then those its check-in's model read (`Sample.held_out` false), then as ranked."""
        first = sorted(self.training, key=lambda s: (s.question_key not in read, s.held_out is not False))
        keys = [key for key in dict.fromkeys(s.question_key for s in first) if key in self.answered]
        kept = set(keys[: max(questions, len(read & self.answered))])
        return replace(self, shown_ids=frozenset(s.id for s in self.training if s.question_key in kept))

    def asking(self, rows: int, *, seed: int) -> BankPartition:
        """Its bench at *rows* samples *seed* ranks, a smaller one inside each larger; what it drops no pass asks."""
        kept = set(sorted({s.key for s in self.bench}, key=lambda key: stable_hash([seed, key]))[:rows])
        return replace(self, bench=tuple(s for s in self.bench if s.key in kept))


def ranked(rows: Iterable[Sample], *, seed: int) -> tuple[Sample, ...]:
    """*rows* by *seed* and content, never their pin: an L4 instrument re-keys a cell, never its rank."""

    def rank(s: Sample) -> tuple[str, str]:
        content = s.model_dump(include={"query", "ground_truth", "question"})
        return stable_hash([seed, sample_key(**content, source_pin=None)]), s.key

    return tuple(sorted(rows, key=rank))


def partition_bank(
    bank: Sequence[Sample], split: DatasetSplit, *, seed: int, read: frozenset[str] = frozenset()
) -> BankPartition:
    """Takes DISTINCT samples as `ranked`, so every copy lands on its sample's side; a row a person added, or its source
    holds out, is ranked nowhere, a question *read* by the line it starts from is passed over for the bench, and a row
    taken out, or kept from the bench (`held_out` false), leaves its place there empty. The demo pool ranks first: a
    larger bench holds out no row a prompt found on the smaller one quotes."""
    declared, kept = {s.key for s in bank if s.held_out}, {s.key for s in bank if s.held_out is False}
    asked = [s for s in bank if not s.taken_out]
    if repeats := sorted(s.id for s in bank if not s.held_out and s.key in declared):
        raise OperatorInputError(
            f"rows {repeats} repeat a row the dataset keeps for the test set, so one question would sit in "
            "both the training set and the test set.",
            code="pipeline_config_invalid",
        )
    order = ranked(bank, seed=seed)
    question = {s.key: s.question_key for s in order if not s.added and s.key not in declared}
    keys, held = list(question), split.demo + split.bench
    demo_keys = set(keys[: split.demo])
    unread = [key for key in keys[split.demo :] if key not in kept and question[key] not in read]
    places = split.bench - len(kept.intersection(keys[split.demo : held]))
    if len(unread) < places and read:
        raise OperatorInputError(
            f"the test set asks for {split.bench} questions, and the run this starts from has read all but "
            f"{len(unread)}, which alone may join it: set `config.dataset_split.bench` to at most {len(unread)}, or "
            "add questions.",
            code="pipeline_config_invalid",
        )
    bench_keys = set(unread[:places]) | declared
    training = tuple(s for s in order if not s.taken_out and s.key not in bench_keys | demo_keys)
    if held > len(keys) or not training:
        raise OperatorInputError(
            f"`dataset_split` takes {held} of the {len(keys)} distinct questions of a {len(bank)}-row dataset "
            f"(test set {split.bench}, demo {split.demo}), which leaves the training set none.",
            code="pipeline_config_invalid",
        )
    if unlabelled := sorted(s.id for s in bank if s.key in demo_keys and s.ground_truth is None):
        raise OperatorInputError(
            f"demo rows {unlabelled} carry no ground truth, so they cannot render as a shot: a "
            "verifier-graded bank declares no demo pool.",
            code="pipeline_config_invalid",
        )
    return BankPartition(
        split=split,
        training=training,
        bench=tuple(s for s in asked if s.key in bench_keys),
        demo=tuple(s for s in asked if s.key in demo_keys),
    )


BenchSubject = Literal["origin", "selected"]

# `manual`: both passes set aside, neither sent until asked (`final-test`); `at_end`: the origin at launch, the
# selection at the end; `every_adoption`: as `at_end`, the end grading every selection the line adopted.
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


def level_on(level: Estimate | None, n: int | None, noun: str) -> str:
    """A level, and on how many of which questions."""
    read = "— of" if level is None else f"{level.point} {'of' if level.unit == 'rate' else 'over'}"
    return f"{read} {numbered(n, noun)}"


class OwnLevel(FrozenModel):
    """One individual's own level on one set of rows; never one side of a pair."""

    graded_parts: GradedParts = Field(description="The part it reads, by its own name.")
    fitness: Estimate | None = Field(description="Mean per-row fitness in the reading evaluator's fitness part's unit.")
    n: int = Field(description="Rows carrying a verdict, a prompt-caused miss included.")


class BenchReading(OwnLevel):
    """One individual's bench pass, read under a named evaluator."""

    arm: ArmName = Field(description="The arm graded, as its pass names it; round 0 is the origin.")
    reelection: Reelection | None = Field(description="Who re-elected `arm` past its selector, and why; else null.")
    sp_hash: str = Field(description="The searchpoint scored — the archive's `prompt_fields_id`.")

    @property
    def graded_text(self) -> str:
        """THE wording of whom it graded: its arm, and who re-elected it there."""
        stated = self.reelection
        return self.arm.label + ("" if stated is None else f", re-elected by {stated.by.display}")

    @property
    def said(self) -> str:
        return level_on(self.fitness, self.n, "test question")


class LiveCycleRun(NamedTuple):
    selecting: bool
    # A scoring pass's own lock holds the cycle, a held-out pass's or a verify's.
    passing: bool
    # A bench pass's bracket stands open on the cycle, and a process still holds it.
    pass_open: bool
    ending: StopReason | None
    # ``None`` until round 0 closes.
    standing: RunStanding | None


class PassRefusal(StrEnum):
    """Why a pass on the cycle cannot be asked for now: a held-out pass's, or a verify's."""

    INNER = "inner"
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
        PassRefusal.HELD_ELSEWHERE: (
            "Another cycle (`held_by`) holds this campaign's line, and the final test grades the "
            "campaign's result. Ask for that cycle."
        ),
        PassRefusal.NOT_ACTIVE: (
            "An archived or deleted campaign scores nothing more; restore an archived one to grade its line."
        ),
        PassRefusal.DEFINITION_UNREAD: (
            "This campaign's dataset is gone or cannot be read, so nothing grades its line until it is restored."
        ),
        PassRefusal.CONNECTOR_MOVED: (
            "This campaign's dataset now names another connector than the one it was minted on, "
            "so its line grades on neither. Point the dataset back, or start a fresh campaign."
        ),
        PassRefusal.NO_HOLDOUT: READING_STATE_INFO[ReadingState.NO_HOLDOUT].sentence,
        PassRefusal.IN_FLIGHT: "A pass is scoring this cycle now; its reading lands when it ends.",
        PassRefusal.SELECTING: "The run is still selecting. Ask again once it has paused or ended.",
        PassRefusal.ORIGIN_UNSCORED: "The origin is unscored or judged unhealthy, so nothing stands to grade against.",
        PassRefusal.GRADED: "The line's selection is already graded.",
        PassRefusal.NO_SELECTION: "No round closed past the origin, so there is no selection to grade.",
        PassRefusal.READ_ONLY: "You read this run; asking for its passes is not yours.",
    }
)
assert PASS_REFUSAL_INFO.keys() == set(PassRefusal)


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

    lift_per_usd: float | None = Field(
        description="Priced on INCURRED search spend, never the bill nor the final test's."
    )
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


#: What the test set alone says of one prompt, and its one word while no test ran.
FINAL_RESULT, NOT_TESTED = "Final result", "not tested yet"


type RaisedLimit = Literal["usd", "tokens", "rounds", "wall_clock_s"]


class RaisedLimitInfo(NamedTuple):
    flag: str
    label: str


#: Each limit a run may have ended on, as a terminal and a box ask for a higher one.
RAISED_LIMIT_INFO: Worded[RaisedLimit, RaisedLimitInfo] = Worded(
    {
        "usd": RaisedLimitInfo("--max-usd USD", "New limit in dollars, what it already spent included"),
        "tokens": RaisedLimitInfo("--max-tokens N", "New limit in tokens, what it already used included"),
        "rounds": RaisedLimitInfo("--max-rounds N", "New limit in rounds, those it already ran included"),
        "wall_clock_s": RaisedLimitInfo("--max-wall-clock S", "New limit in seconds, for the next launch"),
    }
)
assert RAISED_LIMIT_INFO.keys() == set(get_args(RaisedLimit.__value__))


class BenchOffer(FrozenModel):
    """A final test an ended line was not sent, waiting for its answer: run it, raise the limit, or skip it."""

    usd: float | None = Field(description="Expected, at what the run measured a cell cost; null where nothing says.")
    compared: bool = Field(description="A comparison's root, whose price is its own alone.")
    raises: RaisedLimit = Field(description="The limit the run ended on, dollars where it ended on none.")
    unspent: bool = Field(description="The run stopped before its money limit: its next call did not fit in the rest.")

    @property
    def said(self) -> str:
        """The offer in one line, every surface's."""
        test = "The run stopped before its limit, and the final test" if self.unspent else "The final test"
        of = " of this root" if self.compared else ""
        costs = "has no known price" if self.usd is None else f"costs about {usd_said(self.usd)}"
        return f"{test}{of} {costs} and is sent only if you ask."


class BenchScore(FrozenModel):
    """The final result: the selection and the origin, scored on the test set no optimizer node read; where the
    campaign's final test stands, and whether asking for its pass would be admitted."""

    refusal: PassRefusal | None = Field(description="Why its pass cannot be asked for now; null where it can.")
    offer: BenchOffer | None = Field(description="The test it ended without, unanswered; null once run or skipped.")
    bench_size: int
    evaluator_id: str = Field(description="The grader every number here was read under; another grader re-reads.")
    subject: BenchSubject | None = Field(description="Whose pass `state` names, where one pass decides it.")
    held_by: str | None = Field(description="The cycle holding the campaign's line, where that is another one.")
    stop: PassStop | None
    scored: int | None
    expected: int | None
    reads_before: int | None = Field(description="Individuals graded on these rows before the selection's pass.")
    vs_origin: PairedReading = Field(description="`selected` over `origin`, paired on the test questions both scored.")
    cost: LiftCost
    state: ReadingState = Field(description="`read` exactly where both passes read, else why they do not.")
    origin: BenchReading | None = Field(description="The origin's own level; `None` where its pass read nothing.")
    selected: BenchReading | None = Field(
        description="The selection's level, the headline; `None` where its pass read nothing."
    )

    @computed_field(description="SERVED: `cost.lift_per_usd` in its lift's word; null beside it.")  # type: ignore[prop-decorator]
    @property
    def lift_per_usd_text(self) -> str | None:
        per, pair = self.cost.lift_per_usd, self.vs_origin
        return None if per is None or not isinstance(pair, ReadPair) else lift_text(per, pair.headline.measurand.unit)

    @property
    def waits(self) -> bool:
        """Its final test is offered, to a reader who may answer now."""
        return self.offer is not None and self.refusal is None

    @property
    def untested(self) -> bool:
        """Nobody has asked the test set, and nothing broke."""
        return self.state.kind is ReadingStateKind.WAITING or self.state is ReadingState.SKIPPED

    @model_validator(mode="after")
    def _reads_where_both_passes_do(self) -> Self:
        if (self.state is ReadingState.READ) is (self.origin is None or self.selected is None):
            raise ValueError("a bench reads exactly where both its passes read")
        if self.state is not ReadingState.READ and self.vs_origin.state is not self.state:
            raise ValueError("an unread bench's pair is unread for the bench's own reason")
        return self


def unread_bench(bench: BenchScore) -> Said:
    """Why a compared campaign's bench reads no pair; an origin no other prompt stands beside says it stands alone."""
    said, info = partial(Said, key="bench", tone="quiet", label=FINAL_RESULT), READING_STATE_INFO[bench.state]
    if bench.origin is not None and bench.state is ReadingState.NO_SELECTION:
        return said(value=bench.origin.said, detail="the start prompt: no other is selected to compare")
    if bench.refusal is PassRefusal.IN_FLIGHT:
        return said(value="running", detail=PASS_REFUSAL_INFO[bench.refusal])
    detail = bench.offer.said if bench.offer is not None and bench.waits else info.sentence
    return said(value=NOT_TESTED if bench.untested else info.label, detail=detail)


class Asking(NamedTuple):
    """The pass a run's score waits on, as far as it is: the start prompt's first, then the final test's."""

    arm: str
    scored: int
    rows: int
    level: Estimate | None


def _between(read: Estimate | None) -> str | None:
    if read is None or read.ci_lo is None or read.ci_hi is None:
        return None
    text = level_text if read.form == "level" else lift_number
    return f"between {text(read.ci_lo, read.unit)} and {text(read.ci_hi, read.unit)}"


def result_said(bench: BenchScore | None, standing: RunStanding | None, asking: Asking | None) -> Said:
    """THE score of a run, every surface's: the start's level, then the kept prompt's. Read on the test set once both
    were asked it, on the training questions until then, which its `sub` says, as it does where the test cannot tell the
    gain from chance; *bench* is ``None`` where none was read."""
    said = partial(Said, key="result", tone="quiet", label="Result")
    if standing is None:
        return said(value="—", detail=asking and f"{asking.scored} of {asking.rows} start questions answered")
    if asking is not None and bench is not None and bench.refusal is PassRefusal.IN_FLIGHT:
        point, detail = asking.level and asking.level.point, f"{asking.arm} is being asked the test set."
        return said(value=f"{point or '—'} so far", sub=f"{asking.scored} of {asking.rows}", detail=detail)
    if bench is not None and bench.origin is not None and bench.state in (ReadingState.READ, ReadingState.NO_SELECTION):
        start, won = bench.origin, bench.selected
        kept = won is not None and won.arm.key != start.arm.key
        levels, notes = [start.fitness], [numbered(start.n, "test question")]
        if won is not None and kept:
            levels, notes = [start.fitness, won.fitness], [numbered(won.n, "test question")]
            if (lift := bench.vs_origin.lift("fitness")) is not None:
                notes.append(", ".join(filter(None, (f"Gain {lift.estimate.point}", _between(lift.estimate)))))
                said = partial(said, sub=None if lift.side == "above" else "no clear gain")
            arm = pick if (pick := standing.selection) is not None and pick.key == won.arm.key else won.arm
            notes.append(f"Winner: {arm.label}, round {arm.round}")  # Its name here: a pass may bear the parent's.
    else:
        kept = standing.selection is not None and standing.selection.round > 0
        levels = [standing.start, standing.level] if kept else [standing.start]
        read = numbered(None if levels[-1] is None else levels[-1].n, "training question")
        notes = [f"From {read}" if (ends := _between(levels[-1])) is None else f"{ends.capitalize()}, from {read}"]
        notes += ["Each round asks other questions"] if kept else []
        said = partial(said, sub="estimate")
        if bench is not None:
            info, holds_none = READING_STATE_INFO[bench.state], bench.state is ReadingState.NO_HOLDOUT
            unread = "This run has no test set" if holds_none else info.sentence.removesuffix(".")
            notes.append("The test set has not been asked" if bench.untested else unread)
            said = partial(said, tone="warn" if info.fault else "quiet")
    if not kept and standing.rounds_closed:
        notes.append("No prompt beat the start")
    points = ("—" if level is None else level.point for level in levels)
    return said(value=" → ".join(points), detail=". ".join(notes) + ".")
