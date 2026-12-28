from dataclasses import dataclass
from functools import cached_property

from promptpotter.application.optimizer_manifest import ManifestSelection
from promptpotter.domain.arms import Concluded
from promptpotter.domain.cycle_state import StandingRounds
from promptpotter.domain.records.decision import ReplayContext
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import FrozenModel


@dataclass(frozen=True, eq=False)
class MaskCycle:
    """``rounds`` is the cycle's whole line, ascending, its rows graded as the record reads the cycle; a fork's parent
    stood below ``cut_round`` at its start (`CycleIndex.cut_round`)."""

    cycle_id: str
    rounds: list[Round]
    standing: StandingRounds
    # The one the cycle loads now, which a replay is asked under.
    optimizer: ManifestSelection
    parent_cycle_id: str | None = None
    cut_round: int | None = None
    # Whether a fork laying the lens may keep them (`Resolution.asks_as`).
    kept: bool = True

    @cached_property
    def prompt_hashes(self) -> dict[str, str]:
        return self.optimizer.prompt_hashes()

    def context(self, rd: Round) -> ReplayContext:
        decisions = self.standing.at(rd.round).decisions
        return ReplayContext(rd, decisions, tuple(self.rounds), self.optimizer.initial_sources)


@dataclass(frozen=True, eq=False)
class MaskRecord:
    cycles: list[MaskCycle]
    # The `<name>=<expression>` an `evaluator:` lens lays into the map, which a fork applying it carries.
    criterion: str | None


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
