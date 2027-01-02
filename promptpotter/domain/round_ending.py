import math
from collections.abc import Collection, Mapping
from enum import StrEnum
from statistics import median
from typing import Annotated, Literal, NamedTuple, assert_never, get_args

from pydantic import Field

from promptpotter.domain.bank import sample_tag
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.fitness_fold import cell_channels_of
from promptpotter.domain.paired_reading import PairedReading, ReadingState, ReadingStateKind
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.units import MeasurandUnit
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
ChoiceRule = Literal["crown", "worth", "lift", "ranking", "price", "time", "cells", "walk"]

CHOICE_RULE_WORDS: Worded[ChoiceRule, str] = Worded(
    {
        "crown": "passed the crown's test",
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


#: What counts beside right answers, and what a goal says of it where it only breaks ties.
GoalThen = Literal["price", "time"]
GOAL_THEN_WORDS: Worded[GoalThen, str] = Worded({"price": "then the cheaper", "time": "then the faster"})


class RunGoal(FrozenModel):
    """What a run is for: the pick, the stop and the export read it here."""

    right: float = Field(
        gt=0,
        le=1,
        description="The share right it aims for. The run stops `target_hit` once its winner, measured again after it "
        "won, reaches this at its lower bound, which never reaches 1: there the budget ends it. A comparison's root "
        "aims for 1, since only its record's rule stops it.",
    )
    within_s: Annotated[float, Field(gt=0, le=3600, multiple_of=0.1)] | None = Field(
        None, description="The seconds an answer keeps its full score, 3/4 of it at twice; null: any."
    )
    within_usd: Annotated[float, Field(gt=0, le=10)] | None = Field(
        None, description="The dollars an answer keeps its full score, 3/4 of it at twice; null: any."
    )
    then: GoalThen = Field(description="What counts beside right answers.")
    more_right: Annotated[float, Field(gt=0, le=100)] | None = Field(
        None,
        description="Twice of it needs this many more right in 100, half may cost this many; null: it breaks ties.",
    )

    @property
    def limits(self) -> dict[Literal["latency", "cost"], float]:
        """What an answer may take, by the channel that reports it."""
        stated: dict[Literal["latency", "cost"], float | None] = {"latency": self.within_s, "cost": self.within_usd}
        return {channel: limit for channel, limit in stated.items() if limit is not None}

    def lead(self, fitness: str) -> str:
        """The text a lead in right answers reads off the *fitness* part: right, and within each limit there is, neither
        taking more than half, so no slow or dear right answer falls to a wrong one."""
        kept = (f" * keep({channel}, 0.5, {limit:g})" for channel, limit in self.limits.items())
        return fitness + "".join(kept)

    def taken(self, arm: CellSheet, in_hand: CellSheet) -> Taken | None:
        """What *arm* took of what the goal names next beside the prompt in hand, the middle one of the rows both
        answered: a new text's first answers are billed before a host holds it, which a mean would charge it for.
        ``None`` where no such row reports it. A time under the answer time counts as that."""
        channel, floor = ("cost", 0.0) if self.then == "price" else ("latency", self.within_s or 0.0)
        own, other = (
            {
                key: max(amount, floor)
                for key, cell in sheet.by_key().items()
                if sheet.scored(cell) and (amount := cell_channels_of(cell.facts, cell.grade).get(channel)) is not None
            }
            for sheet in (arm, in_hand)
        )
        both = own.keys() & other.keys()
        return Taken(arm=median(own[k] for k in both), in_hand=median(other[k] for k in both)) if both else None

    def charge(self, taken: Taken) -> float:
        """What *taken* costs an arm of its lead: `more_right` in 100 a doubling, handed back a halving, so many small
        steps cost what one large one does. Taking nothing has no ratio: it pays for no wrong answer."""
        return self.more_right / 100 * taken.doublings if self.more_right is not None and taken.arm else 0.0

    def _part(self, axis: GoalAxis) -> str | None:
        info, value = GOAL_AXIS_INFO[axis], getattr(self, axis)
        return None if value is None else info.said.format(n=f"{value / info.scale:g}", then=self.then)

    @property
    def next_said(self) -> str:
        return self._part("more_right") or GOAL_THEN_WORDS[self.then]

    @property
    def said(self) -> str:
        """Each number it sets in its axis's words; one still being typed is said so too (`GoalStep.tsx::goalSaid`)."""
        limits = (self._part(axis) for axis in GOAL_AXIS_INFO if axis != "more_right")
        return ", ".join([*filter(None, limits), self.next_said])

    def met(self, rows: CellSheet, position_of: Mapping[str, int]) -> str:
        """Which of *rows* kept each limit, each as it was measured; one that carries no figure is not counted."""
        channels = {position_of[k]: cell_channels_of(cell.facts, cell.grade) for k, cell in rows.by_key().items()}
        said = list[str]()
        for channel, limit in self.limits.items():
            kept, over = ("in time", "late") if channel == "latency" else ("in price", "dearer")
            took = {at: read[channel] for at, read in sorted(channels.items()) if channel in read}
            past = [
                f"{sample_tag(at)} ({f'{x:.1f} s' if channel == 'latency' else f'${x:.2g}'})"
                for at, x in took.items()
                if x > limit
            ]
            named = f", {over}: {', '.join(past)}" if past else ""
            said.append(f"{len(took) - len(past)} of {len(took)} rows {kept}{named}")
        return f"goal {self.said}: {'; '.join(said)}"


class GoalAxisInfo(NamedTuple):
    title: str
    # What an operator types it in; the wire carries `scale` times it.
    unit: str
    scale: float
    # What an emptied box means.
    blank: str
    # Its part of the goal's one sentence: `{n}` as typed, `{then}` what counts beside right answers.
    said: str
    meant: str
    exclusive_minimum: float
    maximum: float


type GoalAxis = Literal["right", "within_s", "within_usd", "more_right"]


def _goal_axis(axis: GoalAxis, title: str, unit: str, scale: float, blank: str, said: str, meant: str) -> GoalAxisInfo:
    """Its bounds are the axis's `RunGoal` field's, read off its schema."""
    held = RunGoal.model_json_schema()["properties"][axis]
    number = held["anyOf"][0] if "anyOf" in held else held
    return GoalAxisInfo(title, unit, scale, blank, said, meant, number["exclusiveMinimum"], number["maximum"])


#: Each number of a run's goal, on every surface that sets one or says it, in the order it says them.
GOAL_AXIS_INFO: Worded[GoalAxis, GoalAxisInfo] = Worded(
    {
        "right": _goal_axis(
            "right",
            "Right answers",
            "%",
            0.01,
            "100",
            "{n} % right",
            "The run stops once the winning prompt, asked again on fresh rows, surely gets this share right. At 100 it "
            "uses its whole budget.",
        ),
        "within_s": _goal_axis(
            "within_s",
            "Time limit",
            "seconds an answer",
            1,
            "none",
            "within {n} s",
            "Within it an answer keeps its full score, at twice it three quarters. A reused answer keeps the time it was "
            "measured with.",
        ),
        "within_usd": _goal_axis(
            "within_usd",
            "Price limit",
            "USD per 1,000 answers",
            0.001,
            "none",
            "at most ${n} per 1,000 answers",
            "Within it an answer keeps its full score, at twice it three quarters. An answer whose price nobody reported "
            "is not scored.",
        ),
        "more_right": _goal_axis(
            "more_right",
            "Extra right answers that are worth twice the price or time",
            "in 100",
            1,
            "any",
            "twice the {then} for {n} more right in 100, half for {n} fewer",
            "A prompt that takes twice as much wins only with more than this many more right in 100, and one that takes "
            "half may get up to this many fewer. Blank, more right always wins, whatever it takes.",
        ),
    }
)
assert GOAL_AXIS_INFO.keys() == RunGoal.model_fields.keys() - {"then"}


def level_label(unit: MeasurandUnit) -> str:
    """What the level an answer is graded by is called on every surface: a rate is the goal's own share right."""
    return GOAL_AXIS_INFO["right"].title if unit == "rate" else "Fitness"


class Chosen(NamedTuple):
    """The arm a round's election reads off, whether it is crowned, and whether the line may step onto it."""

    leading: ArmKey | None
    crowned: bool
    stands: bool
    # The rule that set each other arm behind `leading`.
    behind: dict[ArmKey, ChoiceRule]
    # Each arm with no fewer right than the prompt in hand that the goal refused, in words.
    refused: dict[ArmKey, str]
    # Each with fewer right that what it takes makes up for, in words.
    traded: dict[ArmKey, str]


def chosen(
    leads: Mapping[ArmKey, float],
    goal: RunGoal,
    taken: Mapping[ArmKey, Taken],
    *,
    ranks: Literal["lift", "ranking"],
    passes: Mapping[ArmKey, bool] | None = None,
    cells: Mapping[ArmKey, float] | None = None,
) -> Chosen:
    """THE rule which prompt wins, over each arm's lead in right answers on the prompt in hand (*leads*, in walk
    order). As right is a lead of exactly 0: the same share right on the rows both answered. An arm is worth its lead
    less the goal's `charge`; the most worth leads, then the cheaper (or faster), then the wider read. It is crowned
    where it is worth more than the prompt in hand, or as much and cheaper (and *passes* holds), and the line may step
    onto it where it is worth no less, nor as much and dearer. What no backend reported decides nothing."""
    held = {key: taken[key] for key in leads if key in taken}
    more = {key: held[key].doublings if key in held else 0.0 for key in leads}
    worth = {key: lead - goal.charge(held[key]) if key in held else lead for key, lead in leads.items()}
    over = {key: (worth[key], -more[key]) for key in leads}
    crown = {key: at > (0, 0) and (passes is None or passes[key]) for key, at in over.items()}
    stands = {key: at >= (0, 0) for key, at in over.items()}
    by: dict[ChoiceRule, Mapping[ArmKey, float]] = {} if passes is None else {"crown": crown}
    by[ranks if goal.more_right is None else "worth"] = worth
    by[goal.then] = {key: -at for key, at in more.items()}
    if cells is not None:
        by["cells"] = cells
    leading, behind = foremost(leads, by)
    said = {key: took.said(goal.then) for key, took in held.items()}
    refused = {
        key: f"{'more right, but' if leads[key] > 0 else 'no more right, and'} too dear: {at}"
        for key, at in said.items()
        if leads[key] >= 0 and not stands[key]
    }
    traded = {k: f"fewer right, but worth it: {at}" for k, at in said.items() if leads[k] < 0 and stands[k]}
    if leading is None:
        return Chosen(None, False, False, behind, refused, traded)
    return Chosen(leading, crown[leading], stands[leading], behind, refused, traded)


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
        RoundAdvance.ORIGIN: Wording("origin", "Round 0 measured the start every later pick is read against."),
        RoundAdvance.ADVANCED: Wording(
            "advanced",
            "The pick's lift over the adopted clears zero on its round's draw, rows no line member had read.",
        ),
        RoundAdvance.ADVANCED_UNPAIRED: Wording(
            "advanced, unpaired",
            "An arm was promoted, and its round's draw held nothing to pair it with the adopted on.",
        ),
        RoundAdvance.NOT_SEPARATED: Wording(
            "not separated",
            "An arm was promoted, and its lift over the adopted on its round's draw does not clear zero.",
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
            "An arm got no fewer right, and what it takes ruled it out under the run's goal: the line stands on its "
            "parent.",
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
    round whose goal *refused* an arm says so.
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
