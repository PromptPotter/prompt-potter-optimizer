import asyncio
import math
import time
from collections.abc import AsyncIterator, Callable, Iterable, Sequence
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager, suppress
from functools import cmp_to_key, partial, reduce
from types import TracebackType
from typing import Any, NoReturn, Self

from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.jobs.launcher.opening import Opening, open_spend_book, refuse_taken_cycle
from promptpotter.application.jobs.quota import check_launch_quotas, slot_rate
from promptpotter.application.jobs.registry import JobRegistry, launch_interrupted
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import cycle_config, draft_source, source_config
from promptpotter.application.run_phase_control import RunBoundary, close_dead_bench
from promptpotter.connectors import CONNECTORS
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign import Campaign, CampaignCycle, CampaignRefusedError, ceiling_meter
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.checkin_draft import DraftFile
from promptpotter.domain.command_kinds import filable
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.hierarchy import RunAdmission
from promptpotter.domain.job import (
    CallBucket,
    CampaignLaunch,
    Job,
    JobHolder,
    LaunchCommand,
    LaunchMove,
    LaunchState,
    PaidCall,
    ScoringPass,
    launch_campaign,
)
from promptpotter.domain.money_admit import (
    AccountWallet,
    BackendCells,
    CampaignShare,
    Landed,
    LaunchAsk,
    Launching,
    Send,
    Spawned,
    admit,
    admitting_before,
    ceiling_refusal,
    clamped,
    declare_run_budget,
    job_hold,
    launch_contended,
    launch_refusal,
    reshare,
    sends_draw_coupon,
    wallet_on,
)
from promptpotter.domain.money_fold import Money
from promptpotter.domain.phases import PauseCause, RunState
from promptpotter.domain.records.money import Hold, StandingBudgetRecord
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.spend import (
    CYCLE_AXES,
    MONEY_AXES,
    NOTHING,
    Amount,
    Budget,
    CeilingMeter,
    HeldBudget,
    draws_coupon,
)
from promptpotter.infrastructure.llm.spend_book import SpendBook, draws_on
from promptpotter.infrastructure.llm.wallet import cells_paid_by, coupon_terms, paying_key, provider_send
from promptpotter.infrastructure.run_scope import held, run_scope, scoped
from promptpotter.infrastructure.store.campaign_store import CAMPAIGN_UNREAD
from promptpotter.infrastructure.store.dataset_access import DEFINITION_READ_ERRORS, definition_files, resolve_dataset
from promptpotter.infrastructure.store.read_model import derived
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, DatasetAccessError, NotFoundError, PotterError
from promptpotter.shared.identity import acting_principal
from promptpotter.shared.measurement_context import MeasurementRole


def _definition_read(stores: Stores, name: str) -> tuple[str, str | None]:
    """The connector a dataset's definition names, read as the mint read it, or why it reads as none (the connector
    empty then); derived on the definition's stats, so a served read parses it once per edit."""

    def read() -> tuple[str, str | None]:
        try:
            return runnable_definition(resolve_dataset(stores.dataset_roots, name)).connector, None
        except DEFINITION_READ_ERRORS as unread:
            return "", str(unread)

    try:
        files = definition_files(resolve_dataset(stores.dataset_roots, name))
    except DatasetAccessError as unread:
        return "", str(unread)
    return derived(("definition_read", *files), of=files, compute=read)


