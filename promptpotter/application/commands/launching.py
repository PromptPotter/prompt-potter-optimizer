import asyncio
import contextlib
import functools
from collections.abc import AsyncIterator, Iterator, Sequence
from contextlib import AbstractAsyncContextManager, AbstractContextManager, asynccontextmanager, contextmanager
from dataclasses import dataclass, field, replace
from typing import Any, NamedTuple
from uuid import uuid4

from promptpotter.application.bench.fork import carried, cut_operator_fork
from promptpotter.application.bench.task_context import Consultation, checkin_ask, checkin_output, run_checkin
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Dispatched
from promptpotter.application.cycle_addressing import resolve_cycle, resolve_subject
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    committed_task_context,
    documents_definition,
    effective_config,
)
from promptpotter.application.datasets.draft_build import origin_readiness
from promptpotter.application.datasets.draft_campaign import draft_ledger, mint_draft_id, owned_draft
from promptpotter.application.datasets.fork_draft import fork_ask, fork_lay, fork_press, held_cut
from promptpotter.application.datasets.startability import campaign_dataset, offered_dataset
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.head_to_head_price import UNPRICED, StartPreview, costs_text, panel_estimate, price_roots
from promptpotter.application.initialization.mint import (
    CyclePlan,
    OpenedSource,
    OriginIncompleteError,
    minting,
    open_draft,
    open_source,
    plans_under,
    refuse_unstartable,
    resolve_cycle_plan,
    resolve_resume,
    resumed_session,
    root_plans,
    root_purpose,
    root_source,
)
from promptpotter.application.initialization.roots import campaign_asked
from promptpotter.application.initialization.wiring import bind_cycle_session, laid_session
from promptpotter.application.jobs.launcher.admission import (
    Asked,
    admitted_budgets,
    admitted_off_loop,
    claim_place,
    paid_call,
    refuse_place,
    request_jobs,
    resume_ask,
    sends_on,
)
from promptpotter.application.jobs.launcher.opening import Opening, supersede_parent, untaken_parent
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.pipeline_resolve import (
    copied_start,
    cycle_config,
    draft_pipeline,
    draft_source,
    edited_prompts,
    source_served,
)
from promptpotter.application.preflight import refuse_unreachable
from promptpotter.application.runner.entry import JobAct
from promptpotter.application.scoring.sample_measurement import point_bound
from promptpotter.application.served_dashboard import current_caps
from promptpotter.application.session import Launch, Session
from promptpotter.application.views.readout import checkin_readout
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle, Optimize, ceiling_meter
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedJob
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    LaunchPayload,
    MintCampaignPayload,
    OpenForkDraftPayload,
    PaidAsShown,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
    StartForkPayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_config import CycleConfig
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.draft_edit import LookaheadPress, RootStart, StartAsked
from promptpotter.domain.job import CampaignLaunch, Job, LaunchCommand, Slot
from promptpotter.domain.money_admit import LaunchAsk, ProviderSend
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord
from promptpotter.domain.records.run_wiring import PayersRecord
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.run_handles import PressWait
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget, key_said
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.cycle_log import append
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments
from promptpotter.infrastructure.store.io import await_lock, make_dirs
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, NotFoundError, OperatorInputError, PotterError, SendRefusedError
from promptpotter.shared.identity import Asker


class Planned(NamedTuple):
    """One run a start begins: its cycle's plan, what it asks of money, the framing its press pays among it, the
    source its mint lands, none where its cycle or its parent stands already, and the description its framing is owed on
    (`description_owed`)."""

    plan: CyclePlan
    ask: LaunchAsk
    source: OpenedSource | None = None
    owed: str | None = None


def _payers(planned: Sequence[Planned]) -> list[str]:
    """The keys *planned* pays on, as `CampaignConfig.keys` names them."""
    sends = (send for each in planned for send in each.ask.sends)
    return sorted({send.named for send in sends if isinstance(send, ProviderSend) and send.named})


