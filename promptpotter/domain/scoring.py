import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import cached_property
from operator import add, mul, sub, truediv
from statistics import median
from typing import Annotated, Any, Literal, NamedTuple, TypedDict, cast, get_args

from pydantic import Field, PlainSerializer, PlainValidator, WithJsonSchema
from pydantic_core import core_schema

from promptpotter.domain.paired_reading import MeasurandUnit
from promptpotter.domain.phases import ERROR_CATEGORY_INFO
from promptpotter.domain.spend import Budget, StepUsage, TokenAccount, replay_bound
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.wire_record import ALWAYS, BY_HAND, REST, WireRecord, always_as, real, text
from promptpotter.shared.answer_text import AnswerForm, AnswerSpan
from promptpotter.shared.errors import BadRequestError, ErrorCategory, is_error_result
from promptpotter.shared.statistics import TWO_VALUES
from promptpotter.shared.worded import Worded

# What a cell's `predicted` reads when its pipeline ran and emitted nothing parseable.
NO_RESULT: str = "NO_RESULT"

# Above this many distinct ground truths the answer space is open: no enumerable label identity.
ANSWER_SPACE_CAP: int = 10


class TurnRecord(TypedDict, total=False):
    """ONE turn of a multi-turn cell, a narrowed projection of an ATIF trajectory ``Step``.

    A connector parses it as plain JSON so an upstream field degrades the record instead of raising
    in a paid cell. No ``turns`` key is no turn concept; ``[]`` is none happened.
    """

    index: int
    # ``system`` | ``user`` | ``agent`` — ATIF's ``source``.
    source: str
    # Absent on a single-step cell.
    step: str
    message: str
    reasoning: str
    # Tool NAMES only, in call order.
    tools: list[str]
    observation: str


# Disjoint from the `cell` rows (`domain/cell_bindings.py`): the splat drops a collision silently.
TURN_SCALAR_KEYS: frozenset[str] = frozenset({"n_turns", "n_tool_calls"})
# A step's own count, ``{step}_step_turns``: no step name can spell a total.
TURN_STEP_SUFFIX = "_step_turns"


def turn_scalars(turns: list[TurnRecord] | None) -> dict[str, float]:
    """Per-step keys are ``{step}_step_turns``, kept only where a formula can name them."""
    if not turns:
        return {}
    out: dict[str, float] = {
        "n_turns": float(len(turns)),
        "n_tool_calls": float(sum(len(t.get("tools") or ()) for t in turns)),
    }
    per_step: dict[str, int] = {}
    for t in turns:
        if name := str(t.get("step") or ""):
            per_step[name] = per_step.get(name, 0) + 1
    for name, count in per_step.items():
        if (term := f"{name}{TURN_STEP_SUFFIX}").isidentifier():
            out[term] = float(count)
    return out


@dataclass(frozen=True, slots=True)
class NodeWarning:
    """``kind`` is the BACKEND's stamp: an absent or unrecognized one is SKIPPED, never guessed."""

    step: str = field(default="", metadata=ALWAYS)
    code: str = field(default="", metadata=ALWAYS)
    message: str = field(default="", metadata=ALWAYS)
    kind: str = field(default="", metadata=ALWAYS)
    details: tuple[Any, ...] | None = None
    stats: Mapping[str, Any] | None = None

    @classmethod
    def from_wire(cls, warning: Mapping[str, object]) -> NodeWarning:
        return _NODE_WARNING.read(warning)

    def wire(self) -> dict[str, object]:
        return _NODE_WARNING.write(self)


_NODE_WARNING = WireRecord.of(NodeWarning, "NodeWarningRecord", "A :class:`NodeWarning` on the wire.")


@dataclass(frozen=True, slots=True)
class Diagnostics:
    step_statuses: Mapping[str, str] = field(default_factory=dict)
    warnings: tuple[NodeWarning, ...] = ()

    @classmethod
    def from_wire(cls, diagnostics: Mapping[str, object]) -> Diagnostics:
        return _DIAGNOSTICS.read(diagnostics)

    def wire(self) -> dict[str, object]:
        return _DIAGNOSTICS.write(self)


_DIAGNOSTICS = WireRecord.of(
    Diagnostics, "DiagnosticsRecord", "A :class:`Diagnostics` on the wire; a key is absent where it would be empty."
)


# The text keys crossed by hand: a sparse one drops ``""``, which on these is a reading.
_READ_EMPTY = ("reply_slot", "reasoning_trace")


