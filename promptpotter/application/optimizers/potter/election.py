from collections.abc import Callable, Mapping
from typing import cast

from promptpotter.application.optimizer_contract import Lineage, MeasuredRound, NodeContext, Parts, Replay, Selection
from promptpotter.application.optimizers.potter.knobs import ANY_GAIN, ElectionKnobs, NextParent
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, grade_measurands
from promptpotter.domain.arms import ArmState, arm_name, is_leader_eligible, walked_short
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.paired_reading import PairedReading, ReadingState
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Chosen, Decided, RoundEnding, RunGoal, Taken, chosen
from promptpotter.domain.scoring import ScoringFormulaError

# What a text reads of each subject over the adopted, by arm: absent where it reads none.
type SubjectRead = Callable[[str], Mapping[ArmKey, float | None]]


class RoundWinner(Replayed, kind="round_winner"):
    # Of `MeasuredRound.electable`, each read against the adopted pick on the round's draw.
    arms: list[ArmKey]
    coverage_floor: int
    # What a crown asks past the rule, read at `admission`, and the part its lead over the adopted reads.
    crown: str
    admission: float
    elects_on: str
    goal: RunGoal | None
    taken: dict[ArmKey, Taken]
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
        return {key: pairs.over_reference(against, member(key)) for key in self.arms}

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
    ) -> tuple[Decided, Chosen]:
        """`round_ending.py::chosen` over each arm's lift on `elects_on`, the crown also held to its own text. A round
        crowning none moves on to its leader where ``next_parent`` lets the line move to it uncrowned, never to one the
        goal refused; else it holds: the line stays on its parent. One its race cut (*arms*) stays in the crown's field
        and never leads."""
        lifts = read(f"lift({self.elects_on}, over=adopted)")
        clears = None if self.crown == ANY_GAIN else read(self.crown)
        leads = {k: at for k in subjects if (at := lifts.get(k)) is not None and is_leader_eligible(arms[k])}
        passes = None if clears is None else {key: bool(clears.get(key)) for key in leads}
        won = chosen(leads, self.goal, self.taken, ranks="lift", passes=passes, cells=subjects)
        if won.crowned:
            return RoundEnding.CROWNED, won
        match self.next_parent:
            case "crowned":
                moves = False
            case "not_lost":
                # Each round reads a fresh draw from one row population, so expected lifts telescope
                # (`run_standing.py::lift_levels`) but single readings may not order: the line may step onto a child
                # its own parent beats.
                moves = won.stands
            case "leading":
                moves = won.leading is not None and won.leading not in won.refused
        return RoundEnding.MOVED if moves else RoundEnding.HELD, won

    def replay(self, ctx: ReplayContext) -> list[str | None]:
        """The adopted is the reference the round BANKED: its pairings are the round's own."""
        rr = ctx.round_data
        subjects = self.subjects(self.pairings(rr))
        field = {key: rr.rows(key) for key in subjects}
        adopted = rr.rows(self.adopted)

        def read(text: str) -> dict[ArmKey, float | None]:
            try:
                compiled = compile_expression(text, source="paired_election's text")
                readings = compiled.read_field(field, {"adopted": adopted}, admission=self.admission)
            except ScoringFormulaError:
                return {}
            return {key: reading.value for key, reading in readings.items()}

        ending, won = self.decide(subjects, read, rr.arms)
        return [ending, won.leading]

    def stands_on(self, outcome: object) -> str | None:
        """``[ending, leading]``'s arm, ``None`` where the parent stands."""
        ending, leading = cast("tuple[str, str | None]", outcome)
        return leading if RoundEnding(ending).moves_line else None


def elect_on_pairings(ctx: NodeContext, measured: MeasuredRound) -> Selection:
    knobs = ctx.knobs(ElectionKnobs)
    inputs = RoundWinner(
        arms=measured.electable,
        coverage_floor=measured.coverage_floor,
        crown=knobs.crown,
        admission=knobs.admission,
        elects_on=measured.elects_on,
        goal=measured.goal,
        taken=measured.taken,
        next_parent=knobs.next_parent,
        adopted=measured.adopted.key,
        pairs=measured.pairs,
    )
    subjects = inputs.subjects({key: measured.vs_reference[key] for key in measured.electable})

    def read(text: str) -> dict[ArmKey, float | None]:
        field = {key: measured.rows[key] for key in subjects}
        readings = ctx.read(Parts).read_field(text, field, measured.adopted.rows, admission=knobs.admission)
        return {key: reading.value for key, reading in readings.items()}

    ending, won = inputs.decide(subjects, read, {key: held.state for key, held in measured.filed.items()})
    leading = won.leading
    ctx.read(Replay).decide(inputs, [ending, leading])
    # Evidence is bought in the round's race alone: a leader short of the crown there is never
    # crowned, whatever `next_parent` moves the line to.
    return Selection(
        leading=leading,
        ending=ending,
        electable=list(subjects),
        ranked=[
            measured.filed[leading].individual
            if leading is not None and ending.moves_line
            else ctx.read(Lineage).parent
        ],
        # The leader's pairing, read or not: an unread one names why; a round naming no leader has none.
        deciding_pair=None if leading is None else measured.vs_reference[leading],
        behind=won.behind,
        refused=won.refused,
        traded=won.traded,
        crowned_at=knobs.crowned_at,
    )
