from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any, Literal, Self

from pydantic import ConfigDict, Field, model_validator

from promptpotter.domain.arm_reading import (
    ArmElection,
    ArmReading,
    DisplayMetric,
    ScoreboardRankKey,
    ScoreboardRow,
    scoreboard_rank_key,
)
from promptpotter.domain.arms import ArmState, Concluded, arm_name, is_leader_eligible
from promptpotter.domain.cell_fold import ScoreSummary
from promptpotter.domain.optimizer_state import OptimizerState
from promptpotter.domain.origin_panel import (
    OriginPanel,
    OverlapReading,
    Reelection,
    RoundEnding,
    line_by_individual,
)
from promptpotter.domain.paired_reading import ArmKey, PairedReading, RoundArm
from promptpotter.domain.pass_kinds import (
    SCOPE_ROLES,
    IndividualWalk,
    by_individual,
    individual_cells,
)
from promptpotter.domain.round_health import DegradationHealth, OriginReading
from promptpotter.domain.scoring import (
    NO_CELLS,
    CellSheet,
    GradedCell,
    WalkedCell,
)
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope


def round_document_digest(rr: Round) -> str:
    """The WHOLE round, never a chosen subset: under-firing goes stale in silence."""
    rows = rr.held_rows
    outcome = rr.model_dump(mode="json", exclude={"at_offset", "sheets"})
    return stable_hash([outcome, rows.addresses(), rows.panel_addresses()])


class OptimizerFact(FrozenModel):
    """One labelled reading an optimizer reports about a round, worded by its own runtime."""

    key: str
    label: str
    text: str
    value: float | None
    # A `stat` reads on one line; a `note` is prose the optimizer carries into its next round.
    kind: Literal["stat", "note"]


def round_walks[C: tuple[Any, ...]](
    arms: Mapping[ArmKey, Sequence[C]], panel: Mapping[str, Sequence[C]]
) -> list[IndividualWalk[C]]:
    """The WALK's role, never the answer's `role` stamp: that names who FILED it, and a replay reads
    it. An arm's cells are its individual's: a refused arm walked none, so its slot key holds none."""
    return [
        *(
            IndividualWalk(key, SCOPE_ROLES[RoleScope.DECISION], cells)
            for key, cells in arms.items()
        ),
        *(IndividualWalk(key, _PANEL_ROLES, cells) for key, cells in panel.items()),
    ]


_PANEL_ROLES = frozenset({MeasurementRole.OVERLAP})


class Election(FrozenModel):
    """What a round's selector decided over its arms, by key: its `leading` arm and how the round
    ended on it."""

    leading: ArmKey | None = Field(
        description="The ONE arm this round is read off, as its selector named it and never "
        "re-ranked: the crown, the leader the line moved to, on a held round the challenger that "
        "came closest on the selector's own objective, at round 0 the origin. Rank 1 of "
        "`RoundView.candidates`. `null` where the selector could read no arm."
    )
    ending: RoundEnding = Field(
        description="`adopted`: round 0 adopted the origin `leading`; `crowned`: the round "
        "crowned `leading`; `moved`: "
        "the line moved to `leading` uncrowned (potter's `next_parent`); `held`: it stands on "
        "`parent`, re-read on this round's cells; `reelected`: a layer moved the line onto "
        "`leading` after the close (`reelection`)."
    )
    parent: RoundArm | None = Field(
        description="The candidate the line stood on entering the round, re-read on its cells: the "
        "arm every arm was read against, which a held round ends on; round 0's is the origin it "
        "read."
    )
    # Arms that entered the election. Zero says the proposer made no testable variant, not a stall.
    electable: int
    # Each arm (`b`) over the individual it was judged against (`a`): the round carries its pairings.
    vs_reference: dict[ArmKey, PairedReading] = Field(default_factory=dict)
    # `Selector.elects_on`: the column of `RoundView.candidates` the round was WON on.
    elects_on: DisplayMetric
    deciding_pair: PairedReading | None = Field(
        default=None,
        description="The reading the round was decided on: `leading` (`b`) over `parent` (`a`) "
        "on the cells its selector paired them on; on a re-election, `leading` over the arm the "
        "line stood on, on the cells both hold; `ranked` where its selector ranked its arms by "
        "its own rule, which it names. Null where the selector banks none.",
    )
    # Set exactly where the round ended ``reelected``.
    reelection: Reelection | None = None

    @model_validator(mode="after")
    def _ends_on_an_arm(self) -> Self:
        held = self.ending is RoundEnding.HELD
        if not held and self.leading is None:
            raise ValueError(f"a round {self.ending.value} on its leader, and it names none")
        if held and self.parent is None:
            raise ValueError("a held round ends on its parent, and it names none")
        if (self.ending is RoundEnding.REELECTED) != (self.reelection is not None):
            raise ValueError("a re-election is its round's ending, and only it states one")
        return self

    @property
    def selected(self) -> ArmKey | None:
        """THE pick: round 0 selects the origin it adopted, a re-election the arm it named."""
        picks = (RoundEnding.ADOPTED, RoundEnding.CROWNED, RoundEnding.REELECTED)
        return self.leading if self.ending in picks else None

    @property
    def selector_ending(self) -> RoundEnding:
        """How the round's selector ended it, whatever a layer restated after."""
        return self.ending if self.reelection is None else self.reelection.displaced

    @property
    def ended_on(self) -> ArmKey:
        """WHOSE numbers the round's headline carries, and the reference the next round is read against."""
        if self.ending is not RoundEnding.HELD:
            assert self.leading is not None
            return self.leading
        assert self.parent is not None
        return self.parent.arm


