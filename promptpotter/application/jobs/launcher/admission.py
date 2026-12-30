import asyncio
import time
from collections.abc import AsyncIterator, Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import AbstractContextManager, AsyncExitStack, ExitStack, asynccontextmanager, nullcontext, suppress
from dataclasses import replace
from functools import partial
from types import TracebackType
from typing import Any, Self

from promptpotter.application.account import account_of
from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.jobs.launcher.opening import Opening, open_spend_book, refuse_taken_cycle
from promptpotter.application.jobs.quota import check_daily_quota, refused_place, slot_rate
from promptpotter.application.jobs.reaper import deaths_swept
from promptpotter.application.jobs.registry import JobRegistry, launch_interrupted
from promptpotter.application.pipeline_resolve import Resolution, cycle_config, home_files, resolved
from promptpotter.application.preflight import misplaced_key_refusal, refuse_off_tier
from promptpotter.application.run_phase_control import RunBoundary, close_dead_bench, run_control
from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.domain.campaign import Campaign, CampaignCycle, CampaignRefusedError, ceiling_meter
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.hierarchy import RunAdmission
from promptpotter.domain.job import CampaignLaunch, Job, JobHolder, LaunchCommand, PaidCall, ScoringPass
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.money_admit import (
    AccountWallet,
    BackendCells,
    CallAsk,
    LaunchAsk,
    Launching,
    OnCampaign,
    ProviderSend,
    Send,
    Spawned,
    admit,
    moved_limits,
    wallet_on,
)
from promptpotter.domain.money_fold import Money
from promptpotter.domain.phases import PauseCause, RunState
from promptpotter.domain.records.box import JobAsked, JobClaimed, asked_job
from promptpotter.domain.records.money import Hold, StandingBudgetRecord
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.spend import CYCLE_AXES, HOST, MONEY_AXES, Budget, HeldBudget, key_provider
from promptpotter.infrastructure.holders import in_flight, read_box
from promptpotter.infrastructure.llm.spend_book import SpendBook, draws_on
from promptpotter.infrastructure.llm.wallet import cells_paid_by, coupon_terms, provider_send, start_keys
from promptpotter.infrastructure.run_scope import held, scoped
from promptpotter.infrastructure.store.dataset_access import DEFINITION_READ_ERRORS, definition_places, resolve_dataset
from promptpotter.infrastructure.store.io import Listening, file_sig
from promptpotter.infrastructure.store.read_model import derived, derived_rows
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, DatasetAccessError, PotterError, SendRefusedError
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
    stores: Stores,
    at: CampaignCycle,
    requested: Budget = NO_REQUEST,
    pause_at_round: int | None = None,
    keys: Mapping[str, str] | None = None,
) -> LaunchAsk:
    """What a launch of *at* asks of money, off disk alone: its offer's and its start's, on *keys* laid over its own,
    refused where they would pay nothing or carry it off its tier."""
    res = resolved(stores, at)
    if keys:
        res = res.overlaid(Layer("start", {"keys": dict(keys)}))
        if (misplaced := misplaced_key_refusal(res)) is not None:
            raise misplaced
        refuse_off_tier(res, None, stores)
    declared = res.cycle.config.optimization.budget.over(stores.campaigns.read_standing_budget(at.hop).budget)
    return LaunchAsk(at, at.campaign, declared, sends_on(stores, res), requested, pause_at_round)


def _on_other_keys(stores: Stores, at: CampaignCycle, ask: LaunchAsk) -> tuple[dict[str, str], LaunchAsk] | None:
    """*ask* on the keys a new start files, at each place it pays on the box's or on none held; None where it has them
    or they refuse it."""
    laid, start = cycle_config(stores, at).config.keys, start_keys(stores)
    places = {send.provider: send.provider for send in ask.sends if isinstance(send, ProviderSend)}
    places |= {place: key_provider(key) for place, key in laid.items()}
    short = {at: on for at, on in places.items() if provider_send(stores, laid, at, on).payer in (None, HOST)}
    keys = {place: start[on] for place, on in short.items() if on in start and start[on] != laid.get(place)}
    try:
        return (keys, resume_ask(stores, at, keys=keys)) if keys else None
    except PotterError:
        return None


