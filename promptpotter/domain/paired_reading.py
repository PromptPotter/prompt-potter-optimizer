"""Imports no sibling that reads a round. A banked, hashed reading holds facts; its words are computed fields,
which no file and no digest holds (`strict_model.py::filed_dump`)."""

import math
from collections.abc import Collection, Mapping
from enum import StrEnum
from statistics import NormalDist
from typing import Annotated, Literal, NamedTuple, NewType, Self, assert_never, get_args

from pydantic import Field, computed_field, model_validator

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.l4.inner_origin import inner_origin_of
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.said import Tone
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import InputAuthor
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
from promptpotter.shared.worded import Worded


class ReadingStateKind(StrEnum):
    READ = "read"
    # Nothing is wrong: the read has not been asked for, or has not landed.
    WAITING = "waiting"
    # No pair exists here to read, so none was owed: a re-run meets the same answer.
    UNPAIRED = "unpaired"
    # A pair exists and its reading was owed: a member's cells never arrived, or do not suffice.
    ABSENT = "absent"
    # Both members hold cells, and differencing them would mean nothing.
    REFUSED = "refused"


# Marked: a state's kind decides the round's advance, and so the stall a prompt reports; its words
# (`READING_STATE_INFO`) are unmarked, so no prompt's closure reaches them.
class ReadingState(StrEnum):
    """Whether a pair was read, and the ONE reason it was not."""

    READ = "read"
    NOT_ASKED = "not_asked"
    PENDING = "pending"
    # The bench's own: its pass was offered, and declined for good.
    SKIPPED = "skipped"
    NOT_HELD = "not_held"
    # The origin panel's own: `CampaignConfig.origin_panel_cells` is 0.
    NOT_TURNED_ON = "not_turned_on"
    # The bench's own: the campaign's split holds no rows out to grade on.
    NO_HOLDOUT = "no_holdout"
    HELD_ELSEWHERE = "held_elsewhere"
    PASS_STOPPED = "pass_stopped"
    PAST_TOLERANCE = "past_tolerance"
    MEMBER_UNSCOREABLE = "member_unscoreable"
    UNDER_TWO_CELLS = "under_two_cells"
    NO_SELECTION = "no_selection"
    # One individual on one pass. Never a 0.0 lift: nothing was compared.
    SAME_INDIVIDUAL = "same_individual"
    # A selector ranked its arms by its own rule: no pair decided the round (`UnreadPair.ranked_by`).
    RANKED = "ranked"
    RUN_FAILED = "run_failed"
    SCOPE_DIFFERS = "scope_differs"
    MEASURAND_DIFFERS = "measurand_differs"
    DATASET_DIFFERS = "dataset_differs"
    CELL_SET_DIFFERS = "cell_set_differs"
    INSTRUMENT_DIFFERS = "instrument_differs"

    @property
    def kind(self) -> ReadingStateKind:
        match self:
            case ReadingState.READ:
                return ReadingStateKind.READ
            case ReadingState.NOT_ASKED | ReadingState.PENDING:
                return ReadingStateKind.WAITING
            case (
                ReadingState.SKIPPED
                | ReadingState.NOT_HELD
                | ReadingState.NOT_TURNED_ON
                | ReadingState.NO_HOLDOUT
                | ReadingState.HELD_ELSEWHERE
                | ReadingState.NO_SELECTION
                | ReadingState.SAME_INDIVIDUAL
                | ReadingState.RANKED
            ):
                return ReadingStateKind.UNPAIRED
            case (
                ReadingState.PASS_STOPPED
                | ReadingState.PAST_TOLERANCE
                | ReadingState.MEMBER_UNSCOREABLE
                | ReadingState.UNDER_TWO_CELLS
                | ReadingState.RUN_FAILED
            ):
                return ReadingStateKind.ABSENT
            case (
                ReadingState.SCOPE_DIFFERS
                | ReadingState.MEASURAND_DIFFERS
                | ReadingState.DATASET_DIFFERS
                | ReadingState.CELL_SET_DIFFERS
                | ReadingState.INSTRUMENT_DIFFERS
            ):
                return ReadingStateKind.REFUSED
            case _:
                assert_never(self)


class ReadingStateInfo(NamedTuple):
    """SERVED on every scope a pair is read in; ``fault``: something owed the reading broke, so a surface sounds it."""

    label: str
    sentence: str
    fault: bool


