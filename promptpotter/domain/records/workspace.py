"""Records on the WORKSPACE ledger: a deleted cycle's tombstone, a probe's health, an account's events."""

from collections.abc import Iterable
from typing import Annotated, Literal, NamedTuple, Self

from pydantic import Field

from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject
from promptpotter.domain.phases import StopOutcome, stop_reason_outcome
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.run_phase import Ended, Paused, RunPhaseRecord
from promptpotter.domain.strict_model import FrozenModel


class BankedStop(FrozenModel):
    """A cycle's abnormal run stop, banked before the cycle went, worded where it is read; its
    commands are the account log's."""

    # The cycle, below its tombstone's inner-tree chain.
    hop: CycleHop
    state: Annotated[Paused | Ended, Field(discriminator="run_phase")]
    at: str

    @classmethod
    def of(cls, hop: CycleHop, record: CycleRecord) -> Self | None:
        """*record*'s stop as banked, and as the trail reads a standing cycle's: a pause or an end no success ended."""
        match record:
            case RunPhaseRecord(state=Paused() | Ended() as stop) if (
                stop_reason_outcome(stop.stop_reason) is not StopOutcome.SUCCESS
            ):
                return cls(hop=hop, state=stop, at=record.timestamp)
        return None


class TombstoneRecord(CycleRecord):
    """On the WORKSPACE ledger, a destroyer's one commit: deleting a campaign's cycle cannot delete that its run
    stopped. What its sends and replays metered is the account's book's (`store/wallet_store.py::ChargeBook`), filed
    by ledger, which no delete reaches."""

    record_type: Literal["tombstone"] = "tombstone"
    # Its subject's address: a cycle, or a whole campaign (no cycle), in its inner-tree chain.
    campaign_id: str
    cycle_id: str = ""
    inside: CyclePath = ()
    stops: tuple[BankedStop, ...] = ()

    @property
    def subject(self) -> Subject:
        return Subject(self.campaign_id, self.cycle_id, inside=self.inside)

    @classmethod
    def banking(cls, subject: Subject, stops: Iterable[BankedStop], at: str) -> Self:
        """*subject*'s tombstone over its cycles' *stops* (`BankedStop.of`), filed *at*."""
        return cls(
            campaign_id=subject.campaign_id,
            cycle_id=subject.cycle_id,
            inside=subject.inside,
            stops=tuple(stops),
            timestamp=at,
        )


AccountEvent = Literal["uploaded", "request_refused"]


HealthState = Literal["held", "broken", "unverified"]


# Who read a standing: its probe, or the admin bot's poll, whose refusal stands until a poll answers.
HealthReader = Literal["probe", "poll"]


class ProbeReading(NamedTuple):
    """What one read of a health probe answered."""

    state: HealthState
    said: str
    by: HealthReader = "probe"


class HealthRecord(CycleRecord):
    """On the box's own WORKSPACE ledger: a probe's state CHANGED. ``unverified`` never is one."""

    record_type: Literal["health"] = "health"
    probe: str
    state: Literal["held", "broken"]
    said: str
    by: HealthReader = "probe"


class AccountEventRecord(CycleRecord):
    """On the WORKSPACE ledger; ``user_id`` is the acting principal, a delegate's own id in its delegator's tenant."""

    record_type: Literal["account_event"] = "account_event"
    event: AccountEvent
    user_id: str
    # The file an upload was kept as, what a refused request asked and was told.
    subject: str = ""