def _money_offers(
    stores: Stores, campaign: Campaign | None, asks: Iterable[LaunchAsk], *, stacked: bool
) -> Iterator[PotterError | Budget]:
    """What each of *asks* would be admitted to run on now on *campaign*, or what refuses it its money (`admit`), nothing
    filed and the account's money read once for them all; *stacked*, each on what the ones before it leave. One whose
    press makes its campaign is asked on what its draft billed, which that campaign counts."""
    money = stores.charges.money()
    drawn = Launching(coupon_terms(host=stores.identity.host), tier_ceiling(stores))
    on = None if campaign is None else on_campaign(stores, campaign)
    for ask in asks:
        try:
            lines, held = admit(money, ask, job=None, on=on or OnCampaign(ask.drafted, ask.meter, None), drawn=drawn)
        except PotterError as refused:
            yield refused
            continue
        assert held is not None, "an offer is asked as one that starts"
        yield held.admitted
        money = money.filing(lines) if stacked else money


def admitted_budgets(stores: Stores, asks: Sequence[LaunchAsk]) -> list[Budget]:
    """THE budget each of *asks* would run on, what its press names under what its campaign and its account allow, each on
    what the ones before it leave; one on a campaign is asked alone. Raises the first one's refusal."""
    on, budgets = next((ask.campaign for ask in asks if ask.campaign is not None), None), list[Budget]()
    for answer in _money_offers(stores, on, asks, stacked=True):
        if isinstance(answer, PotterError):
            raise answer
        budgets.append(answer)
    return budgets


def refuse_place(
    stores: Stores,
    job_registry: JobRegistry,
    holders: Sequence[JobHolder],
    campaign_id: str | None,
    hop: CycleHop | None,
    *,
    waits: bool,
    command: LaunchCommand | None = None,
    after: tuple[str, ...] = (),
) -> tuple[list[JobAsked], bool]:
    """THE refusals of a place, off disk alone: a deploy or a landing under way, what the campaign *campaign_id* and its
    cycle *hop* refuse (`refuse_on`), the account's rate, its day and, but for an ask that *waits*, the limit that
    leaves no place for each of *holders* (`JobRegistry.placed`), the jobs it starts *after* among them
    (`waits_after`). Past them, each one's first line, unfiled, and whether it has its place now."""
    holder, count, mints = holders[0], len(holders), campaign_id is None
    job_registry.refuse_closed(holder)
    refuse_on(stores, holder, campaign_id, hop)
    slot_rate(stores, holder, mints=mints, asked=count, take=False)
    # A scoring pass is load, never a campaign the concurrent and daily ceilings count.
    if isinstance(holder, CampaignLaunch) and holder.slot == "machine":
        check_daily_quota(stores=stores, job_registry=job_registry, mints=mints, launches=count)
    lines = [
        job_registry.asking(
            user_id=str(stores.identity.user_id),
            principal_id=acting_principal(stores.identity).id,
            workspace=stores.campaigns.workspace,
            holder=seat,
            command=command,
            mints=mints and isinstance(seat, CampaignLaunch),
            after=after,
        )
        for seat in holders
    ]
    placed = job_registry.placed(jobs := [asked_job(line) for line in lines])
    if not (starts := all(job in placed for job in jobs)) and not waits:
        raise refused_place(stores, job_registry, jobs)
    return lines, starts


