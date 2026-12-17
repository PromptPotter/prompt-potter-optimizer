import enum
from typing import cast

from pydantic import Field

from promptpotter.domain.arms import ReplyItem
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.optimizer_state import RoundOutput, StateSlice
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.validators import ValidatorOutcome


class L1Layout(StrictModel):
    # Declared in render order: `model_dump()` puts it on disk and `dispatch/layout.py` asserts it.
    persona: list[str] = Field(default_factory=list)
    task_intent: list[str] = Field(default_factory=list)
    thinking_style: list[str] = Field(default_factory=list)
    problem_description: list[str] = Field(default_factory=list)

    def all_placeholders(self) -> list[str]:
        return [name for region in type(self).model_fields for name in self.region(region)]

    def region(self, name: str) -> list[str]:
        if name not in type(self).model_fields:
            raise KeyError(f"Unknown L1 layout region: {name}")
        return cast("list[str]", getattr(self, name))


class Recombination(FrozenModel):
    """One recombination spec as a host wrote it: the main's and the donor's pool id heads, the
    loci the donor gives, and the reply item that wrote it."""

    main: str
    donor: str
    from_donor: list[str]
    changes_description: str = ""
    source: ReplyItem


class L2Memory(StateSlice, kind="l2_memory"):
    """What `l2_context` alone writes; a fire landing after its round's close restates it there."""

    recombinations: list[Recombination] = Field(
        default_factory=list,
        description="The children L2's last fire named for ``l1_generate`` to add in ``for_round``.",
    )
    for_round: int | None = Field(
        default=None, description="The round those children join; any other round's L1 adds none of them."
    )
    guard_breaches: list[ValidatorOutcome] = Field(
        default_factory=list,
        description="What the post-parse guards caught on L2's last output; rendered to L2 next fire.",
    )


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
    l1_exploration_budget: str | None = None
    # The round owns it: a parse failure yields no candidate to charge.
    l1_parse_failure: ValidationReason | None = None
    # The AxisIndex's peaked axes as L1 proposed, which no later reading of the index rebuilds.
    axis_memory_peaked: list[str] = Field(default_factory=list)


class ExplorationBudget(enum.StrEnum):
    """ONE source for the ``escalation_panel`` signal and the review writer's ``ValidatorContext``: prompt and validator agree."""

    TIGHT = "tight"  # improving — exploit the parent; speculative gambles rejected
    NORMAL = "normal"  # stalling — an empty citation permitted
    WIDE = "wide"  # patience exhausted — explore freely; a PEAKED axis is mutable with a wide rebut


def exploration_budget(stall_count: int, l1_patience: int) -> ExplorationBudget:
    if stall_count <= 0:
        return ExplorationBudget.TIGHT
    if stall_count >= l1_patience:
        return ExplorationBudget.WIDE
    return ExplorationBudget.NORMAL
