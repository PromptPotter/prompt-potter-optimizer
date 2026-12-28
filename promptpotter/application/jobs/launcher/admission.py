import asyncio
import math
import time
from collections.abc import AsyncIterator, Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager, contextmanager, suppress
from functools import partial, reduce
from types import TracebackType
from typing import Any, Self

from promptpotter.application.account import account_of
from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.jobs.launcher.opening import Opening, open_spend_book, refuse_taken_cycle
from promptpotter.application.jobs.quota import check_launch_quotas, slot_rate
from promptpotter.application.jobs.registry import JobRegistry, launch_interrupted
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import cycle_config, draft_source, home_files, source_config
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
    CampaignLaunch,
    Job,
    JobHolder,
    LaunchCommand,
    LaunchState,
    PaidCall,
    ScoringPass,
    cuts_cycle,
    launch_campaign,
)
from promptpotter.domain.money_admit import (
    AccountWallet,
    BackendCells,
    CallAsk,
    CampaignShare,
    Landed,
    LaunchAsk,
    Launching,
    Send,
    Spawned,
    admit,
    ceiling_refusal,
    clamped,
    declare_run_budget,
    launch_refusal,
    reshare,
    sends_draw_coupon,
    wallet_on,
)
from promptpotter.domain.money_fold import Money
from promptpotter.domain.phases import PauseCause, RunState
from promptpotter.domain.records.box import JobClaimed, JobLanded, asked_job
from promptpotter.domain.records.money import Hold, StandingBudgetRecord
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.spend import CYCLE_AXES, MONEY_AXES, NOTHING, Amount, Budget, CeilingMeter, HeldBudget
from promptpotter.infrastructure.holders import in_flight, read_box
from promptpotter.infrastructure.llm.spend_book import SpendBook, draws_on
from promptpotter.infrastructure.llm.wallet import cells_paid_by, coupon_terms, provider_send
from promptpotter.infrastructure.run_scope import held, run_scope, scoped
from promptpotter.infrastructure.store.dataset_access import DEFINITION_READ_ERRORS, definition_places, resolve_dataset
from promptpotter.infrastructure.store.io import file_sig
from promptpotter.infrastructure.store.read_model import derived, derived_rows
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, DatasetAccessError, NotFoundError, PotterError
from promptpotter.shared.identity import acting_principal
from promptpotter.shared.measurement_context import MeasurementRole

# A launch bounded by its own declaration alone.
NO_REQUEST = Budget()


def _definition_read(stores: Stores, name: str) -> tuple[str, str | None]:
    """The connector a dataset's definition names, read as the mint read it, or why it reads as none (the connector
    empty then); derived on the definition's stats, so a served read parses it once per edit."""

    def read() -> tuple[str, str | None]:
        try:
            return runnable_definition(resolve_dataset(stores.dataset_roots, name)).connector, None
        except DEFINITION_READ_ERRORS as unread:
            return "", str(unread)

    try:
        files = definition_places(resolve_dataset(stores.dataset_roots, name))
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
            f"nothing ran: the dataset {campaign.dataset_name} of campaign {campaign.campaign_id} is gone or "
            f"cannot be read. Restore it, or start a fresh campaign on another. Its read said: {unread}",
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


def resume_ask(
    stores: Stores, at: CampaignCycle, requested: Budget = NO_REQUEST, step_rounds: int | None = None
) -> LaunchAsk:
    """What a launch of *at* asks of money, off disk alone: its offer's and its start's."""
    declared, armed = cycle_config(stores, at).config.optimization.budget, stores.campaigns.armed_budget(at)
    return LaunchAsk(at, at.campaign, declared, campaign_sends(stores, at), armed, requested, step_rounds)


def _money_refusals(
    stores: Stores, campaign: Campaign | None, asks: Iterable[LaunchAsk], *, stacked: bool
) -> Iterator[PotterError | None]:
    """What refuses each of *asks* its money, the account's read once for them all: its wallet past what *campaign*
    spent, then the campaign's ceiling, as `admit` reads both; *stacked*, each on what the ones before it leave."""
    (money, running), tier = _account_read(stores, JobRegistry.attach(stores.jobs_dir)), tier_ceiling(stores)
    share = None if campaign is None else campaign_share(stores, campaign, running)
    terms, on = coupon_terms(host=stores.identity.host), None if share is None else share.directory
    wallet = wallet_on(money, terms, excluding=None, campaign=on)
    for ask in asks:
        declared, _ = declare_run_budget(ask.declared, armed=ask.armed, requested=ask.requested)
        if (refused := launch_refusal(wallet, declared, ask.sends, tier=tier, refusing=None)) or share is None:
            yield refused
        else:
            yield ceiling_refusal(money, share, declared, ask.sends, tier=tier)
        if stacked:
            wallet = wallet.past(declared, ask, tier=tier)


