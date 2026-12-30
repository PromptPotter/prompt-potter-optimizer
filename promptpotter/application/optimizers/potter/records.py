import enum
from collections.abc import Sequence

from pydantic import Field

from promptpotter.domain.arms import ReplyItem
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.optimizer_state import RoundOutput, StateSlice
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import StallEffect
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.validators import ValidatorOutcome


class Recombination(FrozenModel):
    """One recombination spec as a host wrote it: the main's and the donor's pool labels, the
    loci the donor gives, and the reply item that wrote it."""

    main: str
    donor: str
    from_donor: list[str]
    changes_description: str = ""
    source: ReplyItem


class L2Memory(StateSlice, kind="l2_memory"):
    """What `l2_context` alone writes; a fire landing after its round's close restates it there."""

    note: str = Field(
        default="",
        description=(
            "What L2's last fire says of the edits tried: whether they are diverse and tailored, and what the "
            "next ones do differently."
        ),
    )
    recombinations: list[Recombination] = Field(
        default_factory=list,
        description="The children L2's last fire named for ``l1_generate`` to add in ``for_round``.",
    )
    for_round: int | None = Field(
        default=None, description="The round that fire wrote for; any other round's L1 adds none of its children."
    )

    def standing_note(self, rounds: Sequence[Round]) -> str:
        """The note, until the line advances: a new parent leaves the edits it judged behind."""
        since = [] if self.for_round is None else [r for r in rounds if r.round >= self.for_round]
        return "" if any(r.election.stall is StallEffect.RESETS for r in since) else self.note


class L3Memory(StateSlice, kind="l3_memory"):
    """What `l3_plan` alone writes; a fire landing after its round's close restates it there."""

    plan: str = Field(
        default="",
        description=(
            "Strategic frame written by ``l3_plan`` and read by every layer "
            "next round; persistent until the next L3 fire. Empty until L3 "
            "fires for the first time."
        ),
    )
    note: str = Field(default="", description="L3's sticky note to the layers below it.")
    guard_breaches: list[ValidatorOutcome] = Field(
        default_factory=list, description="What the post-parse guards caught on L3's last output."
    )


class LayerCounters(FrozenModel):
    """``entered_round`` is the line round the layer's patience was last seeded or reset at, ``None`` until its first read: a later round stamped `StallEffect.RESETS` resets it."""

    fires: int = 0
    stall_count: int = 0
    entered_round: int | None = None


class Ladder(StateSlice, kind="ladder"):
    """``l1_stall_count`` is the PACING count a fire resets — never `rounds_without_advance`, which none does."""

    l1_stall_count: int = 0
    l2: LayerCounters = LayerCounters()
    l3: LayerCounters = LayerCounters()


class L1Readout(RoundOutput, kind="l1_readout"):
    """What this round's `l1_generate` call produced."""

    # STORED, not derived: the share of `l1_proposed` no reject posture killed, fixed before any score.
    # ``None`` where nothing was proposed: a share of zero proposals is no yield.
    l1_yield: float | None = None
    l1_proposed: int = 0
    l1_rejected: dict[ValidationReason, int] = Field(default_factory=dict)
    # The round owns it: a parse failure yields no candidate to charge.
    l1_parse_failure: ValidationReason | None = None
    # What was wrong with that reply, in words; empty beside no failure.
    l1_parse_fault: str = ""


class ExplorationBudget(enum.StrEnum):
    """ONE source for the ``escalation_panel`` and what a citation may be (`l1.py::citable_fields`)."""

    TIGHT = "tight"  # improving — exploit the parent
    NORMAL = "normal"  # stalling — an empty citation permitted
    WIDE = "wide"  # patience exhausted — explore freely


def exploration_budget(stall_count: int, l1_patience: int) -> ExplorationBudget:
    if stall_count <= 0:
        return ExplorationBudget.TIGHT
    if stall_count >= l1_patience:
        return ExplorationBudget.WIDE
    return ExplorationBudget.NORMAL
