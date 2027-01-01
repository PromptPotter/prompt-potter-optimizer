import asyncio
import contextlib
import functools
from collections.abc import AsyncIterator, Iterator, Sequence
from contextlib import AbstractAsyncContextManager, AbstractContextManager, asynccontextmanager, contextmanager
from dataclasses import dataclass, field, replace
from typing import Any, NamedTuple
from uuid import uuid4

from promptpotter.application.bench.fork import cut_operator_fork, fork_config, fork_remainder, named_candidate
from promptpotter.application.bench.task_context import Consultation, checkin_ask, checkin_output, run_checkin
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Dispatched
from promptpotter.application.cycle_addressing import resolve_cycle, resolve_subject
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    committed_task_context,
    documents_definition,
    effective_config,
)
from promptpotter.application.datasets.draft_campaign import draft_ledger, mint_draft_id, owned_draft
from promptpotter.application.datasets.startability import campaign_dataset, offered_dataset
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.head_to_head_price import (
    UNPRICED,
    StartPreview,
    costs_text,
    panel_estimate,
    price_roots,
    start_cost,
)
from promptpotter.application.initialization.mint import (
    CyclePlan,
    OpenedSource,
    assert_origin_ready,
    minting,
    open_draft,
    open_source,
    refuse_untasked,
    resolve_cycle_plan,
    resolve_resume,
    resumed_session,
    root_plans,
    root_purpose,
    root_source,
)
from promptpotter.application.initialization.roots import campaign_asked
from promptpotter.application.initialization.wiring import bind_cycle_session, laid_session
from promptpotter.application.intelligence.earned_blocks import pool_entries
from promptpotter.application.jobs.launcher.admission import (
    Asked,
    account_wallet,
    admitted_off_loop,
    claim_place,
    paid_call,
    refuse_money,
    refuse_place,
    request_jobs,
    resume_ask,
    sends_on,
)
from promptpotter.application.jobs.launcher.opening import Opening, supersede_parent, untaken_parent
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.pipeline_resolve import (
    Resolution,
    cycle_config,
    draft_pipeline,
    draft_source,
    drawn_partition,
    permitted_models,
    resolved,
    source_served,
    steer_verdict,
)
from promptpotter.application.pipeline_responses import ForkPreviewResponse, resolve_pipeline_for_campaign
from promptpotter.application.preflight import refuse_off_tier, refuse_unreachable
from promptpotter.application.runner.entry import JobAct
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.application.scoring.formula.compiler import fitness_rows
from promptpotter.application.scoring.sample_measurement import point_bound
from promptpotter.application.session import Launch, Session
from promptpotter.application.views.readout import checkin_readout
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle, Optimize, ceiling_meter
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, ConfigPatch
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedJob
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    ForkCyclePayload,
    LaunchPayload,
    MintCampaignPayload,
    PaidAsShown,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_config import CycleConfig
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.cycle_state import ARM_ACTS
from promptpotter.domain.draft_edit import LookaheadPress, RootStart, StartAsked
from promptpotter.domain.fork import ForkTrigger
from promptpotter.domain.job import CampaignLaunch, Job, LaunchCommand, Slot
from promptpotter.domain.layer_fold import Folded, Layer, fold_layers
from promptpotter.domain.money_admit import LaunchAsk, ProviderSend
from promptpotter.domain.pipeline_params import NODES_PATH, laid_calls, lay_nodes
from promptpotter.domain.pool import BlockPool
from promptpotter.domain.records.lineage import ArmAct, CutRead, CycleStart
from promptpotter.domain.records.run_wiring import PayersRecord
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.run_handles import PressWait
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget, key_said
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments
from promptpotter.infrastructure.store.io import await_lock, make_dirs
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, NotFoundError, OperatorInputError, PotterError, SendRefusedError
from promptpotter.shared.identity import Asker


