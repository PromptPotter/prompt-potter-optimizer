from collections.abc import Collection, Mapping, Sequence
from functools import reduce
from typing import Any, Literal, Self

from pydantic import ConfigDict, Field, model_validator

from promptpotter.domain.arm_reading import ArmElection, ArmReading, ScoreboardRow, order_floor
from promptpotter.domain.arms import ArmState, Concluded, arm_name, leaves_reading
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.fitness_fold import ArmFold
from promptpotter.domain.optimizer_state import OptimizerState
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import MeasuredLift, PairedReading, ReadingState, ReadPair, RoundArm, UnreadPair
from promptpotter.domain.pass_kinds import SCOPE_ROLES, IndividualWalk
from promptpotter.domain.round_ending import (
    CHOICE_RULE_WORDS,
    ChoiceRule,
    Reelection,
    RoundAdvance,
    RoundEnding,
    StallEffect,
    round_advance,
)
from promptpotter.domain.round_health import DegradationHealth, OriginReading
from promptpotter.domain.scoring import NO_CELLS, CellSheet, WalkedCell
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.measurement_context import RoleScope

#: Every arm of one round, by its key.
type RoundArms = Mapping[ArmKey, ArmState]


class OptimizerFact(FrozenModel):
    """One labelled reading an optimizer reports about a round, worded by its own runtime."""

    key: str
    label: str
    text: str
    value: float | None
    # A `stat` reads on one line; a `note` is prose the optimizer carries into its next round.
    kind: Literal["stat", "note"]


def round_walks[C: tuple[Any, ...]](arms: Mapping[ArmKey, Sequence[C]]) -> list[IndividualWalk[C]]:
    """The WALK's role, never the answer's `role` stamp: that names who FILED it, and a replay reads
    it. An arm's cells are its individual's: a refused arm walked none, so its slot key holds none."""
    return [IndividualWalk(key, SCOPE_ROLES[RoleScope.DECISION], cells) for key, cells in arms.items()]


