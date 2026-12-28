"""Every launch, arm, pass and paid call is one `Opening`: its exit rides the stack that spans its next stretch
(`push`, `push_async_exit`), and `pop_all` hands it on, so no start site spells a release."""

import asyncio
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from types import TracebackType
from typing import Self

from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.run_stop import run_end
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.job import cuts_cycle
from promptpotter.domain.phases import RunPhase, StopReason
from promptpotter.domain.records.box import JobLanded, JobStarted
from promptpotter.domain.records.lineage import CycleSupersededRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.spend import Budget, CeilingMeter, HeldBudget
from promptpotter.infrastructure.llm.spend_book import LiveCycle, SpendBook
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import CycleBusyError, PotterError


@dataclass(eq=False, slots=True)
class Opening:
    """A job's exit, by its id, its one closer where this process holds it (`JobRegistry.holds`): the hold its
    admission filed closes, then the job ENDs with what ended it, every hold under it ending too
    (`holders.py::in_flight`). A raise stamps the cycle its lines name (`JobRegistry.stops`); what that, or the
    withdrawal of a fork its place cut that never STARTed (`withdrawn`), could not do is its ended line's. A refusal its run closed into
    its cycle's stop (`RunEnd.refused`) its runner hands it as *refused*: its ended line's alone, the stop declared
    already."""

    stores: Stores
    job_registry: JobRegistry
    job_id: str
    refused: PotterError | None = None
    undone: list[str] = field(default_factory=list)

    @classmethod
    def of(cls, stores: Stores, job_id: str) -> Self:
        """A job's exit off its lines, in whichever process opens or runs it."""
        job_registry = JobRegistry.attach(stores.jobs_dir)
        job_registry.known(job_id)
        return cls(stores, job_registry, job_id)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, _type: type[BaseException] | None, exc: BaseException | None, _tb: TracebackType | None) -> None:
        # Waiting for its own process, or another's since its adoption: that process ends it.
        if not self.job_registry.holds(self.job_id):
            return
        # Its hold is filed before the line that grants it; one with none (a raise between) its lease drops.
        if (job := self.job_registry.known(self.job_id)).admitted and not job.released:
            self.stores.charges.release(self.job_id)
        # What it could not do never masks *exc*, which its caller re-raises: its ended line says it.
        if exc is not None and job.started_at is None and job.hop is not None and cuts_cycle(job.holder):
            self.withdrawn(job.hop)
        stop = None if exc is None else self.job_registry.stops(self.job_id, exc)
        if exc is not None and stop is not None:
            end = run_end(exc)
            try:
                self.stores.campaigns.declare_stop(
                    stop, RunPhaseRecord.stop(end.reason, cause=end.cause, detail=end.detail), error=end.error
                )
            except Exception as fault:  # noqa: BLE001
                self.undone.append(f"cycle {stop.cycle_id}'s stop was not declared ({fault!r})")
        self.job_registry.release(self.job_id, exc or self.refused, undone="; ".join(self.undone) or None)

    def withdrawn(self, fork: CycleHop) -> None:
        """*fork*, cut and ended before it was taken, deleted while its job still holds it; one the delete keeps stands
        untaken (`untaken_parent`), said on the job's ended line (`undone`)."""
        if _left_behind(self.stores, fork) is not None and untaken_parent(self.stores, fork) is None:
            return
        try:
            with destroying(self.stores, self.job_registry, fork.campaign_id, cycle_id=fork.cycle_id, by=self.job_id):
                deleted, why = self.stores.campaigns.cleanup_stub_fork_if_empty(fork)
        except Exception as fault:  # noqa: BLE001
            deleted, why = False, repr(fault)
        if not deleted:
            self.undone.append(f"the fork {fork.cycle_id} was kept untaken: its withdrawal failed ({why})")

    async def __aenter__(self) -> Self:
        return self.__enter__()

    async def __aexit__(
        self, _type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        """Off the loop: the release waits on the admission gate."""
        await asyncio.to_thread(self.__exit__, _type, exc, tb)

    async def withdraw(self, exc: BaseException) -> None:
        """Its exit on *exc*, where the act that admitted it raised, or its asker left, before any run held it."""
        await self.__aexit__(type(exc), exc, exc.__traceback__)

    def start(self) -> str:
        """THE START of every job past its last refusal, a raise from here no refusal (`JobRegistry.release`): the
        instant its START line stamps, a run's clock (`LaunchClock`). One gone raises."""
        self.job_registry.move(line := JobStarted(job_id=self.job_id, at=utcnow_iso()))
        return line.at

    @property
    def granted(self) -> HeldBudget:
        """What its admission granted it, its share of its campaign's ceiling included, off the line that gave its place."""
        if (granted := self.job_registry.known(self.job_id).granted) is None:
            raise RuntimeError(f"job {self.job_id} is read before its admission granted it")
        return granted


def land_job(
    stores: Stores, job_registry: JobRegistry, job_id: str, hop: CycleHop, share: Budget, part: Budget | None
) -> None:
    """THE LAND of a running launch onto its fork: its claim of the cycle at its *share* and its
    line's *part*, which makes it the cycle's holder, then its job's hop, under the gate its caller holds, so no read
    finds the job on its campaign unshared; then its presses, a pause pressed as it was cut among them."""
    left = job_registry.known(job_id).hop
    assert left is not None, "a run lands from the cycle it holds"
    stores.charges.file_claim(job_id, stores.campaigns.ledger(hop), share, part)
    job_registry.move(JobLanded(job_id=job_id, hop=hop))
    here, onto = stores.campaigns.subject(left).key, stores.campaigns.subject(hop).key
    stores.commands.carry(here, onto, job_id)


def open_spend_book(
    held: HeldBudget, *, stores: Stores, hop: CycleHop | None, meters: CeilingMeter, opened: float, live: bool
) -> SpendBook:
    """On a cycle its share is read live off the cycle's claim, which a reshare moves, and meters
    the cycle's ledger; off one, as admitted, metering its job's hold. Its reserve is its hold's on
    the account, which a set-limits restates. A *live* book reads the cycle's standing axes too."""
    ledger = None if hop is None else stores.campaigns.ledger(hop)
    return SpendBook(
        declared=held.admitted,
        share=held.share if hop is None else LiveCycle(stores.campaigns, hop),
        charges=stores.charges,
        hold_id=held.job_id,
        metered_on=ledger,
        meters=meters,
        opened=opened,
        cycle=LiveCycle(stores.campaigns, hop) if live and hop is not None else None,
    )


@contextmanager
def destroying(
    stores: Stores, job_registry: JobRegistry, campaign_id: str, *, cycle_id: str | None = None, by: str | None = None
) -> Iterator[None]:
    """THE guard of every destroyer (a campaign's archive or delete, a stub's, a refused fork's mint, a landing's torn
    mint): under the admission gate, no cycle it destroys is taken but by the job *by* that destroys it, so no launch
    or pass is admitted between the check and the act. *cycle_id* ``None`` destroys every cycle of *campaign_id*,
    listed under the gate."""
    with job_registry.admission_gate():
        if cycle_id is None:
            refuse_taken_campaign(stores, campaign_id, own_job=by)
        else:
            refuse_taken_cycle(stores, CycleHop(campaign_id=campaign_id, cycle_id=cycle_id), own_job=by)
        yield


def deletable_stubs(stores: Stores, hop: CycleHop) -> list[CycleHop]:
    """What `cleanup-empty-cycles` at *hop* deletes now, the count `/hierarchy` serves and the list
    the command walks alike: its root's stub forks (`CampaignStore.stub_forks`) that no run or pass
    holds (`refuse_taken_cycle`), never an untaken fork, which its tree names (`untaken_parent`). The
    act asks again, under the gate (`destroying`)."""
    free: list[CycleHop] = []
    for stub in stores.campaigns.stub_forks(hop):
        if untaken_parent(stores, stub) is not None:
            continue
        try:
            refuse_taken_cycle(stores, stub)
        except CycleBusyError:
            continue
        free.append(stub)
    return free


def refuse_taken_campaign(stores: Stores, campaign_id: str, *, own_job: str | None = None) -> None:
    for cycle in stores.campaigns.campaign_cycle_dirs(campaign_id):
        refuse_taken_cycle(stores, CycleHop(campaign_id=campaign_id, cycle_id=cycle.name), own_job=own_job)


def refuse_taken_cycle(stores: Stores, hop: CycleHop, *, own_job: str | None = None) -> None:
    """ONE check for launches, passes and destroyers alike, asked under the admission gate: the
    cycle's holder (`holders.py::holder_of`), unless it is the asking job's own (*own_job*)."""
    if (held := stores.campaigns.holder(hop)) is None or held.job.job_id == own_job:
        return
    holder = held.job
    status = RunPhase.SCORING if held.scoring else stores.campaigns.run_state(hop).run_phase
    raise CycleBusyError(
        job_id=holder.job_id,
        status=status.value,
        holder_user=holder.user_id,
        campaign_id=hop.campaign_id,
        cycle_id=hop.cycle_id,
        started_at=holder.started_at,
    )


def supersede_parent(stores: Stores, fork: CycleHop) -> None:
    """A fork's take, its second record: a superseding fork leaves its parent behind, ended where
    nothing ended it; an offshoot's parent, paused by the act that takes the fork (`launching.py::_taken`), stays open."""
    if (parent := _left_behind(stores, fork)) is not None:
        stores.campaigns.append(parent, CycleSupersededRecord(successor_cycle_id=fork.cycle_id))
        # A producer still on the parent declares its own stop.
        if stores.campaigns.holder(parent) is None:
            stores.campaigns.declare_ended(parent, StopReason.REBASED)


def untaken_parent(stores: Stores, hop: CycleHop) -> CycleHop | None:
    """The parent of a superseding fork whose ledger never named it (`CycleFacts.taken_forks`): its launch refused and
    its withdrawal failed, or its process died between the mint and the take. The launch that next runs it takes it."""
    if (parent := _left_behind(stores, hop)) is None:
        return None
    return None if hop.cycle_id in stores.campaigns.state(parent, CycleState.facts).taken_forks else parent


def _left_behind(stores: Stores, hop: CycleHop) -> CycleHop | None:
    """The parent *hop*'s take supersedes (`CycleIndex.supersedes`, the walk's own step back)."""
    index = stores.campaigns.load(hop, moment=None)
    parent_id = None if index is None else index.supersedes
    return None if parent_id is None else CycleHop(campaign_id=hop.campaign_id, cycle_id=parent_id)
