"""What a ledger heard of the provider and the backend: a retried fault, a 429 hold, the round's calls in flight."""

from typing import Annotated, Literal

from pydantic import AfterValidator, computed_field

from promptpotter.domain.backend import BackpressureReading
from promptpotter.domain.paired_reading import level_text
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.strict_model import FrozenModel


class BackendWarningRecord(CycleRecord):
    """An attempt that failed and will be retried: a transport fault or a 5xx, never a 429."""

    record_type: Literal["backend_warning"] = "backend_warning"
    kind: str
    attempt: int
    max_attempts: int
    wait_s: float
    error_class: str | None = None
    status_code: int | None = None
    final: bool = False
    query: Annotated[str, AfterValidator(lambda q: q[:80])] = ""
    detail: Annotated[str, AfterValidator(lambda d: d[:400])] = ""

    @computed_field(description="SERVED: `wait_s` worded.")  # type: ignore[prop-decorator]
    @property
    def wait_s_text(self) -> str:
        return level_text(self.wait_s, "seconds")


class ProviderHoldRecord(CycleRecord):
    """A 429 episode's open or strike, heard by a ledger from its own sends."""

    record_type: Literal["provider_hold"] = "provider_hold"
    sender: str
    scope: str
    strikes: int
    # Epoch: a throttle past it stops the run instead of holding it.
    gives_up_at: float
    reading: BackpressureReading


class ProviderEasedRecord(CycleRecord):
    """The provider answers the sender again: told at once to every ledger that heard the hold."""

    record_type: Literal["provider_eased"] = "provider_eased"
    sender: str
    held_s: float


class FlightWaiting(FrozenModel):
    individual_id: str
    position: int
    since: float


class Flight(FrozenModel):
    """The whole round's calls in flight, so it names no candidate."""

    out: int
    allowed: int
    # Between phases, where none is out or allowed, a dashboard reads the NEXT round's.
    most: int
    # ``None`` where no book bounds them; against a reserve it is the WORST case.
    affordable: int | None = None
    cell_usd: float | None = None
    # The call a DECISION is held on under in-order absorption.
    waiting: FlightWaiting | None = None


NO_FLIGHT = Flight(out=0, allowed=0, most=0)


class FlightRecord(Flight, CycleRecord):
    record_type: Literal["flight"] = "flight"
    round: int