READING_STATE_INFO: Worded[ReadingState, ReadingStateInfo] = Worded(
    {
        ReadingState.READ: ReadingStateInfo("read", "Read on the cells both members scored.", False),
        ReadingState.NOT_ASKED: ReadingStateInfo(
            "not asked", "Nobody has asked for the pass this reading is taken on yet.", False
        ),
        ReadingState.PENDING: ReadingStateInfo("pending", "The pass this reading waits on has not finished.", False),
        ReadingState.SKIPPED: ReadingStateInfo(
            "not tested on unseen rows", "The final test on rows the search never saw was skipped.", False
        ),
        ReadingState.NOT_HELD: ReadingStateInfo(
            "no cells held", "The cell set this reading is taken on holds no cell.", False
        ),
        ReadingState.NOT_TURNED_ON: ReadingStateInfo(
            "not measured", "Asking winners the origin's questions was off at start (`origin_panel_cells` 0).", False
        ),
        ReadingState.NO_HOLDOUT: ReadingStateInfo(
            "no rows held out", "The campaign's dataset_split holds no rows out, so the bench has none to grade.", False
        ),
        ReadingState.HELD_ELSEWHERE: ReadingStateInfo(
            "held elsewhere", "The cycle holding this line takes the reading, not this one.", False
        ),
        ReadingState.PASS_STOPPED: ReadingStateInfo(
            "pass stopped", "The pass that measures a member stopped before its last cell, so it reads nothing.", True
        ),
        ReadingState.PAST_TOLERANCE: ReadingStateInfo(
            "past tolerance",
            "A member's pass ended with more cells carrying no verdict than its tolerance allows. It stays so until a "
            "resume or the held-out button sends it again.",
            True,
        ),
        ReadingState.MEMBER_UNSCOREABLE: ReadingStateInfo(
            "unscoreable", "A member holds no scoreable cell on this set.", True
        ),
        ReadingState.UNDER_TWO_CELLS: ReadingStateInfo(
            "under two cells", "Fewer than two cells were scored by both members, so nothing was tested.", False
        ),
        ReadingState.NO_SELECTION: ReadingStateInfo(
            "no selection", "No round closed past the origin, so no individual is selected to pair.", False
        ),
        ReadingState.SAME_INDIVIDUAL: ReadingStateInfo(
            "same individual", "Both members are one individual on one pass, so there is no difference to read.", False
        ),
        ReadingState.RANKED: ReadingStateInfo(
            "ranked", "The selector ranked its arms by its own rule, so no pair decided the round.", False
        ),
        ReadingState.RUN_FAILED: ReadingStateInfo("run failed", "The run failed before this reading was taken.", True),
        ReadingState.SCOPE_DIFFERS: ReadingStateInfo(
            "scopes differ", "The members were read in different scopes.", False
        ),
        ReadingState.MEASURAND_DIFFERS: ReadingStateInfo(
            "evaluators differ", "The members were graded by different evaluators.", False
        ),
        ReadingState.DATASET_DIFFERS: ReadingStateInfo(
            "datasets differ", "The members were measured on different datasets.", False
        ),
        ReadingState.CELL_SET_DIFFERS: ReadingStateInfo(
            "cell sets differ", "The members were sent on different declared cell sets.", False
        ),
        ReadingState.INSTRUMENT_DIFFERS: ReadingStateInfo(
            "instruments differ", "The members were measured by different instruments.", False
        ),
    }
)
assert READING_STATE_INFO.keys() == set(ReadingState)


LiftSide = Literal["above", "below", "spans"]


#: A side's ink on every surface drawing a lift: one its test sets apart from zero is loud, else quiet.
LIFT_SIDE_TONE: Worded[LiftSide, Tone] = Worded({"above": "success", "below": "danger", "spans": "quiet"})


def instrument_of(dataset_hash: str, pipeline_params: PipelineParams | None) -> str:
    """*pipeline_params* is any searchpoint of the cycle: the stamp is the cycle's."""
    inner = inner_origin_of(pipeline_params)
    return dataset_hash if inner is None else f"{dataset_hash}@{inner}"


def interval_side(value: float, p_value: float, alpha: float) -> LiftSide:
    """Off the test the lift ran, floor included, against no change: under the t it is where the
    bracket sits, under the exact sign test the bracket is not the test."""
    return "spans" if p_value >= alpha else "above" if value > 0.0 else "below"


