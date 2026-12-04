import asyncio
import time
from collections.abc import AsyncIterator, Callable, Iterator, Sequence
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager, contextmanager, suppress
from functools import cmp_to_key, partial
from typing import Any, NamedTuple, NoReturn, Protocol, assert_never

from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.jobs.launcher.opening import (
    Opening,
    open_spend_book,
    refuse_taken_cycle,
    slotless_opening,
)
from promptpotter.application.jobs.quota import check_launch_quotas, slot_rate
from promptpotter.application.jobs.registry import JobRegistry, launch_interrupted
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import cycle_config, draft_source, source_config
from promptpotter.application.run_phase_control import ProducerHold, close_dead_bench
from promptpotter.config.settings import settings
from promptpotter.connectors import CONNECTORS
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.bench import PassRefusal
from promptpotter.domain.campaign import Campaign, CampaignCycle, CampaignRefusedError, ceiling_meter
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.checkin_draft import DraftFile
from promptpotter.domain.command_kinds import filable
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.hierarchy import RunAdmission
from promptpotter.domain.job import (
    CallBucket,
    CampaignLaunch,
    EmbeddedRun,
    Job,
    LaunchCommand,
    LaunchMove,
    PaidCall,
    ScoringPass,
    SlotHolder,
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
    clamped,
    declare_run_budget,
    held_wallet,
    job_hold,
    launch_contended,
    launch_refusal,
    reshare,
    sends_draw_coupon,
)
from promptpotter.domain.money_fold import Money
from promptpotter.domain.phases import PauseCause, RunState
from promptpotter.domain.records.money import Hold, StandingBudgetRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.spend import (
    CYCLE_AXES,
    MONEY_AXES,
    NOTHING_METERED,
    ZERO_SPEND,
    Budget,
    CeilingMeter,
    HeldBudget,
    draws_coupon,
)
from promptpotter.infrastructure.llm.spend_book import SpendBook, draws_on
from promptpotter.infrastructure.llm.wallet import cells_paid_by, paying_key, provider_send, read_coupon
from promptpotter.infrastructure.run_scope import held, run_scope, scoped
from promptpotter.infrastructure.store.account_spend import campaign_spend
from promptpotter.infrastructure.store.dataset_access import DEFINITION_READ_ERRORS, definition_version, resolve_dataset
from promptpotter.infrastructure.store.read_model import derived
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, PotterError
from promptpotter.shared.identity import acting_principal
from promptpotter.shared.measurement_context import MeasurementRole


def _definition_read(stores: Stores, name: str) -> tuple[str, str | None]:
    """The connector a dataset's definition names, read as the mint read it, or why it reads as none (the connector
    empty then); derived on the definition's stats, so a served read parses it once per edit."""

    def read() -> tuple[str, str | None]:
        try:
            return runnable_definition(resolve_dataset(stores, name)).connector, None
        except DEFINITION_READ_ERRORS as unread:
            return "", str(unread)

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
    named, unread = _definition_read(stores, campaign.dataset_name)
    if unread is not None:
        return CampaignRefusedError(
            PassRefusal.DEFINITION_UNREAD,
            f"campaign {campaign.campaign_id} runs on {campaign.dataset_name}, which reads as no "
            f"definition naming a connector, so nothing ran: {unread}",
        )
    if named != campaign.connector:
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
        sends, tier = campaign_sends(stores, at), tier_ceiling(stores)
        refused = launch_refusal(account_wallet(stores), declared, sends, tier=tier, refusing=None)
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
    command: LaunchCommand | None = None,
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
            check_launch_quotas(stores=stores, job_registry=job_registry, holder=holder, hop=hop, launches=count)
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
                command=command,
            )
            for _ in range(count)
        ]
        if hop is not None:
            # Its claim, unshared until its admission shares it, takes the cycle (`holders.py::holder_of`).
            stores.charges.file(stores.campaigns.cycle_claim(hop, jobs[0].job_id, Budget()))
        return jobs


def refuse_as_busy(job_registry: JobRegistry, job: Job) -> NoReturn:
    # A REFUSAL takes its queue entry with it: one left behind starts the run later.
    job_registry.cancel_queued(job.job_id)
    raise _machine_busy(job_registry)


