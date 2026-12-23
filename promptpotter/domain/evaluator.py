"""A campaign's evaluator: one map of named expressions over the run's record, compiled once per run
(`compiler.py::compile_evaluator`). Every number a reader ranks, cuts or reports on is a named part, and every key
reads the closure ids of the parts its reader names."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import NamedTuple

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
from promptpotter.shared.hashing import stable_hash


class RowSelection(NamedTuple):
    """A named set of rows an aggregate reads (`rows=<name>`), stated by the read that closes it."""

    name: str
    description: str


# The one selection: the unerrored cells of the read that closes it, the root's reference read
# (`node_context.py::measure_reference`).
ROW_SELECTIONS: dict[str, RowSelection] = {
    "origin": RowSelection("origin", "The unerrored cells of the root's reference read, on every fork.")
}


def closure_said(
    texts: Mapping[str, str],
    revisions: Mapping[str, int],
    sources: Mapping[str, str],
    judges: Mapping[str, str],
    bound: Mapping[str, float | None],
    *,
    named: bool,
) -> dict[str, object]:
    """Everything a part's value depends on, and nothing a reader does not read: its closure's texts as Python spells
    them, the revision of each function it calls, the source of each binding it reads, each judge's instrument, each
    bound value it reads (``None`` where none is filed yet), and whether the knob names it (its charge reads its `lo`).
    What `closure_id` hashes, and what the freeze (`build_specs.py::map_freeze`) files and compares."""
    said: dict[str, object] = {"texts": texts, "revisions": revisions, "sources": sources, "named": named}
    # A clause its closure reads nothing of is not said, not even empty: one changing shape re-keys its readers alone.
    said |= {clause: held for clause, held in (("judges", judges), ("bound", bound)) if held}
    return said


def closure_id(said: Mapping[str, object]) -> str:
    """A part's id: its `closure_said`, hashed."""
    return f"part_{stable_hash(said, length=8)}"


def evaluator_id(closures: Mapping[str, str], graded_parts: GradedParts) -> str:
    """The whole map's: each part's closure id by name, and the knob."""
    said = {"parts": dict(sorted(closures.items())), "graded_parts": graded_parts.model_dump(mode="json")}
    return f"evaluator_{stable_hash(said, length=8)}"


@dataclass(frozen=True)
class Evaluator:
    """The compiled map. ``grade`` evaluates every cell-scope part on a cell, in closure order; ``facts`` is what a
    sheet carries, never the map."""

    facts: EvaluatorFacts
    # Each part's text, by name.
    texts: Mapping[str, str]
    # What each part's closure id hashes (`closure_said`), by name.
    said: Mapping[str, Mapping[str, object]]
    # The contract rows the knob's parts' closures apply to `predicted`: what shapes the target.
    contract_rows: tuple[str, ...]
    # Each aggregate over a selection with no value yet, with the parts reading it, absent on every cell.
    pending: Mapping[str, frozenset[str]]
    reads_cell: Callable[[MeasuredCell], Grade]
    # Each pending aggregate's value and row count over a selection's cells (`bind`).
    binds_rows: Callable[[Sequence[MeasuredCell]], dict[str, tuple[float, int]]]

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
        return self.facts.graded_parts.part(role)

    def role(self, role: RoleWord) -> PartFacts:
        return self.facts.role(role)

    def text(self, role: RoleWord) -> str:
        return self.texts[self.part(role)]

    def grade(self, facts: MeasuredCell) -> GradedCell:
        return GradedCell(facts, self.reads_cell(facts))

    def sheet(self, facts: Iterable[MeasuredCell]) -> CellSheet:
        return self.graded(self.grade(cell) for cell in facts)

    def graded(self, cells: Iterable[GradedCell]) -> CellSheet:
        """Cells this evaluator already graded, under its facts."""
        return CellSheet(self.facts, tuple(cells))