# An individual's content id; a proposal rejected before it cost a cell is keyed by its slot.
ArmKey = NewType("ArmKey", str)


class PassArm(FrozenModel):
    """The arm a pass measures: its key, and who wrote it last."""

    key: ArmKey
    author: InputAuthor


class MeasuredPass(FrozenModel):
    """The scoring pass a run scope measures in: the arm it reads and why it ran."""

    arm: PassArm
    role: MeasurementRole


class RoundArm(FrozenModel):
    """One arm of one round, by its record's address: a later round can propose the same individual again."""

    round: int
    arm: ArmKey


class ArmName(FrozenModel):
    """One arm of the run: its key, and where it was walked (a re-read: its latest walk)."""

    key: ArmKey = Field(description="THE join: the content id, or the slot hash of a proposal rejected before a cell.")
    round: int = Field(description="The round the arm was walked in; 0 is the origin.")
    label: str = Field(description="`C0` or `C{round}.{n}`, off its slot: a display name, never a join.")


class MemberAddress(FrozenModel):
    """Where one member of a pair was read: the cycle, the individual, and the pass."""

    path: tuple[CycleHop, ...] = Field(min_length=1, description="The cycle the member was read in, root to leaf.")
    individual_id: str = Field(description="The individual's content id.")
    arm: ArmName | None = Field(description="The arm the individual was measured as; null for a pass that is no arm.")
    # Read by `scoring/paired.py::RoundPairs.read`'s address equality: one individual on two passes is a pair.
    pass_role: MeasurementRole | None = Field(
        description="Which pass, where the same individual is read by more than one."
    )


class PairMember(FrozenModel):
    """One side of a pair, and what it holds on the pair's cell set."""

    address: MemberAddress
    n: int = Field(description="Cells of the set this member holds a scoreable row on.")
    bought: int = Field(
        description="Cells the round that took this reading measured fresh on this member; a replayed cell is not one."
    )

    @property
    def label(self) -> str:
        """Its arm's, as a sentence reading another against it names it."""
        arm = self.address.arm
        return "the adopted" if arm is None else arm.label


class CellSetName(StrEnum):
    ORIGIN_PANEL = "origin_panel"
    REFERENCE_CELLS = "reference_cells"
    BENCH_SPLIT = "bench_split"
    MEASURED_BY_BOTH = "measured_by_both"


# The sheet a pair was read on, as a lift's name says it: one pair read on two sheets is two lifts,
# never one name (`lift_versus`).
CELL_SET_NAME_WORDS: Worded[CellSetName, str] = Worded(
    {
        CellSetName.ORIGIN_PANEL: "on the origin panel",
        CellSetName.REFERENCE_CELLS: "on the round's cells",
        CellSetName.BENCH_SPLIT: "on the bench",
        CellSetName.MEASURED_BY_BOTH: "on the cells both measured",
    }
)
assert CELL_SET_NAME_WORDS.keys() == set(CellSetName)


def lift_versus(over: str, cells: CellSet | None) -> str:
    """A lift's one name: whom it is over, and the sheet it was read on where it was read."""
    return f"vs {over}" if cells is None else f"vs {over} {CELL_SET_NAME_WORDS[cells.name]}"


class CellSetBasis(StrEnum):
    # Named before either member was measured on it.
    DECLARED = "declared"
    # Whatever both members happen to hold.
    INCIDENTAL = "incidental"
    MASKED = "masked"


class CellSet(FrozenModel):
    """The cells a pair is read on, as an identity two readings can be compared by."""

    name: CellSetName
    basis: CellSetBasis
    id: str = Field(description="Digest of the sorted sample keys the set names.")
    dataset_hash: str | None
    size: int = Field(description="How many cells the set names — the N of `n of N`.")

    @model_validator(mode="after")
    def _basis_fits_name(self) -> Self:
        incidental_name = self.name is CellSetName.MEASURED_BY_BOTH
        if (self.basis is CellSetBasis.DECLARED and incidental_name) or (
            self.basis is CellSetBasis.INCIDENTAL and not incidental_name
        ):
            raise ValueError(f"a {self.basis.value} cell set cannot be {self.name.value}")
        return self

    @classmethod
    def of(cls, name: CellSetName, basis: CellSetBasis, keys: Collection[str], *, dataset_hash: str | None) -> CellSet:
        """*keys* are ``Sample.key`` content addresses, so a set re-cut or re-numbered elsewhere keeps its id."""
        members = sorted(set(keys))
        return cls(name=name, basis=basis, id=stable_hash(members), dataset_hash=dataset_hash, size=len(members))


