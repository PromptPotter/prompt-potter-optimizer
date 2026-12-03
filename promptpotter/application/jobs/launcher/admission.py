from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator, Callable, Iterator, Sequence
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager, contextmanager, suppress
from functools import partial
from typing import Any, NamedTuple, NoReturn, Protocol, assert_never

from promptpotter.application.account import account_of
from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.jobs.holds import (
    LaunchAsk,
    admit_arms_money,
    admit_call,
    admit_pass,
    campaign_sends,
    launch_money_refusal,
    next_launch_budget,
)
from promptpotter.application.jobs.launcher.opening import (
    Opening,
    open_spend_book,
    refuse_taken_cycle,
    slotless_opening,
)
from promptpotter.application.jobs.quota import check_launch_quotas, slot_rate
from promptpotter.application.jobs.registry import JobRegistry, launch_interrupted
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.run_phase_control import ProducerHold, close_dead_bench
from promptpotter.domain.bench import PassRefusal
from promptpotter.domain.campaign import (
    Campaign,
    CampaignCycle,
    CampaignRefusedError,
    ceiling_meter,
)
from promptpotter.domain.command_kinds import filable
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.hierarchy import RunAdmission
from promptpotter.domain.job import (
    CallBucket,
    CampaignLaunch,
    EmbeddedRun,
    Job,
    LaunchMove,
    PaidCall,
    ScoringPass,
    SlotHolder,
    launch_campaign,
)
from promptpotter.domain.money_admit import Send
from promptpotter.domain.phases import PauseCause, RunState
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import Budget, CeilingMeter, HeldBudget
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.run_scope import run_scope, scoped
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_READ_ERRORS,
    definition_version,
    resolve_dataset,
)
from promptpotter.infrastructure.store.read_model import derived
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, MachineBusyError, PotterError
from promptpotter.shared.identity import acting_principal
from promptpotter.shared.measurement_context import MeasurementRole


class _DefinitionRead(NamedTuple):
    """The connector a dataset's definition names, read as the mint read it, or why it reads as
    none (``connector`` empty then)."""

    connector: str
    unread: str | None


def _definition_read(stores: Stores, name: str) -> _DefinitionRead:
    """Derived on the definition's stats, so a served read parses it once per edit."""

    def read() -> _DefinitionRead:
        try:
            named = runnable_definition(resolve_dataset(stores, name)).connector
        except DEFINITION_READ_ERRORS as unread:
            return _DefinitionRead("", str(unread))
        return _DefinitionRead(named, None)

    return derived(
        ("definition_read", str(stores.identity.tenant_id), name, stores.research_datasets_root),
        sig=definition_version(stores, name),
        compute=read,
    )


def campaign_refusal(stores: Stores, campaign: Campaign) -> CampaignRefusedError | None:
    """THE campaign's own refusal, a pure read of it and of its dataset's definition (read as the
    mint read it), answered, never raised: admission raises it (`refuse_campaign`), and a served
    can-run answer serves its `refusal` (`bench/line.py::BenchLine.refused`)."""
    if not campaign.active:
        return CampaignRefusedError(
            PassRefusal.NOT_ACTIVE,
            f"campaign {campaign.campaign_id} is {campaign.lifecycle_status}, so nothing runs on "
            "it: restore it, or start a fresh campaign",
        )
    read = _definition_read(stores, campaign.dataset_name)
    if read.unread is not None:
        return CampaignRefusedError(
            PassRefusal.DEFINITION_UNREAD,
            f"campaign {campaign.campaign_id} runs on {campaign.dataset_name}, which reads as no "
            f"definition naming a connector, so nothing ran: {read.unread}",
        )
    if (named := read.connector) != campaign.connector:
        return CampaignRefusedError(
            PassRefusal.CONNECTOR_MOVED,
            f"campaign {campaign.campaign_id} was minted on {campaign.connector}, and "
            f"{campaign.dataset_name} now names {named}, so nothing ran: its measurements are "
            f"{campaign.connector}'s. Point {campaign.dataset_name} back at {campaign.connector}, "
            "or start a fresh campaign on it; this one is preserved.",
        )
    return None


