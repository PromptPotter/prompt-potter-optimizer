"""A decision the loop took, banked with what its replay reads: one kind per package taking it."""

import abc
from typing import TYPE_CHECKING, Any, Literal, NamedTuple

from pydantic import SerializeAsAny, model_validator

from promptpotter.domain.optimizer_state import STATE_KINDS, StatePart
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records import CycleRecord

if TYPE_CHECKING:
    from promptpotter.domain.round import Round


class DecisionInputs(StatePart, kind=None):
    """One kind of decision, declared in the package taking it: everything its writer banks and its replay reads."""


class ReplayContext(NamedTuple):
    """The round a decision was taken in, beside its cycle's whole line (each round regraded as `round_data` is),
    which a text over a selection the round does not hold reads (`initial`, `round.py::initial_rows`, made by the
    nodes *made_initial* names: `ManifestSelection.initial_sources`)."""

    round_data: Round
    decisions: list[DecisionRecord]
    line: tuple[Round, ...]
    made_initial: frozenset[str]


class Replayed(DecisionInputs, kind=None):
    """A kind a resume re-derives off the round's rows, by the rule its live call ran: PURE over
    ``ReplayContext``; a kind whose inputs are no ``Replayed`` is archived and never compared."""

    @abc.abstractmethod
    def replay(self, ctx: ReplayContext) -> Any: ...

    def stands_on(self, outcome: object) -> str | None:  # noqa: ARG002 -- a kind deciding an arm reads it
        """The arm the round ends on where *outcome* decides it; a kind deciding no such arm names none."""
        return None


class DecisionRecord(CycleRecord):
    """``inputs`` + ``outcome`` drive divergence; parsed by kind, so a record its writer never writes refuses at the read."""

    record_type: Literal["decision"] = "decision"
    kind: str
    # The manifest node whose member took the decision; ``None`` for the bench's own.
    node: str | None = None
    inputs: SerializeAsAny[DecisionInputs]
    outcome: Any = None
    round: int | None = None

    @model_validator(mode="before")
    @classmethod
    def _read_by_kind(cls, raw: object) -> object:
        if not isinstance(raw, dict):
            return raw
        inputs = STATE_KINDS.parse(raw["kind"], raw["inputs"])
        if not isinstance(inputs, DecisionInputs):
            raise ValueError(f"{raw['kind']!r} is a state kind, never a decision's")
        return {**raw, "inputs": inputs}


def decision(inputs: DecisionInputs, outcome: Any, *, node: str | None, round: int | None = None) -> DecisionRecord:
    """What *inputs* decided, filed where its caller keeps it: the cycle's pending decisions or the
    run's ledger."""
    return DecisionRecord(kind=inputs.kind, node=node, inputs=inputs, outcome=outcome, round=round)


class PanelCoverage(DecisionInputs, kind="panel_coverage"):
    # Every arm of the round's panel, holed or not.
    holes_by_arm: dict[ArmKey, int]


class PanelGatePass(DecisionInputs, kind="panel_gate_pass"):
    """A round elected past the cells no re-walk can fill, on the launch that resumed its halt."""

    elects_on: str
    # Each holed arm's cells by sample key, and the part each lacks: the elected one where it lacks that.
    ungraded: dict[ArmKey, dict[str, str]]
    said: str


class OriginGatePass(DecisionInputs, kind="origin_gate_pass"):
    """The operator's pass past the origin the gate stopped: round 0's, standing while it does."""

    by: str