def refuse_on(
    stores: Stores, holder: JobHolder, campaign_id: str | None, hop: CycleHop | None, *, own_job: str | None = None
) -> None:
    """What the campaign and the cycle a job is asked on refuse: the campaign's own, the cycle's run state, another job
    on it. A spawner's seat asks its campaign and its run itself: their refusal is a cell's."""
    if holder.slot != "spawner":
        if (
            campaign_id is not None
            and (barred := campaign_refusal(stores, stores.campaigns.campaign(campaign_id))) is not None
        ):
            raise barred
        launched = hop if isinstance(holder, CampaignLaunch) else None
        if launched and (left := stores.campaigns.run_state(launched, own_job=own_job).start_refusal) is not None:
            raise RefusalError(left)
    if hop is not None:
        refuse_taken_cycle(stores, hop, own_job=own_job)


def open_jobs(stores: Stores) -> dict[str, tuple[Job, bool]]:
    """Each job of the store's cycles no END line closed, by its id, as its lines leave it, and whether it is in
    flight: what a read of a run stands on beside its ledger, since a line of the box log marks no store."""
    jobs = (job for job in read_box(stores.jobs_dir).jobs.values() if job.hop is not None and not job.released)
    own = (job for job in jobs if job.runs_in(stores.campaigns.workspace))
    return {job.job_id: (job, in_flight(stores.jobs_dir, job)) for job in own}


def run_marks(
    stores: Stores, campaign: Campaign, runs_on: Mapping[CycleHop, str]
) -> dict[CycleHop, tuple[object, ...]]:
    """What the reads of each cycle's head stand on, by the cycle its line runs on now, taken before any is made: its
    ledger, the presses asked of it, its last claim and that job while it is open (`open_jobs`), then what its
    campaign's cycles share, read once for them all: the campaign, its refusal and ceiling, and each file they read
    past their records. A clock grades a cycle a job holds, so its mark equals no other."""
    ledgers = {hop: file_sig(stores.campaigns.ledger(hop)) for hop in runs_on}
    files = [(path, file_sig(path)) for path in (*home_files(stores.root), stores.api_keys.path)]
    barred, ceiling = campaign_refusal(stores, campaign), stores.campaigns.read_campaign_ceiling(campaign)
    shared = campaign, barred and Refusal.of(barred), ceiling, files
    book, jobs = stores.commands.book(), open_jobs(stores)
    marks: dict[CycleHop, tuple[object, ...]] = {}
    for hop, live in runs_on.items():
        claimer = stores.campaigns.claimer(hop)
        held = jobs.get(claimer or "")
        clock = object() if held is not None and held[1] and held[0].hop == hop else None
        marks[hop] = ledgers[hop], live, book.controls(stores.campaigns.subject(hop)), claimer, held, clock, shared
    return marks