class MeasurandKind(StrEnum):
    GRADE = "grade"
    CHANNEL = "channel"
    EXPR = "expr"


# Every unit a read number is in: θ is a fit's logit, which a seed cell carries off its inner run.
# `none` is a formula's whose text says none.
type MeasurandUnit = Literal["rate", "score", "theta", "seconds", "usd", "tokens", "rank", "rounds", "none"]


class Measurand(FrozenModel):
    """What is read off each cell, and under which parts."""

    kind: MeasurandKind
    key: str = Field(description="The role whose part is read, the channel name or the expression text.")
    parts: dict[str, str] = Field(
        description="Each part of the evaluator the reading reads, by name: its closure id. Another id re-reads."
    )
    binary: bool = Field(
        description="DECLARED, never inferred from the values: every cell is 0 or 1, so a cell can flip."
    )
    unit: MeasurandUnit

    @property
    def name(self) -> str:
        """A grade's part, never its role; else the channel or the text read."""
        return " ".join(self.parts) if self.kind is MeasurandKind.GRADE else self.key


class UnitFormat(NamedTuple):
    """A level reads ``prefix``, value times ``scale`` at ``digits`` (``None``: `money_places`), ``suffix``."""

    scale: float
    digits: int | None
    prefix: str
    suffix: str
    lift_digits: int | None
    lift_word: str
    lift_name: str
    compact: bool


# A rate's lift reads in percentage points, never in percent.
UNIT_FORMATS: Worded[MeasurandUnit, UnitFormat] = Worded(
    {
        "rate": UnitFormat(100.0, 0, "", "%", 1, "pts", "point", False),
        "score": UnitFormat(1.0, 3, "", "", 3, "score", "unit of score", False),
        "theta": UnitFormat(1.0, 2, "θ ", "", 3, "logits", "logit", False),
        "seconds": UnitFormat(1.0, 2, "", "s", 2, "s", "second", False),
        "usd": UnitFormat(1.0, None, "$", "", None, "USD", "dollar", False),
        "tokens": UnitFormat(1.0, 0, "", " tok", 0, "tok", "token", True),
        "rank": UnitFormat(1.0, 2, "", "", 2, "ranks", "rank", False),
        "rounds": UnitFormat(1.0, 1, "", "", 1, "rounds", "round", False),
        "none": UnitFormat(1.0, 3, "", "", 3, "in no unit", "unit", False),
    }
)

_COMPACT_STEPS = ((1_000_000.0, "M"), (1_000.0, "k"))


def money_places(value: float) -> int:
    """THE money rule: three significant digits under a dollar, so a cheap model's cent reads,
    else two places."""
    if value == 0 or abs(value) >= 1:
        return 2
    places = 2 - math.floor(math.log10(abs(value)))
    return places if abs(round(value, places)) < 1 else 2


def _places(scaled: float, digits: int | None) -> int:
    return money_places(scaled) if digits is None else digits


def _number(value: float, fmt: UnitFormat, digits: int | None, sign: str) -> str:
    scaled = fmt.scale * value
    for step, mark in _COMPACT_STEPS if fmt.compact else ():
        if abs(scaled) >= step:
            return f"{scaled / step:{sign}.1f}{mark}"
    return f"{scaled:{sign}.{_places(scaled, digits)}f}"


def level_text(value: float | None, unit: MeasurandUnit) -> str:
    """A level as a person reads it in its unit; `—` where it is absent."""
    if value is None:
        return "—"
    fmt = UNIT_FORMATS[unit]
    return f"{fmt.prefix}{_number(value, fmt, fmt.digits, '')}{fmt.suffix}"


def _signed(value: float, fmt: UnitFormat) -> str:
    return _number(value, fmt, fmt.lift_digits, "+")


# Ties a value to its word and a bound to its pair, so a narrow line breaks only between them.
_NBSP = "\N{NO-BREAK SPACE}"


def lift_text(value: float, unit: MeasurandUnit) -> str:
    """A lift as a person reads it in its unit: every surface that prints one prints this."""
    fmt = UNIT_FORMATS[unit]
    return f"{_signed(value, fmt)}{_NBSP}{fmt.lift_word}"


#: A level of one individual, or a lift of one over another: a lift prints signed in its unit's word.
EstimateForm = Literal["level", "lift"]