@dataclass(frozen=True, slots=True)
class _Start[P: CommandPayload]:
    """What one command asks to begin, whole when made (`start_of`), off disk alone: its preview and its handler read
    this one object."""

    stores: Stores
    payload: P
    command_id: str
    holders: tuple[CampaignLaunch, ...]
    # The campaign it runs in, a resume's and a fork's; and the cycle a resume runs, which any other start makes.
    campaign_id: str | None = None
    hop: CycleHop | None = None
    # A host's own.
    program: object | None = None
    rows: Sequence[Sample] | None = None
    documents: DefinitionDocuments | None = None
    # What it asks past its payload's subject: the payload itself, or the draft's own `start`.
    asks: StartAsked = field(default_factory=StartAsked)

    @property
    def lookahead(self) -> LookaheadPress | None:
        return self.payload.lookahead if isinstance(self.payload, LaunchPayload) else self.asks.lookahead

    def planned(self) -> AbstractAsyncContextManager[list[Planned]]:
        """What it begins, planned as a read on what its backend serves now: each refusal a plan owes is raised here."""
        raise NotImplementedError(type(self).__name__)

    @asynccontextmanager
    async def asked(self) -> AsyncIterator[list[Planned]]:
        """Planned as its press asks it, on the press's one wait for its backends (`RunScope.press`), then refused what
        its money refuses, less than one call may cost included (`LaunchAsk.least`), each plan put on the budget that
        answers (`mint.py::plans_under`) and refused what it cannot start on, and other keys than its page showed
        (`PaidAsShown`): nothing billed, held or written. Its
        place is no part of what an offer says: it frees with no line the offer is read again on."""
        with scoped(press=PressWait()):
            async with self.planned() as planned:
                for at, each in enumerate(planned):
                    plan, shortest = each.plan, min(each.plan.partition.search, key=lambda sample: len(sample.query))
                    if (least := await point_bound(plan.session, plan.origin_point, [shortest])) is not None:
                        planned[at] = each._replace(ask=each.ask._replace(least=least.budget))
                budgets = await asyncio.to_thread(admitted_budgets, self.stores, [each.ask for each in planned])
                for at, plan in enumerate(plans_under([each.plan for each in planned], budgets)):
                    planned[at] = planned[at]._replace(plan=plan)
                    refuse_unstartable(plan, owed=planned[at].owed)
                shown = self.payload.payers if isinstance(self.payload, PaidAsShown) else None
                if shown is not None and shown != (now := _payers(planned)):
                    was, pays = (", ".join(map(key_said, keys)) or "no key" for keys in (shown, now))
                    said = f"This start was shown paid on {was} and would now pay on {pays}, so nothing started."
                    raise ConflictError(f"{said} Look at Paid by, then start again.", code="payers_moved")
                yield planned

    def framed(self, planned: list[Planned]) -> AbstractAsyncContextManager[list[Planned]]:
        """*planned* past what its press pays before any run stands, for the block that asks its jobs."""
        return contextlib.nullcontext(planned)

    def making(self, planned: Sequence[Planned]) -> AbstractContextManager[Sequence[LaunchAsk]]:
        """What the runs of *planned* ask, each made in the step that asks its job (`request_jobs`), a raise there
        unmaking them."""
        return contextlib.nullcontext([each.ask for each in planned])


@asynccontextmanager
async def _bound(stores: Stores, at: CampaignCycle, program: object | None) -> AsyncIterator[Session]:
    """*at*'s session on what its backend serves now, that backend asked first."""
    dataset = campaign_dataset(stores, at.campaign)
    await refuse_unreachable(stores, dataset, CONNECTORS.get(at.campaign.connector), dataset.endpoint)
    async with bind_cycle_session(stores, at, dataset, program=program) as session:
        yield session


