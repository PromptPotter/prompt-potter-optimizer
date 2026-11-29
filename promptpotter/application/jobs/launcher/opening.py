"""ONE run's opening, from its admission to its one release: every launch, arm, slotless run and
paid pass is one. It is entered once, where its job is created (`Opening.of`); from there its exit
rides the stack that spans its next stretch (`push`, `push_async_exit`), and `pop_all` hands it on,
so no start site spells a release."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from types import TracebackType
from typing import Self

from promptpotter.application.jobs.holds import hold_moved, release_run
from promptpotter.application.jobs.registry import JobRegistry, launch_interrupted
from promptpotter.application.run_stop import run_end
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fork import ForkDirection
from promptpotter.domain.job import EmbeddedRun, InnerRun, Job, LaunchMove, PaidCall, ScoringPass
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.records.money import Hold
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.spend import Budget, CeilingMeter, HeldBudget
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.llm.spend_book import LiveCycle, SpendBook
from promptpotter.infrastructure.store.session_pointer import cleanup_stub_fork_if_empty
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import CycleBusyError
from promptpotter.shared.identity import acting_principal


@dataclass(eq=False, slots=True)
class Opening:
    """A job's slot, from its admission to its one release. Its exit releases the job with what
    ended it: the raise, or nothing (a run that declared its own stop, a pass that returned), unless the run's
    own process took the job over (`hand_off`). Every hold the job holds closes with it: its hold on
    the account by a `Release`, filed first so a crash before the job's stamp leaves an unreleased
    job the reaper still ends; its claim of a cycle as it reads released. A raise stamps the cycle
    the job writes (`owns`), never an interrupt past the run's boundary (`running_on`), whose pause
    the runner declared; a fork's cut not yet taken is withdrawn, once the job no longer holds it."""

    stores: Stores
    job_registry: JobRegistry
    job: Job
    cut: ForkCut | None = None
    # What its admission granted it, its share of its campaign's ceiling included, which its LAND
    # files on its cycle.
    held: HeldBudget | None = None
    _stamps: CycleHop | None = None
    _running: bool = False
    _handed: bool = False
    _entered: bool = False

    @classmethod
    def of(cls, stores: Stores, job_registry: JobRegistry, job: Job) -> Opening:
        """*job*'s opening, entered: from here its exit is the job's one release."""
        return cls(stores, job_registry, job).__enter__()

    @property
    def job_id(self) -> str:
        return self.job.job_id

    def __enter__(self) -> Self:
        if self._entered:
            raise RuntimeError(f"job {self.job_id}'s opening is entered once")
        self._entered = True
        return self

    def __exit__(
        self,
        _type: type[BaseException] | None,
        exc: BaseException | None,
        _tb: TracebackType | None,
    ) -> None:
        if self._handed:
            return
        held = self.job_registry.get(self.job_id)
        if held is not None and held.admitted and not held.released:
            release_run(self.stores, self.job_id)
        admitted = self.job_registry.release(self.job_id, exc)
        # An interrupt past the boundary is the pause flag's SYNTHETIC one, its pause declared.
        if (
            exc is not None
            and self._stamps is not None
            and not (self._running and launch_interrupted(exc))
        ):
            self._stamp(run_end(exc, admitted=admitted), self._stamps)
        if exc is not None and self.cut is not None:
            self.cut.withdraw(self.stores, self.job_registry, exc)

    async def __aenter__(self) -> Self:
        return self.__enter__()

    async def __aexit__(
        self,
        _type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Off the loop: the release waits on the admission gate."""
        await asyncio.to_thread(self.__exit__, _type, exc, tb)

    async def abandon(self, exc: BaseException) -> None:
        """Its exit on *exc*, where the act that admitted it raised before any run held it."""
        await self.__aexit__(type(exc), exc, exc.__traceback__)

    @property
    def granted(self) -> HeldBudget:
        """What its admission granted it, read only past that admission."""
        if self.held is None:
            raise RuntimeError(f"job {self.job_id} is read before its admission granted it")
        return self.held

    def owns(self, hop: CycleHop | None) -> None:
        """The cycle its job writes from here, which a raise stamps; ``None`` stamps none."""
        self._stamps = hop

    def land(self, hop: CycleHop) -> None:
        """Its job onto the cycle a mint wrote, once its ledger exists and before its campaign is
        listed, or onto a fork's cut, with the share its admission granted (`land_job`)."""
        self.owns(hop)
        land_job(self.stores, self.job_registry, self.job_id, hop, self.granted.share)

    def take_cut(self) -> None:
        """The fork's act on its parent: from here its cut is the parent's line, never withdrawn."""
        if self.cut is None:
            raise RuntimeError(f"job {self.job_id} cut no fork to take")
        self.cut.take(self.stores)
        self.cut = None

    def running_on(self, hop: CycleHop) -> None:
        """Past the run's boundary on *hop*: the runner declares its own stops from here."""
        self.owns(hop)
        self._running = True

    def hand_off(self) -> None:
        """The run's own process holds the job: it releases it there."""
        self._handed = True

    def _stamp(self, end: RunEnd, stamps: CycleHop) -> None:
        # Best-effort — it must never mask the raise.
        try:  # noqa: SIM105
            self.stores.campaigns.declare_stop(
                stamps,
                RunPhaseRecord.stop(end.reason, cause=end.cause, detail=end.detail),
                error=end.error,
            )
        except Exception:  # noqa: BLE001
            pass


def claim_cycle(stores: Stores, hop: CycleHop, job_id: str) -> None:
    """The job's hold on *hop*, on the cycle's ledger, filed where the job first names the cycle:
    it lives and dies with the job (`holders.py::holder_of`)."""
    stores.campaigns.append(hop, Hold.unspent(job_id, Budget(), parent=hop.campaign_id))


def slotless_opening(
    stores: Stores,
    job_registry: JobRegistry,
    holder: EmbeddedRun | InnerRun | PaidCall,
    hop: CycleHop | None,
) -> Opening:
    """THE door with no slot, the declared exemption (an embedded host's run, an inner seat, a
    paid call): its job ASKED and entered, claiming *hop*'s cycle where it names one. Its
    admission is `holds.py`'s."""
    job = job_registry.create(
        user_id=str(stores.identity.user_id),
        principal_id=acting_principal(stores.identity).id,
        workspace=stores.campaigns.workspace,
        hop=hop,
        holder=holder,
    )
    opening = Opening.of(stores, job_registry, job)
    if hop is not None:
        with ExitStack() as refused:
            refused.push(opening)
            claim_cycle(stores, hop, opening.job_id)
            refused.pop_all()
    return opening


def land_job(
    stores: Stores, job_registry: JobRegistry, job_id: str, hop: CycleHop, allotment: Budget
) -> None:
    """THE LAND of a launch onto a cycle it did not open on (a mint's, a fork's cut, a running one
    onto its fork): its job's hop, its share and its claim of the cycle in one write under the
    gate, so no sibling reads the job on its campaign unshared."""
    with job_registry.admission_gate():
        job_registry.move(job_id, LaunchMove.LAND, hop=hop)
        hold_moved(stores, hop, job_id, allotment)


def open_spend_book(
    held: HeldBudget,
    *,
    stores: Stores,
    hop: CycleHop | None,
    meters: CeilingMeter,
    opened: float,
    live: bool,
) -> SpendBook:
    """On a cycle its share is read live off the cycle's record, which a reshare moves, and meters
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
    stores: Stores, job_registry: JobRegistry, campaign_id: str, *, cycle_id: str | None = None
) -> Iterator[None]:
    """THE guard of every destroyer (a campaign's archive or delete, a stub's, a refused fork's
    cut, a landing's torn mint): under the admission gate, no cycle it destroys is taken, so no
    launch or pass is admitted between the check and the act. *cycle_id* ``None`` destroys every
    cycle of *campaign_id*, listed under the gate."""
    with job_registry.admission_gate():
        cycle_ids = (
            [d.name for d in stores.campaigns.campaign_cycle_dirs(campaign_id)]
            if cycle_id is None
            else [cycle_id]
        )
        for one in cycle_ids:
            refuse_taken_cycle(stores, CycleHop(campaign_id=campaign_id, cycle_id=one))
        yield


def deletable_stubs(stores: Stores, hop: CycleHop) -> list[CycleHop]:
    """What `cleanup-empty-cycles` at *hop* deletes now, the count `/hierarchy` serves and the list
    the command walks alike: its root's stub forks (`CampaignStore.stub_forks`) that no run or pass
    holds (`refuse_taken_cycle`). The act asks again, under the gate (`destroying`)."""
    free: list[CycleHop] = []
    for stub in stores.campaigns.stub_forks(hop):
        try:
            refuse_taken_cycle(stores, stub)
        except CycleBusyError:
            continue
        free.append(stub)
    return free


def refuse_taken_cycle(stores: Stores, hop: CycleHop) -> None:
    """ONE check for launches, passes and destroyers alike, asked under the admission gate: the
    cycle's holder (`holders.py::holder_of`)."""
    if (held := stores.campaigns.holder(hop)) is None:
        return
    holder = held.job
    status = (
        RunPhase.SCORING.value
        if holder is not None and isinstance(holder.holder, ScoringPass)
        else stores.campaigns.run_state(hop).run_phase.value
    )
    raise CycleBusyError(
        job_id="unregistered" if holder is None else holder.job_id,
        status=status,
        holder_user="" if holder is None else holder.user_id,
        campaign_id=hop.campaign_id,
        cycle_id=hop.cycle_id,
        started_at=None if holder is None else holder.started_at,
    )


@dataclass(frozen=True, slots=True)
class ForkCut:
    """A fork cut and minted, its parent's line not yet moved: ``take`` is the fork's act on its
    parent, ``withdraw`` deletes a cut whose launch was refused."""

    parent: CycleHop
    child: CycleHop
    direction: ForkDirection

    def take(self, stores: Stores) -> str:
        # An offshoot's parent keeps running, hence the DIRECTION.
        if self.direction is ForkDirection.SUPERSEDE:
            stores.campaigns.mark_superseded(self.parent, self.child.cycle_id)
        return self.child.cycle_id

    def withdraw(self, stores: Stores, job_registry: JobRegistry, refusal: BaseException) -> None:
        # A cleanup fault never masks *refusal*, which its caller re-raises: it rides it as a note.
        child = self.child
        try:
            with destroying(stores, job_registry, child.campaign_id, cycle_id=child.cycle_id):
                cleanup_stub_fork_if_empty(campaign_store=stores.campaigns, hop=child)
        except Exception as fault:  # noqa: BLE001
            refusal.add_note(
                f"the fork's stub cycle {child.cycle_id} was kept: its withdrawal failed ({fault!r})"
            )