_Z95 = NormalDist().inv_cdf(0.975)


class Estimate(FrozenModel):
    """THE estimate off cells, a level or a lift in its unit with its 95% band: facts, served with its words `point`, `band` and `text`."""

    value: float
    ci_lo: float | None = Field(description="The 95% interval on `value`; both bounds null with no spread.")
    ci_hi: float | None
    n: int | None = Field(description="The cells it was read on; null where none was counted.")
    se: float | None = Field(description="Its standard error; null where none was taken.")
    unit: MeasurandUnit
    form: EstimateForm

    @model_validator(mode="after")
    def _band_is_whole(self) -> Self:
        if (self.ci_lo is None) is not (self.ci_hi is None):
            raise ValueError("an interval has both bounds or neither")
        return self

    @classmethod
    def normal(cls, value: float, se: float, *, unit: MeasurandUnit, form: EstimateForm, n: int | None) -> Estimate:
        """The z band ``value ± 1.96·se``."""
        half = _Z95 * se
        return cls(value=value, ci_lo=value - half, ci_hi=value + half, n=n, se=se, unit=unit, form=form)

    @classmethod
    def unbanded(cls, value: float, *, n: int | None, unit: MeasurandUnit, form: EstimateForm = "level") -> Estimate:
        """An estimate read with no spread taken."""
        return cls(value=value, ci_lo=None, ci_hi=None, n=n, se=None, unit=unit, form=form)

    @classmethod
    def filed(cls, value: object) -> Estimate | None:
        """The estimate a cell's report files under a key (`filed_dump`); ``None`` where it files anything else."""
        is_one = isinstance(value, Mapping) and value.keys() == cls.model_fields.keys()
        return cls.model_validate(value) if is_one else None

    @computed_field(description="SERVED: the interval alone, null with no spread.")  # type: ignore[prop-decorator]
    @property
    def band(self) -> str | None:
        """The interval alone, its bounds in the unit `point` names; `None` with no spread."""
        if self.ci_lo is None or self.ci_hi is None:
            return None
        if self.form == "level":
            return f"[{level_text(self.ci_lo, self.unit)}, {level_text(self.ci_hi, self.unit)}]"
        fmt = UNIT_FORMATS[self.unit]
        return f"[{_signed(self.ci_lo, fmt)},{_NBSP}{_signed(self.ci_hi, fmt)}]"

    @computed_field(description="SERVED: the value alone, as a person reads it in its unit.")  # type: ignore[prop-decorator]
    @property
    def point(self) -> str:
        """The value alone, as a person reads it in its unit."""
        if self.form == "lift":
            return lift_text(self.value, self.unit)
        return level_text(self.value, self.unit)

    @computed_field(description="SERVED: `point`, then `band` where there is one.")  # type: ignore[prop-decorator]
    @property
    def text(self) -> str:
        """`point`, then `band` where there is one."""
        band = self.band
        return self.point if band is None else f"{self.point} {band}"

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: the standard error alone, in the unit's lift word; null where none was taken."
    )
    @property
    def se_text(self) -> str | None:
        """The standard error alone, unsigned in the lift's digits and word; `None` where none was taken."""
        if self.se is None:
            return None
        fmt = UNIT_FORMATS[self.unit]
        return f"se{_NBSP}{_number(self.se, fmt, fmt.lift_digits, '')}{_NBSP}{fmt.lift_word}"


def level_said(name: str, held: Estimate | Mapping[str, Estimate] | None) -> str:
    """THE sentence of a level: its part's *name*, its unit and, where counted, its own n; a map-valued part's per key."""
    if held is None:
        return f"{name} —"
    keyed = {name: held} if isinstance(held, Estimate) else {f"{name}[{key}]": at for key, at in held.items()}
    return "  ".join(f"{said} {at.point}{'' if at.n is None else f' (n={at.n})'}" for said, at in keyed.items())


class EstimatorSpec(FrozenModel):
    """How a lift's two-sided interval and test were taken against no change: exact sign on a binary measurand."""

    alpha: float


#: One spec for every lift a round banks, so each arm's and the pick's are read on one bar.
ROUND_LIFT_SPEC = EstimatorSpec(alpha=0.05)


class TestFamily(FrozenModel):
    """The set of tests one multiple-comparison correction was taken across."""

    id: str
    n_tests: int
    method: Literal["holm"]
    p_adjusted: float