class _Resume(_Start[StartRunPayload]):
    @asynccontextmanager
    async def planned(self) -> AsyncIterator[list[Planned]]:
        stores, payload = self.stores, self.payload
        at, step = stores.campaigns.campaign_cycle(payload.hop), payload.step_rounds
        if (after := payload.mode.from_round) is not None:
            stores.campaigns.rewind_enters(at.hop, after)
        else:
            after = stores.campaigns.standing_rounds(at.hop, moment=None).last_closed
        if (limit := payload.budget.rounds) is not None and limit < (after or 0):
            raise OperatorInputError(
                f"Rounds already run: {after}. A limit of {limit} leaves this run none; name more."
            )
        ask = resume_ask(stores, at, payload.budget, None if step is None else (after or 0) + step, payload.keys)
        async with _bound(stores, at, self.program) as session:
            yield [Planned(resolve_resume(session, at.campaign, session.bank.samples), ask)]

    @contextmanager
    def making(self, planned: Sequence[Planned]) -> Iterator[Sequence[LaunchAsk]]:
        """The keys it names are its cycle's from here, for every later read; a limit it moves is `set-limits`' act."""
        stores, hop = self.stores, self.payload.hop
        if named := self.payload.keys:
            filed = cycle_config(stores, stores.campaigns.campaign_cycle(hop)).config.keys
            append(stores, hop, PayersRecord(keys=filed | named))
        was = current_caps(stores, hop).armed
        yield [each.ask for each in planned]
        if (now := current_caps(stores, hop).armed) != was:
            append(stores, hop, ArmActRecord(act=ArmAct.SET_LIMITS, command_id=self.command_id, was=was, now=now))


@dataclass(frozen=True, slots=True, kw_only=True)
class _Fork(_Start[StartForkPayload]):
    # What its draft holds, less what moves nothing off what it is cut from (`fork_draft.py::fork_press`).
    cut: OpenForkDraftPayload

    def laid(self) -> tuple[CampaignCycle, CycleConfig, LaunchAsk]:
        """Its parent, the cycle its cut will mint and what that asks of money, off disk alone."""
        parent = self.stores.campaigns.campaign_cycle(self.cut.hop)
        forked, step = fork_lay(self.stores, parent, self.cut), self.payload.step_rounds
        pause = None if step is None else step + (max(self.cut.round - 1, 0) if self.cut.keep_rounds else 0)
        return parent, forked.cycle, fork_ask(self.stores, parent, forked, self.cut)._replace(pause_at_round=pause)

    @asynccontextmanager
    async def planned(self) -> AsyncIterator[list[Planned]]:
        parent, laid, ask = self.laid()
        async with _bound(self.stores, parent, self.program) as session:
            forking = laid, self.command_id
            yield [Planned(resolve_resume(session, parent.campaign, session.bank.samples, forking=forking), ask)]

    @contextmanager
    def making(self, planned: Sequence[Planned]) -> Iterator[Sequence[LaunchAsk]]:
        stores = self.stores
        parent = stores.campaigns.campaign_cycle(self.cut.hop)
        fork = cut_operator_fork(stores, self.cut, planned[0].plan.cycle.spans[-1], self.command_id)
        try:
            yield [each.ask._replace(at=parent._replace(cycle_id=fork.cycle_id)) for each in planned]
        except BaseException:
            stores.campaigns.cleanup_stub_fork_if_empty(fork)
            raise
        stores.drafts.drop(self.payload.draft_id)


