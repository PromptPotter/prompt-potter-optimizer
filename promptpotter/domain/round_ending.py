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
            "origin", "Round 0 measured the origin every later pick is read against."
        ),
        RoundAdvance.ADVANCED: RoundAdvanceInfo(
            "advanced",
            "The pick's lift over the adopted clears zero on its round's draw, rows no line member had read.",
        ),
        RoundAdvance.ADVANCED_UNPAIRED: RoundAdvanceInfo(
            "advanced, unpaired",
            "An arm was promoted, and its round's draw held nothing to pair it with the adopted on.",
        ),
        RoundAdvance.NOT_SEPARATED: RoundAdvanceInfo(
            "not separated", "An arm was promoted, and on its round's draw it has not separated from the adopted."
        ),
        RoundAdvance.MOVED_UNCROWNED: RoundAdvanceInfo(
            "moved, uncrowned",
            "No arm was promoted; the line moved on to the round's leader, which the next round "
            "mutates from, while the pick stays the last one promoted.",
        ),
        RoundAdvance.REELECTED: RoundAdvanceInfo(
            "re-elected", "A layer moved the line after the round, on rows it had already read: nothing advanced."
        ),
        RoundAdvance.HELD: RoundAdvanceInfo("held", "No arm was promoted, and the line stands on its parent."),
        RoundAdvance.UNREAD: RoundAdvanceInfo(
            "unread",
            "An arm was promoted, and its reading over the adopted on its round's draw was not taken: the "
            "round neither advances the line nor counts as a stall.",
        ),
    }
)
assert ROUND_ADVANCE_INFO.keys() == set(RoundAdvance)

#: The same outcomes for somebody who reads no paired test.
ROUND_ADVANCE_PLAIN_WORDS: Worded[RoundAdvance, str] = Worded(
    {
        RoundAdvance.ORIGIN: "where it started",
        RoundAdvance.ADVANCED: "found a better one",
        RoundAdvance.ADVANCED_UNPAIRED: "took a new one, unproven",
        RoundAdvance.NOT_SEPARATED: "took one that looks better, maybe luck",
        RoundAdvance.MOVED_UNCROWNED: "nothing better, went on from the closest",
        RoundAdvance.REELECTED: "went back to an earlier one",
        RoundAdvance.HELD: "nothing better",
        RoundAdvance.UNREAD: "took one, not checked",
    }
)
assert ROUND_ADVANCE_PLAIN_WORDS.keys() == set(RoundAdvance)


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
