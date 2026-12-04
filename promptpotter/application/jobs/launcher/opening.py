"""Every launch, arm, slotless run and paid pass is one `Opening`: its exit rides the stack that spans its next stretch
(`push`, `push_async_exit`), and `pop_all` hands it on, so no start site spells a release."""

import asyncio
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from types import TracebackType
from typing import Self

from promptpotter.application.jobs.registry import JobRegistry, launch_interrupted
from promptpotter.application.run_stop import run_end
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.fork import ForkDirection
from promptpotter.domain.job import EmbeddedRun, InnerRun, Job, LaunchMove, PaidCall, ScoringPass
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.phases import RunPhase, StopReason
from promptpotter.domain.records.lineage import CycleSupersededRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.spend import Budget, CeilingMeter, HeldBudget
from promptpotter.infrastructure.llm.spend_book import LiveCycle, SpendBook
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import CycleBusyError
from promptpotter.shared.identity import acting_principal


@dataclass(eq=False, slots=True)
class Opening:
    """Its exit releases the job with what ended it, unless the run's own process took the job over
    (`hand_off`); every hold the job holds ends with it (`holders.py::in_flight`). A raise stamps the
    cycle the job writes (`owns`), never an interrupt past the run's boundary (`running_on`), whose
    pause the runner declared; a fork it minted and has not taken is withdrawn."""

    stores: Stores
    job_registry: JobRegistry
    job: Job
    # The fork its stand minted, untaken until `take_fork`.
    fork: CycleHop | None = None
    # What its admission granted it, its share of its campaign's ceiling included.
    held: HeldBudget | None = None
    # An admission decided on no cycle on disk, filed at its LAND on the cycle its stand cuts or its open mints
    # (`admission.py::land_admitted`).
    ask: LaunchAsk | None = None
    _stamps: CycleHop | None = None
    _running: bool = False
    _handed: bool = False

    @property
    def job_id(self) -> str:
        return self.job.job_id

    def __enter__(self) -> Self:
        return self

    def __exit__(self, _type: type[BaseException] | None, exc: BaseException | None, _tb: TracebackType | None) -> None:
        if self._handed:
            return
        release_run(self.stores, self.job_id)
        # A raise before admission is its job's refused file alone; an interrupt past the boundary
        # is the pause flag's SYNTHETIC one, its pause declared.
        if (
            self.job_registry.release(self.job_id, exc)
            and exc is not None
            and self._stamps is not None
            and not (self._running and launch_interrupted(exc))
        ):
            end = run_end(exc)
            # A stamp fault never masks *exc*, which its caller re-raises: it rides it as a note.
            try:
                self.stores.campaigns.declare_stop(
                    self._stamps, RunPhaseRecord.stop(end.reason, cause=end.cause, detail=end.detail), error=end.error
                )
            except Exception as fault:  # noqa: BLE001
                exc.add_note(f"cycle {self._stamps.cycle_id}'s stop was not declared ({fault!r})")
        if exc is not None and self.fork is not None:
            withdraw_fork(self.stores, self.job_registry, self.fork, exc)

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

    @property
    def granted(self) -> HeldBudget:
        if self.held is None:
            raise RuntimeError(f"job {self.job_id} is read before its admission granted it")
        return self.held

    def owns(self, hop: CycleHop | None) -> None:
        """The cycle its job writes from here, which a raise stamps; ``None`` stamps none."""
        self._stamps = hop

    def take_fork(self) -> None:
        """The fork's act on its parent: from here the fork stands, never withdrawn."""
        if self.fork is None:
            raise RuntimeError(f"job {self.job_id} minted no fork to take")
        supersede_parent(self.stores, self.fork)
        self.fork = None

    def running_on(self, hop: CycleHop) -> None:
        """Past the run's boundary on *hop*: the runner declares its own stops from here."""
        self.owns(hop)
        self._running = True

    def hand_off(self) -> None:
        """The run's own process holds the job: it releases it there."""
        self._handed = True


def release_run(stores: Stores, hold_id: str) -> None:
    """The job's hold closes once, at its line's end or its job's release, as the job files its own
    end; a job that dies first holds nothing all the same (`ChargeBook.money`)."""
    if hold_id in stores.charges.money().open:
        stores.charges.release(hold_id)


