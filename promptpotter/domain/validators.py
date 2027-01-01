"""An outcome is EVIDENCE, never a control signal: what one costs is decided at the site that raised it."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol, runtime_checkable

from promptpotter.domain.bank import Sample
from promptpotter.domain.failures import RunHealthStop
from promptpotter.domain.scoring import GradedCell, MeasuredCell


@dataclass(frozen=True)
class ValidatorOutcome:
    """No severity: a SOFT report rides the same stream, so the stream alone escalates nothing."""

    validator_id: str
    evidence: dict[str, Any] = field(default_factory=dict)


#: How a stop ends the walk: cut against the arm, or locked in for it; ``broken`` is never an eliminator's.
WalkStop = Literal["broken", "eliminated", "locked_in"]


@dataclass(frozen=True)
class StopSignal:
    """An eliminator's stop; the bench's own is a `RunHealthStop`."""

    check_name: str
    outcome: WalkStop
    check_result: Mapping[str, Any]


@runtime_checkable
class StopRule(Protocol):
    def check(self, results: Sequence[GradedCell]) -> RunHealthStop | None: ...

    def earliest_stop(
        self, results: Sequence[GradedCell], upcoming: Sequence[tuple[Sample, MeasuredCell | None]]
    ) -> int | None:
        """May answer EARLY but never late: the walk launches one cell past it, so a late answer is paid in discarded calls."""
        ...