@dataclass(frozen=True, slots=True)
class PipelineData:
    """``None`` is a key the record did not carry; ``0.0`` is a reading."""

    total_time: float | None = None
    # The DEEPEST node that ran — never a failure signal — and the archive's reuse depth.
    terminal_node: str | None = None
    step_timings: Mapping[str, float] = field(default_factory=dict)
    # The ONLY place a row's token counts live (`TokenAccount.from_step_tokens`): declare no twin.
    step_tokens: Mapping[str, StepUsage] = field(default_factory=dict)
    # The cell's own sends that closed with their bill unread, the one that answered aside: OUR resend of the whole
    # cell, which names no step, beside a step's `unreported_attempts`, the backend's re-ask inside a node. A cell a
    # raise ended files the count it carried. ``None`` is one no door counted: unknown, never none.
    unread_sends: int | None = None
    diagnostics: Diagnostics = field(default_factory=Diagnostics)
    # Seconds BLOCKED, not working. ABSENT, never 0.0, on a row no cell send measured.
    unworked_s: float | None = None
    # The BACKEND reporting a fault on a row PromptPotter classified clean.
    error: str | None = None
    result_ranking: tuple[Any, ...] | None = None
    # ``""`` where the backend files a trace and the reply gave none; ``None`` is a backend that files none.
    reasoning_trace: str | None = field(default=None, metadata=BY_HAND)
    # ``None`` means "this backend has no turn concept", never `[]`.
    turns: tuple[TurnRecord, ...] | None = None
    outcome_note: str | None = None
    # Sub-node structure beside ``step_timings``, summed by nobody. ``None``, never ``{}``.
    step_phases: Mapping[str, float] | None = None
    # Chars of the prompt TEMPLATE, before a sample is interpolated: one number per candidate.
    target_prompt_chars: int | None = None
    # The JSON slot its scored node was asked to answer in alone (`pipeline_schema.py::reply_slot`);
    # ``""`` where it was asked otherwise, in text or on several slots.
    reply_slot: str | None = field(default=None, metadata=BY_HAND)
    # The bare question, where the dataset declared one distinct from `query` — what a grader reads.
    question: str | None = None
    # What the CONNECTOR reports of its cell, under the keys its declaration names.
    cell_report: Mapping[str, Any] = field(default_factory=dict)
    # What only the DATASET names: observation keys, turn scalars, banked evaluator terms.
    observations: Mapping[str, Any] = field(default_factory=dict, metadata=REST)

    @classmethod
    def from_wire(cls, data: Mapping[str, object]) -> PipelineData:
        held = {key: data.get(key) for key in _READ_EMPTY}
        said = {key: None if v is None else text(v, f"PipelineData.{key}") for key, v in held.items()}
        return _PIPELINE.read(data, **said)

    def wire(self) -> dict[str, object]:
        """A key is written only where it says something: an absent key and a default are one state."""
        return _PIPELINE.write(self) | self._read_empty()

    def terms(self) -> dict[str, object]:
        return _PIPELINE.said(self) | self._read_empty()

    def _read_empty(self) -> dict[str, object]:
        return {key: said for key in _READ_EMPTY if (said := getattr(self, key)) is not None}

    def ran(self, node: str) -> bool:
        return self.terminal_node == node or node in self.step_timings

    @property
    def carried_nothing(self) -> bool:
        """The backend's answer said nothing: its count of our sends and the prompt length we sent are ours, never
        the answer's."""
        return replace(self, unread_sends=None, target_prompt_chars=None) == PipelineData()

    def step_closed_unread(self, step: StepUsage) -> bool:
        """THE reading of whether *step*, one of this row's, may have billed with its bill unread: a send of the
        cell closed unread (which step it reached is unknown), an unknown count included, or the step's own."""
        return self.unread_sends != 0 or step.closed_unread

    def replay_bound(self, send: Budget | None) -> Budget | None:
        """What an unread step's replay meters at, *send* one send's bound on its node."""
        return replay_bound(send, self.unread_sends)


_PIPELINE = WireRecord.of(
    PipelineData,
    "PipelineRecord",
    "The flat ``pipeline_data`` record, as :meth:`PipelineData.wire` writes it.\n\n"
    "Each declared key is present only where its field says something; every other key is one of\n"
    "the dataset's own observations.",
)

PIPELINE_KEYS: frozenset[str] = _PIPELINE.keys

# The UNION of what the terminal tape and the dashboard render, and the prompt length a race's text reads.
LEDGER_PIPELINE_KEYS: frozenset[str] = frozenset(
    {
        "total_time",
        "terminal_node",
        "step_timings",
        "step_tokens",
        "diagnostics",
        "unworked_s",
        "cell_report",
        "error",
        "target_prompt_chars",
    }
)