class _Mint(_Start[MintCampaignPayload | StartCheckinPayload]):
    """A start on a named dataset, or on a check-in's draft."""

    @property
    def task_text(self) -> str | None:
        return self.payload.task_text if isinstance(self.payload, MintCampaignPayload) else None

    @asynccontextmanager
    async def _opened(self) -> AsyncIterator[OpenedSource]:
        stores, payload = self.stores, self.payload
        if isinstance(payload, StartCheckinPayload):
            draft = owned_draft(stores, payload.draft_id)
            served = await source_served(stores, draft_source(stores, draft))
            if gaps := origin_readiness(draft, pipeline := draft_pipeline(stores, draft, served)).gaps:
                raise OriginIncompleteError(gaps)
            await refuse_unreachable(stores, None, served.connector, served.endpoint)
            source = open_draft(stores, draft, pipeline, served)
        else:
            documents = self.documents
            if documents is None:
                dataset = offered_dataset(stores, payload.dataset_name)
            else:
                dataset = await asyncio.to_thread(documents_definition, stores.dataset_roots, documents)
            typed = {} if payload.config is None else payload.config.stated
            layers = ConfigLayers(dataset.campaign_layers, typed, pressed=True)
            await refuse_unreachable(stores, dataset, dataset.owner, dataset.endpoint)
            source = open_source(stores, dataset, layers, program=self.program, rows=self.rows, documents=documents)
        async with source as opened:
            yield opened

    @asynccontextmanager
    async def planned(self) -> AsyncIterator[list[Planned]]:
        """What it mints: its named roots, else the one root its source declares, which stands in no campaign. A
        check-in's draft goes to its last, its turns having framed them all."""
        payload = self.payload
        drafted = payload.draft_id if isinstance(payload, StartCheckinPayload) else None
        async with self._opened() as opened:
            session = opened.session
            if (
                asked := _roots_asked(self.stores, self.holders[0].dataset_name, self.asks, self.command_id)
            ) is not None:
                plans = root_plans(
                    session,
                    asked.over(opened.layers),
                    asked.roots,
                    session.bank.samples,
                    campaign_name=asked.campaign_name,
                    compared=asked.compared,
                    copies=asked.copies,
                    start=opened.start,
                    press=self.command_id,
                )
            else:
                laid, config = laid_session(session, opened.layers)
                plans = [resolve_cycle_plan(laid, config, Optimize(), laid.bank.samples, start=opened.start)]
            plans[-1] = replace(plans[-1], adopting=drafted)
            # A fenced root's plan declares the act's budget; any other's keeps its own, and this launch asks the act's.
            requested = Budget() if asked is not None and asked.fenced else self.asks.budget
            # A copy keeps its source's; a draft of one shows them, so holds what is left of them.
            if (source := plans[0].copied) is not None and self.payload is self.asks:
                requested = carried(self.stores, source.root_hop, copied=True).over(requested)
            steps = payload.step_rounds if isinstance(payload, MintCampaignPayload) else None
            planned: list[Planned] = []
            for plan in plans:
                config = effective_config(plan.spec, self.stores.root)
                sends = sends_on(self.stores, plan.session.bound_resolution)
                declared = config.optimization.budget
                ask = LaunchAsk(None, None, declared, sends, requested=requested, pause_at_round=steps)
                # What the draft's turns billed lands with it, and counts where the ceiling reads the bill.
                if (lands := plan.adopting) is not None and ceiling_meter(plan.purpose) == "bill":
                    ask = ask._replace(drafted=self.stores.charges.held_on(self.stores.drafts.ledger(lands)))
                # One call frames each root that owes it.
                owed = description_owed(plan, self.task_text)
                if owed is not None and drafted is None and all(each.ask.call is None for each in planned):
                    framing = _framing_asked(plan.session, owed)
                    ask = ask._replace(call=await checkin_ask(framing, plan.session.store, config.keys))
                planned.append(Planned(plan, ask, opened, owed))
            yield planned

    @asynccontextmanager
    async def framed(self, planned: list[Planned]) -> AsyncIterator[list[Planned]]:
        """*planned* on the framing its press pays: its door's `task_text` frames this act alone; its dataset's own
        description is committed to the dataset under its framing claim, so a launch racing it waits there and reads that
        framing. Asked after every refusal its plans owe, so a refused launch pays nothing. The draft it is paid on goes
        at the block's end, which the first root it frames adopts."""
        if (payer := next((each for each in planned if each.ask.call is not None), None)) is None:
            yield planned
            return
        stores, session, task_text = payer.plan.session.store, payer.plan.session, self.task_text
        dataset, draft_id = session.measured_dataset, None
        call, description = payer.ask.call, payer.owed
        assert call is not None and description is not None, "a root asks the call its description owes"
        with contextlib.ExitStack() as paid:
            with await await_lock(stores.tenant_datasets.task_context_claim(dataset)):
                framing = TaskDecomposition() if task_text else committed_task_context(stores, session.dataset)
                if not framing:
                    paid.enter_context(stores.drafts.discarding(draft_id := mint_draft_id()))
                    make_dirs(stores.drafts.draft_dir(draft_id))
                    async with paid_call(stores, call, keys=payer.plan.cycle.config.keys):
                        framing = await _decomposed(session, draft_id, description)
                    framing.check_budget(source=f"the framing of {'its task text' if task_text else dataset}")
                    if not task_text:
                        stores.tenant_datasets.save_task_context(dataset, framing)
            yield [
                each
                if each.owed is None
                else each._replace(
                    plan=replace(each.plan.framed(framing), adopting=draft_id if each is payer else None),
                    ask=each.ask._replace(call=None),
                )
                for each in planned
            ]

    @contextmanager
    def making(self, planned: Sequence[Planned]) -> Iterator[Sequence[LaunchAsk]]:
        plans, source = [each.plan for each in planned], planned[0].source
        with minting(plans, source=source, command_id=self.command_id) as minted:
            yield [
                each.ask._replace(at=made.at, campaign=made.campaign)
                for each, made in zip(planned, minted, strict=True)
            ]


