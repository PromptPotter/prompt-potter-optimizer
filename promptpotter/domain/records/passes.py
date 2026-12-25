"""A pass's records, one family: a cell opened, a cell scored, a pass graded, a race's standing
over its cells and the bench a line declared. A pass's kind is its `pass_kinds.py::PASSES` row."""

from typing import Annotated, Literal, Self

from pydantic import AfterValidator, Field, model_validator

from promptpotter.domain.bench import BenchReading, BenchScore, BenchSubject
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.paired_reading import ArmKey, PairedReading, ReadingState
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.scoring import LedgerCell
from promptpotter.domain.verification import NoiseBand, VerificationPass, VerifyReading
from promptpotter.shared.measurement_context import MeasurementRole

# Which walk drew an arm's cell: its own, or its race's catch-up on a cell a later arm took.
Draw = Literal["own", "catch_up"]


def cell_call_id(round_num: int, individual_id: str, role: MeasurementRole, walk: int | None, position: int) -> str:
    """The id every send and replay of one cell files (`TokenUsageRecord.call_id`): the cell's own address."""
    return f"cell:{round_num}/{individual_id}/{role}/{'-' if walk is None else walk}/{position}"


class _Cell(CycleRecord):
    """One cell of a pass: an ARM of the round where its `role`'s row says so, of the walk its
    opener filed (``walk``, its ordinal among the arm's walks of the round), drawn as ``draw``."""

    round: int
    individual_id: str
    role: MeasurementRole
    walk: int | None
    draw: Draw | None
    # The row's slot in the bank this cycle drew: a cell's result carries none.
    position: int

    @model_validator(mode="after")
    def _a_walk_is_an_arms(self) -> Self:
        if (self.walk is None or self.draw is None) == PASSES[self.role].arm:
            raise ValueError("an arm's cell names its walk and draw; a pass no arm walks, neither")
        return self

    @property
    def arm(self) -> ArmKey | None:
        """The arm whose walk this cell continues; ``None`` for a pass no arm walks (a bench pass)."""
        return ArmKey(self.individual_id) if PASSES[self.role].arm else None

    @property
    def call_id(self) -> str:
        return cell_call_id(self.round, self.individual_id, self.role, self.walk, self.position)


class SampleStartedRecord(_Cell):
    record_type: Literal["sample_started"] = "sample_started"
    sample_total: int
    # Capped at the writer: the whole query is a dataset fact, in every measurement row.
    query_preview: Annotated[str, AfterValidator(lambda q: q[:120])] = ""
    # The look-ahead the walk ran under: cells out per candidate, candidates sending at once, and
    # whether its press ends as the round finishes scoring.
    sample_lookahead: int = 1
    sample_abreast: int | Literal["all"] = 1
    lookahead_expires: bool


class SampleScoredRecord(_Cell):
    """A re-banked row has no ``sample_idx``."""

    record_type: Literal["sample_scored"] = "sample_scored"
    sample_idx: int | None = None
    sample_total: int | None = None
    result: LedgerCell


class RaceStandingRecord(CycleRecord):
    """Archive-only, not divergence-gated; ``p_best`` is about the arm ``current`` alone."""

    record_type: Literal["race_standing"] = "race_standing"
    round: int
    member: str
    current: ArmKey
    n_samples: int
    p_best: float
    paired_breakdown: dict[ArmKey, float]


class PassGradedRecord(CycleRecord):
    """The pass is the fact, the reading a cache of one grading of it; ``reading`` is ``None``
    exactly where ``state`` is not ``read``."""

    record_type: Literal["pass_graded"] = "pass_graded"
    verification: VerificationPass
    # A bench pass's place on the line; `None` on a verify.
    subject: BenchSubject | None
    # A bench pass's allowance of unscored rows; `None` on a verify, which reads what it scored.
    tolerance: int | None
    # Set only on the origin's bench pass.
    reserve_usd: float | None
    reserve_tokens: int | None
    reading: VerifyReading | BenchReading | NoiseBand | None
    state: ReadingState
    # Why an automatic verify the round owed was not sent; its pass then holds no cell.
    refusal: str | None

    @model_validator(mode="after")
    def _refused_reads_nothing(self) -> Self:
        if self.refusal is not None and (self.reading is not None or self.verification.cells):
            raise ValueError("a refused pass sent nothing, so it reads nothing")
        return self


class BenchScoredRecord(CycleRecord):
    """The line's bench as a run declared it at its close."""

    record_type: Literal["bench_scored"] = "bench_scored"
    bench: BenchScore


class OriginBenchPairedRecord(CycleRecord):
    """A line's origin bench pass read over another campaign's (`other`) on the one bench set, under this line's
    evaluator: filed as the later of the two banks, so no read pairs the two passes again. Two lines that
    never filed one never had their origins paired: unread, never alike."""

    record_type: Literal["origin_bench_paired"] = "origin_bench_paired"
    other: str
    part: str = Field(description="The part the reading's headline reads: this line's `fitness` role's.")
    part_id: str = Field(description="That part's closure id: another id re-reads.")
    reading: PairedReading


class FoldBasisRecord(CycleRecord):
    """Filed as an evaluator is seated: every reader folds a walk's recorded rows under the last one."""

    record_type: Literal["fold_basis"] = "fold_basis"
    basis: FoldBasis


class UntakenBoughtRecord(CycleRecord):
    """The answers a phase's walks BOUGHT and none took (a look-ahead cell its cut discarded,
    landed before the phase ended): filed, so another campaign remembers them, and kept
    out of this campaign's own memory until one of its walks takes them."""

    record_type: Literal["untaken_bought"] = "untaken_bought"
    round: int
    answers: list[str] = Field(min_length=1)


class CellBeatRecord(CycleRecord):
    """A scoring cell still open, by the arm it walks and the bank row it measures: no node runs it."""

    record_type: Literal["cell_beat"] = "cell_beat"
    round: int | None = None
    # ``None`` on a pass no arm walks (a bench pass, a verify).
    arm: ArmKey | None
    position: int
    elapsed_s: float
    detail: str | None = None
    # The cycle the cell runs (`RunScope.cell_line`), in the asking cycle's inner tree.
    inner: CycleHop | None = None