class FlipCounts(FrozenModel):
    """What moving from member `a` to member `b` did cell by cell, by the sign of each difference."""

    gained: int = Field(description="Cells `b` read above `a`: on a binary measurand, `a` missed and `b` hit.")
    lost: int = Field(description="Cells `b` read below `a`.")
    unchanged: int


class MeasuredLift(FrozenModel):
    """One measurand's lift of member `b` over member `a`, on the cells both scored."""

    measurand: Measurand
    rate_a: float = Field(description="`a`'s mean over the cells BOTH scored, never its own level.")
    rate_b: float
    estimate: Estimate
    side: LiftSide = Field(
        description="The one verdict, off its test's p: its family's corrected one where it has one."
    )
    p_value: float = Field(description="The p of `test`, never below `p_floor`.")
    p_floor: float = Field(description="The least p an exact sign test reaches on the differing cells.")
    flips: FlipCounts
    family: TestFamily | None

    @computed_field(description="SERVED: the test `p_value` is of.")  # type: ignore[prop-decorator]
    @property
    def test(self) -> Literal["exact sign test", "Student-t"]:
        """A graded difference alike on every cell has no spread, so no t."""
        return "exact sign test" if self.measurand.binary or self.estimate.se is None else "Student-t"

    @computed_field(description="SERVED: `rate_a` in its measurand's unit.")  # type: ignore[prop-decorator]
    @property
    def rate_a_text(self) -> str:
        return level_text(self.rate_a, self.measurand.unit)

    @computed_field(description="SERVED: `rate_b` in its measurand's unit.")  # type: ignore[prop-decorator]
    @property
    def rate_b_text(self) -> str:
        return level_text(self.rate_b, self.measurand.unit)

    def against(self, over: str) -> str:
        """THE sentence of a level beside the one it is read against, *over*'s: its part's name, both in its unit."""
        return f"{self.measurand.name} {self.rate_b_text} against {over}'s {self.rate_a_text}"

    @property
    def decided_p(self) -> float:
        """The p `side` is read off: its family's corrected one wherever it belongs to one."""
        return self.p_value if self.family is None else self.family.p_adjusted

    @property
    def separated(self) -> bool:
        return self.side != "spans"

    @computed_field(description="SERVED: the one verdict's sentence, naming the test it is off.")  # type: ignore[prop-decorator]
    @property
    def verdict(self) -> str:
        corrected = "" if self.family is None else ", Holm-corrected"
        return f"{'' if self.separated else 'not '}separated by the {self.test}{corrected}"

    @model_validator(mode="after")
    def _one_population(self) -> Self:
        if not math.isclose(self.rate_b - self.rate_a, self.estimate.value, abs_tol=1e-9):
            raise ValueError("a lift is rate_b - rate_a over the cells both members scored")
        if self.estimate.form != "lift" or self.estimate.unit != self.measurand.unit:
            raise ValueError("a lift's estimate is a lift in its measurand's unit")
        return self