def refuse_money(stores: Stores, asks: Sequence[LaunchAsk]) -> None:
    """The money refusal of *asks*, each on what the ones before it leave; one on a campaign is asked alone."""
    on = next((ask.campaign for ask in asks if ask.campaign is not None), None)
    for refused in _money_refusals(stores, on, asks, stacked=True):
        if refused is not None:
            raise refused


def refuse_place(stores: Stores, job_registry: JobRegistry, holders: Sequence[JobHolder], hop: CycleHop | None) -> None:
    """THE refusals of a place, off disk alone: a deploy or a landing under way, what *hop* and its campaign refuse
    (`refuse_on`), the account's rate, its run limit and its day."""
    holder, count = holders[0], len(holders)
    job_registry.refuse_closed(holder)
    refuse_on(stores, holder, hop)
    slot_rate(stores, holder, hop, asked=count, take=False)
    # A scoring pass is load, never a campaign the concurrent and daily ceilings count.
    if isinstance(holder, CampaignLaunch) and holder.slot == "machine":
        check_launch_quotas(stores=stores, job_registry=job_registry, holder=holder, hop=hop, launches=count)


def refuse_on(stores: Stores, holder: JobHolder, hop: CycleHop | None, *, own_job: str | None = None) -> None:
    """What the campaign and the cycle a job is asked on refuse: the campaign's own, the cycle's run state, another job
    on it. A spawner's seat asks its campaign and its run itself: their refusal is a cell's."""
    if holder.slot != "spawner":
        if (on := launch_campaign(holder, hop)) is not None and (
            barred := campaign_refusal(stores, stores.campaigns.campaign(on))
        ) is not None:
            raise barred
        launched = hop if isinstance(holder, CampaignLaunch) else None
        if launched and (left := stores.campaigns.run_state(launched, own_job=own_job).start_refusal) is not None:
            raise RefusalError(left)
    if hop is not None:
        refuse_taken_cycle(stores, hop, own_job=own_job)


def run_marks(
    stores: Stores, campaign: Campaign, runs_on: Mapping[CycleHop, str]
) -> dict[CycleHop, tuple[object, ...]]:
    """What the reads of each cycle's head stand on, by the cycle its line runs on now, taken before any is made: its
    ledger, the presses asked of it, its last claim's job and whether that is in flight, then what its campaign's
    cycles share, read once for them all: the campaign, its refusal and ceiling, and each file they read past their
    records. A clock grades a cycle a job holds, so its mark equals no other."""
    ledgers = {hop: file_sig(stores.campaigns.ledger(hop)) for hop in runs_on}
    files = [(path, file_sig(path)) for path in (*home_files(stores.root), stores.api_keys.path)]
    barred, ceiling = campaign_refusal(stores, campaign), stores.campaigns.read_campaign_ceiling(campaign)
    shared = campaign, barred and Refusal.of(barred), ceiling, files
    book, jobs = stores.commands.book(), read_box(stores.jobs_dir).jobs
    marks: dict[CycleHop, tuple[object, ...]] = {}
    for hop, live in runs_on.items():
        job = jobs.get(stores.campaigns.claimer(hop) or "")
        flying = job is not None and in_flight(stores.jobs_dir, job)
        clock = object() if flying and job is not None and job.hop == hop else None
        marks[hop] = ledgers[hop], live, book.controls(stores.campaigns.subject(hop)), job, flying, clock, shared
    return marks


def admissions(
    stores: Stores, campaign: Campaign, marks: Mapping[CycleHop, object]
) -> dict[CycleHop, tuple[RunState, RunAdmission]]:
    """Each cycle's run state and its launch half, its reader's kinds joined (the read's own `stores.identity`) and, where
    it offers a launch, what refuses its press and moves a log its reader hears: its campaign, its cycle and its money.
    A deploy is the machine's own notice (`machine_status.py::machine_notice`). What a cycle asks is kept while its
    mark (`run_marks`) stands; the money, which every bill moves, is read once for them all."""

    def asked(hop: CycleHop) -> tuple[RunState, LaunchAsk | Refusal | None]:
        run = stores.campaigns.run_state(hop)
        if not RunAdmission.launches(run):
            return run, None
        try:
            refuse_on(stores, CampaignLaunch(campaign.dataset_name, slot="machine"), hop)
            return run, resume_ask(stores, CampaignCycle(campaign, hop.cycle_id))
        except PotterError as refused:
            return run, Refusal.of(refused)

    rows = derived_rows(("launch asks", stores.base_dir, campaign.campaign_id), marks, asked, lambda _: ())
    asks = {hop: ask for hop, (_, ask) in rows.items() if isinstance(ask, LaunchAsk)}
    try:
        refusals = [*_money_refusals(stores, campaign, asks.values(), stacked=False)] if asks else []
    except PotterError as unread:
        refusals = [unread] * len(asks)
    barred = {hop: ask for hop, (_, ask) in rows.items() if isinstance(ask, Refusal)}
    barred |= {hop: Refusal.of(refused) for hop, refused in zip(asks, refusals, strict=True) if refused is not None}
    kinds = filable(stores.identity)
    return {
        hop: (run, RunAdmission.of(run, launch_refusal=barred.get(hop), filable=kinds))
        for hop, (run, _) in rows.items()
    }