def admitted(stores: Stores, at: CampaignCycle, run: RunState) -> RunAdmission:
    """*run*'s launch half with its reader's kinds joined (the read's own `stores.identity`) and,
    where it offers a launch, the refusal its press meets: its campaign's, then its sends'."""
    refused: PotterError | None = None
    if RunAdmission.launches(run) and (refused := campaign_refusal(stores, at.campaign)) is None:
        declared = next_launch_budget(cycle_config(stores, at).config, stores=stores, at=at)
        refused = launch_money_refusal(stores, declared, campaign_sends(stores, at))
    joined = None if refused is None else Refusal.of(refused)
    return RunAdmission.of(run, launch_refusal=joined, filable=filable(stores.identity))


def refuse_campaign(stores: Stores, campaign: Campaign) -> None:
    """Asked of every run and pass on *campaign* before anything is queued, claimed, probed or
    bound: first under the slot door's gate (`request_jobs`) or, for a hosted resume, at its
    slotless admission (`open_cycle.py::admit`), and again past a queue's wait or a detached run's
    handoff. The inner door asks `campaign_refusal` itself: its refusal is a cell's."""
    if (refused := campaign_refusal(stores, campaign)) is not None:
        raise refused


def request_jobs(
    *,
    stores: Stores,
    job_registry: JobRegistry,
    holder: SlotHolder,
    hop: CycleHop | None = None,
    count: int = 1,
) -> list[Job]:
    """THE slot door of every launch, head-to-head and scoring pass: *count* jobs or none. Only a
    lone ask queues; N asked together never do, so no arm searches while a sibling waits on
    another machine. A rate token is debited per job returned, past every refusal but the queue's."""
    assert count == 1 or hop is None, "jobs asked together mint their cycles"
    # ONE gate: the quota count and the slot count come off the same on-disk jobs.
    with job_registry.admission_gate(launching=True), slot_rate(stores, holder, hop, asked=count):
        # First, under the gate an archive or a delete takes too: a refused campaign's act is
        # queued, claimed and debited nothing; a fork names its campaign before its cycle.
        if (on := launch_campaign(holder, hop)) is not None:
            refuse_campaign(stores, stores.campaigns.campaign(on))
        # A scoring pass is load, never a campaign the concurrent and daily ceilings count.
        if isinstance(holder, CampaignLaunch):
            check_launch_quotas(
                user=account_of(stores),
                stores=stores,
                job_registry=job_registry,
                holder=holder,
                hop=hop,
                launches=count,
            )
        if hop is not None:
            refuse_taken_cycle(stores, hop)
        if count > 1 and not job_registry.has_room(count):
            raise _machine_busy(job_registry)
        jobs = [
            job_registry.request_slot(
                user_id=str(stores.identity.user_id),
                principal_id=acting_principal(stores.identity).id,
                workspace=stores.campaigns.workspace,
                holder=holder,
                hop=hop,
            )
            for _ in range(count)
        ]
        if hop is not None:
            stores.campaigns.file_holder(hop, jobs[0].job_id)
        return jobs


def refuse_as_busy(job_registry: JobRegistry, job: Job) -> NoReturn:
    # A REFUSAL takes its queue entry with it: one left behind starts the run later.
    job_registry.cancel_queued(job.job_id)
    raise _machine_busy(job_registry)


def _machine_busy(job_registry: JobRegistry) -> MachineBusyError:
    oldest = next(iter(job_registry.list_running()), None)
    return MachineBusyError(
        holding="" if oldest is None else oldest.what,
        holder_user="" if oldest is None else oldest.user_id,
        started_at=None if oldest is None else oldest.started_at,
    )


@contextmanager
def admitted_ask(ask: LaunchAsk, opening: Opening) -> Iterator[HeldBudget]:
    """*ask* admitted under the one admission gate, which its caller's stand is a step of: a
    sibling admitted after it reads its claim. Waits on the gate and scans every ledger: off the
    loop."""
    with opening.job_registry.admission_gate():
        opening.held = ask.admit(
            stores=opening.stores, job_registry=opening.job_registry, job=opening.job
        )
        yield opening.held


