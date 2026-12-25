from collections.abc import Callable, Mapping, Sequence
from typing import NamedTuple, cast

from promptpotter.application.optimizer_contract import Lineage, MeasuredRound, NodeContext, Parts, Replay, Selection
from promptpotter.application.optimizers.potter.knobs import ElectionKnobs, NextParent
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, grade_measurands
from promptpotter.domain.arms import ArmState, arm_name, is_leader_eligible, walked_short
from promptpotter.domain.paired_reading import ArmKey, PairedReading, ReadingState, ReadPair
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Decided, RoundEnding
from promptpotter.domain.scoring import CellSheet, ScoringFormulaError

# What a text reads of each subject over the adopted, by arm: absent where it reads none.
type SubjectRead = Callable[[str], Mapping[ArmKey, float | None]]


class RoundDecision(NamedTuple):
    """The arm a round's election reads off and how the round ends on it."""

    leading: ArmKey | None
    ending: Decided


def earlier_blocks(arm: ArmKey, adopted: ArmKey, rounds: Sequence[Round]) -> list[tuple[CellSheet, CellSheet]]:
    """What the line's uncrowned parent *arm* carries into a round: its rows beside this *adopted*'s in each of the
    earlier *rounds* that paired them, fresh draws each. A round whose pairing did not read adds nothing."""
    return [
        (rr.rows(arm), rr.rows(adopted))
        for rr in rounds
        if isinstance(pair := rr.election.vs_reference.get(arm), ReadPair) and pair.a.address.individual_id == adopted
    ]


class RoundWinner(Replayed, kind="round_winner"):
    # Of `MeasuredRound.electable`, each read against the adopted pick on the round's draw.
    arms: list[ArmKey]
    # The line's uncrowned parent where the round re-read it (`ElectionKnobs.pool_parent`), one more subject of the
    # crown on this round's block and `earlier_blocks`: never the round's leader.
    parent: ArmKey | None
    coverage_floor: int
    # The text an arm is crowned on, read at `admission`, and the part its lift over the adopted ranks on.
    crown: str
    admission: float
    elects_on: str
    next_parent: NextParent
    # Names which of the round's banked arms the adopted pick's re-read was; its rows are the close's.
    adopted: ArmKey
    pairs: RoundPairs

    def pairings(self, rr: Round) -> dict[ArmKey, PairedReading]:
        """Each arm (`b`) over the adopted (`a`) as the round paired it (`RoundPairs.over_reference`), on the roles
        it filed, as *rr*'s rows are graded: a replay re-grades them, and a filed id names the evaluator then."""
        adopted, filed = rr.rows(self.adopted), self.pairs
        roles = {m.key for m in filed.measurands}
        pairs = RoundPairs(
            path=filed.path,
            instrument_id=filed.instrument_id,
            dataset_hash=filed.dataset_hash,
            measurands=tuple(m for m in grade_measurands(adopted.evaluator) if m.key in roles)
            if adopted
            else filed.measurands,
        )

        def member(key: ArmKey) -> MemberRows:
            # An arm the round never banked pairs on no row: its pairing reads unread.
            if (arm := rr.arms.get(key)) is None:
                return pairs.member(key, rr.rows(key), name=None, role=None, cut=False)
            name = arm_name(key, arm, rr.round)
            return pairs.member(key, rr.rows(key), name=name, role=arm.role, cut=walked_short(arm))

        against = member(self.adopted)
        read = self.arms if self.parent is None else [*self.arms, self.parent]
        return {key: pairs.over_reference(against, member(key)) for key in read}

    def subjects(self, pairings: Mapping[ArmKey, PairedReading]) -> dict[ArmKey, int]:
        """The crown's field: every arm its pairing read on two cells or more and the coverage floor reads, by the
        cells it read."""
        return {
            key: cells
            for key, pair in pairings.items()
            if pair.state is ReadingState.READ and (cells := pair.headline.estimate.n or 0) >= self.coverage_floor
        }

    def decide(
        self, subjects: Mapping[ArmKey, int], read: SubjectRead, arms: Mapping[ArmKey, ArmState]
    ) -> RoundDecision:
        """The crown, the arm ranked first of those `crown` reads true for, ends the round on itself; a round
        crowning none moves on to its leader where ``next_parent`` lets the line move to it uncrowned, else holds:
        the line stays on its parent. An arm ranks by its lift on `elects_on` over the adopted, more cells read
        holding a tie, then the first walked. One its race cut (*arms*) stays in the crown's field and never leads."""
        rank = {k: lift for k, lift in read(f"lift({self.elects_on}, over=adopted)").items() if lift is not None}

        def first(of: list[ArmKey]) -> ArmKey | None:
            return max(
                (key for key in of if key in rank and is_leader_eligible(arms[key])),
                key=lambda k: (rank[k], subjects[k]),
                default=None,
            )

        clears = read(self.crown)
        if (crown := first([key for key in subjects if clears.get(key)])) is not None:
            return RoundDecision(crown, RoundEnding.CROWNED)
        # The line already stands on its parent: only an arm is a leader it can move to.
        leader = first([key for key in subjects if key != self.parent])
        match self.next_parent:
            case "crowned":
                moves = False
            case "not_lost":
                # Each round reads a fresh draw from one row population, so expected lifts telescope
                # (`run_standing.py::lift_levels`) but single readings may not order: the line may step onto a child
                # its own parent beats.
                moves = leader is not None and rank[leader] >= 0.0
            case "leading":
                moves = leader is not None
        return RoundDecision(leader, RoundEnding.MOVED if moves else RoundEnding.HELD)

    def replay(self, ctx: ReplayContext) -> list[str | None]:
        """The adopted is the reference the round BANKED: its pairings are the round's own."""
        rr = ctx.round_data
        subjects = self.subjects(self.pairings(rr))
        field = {key: rr.rows(key) for key in subjects}
        adopted = rr.rows(self.adopted)
        carried = self.carried([held for held in ctx.line if held.round < rr.round])

        def read(text: str) -> dict[ArmKey, float | None]:
            try:
                compiled = compile_expression(text, source="paired_election's text")
                readings = compiled.read_field(field, {"adopted": adopted}, admission=self.admission, earlier=carried)
            except ScoringFormulaError:
                return {}
            return {key: reading.value for key, reading in readings.items()}

        decided = self.decide(subjects, read, rr.arms)
        return [decided.ending, decided.leading]

    def carried(self, rounds: Sequence[Round]) -> dict[ArmKey, list[tuple[CellSheet, CellSheet]]]:
        """The pooled parent's `earlier_blocks` over *rounds*, the line's before this one."""
        return {} if self.parent is None else {self.parent: earlier_blocks(self.parent, self.adopted, rounds)}

    def stands_on(self, outcome: object) -> str | None:
        """``[ending, leading]``'s arm, ``None`` where the parent stands."""
        ending, leading = cast("tuple[str, str | None]", outcome)
        return leading if RoundEnding(ending).moves_line else None