def admissions(
    stores: Stores, campaign: Campaign, marks: Mapping[CycleHop, object]
) -> dict[CycleHop, tuple[RunState, RunAdmission]]:
    """Each cycle's run state and its launch half, its reader's kinds joined (the read's own `stores.identity`) and, where
    it offers a launch, what refuses its press and moves a log its reader hears: its campaign, its cycle and its money.
    A deploy is the machine's own notice (`machine_status.py::machine_notice`). What a cycle asks is kept while its
    mark (`run_marks`) stands; the money, which every bill moves, is read once for them all. A launch its filed key alone
    refuses is offered on another the account holds, by name."""

    def asked(hop: CycleHop) -> tuple[RunState, LaunchAsk | Refusal | None]:
        run = stores.campaigns.run_state(hop)
        if not RunAdmission.launches(run):
            return run, None
        try:
            refuse_on(stores, CampaignLaunch(campaign.dataset_name, slot="machine"), hop.campaign_id, hop)
            return run, resume_ask(stores, CampaignCycle(campaign, hop.cycle_id))
        except PotterError as refused:
            return run, Refusal.of(refused)

    def refused(asks: Mapping[CycleHop, LaunchAsk]) -> dict[CycleHop, PotterError]:
        # Cycles whose asks differ in no more than their cycle are refused alike, so each such ask is made once.
        alike = {ask[2:]: ask for ask in asks.values()}
        said: dict[tuple[object, ...], PotterError | Budget]
        try:
            answers = _money_offers(stores, campaign, alike.values(), stacked=False) if alike else ()
            said = dict(zip(alike, answers, strict=True))
        except PotterError as unread:
            said = dict.fromkeys(alike, unread)
        return {hop: why for hop, ask in asks.items() if isinstance(why := said[ask[2:]], PotterError)}

    rows = derived_rows(("launch asks", stores.base_dir, campaign.campaign_id), marks, asked, lambda _: ())
    kinds = filable(stores.identity)
    # A reader who may start nothing is told so, never what refuses a start.
    starts = rows if CommandKind.START_RUN in kinds else {}
    asks = {hop: ask for hop, (_, ask) in starts.items() if isinstance(ask, LaunchAsk)}
    short = refused(asks)
    keyless = [hop for hop, why in short.items() if isinstance(why, SendRefusedError) and why.tab == "keys"]
    others = {hop: _on_other_keys(stores, CampaignCycle(campaign, hop.cycle_id), asks[hop]) for hop in keyless}
    moved = {hop: other for hop, other in others.items() if other is not None}
    still = refused({hop: ask for hop, (_, ask) in moved.items()})
    on = {hop: keys for hop, (keys, _) in moved.items() if hop not in still}
    barred = {hop: ask for hop, (_, ask) in starts.items() if isinstance(ask, Refusal)}
    barred |= {hop: Refusal.of(why) for hop, why in short.items() if hop not in on}
    return {
        hop: (run, RunAdmission.of(run, launch_refusal=barred.get(hop), keys=on.get(hop, {}), filable=kinds))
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
        """Each job this process holds, by its exit; then each other one that waits. One its own process took runs on."""
        if exc is None:
            return
        with ExitStack() as every:
            for opening in self:
                every.callback(opening.job_registry.cancel_queued, opening.job_id)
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
    making: AbstractContextManager[Sequence[LaunchAsk]] | None = None,
    command: LaunchCommand | None = None,
    waits: bool = False,
) -> Asked:
    """THE door of every job, whatever its slot (`Job.holds_slot`): one job per *holder* (a comparison's roots, each
    naming its label), each its `Opening`, its place, the run it is *making*, once nothing refuses it a place or its
    money, its money (`_granted`) and that run's own limits (`_limited`), taken in one step or none of them. Where it
    has no place yet a lone launch that *waits* is asked on its run, holding what it names alone (`claim_place`), and a
    pass that does is asked nothing, for its process to ask again (`paid_pass`); N asked together never wait, so no root
    searches while a sibling waits on another machine."""
    holders = holder if isinstance(holder, Sequence) else (holder,)
    assert len(holders) == 1 or not waits, "jobs asked together never wait"
    assert len({one.slot for one in holders}) == 1, "jobs asked together run on one slot"
    holder, first = holders[0], asks[0]
    campaign_id = None if first.campaign is None else first.campaign.campaign_id
    mints = isinstance(holder, CampaignLaunch) and campaign_id is None
    launches = isinstance(holder, CampaignLaunch) and holder.slot != "spawner"
    # Before the gate, which waits on no account's age; a launch opens its account, which no listing's ask does.
    if isinstance(holder, CampaignLaunch) and holder.slot == "machine":
        account_of(stores)
    stores.charges.ready()
    # ONE gate: the quota count, the slot count and the money come off the same on-disk jobs and book. An L4 seat is
    # its admitted outer run's work, so it waits its turn: refused, it is a hole that stops the run.
    with job_registry.admission_gate(launching=holder.slot != "spawner"), Asked() as asked:
        stores.charges.close_ended()
        hop = None if first.at is None else first.at.hop
        after = waits_after(stores, first)
        lines, starts = refuse_place(
            stores, job_registry, holders, campaign_id, hop, waits=waits, command=command, after=after
        )
        if isinstance(holder, ScoringPass) and not starts:
            return asked
        if launches:
            admitted_budgets(stores, asks)
        with making or nullcontext(asks) as made:
            for line, ask in zip(lines, made, strict=True):
                granted = _granted(ask, asked_job(line), stores, starts=starts)
                if launches:
                    _limited(stores, ask)
                asked.jobs.append(job_registry.ask(line, None if ask.at is None else ask.at.hop, granted))
                asked.append(Opening(stores, job_registry, line.job_id))
            slot_rate(stores, holder, mints=mints, asked=len(holders), take=True)
        return asked


