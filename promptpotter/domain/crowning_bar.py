"""The bar potter's election crowns on: a predicate whose statistic is a switch
(``paired_election.crown``). A baseline crowns by its own rule and is never read here."""

from collections.abc import Mapping
from typing import Literal, NamedTuple, get_args

from promptpotter.domain.paired_reading import MeasuredLift
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.statistics import discordance_e_value, holm_adjusted, sign_test_p

#: The point reading crowns on the green bar's value, its interval information; the others on a
#: confidence the round's evidence must reach. Every one reads the paired fitness verdicts alone.
CrowningStatistic = Literal["paired_point", "sign_test", "e_process"]

#: What a round no arm is crowned in ends on, so what the next round mutates from: the line's
#: parent (``crowned``, plus selection), its leader where the adopted did not beat it
#: (``not_lost``, a neutral move), or its leader whatever it read (``leading``, comma selection).
#: The declared pick is always a crown.
NextParent = Literal["crowned", "not_lost", "leading"]


#: How each reading crowns, as the election's prompt line states it.
CROWNING_RULE: dict[CrowningStatistic, str] = {
    "paired_point": "by the arm whose verdicts on the cells it shares with the adopted pick gain the "
    "most over the pick's, any net gain crowning",
    "sign_test": "by an arm winning more shared cells than it loses past an exact sign test on "
    "them, Holm-corrected across the round's arms",
    "e_process": "by an arm winning more shared cells than it loses past an anytime-valid e-process on them",
}
assert CROWNING_RULE.keys() == set(get_args(CrowningStatistic))

#: The readings whose crown is a confidence the evidence reached, so the crown IS the advance; the point
#: reading's interval is information the advance still reads (`round_ending.py::round_advance`).
CONFIDENCE_CROWNS: frozenset[CrowningStatistic] = frozenset({"sign_test", "e_process"})


class BarSubject(NamedTuple):
    """One side's evidence against its bar, over the other on the cells both scored: the green bar's
    point, the cells it won and lost, and how many it was read on."""

    lift: float
    wins: int
    losses: int
    cells: int

    @classmethod
    def of(cls, paired: MeasuredLift, carried: tuple[int, int] = (0, 0)) -> BarSubject:
        """An arm's fitness pairing over the adopted on the round's draw. *carried* is the cells a pooled parent
        won and lost over the same adopted on the earlier rounds it stood: fresh draws, so they add; valid read
        again under ``e_process`` alone."""
        assert paired.estimate.n is not None, "a paired lift counts its cells"
        won, lost = paired.flips.gained + carried[0], paired.flips.lost + carried[1]
        return cls(paired.estimate.value, won, lost, paired.estimate.n)

    def turned(self) -> BarSubject:
        """The other side's evidence over this one, on the same cells."""
        return BarSubject(-self.lift, self.losses, self.wins, self.cells)


class CrowningBar(FrozenModel):
    """*admission* is ``1 − α``, which the point reading never reads. A subject its paired cells
    contradict (no more wins than losses) clears under no reading."""

    statistic: CrowningStatistic
    admission: float

    def rank(self, subject: BarSubject) -> float:
        """What the round's arms are ordered on, its crown among those clearing and its lead among
        all, zero where the arm stands level with the adopted: the green bar's point."""
        return subject.lift

    def lost(self, subject: BarSubject) -> bool:
        """The adopted beat *subject* on what the bar ranks: it stands below level. Each round reads a fresh
        draw from one row population, so expected lifts telescope (`run_standing.py::lift_levels`) but
        single readings may not order: the line may step onto a child its own parent beats."""
        return self.rank(subject) < 0.0

    def clears[K](self, subjects: Mapping[K, BarSubject], among: int | None = None) -> dict[K, bool]:
        """Every subject of the round at once: the multiplicity is the round's arms, or the *among* a race
        reading one arm's two sides names (``e_process`` alone reads a family it is not handed)."""
        alpha, m = 1.0 - self.admission, len(subjects) if among is None else among
        assert among is None or self.statistic == "e_process", "Holm corrects across the subjects it is handed"
        match self.statistic:
            case "paired_point":
                read = {k: s.lift > 0.0 for k, s in subjects.items()}
            case "sign_test":
                adjusted = holm_adjusted([sign_test_p(s.wins, s.losses) for s in subjects.values()])
                read = {k: p <= alpha for k, p in zip(subjects, adjusted, strict=True)}
            case "e_process":
                read = {k: discordance_e_value(s.wins, s.losses) >= m / alpha for k, s in subjects.items()}
        return {k: read[k] and s.wins > s.losses for k, s in subjects.items()}