def elect_on_pairings(ctx: NodeContext, measured: MeasuredRound) -> Selection:
    knobs = ctx.knobs(ElectionKnobs)
    electable, parent, adopted = measured.electable, measured.parent, measured.adopted.key
    inputs = RoundWinner(
        arms=electable,
        parent=None if parent is None else parent.key,
        coverage_floor=measured.coverage_floor,
        crown=knobs.crown,
        admission=knobs.admission,
        elects_on=knobs.elects_on,
        next_parent=knobs.next_parent,
        adopted=adopted,
        pairs=measured.pairs,
    )
    pairings = {key: measured.vs_reference[key] for key in (electable if parent is None else [*electable, parent.key])}
    subjects = inputs.subjects(pairings)
    rows = measured.rows if parent is None else {**measured.rows, parent.key: parent.rows}
    carried = inputs.carried(ctx.read(Lineage).rounds)

    def read(text: str) -> dict[ArmKey, float | None]:
        readings = ctx.read(Parts).read_field(
            text,
            {key: rows[key] for key in subjects},
            measured.adopted.rows,
            admission=knobs.admission,
            earlier=carried,
        )
        return {key: reading.value for key, reading in readings.items()}

    decided = inputs.decide(subjects, read, {key: held.state for key, held in measured.filed.items()})
    ctx.read(Replay).decide(inputs, [decided.ending, decided.leading])
    leading = decided.leading
    # Evidence is bought in the round's race alone: a leader short of the crown there is never
    # crowned, whatever `next_parent` moves the line to.
    return Selection(
        leading=leading,
        ending=decided.ending,
        # The arms alone: a pooled parent is a reference the crown read, never an arm the round proposed.
        electable=[key for key in subjects if key in measured.arms],
        ranked=[
            measured.filed[leading].individual
            if leading is not None and decided.ending.moves_line
            else ctx.read(Lineage).parent
        ],
        # The leader's pairing, read or not: an unread one names why; a round naming no leader has none.
        deciding_pair=None if leading is None else pairings[leading],
        crowned_at=knobs.crowned_at,
    )