def admit_arms(
    declared: Sequence[tuple[Budget, tuple[Send, ...]]],
    *,
    stores: Stores,
    job_registry: JobRegistry,
    holder: CampaignLaunch | EmbeddedRun,
) -> list[Opening]:
    """Every arm's opening, each holding what its budget and sends were granted, or none, under
    one gate. An embedded host holds no slot (`opening.py::slotless_opening`)."""
    # Inside the gate, so no admission between reads the arms a refusal takes back.
    with job_registry.admission_gate(launching=True), ExitStack() as refused:
        for opening in (openings := _arm_openings(stores, job_registry, holder, len(declared))):
            refused.push(opening)
        asks = [(o.job, *ask) for o, ask in zip(openings, declared, strict=True)]
        granted = admit_arms_money(asks, stores=stores, job_registry=job_registry)
        for opening, held in zip(openings, granted, strict=True):
            opening.held = held
        refused.pop_all()
    return openings


def _arm_openings(
    stores: Stores, job_registry: JobRegistry, holder: CampaignLaunch | EmbeddedRun, count: int
) -> list[Opening]:
    match holder:
        case CampaignLaunch():
            jobs = request_jobs(
                stores=stores, job_registry=job_registry, holder=holder, count=count
            )
            # A lone arm the door queued: an arm never waits on another machine.
            if jobs[0].queued:
                refuse_as_busy(job_registry, jobs[0])
            return [Opening.of(stores, job_registry, job) for job in jobs]
        case EmbeddedRun():
            return [slotless_opening(stores, job_registry, holder, None) for _ in range(count)]
        case _:
            assert_never(holder)


class Withdrawable(Protocol):
    async def withdraw(self, exc: BaseException) -> None:
        """What an admission took, given back through its own exit, no run having held it."""
        ...


async def admitted_off_loop[W: Withdrawable](admit: Callable[[], W]) -> W:
    """*admit* run off the loop to its end however its asker ends: a cancel landing meanwhile
    waits it out, and what it admitted is withdrawn through its own door before the cancel goes
    on (one that raised gave back on its way out), so no admission is held for an asker gone."""
    admitting = asyncio.ensure_future(asyncio.to_thread(admit))
    try:
        return await asyncio.shield(admitting)
    except asyncio.CancelledError as cancelled:
        await _to_its_end(admitting)
        if admitting.exception() is None:
            withdrawing = asyncio.ensure_future(admitting.result().withdraw(cancelled))
            await _to_its_end(withdrawing)
            if (fault := withdrawing.exception()) is not None:
                cancelled.add_note(f"what its admission held was not given back ({fault!r})")
        raise


async def _to_its_end(act: asyncio.Future[Any]) -> None:
    # A second cancel waits as the first: it would cut the act in half.
    while not act.done():
        with suppress(asyncio.CancelledError):
            await asyncio.wait([act])


class _AdmittedCall(NamedTuple):
    opening: Opening
    book: SpendBook

    async def withdraw(self, exc: BaseException) -> None:
        await self.opening.withdraw(exc)


def _admit_call(stores: Stores, holder: PaidCall, provider: str) -> _AdmittedCall:
    job_registry = JobRegistry.attach(stores.jobs_dir)
    with (
        job_registry.admission_gate(launching=True),
        slot_rate(stores, holder, None, asked=1),
        ExitStack() as refused,
    ):
        refused.push(opening := slotless_opening(stores, job_registry, holder, None))
        book = admit_call(stores, provider, job_registry=job_registry, hold_id=opening.job_id)
        refused.pop_all()
    return _AdmittedCall(opening, book)


@asynccontextmanager
async def paid_call(
    *, stores: Stores, bucket: CallBucket, provider: str
) -> AsyncIterator[SpendBook]:
    """ONE LLM call on *provider*, on no cycle, slotless so a chat turn never queues behind
    campaigns: a job whose hold its sends draw on, closed with it or by its dead producer's reap."""
    # Offloaded: admission globs every cycle ledger.
    opening, book = await admitted_off_loop(
        partial(_admit_call, stores, PaidCall(bucket), provider)
    )
    async with AsyncExitStack() as closing:
        closing.push_async_exit(opening)
        with scoped(account=stores, book=book):
            yield book