def fork_lay(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> Resolution:
    """A fork of *at* laid before its cut, its cycle as its mint reads back (`bench/fork.py::fork_config`), over what no ledger of
    its line holds: the candidate it names, the rounds *at*'s cap has left, which an offshoot takes, and what a pool it
    moves keeps. Refused where its asker may not babysit its steer (decisions.md § 0005), then by the lay itself: a
    setting the rounds it keeps would overrule, an evaluator that asks another reply than they were sent under or a
    grader they hold no reply of, a pool path that keeps nothing, an unknown candidate, a knob its optimizer does not
    take, and of what is typed a clear of nothing and a value off the free tier."""
    steer = payload.start.config.block("pipeline_overlay")
    if steer_verdict(stores, permitted_models(stores, at), steer) == "refused":
        raise NotFoundError("Not found", code="not_found")
    rounds = None if payload.keep_rounds else fork_remainder(stores, at.hop).rounds
    cut = CutRead(candidate=named_candidate(payload), rounds=rounds)
    spans = (stores.campaigns.cut_span(at.hop, start, cut, moment=None) for start in (CycleStart(), payload.start))
    stood, laid = (fork_config(stores, at, own) for own in spans)
    forked = replace(ran := replace(resolved(stores, at), reads_menu=True), cycle=laid)
    if payload.keep_rounds:
        # Only run init reads these, and round 0 stands.
        for init in forked.optimizer.plan.initializers:
            steer = steer | {init.name: payload.start.config.block(*NODES_PATH, init.name, "config")}
        if named := ", ".join(f"{node}.{key}" for node, keys in steer.items() for key in keys):
            said = f"A rewind keeps rounds that carry their own settings, so its steer of {named} would never run."
            raise OperatorInputError(f"{said} Steer without `--rewind` (`keep_rounds`) to start from an edited origin.")
    calls, tier = laid_calls(ran.read.dataset_overlay), laid_calls(ran.read.laid.free_tier_overlay)
    held = stood.config.model_dump(mode="json", exclude_unset=True)
    held["pipeline_overlay"] = lay_nodes(calls, tier, held.get("pipeline_overlay", {}), *stood.start_nodes)
    typed = Layer("start", payload.start.config.stated, pressed=True)
    fold_layers(CAMPAIGN_RULE, [typed], under=Folded(held), onto={"pipeline_overlay": calls})
    forked.refuse_unoffered()
    refuse_off_tier(forked, replace(ran, cycle=stood), stores)
    evaluator = forked.proven_evaluator()
    said = ""
    if payload.keep_rounds and not forked.asks_as(ran):
        reads = ", ".join(fitness_rows(laid.config)) or "the evaluator's `fitness`"
        said = f"A rewind keeps rounds sent under their own reply form, and {reads} asks another: none would replay."
    elif payload.keep_rounds and evaluator.sending:
        kept = closed_rounds(stores, at.hop, evaluator, before_round=payload.round, moment=None)
        waiting = [sheet for held in kept for sheet in held.held_rows.cells.values() if sheet.awaits()]
        if owed := {part for sheet in waiting for cell in sheet for part in cell.grade.awaits} & evaluator.sending:
            graders = ", ".join(sorted(owed))
            said = f"A rewind keeps rounds as they were answered, and {graders} has not graded them: they would read unscored."
    if said:
        raise OperatorInputError(f"{said} Fork without `--rewind` (`keep_rounds`) to measure from round 0 under it.")
    if (paths := forked.optimizer.in_play(BlockPool)) == ran.optimizer.in_play(BlockPool):
        return forked
    entries = pool_entries(stores, paths, drawn_partition(stores.campaigns, at.hop).answer_space)
    return replace(forked, cycle=laid.drawing(entries))


def fork_press(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> ForkCyclePayload:
    """*payload* as asked, its start cut to what moved off what the fork of *at* starts from: the named candidate's
    own start (its prompts, and each row its pipeline read serves at it), or with none named what the cut lays with
    no arm under it (`campaign_store.py::CampaignStore.cut_span`: no prompt, and each row *at* serves). A prompt node
    rides where its fields differ, an overlay key where its value differs or its node's `model` moves, which drops what
    the old one was sent with, all else as asked."""
    start, named = payload.start, named_candidate(payload)
    subject, own = Subject.of((at.hop,)), {}
    if named is not None:
        subject = subject._replace(candidate_id=named.arm, round=named.round)
        arm = stores.campaigns.standing_rounds(at.hop, moment=None).at(named.round).arms.get(named.arm)
        own = {} if arm is None else arm.state.individual.prompts
    prompts = {n: p for n, p in start.origin_prompts.items() if n not in own or p.fields != own[n].fields}
    config = start.config.stated
    if typed := config.pop("pipeline_overlay", None):
        rows, overlay = resolve_pipeline_for_campaign(stores, at.campaign, at=subject).node_config_schema, {}
        for node, keys in typed.items():
            served = {row.key: row.value for row in rows.get(node, [])}
            # A clear is the lay's to answer (`fork_lay`).
            moved = {k: v for k, v in keys.items() if v is None or k not in served or v != served[k]}
            if moved:
                overlay[node] = keys if "model" in moved else moved
        config |= {"pipeline_overlay": overlay} if overlay else {}
    cut = CycleStart(origin_prompts=prompts, config=ConfigPatch.model_validate(config))
    return ForkCyclePayload(**{**dict(payload), "start": cut})


class Planned(NamedTuple):
    """One run a start begins: its cycle's plan, what it asks of money, the framing its press pays among it, and the
    source its mint lands, none where its cycle or its parent stands already."""

    plan: CyclePlan
    ask: LaunchAsk
    source: OpenedSource | None = None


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
        its money refuses, less than its first send may cost included (`LaunchAsk.first`), and other keys than its page showed
        (`PaidAsShown`): nothing billed, held or written. Its
        place is no part of what an offer says: it frees with no line the offer is read again on."""
        with scoped(press=PressWait()):
            async with self.planned() as planned:
                for at, (plan, ask, source) in enumerate(planned):
                    shortest = min(plan.partition.search, key=lambda sample: len(sample.query))
                    if (least := await point_bound(plan.session, plan.origin_point, [shortest])) is not None:
                        planned[at] = Planned(plan, ask._replace(least=least.budget), source)
                await asyncio.to_thread(refuse_money, self.stores, [each.ask for each in planned])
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
        ask = resume_ask(stores, at, payload.budget, None if step is None else (after or 0) + step, payload.keys)
        async with _bound(stores, at, self.program) as session:
            yield [Planned(resolve_resume(session, at.campaign, session.bank.samples, raised=payload.budget), ask)]

    @contextmanager
    def making(self, planned: Sequence[Planned]) -> Iterator[Sequence[LaunchAsk]]:
        """The keys it names are its cycle's from here, where its job and every later read of it finds them."""
        if named := self.payload.keys:
            campaigns = self.stores.campaigns
            filed = cycle_config(self.stores, campaigns.campaign_cycle(self.payload.hop)).config.keys
            campaigns.append(self.payload.hop, PayersRecord(keys=filed | named))
        yield [each.ask for each in planned]


class _Fork(_Start[ForkCyclePayload]):
    def laid(self) -> tuple[CampaignCycle, CycleConfig, LaunchAsk]:
        """Its parent, the cycle its cut will mint and what that asks of money, off disk alone. It inherits no standing
        budget of its parent's cycle."""
        stores, payload = self.stores, self.payload
        parent = stores.campaigns.campaign_cycle(payload.hop)
        forked = fork_lay(stores, parent, payload)
        declared, sends = forked.cycle.config.optimization.budget, sends_on(stores, forked)
        replaces = stores.charges.held_on(stores.campaigns.ledger(parent.hop)) if payload.keep_rounds else None
        ask = LaunchAsk(None, parent.campaign, declared, sends, payload.budget, supersedes=replaces)
        return parent, forked.cycle, ask

    @asynccontextmanager
    async def planned(self) -> AsyncIterator[list[Planned]]:
        parent, laid, ask = self.laid()
        async with _bound(self.stores, parent, self.program) as session:
            samples, raised = session.bank.samples, self.payload.budget
            yield [Planned(resolve_resume(session, parent.campaign, samples, raised=raised, forking=laid), ask)]

    @contextmanager
    def making(self, planned: Sequence[Planned]) -> Iterator[Sequence[LaunchAsk]]:
        stores, payload = self.stores, self.payload
        parent = stores.campaigns.campaign_cycle(payload.hop)
        fork = cut_operator_fork(stores, payload, planned[0].plan.cycle.spans[-1])
        try:
            yield [each.ask._replace(at=parent._replace(cycle_id=fork.cycle_id)) for each in planned]
        except BaseException:
            stores.campaigns.cleanup_stub_fork_if_empty(fork)
            raise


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
            assert_origin_ready(draft, pipeline := draft_pipeline(stores, draft, served))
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
                plans = await root_plans(
                    session,
                    asked.over(opened.layers),
                    asked.roots,
                    session.bank.samples,
                    campaign_name=asked.campaign_name,
                    compared=asked.compared,
                    copies=asked.copies,
                    start=opened.start,
                )
            else:
                laid, config = laid_session(session, opened.layers)
                plans = [resolve_cycle_plan(laid, config, Optimize(), laid.bank.samples, start=opened.start)]
            plans[-1] = replace(plans[-1], adopting=drafted)
            # A fenced root's plan declares the act's budget; any other's keeps its own, and this launch asks the act's.
            requested = Budget() if asked is not None and asked.fenced else self.asks.budget
            steps = payload.step_rounds if isinstance(payload, MintCampaignPayload) else None
            planned: list[Planned] = []
            wallet, tier = account_wallet(self.stores), tier_ceiling(self.stores)
            for plan in plans:
                refuse_untasked(plan, owed=(owed := description_owed(plan, self.task_text)))
                config = effective_config(plan.spec, self.stores.root)
                declared, meter = config.optimization.budget, ceiling_meter(plan.purpose)
                sends = sends_on(self.stores, plan.session.bound_resolution)
                plan = plan.held_out_within(wallet.capped(declared.over(requested), sends, tier))
                ask = LaunchAsk(None, None, declared, sends, requested=requested, pause_at_round=steps, meter=meter)
                # One call frames each root that owes it.
                if owed is not None and drafted is None and all(each.ask.call is None for each in planned):
                    framing = _framing_asked(plan.session, owed)
                    ask = ask._replace(call=await checkin_ask(framing, plan.session.store, config.keys))
                planned.append(Planned(plan, ask, opened))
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
        call, description = payer.ask.call, description_owed(payer.plan, task_text)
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
                if description_owed(each.plan, task_text) is None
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
_Launched = StartRunPayload | ForkCyclePayload | MintCampaignPayload | StartCheckinPayload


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
    if isinstance(payload, StartRunPayload | ForkCyclePayload):
        at = stores.campaigns.campaign_cycle(payload.hop)
        holder, on = CampaignLaunch(at.campaign.dataset_name, slot), at.hop.campaign_id
        if isinstance(payload, StartRunPayload):
            return _Resume(stores, payload, command_id, (holder,), on, at.hop, program)
        return _Fork(stores, fork_press(stores, at, payload), command_id, (holder,), on, program=program)
    if isinstance(payload, StartCheckinPayload):
        # Named for its queue by a draft's label alone (`DraftFile.dataset_name`); every decision reads the draft.
        draft = owned_draft(stores, payload.draft_id)
        holder, asks = CampaignLaunch(draft.dataset_name, slot), draft.start
    else:
        name = payload.dataset_name if documents else offered_dataset(stores, payload.dataset_name).name
        holder, asks = CampaignLaunch(name, slot), payload
    holders = tuple(replace(holder, label=root.label) for root in asks.roots) or (holder,)
    return _Mint(stores, payload, command_id, holders, program=program, rows=rows, documents=documents, asks=asks)


def fork_preview(stores: Stores, hop: CycleHop, payload: ForkCyclePayload) -> ForkPreviewResponse:
    """What *payload*, a fork cut at *hop*, would meet, asked without forking: the press it cuts (`fork_press`), that
    press's steer, then what its lay and its money refuse, off disk alone, since each key typed asks it: its backend is
    asked at the press."""
    at, refusal = stores.campaigns.campaign_cycle(hop), None
    start = start_of(stores, payload, uuid4().hex)
    assert isinstance(start, _Fork)
    overlay = start.payload.start.config.block("pipeline_overlay")
    steer = steer_verdict(stores, permitted := permitted_models(stores, at), overlay)
    try:
        refuse_money(stores, [start.laid()[2]])
    except PotterError as refused:
        refusal = Refusal.of(refused)
    press = None if steer == "refused" else start.payload
    return ForkPreviewResponse(steer=steer, permitted=permitted, refusal=refusal, press=press)


async def start_preview(stores: Stores, asked: StartCheckinPayload | MintCampaignPayload) -> StartPreview:
    """The press a start posts as *asked*, the most it may cost and what an L4 one is expected to, for a draft or a named
    dataset: asked as its handler asks it (`_Start.asked`) and stopped there, so each refusal of its plan and its money
    withholds the press here."""
    # Named for no act, so the campaign its act would name holds nothing here either.
    start = start_of(stores, asked, uuid4().hex)
    assert isinstance(start, _Mint)
    try:
        async with start.asked() as planned:
            plans = [each.plan for each in planned]
            costs = [await start_cost(each.plan, start.asks.budget, framed=each.ask.call is None) for each in planned]
            price = unpriced = None
            try:
                price = (
                    price_roots(plans, start.asks.budget, on=_priced_on(stores, asked)) if start.asks.roots else None
                )
            except OperatorInputError as unread:
                if unread.code not in UNPRICED:
                    raise
                unpriced = Refusal.of(unread)
            said = costs_text(plans, costs, await panel_estimate(plans, start.asks.budget))
            press = asked.model_copy(update={"payers": _payers(planned)})
            return StartPreview(press=press, costs=said, price=price, unpriced=unpriced)
    except (OperatorInputError, ConflictError, SendRefusedError) as refused:
        return StartPreview(press=None, refusal=Refusal.of(refused))


def _priced_on(stores: Stores, asked: StartCheckinPayload | MintCampaignPayload) -> str | None:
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
    # Each prompt field the chain's prompt nodes declare, once per node declaring it.
    fields = (f for node in session.pipeline_read.declared_schema().prompt_nodes() for f in node.prompt_fields)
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
    return TaskDecomposition.from_dict({**answer.task_context.model_dump(), "raw_description": description})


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
            if (
                (cut := stores.campaigns.load(hop, moment=None)) is not None
                and (arm := cut.parent_cycle_id) is not None
                and cut.fork is not None
                and cut.fork.trigger in (ForkTrigger.OPERATOR_REWIND, ForkTrigger.OPERATOR_STEERED)
                and ArmAct.FORK not in stores.campaigns.read(hop, ARM_ACTS)
            ):
                # Whichever launch first runs it spends the arm's ceiling, so the campaign leaves its comparison.
                stores.campaigns.act(hop.model_copy(update={"cycle_id": arm}), ArmAct.FORK)
            if (parent := await asyncio.to_thread(untaken_parent, stores, hop)) is not None:
                await _taken(dispatcher, parent, hop, command.door)
            yield session

    return act