def campaign_refusal(stores: Stores, campaign: Campaign) -> CampaignRefusedError | None:
    """THE campaign's own refusal, a pure read of it and of its dataset's definition (read as the
    mint read it), answered, never raised: admission raises it (`refuse_campaign`), and a served
    can-run answer serves its `refusal` (`bench/line.py::BenchLine.refused`)."""
    if not campaign.active:
        restored = "restore it, or " if campaign.lifecycle_status == "archived" else ""
        return CampaignRefusedError(
            "campaign_not_active",
            f"campaign {campaign.campaign_id} is {campaign.lifecycle_status}, so nothing runs on "
            f"it: {restored}start a fresh campaign",
        )
    named, unread = _definition_read(stores, campaign.dataset_name)
    if unread is not None:
        return CampaignRefusedError(
            "definition_unread",
            f"campaign {campaign.campaign_id} runs on {campaign.dataset_name}, which reads as no "
            f"definition naming a connector, so nothing ran: {unread}",
        )
    if named != campaign.connector:
        return CampaignRefusedError(
            "connector_moved",
            f"campaign {campaign.campaign_id} was minted on {campaign.connector}, and "
            f"{campaign.dataset_name} now names {named}, so nothing ran: its measurements are "
            f"{campaign.connector}'s. Point {campaign.dataset_name} back at {campaign.connector}, "
            "or start a fresh campaign on it; this one is preserved.",
        )
    return None


def cycle_launch_refusal(stores: Stores, at: CampaignCycle, requested: Budget) -> PotterError | None:
    """THE refusal a launch of *at* asking *requested* meets at its ask, answered, never raised: its campaign's, one its
    evaluator or its optimizer raises with it, then its money's (`ask_refusal`). Its handler raises it (`launching.py::_start_refused`), its offer serves it."""
    if (refused := campaign_refusal(stores, at.campaign)) is not None:
        return refused
    try:
        declared = next_launch_budget(cycle_config(stores, at).config, stores=stores, at=at, requested=requested)
        ask = LaunchAsk(at, at.campaign, declared, campaign_sends(stores, at))
    except CAMPAIGN_UNREAD as unread:
        return unread
    return ask_refusal(stores, ask)


def ask_refusal(stores: Stores, *asks: LaunchAsk) -> PotterError | None:
    """THE money refusal of the launches *asks* asks together, answered before any holds a slot, each on what the ones
    before it leave: a start's, a fork's, a draft's, raised by its handler and served by its preview. One on a campaign is
    asked alone: of its wallet past what the campaign spent, then of the campaign's ceiling, as `admit` reads both."""
    (money, running), tier = _account_read(stores, JobRegistry.attach(stores.jobs_dir)), tier_ceiling(stores)
    share = next(
        (campaign_share(stores, ask.campaign, running, money) for ask in asks if ask.campaign is not None), None
    )
    terms, on = coupon_terms(host=stores.identity.host), None if share is None else share.directory
    wallet = wallet_on(money, terms, running, excluding=None, campaign=on)
    for ask in asks:
        declared, _ = declare_run_budget(ask.declared, armed=ask.armed, requested=ask.requested)
        if (refused := launch_refusal(wallet, declared, ask.sends, tier=tier, refusing=None)) is not None:
            return refused
        if share is not None and (full := ceiling_refusal(money, share, declared, ask.sends, tier=tier)) is not None:
            return full
        wallet = wallet.past(declared, ask.sends, tier=tier)
    return None


def admitted(stores: Stores, at: CampaignCycle, run: RunState) -> RunAdmission:
    """*run*'s launch half with its reader's kinds joined (the read's own `stores.identity`) and,
    where it offers a launch, the refusal its press meets (`cycle_launch_refusal`, asking no budget)."""
    refused = cycle_launch_refusal(stores, at, NO_REQUEST) if RunAdmission.launches(run) else None
    joined = None if refused is None else Refusal.of(refused)
    return RunAdmission.of(run, launch_refusal=joined, filable=filable(stores.identity))


def refuse_campaign(stores: Stores, campaign: Campaign) -> None:
    """Asked of every run and pass on *campaign* before anything is queued, claimed, probed or
    bound: first under the slot door's gate (`request_jobs`), and again past a queue's wait or a
    detached run's handoff. The inner door asks `campaign_refusal` itself: its refusal is a cell's."""
    if (refused := campaign_refusal(stores, campaign)) is not None:
        raise refused