assert LEDGER_PIPELINE_KEYS <= PIPELINE_KEYS, "a ledger key must be one PipelineData declares"


@dataclass(frozen=True, slots=True)
class MeasuredCell:
    """``sample_key`` is what the cell IS: replay matches on it. Its position is the bank's."""

    sample_key: str = field(metadata=ALWAYS)
    query: str = field(default="", metadata=ALWAYS)
    ground_truth: str = field(default="", metadata=ALWAYS)
    predicted: str = field(default="", metadata=ALWAYS)
    # A plain human message (no ``[TAG]`` prefix); the CATEGORY owns "this cell errored".
    error: str | None = field(default=None, metadata=ALWAYS)
    error_category: ErrorCategory | None = field(default=None, metadata=BY_HAND)
    # Said with ``PARAMETER_REFUSED`` alone, as the send's outcome named it.
    refused_parameter: str | None = None
    pipeline: PipelineData = field(default_factory=PipelineData, metadata=always_as("pipeline_data"))
    cached: bool = field(default=False, metadata=ALWAYS)
    # The archive's address, ``{cell file}.{answer id}``; ``None`` where nothing was filed.
    answer: str | None = None

    @classmethod
    def from_wire(cls, row: Mapping[str, object]) -> MeasuredCell:
        """Tolerant of what a producer omits, deaf to undeclared keys (a filed answer refuses them:
        `FiledAnswer.from_wire`), strict on the sample key."""
        key = row.get("sample_key")
        if not isinstance(key, str) or not key:
            raise KeyError(f"a measured cell names its sample; this record carries {key!r}")
        return _CELL.read(
            row,
            sample_key=key,
            # A category this build does not know refuses the row, never reads as UNKNOWN.
            error_category=(
                ErrorCategory(text(row["error_category"], "MeasuredCell.error_category"))
                if is_error_result(row)
                else None
            ),
        )

    def wire(self) -> dict[str, object]:
        out = _CELL.write(self)
        if self.error_category is not None:
            out["error_category"] = self.error_category.value
        return out

    def ledger_wire(self) -> dict[str, object]:
        out = self.wire()
        if isinstance(pipeline_data := out["pipeline_data"], dict):
            out["pipeline_data"] = {k: v for k, v in pipeline_data.items() if k in LEDGER_PIPELINE_KEYS}
        return out

    @property
    def errored(self) -> bool:
        return self.error_category is not None

    @property
    def charged(self) -> bool:
        """Whether it errored for a reason the configuration under test answers for."""
        return self.error_category is not None and ERROR_CATEGORY_INFO[self.error_category].charged

    @property
    def hole(self) -> bool:
        """Errored for a reason the configuration does not answer for: the one error a later walk
        fills. A charged error is the configuration's answer, replayed and never bought again."""
        return self.errored and not self.charged

    @property
    def verifier_graded(self) -> bool:
        return is_verifier_graded(self.ground_truth)

    def replayed(self) -> MeasuredCell:
        if self.pipeline.carried_nothing:
            return replace(self, cached=True)
        return replace(self, cached=True, pipeline=replace(self.pipeline, total_time=0.0))

    @property
    def elapsed_s(self) -> float | None:
        """A replay's ``0.0`` is a true reading; what a cell COST is :attr:`cost_s`."""
        return self.pipeline.total_time

    @property
    def cost_s(self) -> float | None:
        """The first run's work, so a replay still prices the cell; an EMPTY map is unpriced."""
        timings = self.pipeline.step_timings
        return sum(timings.values()) if timings else None

    @property
    def shown_s(self) -> float | None:
        """A replay occupied no clock, so a clock column shows what the cell took when MEASURED."""
        return self.cost_s if self.cached else self.elapsed_s


_CELL = WireRecord.of(
    MeasuredCell, "MeasuredCellRecord", "A :class:`MeasuredCell` on the wire, as :meth:`MeasuredCell.wire` writes it."
)
# Each record as its row holds it, by wire key: what a reader of the file is promised.
CELL_ROW, PIPELINE_ROW = _CELL.typed, _PIPELINE.typed