class PassStoppedError(ConflictError):
    """A pause reached the pass: what it measured is banked, and a rerun replays it."""

    code = "pass_stopped"


@asynccontextmanager
async def paid_pass(
    *,
    stores: Stores,
    pass_kind: MeasurementRole,
    at: CampaignCycle | None,
    declared: Budget,
    sends: tuple[Send, ...],
    acting: str | None = None,
) -> AsyncIterator[SpendBook]:
    """Never queues: its caller waits on the answer. On a cycle it holds it, so the one pause stops
    it; *acting* is the command it acts for, whose `cancel` stops it too. Opened and closed off
    the loop: both wait on the gate."""
    opened = await admitted_off_loop(
        partial(
            _open_pass,
            stores=stores,
            pass_kind=pass_kind,
            at=at,
            declared=declared,
            sends=sends,
            acting=acting,
        )
    )
    holding, book = opened.holding, opened.book
    taken: tuple[PauseCause, str] | None = None
    try:
        async with opened.closing():
            try:
                with scoped(
                    account=stores,
                    book=book,
                    # The rate-limit and slot waits poll the cycle's pause too, as a loop's do.
                    abort_check=run_scope().abort_check
                    if holding is None
                    else holding.control.pause_requested,
                ):
                    yield book
            except BaseException as exc:
                # Taken only on the stop it made on it, while its job still holds.
                if holding is not None and launch_interrupted(exc):
                    taken = await asyncio.to_thread(holding.control.take_pause)
                raise
    except BaseException:
        if taken is not None:
            raise PassStoppedError(
                f"The {pass_kind} pass stopped: {taken[1]}. Every cell it measured is banked, and "
                "a rerun replays them."
            ) from None
        raise


class _OpenedPass(NamedTuple):
    opening: Opening
    # Its cycle held, where it scores on one.
    holding: ProducerHold | None
    book: SpendBook

    def closing(self) -> AsyncExitStack:
        """Its job's release, then its cycle let go."""
        closing = AsyncExitStack()
        if self.holding is not None:
            closing.push_async_callback(asyncio.to_thread, self.holding.release)
        closing.push_async_exit(self.opening)
        return closing

    async def withdraw(self, exc: BaseException) -> None:
        await self.closing().__aexit__(type(exc), exc, exc.__traceback__)


def _open_pass(
    *,
    stores: Stores,
    pass_kind: MeasurementRole,
    at: CampaignCycle | None,
    declared: Budget,
    sends: tuple[Send, ...],
    acting: str | None,
) -> _OpenedPass:
    job_registry = JobRegistry.attach(stores.jobs_dir)
    (job,) = request_jobs(
        stores=stores,
        job_registry=job_registry,
        holder=ScoringPass(pass_kind),
        hop=None if at is None else at.hop,
    )
    if job.queued:
        refuse_as_busy(job_registry, job)
    opening = Opening.of(stores, job_registry, job)
    holding: ProducerHold | None = None
    with ExitStack() as refused:
        refused.push(opening)
        meters: CeilingMeter = (
            "bill" if at is None else ceiling_meter(at.campaign.declaration.purpose)
        )
        if at is not None:
            holding = ProducerHold(
                stores, at.hop, scoring_pass=True, acting=() if acting is None else (acting,)
            )
            refused.callback(holding.release)
            # What a producer gone since was asked stands no more, as a launch's RUNNING record voids it.
            stores.campaigns.void_inbox(at.hop)
            # The cycle's own file, never a bound ledger: the bracket is scanned there alone.
            close_dead_bench(stores, at.hop)
        held = admit_pass(
            declared, stores=stores, job_registry=job_registry, job=job, at=at, sends=sends
        )
        book = open_spend_book(
            held,
            stores=stores,
            hop=None if at is None else at.hop,
            meters=meters,
            opened=time.monotonic(),
            live=False,
        )
        job_registry.move(job.job_id, LaunchMove.START)
        refused.pop_all()
    return _OpenedPass(opening, holding, book)