class Asked(list[Opening]):
    """The jobs one ask opened, withdrawn together: what an asker cancelled mid-admission gives back
    (`admitted_off_loop`), and what a refusal past their slots takes back. *jobs* is the ask's answer, each
    job as asked: whether it queued decides whether this process holds its run."""

    def __init__(self, openings: Iterable[Opening] = (), jobs: Iterable[Job] = ()) -> None:
        super().__init__(openings)
        self.jobs = tuple(jobs)

    @classmethod
    def of(cls, stores: Stores, job_registry: JobRegistry, jobs: Sequence[Job]) -> Self:
        return cls((Opening(stores, job_registry, job.job_id) for job in jobs), jobs)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        with ExitStack() as every:
            for opening in self:
                every.push(opening)
            every.__exit__(kind, exc, tb)

    async def withdraw(self, exc: BaseException) -> None:
        """A queued job's place first: once its ask is filed its exit is its own process's, never this one's."""
        for opening, job in zip(self, self.jobs, strict=False):
            if job.queued:
                await asyncio.to_thread(opening.job_registry.cancel_queued, job.job_id)
        await asyncio.to_thread(self.__exit__, type(exc), exc, exc.__traceback__)


def request_jobs(
    *,
    stores: Stores,
    job_registry: JobRegistry,
    holder: JobHolder | Sequence[CampaignLaunch],
    hop: CycleHop | None = None,
    command: LaunchCommand | None = None,
    asks: Sequence[LaunchAsk] = (),
) -> Asked:
    """THE door of every job, whatever its slot (`Job.holds_slot`): one job per *holder* (a comparison's roots, each
    naming its label) or none, each its `Opening`. Only a lone ask on the machine's slot with no *asks* queues; N asked
    together never do, so no root searches while a sibling waits on another machine. *asks*, one per job, are admitted
    here, under the same gate (`admit_job`); a paid call files its hold here. A rate token is debited per job
    returned, past every refusal but the queue's."""
    holders = holder if isinstance(holder, Sequence) else (holder,)
    assert len(holders) == 1 or hop is None, "jobs asked together mint their cycles"
    assert not asks or len(asks) == len(holders), "each job asked with its money is asked its own"
    assert len({one.slot for one in holders}) == 1, "jobs asked together run on one slot"
    holder = holders[0]
    # Before the gate, which waits on no account's age (`admit_alone`).
    stores.charges.ready()
    # ONE gate: the quota count, the slot count and the money come off the same on-disk jobs and book. An L4 seat is
    # its admitted outer run's work, so it waits its turn: refused, it is a hole that stops the run.
    with job_registry.admission_gate(launching=holder.slot != "spawner"), ExitStack() as refused:
        asked = Asked.of(stores, job_registry, _slots(stores, job_registry, holders, hop, command))
        # A job asked with its money never waits on another machine.
        if (asks or isinstance(holder, PaidCall)) and asked.jobs[0].queued:
            refuse_as_busy(job_registry, asked.jobs[0])
        refused.push(asked)
        # In the order a wallet read ranks its siblings (`money_admit.py::admitting_before`): a job admitted before an
        # earlier-ranked one still asked would read it contending.
        for _, opening, ask in sorted(zip(asked.jobs, asked, asks, strict=False), key=cmp_to_key(_ranked)):
            admit_job(ask, opening)
        if isinstance(holder, PaidCall):
            # Unbounded: it holds what its calls out hold (`Money.held_back`).
            stores.charges.file(job_hold(asked[0].job_id, Budget(), None))
            job_registry.move(asked[0].job_id, LaunchMove.ADMIT)
        refused.pop_all()
        return asked