_SAYS_EVERYTHING = MeasuredCell(
    sample_key="k",
    query="q",
    ground_truth="g",
    predicted="p",
    error="e",
    error_category=ErrorCategory.SERVER,
    refused_parameter="reasoning_effort",
    cached=True,
    answer="f.a",
    pipeline=PipelineData(
        total_time=0.0,
        terminal_node="n",
        step_timings={"n": 1.5},
        step_tokens={
            "n": StepUsage(TokenAccount(input=3, output=4, reasoning=0), estimated=True, cost_usd=0.5, model="m"),
            "silent": StepUsage(),
        },
        unread_sends=0,
        diagnostics=Diagnostics(
            step_statuses={"n": "degraded"},
            warnings=(NodeWarning("n", "c", "m", "transient", (1, {"a": 2}), {"x": 1}), NodeWarning()),
        ),
        result_ranking=(),
        turns=({"index": 0},),
        step_phases={},
        target_prompt_chars=0,
        reply_slot="",
        reasoning_trace="",
        observations={"final_ranking": [1], "reward": 0.0, "opened": False},
    ),
)
assert all(
    MeasuredCell.from_wire(wired := json.loads(json.dumps(cell.wire()))) == cell
    and MeasuredCell.from_wire(wired).wire() == wired
    for cell in (_SAYS_EVERYTHING, MeasuredCell(sample_key="k"))
), "a field of a measured cell does not survive its own wire"


# What `archive_maintenance.py` may move to the cold store.
# No ranking may join: a row cannot tell a MOVED ranking from an empty one, so it grades a miss.
COLD_PIPELINE_KEYS: frozenset[str] = frozenset({"reasoning_trace", "total_time", "turns", "step_phases"})

assert COLD_PIPELINE_KEYS <= PIPELINE_KEYS, "an unread key must be one PipelineData declares"


class WalkedCell(NamedTuple):
    """A cell a walk took, as every re-read reads it: walks pair on ``key``."""

    key: str
    answer: str
    replayed: bool
    # The grader requests its grade held no reply to (`Grade.awaits`): one landing later re-grades no taken cell.
    awaited: tuple[str, ...]


class ScoringFormulaError(BadRequestError):
    """A formula↔trace contract bug every cell fails: it halts loud, never swallowed to ``0.0``."""


class BindingAbsentError(ScoringFormulaError):
    """PER-CELL, unlike its parent: a name the cell's record lacks leaves the part reading it absent on that cell
    (`Grade.unscored`), and the cell's other parts stand."""


class NonFiniteError(BindingAbsentError):
    """A part read no finite number on a cell: missing data, never a perfect 1 nor a 0, and always said."""


class ReplyAbsentError(BindingAbsentError):
    """No reply is held under a grader's request *key*: its part awaits it (`Grade.awaits`), never a 0."""

    def __init__(self, words: str, key: str) -> None:
        super().__init__(words)
        self.key = key


# One part's value on one cell: a number, or a map-valued part's number per key (`(E for k in I)`).
PartValue = float | dict[str, float]

# A role word a reader that cannot name a part chooses by (`GradedParts`).
RoleWord = Literal["fitness", "composite", "hit"]


class GradedParts(FrozenModel):
    """The readers' one choice of parts, role word to part name (`CampaignConfig.graded_parts`)."""

    fitness: str = Field(min_length=1)
    composite: str = Field(min_length=1)
    hit: str = Field(min_length=1)

    def part(self, role: RoleWord) -> str:
        return cast("str", getattr(self, role))


# Each series row over the numbers it folds (`functions.py::SERIES_ROWS` calls these), and each operator over two folds.
SERIES_FOLDS: dict[str, Callable[[Sequence[float]], float]] = {
    "average": lambda values: sum(values) / len(values),
    "median": lambda values: float(median(values)),
}
FOLD_OPS: dict[str, Callable[[float, float], float]] = {"+": add, "-": sub, "*": mul, "/": truediv}


class SeriesFold(FrozenModel):
    """One series row over one name each cell binds or holds."""

    row: Literal["average", "median"]
    of: str


class CombinedFold(FrozenModel):
    """One operator over two folds."""

    op: Literal["+", "-", "*", "/"]
    left: RowsFold
    right: RowsFold


# A rows-scope part's text (B4) as `fitness_fold.py::rows_folded` reads it: arithmetic over series folds and numbers.
type RowsFold = float | SeriesFold | CombinedFold


class PartFacts(FrozenModel):
    """What one part's text derives (`compiler.py::_range`: its bounds and unit) and its closure id."""

    id: str
    # A rows-scope part's fold, which its level reads over an arm's cells; ``None`` for a cell-scope part.
    rows_fold: RowsFold | None
    value_set: frozenset[float] | None
    lo: float | None
    hi: float | None
    unit: MeasurandUnit
    reads_right: bool
    # The bindings its closure reads off the record.
    reads: frozenset[str]

    @property
    def binary(self) -> bool:
        return self.value_set is not None and self.value_set <= TWO_VALUES


