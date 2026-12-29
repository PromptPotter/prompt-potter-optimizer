import math
from collections.abc import Collection, Mapping
from enum import StrEnum
from typing import Annotated, Literal, NamedTuple, assert_never, get_args

from pydantic import Field

from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.paired_reading import PairedReading, ReadingState, ReadingStateKind
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.identity import Principal
from promptpotter.shared.worded import Worded, Wording


class StallEffect(StrEnum):
    STARTS = "starts"
    RESETS = "resets"
    COUNTS = "counts"
    SKIPS = "skips"


class RoundEnding(StrEnum):
    """How a round's election ended: adopted origin, crowned, moved uncrowned, held, or re-elected by a layer."""

    ADOPTED = "adopted"
    CROWNED = "crowned"
    MOVED = "moved"
    HELD = "held"
    # A layer's act after the close (`Election.reelection`), never a promotion.
    REELECTED = "reelected"

    @property
    def moves_line(self) -> bool:
        """Off the round before it: an adopted origin starts the line, a held round stands on it."""
        return self in (RoundEnding.CROWNED, RoundEnding.MOVED, RoundEnding.REELECTED)


#: The endings a selector decides: round 0's adoption is the bench's, never an election's.
Decided = Literal[RoundEnding.CROWNED, RoundEnding.MOVED, RoundEnding.HELD]


#: What sets one arm behind another where a selector chooses.
ChoiceRule = Literal["crown", "stands", "worth", "lift", "ranking", "price", "time", "cells", "walk"]

CHOICE_RULE_WORDS: Worded[ChoiceRule, str] = Worded(
    {
        "crown": "passed the crown's test",
        "stands": "neither got fewer right nor was too dear",
        "worth": "is worth more after what it takes",
        "lift": "has the larger lift",
        "ranking": "ranked higher",
        "price": "is cheaper",
        "time": "is faster",
        "cells": "was read on more cells",
        "walk": "was walked first",
    }
)
assert CHOICE_RULE_WORDS.keys() == set(get_args(ChoiceRule))


class Wish(FrozenModel):
    """The one thing that counts after right answers."""

    counts: Literal["price", "time"] = Field(description="What counts after right answers: the price, or the time.")
    more_right: Annotated[float, Field(gt=0, le=100)] | None = Field(
        None, description="Twice of it only for this many more right in 100; null: it speaks between equals alone."
    )

    @property
    def said(self) -> str:
        if self.more_right is None:
            return "then the cheaper" if self.counts == "price" else "then the faster"
        return f"twice the {self.counts} only for {self.more_right:g} more right in 100"


class Taken(FrozenModel):
    """What an arm took, in USD or seconds, and what the prompt in hand did, on the rows both answered."""

    arm: float
    in_hand: float

    @property
    def doublings(self) -> float:
        """log2 of the arm's factor over the prompt in hand; a 0 on one side alone is without bound."""
        if self.arm == self.in_hand:
            return 0.0
        if not self.arm or not self.in_hand:
            return math.copysign(math.inf, self.arm - self.in_hand)
        return math.log2(self.arm / self.in_hand)

    def said(self, counts: str) -> str:
        return f"{self.arm / self.in_hand:.2g} times the {counts}" if self.in_hand else f"a {counts} where it had none"


class Chosen(NamedTuple):
    """The arm a round's election reads off, whether it is crowned, and whether the line may step onto it."""

    leading: ArmKey | None
    crowned: bool
    stands: bool
    # The rule that set each other arm behind `leading`.
    behind: dict[ArmKey, ChoiceRule]
    # Each arm no worse than the prompt in hand that the wish refused, in words.
    refused: dict[ArmKey, str]


def chosen(
    leads: Mapping[ArmKey, float],
    wish: Wish | None,
    taken: Mapping[ArmKey, Taken],
    *,
    ranks: Literal["lift", "ranking"],
    passes: Mapping[ArmKey, bool] | None = None,
    cells: Mapping[ArmKey, float] | None = None,
) -> Chosen:
    """THE rule which prompt wins, over each arm's lead in right answers on the prompt in hand (*leads*, in walk
    order). An arm is worth its lead less what *wish* charges each doubling of what it takes; the most worth leads,
    then the cheaper (or faster), then the wider read. It is crowned where lead and worth are above 0 (and *passes*
    holds), and the line may step onto it where neither is below. A wish without a number charges nothing."""
    per_doubling = 0.0 if wish is None or wish.more_right is None else wish.more_right / 100
    # What no backend reported loses each tie and, under a number, is worth nothing.
    more = {key: taken[key].doublings if key in taken else math.inf for key in leads}
    worth = {key: lead - per_doubling * more[key] if per_doubling else lead for key, lead in leads.items()}
    crown = {key: lead > 0 and worth[key] > 0 and (passes is None or passes[key]) for key, lead in leads.items()}
    stands = {key: lead >= 0 and worth[key] >= 0 for key, lead in leads.items()}
    by: dict[ChoiceRule, Mapping[ArmKey, float]] = {}
    if per_doubling or passes is not None:
        by["crown"] = crown
    if per_doubling:
        by["stands"] = stands
    by["worth" if per_doubling else ranks] = worth
    if wish is not None:
        by[wish.counts] = {key: -at for key, at in more.items()}
    if cells is not None:
        by["cells"] = cells
    leading, behind = foremost(leads, by)
    refused = {
        key: ("more right, but " if lead > 0 else "no more right, and ")
        + (f"too dear: {taken[key].said(wish.counts)}" if key in taken else f"its {wish.counts} is not known")
        for key, lead in leads.items()
        if wish is not None and per_doubling and lead >= 0 and (worth[key] < 0 or worth[key] == 0 < lead)
    }
    if leading is None:
        return Chosen(None, False, False, behind, refused)
    return Chosen(leading, crown[leading], stands[leading], behind, refused)


