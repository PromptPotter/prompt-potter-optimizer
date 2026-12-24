from enum import StrEnum
from typing import Literal, NamedTuple, assert_never

from promptpotter.domain.paired_reading import PairedReading, ReadingState, ReadingStateKind
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.identity import Principal
from promptpotter.shared.worded import Worded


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


#: What a crown its draw does not separate from the adopted does to the stall (`OptimizationConfig.not_separated_stall`).
NotSeparatedStall = Literal["resets", "counts", "skips"]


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

    def stall(self, not_separated: NotSeparatedStall | None) -> StallEffect:
        """*not_separated* is read by ``NOT_SEPARATED`` alone, which only a read lead closes."""
        match self:
            case RoundAdvance.ORIGIN:
                return StallEffect.STARTS
            case RoundAdvance.ADVANCED | RoundAdvance.ADVANCED_UNPAIRED:
                return StallEffect.RESETS
            case RoundAdvance.NOT_SEPARATED:
                assert not_separated is not None, "a read lead closes on the switch's effect"
                return StallEffect(not_separated)
            case RoundAdvance.MOVED_UNCROWNED | RoundAdvance.REELECTED | RoundAdvance.HELD:
                return StallEffect.COUNTS
            case RoundAdvance.UNREAD:
                return StallEffect.SKIPS
            case _:
                assert_never(self)


class RoundAdvanceInfo(NamedTuple):
    label: str
    sentence: str


ROUND_ADVANCE_INFO: Worded[RoundAdvance, RoundAdvanceInfo] = Worded(
    {
        RoundAdvance.ORIGIN: RoundAdvanceInfo(
            "origin", "Your own prompt was tried first: every later pick is compared with it."
        ),
        RoundAdvance.ADVANCED: RoundAdvanceInfo(
            "advanced",
            "The winner beats the best one before it by more than luck explains, on examples new to both.",
        ),
        RoundAdvance.ADVANCED_UNPAIRED: RoundAdvanceInfo(
            "advanced, unpaired",
            "A new best one was picked, but this round asked nothing that both it and the one before had answered.",
        ),
        RoundAdvance.NOT_SEPARATED: RoundAdvanceInfo(
            "not separated",
            "A new best one was picked, but its lead over the one before is small enough to be luck.",
        ),
        RoundAdvance.MOVED_UNCROWNED: RoundAdvanceInfo(
            "moved, uncrowned",
            "No new best one. The next round builds on this round's leader; the pick stays the last winner.",
        ),
        RoundAdvance.REELECTED: RoundAdvanceInfo(
            "re-elected", "The optimizer moved its pick after the round, on examples already read: nothing new won."
        ),
        RoundAdvance.HELD: RoundAdvanceInfo("held", "Nothing beat the best one so far, so it stands."),
        RoundAdvance.UNREAD: RoundAdvanceInfo(
            "unread",
            "A new best one was picked, but it was not compared with the one before: the round counts neither "
            "as a step forward nor as a stall.",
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
