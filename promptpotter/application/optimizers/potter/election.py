from collections.abc import Mapping, Sequence
from typing import NamedTuple, cast

from promptpotter.application.optimizer_contract import Lineage, MeasuredRound, NodeContext, Replay, Selection
from promptpotter.application.optimizers.potter.knobs import ElectionKnobs
from promptpotter.application.scoring.paired import MemberRows, RoundPairs
from promptpotter.domain.arms import arm_name, walked_short
from promptpotter.domain.crowning_bar import BarSubject, CrowningBar, NextParent
from promptpotter.domain.paired_reading import ArmKey, PairedReading, ReadingState, ReadPair
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Decided, RoundEnding
from promptpotter.domain.strict_model import FrozenModel


def ranked_first(bar: CrowningBar, subjects: Mapping[ArmKey, BarSubject], cells: Mapping[ArmKey, int]) -> ArmKey | None:
    """The subject *bar* ranks first (`CrowningBar.rank`), more cells read holding a tie, then the
    first walked: the crown among the arms that clear, the lead among all."""
    return max(subjects, key=lambda k: (bar.rank(subjects[k]), cells[k]), default=None)


def crowned(bar: CrowningBar, subjects: Mapping[ArmKey, BarSubject], cells: Mapping[ArmKey, int]) -> ArmKey | None:
    """The arm *bar* ranks first among those it clears, read over every readable arm at once."""
    clears = bar.clears(subjects)
    return ranked_first(bar, {k: s for k, s in subjects.items() if clears[k]}, cells)


class RoundDecision(NamedTuple):
    """The arm a round's election reads off and how the round ends on it."""

    leading: ArmKey | None
    ending: Decided


class PooledParent(FrozenModel):
    """The line's uncrowned parent as a round re-read it, and what it carried in: the cells it won and lost over
    this adopted on the draws of the rounds it stood before, filed so the round's replay pools what its call did."""

    arm: ArmKey
    wins: int
    losses: int

    @classmethod
    def carried(cls, arm: ArmKey, adopted: ArmKey, rounds: Sequence[Round]) -> PooledParent:
        earlier = [
            pair.headline.flips
            for rr in rounds
            if isinstance(pair := rr.election.vs_reference.get(arm), ReadPair)
            and pair.a.address.individual_id == adopted
        ]
        return cls(arm=arm, wins=sum(f.gained for f in earlier), losses=sum(f.lost for f in earlier))


class RoundWinner(Replayed, kind="round_winner"):
    # Of `MeasuredRound.electable`, each read against the adopted pick on the round's draw.
    arms: list[ArmKey]
    # One more subject of the bar where the round re-read it (`ElectionKnobs.pool_parent`): never its leader.
    parent: PooledParent | None
    coverage_floor: int
    bar: CrowningBar
    next_parent: NextParent
    # Names which of the round's banked arms the adopted pick's re-read was; its rows are the close's.
    adopted: ArmKey
    pairs: RoundPairs

    def pairings(self, rr: Round) -> dict[ArmKey, PairedReading]:
        """Each arm (`b`) over the adopted (`a`) as the round filed it (`RoundPairs.over_reference`)."""

        def member(key: ArmKey) -> MemberRows:
            # An arm the round never banked pairs on no row: its pairing reads unread.
            if (arm := rr.arms.get(key)) is None:
                return self.pairs.member(key, rr.rows(key), name=None, role=None, cut=False)
            name = arm_name(key, arm, rr.round)
            return self.pairs.member(key, rr.rows(key), name=name, role=arm.role, cut=walked_short(arm))

        against = member(self.adopted)
        read = self.arms if self.parent is None else [*self.arms, self.parent.arm]
        return {key: self.pairs.over_reference(against, member(key)) for key in read}

    def subjects(self, pairings: Mapping[ArmKey, PairedReading]) -> dict[ArmKey, BarSubject]:
        """Every arm its pairing read on two cells or more and the coverage floor reads, on its scored cells."""
        subjects: dict[ArmKey, BarSubject] = {}
        for key, pair in pairings.items():
            if pair.state is not ReadingState.READ:
                continue
            carried = (
                (self.parent.wins, self.parent.losses) if self.parent is not None and key == self.parent.arm else (0, 0)
            )
            subject = BarSubject.of(pair.headline, carried)
            if subject.cells >= self.coverage_floor:
                subjects[key] = subject
        return subjects

    def decide(self, subjects: Mapping[ArmKey, BarSubject]) -> RoundDecision:
        """The crown ends the round on itself; a round crowning none moves on to its leader where
        ``next_parent`` lets the line move to it uncrowned, else holds: the line stays on its parent."""
        cells = {key: s.cells for key, s in subjects.items()}
        crown = crowned(self.bar, subjects, cells)
        if crown is not None:
            return RoundDecision(crown, RoundEnding.CROWNED)
        # The line already stands on its parent: only an arm is a leader it can move to.
        arms = {key: s for key, s in subjects.items() if self.parent is None or key != self.parent.arm}
        leader = ranked_first(self.bar, arms, cells)
        match self.next_parent:
            case "crowned":
                moves = False
            case "not_lost":
                moves = leader is not None and not self.bar.lost(subjects[leader])
            case "leading":
                moves = leader is not None
        return RoundDecision(leader, RoundEnding.MOVED if moves else RoundEnding.HELD)

    def replay(self, ctx: ReplayContext) -> list[str | None]:
        """The adopted is the reference the round BANKED: its pairings are the round's own."""
        decided = self.decide(self.subjects(self.pairings(ctx.round_data)))
        return [decided.ending, decided.leading]

    def stands_on(self, outcome: object) -> str | None:
        """``[ending, leading]``'s arm, ``None`` where the parent stands."""
        ending, leading = cast("tuple[str, str | None]", outcome)
        return leading if RoundEnding(ending).moves_line else None


def elect_on_pairings(ctx: NodeContext, measured: MeasuredRound) -> Selection:
    knobs = ctx.knobs(ElectionKnobs)
    electable, parent, adopted = measured.electable, measured.parent, measured.adopted.key
    inputs = RoundWinner(
        arms=electable,
        parent=None if parent is None else PooledParent.carried(parent.key, adopted, ctx.read(Lineage).rounds),
        coverage_floor=measured.coverage_floor,
        bar=CrowningBar(statistic=knobs.crown, admission=knobs.admission),
        next_parent=knobs.next_parent,
        adopted=adopted,
        pairs=measured.pairs,
    )
    pairings = {key: measured.vs_reference[key] for key in (electable if parent is None else [*electable, parent.key])}
    subjects = inputs.subjects(pairings)
    decided = inputs.decide(subjects)
    ctx.read(Replay).decide(inputs, [decided.ending, decided.leading])
    leading = decided.leading
    # Evidence is bought in the round's race alone: a leader short of the bar there is never
    # crowned, whatever `next_parent` moves the line to.
    return Selection(
        leading=leading,
        ending=decided.ending,
        # The arms alone: a pooled parent is a reference the bar read, never an arm the round proposed.
        electable=[key for key in subjects if key in measured.arms],
        ranked=[
            measured.filed[leading].individual
            if leading is not None and decided.ending.moves_line
            else ctx.read(Lineage).parent
        ],
        # A crown is decided on a read pair: a leader its pairing never read was decided on none.
        deciding_pair=pair if leading is not None and isinstance(pair := pairings[leading], ReadPair) else None,
        crowned_on=knobs.crown,
    )