# What a launch command files, whose job this module acts.
_Launched = StartRunPayload | StartForkPayload | MintCampaignPayload | StartCheckinPayload


def start_of(
    stores: Stores,
    payload: _Launched,
    command_id: str,
    *,
    slot: Slot = "machine",
    program: object | None = None,
    rows: Sequence[Sample] | None = None,
    documents: DefinitionDocuments | None = None,
) -> _Resume | _Fork | _Mint:
    """THE one constructor of a start, off its command's *payload*."""
    if isinstance(payload, StartRunPayload):
        at = stores.campaigns.campaign_cycle(payload.hop)
        holder = CampaignLaunch(at.campaign.dataset_name, slot)
        return _Resume(stores, payload, command_id, (holder,), at.hop.campaign_id, at.hop, program)
    if isinstance(payload, StartForkPayload):
        asked = held_cut(owned_draft(stores, payload.draft_id))
        at = stores.campaigns.campaign_cycle(asked.hop)
        holder = CampaignLaunch(at.campaign.dataset_name, slot)
        asks = StartAsked(budget=asked.budget, lookahead=asked.lookahead)
        cut = fork_press(stores, at, asked)
        return _Fork(stores, payload, command_id, (holder,), at.hop.campaign_id, program=program, asks=asks, cut=cut)
    if isinstance(payload, StartCheckinPayload):
        # Named for its queue by a draft's label alone (`DraftFile.dataset_name`); every decision reads the draft.
        draft = owned_draft(stores, payload.draft_id)
        source = draft_source(stores, draft)
        holder, asks = CampaignLaunch(draft.dataset_name, slot), draft.start
        copied = copied_start(stores, draft, source.dataset)
        edited = draft.config or draft.fixed_answers is not None or len(asks.roots) != 1 or asks.roots[0].lays
        if copied is not None and not (edited or edited_prompts(draft.origin_prompts, copied.origin_prompts)):
            # Nothing it holds was changed: its source again, whole, as a mint that names it asks.
            roots = [asks.roots[0].model_copy(update={"from_": copied.came_from})]
            asks = MintCampaignPayload(dataset_name=draft.dataset_name, **{**dict(asks), "roots": roots})
    else:
        name = payload.dataset_name if documents else offered_dataset(stores, payload.dataset_name).name
        holder, asks = CampaignLaunch(name, slot), payload
    holders = tuple(replace(holder, label=root.label) for root in asks.roots) or (holder,)
    return _Mint(stores, payload, command_id, holders, program=program, rows=rows, documents=documents, asks=asks)


