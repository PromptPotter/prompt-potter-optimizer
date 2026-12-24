"""What each closed round earned: the reusable prompt texts of its arms, and the lifts that make one worth offering."""

from typing import ClassVar, NamedTuple

from promptpotter.domain.cycle_line import CHAIN, Line, NamedSpan, RecordClasses
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.paired_reading import MemberAddress, ReadingState, ReadPair
from promptpotter.domain.records.lineage import CycleMintedRecord
from promptpotter.domain.records.rounds import RoundClosedRecord, RoundEnteredRecord
from promptpotter.domain.scoring import WalkedCell

# instruction/problem_description are task-specific; the reply form is its evaluator's (`matchers.py::reply_form`).
_REUSABLE_FIELDS: frozenset[str] = frozenset({"persona", "task_intent", "thinking_style"})
assert set(PROMPT_FIELDS) >= _REUSABLE_FIELDS


def _credible_lift(reading: ReadPair) -> float | None:
    """Fitness, never the composite: blocks pool across campaigns, each pricing cells its own way."""
    lift = reading.on_whole_set
    if lift is None or lift.estimate.ci_lo is None or lift.estimate.ci_lo <= 0:
        return None
    return lift.estimate.value


class _Earned(NamedTuple):
    """An arm's credible lift over the individual it was READ against: a round's arms may have several parents."""

    arm: MemberAddress
    reference_id: str
    lift: float


class RoundEarned(NamedTuple):
    """A closed round's credible lifts in slot order, the cells it walked (one a sample, none where no lift asks its
    answer space), and its individuals' reusable texts, which any round's lift may be read against."""

    lifts: tuple[_Earned, ...]
    walked: tuple[WalkedCell, ...]
    texts: dict[str, dict[Locus, str]]

    @classmethod
    def of(cls, closed: RoundClosedRecord) -> RoundEarned:
        lifts = tuple(
            _Earned(reading.b.address, reading.a.address.individual_id, lift)
            for key in closed.proposed
            if (reading := closed.vs_reference(key)) is not None
            and reading.state is ReadingState.READ
            and (lift := _credible_lift(reading)) is not None
        )
        walked = {cell[0]: cell for cells in closed.cells.values() for cell in cells} if lifts else {}
        texts = {
            arm.individual.id: {
                Locus(node, field): text
                for node, prompt in arm.individual.prompts.items()
                for field, text in prompt.fields.items()
                if field in _REUSABLE_FIELDS
            }
            for arm in closed.arms.values()
        }
        return cls(lifts, tuple(walked.values()), texts)


type RoundsEarned = dict[int, RoundEarned]


def _below(rounds: RoundsEarned, entered: int | None) -> RoundsEarned:
    return {n: held for n, held in rounds.items() if entered is None or n < entered}


class EarnedRounds:
    """What each round a ledger closed earned, by its last close standing: said once, in the ledger's checkpoint, so a
    start opens no old campaign's rounds."""

    records: ClassVar[RecordClasses] = (CycleMintedRecord, RoundEnteredRecord, RoundClosedRecord)

    def __init__(self) -> None:
        self._rounds: RoundsEarned = {}
        # The first round this ledger entered: its parent's rounds stand below it alone.
        self._entered: int | None = None

    def feed(self, record: CycleMintedRecord | RoundEnteredRecord | RoundClosedRecord) -> None:
        if isinstance(record, RoundClosedRecord):
            self._rounds[record.round] = RoundEarned.of(record)
            return
        # A fork's mint enters its cut.
        entered = record.cut_round if isinstance(record, CycleMintedRecord) else record.round
        if entered is not None:
            self._rounds = _below(self._rounds, entered)
            self._entered = entered if self._entered is None else min(self._entered, entered)

    def value(self) -> tuple[int | None, RoundsEarned]:
        return self._entered, dict(self._rounds)


def _stand(held: RoundsEarned, own: tuple[int | None, RoundsEarned], _: NamedSpan) -> RoundsEarned:
    entered, rounds = own
    return _below(held, entered) | rounds


# What each round standing on a cycle's chain earned.
EARNED: Line[tuple[int | None, RoundsEarned], RoundsEarned] = Line(EarnedRounds, dict, _stand, CHAIN)