def slotless_opening(
    stores: Stores, job_registry: JobRegistry, holder: EmbeddedRun | InnerRun | PaidCall, hop: CycleHop | None
) -> Opening:
    """THE door with no slot, the declared exemption (an embedded host's run, an inner seat, a paid call): its job ASKED
    and entered, claiming *hop*'s cycle where it names one. Its admission is `admission.py::admit_money`'s."""
    job = job_registry.create(
        user_id=str(stores.identity.user_id),
        principal_id=acting_principal(stores.identity).id,
        workspace=stores.campaigns.workspace,
        hop=hop,
        holder=holder,
    )
    opening = Opening(stores, job_registry, job)
    if hop is not None:
        with ExitStack() as refused:
            refused.push(opening)
            # Its claim, unshared until its admission shares it, takes the cycle (`holders.py::holder_of`).
            stores.charges.file(stores.campaigns.cycle_claim(hop, opening.job_id, Budget()))
            refused.pop_all()
    return opening


def land_job(stores: Stores, job_registry: JobRegistry, job_id: str, hop: CycleHop, share: Budget) -> None:
    """THE LAND of a running launch onto its fork: its job's hop and its claim of the cycle at its
    *share*, which makes it the cycle's holder, under the gate its caller holds, so no sibling reads
    the job on its campaign unshared."""
    job_registry.move(job_id, LaunchMove.LAND, hop=hop)
    stores.charges.file(stores.campaigns.cycle_claim(hop, job_id, share))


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
    stores: Stores, job_registry: JobRegistry, campaign_id: str, *, cycle_id: str | None = None
) -> Iterator[None]:
    """THE guard of every destroyer (a campaign's archive or delete, a stub's, a refused fork's mint, a landing's torn
    mint): under the admission gate, no cycle it destroys is taken, so no launch or pass is admitted between the check
    and the act. *cycle_id* ``None`` destroys every cycle of *campaign_id*, listed under the gate."""
    with job_registry.admission_gate():
        cycle_ids = (
            [d.name for d in stores.campaigns.campaign_cycle_dirs(campaign_id)] if cycle_id is None else [cycle_id]
        )
        for one in cycle_ids:
            refuse_taken_cycle(stores, CycleHop(campaign_id=campaign_id, cycle_id=one))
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
        job_id=None if holder is None else holder.job_id,
        status=status,
        holder_user=None if holder is None else holder.user_id,
        campaign_id=hop.campaign_id,
        cycle_id=hop.cycle_id,
        started_at=None if holder is None else holder.started_at,
    )


def supersede_parent(stores: Stores, fork: CycleHop) -> None:
    """A fork's take, its second record: a superseding fork leaves its parent behind, ended where
    nothing ended it; an offshoot's parent keeps running, so its mint is the whole fork."""
    if (parent := _left_behind(stores, fork)) is not None:
        stores.campaigns.append(parent, CycleSupersededRecord(successor_cycle_id=fork.cycle_id))
        stores.campaigns.declare_ended(parent, StopReason.REBASED)


def untaken_fork(stores: Stores, hop: CycleHop) -> bool:
    """A superseding fork its parent's ledger never named (`CycleFacts.taken_forks`): its launch
    refused and its withdrawal failed, or its process died between the mint and the take."""
    parent = _left_behind(stores, hop)
    return parent is not None and hop.cycle_id not in stores.campaigns.read(parent, CYCLE_FACTS).taken_forks


def _left_behind(stores: Stores, hop: CycleHop) -> CycleHop | None:
    """The parent *hop*'s take supersedes, as its mint names it; none for an offshoot, a root, or a
    cut from another tree."""
    index = stores.campaigns.load(hop, moment=None)
    if index is None or index.fork is None or index.fork.direction is not ForkDirection.SUPERSEDE:
        return None
    parent_id = index.parent_cycle_id
    return None if parent_id is None else CycleHop(campaign_id=hop.campaign_id, cycle_id=parent_id)


def withdraw_fork(stores: Stores, job_registry: JobRegistry, fork: CycleHop, refusal: BaseException) -> None:
    """A refused fork is deleted; one its delete keeps stands untaken (`untaken_fork`). The fault
    never masks *refusal*, which its caller re-raises: it rides it as a note."""
    try:
        with destroying(stores, job_registry, fork.campaign_id, cycle_id=fork.cycle_id):
            stores.campaigns.cleanup_stub_fork_if_empty(fork)
    except Exception as fault:  # noqa: BLE001
        refusal.add_note(f"the fork {fork.cycle_id} was kept untaken: its withdrawal failed ({fault!r})")