class EvaluatorFacts(FrozenModel):
    """A compiled map's facts, never the map: what a sheet off a filed record reads with no `Evaluator`."""

    id: str
    parts: dict[str, PartFacts]
    graded_parts: GradedParts
    # Each name its campaign's cells bind to a closed value set (`CellBinding.value_set`), which a knob's text reads too.
    value_sets: dict[str, frozenset[float]]
    # The unit a binding's level reads in (B3): its row's, else `rate` where it takes 0 and 1 alone; absent, `score`.
    units: dict[str, MeasurandUnit]
    # The names an errored cell binds (`CellBinding.on_error`).
    on_error: frozenset[str]
    # The part the run's optimizer elects on, where no role names it.
    elected: str | None = None

    def part(self, role: RoleWord) -> str:
        return self.graded_parts.part(role)

    def role(self, role: RoleWord) -> PartFacts:
        return self.parts[self.part(role)]


def _readings(value: object) -> dict[str, dict[str, object]]:
    if not isinstance(value, Mapping) or not all(isinstance(v, Mapping) for v in value.values()):
        raise TypeError(f"Grade.readings is {value!r}, not an object of objects")
    return {str(part): dict(read) for part, read in value.items()}


def _part_value(value: object, name: str) -> PartValue:
    if isinstance(value, Mapping):
        return {str(k): real(v, f"Grade.parts[{name}][{k}]") for k, v in value.items()}
    return real(value, f"Grade.parts[{name}]")


@dataclass(frozen=True, slots=True)
class Grade:
    """What a map's parts read on one cell: each present part's value, each absent one's reason, and each part's
    readings (`span`, `answer_form`, `ground_truth_rank`, `n_candidates`) under the part whose text produced them. A
    part over a selection not yet closed is in neither ``parts`` nor ``unscored``: nothing read it."""

    parts: Mapping[str, PartValue] = field(default_factory=dict)
    unscored: Mapping[str, str] = field(default_factory=dict)
    readings: Mapping[str, Mapping[str, object]] = field(default_factory=dict)
    # Each part absent for want of a grader's reply, its own or one it reads, by that request's key: filed on its
    # scored line alone (`GradedCell.ledger_wire`).
    awaits: Mapping[str, str] = field(default_factory=dict)
    # Each part absent because a grader's reply, its own or one it reads, held no grade: never filed.
    ungraded: frozenset[str] = frozenset()

    @classmethod
    def from_wire(cls, row: Mapping[str, object]) -> Grade:
        parts, unscored, readings = row.get("parts") or {}, row.get("unscored") or {}, row.get("readings") or {}
        awaits = row.get("awaits") or {}
        if not (isinstance(parts, Mapping) and isinstance(unscored, Mapping) and isinstance(awaits, Mapping)):
            raise TypeError(f"Grade.parts {parts!r}, .unscored {unscored!r}, .awaits {awaits!r}: an object each")
        return cls(
            {str(k): _part_value(v, str(k)) for k, v in parts.items()},
            {str(k): text(v, "Grade.unscored") for k, v in unscored.items()},
            _readings(readings),
            {str(k): text(v, "Grade.awaits") for k, v in awaits.items()},
        )

    def wire(self) -> dict[str, object]:
        out: dict[str, object] = {"parts": {k: dict(v) if isinstance(v, dict) else v for k, v in self.parts.items()}}
        if self.unscored:
            out["unscored"] = dict(self.unscored)
        if self.readings:
            out["readings"] = {part: dict(read) for part, read in self.readings.items()}
        return out

    def reading(self, key: str) -> Any:
        """The one reading *key* a part filed; ``None`` where none did."""
        return next((read[key] for read in self.readings.values() if key in read), None)

    @property
    def out_of_form(self) -> bool:
        """Its matcher read the reply by a fallback, as no label of the bank's closed set, or as no answer at all."""
        return self.reading("answer_form") not in (None, "in_form")


GRADE_KEYS: frozenset[str] = frozenset(Grade.__dataclass_fields__)

assert not (GRADE_KEYS & _CELL.keys), "a grade is a formula's reading, never a fact of the cell"


#: ERR and UNSC are states of their own, not a bad MISS; a re-grade recovers UNSC.
SampleStatus = Literal["HIT", "MISS", "ERR", "UNSC"]
SAMPLE_STATUS_LABELS: Worded[SampleStatus, str] = Worded(
    {"HIT": "Hit", "MISS": "Miss", "ERR": "Error", "UNSC": "Unscored"}
)
assert SAMPLE_STATUS_LABELS.keys() == set(get_args(SampleStatus))