async def start_preview(
    stores: Stores, asked: StartCheckinPayload | StartForkPayload | MintCampaignPayload
) -> StartPreview:
    """The press a start posts as *asked*, the most it may cost and what an L4 one is expected to, for a draft or a named
    dataset: asked as its handler asks it (`_Start.asked`) and stopped there, so each refusal of its plan and its money
    withholds the press here."""
    # Named for no act, so the campaign its act would name holds nothing here either.
    start = start_of(stores, asked, uuid4().hex)
    try:
        async with start.asked() as planned:
            plans, tier = [each.plan for each in planned], tier_ceiling(stores)
            named = [each.ask.declared.over(each.ask.requested).usd for each in planned]
            cut = tier is not None and any(
                plan.budget.usd is not None and (usd is None or usd > plan.budget.usd)
                for plan, usd in zip(plans, named, strict=True)
            )
            price = unpriced = None
            try:
                price = price_roots(plans, on=_priced_on(stores, asked)) if start.asks.roots else None
            except OperatorInputError as unread:
                if unread.code not in UNPRICED:
                    raise
                unpriced = Refusal.of(unread)
            said = costs_text(plans, await panel_estimate(plans), tiered=cut)
            press = asked.model_copy(update={"payers": _payers(planned)})
            return StartPreview(press=press, costs=said, price=price, unpriced=unpriced)
    except (OperatorInputError, ConflictError, SendRefusedError) as refused:
        return StartPreview(press=None, refusal=Refusal.of(refused))


def _priced_on(stores: Stores, asked: StartCheckinPayload | StartForkPayload | MintCampaignPayload) -> str | None:
    """The dataset a campaign can buy its first cell on; none for an upload no Start committed."""
    if isinstance(asked, MintCampaignPayload):
        return asked.dataset_name
    draft = owned_draft(stores, asked.draft_id)
    return None if draft_source(stores, draft).dataset is None else draft.dataset_name


async def begin(dispatched: Dispatched[Any]) -> LaunchAnswer:
    """THE handler of every launch kind: refused what its place refuses, off disk, so no one waits on a backend to hear
    of a deploy, then what its plan and its money do (`_Start.asked`), then paid its framing (`_Start.framed`), then made
    and asked at the one door (`request_jobs`): the rest is each job's (`job_act`), in its own process or at the door that
    asked (`CommandCall.here`). One that waits holds neither place nor money, and its job takes them. Its depth is
    pressed for its job before any starts. Asking and starting each run to their end if their asker leaves, and any
    raise withdraws what it began (`Asked`). Called AFTER everything a person types."""
    dispatcher, call = dispatched.dispatcher, dispatched.call
    stores, jobs = dispatcher.stores, dispatcher.job_registry
    command = LaunchCommand(dispatched.command_id, Asker.of(stores.identity), dispatched.door)
    start = start_of(
        stores,
        dispatched.payload,
        dispatched.command_id,
        slot=call.slot,
        program=call.program,
        rows=call.rows,
        documents=call.documents,
    )

    def asked_of(planned: Sequence[Planned]) -> Asked:
        sweep(stores.root)
        return request_jobs(
            stores=stores,
            job_registry=jobs,
            holder=start.holders,
            asks=[each.ask for each in planned],
            making=start.making(planned),
            command=command,
            waits=waits,
        )

    def started() -> Asked:
        for job in asked.jobs:
            if call.here:
                jobs.adopt_here(job.job_id)
            elif job.admitted:
                jobs.start(job.job_id)
        jobs.promote()
        return asked

    waits = len(start.holders) == 1 and not call.no_wait
    await asyncio.to_thread(refuse_place, stores, jobs, start.holders, start.campaign_id, start.hop, waits=waits)
    asked = Asked()
    try:
        async with start.asked() as planned, start.framed(planned) as framed:
            asked = await admitted_off_loop(functools.partial(asked_of, framed))
            if (depth := start.lookahead) is not None:
                (hop,) = [job.hop for job in asked.jobs]
                assert hop is not None, "a launch holds a cycle"
                pressed = SetSampleLookaheadPayload(address=hop.address, **dict(depth))
                await dispatcher.dispatch(CommandCall(pressed, door=dispatched.door))
            await admitted_off_loop(started)
    except BaseException as gone:
        await asked.withdraw(gone)
        raise
    return LaunchAnswer(command_id=dispatched.command_id, launches=[LaunchedJob.of(job) for job in asked.jobs])