def waits_after(stores: Stores, ask: LaunchAsk) -> tuple[str, ...]:
    """THE jobs that end before *ask*'s starts, off the account's book: where it brings no money of its own to a ceiling,
    each on its campaign, running or waiting, but the one on the cycle it takes the place of."""
    if ask.campaign is None or ask.requested.only(MONEY_AXES).named:
        return ()
    on, money = on_campaign(stores, ask.campaign), stores.charges.money()
    if not on.ceiling(money, ask.declared).capping.named:
        return ()
    return tuple(job for job, run in money.runs(on.directory).items() if run.ledger != ask.supersedes)


def _granted(ask: LaunchAsk, job: Job, stores: Stores, *, starts: bool = True) -> HeldBudget | None:
    """THE money admission of every run, arm, pass and paid call, under the gate that gives *job* its place, or, before
    it *starts*, its claim of its cycle (`holders.py::holder_of`): `money_admit.py::admit` deciding on the account's
    money in the write that files what it takes. A launch charges its account, a spawn its spawner's book."""
    on = None if ask.campaign is None else on_campaign(stores, ask.campaign, None if ask.at is None else ask.at.hop)
    launching = Launching(coupon_terms(host=stores.identity.host), tier_ceiling(stores))

    def admitted() -> tuple[list[Hold], HeldBudget | None]:
        money = stores.charges.money()
        drawn = launching if ask.spawner is None else spawned_of(stores, ask.spawner, money)
        return admit(money, ask, job=job, on=on, drawn=drawn, starts=starts)

    return stores.charges.take(admitted)


def _limited(stores: Stores, ask: LaunchAsk) -> None:
    """The limits *ask*'s press named for its cycle alone, its own axes and its round allowance, where every reader and
    every later launch reads them, a press with none clearing the last one's."""
    assert ask.at is not None, "a launch is asked on its run"
    hop, cycle = ask.at.hop, ask.requested.only(CYCLE_AXES)
    if cycle.named or stores.campaigns.read_standing_budget(hop).pause_at_round != ask.pause_at_round:
        stores.campaigns.append(hop, StandingBudgetRecord(budget=cycle, pause_at_round=ask.pause_at_round))


def claim_place(at: CampaignCycle, opening: Opening) -> bool:
    """A waiting job's turn on *at*: its place and its money in one step, under the limits its run holds then and the
    purse its claim kept, what its campaign and its cycle refuse asked again. Where its place went to another since, or
    it was withdrawn, ``False``: this process leaves it."""
    stores, jobs = opening.stores, opening.job_registry
    # Work asked already waits its turn at the gate, as long as it is held.
    stores.charges.ready()
    with jobs.admission_gate():
        job = jobs.known(opening.job_id)
        if job not in jobs.placed():
            jobs.untaken(job.job_id, None)
            return False
        refuse_on(stores, job.holder, None if job.hop is None else job.hop.campaign_id, job.hop, own_job=job.job_id)
        stores.charges.close_ended()
        granted = _granted(resume_ask(stores, at), job, stores)
        assert granted is not None, "a job at its turn starts"
        jobs.move(JobClaimed(job_id=job.job_id, granted=granted))
        return True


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