def _slots(
    stores: Stores,
    job_registry: JobRegistry,
    holders: Sequence[JobHolder],
    hop: CycleHop | None,
    command: LaunchCommand | None,
) -> list[Job]:
    holder, count = holders[0], len(holders)
    with slot_rate(stores, holder, hop, asked=count):
        # First, under the gate an archive or a delete takes too: a refused campaign's act is
        # queued, claimed and debited nothing; a fork names its campaign before its cycle. The inner
        # door asks it itself: its refusal is a cell's.
        if holder.slot != "spawner" and (on := launch_campaign(holder, hop)) is not None:
            refuse_campaign(stores, stores.campaigns.campaign(on))
        # A scoring pass is load, never a campaign the concurrent and daily ceilings count.
        if isinstance(holder, CampaignLaunch) and holder.slot == "machine":
            check_launch_quotas(stores=stores, job_registry=job_registry, holder=holder, hop=hop, launches=count)
        if hop is not None:
            refuse_taken_cycle(stores, hop)
        user_id, workspace = str(stores.identity.user_id), stores.campaigns.workspace
        if count > 1 and not job_registry.starts_now(holder, user_id, workspace, count):
            raise _machine_busy(job_registry)
        jobs = [
            job_registry.request_slot(
                user_id=user_id,
                principal_id=acting_principal(stores.identity).id,
                workspace=workspace,
                holder=seat,
                hop=hop,
                command=command,
            )
            for seat in holders
        ]
        if hop is not None:
            # Its claim, unshared until its admission shares it, takes the cycle (`holders.py::holder_of`).
            stores.charges.file_claim(jobs[0].job_id, stores.campaigns.ledger(hop), Budget())
        return jobs


def refuse_as_busy(job_registry: JobRegistry, job: Job) -> NoReturn:
    # A REFUSAL takes its queue entry with it: one left behind starts the run later.
    job_registry.cancel_queued(job.job_id)
    if not job_registry.machine_full():
        raise ConflictError(
            "This account runs as many campaigns as its limit allows. Try again once one finishes.",
            code="quota_exceeded",
        )
    raise _machine_busy(job_registry)


def _machine_busy(job_registry: JobRegistry) -> ConflictError:
    oldest = next(iter(job_registry.list_running()), None)
    return ConflictError(
        "Every run slot on this machine is taken. Try again once one finishes.",
        code="machine_busy",
        details={
            "holding": None if oldest is None else oldest.what,
            "holder_user": None if oldest is None else oldest.user_id,
            "started_at": None if oldest is None else oldest.started_at,
        },
    )


def admit_job(ask: LaunchAsk, opening: Opening) -> HeldBudget:
    """THE money admission of every run, arm and pass, under the admission gate its caller holds (the door's,
    `request_jobs`, or a launch's stand, which a sibling admitted after it reads): the account's money read once
    (`_account_read`), `money_admit.py::admit` deciding on it, and its hold, its claim and the reshare that claim
    stands in filed in one write, whether its cycle is on disk or its stand cuts or its open mints one; the claim of a
    cycle not on disk yet waits for its LAND (`land_admitted`). A launch charges its account, a spawn its spawner's
    book."""
    stores, job_registry = opening.stores, opening.job_registry
    job = job_registry.known(opening.job_id)
    money, running = _account_read(stores, job_registry)
    share = None if ask.campaign is None else campaign_share(stores, ask.campaign, running, money)
    on = None if ask.at is None else _landed(stores, job, ask.at.hop)
    drawn: Launching | Spawned
    if ask.spawner is None:
        drawn = Launching(coupon_terms(host=stores.identity.host), tier_ceiling(stores), tuple(running))
    else:
        drawn = spawned_of(stores, ask.spawner, money)
    lines, held_budget = admit(money, ask, job=job, campaign=share, on=on, drawn=drawn)
    stores.charges.file(*lines)
    job_registry.move(job.job_id, LaunchMove.ADMIT, granted=held_budget)
    return held_budget


