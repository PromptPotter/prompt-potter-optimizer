from collections.abc import Collection, Mapping
from enum import StrEnum
from typing import Literal, assert_never, get_args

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
ChoiceRule = Literal["crown", "lift", "cells", "ranking", "walk"]

CHOICE_RULE_WORDS: Worded[ChoiceRule, str] = Worded(
    {
        "crown": "passed the crown's test",
        "lift": "has the larger lift",
        "cells": "was read on more cells",
        "ranking": "ranked higher",
        "walk": "was walked first",
    }
)
assert CHOICE_RULE_WORDS.keys() == set(get_args(ChoiceRule))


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


# Marked: `Election.stall` is the ONE pacing rule L1 patience, `rounds_without_advance` and the
# life bank read; the words (`ROUND_ADVANCE_INFO`) reach a closure only where a prompt prints one.
class RoundAdvance(StrEnum):
    """Whether a closed round ADVANCED the best-so-far line."""

    ORIGIN = "origin"
    ADVANCED = "advanced"
    ADVANCED_UNPAIRED = "advanced_unpaired"
    NOT_SEPARATED = "not_separated"
    MOVED_UNCROWNED = "moved_uncrowned"
    REELECTED = "reelected"
    HELD = "held"
    UNREAD = "unread"

    @property
    def stall(self) -> StallEffect:
        match self:
            case RoundAdvance.ORIGIN:
                return StallEffect.STARTS
            case RoundAdvance.ADVANCED | RoundAdvance.ADVANCED_UNPAIRED:
                return StallEffect.RESETS
            case RoundAdvance.NOT_SEPARATED | RoundAdvance.MOVED_UNCROWNED | RoundAdvance.REELECTED | RoundAdvance.HELD:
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
        RoundAdvance.UNREAD: Wording(
            "unread",
            "An arm was promoted, and its reading over the adopted on its round's draw was not taken: the "
            "round neither advances the line nor counts as a stall.",
        ),
    }
)
assert ROUND_ADVANCE_INFO.keys() == set(RoundAdvance)


def round_advance(ending: RoundEnding, crown: PairedReading, crowned_at: float | None) -> RoundAdvance:
    """Only *crown* (the crowned arm over the adopted, on the round's draw: `Election.crown`) advances the line.
    A crown read at a confidence (*crowned_at*) is the advance, never read on a second bound; a point crown and a
    selector whose crown reads at none are separated where the interval clears."""
    if ending is RoundEnding.ADOPTED:
        return RoundAdvance.ORIGIN
    if ending is RoundEnding.REELECTED:
        return RoundAdvance.REELECTED
    if ending is not RoundEnding.CROWNED:
        return RoundAdvance.MOVED_UNCROWNED if ending.moves_line else RoundAdvance.HELD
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