def _machine_busy(job_registry: JobRegistry) -> PotterError:
    oldest = next(iter(job_registry.list_running()), None)
    return PotterError(
        "Every run slot on this machine is taken. Try again once one finishes.",
        code="machine_busy",
        details={
            "holding": None if oldest is None else oldest.what,
            "holder_user": None if oldest is None else oldest.user_id,
            "started_at": None if oldest is None else oldest.started_at,
        },
    )


@contextmanager
def admitted_ask(ask: LaunchAsk, opening: Opening) -> Iterator[HeldBudget]:
    """*ask* admitted under the one admission gate, which its caller's stand is a step of: a
    sibling admitted after it reads its claim. Waits on the gate and scans every ledger: off the loop."""
    with opening.job_registry.admission_gate():
        _admit_opening(ask, opening)
        yield opening.granted


def _admit_opening(ask: LaunchAsk, opening: Opening) -> None:
    """An ask on a cycle on disk is filed now; one whose cycle its stand cuts or its open mints is decided now, its
    refusal raised before any cut or plan, and filed at its LAND (`land_admitted`)."""
    stores, job_registry, job = opening.stores, opening.job_registry, opening.job
    if ask.at is not None:
        opening.held = admit_money(ask, stores=stores, job_registry=job_registry, job=job)
        return
    _, opening.held = _decided(ask, stores=stores, job_registry=job_registry, job=job)
    opening.ask = ask
    job_registry.move(job.job_id, LaunchMove.ADMIT, granted=opening.held)


def land_admitted(opening: Opening, at: CampaignCycle) -> None:
    """THE LAND of a launch onto the cycle its stand cut or its open minted, under the admission gate its caller holds:
    its admission decided again as the account's book stands, and its hold, its claim of *at*'s cycle and its
    campaign's ceiling filed in one write, so no crash leaves a hold that claims no cycle."""
    if opening.ask is None:
        raise RuntimeError(f"job {opening.job_id} lands with no admission waiting on its cycle")
    stores, job_registry, job = opening.stores, opening.job_registry, opening.job
    opening.owns(at.hop)
    ask = opening.ask._replace(at=at, campaign=at.campaign)
    lines, opening.held = _decided(ask, stores=stores, job_registry=job_registry, job=job)
    stores.charges.file(*lines)
    job_registry.move(job.job_id, LaunchMove.LAND, hop=at.hop, granted=opening.held)
    opening.ask = None


def admit_arms(
    declared: Sequence[tuple[Budget, tuple[Send, ...]]],
    *,
    stores: Stores,
    job_registry: JobRegistry,
    holder: CampaignLaunch | EmbeddedRun,
    command: LaunchCommand | None,
) -> list[Opening]:
    """Every arm's opening, each holding what its budget and sends were granted, or none, under
    one gate. An embedded host holds no slot (`opening.py::slotless_opening`)."""
    # Inside the gate, so no admission between reads the arms a refusal takes back.
    with job_registry.admission_gate(launching=True), ExitStack() as refused:
        for opening in (openings := _arm_openings(stores, job_registry, holder, len(declared), command)):
            refused.push(opening)
        # In the order a wallet read ranks its siblings (`money_admit.py::admitting_before`): an
        # arm admitted before an earlier-ranked one still asked would read it contending.
        asks = sorted(zip(openings, declared, strict=True), key=cmp_to_key(_ranked))
        for opening, (budget, sends) in asks:
            _admit_opening(LaunchAsk(None, None, budget, sends), opening)
        refused.pop_all()
    return openings


def _ranked(arm: tuple[Opening, object], other: tuple[Opening, object]) -> int:
    return admitting_before(other[0].job, arm[0].job) - admitting_before(arm[0].job, other[0].job)


