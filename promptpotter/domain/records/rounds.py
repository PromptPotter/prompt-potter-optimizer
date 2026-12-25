"""A round's records: entered, proposed, each arm's transition, its close, and a self-heal it ran past."""

from collections.abc import Mapping
from typing import Any, Literal, Self

from pydantic import ConfigDict, Field, model_validator

from promptpotter.domain.arms import ArmRole, ArmState, Measuring, Proposal, Proposed
from promptpotter.domain.fitness_fold import ArmFold
from promptpotter.domain.optimizer_state import OptimizerState
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pass_kinds import IndividualWalk
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.round import Round, RoundRows, round_walks
from promptpotter.domain.ruler import LevelSeries, RulerReach
from promptpotter.domain.run_standing import LineOutlay, RunStanding
from promptpotter.domain.scoring import WalkedCell
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import fault_said


class RoundEnteredRecord(CycleRecord):
    """Entering N displaces N and every later round; ``rewound`` discards their proposals too."""

    record_type: Literal["round_entered"] = "round_entered"
    round: int
    rewound: bool = False


class RoundClosedRecord(Round, CycleRecord):
    """A round's close, and the run's clock: the last close per round stands and IS the round, its
    rows filed as archive addresses. The run's standing is the line fold's over the chain's closes
    (`cycle_state.py::StandingRounds.standing`). A round closed again is a restatement, which announces nothing: it is the round WHOLE, so a
    fork's branch makes its ledger the owner of every arm in it."""

    record_type: Literal["round_closed"] = "round_closed"
    optimizer_state: OptimizerState
    # Neither is filed: its rows are addresses, and the fold holding it stamps where it landed.
    at_offset: int | None = Field(default=None, exclude=True)
    sheets: None = Field(default=None, exclude=True)
    # Its arms' rows as archive addresses, in walk order.
    cells: dict[ArmKey, list[WalkedCell]]
    # The grader requests each arm's rows held no reply to as it closed: one landing later re-grades no closed round.
    unanswered: dict[ArmKey, list[str]]
    # Each walked cell's position in the bank the cycle drew: a cell carries its key alone.
    positions: dict[str, int]
    outlay: LineOutlay

    @classmethod
    def of(cls, rr: Round, *, position_of: Mapping[str, int], outlay: LineOutlay) -> Self:
        """*rr*'s close, stamped with the line's *outlay* as it closes; a restatement keeps its
        round's own, never the launch restating it."""
        rows = rr.held_rows
        cells = rows.addresses()
        walked = {key for walk in cells.values() for key, _, _ in walk}
        return cls(
            **{name: getattr(rr, name) for name in _STATED},
            optimizer_state=rr.closed_state,
            cells=cells,
            unanswered={key: lacked for key, sheet in rows.cells.items() if (lacked := sheet.unanswered())},
            positions={key: position_of[key] for key in walked},
            outlay=outlay,
        )

    def landed(self, at_offset: int) -> RoundClosedRecord:
        """This close as the fold holds it: where it landed on its ledger."""
        return self.model_copy(update={"at_offset": at_offset})

    def read_back(self, rows: RoundRows) -> Round:
        """This close as the round it states, holding the *rows* its addresses read back."""
        assert self.at_offset is not None, "a close is read back off the fold that placed it"
        return Round(
            **{name: getattr(self, name) for name in _STATED},
            optimizer_state=self.optimizer_state,
            at_offset=self.at_offset,
            sheets=rows,
        )

    def walks(self) -> list[IndividualWalk[WalkedCell]]:
        return round_walks(self.cells, self.round)

    def restated(self, optimizer_state: OptimizerState) -> RoundClosedRecord:
        """This round as a fork's branch states it on the child's ledger: holding what the line
        learned (*optimizer_state*), with no rule left to act on, since its acts are in that state."""
        body = {name: getattr(self, name) for name in RoundClosedRecord.model_fields}
        del body["timestamp"], body["record_type"], body["at_offset"]
        return RoundClosedRecord(**body | {"optimizer_state": optimizer_state, "controller_rule": None})


def line_standing(closes: Mapping[int, RoundClosedRecord]) -> RunStanding | None:
    """The standing *closes* (each round's last) leave, folded to the latest; ``None`` before one."""
    line = [close for _, close in sorted(closes.items())]
    return RunStanding.after(line, outlay=line[-1].outlay) if line else None