class UngradedCellError(ValueError):
    """A part read off a cell that does not hold it: a zero in its place is a miss nobody measured."""


@dataclass(frozen=True, slots=True)
class GradedCell:
    facts: MeasuredCell
    grade: Grade

    @classmethod
    def from_wire(cls, row: Mapping[str, object]) -> GradedCell:
        return cls(MeasuredCell.from_wire(row), Grade.from_wire(row))

    def scored(self, part: str) -> bool:
        """Whether the cell holds *part*, the one its reader names."""
        return part in self.grade.parts

    def value(self, part: str) -> float:
        held = self.grade.parts.get(part)
        if not isinstance(held, float | int):
            raise UngradedCellError(
                f"sample {self.key} holds no number for {part!r}: an ungraded cell answers no part, "
                "so ask `scored` before reading one"
            )
        return float(held)

    @property
    def key(self) -> str:
        """What the cell IS (``Sample.key``) — what two individuals pair on."""
        return self.facts.sample_key

    @property
    def address(self) -> WalkedCell | None:
        """Where the archive holds it and what its grade awaited; ``None`` for a cell never filed."""
        if (answer := self.facts.answer) is None:
            return None
        return WalkedCell(self.key, answer, self.facts.cached, tuple(sorted(set(self.grade.awaits.values()))))

    def filed(self, facts: MeasuredCell) -> GradedCell:
        """Only a field no formula reads may differ from the facts this grade was read off."""
        return GradedCell(facts, self.grade)

    def wire(self) -> dict[str, object]:
        return {**self.facts.wire(), **self.grade.wire()}

    def ledger_wire(self) -> dict[str, object]:
        awaits = {"awaits": dict(self.grade.awaits)} if self.grade.awaits else {}
        return {**self.facts.ledger_wire(), **self.grade.wire(), **awaits}


def measured_cells(rows: Iterable[GradedCell], part: str) -> set[str]:
    """The keys of the cells in *rows* that hold *part*."""
    return {cell.key for cell in rows if cell.scored(part)}


def _ledger_cell(cell: GradedCell | Mapping[str, object]) -> GradedCell:
    return GradedCell.from_wire(cell.ledger_wire() if isinstance(cell, GradedCell) else cell)


# Narrowed on the way IN as on the way out, so a record built live equals itself read back.
LedgerCell = Annotated[
    GradedCell,
    PlainValidator(_ledger_cell),
    PlainSerializer(GradedCell.ledger_wire),
    WithJsonSchema({"type": "object", "additionalProperties": True}),
]