def land_admitted(opening: Opening, at: CampaignCycle) -> None:
    """THE LAND of a launch onto the cycle its stand cut or its open minted, under the admission gate its caller holds:
    its claim of *at*'s cycle at the share its ask was admitted at, and the reshare of its campaign's ceiling that
    claim stands in, in one write. Its reserve is the hold its ask filed, so LAND refuses nothing its ask holds."""
    stores, job_registry = opening.stores, opening.job_registry
    job = job_registry.known(opening.job_id)
    if job.state is not LaunchState.ADMITTED or (held := job.granted) is None:
        raise RuntimeError(f"job {job.job_id} lands with no admission waiting on its cycle: it is {job.state}")
    money, running = _account_read(stores, job_registry)
    share = campaign_share(stores, at.campaign, running, money)
    on = _landed(stores, job, at.hop)
    claim = money.refiling(Hold.claim(job.job_id, on.ledger, held.share))
    stores.charges.file(*reshare(money, share, held.standing, asked=held.standing, pending=(claim, on)))
    job_registry.move(job.job_id, LaunchMove.LAND, hop=at.hop, granted=held)


async def admit_alone(ask: LaunchAsk, opening: Opening) -> None:
    """A lone job's money admission, in the process its run holds in: under the one gate, which a sibling admitted
    after it reads, off the loop and to its end whatever cancels its asker, so its exit never closes what it is still
    filing. The book is read before the gate, which waits on no account's age, and decided on as it stands under it."""

    def admitted() -> None:
        opening.stores.charges.ready()
        with opening.job_registry.admission_gate():
            admit_job(ask, opening)

    admitting = asyncio.ensure_future(asyncio.to_thread(admitted))
    try:
        await asyncio.shield(admitting)
    except asyncio.CancelledError:
        await _to_its_end(admitting)
        admitting.exception()  # read: the cancel is what its asker is owed
        raise


def _ranked(arm: tuple[Job, Opening, LaunchAsk], other: tuple[Job, Opening, LaunchAsk]) -> int:
    return admitting_before(other[0], arm[0]) - admitting_before(arm[0], other[0])


async def admitted_off_loop(admit: Callable[[], Asked]) -> Asked:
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


def _call_headroom(stores: Stores, hold_id: str, provider: str) -> Budget:
    """What a paid call's sends may draw on its coupon, read as its admission left the account. Nothing is refused up
    front but a contended wallet: `keyed_client` refuses a send no key pays or one past a used-up coupon, and the book
    one past its headroom."""
    key = paying_key(stores.api_keys.load(), provider)
    if key is None or not draws_coupon(key.paid_by):
        return Budget()
    money, running = _account_read(stores, JobRegistry.attach(stores.jobs_dir))
    wallet = wallet_on(money, coupon_terms(host=stores.identity.host), running, excluding=hold_id, campaign=None)
    if wallet.contended:
        raise launch_contended("what this account has left")
    return Budget() if wallet.coupon.unmetered else wallet.headroom


@asynccontextmanager
async def paid_call(*, stores: Stores, bucket: CallBucket, provider: str) -> AsyncIterator[SpendBook]:
    """ONE LLM call on *provider*, on no cycle, slotless so a chat turn never queues behind
    campaigns: a job whose hold its sends draw on, closed with it or by its dead producer's reap."""
    # Offloaded: admission globs every cycle ledger.
    job_registry = JobRegistry.attach(stores.jobs_dir)
    asked = await admitted_off_loop(
        partial(request_jobs, stores=stores, job_registry=job_registry, holder=PaidCall(bucket))
    )
    async with asked[0] as opening:
        reserve = await asyncio.to_thread(_call_headroom, stores, opening.job_id, provider)
        # Past its one refusal, a contended wallet: from here its call is out, and a raise in it is no refusal.
        await asyncio.to_thread(opening.start)
        book = SpendBook(
            charges=stores.charges,
            hold_id=opening.job_id,
            headroom=reserve,
            metered_on=None,
            meters="bill",
            opened=time.monotonic(),
        )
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
    """Never queues: its caller waits on the answer. On a cycle it holds it, so the one pause stops it; *acting* is the
    command it acts for, whose `cancel` stops it too. Opened and closed off the loop: both wait on the gate."""
    ask = LaunchAsk(at, None if at is None else at.campaign, declared, sends)
    if at is not None:
        # On a cycle, under the ceiling its next launch would run under.
        ceiling = await asyncio.to_thread(
            lambda: next_launch_budget(cycle_config(stores, at).config, stores=stores, at=at)
        )
        ask = ask._replace(declared=ceiling.only(MONEY_AXES).over(declared))
    asked = await admitted_off_loop(
        partial(
            request_jobs,
            stores=stores,
            job_registry=JobRegistry.attach(stores.jobs_dir),
            holder=ScoringPass(pass_kind),
            hop=None if at is None else at.hop,
            asks=(ask,),
        )
    )
    taken: tuple[PauseCause, str] | None = None
    holding: RunBoundary | None = None
    try:
        async with AsyncExitStack() as closing:
            closing.push_async_exit(asked[0])
            if at is not None:
                holding = await asyncio.to_thread(
                    RunBoundary, stores, at.hop, acting=() if acting is None else (acting,)
                )
                # What the pass was asked and never took voided while its job holds the cycle, then the release.
                released = closing.pop_all()
                closing.push_async_exit(released)
                closing.push_async_callback(asyncio.to_thread, holding.release)
            book = await asyncio.to_thread(_pass_started, asked[0], at)
            try:
                with scoped(
                    account=stores,
                    book=book,
                    # The rate-limit and slot waits poll the cycle's pause too, as a loop's do.
                    pause=run_scope().pause if holding is None else holding.control,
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
                f"The {pass_kind} pass stopped: {taken[1]}. Every cell it measured is banked, and a rerun replays them."
            ) from None
        raise