# The facts a close states of its round as the round holds them; the close adds its rows' addresses.
_STATED = set(Round.model_fields) - {"optimizer_state", "at_offset", "sheets"}


class WalkRead(FrozenModel):
    """An arm a walk read, on the cells it asked in the order its rows came: a replayed walk reads
    it again off the archive, so the round's later reads of that arm continue the walk they did."""

    individual_id: str
    cells: list[str]
    role: ArmRole


class RoundProposedRecord(CycleRecord):
    """Banked by the bench once per round; replayed on a resume until an entry displaces it (a ``--from``'s, a fork's
    cut)."""

    record_type: Literal["round_proposed"] = "round_proposed"
    round: int
    proposals: list[Proposal]
    walked: OptimizerState
    reads: list[WalkRead]
    # The ruler lines the round opened on: a re-entry draws on them, never on a fold since.
    opened_on: RulerReach
    submitted: bool = False
    command_id: str | None = Field(
        description="The `submit-arms` press these arms answer; null on a proposer's round, and on an answer banked"
        " before a round named its press (unknown)."
    )

    @model_validator(mode="after")
    def _a_press_is_an_answer(self) -> Self:
        if self.command_id is not None and not self.submitted:
            raise ValueError("a round names a press only where the operator's answer is what it banked")
        return self


class ArmRecord(CycleRecord):
    """One arm's transition, LAST wins: proposed, walking, then cut or measured. *fold* is stated only by the
    read that closes a selection (the origin's, which locks the criterion): its rows' fold under what it closed;
    every other line files none, its fold being what its filed lines fold to."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    record_type: Literal["arm"] = "arm"
    round: int
    arm: ArmKey
    state: ArmState
    fold: ArmFold | None

    @model_validator(mode="after")
    def _only_a_concluded_arm_states_a_fold(self) -> Self:
        if self.fold is not None and isinstance(self.state, Proposed | Measuring):
            raise ValueError("an arm states its fold only once concluded")
        return self


# A halt is its `StopReason`, and an outcome the loop decided is a field of the record of its step.
RoundWarningKind = Literal[
    # An L2/L3 reply that never parsed: its refinement is discarded, the prior framing kept.
    "layer_parse_failure",
    # A state panel over its runaway backstop: the items past it never reach the LLM.
    "injection_budget_overrun",
    # A projection that could not write its derived file: the line landed, the file is stale until its next write.
    "derived_file_stale",
    # A stopped walk whose returned cells could not be banked: a resume re-measures them.
    "cells_unbanked",
    # A campaign that could not be read as a line's origin pass banked: every other's was paired with it.
    "origin_unpaired",
]


# `error` = the step produced nothing usable; `warning` = degraded but progressed.
RoundWarningSeverity = Literal["warning", "error"]


class RoundWarningRecord(CycleRecord):
    """A SELF-HEAL the run continued past, mid-round or at its start; never re-add a kind with no emitter."""

    record_type: Literal["round_warning"] = "round_warning"
    kind: RoundWarningKind
    severity: RoundWarningSeverity = "warning"
    message: str
    round: int | None = None
    detail: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def handled(
        cls, kind: RoundWarningKind, fault: BaseException, *, said: str, round: int | None
    ) -> RoundWarningRecord:
        """A fault its step handled, said once as its sentence; never its traceback."""
        sentence, _ = fault_said(fault)
        return cls(
            kind=kind,
            severity="error",
            message=f"{said}: {sentence}",
            round=round,
            detail={"fault": type(fault).__name__},
        )


def stale_file_warning(file: str, offset: int, reason: str) -> RoundWarningRecord:
    return RoundWarningRecord(
        kind="derived_file_stale",
        message=f"{file} could not take line {offset}, so it is stale until its next write: {reason}",
        detail={"file": file, "offset": offset},
    )


class LevelSeriesRecord(CycleRecord):
    """The δ ruler's reading of the line, banked beside each close: the race's instrument and L4's level series, never
    the round's statement, which names no elimination rule (architecture §0). Every standing round is re-read on that
    close's one scale, so the series moves with the clock. A restatement banks none; the next close re-reads every
    round."""

    record_type: Literal["level_series"] = "level_series"
    round: int
    series: LevelSeries
