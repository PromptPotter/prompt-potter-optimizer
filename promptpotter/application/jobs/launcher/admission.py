from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator, Callable, Iterator, Sequence
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager, contextmanager, suppress
from dataclasses import dataclass
from functools import cmp_to_key, partial
from typing import Any, NamedTuple, NoReturn, Protocol, assert_never

from promptpotter.application.account import account_of, account_or_opening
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
from promptpotter.domain.campaign import (
    Campaign,
    CampaignCycle,
    CampaignRefusedError,
    ceiling_meter,
)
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
    Launching,
    MoneyAsk,
    Send,
    Spawned,
    admit,
    admitting_before,
    clamped,
    held_wallet,
    job_hold,
    launch_contended,
    launch_refusal,
    reshare,
    sends_draw_coupon,
)
from promptpotter.domain.money_fold import Money
from promptpotter.domain.phases import PauseCause, RunState
from promptpotter.domain.records.money import StandingBudgetRecord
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
from promptpotter.infrastructure.llm.wallet import (
    cells_paid_by,
    paying_key,
    provider_send,
    read_coupon,
)
from promptpotter.infrastructure.run_scope import held, run_scope, scoped
from promptpotter.infrastructure.store.account_spend import campaign_spend
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_READ_ERRORS,
    definition_version,
    resolve_dataset,
)
from promptpotter.infrastructure.store.read_model import derived
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    ConflictError,
    MachineBusyError,
    PotterError,
    SendRefusedError,
)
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
        refused = launch_money_refusal(
            stores, account_wallet(stores), declared, campaign_sends(stores, at)
        )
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
        # In the order a wallet read ranks its siblings (`money_admit.py::admitting_before`): an
        # arm admitted before an earlier-ranked one still asked would read it contending.
        asks = sorted(zip(openings, declared, strict=True), key=cmp_to_key(_ranked))
        for opening, (budget, sends) in asks:
            opening.held = admit_money(
                budget,
                Budget(),
                stores=stores,
                job_registry=job_registry,
                job=opening.job,
                campaign=None,
                hop=None,
                step_rounds=None,
                sends=sends,
            )
        refused.pop_all()
    return openings


