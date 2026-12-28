"""What a phase of walks asks its race (`turns.py::run_walks`), once no call it sent is out: ONE call,
`Decider.decide`, on a view of every live walk, answered by the stops it cuts and the calls it
sends, each decision closing a block every survivor shares."""

from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Protocol

from promptpotter.domain.arms import Elimination
from promptpotter.domain.bank import Sample
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phase_acts import RowsRan
from promptpotter.domain.scoring import CellSheet, GradedCell
from promptpotter.domain.validators import StopSignal


@dataclass(frozen=True)
class WalkView:
    """A live walk as its race decides on it."""

    taken: Sequence[GradedCell]
    # Its untaken rows in the order it takes them.
    untaken: Sequence[Sample]
    # The rows it takes in all.
    budget: int

    @property
    def left(self) -> int:
        return self.budget - len(self.taken)


@dataclass(frozen=True)
class View[K: Hashable]:
    walks: Mapping[K, WalkView]
    # The phase's first decision: no row read yet, so it cuts none and only sends.
    opening: bool


@dataclass(frozen=True)
class Decision[K: Hashable]:
    """``order``: a walk whose untaken rows the race ranks, all of them, its ``sends`` leading; a walk it names none
    keeps its own."""

    stops: Mapping[K, StopSignal] = field(default_factory=dict)
    # Each survivor's calls, in the order it takes them.
    sends: Mapping[K, Sequence[Sample]] = field(default_factory=dict)
    order: Mapping[K, Sequence[Sample]] = field(default_factory=dict)


class Decider[K: Hashable](Protocol):
    def decide(self, view: View[K]) -> Decision[K]:
        """Read off the rows taken alone: no cell a press sent ahead enters, so a press never moves a decision."""
        ...


def survivors[K: Hashable](view: View[K], stops: Mapping[K, StopSignal]) -> dict[K, WalkView]:
    """The walks a decision sends to: neither cut nor done."""
    return {key: walk for key, walk in view.walks.items() if key not in stops and walk.left}


class RoundRace(Decider[ArmKey], Protocol):
    """``judge`` reads a decided arm BEFORE ``admit`` makes it a prior; ``decide`` cuts and sends
    to every live walk at once. Its one implementation is the toolkit's (`optimizers/race.py::Test`)."""

    @property
    def races_adopted(self) -> bool:
        """Whether the adopted pick is in its field, walked beside the arms and never cut."""
        ...

    @property
    def n_priors(self) -> int: ...

    @property
    def priors(self) -> Mapping[ArmKey, CellSheet]:
        """Each prior a later arm is paired with, in prior order: the bench catches it up on a cell it lacks."""
        ...

    def judge(self, signal: StopSignal | None, key: ArmKey, labels: Mapping[ArmKey, str]) -> Elimination | None: ...

    def admit(self, _key: ArmKey, _results: Sequence[GradedCell]) -> None:
        """A decided arm's rows: it joins the priors."""
        ...

    def catch_up(self, _key: ArmKey, _cells: Sequence[GradedCell]) -> None:
        """A prior's caught-up cells, folded onto the rows it holds."""
        ...

    @property
    def rows_ran(self) -> RowsRan:
        """The row choice it runs, which the round's measure record names."""
        ...