class RoundRows(FrozenModel):
    """What a round holds beyond its statement: its graded rows, by arm, then by measured individual."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    # By arm: a reference re-read on the round's cells is an arm, so a held round's head is here.
    cells: dict[ArmKey, CellSheet] = Field(default_factory=dict)
    # Every origin-panel row, by the MEASURED individual, outside the arms (`OriginPanel.raced`).
    panel: dict[str, CellSheet] = Field(default_factory=dict)

    def addresses(self) -> dict[ArmKey, list[WalkedCell]]:
        """Its arms' rows as archive addresses, in walk order."""
        return {k: v.addresses() for k, v in self.cells.items()}

    def panel_addresses(self) -> dict[str, list[WalkedCell]]:
        return {k: v.addresses() for k, v in self.panel.items()}


class Round(FrozenModel):
    """THE round, stated once: its close (`RoundClosedRecord`) is it on the ledger with its rows'
    addresses, and its file is it with its rows."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    round: int
    # Its proposed arms in slot order, then each reference the round re-read: one key, one state.
    arms: dict[ArmKey, ArmState] = Field(default_factory=dict)
    # Each arm's fold of the cells the round files for it; none for an arm refused before a cell.
    folds: dict[ArmKey, ScoreSummary]
    # Of each arm's cells, those its lines drew as its race's catch-up (`StandingArm.caught`).
    caught: dict[ArmKey, list[str]]
    election: Election | None
    # Not `improved`, the selector's point estimate. Its reading is `pending` until the line's pass lands.
    origin_panel: OriginPanel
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
    def head(self) -> Concluded | None:
        """The arm the round ENDED on: the headline is its numbers."""
        if self.election is None:
            return None
        arm = self.arms[self.election.ended_on]
        assert isinstance(arm, Concluded), "a round ends on an arm it concluded"
        return arm

    @property
    def fold(self) -> ScoreSummary | None:
        """The headline: the fold of the arm the round ENDED on, never a field of its own."""
        return None if self.election is None else self.folds.get(self.election.ended_on)

    @property
    def improved(self) -> bool:
        """A promotion: the round's selector crowned an arm; an adopted origin and a layer's
        re-election promote nothing."""
        return self.election is not None and self.election.selector_ending is RoundEnding.CROWNED

    @property
    def proposed(self) -> dict[ArmKey, ArmState]:
        """The arms the round PROPOSED, in slot order: never a reference it re-read, nor one it read
        as its own parent (round 0's origin, so round 0 proposed none)."""
        parent = None if self.election is None else self.election.parent
        reference = None if parent is None or parent.round != self.round else parent.arm
        return {
            key: arm for key, arm in self.arms.items() if arm.role.is_proposal and key != reference
        }

    @property
    def candidates_scored(self) -> int:
        return sum(1 for arm in self.proposed.values() if is_leader_eligible(arm))

    @property
    def origin(self) -> Concluded:
        head = self.head
        assert self.round == 0 and head is not None, "round 0 ends on the origin"
        return head

    def vs_reference(self, key: ArmKey) -> PairedReading | None:
        return None if self.election is None else self.election.vs_reference.get(key)

    @staticmethod
    def read_arm(
        rnd: int,
        key: ArmKey,
        arm: ArmState,
        *,
        fold: ScoreSummary | None,
        caught: int,
        election: Election | None,
    ) -> ArmReading:
        """THE `ArmReading` of one arm of round *rnd*, closed or in flight: *election* is its
        round's, ``None`` until held."""
        e = election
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
                electable=None if e is None else e.electable,
            ),
            vs_reference=None if e is None else e.vs_reference.get(key),
        )

    def arm_readings(self) -> list[ArmReading]:
        line = line_by_individual(self.origin_panel.reading)
        return [
            self.read_arm(
                self.round,
                key,
                arm,
                fold=self.folds.get(key),
                caught=len(self.caught.get(key, ())),
                election=self.election,
            ).on_line(line)
            for key, arm in self.arms.items()
        ]

    def ranked(self) -> list[ScoreboardRow]:
        """THE rank: the leading arm first, then composite, then fitness."""
        leading = None if self.election is None else self.election.leading

        def rank(reading: ArmReading) -> ScoreboardRankKey:
            own = reading.own
            return scoreboard_rank_key(
                None if own is None or own.composite is None else own.composite.value,
                None if own is None or own.fitness is None else own.fitness.value,
                is_leading=reading.arm.key == leading,
                # A winner that stopped by winning is never partial.
                is_partial=reading.samples.short and reading.end != "locked_in",
            )

        ranked = sorted(self.arm_readings(), key=rank, reverse=True)
        return [ScoreboardRow(rank=i, reading=r) for i, r in enumerate(ranked, start=1)]

    @property
    def results(self) -> CellSheet:
        """The rows of the arm the round ENDED on: the headline's own."""
        return NO_CELLS if self.election is None else self.rows(self.election.ended_on)

    def rows(self, key: ArmKey) -> CellSheet:
        return self.held_rows.cells.get(key, NO_CELLS)

    def raced(self, key: ArmKey) -> CellSheet:
        """The ONE row set the race and the election read: the draw, then the origin-panel cells
        it lacks that the election pooled."""
        pooled = key in self.origin_panel.raced
        panel = self.held_rows.panel.get(key, NO_CELLS) if pooled else NO_CELLS
        return self.rows(key).merged(panel)

    def read_on_panel(self, reading: OverlapReading, bought: Mapping[str, CellSheet]) -> Self:
        """This round holding the line's origin-panel *reading* and the cells it *bought*."""
        rows = self.held_rows
        sheets = RoundRows(cells=rows.cells, panel={**rows.panel, **bought})
        return self.model_copy(
            update={"origin_panel": self.origin_panel.with_reading(reading), "sheets": sheets}
        )

    def closed_rows(self, key: ArmKey) -> CellSheet:
        """Every row the round closed holding of *key*: its draw, then its origin-panel cells."""
        return self.rows(key).merged(self.held_rows.panel.get(key, NO_CELLS))

    def reference_rows(self, key: ArmKey) -> CellSheet:
        """The rows of the arm *key* was judged against, re-read on this round's cells."""
        pair = self.vs_reference(key)
        against = None if pair is None else pair.a
        return NO_CELLS if against is None else self.rows(ArmKey(against.address.individual_id))

    @property
    def headline(self) -> ArmReading | None:
        """The arm the round ENDED on (`election.ended_on`), read."""
        ended_on = None if self.election is None else self.election.ended_on
        return next((r for r in self.arm_readings() if r.arm.key == ended_on), None)

    def sheet_of(self, individual_id: str) -> CellSheet:
        return InRunCells([self]).sheet(individual_id, RoleScope.DECISION)