def foremost(
    field: Collection[ArmKey], by: Mapping[ChoiceRule, Mapping[ArmKey, float]]
) -> tuple[ArmKey | None, dict[ArmKey, ChoiceRule]]:
    """THE choice of one arm of *field*, in walk order: the highest on *by*'s first rule, each next one holding a tie,
    the first walked where all tie; beside it, the rule that set each other behind it."""
    first = max(field, key=lambda key: tuple(at[key] for at in by.values()), default=None)
    if first is None:
        return None, {}
    behind: dict[ArmKey, ChoiceRule] = {
        key: next((rule for rule, at in by.items() if at[key] != at[first]), "walk") for key in field if key != first
    }
    return first, behind


class Reelection(FrozenModel):
    """A layer restating a round as electing another arm than its selector's, and why."""

    by: Principal
    reason: str
    # The ending its selector filed, which the restatement displaces.
    displaced: RoundEnding


# Marked: `Election.stall` is the ONE pacing rule L1 patience and `rounds_without_advance` read; the
# words (`ROUND_ADVANCE_INFO`) reach a closure only where a prompt prints one.
class RoundAdvance(StrEnum):
    """Whether a closed round ADVANCED the best-so-far line."""

    ORIGIN = "origin"
    ADVANCED = "advanced"
    ADVANCED_UNPAIRED = "advanced_unpaired"
    NOT_SEPARATED = "not_separated"
    MOVED_UNCROWNED = "moved_uncrowned"
    REELECTED = "reelected"
    HELD = "held"
    TOO_DEAR = "too_dear"
    UNREAD = "unread"

    @property
    def stall(self) -> StallEffect:
        match self:
            case RoundAdvance.ORIGIN:
                return StallEffect.STARTS
            case RoundAdvance.ADVANCED | RoundAdvance.ADVANCED_UNPAIRED:
                return StallEffect.RESETS
            # A round held as too dear counts as any held round does, so the layers' patience paces alike.
            case (
                RoundAdvance.NOT_SEPARATED
                | RoundAdvance.MOVED_UNCROWNED
                | RoundAdvance.REELECTED
                | RoundAdvance.HELD
                | RoundAdvance.TOO_DEAR
            ):
                return StallEffect.COUNTS
            case RoundAdvance.UNREAD:
                return StallEffect.SKIPS
            case _:
                assert_never(self)


ROUND_ADVANCE_INFO: Worded[RoundAdvance, Wording] = Worded(
    {
        RoundAdvance.ORIGIN: Wording("origin", "Round 0 measured the origin every later pick is read against."),
        RoundAdvance.ADVANCED: Wording(
            "advanced",
            "The pick's lift over the adopted clears zero on its round's draw, rows no line member had read.",
        ),
        RoundAdvance.ADVANCED_UNPAIRED: Wording(
            "advanced, unpaired",
            "An arm was promoted, and its round's draw held nothing to pair it with the adopted on.",
        ),
        RoundAdvance.NOT_SEPARATED: Wording(
            "not separated", "An arm was promoted, and on its round's draw it has not separated from the adopted."
        ),
        RoundAdvance.MOVED_UNCROWNED: Wording(
            "moved, uncrowned",
            "No arm was promoted; the line moved on to the round's leader, which the next round "
            "mutates from, while the pick stays the last one promoted.",
        ),
        RoundAdvance.REELECTED: Wording(
            "re-elected", "A layer moved the line after the round, on rows it had already read: nothing advanced."
        ),
        RoundAdvance.HELD: Wording("held", "No arm was promoted, and the line stands on its parent."),
        RoundAdvance.TOO_DEAR: Wording(
            "too dear",
            "An arm got no fewer right, and what it takes, or that this is not known, ruled it out under the run's "
            "wish: the line stands on its parent.",
        ),
        RoundAdvance.UNREAD: Wording(
            "unread",
            "An arm was promoted, and its reading over the adopted on its round's draw was not taken: the "
            "round neither advances the line nor counts as a stall.",
        ),
    }
)
assert ROUND_ADVANCE_INFO.keys() == set(RoundAdvance)


def round_advance(
    ending: RoundEnding, crown: PairedReading, crowned_at: float | None, *, refused: bool
) -> RoundAdvance:
    """Only *crown* (the crowned arm over the adopted, on the round's draw: `Election.crown`) advances the line; a held
    round whose wish *refused* an arm says so.
    A crown read at a confidence (*crowned_at*) is the advance, never read on a second bound; a point crown and a
    selector whose crown reads at none are separated where the interval clears."""
    if ending is RoundEnding.ADOPTED:
        return RoundAdvance.ORIGIN
    if ending is RoundEnding.REELECTED:
        return RoundAdvance.REELECTED
    if ending is not RoundEnding.CROWNED:
        if ending.moves_line:
            return RoundAdvance.MOVED_UNCROWNED
        return RoundAdvance.TOO_DEAR if refused else RoundAdvance.HELD
    if crowned_at is not None:
        return RoundAdvance.ADVANCED
    match crown.state.kind:
        case ReadingStateKind.UNPAIRED:
            return RoundAdvance.ADVANCED_UNPAIRED
        case ReadingStateKind.WAITING | ReadingStateKind.ABSENT | ReadingStateKind.REFUSED:
            return RoundAdvance.UNREAD
        case ReadingStateKind.READ:
            assert crown.state is ReadingState.READ
            # ONE interval read, where no confidence crowned: never a point compare beside it.
            separated = crown.headline.side == "above"
            return RoundAdvance.ADVANCED if separated else RoundAdvance.NOT_SEPARATED