def _pass_started(opening: Opening, at: CampaignCycle | None) -> SpendBook:
    """A pass admitted at the door, STARTed: on a cycle, what a producer gone since was asked stands no more (as a
    launch's RUNNING record voids it) and a dead bench's bracket is closed on the cycle's own file."""
    stores = opening.stores
    if at is not None:
        stores.campaigns.settle_inbox(at.hop)
        close_dead_bench(stores, at.hop)
    meters: CeilingMeter = "bill" if at is None else ceiling_meter(at.campaign.declaration.purpose)
    hop = None if at is None else at.hop
    book = open_spend_book(opening.granted, stores=stores, hop=hop, meters=meters, opened=time.monotonic(), live=False)
    opening.start()
    return book


# The hold tree, the one money door: the account's wallet and what a launch may hold of it, the
# admission of every run, pass and paid call (its job's hold on the account, its claim of its cycle
# at its share of the campaign's ceiling, each a line of the account's book, as
# `money_admit.py::admit` decides it off one read of the account's money), and a set-limits move.


def campaign_share(stores: Stores, campaign: Campaign, running: Sequence[Job], money: Money) -> CampaignShare:
    """*campaign*'s ceiling as *money* divides it: its directory and meter, and each cycle a job of *running* landed on,
    its claim of it on *money* (a read past the gate may see a job land first), and still runs: one whose run declared
    its stop sends no more, so what it left unspent is its campaign's again before its exit closes its hold."""
    return CampaignShare(
        directory=_campaign_directory(stores, campaign.campaign_id),
        meter=ceiling_meter(campaign.declaration.purpose),
        landed=tuple(
            on
            for job in running
            if (hop := job.landed_on(stores.campaigns.workspace, campaign.campaign_id)) is not None
            and money.of_subject("cycle", (on := _landed(stores, job, hop)).ledger, job.job_id) is not None
            and ((stop := stores.campaigns.run_state(hop).stop) is None or (job.started_at or stop.at) >= stop.at)
        ),
    )


def _campaign_directory(stores: Stores, campaign_id: str) -> str:
    """The directory, relative to the account, of a campaign that still stands (a mint's before its manifest; never a
    deleted one, whose delete released its ceiling): its ceiling's subject on the book (`Hold.ceiling`), read under
    the admission gate every destroyer takes."""
    if not (root := stores.campaigns.campaign_root_dir(campaign_id)).is_dir():
        raise NotFoundError(f"campaign not found: {campaign_id}")
    if (manifest := stores.campaigns.load_campaign(campaign_id)) is not None and manifest.lifecycle_status == "deleted":
        raise NotFoundError(f"campaign {campaign_id} is deleted")
    return stores.charges.held_on(root)