def _arm_openings(
    stores: Stores,
    job_registry: JobRegistry,
    holder: CampaignLaunch | EmbeddedRun,
    count: int,
    command: LaunchCommand | None,
) -> list[Opening]:
    match holder:
        case CampaignLaunch():
            jobs = request_jobs(stores=stores, job_registry=job_registry, holder=holder, count=count, command=command)
            # A lone arm the door queued: an arm never waits on another machine.
            if jobs[0].queued:
                refuse_as_busy(job_registry, jobs[0])
            return [Opening(stores, job_registry, job) for job in jobs]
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
    with job_registry.admission_gate(launching=True), slot_rate(stores, holder, None, asked=1), ExitStack() as refused:
        refused.push(opening := slotless_opening(stores, job_registry, holder, None))
        hold_id, reserve = opening.job_id, Budget()
        # Nothing is refused up front: `keyed_client` refuses a send no key pays or one past a
        # used-up coupon, and the book one past its headroom.
        key = paying_key(stores.api_keys.load(), provider)
        if key is not None and draws_coupon(key.paid_by):
            money, running = _account_read(stores, job_registry)
            wallet = read_account_wallet(stores=stores, money=money, running=running, excluding_job_id=hold_id)
            if wallet.contended:
                raise launch_contended("what this account has left")
            if not wallet.coupon.unmetered:
                reserve = wallet.headroom
        # The job's unbounded hold holds what its calls out hold (`Money.held_back`).
        book = SpendBook(
            charges=stores.charges,
            hold_id=hold_id,
            headroom=reserve,
            metered_on=None,
            meters="bill",
            opened=time.monotonic(),
        )
        stores.charges.file(job_hold(hold_id, Budget(), None))
        job_registry.move(hold_id, LaunchMove.ADMIT)
        refused.pop_all()
    return _AdmittedCall(opening, book)


