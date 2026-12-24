"""Every launch, arm, pass and paid call is one `Opening`: its exit rides the stack that spans its next stretch
(`push`, `push_async_exit`), and `pop_all` hands it on, so no start site spells a release."""

import asyncio
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from types import TracebackType
from typing import Self

from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.run_stop import run_end
from promptpotter.domain.command_events import PressesCarried
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.job import LaunchMove
from promptpotter.domain.phases import RunPhase, StopReason
from promptpotter.domain.records.lineage import CycleSupersededRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.spend import Budget, CeilingMeter, HeldBudget
from promptpotter.infrastructure.llm.spend_book import LiveCycle, SpendBook
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import CycleBusyError, PotterError


@dataclass(eq=False, slots=True)
class Opening:
    """A job's exit, by its id, its one closer where this process holds it (`JobRegistry.holds`): the hold its
    admission filed closes, then the job ENDs with what ended it, every hold under it ending too
    (`holders.py::in_flight`). A raise stamps the cycle its lines name (`JobRegistry.stops`); a fork it cut and has
    not taken is withdrawn by the scope that cut it (`withdrawn`); what either could not do is its ended line's. A
    refusal its run closed into its cycle's stop (`RunEnd.refused`) its runner hands it as *refused*: its ended line's
    alone, the stop declared already."""

    stores: Stores
    job_registry: JobRegistry
    job_id: str
    refused: PotterError | None = None

    @classmethod
    def of(cls, stores: Stores, job_id: str) -> Self:
        """A job's exit off its lines, in whichever process opens or runs it."""
        job_registry = JobRegistry.attach(stores.jobs_dir)
        job_registry.known(job_id)
        return cls(stores, job_registry, job_id)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, _type: type[BaseException] | None, exc: BaseException | None, _tb: TracebackType | None) -> None:
        self._end(exc)

    def withdrawn(self, fork: CycleHop, exc: BaseException) -> None:
        """Its exit on *exc* from the scope that cut *fork* and has not taken it: the fork deleted first, while its job
        still holds it, a fork its delete kept said on its ended line."""
        self._end(exc, withdraw_fork(self.stores, self.job_registry, fork, by=self.job_id))

    def _end(self, exc: BaseException | None, kept: str | None = None) -> None:
        # Queued for its own process, or another's since its claim or adoption: that process ends it.
        if not self.job_registry.holds(self.job_id):
            return
        # Its hold is filed with its ADMIT line; one with none (a raise between) its lease drops (`ChargeBook.money`).
        if (job := self.job_registry.known(self.job_id)).admitted and not job.released:
            self.stores.charges.release(self.job_id)
        # What it could not do never masks *exc*, which its caller re-raises: its ended line says it.
        undone = [] if kept is None else [kept]
        stop = None if exc is None else self.job_registry.stops(self.job_id, exc)
        if exc is not None and stop is not None:
            end = run_end(exc)
            try:
                self.stores.campaigns.declare_stop(
                    stop, RunPhaseRecord.stop(end.reason, cause=end.cause, detail=end.detail), error=end.error
                )
            except Exception as fault:  # noqa: BLE001
                undone.append(f"cycle {stop.cycle_id}'s stop was not declared ({fault!r})")
        self.job_registry.release(self.job_id, exc or self.refused, undone="; ".join(undone) or None)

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
        if (job := self.job_registry.move(self.job_id, LaunchMove.START)) is None or job.started_at is None:
            raise RuntimeError(f"job {self.job_id} is gone before its START")
        return job.started_at

    @property
    def granted(self) -> HeldBudget:
        """What its admission granted it, its share of its campaign's ceiling included, off its ADMIT or LAND line."""
        if (granted := self.job_registry.known(self.job_id).granted) is None:
            raise RuntimeError(f"job {self.job_id} is read before its admission granted it")
        return granted


def land_job(stores: Stores, job_registry: JobRegistry, job_id: str, hop: CycleHop, share: Budget) -> None:
    """THE LAND of a running launch onto its fork: its job's hop and its claim of the cycle at its
    *share*, which makes it the cycle's holder, under the gate its caller holds, so no sibling reads
    the job on its campaign unshared; then its presses, a pause pressed as it was cut among them."""
    left = job_registry.known(job_id).hop
    assert left is not None, "a run lands from the cycle it holds"
    job_registry.move(job_id, LaunchMove.LAND, hop=hop)
    stores.charges.file_claim(job_id, stores.campaigns.ledger(hop), share)
    here, onto = stores.campaigns.subject(left).key, stores.campaigns.subject(hop).key
    stores.commands.append(PressesCarried(subject=here, onto=onto, hold=job_id))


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
        headroom=Budget(),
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
        cycle_ids = (
            [d.name for d in stores.campaigns.campaign_cycle_dirs(campaign_id)] if cycle_id is None else [cycle_id]
        )
        for one in cycle_ids:
            refuse_taken_cycle(stores, CycleHop(campaign_id=campaign_id, cycle_id=one), own_job=by)
        yield


def deletable_stubs(stores: Stores, hop: CycleHop) -> list[CycleHop]:
    """What `cleanup-empty-cycles` at *hop* deletes now, the count `/hierarchy` serves and the list
    the command walks alike: its root's stub forks (`CampaignStore.stub_forks`) that no run or pass
    holds (`refuse_taken_cycle`), never an untaken fork, which its tree names (`untaken_fork`). The
    act asks again, under the gate (`destroying`)."""
    free: list[CycleHop] = []
    for stub in stores.campaigns.stub_forks(hop):
        if untaken_fork(stores, stub):
            continue
        try:
            refuse_taken_cycle(stores, stub)
        except CycleBusyError:
            continue
        free.append(stub)
    return free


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
    nothing ended it; an offshoot's parent keeps running, so its mint is the whole fork."""
    if (parent := _left_behind(stores, fork)) is not None:
        stores.campaigns.append(parent, CycleSupersededRecord(successor_cycle_id=fork.cycle_id))
        # A producer still on the parent declares its own stop.
        if stores.campaigns.holder(parent) is None:
            stores.campaigns.declare_ended(parent, StopReason.REBASED)


def untaken_fork(stores: Stores, hop: CycleHop) -> bool:
    """A superseding fork its parent's ledger never named (`CycleFacts.taken_forks`): its launch
    refused and its withdrawal failed, or its process died between the mint and the take."""
    parent = _left_behind(stores, hop)
    return parent is not None and hop.cycle_id not in stores.campaigns.read(parent, CYCLE_FACTS).taken_forks


def _left_behind(stores: Stores, hop: CycleHop) -> CycleHop | None:
    """The parent *hop*'s take supersedes (`CycleIndex.supersedes`, the walk's own step back)."""
    index = stores.campaigns.load(hop, moment=None)
    parent_id = None if index is None else index.supersedes
    return None if parent_id is None else CycleHop(campaign_id=hop.campaign_id, cycle_id=parent_id)


def withdraw_fork(stores: Stores, job_registry: JobRegistry, fork: CycleHop, *, by: str) -> str | None:
    """A refused fork is deleted by the job that cut it (*by*, its holder still); one its delete keeps stands untaken
    (`untaken_fork`), answered in the words its job's ended line files (`JobEnded.undone`)."""
    try:
        with destroying(stores, job_registry, fork.campaign_id, cycle_id=fork.cycle_id, by=by):
            deleted, kept = stores.campaigns.cleanup_stub_fork_if_empty(fork)
    except Exception as fault:  # noqa: BLE001
        deleted, kept = False, repr(fault)
    return None if deleted else f"the fork {fork.cycle_id} was kept untaken: its withdrawal failed ({kept})"