def _ranked(arm: tuple[Opening, object], other: tuple[Opening, object]) -> int:
    return admitting_before(other[0].job, arm[0].job) - admitting_before(arm[0].job, other[0].job)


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
        hold_id, reserve = opening.job_id, Budget()
        # Nothing is refused up front: `keyed_client` refuses a send no key pays or one past a
        # used-up coupon, and the book one past its headroom.
        key = paying_key(stores.api_keys.load(), provider)
        if key is not None and draws_coupon(key.paid_by):
            wallet = read_account_wallet(
                stores=stores,
                money=stores.charges.money(),
                running=job_registry.list_holding_spend(user_id=account_of(stores).user_id),
                excluding_job_id=hold_id,
            )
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
        if at is not None:
            # On a cycle, under the ceiling its next launch would run under.
            config = cycle_config(stores, at).config
            declared = (
                next_launch_budget(config, stores=stores, at=at).only(MONEY_AXES).over(declared)
            )
        with job_registry.admission_gate():
            held = admit_money(
                declared,
                Budget(),
                stores=stores,
                job_registry=job_registry,
                job=job,
                campaign=None if at is None else at.campaign,
                hop=None if at is None else at.hop,
                step_rounds=None,
                sends=sends,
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


def move_campaign_money(
    money: Budget, *, asked: Budget, stores: Stores, job_registry: JobRegistry, campaign: Campaign
) -> None:
    """A fresh mint's ceiling, stored once its campaign exists, under the admission gate."""
    with job_registry.admission_gate():
        running = job_registry.list_holding_spend(user_id=str(stores.identity.user_id))
        share = campaign_share(stores, campaign, running)
        stores.charges.file(*reshare(stores.charges.money(), share, money, asked=asked))


def change_budget(
    requested: Budget,
    *,
    overshoot: bool | None = None,
    stores: Stores,
    job_registry: JobRegistry,
    at: CampaignCycle,
    sends: tuple[Send, ...],
) -> bool:
    """Set-limits is an admission of the changed ceiling: the wallet read, the clamp, the reserve
    and the hold run under the one gate a launch admits under, so no admission between them goes
    unseen. Money moves the CAMPAIGN's ceiling, every live cycle's claim of it and its run's
    reserve, in one write on the account's book, before the cycle's own axes land. Whether the
    ceiling *at*'s cycle runs under, or its overshoot, moved: a change restating them moves
    nothing."""
    campaigns, campaign, hop = stores.campaigns, at.campaign, at.hop
    armed = campaigns.armed_budget(at)
    change = requested
    with job_registry.admission_gate():
        job = None if (holding := campaigns.holder(hop)) is None else holding.run
        # Rounds and a clock are no money: a change naming neither money axis reads no wallet.
        if requested.named & MONEY_AXES:
            money = stores.charges.money()
            running = job_registry.list_holding_spend(user_id=account_of(stores).user_id)
            wallet = read_account_wallet(
                stores=stores,
                money=money,
                running=running,
                excluding_job_id=None if job is None else job.job_id,
                excluding_campaign=hop.campaign_id,
            )
            change, reserve = clamped(requested, wallet, sends, tier=tier_ceiling(stores))
            reserved = money.job_holds(() if job is None else (job.job_id,))
            moved = [hold.restated(hold.bound.over(reserve)) for hold in reserved]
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


@dataclass(frozen=True, slots=True)
class LaunchAsk:
    """What a launch asks its money admission, as data its request states
    (`LaunchRequest.ask`) in the process its run holds in, a queued one's
    past its wait, so the budget admitted is the one the run starts under. *at* is none where its
    open mints the cycle: nothing to claim, and no seed or standing ceiling to read."""

    at: CampaignCycle | None
    campaign: Campaign | None
    declared: Budget
    armed: Budget
    requested: Budget
    step_rounds: int | None
    sends: tuple[Send, ...]
    # An inner run's spawner, whose book's room its ceiling is of and whose hold it draws on.
    spawner: Spawner | None = None

    def admit(self, *, stores: Stores, job_registry: JobRegistry, job: Job) -> HeldBudget:
        """Its claim held, under the admission gate its caller holds."""
        declared, asked = declare_run_budget(
            self.declared, armed=self.armed, requested=self.requested
        )
        return admit_money(
            declared,
            asked,
            stores=stores,
            job_registry=job_registry,
            job=job,
            campaign=self.campaign,
            hop=None if self.at is None else self.at.hop,
            step_rounds=self.step_rounds,
            sends=self.sends,
            spawner=self.spawner,
        )


def admit_money(
    declared: Budget,
    asked: Budget,
    *,
    stores: Stores,
    job_registry: JobRegistry,
    job: Job,
    campaign: Campaign | None,
    hop: CycleHop | None,
    step_rounds: int | None,
    sends: tuple[Send, ...],
    spawner: Spawner | None = None,
) -> HeldBudget:
    """THE door of every run's and pass's admission, under the admission gate its caller holds:
    the account's money read once, with what `money_admit.py::admit` decides on beside it, and its
    lines filed in one write. *campaign* is what it spends on, *hop* the cycle it claims, a run
    its *spawner*'s book spawned admitted against what that book has left."""
    money = stores.charges.money()
    running = job_registry.list_holding_spend(user_id=job.user_id)
    share = None if campaign is None else campaign_share(stores, campaign, running)
    meter = None if share is None else share.meter
    on = None if hop is None else _landed(stores, job, hop, meter)
    drawn: Launching | Spawned
    if spawner is None:
        # A launch charges its account, opened first where none is; a spawn, its spawner's.
        account_of(stores)
        wallet = read_account_wallet(
            stores=stores,
            money=money,
            running=running,
            excluding_job_id=job.job_id,
            excluding_campaign=None if campaign is None else campaign.campaign_id,
        )
        drawn = Launching(wallet, tier_ceiling(stores))
    else:
        drawn = spawned_of(stores, spawner, money)
    ask = MoneyAsk(job, declared, asked, sends, step_rounds, share, on, drawn)
    lines, held_budget = admit(money, ask)
    stores.charges.file(*lines)
    job_registry.move(job.job_id, LaunchMove.ADMIT)
    return held_budget


def spawned_of(stores: Stores, spawner: Spawner, money: Money) -> Spawned:
    """*spawner* as a run it spawns is admitted under it, as *money* stands: its hold draws on the
    hold the spawner's book draws on (`draws_on`)."""
    book = held(spawner.book, SpendBook)
    ledger = stores.charges.held_on(spawner.ledger)
    return Spawned(draws_on(book, money), book.money_left(money), spawner.kind, ledger)


def read_account_wallet(
    *,
    stores: Stores,
    money: Money,
    running: Sequence[Job],
    excluding_job_id: str | None = None,
    excluding_campaign: str | None = None,
) -> AccountWallet:
    """The account's wallet as *money* stands, beside *running*, the jobs in flight on it
    (`money_admit.py::held_wallet`): its coupon, and the excluded campaign's own spend."""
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
    running = JobRegistry.attach(stores.jobs_dir).list_holding_spend(
        user_id=account_or_opening(stores).user_id
    )
    return read_account_wallet(stores=stores, money=stores.charges.money(), running=running)


def launch_bound(wallet: AccountWallet, sends: tuple[Send, ...]) -> Budget:
    """The most a launch sending *sends* may declare before `money_admit.py::launch_admitted`
    refuses it whole."""
    if wallet.contended or not sends_draw_coupon(sends):
        return Budget()
    return wallet.headroom


def launch_money_refusal(
    stores: Stores, wallet: AccountWallet, declared: Budget, sends: tuple[Send, ...]
) -> SendRefusedError | None:
    """THE preflight a cycle's Start, a draft's Start and a fork's preview ask, with no slot: what
    `money_admit.py::launch_admitted` raises for a launch declaring *declared* and sending *sends*
    against *wallet* (`account_wallet`) on the account's tier."""
    return launch_refusal(wallet, declared, sends, tier=tier_ceiling(stores), refusing=None)


def declare_round_allowance(
    stores: Stores, hop: CycleHop, *, resumed_from_round: int, step_rounds: int | None
) -> None:
    """A launch's round allowance on the cycle's standing budget: one with none clears the last
    launch's."""
    campaigns = stores.campaigns
    pause_at_round = None if step_rounds is None else max(resumed_from_round - 1, 0) + step_rounds
    if campaigns.read_standing_budget(hop).pause_at_round != pause_at_round:
        campaigns.append(hop, StandingBudgetRecord(pause_at_round=pause_at_round))


def declare_run_budget(
    declared: Budget, *, armed: Budget, requested: Budget
) -> tuple[Budget, Budget]:
    """*declared* is the cycle's, its seed laid (`CycleConfig`), so composed BEFORE admission;
    second, the axes an operator named (*armed*: its campaign's and its cycle's, then
    *requested*)."""
    asked = armed.over(requested)
    return declared.over(asked), asked


def next_launch_budget(config: CampaignConfig, *, stores: Stores, at: CampaignCycle) -> Budget:
    declared, _ = declare_run_budget(
        config.optimization.budget, armed=stores.campaigns.armed_budget(at), requested=Budget()
    )
    return declared


def sends_on(stores: Stores, config: CampaignConfig, connector: Connector) -> tuple[Send, ...]:
    """What a run declaring *config* on *connector* sends, and who pays each: its cells on the
    providers its overlay lays (`cells_paid_by`), then each provider its
    `ManifestSelection.model_calls` name."""
    keys = stores.api_keys.load()
    calls = select_optimizer(config.optimization, stores.root).model_calls(config.judges)
    cells = (connector.priced_as(cfg)[1] for cfg in config.pipeline_overlay.values())
    return (
        BackendCells(
            connector.name, cells_paid_by(stores, connector, cells), connector.cells_priced
        ),
        *(
            provider_send(keys, provider)
            for provider in dict.fromkeys(call.answered_by()[0] for _, call in calls)
        ),
    )


def campaign_sends(stores: Stores, at: CampaignCycle) -> tuple[Send, ...]:
    """What a run or pass on *at* sends, under its resolved config and connector."""
    return sends_on(stores, cycle_config(stores, at).config, CONNECTORS.get(at.campaign.connector))


def draft_sends(stores: Stores, draft: DraftFile) -> tuple[Send, ...]:
    """What a Start sends, and who pays each."""
    source = draft_source(stores, draft)
    return sends_on(stores, source_config(stores, source), source.connector)
