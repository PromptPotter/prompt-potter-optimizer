from typing import TYPE_CHECKING, Literal

from pydantic import Field

from promptpotter.domain.activity import ActivityState
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.strict_model import FrozenModel

# A missing kind is a HOLE, not a filter: the tail still consumes its offset, and the client
# reconnects. ``stream_snapshot`` is synthesized by the ledger tail (``CycleLedgerTail``), on no ledger.
if TYPE_CHECKING:
    ProjectionKind = str
else:
    ProjectionKind = Literal[*RECORDS.registered(), "stream_snapshot"]


class ProjectionEnvelope(FrozenModel):
    """One outbound SSE frame's head. A record frame carries no body: its step is the step window's
    at `sequence`; the served frame adds the snapshot's (`cycle_reads.py::StampedEnvelope`)."""

    kind: ProjectionKind = Field(
        description="Closed-set discriminator; every CycleRecord record_type, plus stream_snapshot."
    )
    cycle_id: str = Field(
        description="Target cycle the frame describes; redundant with the channel address but stamped per-frame for fan-in demux."
    )
    sequence: int | None = Field(
        ge=0,
        description="The offset of the last ledger line the frame stands on: a record frame's own, a stream_snapshot's the head it read; null where the ledger holds no line.",
    )
    landing: str = Field(
        description="The landing the root stood under when this frame was read: a landing may rewrite any ledger, so a `sequence` is valid within one."
    )
    activity: ActivityState = Field(
        description="The run's current state as of this frame — what it is doing and what still holds. Whole on every frame, so a client renders the newest one and folds nothing."
    )