@asynccontextmanager
async def paid_call(stores: Stores, call: CallAsk, *, keys: Mapping[str, str]) -> AsyncIterator[None]:
    """*call* on no cycle and beside no run, slotless so a chat turn never queues behind campaigns: a job whose hold its
    sends draw on, closed with it or by its dead producer's reap."""

    def admitted() -> Asked:
        ask, job_registry = LaunchAsk(None, None, Budget(), (), call=call), JobRegistry.attach(stores.jobs_dir)
        return request_jobs(stores=stores, job_registry=job_registry, holder=PaidCall(), asks=(ask,))

    async with (await admitted_off_loop(admitted))[0] as opening:
        await asyncio.to_thread(opening.start)
        # Its job's own hold, under no ceiling.
        book = SpendBook(charges=stores.charges, hold_id=opening.job_id, metered_on=None, meters="bill")
        with scoped(account=stores, keys=keys, book=book):
            yield


class PassStoppedError(ConflictError):
    """A pause reached the pass: what it measured is banked, and a rerun replays it."""

    code = "pass_stopped"


@asynccontextmanager
async def paid_pass(
    *, stores: Stores, pass_kind: MeasurementRole, at: CampaignCycle, acting: str
) -> AsyncIterator[SpendBook]:
    """Under the ceiling *at*'s next launch would run under, once its place is free: it brings its campaign no money, so
    it waits for the runs there (`waits_after`) as a launch that names none does, and for its slot, holding nothing. It
    holds the cycle, so the one pause stops it; *acting* is the command it acts for, whose `cancel` stops it too, waiting
    or not. Opened and closed off the loop: both wait on the gate."""
    config, holder = (await asyncio.to_thread(cycle_config, stores, at)).config, ScoringPass(pass_kind)
    ask, job_registry = await asyncio.to_thread(resume_ask, stores, at), JobRegistry.attach(stores.jobs_dir)
    ask = ask._replace(declared=ask.declared.only(MONEY_AXES))
    asks = partial(request_jobs, stores=stores, job_registry=job_registry, holder=holder, asks=(ask,), waits=True)
    opener = run_control()
    control = replace(opener, commands=stores.commands, acting=(*opener.acting, acting))
    async with deaths_swept(stores.root):
        with Listening() as place:
            while True:
                place.listen(stores.jobs_dir / BOX_LOG_FILE, *control.rung_by)
                if (stopped := control.take_pause()) is not None:
                    said = f"The pass stopped while it waited for its turn: {stopped[1]}. Nothing was sent."
                    raise PassStoppedError(said)
                if asked := await admitted_off_loop(asks):
                    break
                await place.rung()
    taken: tuple[PauseCause, str] | None = None
    try:
        async with AsyncExitStack() as closing:
            closing.push_async_exit(asked[0])
            holding = await asyncio.to_thread(RunBoundary, stores, at.hop, acting=(acting,))
            # What the pass was asked and never took voided while its job holds the cycle, then the release.
            released = closing.pop_all()
            closing.push_async_exit(released)
            closing.push_async_callback(asyncio.to_thread, holding.release)
            book = await asyncio.to_thread(_started, asked[0], at)
            try:
                # The rate-limit and slot waits poll the cycle's pause too, as a loop's do.
                with scoped(account=stores, keys=config.keys, book=book, pause=holding.control):
                    yield book
            except BaseException as exc:
                # Taken only on the stop it made on it, while its job still holds.
                if launch_interrupted(exc):
                    taken = await asyncio.to_thread(holding.control.take_pause)
                raise
    except BaseException:
        if taken is not None:
            raise PassStoppedError(
                f"The {pass_kind} pass stopped: {taken[1]}. Every cell it measured is banked, and a rerun replays them."
            ) from None
        raise


def _started(opening: Opening, at: CampaignCycle) -> SpendBook:
    """A pass admitted at the door, STARTed: what a producer gone since was asked stands no more (as a launch's RUNNING
    record voids it) and a dead bench's bracket is closed on the cycle's own file."""
    stores, meters = opening.stores, ceiling_meter(at.campaign.declaration.purpose)
    stores.campaigns.settle_inbox(at.hop)
    close_dead_bench(stores, at.hop)
    book = open_spend_book(
        opening.granted, stores=stores, hop=at.hop, meters=meters, opened=time.monotonic(), live=False
    )
    opening.start()
    return book