def _landed(stores: Stores, job: Job, hop: CycleHop) -> Landed:
    return Landed(job, hop, stores.charges.held_on(stores.campaigns.ledger(hop)))


def change_budget(
    requested: Budget,
    *,
    overshoot: bool | None = None,
    stores: Stores,
    job_registry: JobRegistry,
    at: CampaignCycle,
    sends: tuple[Send, ...],
) -> bool:
    """Set-limits is an admission of the changed ceiling: the wallet read, the clamp, the reserve and the hold run under
    the one gate a launch admits under, so no admission between them goes unseen. Money moves the CAMPAIGN's ceiling,
    every live cycle's claim of it and its run's reserve, in one write on the account's book, before the cycle's own
    axes land, under the gate too: a run cutting its fork takes them all along or none, and a cycle its fork superseded
    is refused there, naming the fork. Whether the ceiling *at*'s cycle runs under, or its overshoot, moved: a change restating them moves
    nothing."""
    campaigns, campaign, hop = stores.campaigns, at.campaign, at.hop
    armed = campaigns.armed_budget(at)
    change = requested
    with job_registry.admission_gate():
        if (left := campaigns.run_state(hop).superseded_refusal) is not None:
            raise RefusalError(left)
        job = None if (holding := campaigns.holder(hop)) is None else holding.run
        # Rounds and a clock are no money: a change naming neither money axis reads no wallet.
        if requested.named & MONEY_AXES:
            money, running = _account_read(stores, job_registry)
            share = campaign_share(stores, campaign, running, money)
            own = {on.job.job_id for on in share.landed}
            wallet = wallet_on(
                # The campaign's own reserves are what this move restates, so none of them bounds it.
                money._replace(open={h: hold for h, hold in money.open.items() if h not in own}),
                coupon_terms(host=stores.identity.host),
                running,
                excluding=None if job is None else job.job_id,
                campaign=share.directory,
            )
            change, reserve = clamped(requested, wallet, sends, tier=tier_ceiling(stores))
            shares = reshare(money, share, change, asked=requested)
            stores.charges.file(*_reserves(money, share, shares, reserve), *shares)
        cycle = change.only(CYCLE_AXES)
        if overshoot == campaigns.read_standing_budget(hop).overshoot:
            overshoot = None
        if overshoot is not None:
            campaigns.append(hop, StandingBudgetRecord(budget=cycle, overshoot=overshoot))
        elif cycle.named:
            campaigns.append(hop, StandingBudgetRecord(budget=cycle))
    return overshoot is not None or campaigns.armed_budget(at) != armed


def _reserves(money: Money, campaign: CampaignShare, shares: Sequence[Hold], reserve: Budget) -> list[Hold]:
    """*reserve*, what the coupon holds for *campaign*'s moved ceiling, divided among its live runs in proportion to what
    each one's share (as *shares* restates it) has left, evenly where none is bounded, and past what its cycle drew of
    the coupon, which its book counts against it: so each run's reserve covers its share."""
    moved = {line.job: line for line in shares}
    runs: list[tuple[Hold, Amount, Amount]] = []
    for on in campaign.landed:
        claim = moved.get(on.job.job_id) or money.of_subject("cycle", on.ledger, on.job.job_id)
        if (held := money.open.get(on.job.job_id)) is not None and claim is not None:
            left = claim.bound.as_amount.less(campaign.metered(money, on)).floored(NOTHING)
            runs.append((held, left, money.filings_under(on.ledger).spent.host.drawn))
    whole = reduce(Amount.plus, (left for _, left, _ in runs), NOTHING)

    def part(left: Amount, drew: Amount) -> Budget:
        of = [w / all_left if all_left else 1 / len(runs) for w, all_left in zip(left, whole, strict=True)]
        usd, tokens = (math.inf if r == math.inf else r * w for r, w in zip(reserve.as_amount, of, strict=True))
        return Amount(usd, tokens if tokens == math.inf else int(tokens)).bound_over(drew).only(reserve.named)

    return [held.restated(held.bound.over(part(left, drew))) for held, left, drew in runs]


