from pydantic import Field

from promptpotter.domain.arms import Concluded
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.decision import DecisionRecord
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import FrozenModel


class MaskReading(FrozenModel):
    # The level of the part the `composite` role names.
    composite: float
    fitness: float | None
    # The level of the part the round's election was read on (`Election.elects_on`).
    elected: float | None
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
    """``parent`` is round ``N-1``'s winner under the record's evaluator; under a SAMPLE-SET mask, ``load.py::_parent``."""

    cycle_id: str
    round: int
    candidates: list[MaskCandidate] = Field(default_factory=list)
    parent: MaskReading | None = None
    # Its rows graded as the record reads its cycle.
    round_data: Round
    decisions: list[DecisionRecord]


class ReplayedUnder(FrozenModel):
    """What the optimizer a cycle loads answers a replay (`ManifestSelection.prompt_hashes`, `.initial_sources`)."""

    prompt_hashes: dict[str, str]
    made_initial: frozenset[str]


class MaskCycle(FrozenModel):
    """``rounds`` is the cycle's whole line; a fork's parent stood below ``cut_round`` at its start
    (`CycleIndex.cut_round`)."""

    cycle_id: str
    parent_cycle_id: str | None = None
    cut_round: int | None = None
    rounds: list[MaskRound] = Field(default_factory=list)
    # Whether a fork laying the lens may keep them (`Resolution.asks_as`).
    kept: bool = True
    # Carried only under ``with_replay``.
    replay: ReplayedUnder | None = None


class MaskRecord(FrozenModel):
    cycles: list[MaskCycle] = Field(default_factory=list)
    # The `<name>=<expression>` an `evaluator:` lens lays into the map, which a fork applying it carries.
    criterion: str | None = None


class SpineCycle(FrozenModel):
    """Every term is a round-CLOSE fact on the ledger, so a rewind is decided without opening one round file."""

    cycle_id: str
    parent_cycle_id: str | None = None
    cut_round: int | None = None
    # Each node's pick in fitness over the origin: its paired lifts over each adopted, summed up the line.
    # Every round the cycle closed is a node; ``None`` where a rung of its ladder was never read (`LiftLevels`).
    level_by_round: dict[int, float | None]
    # The arm each node's line stands on once it closed: a held round's is its parent.
    pick_by_round: dict[int, Concluded]