@dataclass(frozen=True)
class CellSheet:
    """A cell's STANDING row is its last row holding the `fitness` role's part, else its last; statistics read
    those."""

    # Its map's facts: every reader past the evaluator reads a part's unit, range and id here.
    evaluator: EvaluatorFacts
    cells: tuple[GradedCell, ...] = ()

    def __len__(self) -> int:
        return len(self.cells)

    def __iter__(self) -> Iterator[GradedCell]:
        return iter(self.cells)

    def __bool__(self) -> bool:
        return bool(self.cells)

    def wire(self) -> list[dict[str, object]]:
        return [cell.wire() for cell in self.cells]

    def awaits(self) -> bool:
        """Whether a row awaits a grader's reply, so a reply landing can move this sheet."""
        return any(cell.grade.awaits for cell in self.cells)

    def said_by(self, lines: CellSheet) -> CellSheet:
        """Its rows, each reply they await in the words *lines* hold of its failed ask: a read off the archive finds
        no reply and no provider's words."""
        if not self.awaits():
            return self
        said = {cell.facts.answer: cell.grade.unscored for cell in lines}

        def worded(cell: GradedCell) -> GradedCell:
            words = {part: why for part, why in said.get(cell.facts.answer, {}).items() if part in cell.grade.awaits}
            return replace(cell, grade=replace(cell.grade, unscored={**cell.grade.unscored, **words}))

        return replace(self, cells=tuple(map(worded, self.cells)))

    def part(self, role: RoleWord) -> str:
        """The part the campaign's knob names for *role*."""
        return self.evaluator.part(role)

    def scored(self, cell: GradedCell) -> bool:
        """Whether *cell* holds the `fitness` role's part."""
        return cell.scored(self.part("fitness"))

    def lacks(self, cell: GradedCell) -> str | None:
        """The part a decision reads, a role's or the elected one, that *cell*, measured, holds only a reason for."""
        read = (*map(self.part, get_args(RoleWord)), self.evaluator.elected)
        return None if cell.facts.errored else next((part for part in read if part in cell.grade.unscored), None)

    def hole(self, cell: GradedCell) -> bool:
        """No decision may stand on *cell*: errored for no fault of its configuration, or lacking a grade one reads."""
        return cell.facts.hole or self.lacks(cell) is not None

    def fillable(self, cell: GradedCell) -> bool:
        """A `hole` a re-walk can fill: an errored cell, or a grade that awaits a reply; any other reads the same again."""
        return cell.facts.hole or self.lacks(cell) in cell.grade.awaits

    def fault(self, cell: GradedCell) -> str | None:
        """Why *cell* holds no measurement or no grade, in its own words."""
        if cell.facts.errored:
            return cell.facts.error or ""
        return None if (part := self.lacks(cell)) is None else cell.grade.unscored[part]

    @property
    def reads_right(self) -> bool:
        """Its `fitness` role's part reads a cell right at 1 and wrong at 0 (`compiler.py::_reads_right`)."""
        return self.evaluator.role("fitness").reads_right

    def standing(self) -> CellSheet:
        """Folded AFTER the grade, so the replicate rule can read it."""
        return replace(self, cells=tuple(self.by_key().values()))

    def _standing[K](self, key: Callable[[GradedCell], K]) -> dict[K, GradedCell]:
        held: dict[K, GradedCell] = {}
        for cell in self.cells:
            k = key(cell)
            if self.scored(cell) or k not in held or not self.scored(held[k]):
                held[k] = cell
        return held

    def by_key(self) -> dict[str, GradedCell]:
        return self._standing(lambda cell: cell.key)

    @cached_property
    def scoreable(self) -> tuple[GradedCell, ...]:
        """The EVIDENCE population: one standing row per cell that holds the `fitness` role's part."""
        return tuple(cell for cell in self.by_key().values() if self.scored(cell))

    def held(self, part: str) -> dict[str, PartValue]:
        """*part* on each standing cell holding it (B12): the one population a level is read over, its own n."""
        return {key: cell.grade.parts[part] for key, cell in self.by_key().items() if cell.scored(part)}

    def column(self, role: RoleWord) -> dict[str, float]:
        """The *role*'s part per cell of `held`: one number each, or its map did not compile."""
        return {key: float(value) for key, value in self.held(self.part(role)).items() if not isinstance(value, dict)}

    def hit(self, cell: GradedCell) -> bool:
        part = self.part("hit")
        return cell.scored(part) and bool(cell.value(part))

    def where(self, keep: Callable[[GradedCell], bool]) -> CellSheet:
        return replace(self, cells=tuple(cell for cell in self.cells if keep(cell)))

    def merged(self, later: CellSheet) -> CellSheet:
        """STANDING by construction: one row per cell, *later* winning each cell both scored."""
        if not (self.cells and later.cells):
            return (self if self.cells else later).standing()
        self._graded_alike(later)
        return replace(self, cells=(*self.cells, *later.cells)).standing()

    def _graded_alike(self, other: CellSheet) -> None:
        if self.evaluator.id != other.evaluator.id:
            raise ValueError(
                f"cells graded under {other.evaluator.id!r} cannot join a sheet graded under {self.evaluator.id!r}"
            )

    def filled_from(self, read: CellSheet) -> CellSheet:
        """The WALK FILL: *read*'s row takes a cell this lacks, or one it holds where it outranks it
        (scored over errored, then measured over replay); never position, as `merged` folds."""
        if not (self.cells and read.cells):
            return self if self.cells else read
        self._graded_alike(read)
        rows = self.by_key()
        for cell in read.cells:
            if (held := rows.get(cell.key)) is None or self._fill_rank(cell) > self._fill_rank(held):
                rows[cell.key] = cell
        return replace(self, cells=tuple(rows.values()))

    def _fill_rank(self, cell: GradedCell) -> tuple[bool, bool]:
        return self.scored(cell), not cell.facts.cached

    def addresses(self) -> list[WalkedCell]:
        return [address for cell in self.cells if (address := cell.address) is not None]

    @classmethod
    def __get_pydantic_core_schema__(cls, _source: object, _handler: object) -> core_schema.CoreSchema:
        # Held as itself, serialized as its rows: no reader can hand a model rows nobody graded.
        return core_schema.is_instance_schema(
            cls,
            serialization=core_schema.plain_serializer_function_ser_schema(
                lambda sheet: sheet.wire(),
                return_schema=core_schema.list_schema(
                    core_schema.dict_schema(core_schema.str_schema(), core_schema.any_schema())
                ),
            ),
        )


