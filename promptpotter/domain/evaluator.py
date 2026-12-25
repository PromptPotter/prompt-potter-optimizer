"""A campaign's evaluator: one map of named expressions over the run's record, compiled once per run
(`compiler.py::compile_evaluator`). Every number a reader ranks, cuts or reports on is a named part, and every key
reads the closure ids of the parts its reader names."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, NamedTuple, get_args

from promptpotter.domain.scoring import (
    CellSheet,
    EvaluatorFacts,
    Grade,
    GradedCell,
    GradedParts,
    MeasuredCell,
    PartFacts,
    RoleWord,
)
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.hashing import stable_hash

# A grade's read of the reply store: the reply filed under a request's key, else ``None`` (J10).
type ReplyRead = Callable[[str], str | None]


class GraderAsk(NamedTuple):
    """One grader's request on one cell (J15): the part that sends it, its `hash_call` key, the request, its gateway."""

    part: str
    key: str
    request: object
    provider: str


class GraderCall(StrictModel):
    """A grader's one `model` call (J7), read off its part's text alone (J18): what admission prices, the free tier
    fences and a mint's routes list."""

    part: str
    model: str
    provider: str
    temperature: float
    max_tokens: int | None

    def answered_by(self) -> tuple[str, str]:  # As `NodeCall.answered_by` names a call's.
        return self.provider, self.model


class RowSelection(NamedTuple):
    """A named set of rows a text reads, at its *scope*: `rows`, whose cells an aggregate folds (`rows=<name>`); `pair`,
    the one reference a pair row reads an arm against (`over=<name>`); `field`, the members a field row reads at once,
    each against the adopted pick (`over=<name>`). A closed one is stated by the read that closes it, and only a
    campaign part reads it; an open one is handed by its reader, and only a knob's text reads it."""

    name: str
    description: str
    scope: Literal["rows", "pair", "field"]
    closed: bool

    @property
    def keyword(self) -> Literal["rows", "over"]:
        return "rows" if self.scope == "rows" else "over"


ROW_SELECTIONS: dict[str, RowSelection] = {
    row.name: row
    for row in (
        # The unerrored cells of the read that closes it, the root's reference read (`node_context.py::measure_reference`).
        RowSelection("origin", "The unerrored cells of the root's reference read, on every fork.", "rows", True),
        RowSelection("parent", "The cells this round filed for the arm's one lineage parent.", "pair", False),
        RowSelection(
            "initial",
            "The cells of every arm `initial_population` made in the last standing round that began with no "
            "population, each arm's as it holds them.",
            "rows",
            False,
        ),
        RowSelection("rival", "The cells one other arm of the race has walked.", "pair", False),
        RowSelection(
            "adopted", "The adopted pick's cells as its reader re-read it on the round's draw.", "pair", False
        ),
        RowSelection(
            "rivals",
            "The crown's subjects, the pooled parent among them, each against the adopted pick.",
            "field",
            False,
        ),
        RowSelection(
            "racing",
            "The race's standing arms but the adopted pick, each against it; K counts them all.",
            "field",
            False,
        ),
        RowSelection(
            "entrants", "Every arm the race's fit holds: its admitted priors and its standing arms.", "field", False
        ),
    )
}


class BoundValue(FrozenModel):
    """One aggregate of a text as the rows it reads gave it: its value and the rows it read (``None``: a reading that
    names no count). A ``rows=origin`` aggregate's, filed once its selection closes (`EvaluatorBoundRecord`), and each
    term a knob's text read (`PartReading`)."""

    value: float
    n: int | None


class Pending(NamedTuple):
    """An aggregate over a selection with no value yet: what it *reads*, the parts it names written out, which its
    value is filed by, and the *parts* reading it, absent on every cell."""

    reads: str
    parts: frozenset[str]


class PartReading(FrozenModel):
    """A text read over its reader's rows (`CompiledExpression.read`): its value, ``None`` where any term it needs is
    absent, and each term by its canonical text; an absent term is left out."""

    value: float | None
    terms: dict[str, BoundValue]


@dataclass(frozen=True)
class PartText:
    """What a knob holding a text of the campaign's evaluator accepts, beside its `Knob`: the scopes its text may have
    (`cell`: one number per cell; `rows`: one over the reader's rows; `pair`: one over the arm and a reference; `field`:
    one per member of a field, read at once), the open selections it may name, and what it answers. ``bare``: the value
    is a campaign part's name alone. One walk over the selected optimizer's knobs reads it
    (`optimizer_manifest.py::knob_texts`)."""

    scopes: frozenset[Literal["cell", "rows", "pair", "field"]]
    answers: Literal["flag", "number", "probability"]
    references: frozenset[str] = frozenset()
    bare: bool = False