async def cancel_launch(dispatcher: CommandDispatcher, launched: list[Job], door: Door) -> None:
    """A launch's `cancel`, THE stop of a whole start at every door: each job in flight, one that waits ended
    (`JobRegistry.cancel_queued`), any other's run paused on the cycle it holds now, keyed by the job so a retried cancel
    acts once. No job's refusal keeps the stop from the next; the first one of a run still in flight is raised once every
    job was asked."""
    jobs, workspace = dispatcher.job_registry, dispatcher.stores.campaigns.workspace
    live = [job for job in launched if jobs.in_flight(job)]
    for job in live:
        if not job.runs_in(workspace):
            raise ConflictError(f"{job.what} runs in a workspace this caller does not hold", code="task_uncancellable")
    held = [job.job_id for job in live if not await asyncio.to_thread(jobs.cancel_queued, job.job_id)]
    refused: PotterError | None = None
    for job_id in held:
        while jobs.in_flight(job := jobs.known(job_id)):
            assert job.hop is not None, "a launch holds a cycle"
            pause = PauseCyclePayload(address=job.hop.address, reason="command cancelled")
            try:
                await dispatcher.dispatch(CommandCall(pause, f"cancel:{job_id}", door=door))
            except PotterError as exc:
                if (now := jobs.known(job_id)).hop != job.hop:
                    continue  # Its run moved onto a fork as it was asked.
                if jobs.in_flight(now):
                    refused = refused or exc
            break
    if refused is not None:
        raise refused


def description_owed(plan: CyclePlan, task_text: str | None) -> str | None:
    """Its door's *task_text* unless *plan* is framed on that text, else its dataset's own while it is framed on none;
    none under `task_framing: off`, nor for a copy, which keeps its source's framing."""
    session = plan.session
    if plan.copied is not None or plan.cycle.config.task_framing == "off":
        return None
    if task_text:
        return None if session.framing.raw_description == task_text else task_text
    if session.framing:
        return None
    return session.dataset.framing.description or None


def _framing_asked(session: Launch, description: str) -> Consultation:
    fields = {f for node in session.pipeline_read.declared_schema().prompt_nodes() for f in node.prompt_fields}
    return Consultation(
        "The user has provided a raw context description. Parse it into "
        f"structured Layer 1 prompt fields.\n\nContext:\n{description}",
        "Return a JSON object with exactly these keys. Be concise and actionable.",
        checkin_output(fields),
    )


async def _decomposed(session: Launch, draft_id: str, description: str) -> TaskDecomposition:
    stores, asked = session.store, _framing_asked(session, description)
    with checkin_readout(stores, draft_id), scoped(ledger=draft_ledger(stores, draft_id)):
        answer, _ = await run_checkin(asked, stores)
    return TaskDecomposition(**answer.task_context.model_dump(), raw_description=description)


async def _taken(dispatcher: CommandDispatcher, parent: CycleHop, fork: CycleHop, door: Door) -> None:
    """Superseding *fork* once its cycle opened, so one that fails leaves its parent running: its parent left on its own
    authority (its launch still queued withdrawn, else its run paused), then its act on it, from which the fork stands.
    A parent no job holds is asked no pause: no run would take one, and its refusal would read on a trail whose asker
    never asked it. One no pause reaches stays as it stands, its refusal the pause's own outcome, on the parent's log."""
    if (holder := dispatcher.stores.campaigns.holder(parent)) is not None and (
        not await asyncio.to_thread(dispatcher.job_registry.cancel_queued, holder.job.job_id)
    ):
        pause = PauseCyclePayload(address=parent.address, reason=f"superseded by fork {fork.cycle_id}")
        with contextlib.suppress(RefusalError):
            await dispatcher.dispatch(CommandCall(pause, door=door))
    await asyncio.to_thread(supersede_parent, dispatcher.stores, fork)