class InRunCells:
    """Each round's walks, folded once: *held*'s rounds are reused, so a restated round re-folds alone."""

    def __init__(self, rounds: Sequence[Round], held: InRunCells | None = None) -> None:
        kept = {} if held is None else held._rounds
        self._rounds: dict[int, tuple[Round, dict[str, list[IndividualWalk[_SampleCell]]]]] = {
            rr.round: kept[rr.round]
            if rr.round in kept and kept[rr.round][0] is rr
            else (
                rr,
                by_individual(
                    round_walks(
                        {k: _by_sample(v) for k, v in rr.held_rows.cells.items()},
                        {k: _by_sample(v) for k, v in rr.held_rows.panel.items()},
                    )
                ),
            )
            for rr in rounds
        }

    def sheet(self, individual_id: str, scope: RoleScope) -> CellSheet:
        walks = (w for _, keyed in self._rounds.values() for w in keyed.get(individual_id, ()))
        folded = individual_cells(walks, scope)
        if not folded:
            return NO_CELLS
        return replace(folded[0][2], cells=tuple(cell for _, cell, _ in folded)).standing()


# The sheet it was read from: its scorer and that scorer's declaration ride the cell.
type _SampleCell = tuple[str, GradedCell, CellSheet]


def _by_sample(sheet: CellSheet) -> list[_SampleCell]:
    return [(cell.key, cell, sheet) for cell in sheet]