class CoverageState(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    # Cut by an eliminator or an operator: the subset is OUTCOME-selected, and pairing does not rescue it.
    SELECTED_BY_STOP = "selected_by_stop"
    INCIDENTAL = "incidental"


class Coverage(FrozenModel):
    """How much of the cell set a lift stands on."""

    state: CoverageState
    shared: int = Field(description="Cells of the set both members hold a row on.")
    scored: int = Field(description="Shared cells both scored — the n of the headline.")
    excluded_unscored: int = Field(
        description="Shared cells dropped because the formula could not grade a member's row."
    )
    excluded_faulted: int = Field(description="Shared cells dropped because a member's row errored.")

    @model_validator(mode="after")
    def _partitions_shared(self) -> Self:
        if self.scored + self.excluded_unscored + self.excluded_faulted != self.shared:
            raise ValueError("scored and the two exclusions partition the shared cells")
        return self


class _Paired(FrozenModel):
    scope: RoleScope
    spec: EstimatorSpec = ROUND_LIFT_SPEC


class ReadPair(_Paired):
    """One pair of addressed individuals read on one cell set: both members, the set, the lifts."""

    state: Literal[ReadingState.READ] = ReadingState.READ
    a: PairMember
    b: PairMember
    cell_set: CellSet
    instrument_id: str = Field(
        description="What measured both members' cells: their dataset, and on the recursion the inner origin."
    )
    coverage: Coverage
    headline: MeasuredLift
    beside: tuple[MeasuredLift, ...] = Field(
        description="Other measurands, each over the headline's cells both members state it on; one stated on under "
        "two is absent."
    )

    @property
    def on_whole_set(self) -> MeasuredLift | None:
        """Only here is ``rate_a`` `a`'s level on the set: elsewhere it is over the cells `b` reached."""
        return self.headline if self.coverage.state is CoverageState.COMPLETE else None

    def lift(self, key: str) -> MeasuredLift | None:
        return next((lift for lift in (self.headline, *self.beside) if lift.measurand.key == key), None)

    @property
    def decided_text(self) -> str:
        """THE wording of a round decided on this pair: `b`'s level over `a`'s on the set, the lift
        with its interval, its wins and losses, and its n of the set."""
        lift, cover = self.headline, self.coverage
        return (
            f"{lift.against(self.a.label)} "
            f"{CELL_SET_NAME_WORDS[self.cell_set.name]}, lift {lift.estimate.text} "
            f"({lift.flips.gained} won, {lift.flips.lost} lost, n={cover.scored} of "
            f"{self.cell_set.size}{'' if cover.state is CoverageState.COMPLETE else ', ' + cover.state.value})"
        )

    @model_validator(mode="after")
    def _lifts_read_off_their_tests(self) -> Self:
        if not 2 <= self.coverage.scored <= self.coverage.shared <= self.cell_set.size:
            raise ValueError("a read pair scored two or more of the cells its set names")
        for lift in (self.headline, *self.beside):
            lo, hi = lift.estimate.ci_lo, lift.estimate.ci_hi
            if (
                lo is None
                or hi is None
                or lift.p_value < lift.p_floor
                or lift.side != interval_side(lift.estimate.value, lift.decided_p, self.spec.alpha)
            ):
                raise ValueError("a lift's side is read off its own test, and its p is never below its floor")
            if lift.flips.gained + lift.flips.lost + lift.flips.unchanged != lift.estimate.n:
                raise ValueError("flips partition the cells their lift is read on")
            if not lift.estimate.n <= self.coverage.scored == self.headline.estimate.n:
                raise ValueError("the headline is read on every scored cell, and no lift on more")
        return self


UnreadState = Literal[
    ReadingState.NOT_ASKED,
    ReadingState.PENDING,
    ReadingState.SKIPPED,
    ReadingState.NOT_HELD,
    ReadingState.NOT_TURNED_ON,
    ReadingState.NO_HOLDOUT,
    ReadingState.HELD_ELSEWHERE,
    ReadingState.PASS_STOPPED,
    ReadingState.PAST_TOLERANCE,
    ReadingState.MEMBER_UNSCOREABLE,
    ReadingState.UNDER_TWO_CELLS,
    ReadingState.NO_SELECTION,
    ReadingState.SAME_INDIVIDUAL,
    ReadingState.RANKED,
    ReadingState.RUN_FAILED,
    ReadingState.SCOPE_DIFFERS,
    ReadingState.MEASURAND_DIFFERS,
    ReadingState.DATASET_DIFFERS,
    ReadingState.CELL_SET_DIFFERS,
    ReadingState.INSTRUMENT_DIFFERS,
]


class UnreadPair(_Paired):
    """A pair not read, for its ONE reason: the members and set it names where a read was tried."""

    state: UnreadState
    scope: RoleScope = RoleScope.REPORT
    a: PairMember | None = None
    b: PairMember | None = None
    cell_set: CellSet | None = None
    instrument_id: str | None = None
    ranked_by: str | None = Field(
        default=None, description="The selector whose rule ranked the round's arms, where `state` is `ranked`."
    )

    @property
    def decided_text(self) -> str:
        """A round decided on no pair: the rule that ranked it, else why none was read."""
        rule = self.ranked_by
        return READING_STATE_INFO[self.state].label if rule is None else f"ranked by {rule}"

    @model_validator(mode="after")
    def _ranked_names_its_rule(self) -> Self:
        if (self.state is ReadingState.RANKED) != (self.ranked_by is not None):
            raise ValueError("a ranked reading names the rule it ranked by, and only it names one")
        return self

    @property
    def on_whole_set(self) -> None:
        return None

    def lift(self, _key: str) -> None:
        return None


type PairedReading = Annotated[ReadPair | UnreadPair, Field(discriminator="state")]

assert {ReadingState.READ, *get_args(UnreadState)} == set(ReadingState), "every reading state is one arm's"