@dataclass(frozen=True, slots=True)
class _RootsAsked:
    """The roots one act starts, whichever command asked them: the campaign they join, and how they are read there."""

    roots: Sequence[RootStart]
    campaign_name: str
    # One comparison, whatever its count: admitted all or none.
    compared: bool
    budget: Budget
    # Its one root is its source again, whole.
    copies: bool = False
    # Each is fenced, so it declares the act's budget, as its fence does.
    fenced: bool = True

    def over(self, layers: ConfigLayers) -> ConfigLayers:
        budget = self.budget.model_dump(mode="json", exclude_unset=True)
        return layers.beside({"optimization": {"budget": budget}}) if self.fenced and budget else layers


def _roots_asked(stores: Stores, dataset_name: str, asks: StartAsked, command_id: str) -> _RootsAsked | None:
    """*asks*' roots, each source by its whole address, and the campaign they join (`campaign_asked`)."""
    if not asks.roots:
        return None
    roots, held = [], None
    for root in asks.roots:
        if root.from_ is not None:
            subject = Subject.parse_address(root.from_)
            address = (resolve_cycle if subject.cycle_id else resolve_subject)(stores, subject).address
            source = root_source(stores, address)[1]
            if source.dataset_name != dataset_name:
                raise OperatorInputError(
                    f"{address} measured {source.dataset_name}, this start {dataset_name}: start it on its own dataset"
                )
            root, held = root.model_copy(update={"from_": address}), source
        roots.append(root)
    compared, copies = len(roots) > 1, asks.copies
    named = campaign_asked(stores, asks.into, command_id, held if copies else None)
    own = Optimize() if held is None else held.declaration.purpose
    purpose = root_purpose(stores, named, own, compared=compared)
    # Started into a comparison it was never fenced in, it is that comparison's root, not its source again.
    copies = copies and purpose.kind == own.kind
    fenced = not copies and not isinstance(purpose, Optimize)
    return _RootsAsked(roots, named, compared=compared, copies=copies, fenced=fenced, budget=asks.budget)


def job_act(program: object | None = None) -> JobAct:
    """THE act of a job for the command it names, handed to its run (`runner/entry.py::run_job`) by whoever runs it:
    its own process, or the door that asked it (a host's on its own *program*). Read off its lines and its command's
    filing alone: one whose filing is gone refuses, and its rung is asked again, as its asker's account stands now. A job
    always runs a run that exists: its cycle is opened on what its backend serves now and drift-checked; one that waited
    then takes its place (`claim_place`). A raise is its job's refusal (its exit), never the cycle's stop: the cycle
    keeps the one it had."""

    @asynccontextmanager
    async def act(opening: Opening) -> AsyncIterator[Session]:
        stores, jobs = opening.stores, opening.job_registry
        job = jobs.known(opening.job_id)
        if (command := job.command) is None:
            raise RuntimeError(f"job {job.job_id} acts for no command, so no command's act runs it")
        book = await asyncio.to_thread(stores.commands.book)
        if (record := book.filing(command.command_id)) is None:
            raise NotFoundError(f"the command {command.command_id} job {job.job_id} acts for is gone")
        dispatcher, payload = CommandDispatcher(stores, jobs), record.payload
        assert isinstance(payload, _Launched), "a job acts a launch"
        await dispatcher.require_rung(payload)
        hop = job.hop
        assert hop is not None, "a launch holds a cycle"
        async with _bound(stores, at := stores.campaigns.campaign_cycle(hop), program) as bound:
            session = resumed_session(resolve_resume(bound, at.campaign, bound.bank.samples))
            # One whose place went meanwhile leaves it, its job in line again.
            if not (job.admitted or await asyncio.to_thread(claim_place, at, opening)):
                raise asyncio.CancelledError
            if (parent := await asyncio.to_thread(untaken_parent, stores, hop)) is not None:
                await _taken(dispatcher, parent, hop, command.door)
            yield session

    return act