class Election(FrozenModel):
    """What a round's selector decided over its arms: its `leading` arm and how the round ended."""

    leading: ArmKey | None = Field(description="The one arm this round is read off, as its selector named it, or null.")
    ending: RoundEnding = Field(description="How the round ended on `leading`, its selector or a reelection.")
    adopted: RoundArm | None = Field(description="The adopted the round read its arms against, on its cells.")
    # The arms the election read. None says the proposer made no testable variant, not a stall.
    electable: list[ArmKey]
    # Each arm (`b`) over the individual it was judged against (`a`): the round carries its pairings.
    vs_reference: dict[ArmKey, PairedReading] = Field(default_factory=dict)
    # `Selector.elects_on`: the campaign part, by name, the round was WON on.
    elects_on: str
    deciding_pair: PairedReading | None = Field(
        default=None, description="The reading the round was decided on; null where none."
    )
    # Each arm its selector chose `leading` over, by the rule that set it behind (`foremost`).
    behind: dict[ArmKey, ChoiceRule] = Field(default_factory=dict)
    # Each arm no worse than the adopted that the run's goal refused, in words (`round_ending.py::chosen`).
    refused: dict[ArmKey, str] = Field(default_factory=dict)
    # Set exactly where the round ended ``reelected``.
    reelection: Reelection | None = None
    crowned_at: float | None = Field(
        description="The confidence its selector's crown reads at; null where the crown reads at none, or it has none."
    )

    @model_validator(mode="after")
    def _ends_on_an_arm(self) -> Self:
        held = self.ending is RoundEnding.HELD
        if not held and self.leading is None:
            raise ValueError(f"a round {self.ending.value} on its leader, and it names none")
        if held and self.adopted is None:
            raise ValueError("a held round ends on the adopted, and it names none")
        if (self.ending is RoundEnding.REELECTED) != (self.reelection is not None):
            raise ValueError("a re-election is its round's ending, and only it states one")
        return self

    @property
    def crown(self) -> PairedReading:
        """The leading arm over the adopted, on the round's draw: unasked where the election names none."""
        pair = None if self.leading is None else self.vs_reference.get(self.leading)
        return UnreadPair(state=ReadingState.NOT_ASKED) if pair is None else pair

    @property
    def advance(self) -> RoundAdvance:
        """Whether the round advanced the line: its ending, on its `crown`."""
        return round_advance(self.ending, self.crown, self.crowned_at, refused=bool(self.refused))

    @property
    def stall(self) -> StallEffect:
        """What `advance` did to the stall clock."""
        return self.advance.stall

    @property
    def selected(self) -> ArmKey | None:
        """THE pick: round 0 selects the origin it adopted, a re-election the arm it named."""
        picks = (RoundEnding.ADOPTED, RoundEnding.CROWNED, RoundEnding.REELECTED)
        return self.leading if self.ending in picks else None

    @property
    def rungs(self) -> dict[ArmKey, ReadPair]:
        """The ladder's rungs: each arm the election read, by its pairing on two cells or more; no other."""
        return {key: pair for key in self.electable if isinstance(pair := self.vs_reference.get(key), ReadPair)}

    @property
    def selector_ending(self) -> RoundEnding:
        """How the round's selector ended it, whatever a layer restated after."""
        return self.ending if self.reelection is None else self.reelection.displaced

    @property
    def ended_on(self) -> ArmKey:
        """WHOSE numbers the round's headline carries: a held round's are the adopted's, re-read on its draw."""
        if self.ending is not RoundEnding.HELD:
            assert self.leading is not None
            return self.leading
        assert self.adopted is not None
        return self.adopted.arm

    def _elected_lift(self, pair: PairedReading | None) -> MeasuredLift | None:
        lifts = (pair.headline, *pair.beside) if isinstance(pair, ReadPair) else ()
        return next((at for at in lifts if self.elects_on in at.measurand.parts), lifts[0] if lifts else None)

    def tie(self, key: ArmKey, arms: RoundArms) -> str:
        """The rule that chose, where *key* reads level with the arm the line moved to over it; else empty."""
        own, ahead = self._elected_lift(self.vs_reference.get(key)), self._elected_lift(self.crown)
        level = own is not None and ahead is not None and own.rate_b_text == ahead.rate_b_text
        if not level or self.leading is None or key not in self.behind or not self.ending.moves_line:
            return ""
        return f", a tie: {arms[self.leading].label} {CHOICE_RULE_WORDS[self.behind[key]]}"

    def _read(self, key: ArmKey) -> str:
        pair = self.vs_reference.get(key)
        if not isinstance(pair, ReadPair) or (lift := self._elected_lift(pair)) is None:
            return "not compared" if pair is None else f"not compared ({pair.decided_text})"
        if pair.a.address.individual_id == key:
            return "the adopted itself, proposed again"
        read = f"{lift.against(pair.a.label)} on {lift.estimate.n} cells"
        return f"{read}, {self.refused[key]}" if key in self.refused else read

    def why(self, rnd: int, key: ArmKey, arms: RoundArms) -> str | None:
        """Why *key* won round *rnd* of *arms* or who did instead; ``None`` on the origin and a re-read reference."""
        won, leading, stated = key == self.leading, self.leading, self.reelection
        if not won and not arms[key].role.is_proposal:
            stands = self.ending is RoundEnding.HELD and key == self.ended_on
            return f"No candidate won round {rnd}: the line stands on {arms[key].label}." if stands else None
        if self.ending is RoundEnding.ADOPTED:
            return None
        rule = self.deciding_pair
        by = f", {rule.decided_text}" if rule is not None and rule.state is ReadingState.RANKED else ""
        if self.ending is RoundEnding.HELD or leading is None:
            return f"No candidate won round {rnd}{by}. This one: {self._read(key)}."
        it = "it" if won else arms[leading].label
        if stated is not None:
            said = f"{stated.by.display} moved the line to {it} after round {rnd}: {stated.reason}"
        elif self.ending is RoundEnding.MOVED:
            said = f"Round {rnd} crowned nobody and moved on to {it}{by}: {self._read(leading)}."
        else:
            said = f"{'Won' if won else f'{it} won'} round {rnd}{by}: {self._read(leading)}."
        return said if won else f"{said} This one: {self._read(key)}{self.tie(key, arms)}."


class RoundRows(FrozenModel):
    """What a round holds beyond its statement: its graded rows, by arm, then by measured individual."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    # By arm: a reference re-read on the round's cells is an arm, so a held round's head is here.
    cells: dict[ArmKey, CellSheet] = Field(default_factory=dict)

    def addresses(self) -> dict[ArmKey, list[WalkedCell]]:
        """Its arms' rows as archive addresses, in walk order."""
        return {k: v.addresses() for k, v in self.cells.items()}


class TargetsReading(FrozenModel):
    """An arm on the rows its edit was written for (`IndividualLineage.targets_rows`), its round's draw and its
    `targets` pass together; a row in neither list got no answer."""

    right: list[int]
    wrong: list[int]


