from collections.abc import Iterable
from typing import Literal, NamedTuple

from pydantic import Field

from promptpotter.domain.arm_reading import DisplayMetric
from promptpotter.domain.campaign import LIFECYCLE_STATUS_LABELS, LifecycleStatus
from promptpotter.domain.cycle_paths import sibling_cycle_id
from promptpotter.domain.dashboard_rows import RoundHealth
from promptpotter.domain.fork import ForkSpec
from promptpotter.domain.phases import RUN_PHASE_INFO, RunPhase, RunState, StopReason, run_phase_label, stop_mark
from promptpotter.domain.records.lineage import SpawnedBy
from promptpotter.domain.run_standing import RunStanding, closed_after_origin
from promptpotter.domain.said import Tone
from promptpotter.domain.strict_model import FrozenModel


class IndexRound(FrozenModel):
    """The level is ``None`` where the round folded no cell."""

    round: int
    fitness: float | None
    health: RoundHealth


class LineOwners[T](NamedTuple):
    """Which cycle of a fork chain owns each round of its line: whose candidates it names, whose election stands."""

    candidates: dict[int, T]
    elections: dict[int, T]


def line_owners[T](
    stated: Iterable[int], entered: int | None, cut: int, below: LineOwners[T] | None, me: T
) -> LineOwners[T]:
    """THE walk up a fork chain: *me* every round it states, *below* (its parent's line as of the
    fork's cut) every other round under *cut*. A round it states under *entered*, the first its
    ledger entered, it re-elected and never ran: the election is *me*'s, the candidates *below*'s;
    one it entered under *cut* (a rewind past its cut) it re-ran, so both are *me*'s."""
    stated = list(stated)
    ran = stated if below is None else [r for r in stated if entered is None or r >= entered]
    lifted = LineOwners[T]({}, {}) if below is None else below
    return LineOwners(
        {r: o for r, o in lifted.candidates.items() if r < cut} | dict.fromkeys(ran, me),
        {r: o for r, o in lifted.elections.items() if r < cut} | dict.fromkeys(stated, me),
    )


class CycleIndex(FrozenModel):
    """Folded off the ledger (`cycle_state.py::CYCLE_INDEX`), which the tree, the mask and the
    evidence read; ``index.json`` is this written out. Its stop, end and failure are the cycle's
    own records' (`cycle_state.py::CYCLE_FACTS`)."""

    cycle_id: str
    created_at: str
    updated_at: str
    # The mint record's own address (`CycleMintedRecord.parent`).
    parent: str | None = None
    forked_at_offset: int | None = None
    cut_round: int | None = None
    fork: ForkSpec | None = None
    spawned_by: SpawnedBy | None = None
    scorer_cell_formula: str | None = None
    # The round of the line's first human act, a parent's below the fork's cut included: a cell the
    # line measures at or past it grades B at most (`measurement_provenance.py::grade_answer`).
    intervened_at: int | None = None
    superseded_by: str | None = None
    rounds: list[IndexRound] = Field(default_factory=list)
    # Rounds an arm walked in that no close stands for yet. How the newest election elected; ``None`` before the first.
    elects_on: DisplayMetric | None = None
    standing: RunStanding | None = None

    @property
    def parent_cycle_id(self) -> str | None:
        """The parent where it is a cycle of this campaign; a cut from another tree reads as a root."""
        return sibling_cycle_id(self.parent)

    @property
    def stood_below(self) -> int | None:
        """A fork's parent as it stood before this round: its cut, or past its arm's round where it lifts none."""
        if self.fork is None or self.cut_round is not None:
            return self.cut_round
        return self.fork.from_candidate.round + 1

    @property
    def minted_as(self) -> Literal["root", "fork"]:
        """A fork's mint carries its `ForkSpec`, a root's none."""
        return "root" if self.fork is None else "fork"

    @property
    def human_intervened(self) -> bool:
        return self.intervened_at is not None

    @property
    def rounds_closed(self) -> int:
        """Rounds closed AFTER the origin — the unit a rounds cap counts."""
        return closed_after_origin([r.round for r in self.rounds])


def line_ending_at(indexes: Iterable[CycleIndex], cycle_id: str) -> list[CycleIndex]:
    """The supersede line ending at *cycle_id*, oldest first, off its campaign's *indexes*: each parent
    still superseded by the cycle below it (a launch takes its line back)."""
    by_id: dict[str | None, CycleIndex] = {index.cycle_id: index for index in indexes}
    line = [by_id[cycle_id]]
    while (up := by_id.get(line[0].parent_cycle_id)) is not None and up.superseded_by == line[0].cycle_id:
        line.insert(0, up)
    return line


class RunStatus(FrozenModel):
    """How a run stands on a row: its phase, why it stopped, and the mark and words drawn for it."""

    run_phase: RunPhase
    stop_reason: StopReason | None = Field(description="Null while the run has not stopped.")
    glyph: str = Field(description="A live phase's `RUN_PHASE_INFO` glyph, a stopped run's outcome's, or archived.")
    tone: Tone
    label: str

    @classmethod
    def of(cls, run: RunState, *, lifecycle: LifecycleStatus) -> RunStatus:
        """An ended run's stop is its declared ending; a paused or a scoring one has not stopped."""
        run_phase = run.run_phase
        ended = run_phase is RunPhase.TERMINAL and run.stop is not None
        stop_reason = run.stop.stop_reason if ended and run.stop is not None else None
        info = RUN_PHASE_INFO[run_phase]
        glyph, tone, label = info.glyph, info.tone, run_phase_label(run_phase, stop_reason)
        if lifecycle == "archived":
            glyph, tone, label = "▫", "quiet", LIFECYCLE_STATUS_LABELS["archived"]
        elif stop_reason is not None:
            glyph, tone = stop_mark(stop_reason)
        return cls(run_phase=run_phase, stop_reason=stop_reason, glyph=glyph, tone=tone, label=label)
