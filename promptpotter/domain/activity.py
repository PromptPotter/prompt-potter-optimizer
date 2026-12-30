from collections.abc import Callable, Collection, Sequence
from typing import NamedTuple, Self

from pydantic import Field

from promptpotter.domain.change import Draft
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import Act
from promptpotter.domain.narration import Narrated, Narration
from promptpotter.domain.said import Said
from promptpotter.domain.strict_model import FrozenModel


class ActivityState(FrozenModel):
    """A run's current state: what it is doing, and what was said that still holds."""

    status: Said | None = Field(description="The one line saying what the run is doing; each new one replaces it.")
    notices: list[Said] = Field(
        description="Warnings and controls of the round the run is in, and any error of this launch."
    )
    decision: ActivityDecision | None = Field(
        description="What the run is holding for the operator to decide; null while it holds for nothing."
    )

    def worded(self, said: Callable[[Said], Said]) -> Self:
        status = None if self.status is None else said(self.status)
        return self.model_copy(update={"status": status, "notices": list(map(said, self.notices))})


class ArmsHeld(NamedTuple):
    """A gate holding for a round's arms: the round and its drafts."""

    round_num: int | None
    drafts: Sequence[Draft]


class ActivityAt(NamedTuple):
    """The chat as of a ledger line: what a frame carries, never the feed's history."""

    at_offset: int
    status: Said | None
    notices: list[Said]
    held: ArmsHeld | None

    @classmethod
    def of(
        cls,
        at_offset: int,
        narration: Narration,
        status: Narrated | None,
        notices: list[Narrated],
        held: ArmsHeld | None,
    ) -> ActivityAt:
        """The narration's latest status row and every other row still alive (`CycleState.chat`),
        while its live round holds."""
        # A holding gate's row is its decision, so the chat says it once.
        if held is not None or (status is not None and not narration.lives(status)):
            status = None
        return cls(
            at_offset, None if status is None else status.said, [n.said for n in notices if narration.lives(n)], held
        )

    def read_by(self, kinds: Collection[CommandKind], address: str) -> ActivityState:
        """The chat of the cycle at *address* as a reader filing *kinds* (`command_kinds.py::filable`)
        reads it: a hold it may not answer offers it no act and asks it nothing."""
        held = self.held
        return ActivityState(
            status=self.status,
            notices=self.notices,
            decision=None if held is None else _arms_gate(*held, address, answers=CommandKind.SUBMIT_ARMS in kinds),
        )


class ActivityDecision(FrozenModel):
    """A choice the run is holding for: what to say about it, and the act that answers it."""

    title: str
    lead: str = Field(description="The paragraph under the title.")
    drafts: Sequence[Draft]
    acts: list[Act]


def _arms_gate(round_num: int | None, drafts: Sequence[Draft], address: str, *, answers: bool) -> ActivityDecision:
    """One act keeps every draft of the cycle at *address*; an arm of the operator's own is written text. A reader who
    may not answer reads the hold in the run's voice, with no act."""
    held = "The round" if round_num is None else f"Round {round_num}"
    if not answers:
        return ActivityDecision(
            title=f"{held} holds for its arms",
            lead=f"{held} measures nothing until it is answered with its arms.",
            drafts=drafts,
            acts=[],
        )
    drafted = (
        "Keep or change a draft below, add arms of your own, or both."
        if drafts
        else "No proposer ran: every arm this round measures is yours."
    )
    return ActivityDecision(
        title=f"{held} holds for your arms",
        lead=f"{held} measures nothing until you answer it with its arms. {drafted}",
        drafts=drafts,
        acts=[
            Act(
                kind=CommandKind.SUBMIT_ARMS,
                sends={"address": address, "keep": list(range(len(drafts)))},
                label="Measure the drafts",
                doing="…",
            )
        ]
        if drafts
        else [],
    )