# No cells, so no part is ever read off it: its one part `-`, every role's, reads nothing.
_NO_PART = PartFacts(
    id="", rows_fold=None, value_set=None, lo=0.0, hi=1.0, unit="score", reads_right=False, reads=frozenset()
)
NO_CELLS = CellSheet(
    EvaluatorFacts(
        id="",
        parts={"-": _NO_PART},
        graded_parts=GradedParts(fitness="-", composite="-", hit="-"),
        value_sets={},
        units={},
        on_error=frozenset(),
    )
)


def carried_form(facts: MeasuredCell, span: AnswerSpan) -> AnswerForm | None:
    """A reply asked in one JSON slot is in form wherever its backend found the slot, whatever the
    matcher reads off the bare value; one asked otherwise is the matcher's reading."""
    if (slot := facts.pipeline.reply_slot) is None:
        return None
    if not slot:
        return span.form
    return "none" if facts.predicted in ("", NO_RESULT) else "in_form"


# Every pass size — a definition's, a derived default's, a request's — is bounded here: docs/decisions.md § 0010.
MAX_PASS_ROWS: int = 150
# The held-out pass of an L4 seat's inner run, alone (`application/session.py::Launch.max_pass_rows`).
MAX_SEAT_BENCH_ROWS: int = 400


def extract_item_label(c: Any) -> str:
    if isinstance(c, dict):
        return str(c.get("candidate", c))
    return c[0] if isinstance(c, (list, tuple)) else str(c)


def find_rank(items: Sequence[Any], ground_truth: str) -> int | None:
    if not items or not ground_truth:
        return None
    for i, c in enumerate(items):
        if extract_item_label(c) == ground_truth:
            return i + 1
    return None


def is_verifier_graded(ground_truth: str | None) -> bool:
    """Ask this, never ``predicted == NO_RESULT``: ``node_role`` declarations decide that sentinel."""
    return not (ground_truth or "")


VERIFIER_GRADED_TEXT = "verifier-graded — no label"


def ground_truth_text(ground_truth: str | None) -> str:
    if ground_truth is None or is_verifier_graded(ground_truth):
        return VERIFIER_GRADED_TEXT
    return ground_truth


def all_verifier_graded(labels: Iterable[str | None]) -> bool:
    """Empty is False: "measured nothing yet" is not "this backend has no labels"."""
    seen = False
    for label in labels:
        if not is_verifier_graded(label):
            return False
        seen = True
    return seen


def enumerable_truth_labels(cells: Sequence[GradedCell]) -> Counter[str] | None:
    """``None`` where collapse is not a meaningful question: an open space, or one truth per row."""
    truth = Counter(c.facts.ground_truth for c in cells if c.facts.ground_truth)
    if not truth or len(truth) > ANSWER_SPACE_CAP or len(truth) == len(cells):
        return None
    return truth


class ConstantAnswer(NamedTuple):
    """The floor: one label answered to every cell, scoring a cell exactly where its truth is that label."""

    label: str
    share: float

    def score(self, cell: GradedCell) -> float:
        return 1.0 if cell.facts.ground_truth == self.label else 0.0


def constant_answer(truth: Counter[str]) -> ConstantAnswer:
    label, n = truth.most_common(1)[0]
    return ConstantAnswer(label, n / sum(truth.values()))


def graded_answer(facts: MeasuredCell, grade: Grade) -> str | None:
    """What the formula compared to the truth, the whole reply where it reads no span; ``None`` is no answer."""
    said = facts.predicted if (span := grade.reading("span")) is None else span
    return None if said in ("", NO_RESULT) else said


def is_answer_collapsed(cells: Sequence[GradedCell], parent: CellSheet) -> bool:
    """The ABSENCE of a measurement, not a low score: one answer where the parent, on the same
    cells, answered apart. A parent alike there makes it the panel's draw, which θ reads."""
    answered = [c for c in cells if not c.facts.errored]
    said = {graded_answer(c.facts, c.grade) for c in answered}
    if len(said) != 1 or None in said:
        return False
    theirs = parent.by_key()
    apart = {
        graded_answer(p.facts, p.grade)
        for c in answered
        if (p := theirs.get(c.key)) is not None and not p.facts.errored
    }
    if len(apart - {None}) < 2:
        return False
    truth = enumerable_truth_labels(answered)
    if truth is not None:
        return len(truth) >= 2
    return all_verifier_graded(c.facts.ground_truth for c in answered) and not all(parent.hit(c) for c in answered)