@asynccontextmanager
async def paid_call(*, stores: Stores, bucket: CallBucket, provider: str) -> AsyncIterator[SpendBook]:
    """ONE LLM call on *provider*, on no cycle, slotless so a chat turn never queues behind
    campaigns: a job whose hold its sends draw on, closed with it or by its dead producer's reap."""
    # Offloaded: admission globs every cycle ledger.
    opening, book = await admitted_off_loop(partial(_admit_call, stores, PaidCall(bucket), provider))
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
    """Never queues: its caller waits on the answer. On a cycle it holds it, so the one pause stops it; *acting* is the
    command it acts for, whose `cancel` stops it too. Opened and closed off the loop: both wait on the gate."""
    ask = LaunchAsk(at, None if at is None else at.campaign, declared, sends)
    opened = await admitted_off_loop(partial(_open_pass, stores, pass_kind, ask, acting))
    holding, book = opened.holding, opened.book
    taken: tuple[PauseCause, str] | None = None
    try:
        async with opened.closing():
            try:
                with scoped(
                    account=stores,
                    book=book,
                    # The rate-limit and slot waits poll the cycle's pause too, as a loop's do.
                    abort_check=run_scope().abort_check if holding is None else holding.control.pause_requested,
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


def _open_pass(stores: Stores, pass_kind: MeasurementRole, ask: LaunchAsk, acting: str | None) -> _OpenedPass:
    job_registry, at = JobRegistry.attach(stores.jobs_dir), ask.at
    hop = None if at is None else at.hop
    (job,) = request_jobs(stores=stores, job_registry=job_registry, holder=ScoringPass(pass_kind), hop=hop)
    if job.queued:
        refuse_as_busy(job_registry, job)
    opening = Opening(stores, job_registry, job)
    holding: ProducerHold | None = None
    with ExitStack() as refused:
        refused.push(opening)
        if at is not None:
            holding = ProducerHold(stores, at.hop, scoring_pass=True, acting=() if acting is None else (acting,))
            refused.callback(holding.release)
            # What a producer gone since was asked stands no more, as a launch's RUNNING record voids it.
            stores.campaigns.void_inbox(at.hop)
            # The cycle's own file, never a bound ledger: the bracket is scanned there alone.
            close_dead_bench(stores, at.hop)
            # On a cycle, under the ceiling its next launch would run under.
            ceiling = next_launch_budget(cycle_config(stores, at).config, stores=stores, at=at)
            ask = ask._replace(declared=ceiling.only(MONEY_AXES).over(ask.declared))
        with job_registry.admission_gate():
            held = admit_money(ask, stores=stores, job_registry=job_registry, job=job)
        meters: CeilingMeter = "bill" if at is None else ceiling_meter(at.campaign.declaration.purpose)
        book = open_spend_book(held, stores=stores, hop=hop, meters=meters, opened=time.monotonic(), live=False)
        job_registry.move(job.job_id, LaunchMove.START)
        refused.pop_all()
    return _OpenedPass(opening, holding, book)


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


# The hold tree, the one money door: the account's wallet and what a launch may hold of it, the
# admission of every run, pass and paid call (its job's hold on the account, its claim of its cycle
# at its share of the campaign's ceiling, each a line of the account's book, as
# `money_admit.py::admit` decides it off one read of the account's money), and a set-limits move.


def campaign_share(stores: Stores, campaign: Campaign, running: Sequence[Job]) -> CampaignShare:
    """*campaign*'s ceiling as an admission shares it: what the campaign and each cycle a job of
    *running* landed on metered."""
    meter = ceiling_meter(campaign.declaration.purpose)
    return CampaignShare(
        ceiling=stores.campaigns.ceiling_of(campaign.campaign_id),
        meter=meter,
        spent=stores.campaigns.metered_spend(campaign.campaign_id, meter),
        landed=tuple(
            _landed(stores, job, on, meter)
            for job in running
            if (on := job.landed_on(stores.campaigns.workspace, campaign.campaign_id)) is not None
        ),
    )


def _landed(stores: Stores, job: Job, hop: CycleHop, meter: CeilingMeter | None) -> Landed:
    campaigns = stores.campaigns
    metered = NOTHING_METERED if meter is None else campaigns.cycle_metered(hop, meter)
    return Landed(job, hop, stores.charges.held_on(campaigns.ledger(hop)), metered)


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
    axes land. Whether the ceiling *at*'s cycle runs under, or its overshoot, moved: a change restating them moves
    nothing."""
    campaigns, campaign, hop = stores.campaigns, at.campaign, at.hop
    armed = campaigns.armed_budget(at)
    change = requested
    with job_registry.admission_gate():
        job = None if (holding := campaigns.holder(hop)) is None else holding.run
        # Rounds and a clock are no money: a change naming neither money axis reads no wallet.
        if requested.named & MONEY_AXES:
            money, running = _account_read(stores, job_registry)
            wallet = read_account_wallet(
                stores=stores,
                money=money,
                running=running,
                excluding_job_id=None if job is None else job.job_id,
                excluding_campaign=hop.campaign_id,
            )
            change, reserve = clamped(requested, wallet, sends, tier=tier_ceiling(stores))
            held = None if job is None else money.open.get(job.job_id)
            moved = [] if held is None else [held.restated(held.bound.over(reserve))]
            share = campaign_share(stores, campaign, running)
            stores.charges.file(*moved, *reshare(money, share, change, asked=requested))
    cycle = change.only(CYCLE_AXES)
    if overshoot == campaigns.read_standing_budget(hop).overshoot:
        overshoot = None
    if overshoot is not None:
        campaigns.append(hop, StandingBudgetRecord(budget=cycle, overshoot=overshoot))
    elif cycle.named:
        campaigns.append(hop, StandingBudgetRecord(budget=cycle))
    return overshoot is not None or campaigns.armed_budget(at) != armed


def _account_read(stores: Stores, job_registry: JobRegistry) -> tuple[Money, list[Job]]:
    """THE read of the account's money every door admits on, and the jobs in flight on it: it reads, never opens, the
    account (only a launch's slot door opens one, `request_jobs`)."""
    return stores.charges.money(), job_registry.list_holding_spend(user_id=str(stores.identity.user_id))


def admit_money(ask: LaunchAsk, *, stores: Stores, job_registry: JobRegistry, job: Job) -> HeldBudget:
    """THE door of every run's, arm's and pass's admission on a cycle on disk or none, under the admission gate its
    caller holds: its lines filed in one write (`_decided`)."""
    lines, held_budget = _decided(ask, stores=stores, job_registry=job_registry, job=job)
    stores.charges.file(*lines)
    job_registry.move(job.job_id, LaunchMove.ADMIT, granted=held_budget)
    return held_budget


def _decided(ask: LaunchAsk, *, stores: Stores, job_registry: JobRegistry, job: Job) -> tuple[list[Hold], HeldBudget]:
    """The account's money read once, with what `money_admit.py::admit` decides on beside it: the lines an admission
    files; a launch charges its account, a spawn its spawner's book."""
    money, running = _account_read(stores, job_registry)
    share = None if ask.campaign is None else campaign_share(stores, ask.campaign, running)
    on = None if ask.at is None else _landed(stores, job, ask.at.hop, None if share is None else share.meter)
    drawn: Launching | Spawned
    if ask.spawner is None:
        campaign_id = None if ask.campaign is None else ask.campaign.campaign_id
        wallet = read_account_wallet(
            stores=stores, money=money, running=running, excluding_job_id=job.job_id, excluding_campaign=campaign_id
        )
        drawn = Launching(wallet, tier_ceiling(stores))
    else:
        drawn = spawned_of(stores, ask.spawner, money)
    return admit(money, ask, job=job, campaign=share, on=on, drawn=drawn)


def spawned_of(stores: Stores, spawner: Spawner, money: Money) -> Spawned:
    """*spawner* as a run it spawns is admitted under it, as *money* stands: its hold draws on the
    hold the spawner's book draws on (`draws_on`)."""
    book = held(spawner.book, SpendBook)
    ledger = stores.charges.held_on(spawner.ledger)
    return Spawned(draws_on(book, money), book.left(money), spawner.kind, ledger)


def read_account_wallet(
    *,
    stores: Stores,
    money: Money,
    running: Sequence[Job],
    excluding_job_id: str | None = None,
    excluding_campaign: str | None = None,
) -> AccountWallet:
    """The account's wallet as *money* stands beside *running* (`_account_read`): its coupon, and
    the excluded campaign's own spend."""
    history = (
        ZERO_SPEND
        if excluding_campaign is None
        else campaign_spend(stores.base_dir, stores.charges, excluding_campaign).host
    )
    return held_wallet(
        money,
        read_coupon(stores),
        running,
        excluding=excluding_job_id,
        history=history,
        grace_usd=settings.UNPRICED_GRACE_USD,
    )


def account_wallet(stores: Stores) -> AccountWallet:
    """The wallet a fresh launch on this account is admitted against: what a check-in offers and
    ``/auth/coupon`` serves, so neither can say other than `money_admit.py::admit`."""
    money, running = _account_read(stores, JobRegistry.attach(stores.jobs_dir))
    return read_account_wallet(stores=stores, money=money, running=running)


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


def next_launch_budget(config: CampaignConfig, *, stores: Stores, at: CampaignCycle) -> Budget:
    declared, _ = declare_run_budget(
        config.optimization.budget, armed=stores.campaigns.armed_budget(at), requested=Budget()
    )
    return declared


def sends_on(stores: Stores, config: CampaignConfig, connector: Connector) -> tuple[Send, ...]:
    """What a run declaring *config* on *connector* sends, and who pays each: its cells on the providers its overlay
    lays (`cells_paid_by`), then each provider its `ManifestSelection.model_calls` name."""
    keys = stores.api_keys.load()
    calls = select_optimizer(config.optimization, stores.root).model_calls(config.judges)
    cells = (connector.priced_as(cfg)[1] for cfg in config.pipeline_overlay.values())
    return (
        BackendCells(connector.name, cells_paid_by(stores, connector, cells), connector.cells_priced),
        *(provider_send(keys, provider) for provider in dict.fromkeys(call.answered_by()[0] for _, call in calls)),
    )


def campaign_sends(stores: Stores, at: CampaignCycle) -> tuple[Send, ...]:
    """What a run or pass on *at* sends, under its resolved config and connector."""
    return sends_on(stores, cycle_config(stores, at).config, CONNECTORS.get(at.campaign.connector))


def draft_sends(stores: Stores, draft: DraftFile) -> tuple[Send, ...]:
    """What a Start sends, and who pays each."""
    source = draft_source(stores, draft)
    return sends_on(stores, source_config(stores, source), source.connector)
