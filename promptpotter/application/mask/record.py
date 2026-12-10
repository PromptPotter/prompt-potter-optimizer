from pydantic import Field

from promptpotter.domain.cycle_paths import Lens
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.decision import DecisionRecord
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.worded import Worded

#: The `score:` formulas a picklist offers by name, keyed as the `lens=` it sends; any other is the operator's.
SCORE_LENS_LABELS: Worded[str, str] = Worded({Lens("score", "fitness").spelling: "Fitness"})


class MaskReading(FrozenModel):
    composite_fitness: float
    fitness: float | None
    # `fitness` is the mean over exactly these.
    n_scored: int


class MaskCandidate(FrozenModel):
    """``is_eligible`` is a recorded fact, invariant under a scoring swap."""

    key: ArmKey
    reading: MaskReading | None = None
    is_selected: bool = False
    is_eligible: bool = True
    # The ``Elimination.context["gate"]`` that stopped it; ``None`` ran to completion.
    abort: str | None = None


class MaskRound(FrozenModel):
    """``parent`` is round ``N-1``'s winner under the record's scorer; under a SAMPLE-SET mask, ``load.py::_parent``."""

    cycle_id: str
    round: int
    candidates: list[MaskCandidate] = Field(default_factory=list)
    parent: MaskReading | None = None
    # Carried only under ``with_replay``.
    round_data: Round | None = None
    decisions: list[DecisionRecord] = Field(default_factory=list)


class MaskCycle(FrozenModel):
    """``rounds`` is the cycle's whole line; a fork's parent stood below ``stood_below`` at its start
    (`CycleIndex.stood_below`)."""

    cycle_id: str
    parent_cycle_id: str | None = None
    stood_below: int | None = None
    rounds: list[MaskRound] = Field(default_factory=list)


class MaskRecord(FrozenModel):
    cycles: list[MaskCycle] = Field(default_factory=list)
    # The `per_cell` formula a fork applying the lens carries: a `dials:` lens realized.
    criterion: str | None = None


class SpineCycle(FrozenModel):
    """Every term is a round-CLOSE fact on the ledger, so a rewind is decided without opening one round file."""

    cycle_id: str
    parent_cycle_id: str | None = None
    cut_round: int | None = None
    # Each node's pick in fitness over the origin: its paired lifts over each adopted, summed up the line.
    # Every round the cycle closed is a node; ``None`` where a rung of its ladder was never read.
    level_by_round: dict[int, float | None]
    # The individual each node's line stands on once it closed: a held round's is its parent.
    pick_by_round: dict[int, str]