def on_campaign(stores: Stores, campaign: Campaign, hop: CycleHop | None = None) -> OnCampaign:
    """*campaign* as an admission reads its ceiling, and the ledger of the cycle *hop* it claims. Read under the gate
    every destroyer takes: a deleted campaign has none."""
    stores.campaigns.campaign(campaign.campaign_id)
    held_on = stores.charges.held_on
    return OnCampaign(
        held_on(stores.campaigns.campaign_root_dir(campaign.campaign_id)),
        ceiling_meter(campaign.declaration.purpose),
        None if hop is None else held_on(stores.campaigns.ledger(hop)),
    )


def change_budget(
    requested: Budget,
    *,
    overshoot: bool | None = None,
    stores: Stores,
    job_registry: JobRegistry,
    at: CampaignCycle,
    sends: tuple[Send, ...],
) -> bool:
    """Set-limits is an admission of the changed ceiling, under the one gate a launch admits under. Money moves the
    campaign's ceiling by the one amount it is pressed on and what the runs drawing on that take of the coupon
    (`moved_limits`), in the write that read them, before the cycle's own axes land under the same gate; a cycle its
    fork superseded is refused, naming the fork. Whether the ceiling *at*'s cycle runs under, or its overshoot, moved."""
    campaigns, hop = stores.campaigns, at.hop
    armed = campaigns.armed_budget(at)
    with job_registry.admission_gate():
        if (left := campaigns.run_state(hop).superseded_refusal) is not None:
            raise RefusalError(left)
        # Rounds and a clock are no money: a change naming neither money axis reads no wallet.
        if requested.named & MONEY_AXES:
            on, pressed = on_campaign(stores, at.campaign), campaigns.claimer(hop)
            launching = Launching(coupon_terms(host=stores.identity.host), tier_ceiling(stores))
            stores.charges.take(
                lambda: (moved_limits(stores.charges.money(), on, requested, sends, launching, pressed=pressed), None)
            )
        cycle = requested.only(CYCLE_AXES)
        if overshoot == campaigns.read_standing_budget(hop).overshoot:
            overshoot = None
        if overshoot is not None:
            campaigns.append(hop, StandingBudgetRecord(budget=cycle, overshoot=overshoot))
        elif cycle.named:
            campaigns.append(hop, StandingBudgetRecord(budget=cycle))
    return overshoot is not None or campaigns.armed_budget(at) != armed


def spawned_of(stores: Stores, spawner: Spawner, money: Money) -> Spawned:
    """*spawner* as a run it spawns is admitted under it, as *money* stands: its hold draws on the
    hold the spawner's book draws on (`draws_on`)."""
    ledger = stores.charges.held_on(spawner.ledger)
    return Spawned(draws_on(held(spawner.book, SpendBook), money), spawner.kind, ledger)


def account_wallet(stores: Stores) -> AccountWallet:
    """The wallet a fresh launch on this account is admitted against: what a check-in offers and
    ``/auth/coupon`` serves, so neither can say other than `money_admit.py::admit`."""
    money = stores.charges.money()
    return wallet_on(money, coupon_terms(host=stores.identity.host))


def sends_on(stores: Stores, res: Resolution) -> tuple[Send, ...]:
    """What a run of *res* sends, and who pays each: what its cells send at each place, the cells as one
    (`cells_paid_by`), then its optimizer's and graders' calls."""
    keys, connector, places = res.cycle.config.keys, res.connector, res.cell_places(res.params)
    cells = BackendCells(connector.name, cells_paid_by(stores, keys, places), connector.cells_priced)
    keyed, called = ([provider_send(stores, keys, at, on) for at, on in at if on] for at in (places, res.called_places))
    return tuple(dict.fromkeys((*keyed, cells, *called)))


def campaign_sends(stores: Stores, at: CampaignCycle) -> tuple[Send, ...]:
    """What a run or pass on *at* sends, off its records."""
    return sends_on(stores, resolved(stores, at))