class Round(FrozenModel):
    """THE round, stated once: its close (`RoundClosedRecord`) is it on the ledger with its rows'
    addresses, and its file is it with its rows."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    round: int
    # Its proposed arms in slot order, then each reference the round re-read: one key, one state.
    arms: dict[ArmKey, ArmState] = Field(default_factory=dict)
    # Each arm's fold of the cells the round files for it; none for an arm refused before a cell.
    folds: dict[ArmKey, ArmFold]
    # Of each arm's cells, those its lines drew as its race's catch-up (`StandingArm.caught`).
    caught: dict[ArmKey, list[str]]
    election: Election
    # Not `improved`, the selector's point estimate. Its reading is `pending` until the line's pass lands.
    origin_panel: OverlapReading
    # Each arm no cut kept from leading, where its author named rows. No race, election, level or stop reads it.
    on_targets: dict[ArmKey, TargetsReading] = Field(default_factory=dict)
    # Graded against the rounds before it, so it is stamped, never re-derived from this one.
    health: DegradationHealth
    # How the origin reads as a start, on its permanent read alone (`results_health.py::compute_round_health`).
    start: OriginReading | None
    # Built once, at the round's close (`Cycle.close_state`); `None` from its election until then.
    optimizer_state: OptimizerState | None = None
    optimizer_facts: list[OptimizerFact] = Field(default_factory=list)
    # The rule its controller banked off it, acted on as the next round opens: a re-entry re-acts.
    controller_rule: str | None = None
    # Offset of the close it stands on. ``None`` where no ledger was bound: 0 is a real offset.
    at_offset: int | None = None
    # ``None`` on its statement, which files addresses: `closed_rounds` reads its rows back.
    sheets: RoundRows | None = None

    @property
    def held_rows(self) -> RoundRows:
        if self.sheets is None:
            raise ValueError(
                f"round {self.round} is read off its statement, which files addresses: its rows "
                "are read back through `closed_rounds`"
            )
        return self.sheets

    @property
    def closed_state(self) -> OptimizerState:
        if self.optimizer_state is None:
            raise ValueError(
                f"round {self.round} holds no optimizer state: it has not closed, or it is a "
                "member's view, whose parts open through `NodeContext.recall`"
            )
        return self.optimizer_state

    @property
    def head(self) -> Concluded:
        """The arm the round ENDED on: the headline is its numbers."""
        arm = self.arms[self.election.ended_on]
        assert isinstance(arm, Concluded), "a round ends on an arm it concluded"
        return arm

    @property
    def fold(self) -> ArmFold | None:
        """The headline: the fold of the arm the round ENDED on, never a field of its own."""
        return self.folds.get(self.election.ended_on)

    @property
    def improved(self) -> bool:
        """A promotion: the round's selector crowned an arm; an adopted origin and a layer's
        re-election promote nothing."""
        return self.election.selector_ending is RoundEnding.CROWNED

    @property
    def proposed(self) -> dict[ArmKey, ArmState]:
        """The arms the round PROPOSED, in slot order: never a reference it re-read, nor one it read
        as the adopted (round 0's origin, so round 0 proposed none)."""
        adopted = self.election.adopted
        reference = None if adopted is None or adopted.round != self.round else adopted.arm
        return {key: arm for key, arm in self.arms.items() if arm.role.is_proposal and key != reference}

    @property
    def candidates_scored(self) -> int:
        return sum(1 for arm in self.proposed.values() if leaves_reading(arm))

    @property
    def origin(self) -> Concluded:
        assert self.round == 0, "round 0 ends on the origin"
        return self.head

    def vs_reference(self, key: ArmKey) -> PairedReading | None:
        return self.election.vs_reference.get(key)

    @staticmethod
    def read_arm(
        rnd: int, key: ArmKey, arms: RoundArms, *, fold: ArmFold | None, caught: int, election: Election | None
    ) -> ArmReading:
        """THE `ArmReading` of one arm of round *rnd*'s *arms*, closed or in flight: *election* is its
        round's, ``None`` until held."""
        e, arm = election, arms[key]
        return ArmReading.of(
            arm_name(key, arm, rnd),
            arm,
            fold=fold,
            caught=caught,
            election=ArmElection.of(
                key,
                held=e is not None,
                selected=None if e is None else e.selected,
                leading=None if e is None else e.leading,
                electable=None if e is None else len(e.electable),
            ),
            vs_reference=None if e is None else e.vs_reference.get(key),
            decided=None if e is None else e.why(rnd, key, arms),
        )

    def arm_readings(self) -> list[ArmReading]:
        return [
            self.read_arm(
                self.round,
                key,
                self.arms,
                fold=self.folds.get(key),
                caught=len(self.caught.get(key, ())),
                election=self.election,
            )
            for key in self.arms
        ]

    def ranked(self) -> list[ScoreboardRow]:
        """THE rank: the leading arm first, then a whole walk, then the `composite` role's level, then `fitness`'s."""
        leading = self.election.leading

        def rank(reading: ArmReading) -> tuple[bool, bool, float, float]:
            own = reading.own
            composite, fitness = (None, None) if own is None else (own.composite, own.fitness)
            return (
                reading.arm.key == leading,
                # A walk cut short read the prefix its race chose, a biased slice; one that stopped by winning did not.
                not reading.samples.short or reading.end == "locked_in",
                order_floor(None if composite is None else composite.value),
                order_floor(None if fitness is None else fitness.value),
            )

        ranked = sorted(self.arm_readings(), key=rank, reverse=True)
        return [ScoreboardRow(rank=i, reading=r) for i, r in enumerate(ranked, start=1)]

    @property
    def results(self) -> CellSheet:
        """The rows of the arm the round ENDED on: the headline's own."""
        return self.rows(self.election.ended_on)

    def rows(self, key: ArmKey) -> CellSheet:
        return self.held_rows.cells.get(key, NO_CELLS)

    def reference_rows(self, key: ArmKey) -> CellSheet:
        """The rows of the arm *key* was judged against, re-read on this round's cells."""
        pair = self.vs_reference(key)
        against = None if pair is None else pair.a
        return NO_CELLS if against is None else self.rows(ArmKey(against.address.individual_id))

    @property
    def headline(self) -> ArmReading | None:
        """The arm the round ENDED on (`election.ended_on`), read."""
        return next((r for r in self.arm_readings() if r.arm.key == self.election.ended_on), None)

    def sheet_of(self, individual_id: str) -> CellSheet:
        return InRunCells([self]).sheet(individual_id)


def initial_round(line: Sequence[Round], at: int) -> int:
    """The last round up to *at* that began with no population (`runner/round.py::_proposed`'s own test): the round
    before it in *line* closed none, or there is none."""
    began = at
    for held in sorted((rd for rd in line if rd.round < at), key=lambda rd: rd.round, reverse=True):
        if held.optimizer_state is None or not held.optimizer_state.population:
            return began
        began = held.round
    return began


def initial_arms(arms: RoundArms, made_by: Collection[str]) -> list[ArmKey]:
    """The arms a node of *made_by* (`node_source`s of `initial_population`) made: their first variation's."""
    return [key for key, arm in arms.items() if any(v.node in made_by for v in arm.individual.lineage.variations[:1])]


def initial_rows(line: Sequence[Round], at: Round, made_by: Collection[str]) -> tuple[CellSheet, ...]:
    """`rows=initial` off a line of closed rounds (a replay's): each arm *made_by* made in `initial_round`, as the
    line holds it; none where that round holds no such arm."""
    began = initial_round(line, at.round)
    held = at if began == at.round else next((rd for rd in line if rd.round == began), None)
    return () if held is None else tuple(held.rows(key) for key in initial_arms(held.arms, made_by))


def walked_labels(rounds: Sequence[Round]) -> dict[str, str]:
    """Each individual *rounds* walked, by the one label its newest walk gave it; a refused arm walked none. No two of
    a line share one: a round run again labels on from what it displaced (`Proposals.arms`)."""
    arms = (arm for rr in rounds for arm in rr.arms.values())
    return {arm.individual.id: arm.position.label for arm in arms if arm.position is not None and not arm.invalid}


def sealed(rounds: Sequence[Round]) -> tuple[Round, ...]:
    """Each round less its optimizer state, which a member opens only through its context."""
    return tuple(rr.model_copy(update={"optimizer_state": None}) for rr in rounds)


class InRunCells:
    """Each round's graded rows as it holds them, a restated round in its number's place: every
    in-run walk is a decision walk (`round_walks`), so no scope narrows them."""

    def __init__(self, rounds: Sequence[Round]) -> None:
        self._rounds = {rr.round: rr for rr in rounds}

    def sheet(self, individual_id: str) -> CellSheet:
        key = ArmKey(individual_id)
        sheets = [rows for rr in self._rounds.values() if (rows := rr.held_rows.cells.get(key))]
        return reduce(CellSheet.merged, sheets).standing() if sheets else NO_CELLS
