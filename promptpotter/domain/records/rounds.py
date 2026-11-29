"""A round's records: entered, proposed, each arm's transition, its close, and a self-heal it ran past."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal, Self

from pydantic import ConfigDict, Field

from promptpotter.domain.arms import ArmRole, ArmState, Proposal
from promptpotter.domain.l4.proxies import PanelPrecision, panel_precision
from promptpotter.domain.optimizer_state import OptimizerState
from promptpotter.domain.origin_panel import RoundEnding
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pass_kinds import IndividualWalk
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.round import Round, RoundRows, round_walks
from promptpotter.domain.ruler import RulerReach
from promptpotter.domain.run_standing import LineOutlay, RunStanding
from promptpotter.domain.scoring import WalkedCell
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import fault_said


class RoundEnteredRecord(CycleRecord):
    """Entering N displaces N and every later round; ``rewound`` discards their proposals too."""

    record_type: Literal["round_entered"] = "round_entered"
    round: int
    rewound: bool = False
    timestamp: str = Field(default_factory=utcnow_iso)


class RoundClosedRecord(Round, CycleRecord):
    """A round's close, and the run's clock: the last close per round stands and IS the round, its
    rows filed as archive addresses. The run's standing is the line fold's over the chain's closes
    (`cycle_state.py::StandingRounds.standing`). A round closed again is a restatement, which announces nothing: it is the round WHOLE, so a
    repair's restatement makes its ledger the owner of every arm in it."""

    record_type: Literal["round_closed"] = "round_closed"
    optimizer_state: OptimizerState
    # Neither is filed: its rows are addresses, and the fold holding it stamps where it landed.
    at_offset: int | None = Field(default=None, exclude=True)
    sheets: None = Field(default=None, exclude=True)
    # Its arms' rows as archive addresses, in walk order, then its origin-panel rows by individual.
    cells: dict[ArmKey, list[WalkedCell]]
    panel_cells: dict[str, list[WalkedCell]]
    # Each walked cell's position in the bank the cycle drew: a cell carries its key alone.
    positions: dict[str, int]
    outlay: LineOutlay
    # Leading arm against the ORIGIN's rows: a pairing across two rounds of the closing line.
    panel_precision: PanelPrecision | None
    timestamp: str = Field(default_factory=utcnow_iso)

    @classmethod
    def of(
        cls, rr: Round, origin: Round, *, position_of: Mapping[str, int], outlay: LineOutlay
    ) -> Self:
        """*rr*'s close, stamped with the line's *outlay* as it closes; a restatement keeps its
        round's own, never the launch restating it."""
        rows = rr.held_rows
        cells, panel = rows.addresses(), rows.panel_addresses()
        election = rr.election
        leading = (
            None if election is None or election.ending is RoundEnding.ADOPTED else election.leading
        )
        walked = {key for walk in (*cells.values(), *panel.values()) for key, _, _ in walk}
        return cls(
            **{name: getattr(rr, name) for name in _STATED},
            optimizer_state=rr.closed_state,
            cells=cells,
            panel_cells=panel,
            positions={key: position_of[key] for key in walked},
            outlay=outlay,
            panel_precision=None
            if leading is None
            else panel_precision(rr.rows(leading).cells, origin.results.cells),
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
        return round_walks(self.cells, self.panel_cells)

    def restated(self, optimizer_state: OptimizerState) -> RoundClosedRecord:
        """This round as a fork's branch states it on the child's ledger: holding what the line
        learned (*optimizer_state*), with no rule left to act on, since its acts are in that state."""
        body = {name: getattr(self, name) for name in RoundClosedRecord.model_fields}
        del body["timestamp"], body["record_type"], body["at_offset"]
        return RoundClosedRecord(
            **body | {"optimizer_state": optimizer_state, "controller_rule": None}
        )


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
    """Banked by the bench once per round; replayed on a resume unless a digest the round ``consumed`` has moved."""

    record_type: Literal["round_proposed"] = "round_proposed"
    round: int
    consumed: str
    proposals: list[Proposal]
    walked: OptimizerState
    reads: list[WalkRead]
    # The ruler lines the round opened on: a re-entry draws on them, never on a fold since.
    opened_on: RulerReach
    submitted: bool = False
    timestamp: str = Field(default_factory=utcnow_iso)


class ArmRecord(CycleRecord):
    """One arm's transition, LAST wins: proposed, walking, then cut or measured."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    record_type: Literal["arm"] = "arm"
    round: int
    arm: ArmKey
    state: ArmState
    timestamp: str = Field(default_factory=utcnow_iso)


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
    timestamp: str = Field(default_factory=utcnow_iso)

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
        message=f"{file} could not take line {offset}; it is stale until its next write",
        detail={"file": file, "offset": offset, "reason": reason},
    )