class Asked(list[Opening]):
    """The jobs one ask opened, withdrawn together where its block raises or its asker leaves (`admitted_off_loop`).
    *jobs* is the ask's answer, each job as asked."""

    def __init__(self) -> None:
        super().__init__()
        self.jobs: list[Job] = []

    def __enter__(self) -> Self:
        return self

    def __exit__(self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        """Each job this process holds, by its exit; then each other one that holds no cycle, waiting or taken by its own
        process. One already on its cycle there runs on."""
        if exc is None:
            return
        with ExitStack() as every:
            for opening in self:
                every.callback(opening.job_registry.withdraw, opening.job_id)
            for opening in self:
                every.push(opening)
            every.__exit__(kind, exc, tb)

    async def withdraw(self, exc: BaseException) -> None:
        await asyncio.to_thread(self.__exit__, type(exc), exc, exc.__traceback__)


def request_jobs(
    *,
    stores: Stores,
    job_registry: JobRegistry,
    holder: JobHolder | Sequence[CampaignLaunch],
    asks: Sequence[LaunchAsk],
    hop: CycleHop | None = None,
    command: LaunchCommand | None = None,
    waits: bool = False,
) -> Asked:
    """THE door of every job, whatever its slot (`Job.holds_slot`): one job per *holder* (a comparison's roots, each
    naming its label), each its `Opening`, its place and its money taken in one step or none of them. Where no slot is
    free a lone launch that *waits* is asked holding neither (`claim_place`), and a fork always, since its cut is one
    step with both; N asked together never wait, so no root searches while a sibling waits on another machine."""
    holders = holder if isinstance(holder, Sequence) else (holder,)
    assert len(holders) == 1 or not (hop or waits), "jobs asked together mint their cycles, and never wait"
    assert len({one.slot for one in holders}) == 1, "jobs asked together run on one slot"
    holder = holders[0]
    # Before the gate, which waits on no account's age; a launch opens its account, which no listing's ask does.
    if isinstance(holder, CampaignLaunch) and holder.slot == "machine":
        account_of(stores)
    stores.charges.ready()
    # ONE gate: the quota count, the slot count and the money come off the same on-disk jobs and book. An L4 seat is
    # its admitted outer run's work, so it waits its turn: refused, it is a hole that stops the run.
    with job_registry.admission_gate(launching=holder.slot != "spawner"), Asked() as asked:
        refuse_place(stores, job_registry, holders, hop)
        lines = [
            job_registry.asking(
                user_id=str(stores.identity.user_id),
                principal_id=acting_principal(stores.identity).id,
                workspace=stores.campaigns.workspace,
                holder=seat,
                hop=hop,
                command=command,
                no_wait=not waits,
            )
            for seat in holders
        ]
        placed = job_registry.placed(jobs := [asked_job(line) for line in lines])
        starts = all(job in placed for job in jobs)
        if not (starts or waits):
            raise _busy(job_registry)
        for line, job, ask in zip(lines, jobs, asks, strict=True):
            granted = None
            if starts and not cuts_cycle(holder):
                granted = _granted(ask, job, stores, job_registry)
            elif hop is not None:
                # Its claim, unshared until its turn shares it, takes the cycle (`holders.py::holder_of`).
                stores.charges.file_claim(job.job_id, stores.campaigns.ledger(hop), Budget())
            asked.jobs.append(job_registry.ask(line, granted))
            asked.append(Opening(stores, job_registry, job.job_id))
        slot_rate(stores, holder, hop, asked=len(holders), take=True)
        return asked


def _busy(job_registry: JobRegistry) -> ConflictError:
    if not job_registry.machine_full():
        return ConflictError(
            "This account runs as many campaigns as its limit allows. Try again once one finishes.",
            code="quota_exceeded",
        )
    return ConflictError("Every run slot on this machine is taken. Try again once one finishes.", code="machine_busy")


def _granted(ask: LaunchAsk, job: Job, stores: Stores, job_registry: JobRegistry) -> HeldBudget:
    """THE money admission of every run, arm, pass and paid call, under the gate that gives *job* its place: the
    account's money read once (`_account_read`), `money_admit.py::admit` deciding on it, and its hold, its claim and the
    reshare that claim stands in filed in one write; the claim of a cycle not on disk yet waits for its LAND
    (`land_admitted`). A launch charges its account, a spawn its spawner's book."""
    money, running = _account_read(stores, job_registry)
    share = None if ask.campaign is None else campaign_share(stores, ask.campaign, running)
    on = None if ask.at is None else _landed(stores, job, ask.at.hop)
    drawn: Launching | Spawned
    if ask.spawner is None:
        drawn = Launching(coupon_terms(host=stores.identity.host), tier_ceiling(stores))
    else:
        drawn = spawned_of(stores, ask.spawner, money)
    lines, granted = admit(money, ask, job=job, campaign=share, on=on, drawn=drawn)
    stores.charges.file(*lines)
    return granted


def claim_place(ask: LaunchAsk, opening: Opening) -> bool:
    """A waiting job's turn, under the gate its caller holds: its place and its money in one step, what its campaign and
    its cycle refuse asked again past the wait. Where its place went to another since, ``False``: it waits on, and this
    process leaves it; one that does not wait is refused as at its ask."""
    stores, jobs = opening.stores, opening.job_registry
    job = jobs.known(opening.job_id)
    if job not in jobs.placed():
        if job.no_wait:
            jobs.refuse_closed(job.holder)
            raise _busy(jobs)
        jobs.untaken(job.job_id, None)
        return False
    refuse_on(stores, job.holder, job.hop, own_job=job.job_id)
    jobs.move(JobClaimed(job_id=job.job_id, granted=_granted(ask, job, stores, jobs)))
    return True


def land_admitted(opening: Opening, at: CampaignCycle) -> None:
    """THE LAND of a launch onto the cycle its stand cut or its open minted, under the admission gate its caller holds:
    its claim of *at*'s cycle at the share its ask was admitted at, and the reshare of its campaign's ceiling that
    claim stands in, in one write. Its reserve is the hold its ask filed, so LAND refuses nothing its ask holds."""
    stores, job_registry = opening.stores, opening.job_registry
    job = job_registry.known(opening.job_id)
    if job.state is not LaunchState.ADMITTED or (held := job.granted) is None:
        raise RuntimeError(f"job {job.job_id} lands with no admission waiting on its cycle: it is {job.state}")
    money, running = _account_read(stores, job_registry)
    share = campaign_share(stores, at.campaign, running)
    on = _landed(stores, job, at.hop)
    claim = money.refiling(Hold.claim(job.job_id, on.ledger, held.share))
    stores.charges.file(*reshare(money, share, held.standing, asked=held.standing, pending=(claim, on)))
    job_registry.move(JobLanded(job_id=job.job_id, hop=at.hop))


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


@contextmanager
def paying_call(opening: Opening) -> Iterator[None]:
    """The block pays the call *opening*'s ask names (`LaunchAsk.call`) on its job's own hold, under no ceiling."""
    charges = opening.stores.charges
    book = SpendBook(charges=charges, hold_id=opening.job_id, metered_on=None, meters="bill")
    with scoped(account=opening.stores, book=book):
        yield


@asynccontextmanager
async def paid_call(stores: Stores, call: CallAsk) -> AsyncIterator[None]:
    """*call* on no cycle and beside no run, slotless so a chat turn never queues behind campaigns: a job whose hold its
    sends draw on, closed with it or by its dead producer's reap."""

    def admitted() -> Asked:
        ask, job_registry = LaunchAsk(None, None, Budget(), (), call=call), JobRegistry.attach(stores.jobs_dir)
        return request_jobs(stores=stores, job_registry=job_registry, holder=PaidCall(), asks=(ask,))

    async with (await admitted_off_loop(admitted))[0] as opening:
        await asyncio.to_thread(opening.start)
        with paying_call(opening):
            yield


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
            book = await asyncio.to_thread(_started, asked[0], at)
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


def _started(opening: Opening, at: CampaignCycle | None) -> SpendBook:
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


def campaign_share(stores: Stores, campaign: Campaign, running: Sequence[Job]) -> CampaignShare:
    """*campaign*'s ceiling as an admission shares it: its directory and meter, and each cycle a job of *running*
    landed on and still runs: one whose run declared its stop sends no more, so what it left unspent is its campaign's
    again before its exit closes its hold."""
    return CampaignShare(
        directory=_campaign_directory(stores, campaign.campaign_id),
        meter=ceiling_meter(campaign.declaration.purpose),
        landed=tuple(
            _landed(stores, job, on)
            for job in running
            if (on := job.landed_on(stores.campaigns.workspace, campaign.campaign_id)) is not None
            and ((stop := stores.campaigns.run_state(on).stop) is None or (job.started_at or stop.at) >= stop.at)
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
            share = campaign_share(stores, campaign, running)
            own = {on.job.job_id for on in share.landed}
            wallet = wallet_on(
                # The campaign's own reserves are what this move restates, so none of them bounds it.
                money._replace(open={h: hold for h, hold in money.open.items() if h not in own}),
                coupon_terms(host=stores.identity.host),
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
    each one's share (as *shares* restates it) has left past its calls out, evenly where none is bounded, over what its
    job drew of the coupon and those calls hold, which its book counts against it: so each run's reserve covers its share."""
    moved, free = {line.job: line for line in shares}, reserve.as_amount
    runs: list[tuple[Hold, Amount, Amount]] = []
    for on in campaign.landed:
        claim = moved.get(on.job.job_id) or money.of_subject("cycle", on.ledger, on.job.job_id)
        if (held := money.open.get(on.job.job_id)) is not None and claim is not None:
            out = money.kept(held.restated(NOTHING.budget), host=True)
            left = claim.bound.as_amount.less(campaign.metered(money, on)).less(out).floored(NOTHING)
            runs.append((held, left, money.drawn_under(held.hold_id, host=True).at_bound.plus(out)))
            free = free.less(out)
    whole, free = reduce(Amount.plus, (left for _, left, _ in runs), NOTHING), free.budget.as_amount

    def part(left: Amount, taken: Amount) -> Budget:
        of = [w / all_left if all_left else 1 / len(runs) for w, all_left in zip(left, whole, strict=True)]
        usd, tokens = (math.inf if r == math.inf else r * w for r, w in zip(free, of, strict=True))
        return Amount(usd, tokens if tokens == math.inf else int(tokens)).bound_over(taken).only(reserve.named)

    return [held.restated(held.bound.over(part(left, taken))) for held, left, taken in runs]


def _account_read(stores: Stores, job_registry: JobRegistry) -> tuple[Money, list[Job]]:
    """THE read of the account's money every door admits on, and the jobs in flight on it: it reads, never opens, the
    account (only a launch's slot door opens one, `request_jobs`). The jobs first: a landing files its claim before its
    job's move, so one read as landed has its claim in the money, past the gate too."""
    running = job_registry.list_holding_spend(user_id=str(stores.identity.user_id))
    return stores.charges.money(), running


def spawned_of(stores: Stores, spawner: Spawner, money: Money) -> Spawned:
    """*spawner* as a run it spawns is admitted under it, as *money* stands: its hold draws on the
    hold the spawner's book draws on (`draws_on`)."""
    ledger = stores.charges.held_on(spawner.ledger)
    return Spawned(draws_on(held(spawner.book, SpendBook), money), spawner.kind, ledger)


def account_wallet(stores: Stores) -> AccountWallet:
    """The wallet a fresh launch on this account is admitted against: what a check-in offers and
    ``/auth/coupon`` serves, so neither can say other than `money_admit.py::admit`."""
    money = stores.charges.money()
    return wallet_on(money, coupon_terms(host=stores.identity.host), excluding=None, campaign=None)


def launch_bound(wallet: AccountWallet, sends: tuple[Send, ...]) -> Budget:
    """The most a launch sending *sends* may declare before `money_admit.py::launch_admitted` refuses it whole."""
    if not sends_draw_coupon(sends):
        return Budget()
    return wallet.headroom


def declare_round_allowance(stores: Stores, hop: CycleHop, *, resumed_from_round: int, step_rounds: int | None) -> None:
    """A launch's round allowance on the cycle's standing budget: one with none clears the last launch's."""
    campaigns = stores.campaigns
    pause_at_round = None if step_rounds is None else max(resumed_from_round - 1, 0) + step_rounds
    if campaigns.read_standing_budget(hop).pause_at_round != pause_at_round:
        campaigns.append(hop, StandingBudgetRecord(pause_at_round=pause_at_round))


def next_launch_budget(config: CampaignConfig, *, stores: Stores, at: CampaignCycle) -> Budget:
    armed = stores.campaigns.armed_budget(at)
    return declare_run_budget(config.optimization.budget, armed=armed, requested=Budget())[0]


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