def closure_said(
    texts: Mapping[str, str],
    revisions: Mapping[str, int],
    sources: Mapping[str, str],
    bound: Mapping[str, float | None],
    labels: tuple[str, ...] | None,
    *,
    named: bool,
) -> dict[str, object]:
    """Everything a part's value depends on, and nothing a reader does not read: its closure's texts as Python spells
    them, the revision of each function it calls, the source of each binding it reads, each bound value it reads
    (``None`` where none is filed yet), the closed label set it reads a reply by, and whether the knob names it (its
    charge reads its `lo`). What `closure_id` hashes."""
    said: dict[str, object] = {"texts": texts, "revisions": revisions, "sources": sources, "named": named}
    # A clause its closure reads nothing of is not said, not even empty: one changing shape re-keys its readers alone.
    if bound:
        said["bound"] = bound
    if labels is not None:
        said["labels"] = labels
    return said


def closure_id(said: Mapping[str, object]) -> str:
    """A part's id: its `closure_said`, hashed."""
    return f"part_{stable_hash(said, length=8)}"


def evaluator_id(closures: Mapping[str, str], graded_parts: GradedParts) -> str:
    """The whole map's: each part's closure id by name, and the knob."""
    said = {"parts": dict(sorted(closures.items())), "graded_parts": graded_parts.model_dump(mode="json")}
    return f"evaluator_{stable_hash(said, length=8)}"


def role_ids(facts: EvaluatorFacts) -> dict[RoleWord, str]:
    """The closure id of the part each role reads: the numbers of two evaluators join only where these are equal."""
    return {role: facts.role(role).id for role in get_args(RoleWord)}


@dataclass(frozen=True)
class Evaluator:
    """The compiled map. ``grade`` evaluates every cell-scope part on a cell, in closure order; ``facts`` is what a
    sheet carries, never the map."""

    facts: EvaluatorFacts
    # The closed label set its replies are read by (`Bank.closed_labels`); ``None`` over an open bank.
    labels: tuple[str, ...] | None
    # Each part's text, by name.
    texts: Mapping[str, str]
    # The contract rows the knob's parts' closures apply to `predicted`, or to the gold alone: what shapes the target.
    contract_rows: tuple[str, ...]
    # Each aggregate over a selection with no value yet, by its text.
    pending: Mapping[str, Pending]
    # A cell's grade, beside the words each grader request its provider failed on, by key.
    reads_cell: Callable[[MeasuredCell, Mapping[str, str]], Grade]
    # Each pending aggregate's value and row count over a selection's cells (`bind`).
    binds_rows: Callable[[Sequence[MeasuredCell]], dict[str, tuple[float, int]]]
    # The parts whose own text calls a row that sends (`Function.sends`).
    sending: frozenset[str]
    # Whether a part reads what a compaction moves (`CellBinding.cold`): its answers are graded rejoined.
    reads_cold: bool
    # The calls `reads_cell`'s grade makes, each reply it reads and each it awaits.
    asks_cell: Callable[[MeasuredCell, Mapping[str, str]], tuple[GraderAsk, ...]]
    # The calls a cell may still make before it is graded, one behind a condition included, each at its widest text.
    may_ask_cell: Callable[[MeasuredCell], tuple[GraderAsk, ...]]

    def asks(self, facts: MeasuredCell, failed: Mapping[str, str] | None = None) -> tuple[GraderAsk, ...]:
        """The calls the sending parts make as `grade` reads *facts*, so one behind a condition asks once what it reads
        is answered: none on an errored cell, nor where a binding is absent."""
        return () if facts.errored or not self.sending else self.asks_cell(facts, failed or {})

    def may_ask(self, facts: MeasuredCell) -> tuple[GraderAsk, ...]:
        """The most *facts*' row may ask from here, which its one hold covers (`replies.py::ask`)."""
        return () if facts.errored or not self.sending else self.may_ask_cell(facts)

    def bind(self, cells: Iterable[MeasuredCell]) -> dict[str, tuple[float, int]]:
        """Each pending aggregate as *cells*, its selection's rows, read it: what the selection's close files."""
        return self.binds_rows(list(cells)) if self.pending else {}

    @property
    def id(self) -> str:
        return self.facts.id

    @property
    def graded_parts(self) -> GradedParts:
        return self.facts.graded_parts

    def part(self, role: RoleWord) -> str:
        return self.facts.part(role)

    def role(self, role: RoleWord) -> PartFacts:
        return self.facts.role(role)

    def text(self, role: RoleWord) -> str:
        return self.texts[self.part(role)]

    def grade(self, facts: MeasuredCell, failed: Mapping[str, str] | None = None) -> GradedCell:
        return GradedCell(facts, self.reads_cell(facts, failed or {}))

    def sheet(self, facts: Iterable[MeasuredCell]) -> CellSheet:
        return self.graded(map(self.grade, facts))

    def graded(self, cells: Iterable[GradedCell]) -> CellSheet:
        """Cells this evaluator already graded, under its facts."""
        return CellSheet(self.facts, tuple(cells))
