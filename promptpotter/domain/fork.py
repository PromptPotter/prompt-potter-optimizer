"""A fork: its trigger and the side a cut continues on, its config delta, and a rebase's request."""

import enum
from typing import NamedTuple, Self

from pydantic import Field, field_validator, model_validator

from promptpotter.domain.pipeline_schema import ManifestNodeOverlay
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.spend import Budget, cycle_axes_only
from promptpotter.domain.strict_model import FrozenModel


class ForkTrigger(enum.StrEnum):
    """The act that cut a fork: an operator's rewind or steer, a layer's rebase, a resume's divergence."""

    OPERATOR_REWIND = "operator_rewind"
    OPERATOR_STEERED = "operator_steered"
    OPTIMIZER_REBASE = "optimizer_rebase"
    SCORING_DIVERGENCE = "scoring_divergence"

    @property
    def by_person(self) -> bool:
        return self in (ForkTrigger.OPERATOR_REWIND, ForkTrigger.OPERATOR_STEERED)


class ForkDirection(enum.StrEnum):
    """Which side of a cut the run CONTINUES on, the half a cut alone cannot say."""

    # The CHILD is the branch; the parent stays the line it was.
    OFFSHOOT = "offshoot"
    # The CHILD is the continuation; the parent is what was left behind.
    SUPERSEDE = "supersede"


class ForkDecline(enum.Enum):
    """Why a fork the layer proposed stands on no node, worded: the step's record says it."""

    NO_PICK = "the round it was proposed in holds no pick on the line's spine"
    NO_LEVEL = "no pick on the line's spine has a paired reading to rank it by"
    ONLY_CUT = "every pick with a paired reading on the line's spine was cut before its draw's end"
    NOTHING_NEW = (
        "every pick with a paired reading is the origin or the one the line stands on, and the fork "
        "changes nothing, so it would replay what it left"
    )
    CUT = "the arm it names to stand on was cut before its draw's end"
    UNPAIRED = "the arm it names to stand on shares no read cells with the arm the line stands on"
    BELOW = "the arm it names to stand on reads below the arm the line stands on"


class Declined(NamedTuple):
    """A fork no node took: why, and the reading a re-election was declined on."""

    why: ForkDecline
    reading: str | None = None

    @property
    def text(self) -> str:
        return self.why.value if self.reading is None else f"{self.why.value}: {self.reading}"


# Derived from the trigger, never stored. Exhaustiveness is checked at import below.
FORK_DIRECTION: dict[ForkTrigger, ForkDirection] = {
    ForkTrigger.OPERATOR_STEERED: ForkDirection.OFFSHOOT,
    ForkTrigger.OPERATOR_REWIND: ForkDirection.SUPERSEDE,
    ForkTrigger.OPTIMIZER_REBASE: ForkDirection.SUPERSEDE,
    ForkTrigger.SCORING_DIVERGENCE: ForkDirection.SUPERSEDE,
}


_undirected = [t for t in ForkTrigger if t not in FORK_DIRECTION]


if _undirected:
    raise RuntimeError(
        f"ForkTrigger members missing from FORK_DIRECTION: {_undirected}. A cut whose "
        "direction nobody declared renders as an offshoot, which is a lie half the time."
    )


del _undirected


class ConfigOverrides(FrozenModel):
    """A fork's campaign-config delta, in which an absent field inherits the parent's value."""

    # Laid axis by axis over the parent's `optimization.budget`.
    budget: Budget = Budget()
    # Laid key by key onto the parent's `optimization.nodes`; nothing here switches the manifest.
    nodes: dict[str, ManifestNodeOverlay] = Field(default_factory=dict)
    # Laid part by part over the parent's `CampaignConfig.evaluator`; `{name: E}` is the `evaluator:name=E` lens.
    evaluator: dict[str, str] = Field(default_factory=dict)

    _cycle_axes = field_validator("budget")(cycle_axes_only)


def lens_overrides(part: tuple[str, str] | None) -> ConfigOverrides:
    """The `evaluator:<name>=<expression>` lens as a fork's delta, or no delta without one."""
    return ConfigOverrides(evaluator=dict([part])) if part else ConfigOverrides()


class ForkRemainder(FrozenModel):
    """What a cycle's rounds cap has left, which an offshoot takes as its own."""

    rounds_closed: int = Field(description="Rounds closed AFTER the origin — what `budget.rounds` counts")
    parent_rounds: int | None = Field(description="The cycle's rounds cap; null where it has none")
    rounds: int | None = Field(description="`parent_rounds` less `rounds_closed`, never under 1")

    @classmethod
    def of(cls, *, rounds_closed: int, rounds: int | None) -> ForkRemainder:
        return cls(
            rounds_closed=rounds_closed,
            parent_rounds=rounds,
            rounds=None if rounds is None else max(1, rounds - rounds_closed),
        )

    def past_cut(self, cut_round: int) -> ForkRemainder:
        """A superseding fork's cap re-counts the rounds it lifts below *cut_round*."""
        if self.rounds is None:
            return self
        return self.model_copy(update={"rounds": max(cut_round - 1, 0) + self.rounds})

    def under(self, overrides: ConfigOverrides) -> ConfigOverrides:
        """A rounds axis the overrides NAME wins, ``0`` and a lift included."""
        left = Budget() if self.rounds is None else Budget(rounds=self.rounds)
        return overrides.model_copy(update={"budget": left.over(overrides.budget)})


class ForkSpec(FrozenModel):
    """A cut's ask: which act and why, filed on the fork's mint as its asker gave it. Who asked an operator's is its
    command's alone (`command_events.py::CommandRecord`): whoever reads a campaign reads this."""

    trigger: ForkTrigger
    reason: str
    # The escalation layer that asked; null for an operator's cut and the engine's own.
    layer: str | None = None

    @property
    def direction(self) -> ForkDirection:
        return FORK_DIRECTION[self.trigger]


class RebaseRequest(FrozenModel):
    """A policy change and a rewind are ONE move: the new axis is searched only on the sibling."""

    # The cut: the first round the fork runs, every round below it lifted.
    fork_from_round: int = Field(ge=1)
    ask: ForkSpec
    config_overrides: ConfigOverrides | None = None
    # The round the fork hangs from, re-elected to the arm a layer named; ``None`` keeps the round's own pick.
    hangs_from: RoundClosedRecord | None = None

    @model_validator(mode="after")
    def _hangs_from_its_branch(self) -> Self:
        if self.hangs_from is not None and self.hangs_from.round != self.fork_from_round - 1:
            raise ValueError(
                f"a fork cut at round {self.fork_from_round} hangs from round "
                f"{self.fork_from_round - 1}, not the round {self.hangs_from.round} it re-elects"
            )
        return self