def _account_read(stores: Stores, job_registry: JobRegistry) -> tuple[Money, list[Job]]:
    """THE read of the account's money every door admits on, and the jobs in flight on it: it reads, never opens, the
    account (only a launch's slot door opens one, `request_jobs`)."""
    return stores.charges.money(), job_registry.list_holding_spend(user_id=str(stores.identity.user_id))


def spawned_of(stores: Stores, spawner: Spawner, money: Money) -> Spawned:
    """*spawner* as a run it spawns is admitted under it, as *money* stands: its hold draws on the
    hold the spawner's book draws on (`draws_on`)."""
    ledger = stores.charges.held_on(spawner.ledger)
    return Spawned(draws_on(held(spawner.book, SpendBook), money), spawner.kind, ledger)


def account_wallet(stores: Stores) -> AccountWallet:
    """The wallet a fresh launch on this account is admitted against: what a check-in offers and
    ``/auth/coupon`` serves, so neither can say other than `money_admit.py::admit`."""
    money, running = _account_read(stores, JobRegistry.attach(stores.jobs_dir))
    return wallet_on(money, coupon_terms(host=stores.identity.host), running, excluding=None, campaign=None)


def launch_bound(wallet: AccountWallet, sends: tuple[Send, ...]) -> Budget:
    """The most a launch sending *sends* may declare before `money_admit.py::launch_admitted` refuses it whole."""
    if wallet.contended or not sends_draw_coupon(sends):
        return Budget()
    return wallet.headroom


def declare_round_allowance(stores: Stores, hop: CycleHop, *, resumed_from_round: int, step_rounds: int | None) -> None:
    """A launch's round allowance on the cycle's standing budget: one with none clears the last launch's."""
    campaigns = stores.campaigns
    pause_at_round = None if step_rounds is None else max(resumed_from_round - 1, 0) + step_rounds
    if campaigns.read_standing_budget(hop).pause_at_round != pause_at_round:
        campaigns.append(hop, StandingBudgetRecord(pause_at_round=pause_at_round))


NO_REQUEST = Budget()


def next_launch_budget(
    config: CampaignConfig, *, stores: Stores, at: CampaignCycle, requested: Budget = NO_REQUEST
) -> Budget:
    declared, _ = declare_run_budget(
        config.optimization.budget, armed=stores.campaigns.armed_budget(at), requested=requested
    )
    return declared


def sends_on(stores: Stores, config: CampaignConfig, connector: Connector) -> tuple[Send, ...]:
    """What a run declaring *config* on *connector* sends, and who pays each: its cells on the providers its overlay
    lays (`cells_paid_by`), then each provider its `ManifestSelection.model_calls` name."""
    keys = stores.api_keys.load()
    calls = select_optimizer(config.optimization, stores.root).model_calls(config.evaluator)
    cells = (connector.priced_as(cfg, stores.root.home)[1] for cfg in config.pipeline_overlay.values())
    return (
        BackendCells(connector.name, cells_paid_by(connector, cells, stores=stores), connector.cells_priced),
        *(provider_send(keys, provider) for provider in dict.fromkeys(call.answered_by()[0] for _, call in calls)),
    )


def campaign_sends(stores: Stores, at: CampaignCycle) -> tuple[Send, ...]:
    """What a run or pass on *at* sends, under its resolved config and connector."""
    return sends_on(stores, cycle_config(stores, at).config, CONNECTORS.get(at.campaign.connector))


def draft_sends(stores: Stores, draft: DraftFile) -> tuple[Send, ...]:
    """What a Start sends, and who pays each."""
    source = draft_source(stores, draft)
    return sends_on(stores, source_config(stores, source), source.connector)
