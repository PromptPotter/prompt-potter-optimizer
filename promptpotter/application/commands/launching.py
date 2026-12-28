import asyncio
import contextlib
import functools
from collections.abc import AsyncIterator, Awaitable, Sequence
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from dataclasses import dataclass, replace
from typing import Any, NamedTuple
from uuid import uuid4

from promptpotter.application import library
from promptpotter.application.bench.fork import cut_operator_fork, fork_config, fork_remainder, named_candidate
from promptpotter.application.bench.task_context import Consultation, checkin_ask, checkin_output, run_checkin
from promptpotter.application.command_reading import refused_roots
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Dispatched, DispatchedToDraft
from promptpotter.application.cycle_addressing import resolve_cycle, resolve_subject
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    committed_task_context,
    documents_definition,
    effective_config,
)
from promptpotter.application.datasets.draft_campaign import draft_ledger, mint_draft_id, owned_draft
from promptpotter.application.datasets.startability import campaign_dataset, offered_dataset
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
    mint,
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
from promptpotter.application.initialization.open_cycle import completing
from promptpotter.application.initialization.roots import campaign_asked
from promptpotter.application.initialization.wiring import bind_cycle_session, laid_session
from promptpotter.application.jobs.launcher.admission import (
    Asked,
    admitted_off_loop,
    claim_place,
    land_admitted,
    paying_call,
    refuse_money,
    refuse_place,
    request_jobs,
    resume_ask,
    sends_on,
)
from promptpotter.application.jobs.launcher.opening import Opening, supersede_parent, untaken_parent
from promptpotter.application.jobs.reaper import deaths_swept, sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import (
    draft_pipeline,
    draft_source,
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
from promptpotter.application.session import Launch, Session
from promptpotter.application.views.readout import checkin_readout
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle, Optimize
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, ConfigPatch
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedJob
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    ForkCyclePayload,
    LaunchPayload,
    MintCampaignPayload,
    PauseCyclePayload,
    RootsPayload,
    RootStart,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_config import CycleConfig
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.job import CampaignLaunch, Job, LaunchCommand, Slot
from promptpotter.domain.layer_fold import Folded, Layer, fold_layers
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.pipeline_params import laid_calls, lay_nodes
from promptpotter.domain.records.box import Box
from promptpotter.domain.records.lineage import ArmAct, CutRead, CycleStart
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.run_handles import PressWait
from promptpotter.domain.said import Said
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments
from promptpotter.infrastructure.store.io import await_lock, make_dirs
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, NotFoundError, OperatorInputError, PotterError, SendRefusedError
from promptpotter.shared.identity import Asker


def cut_read(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> CutRead:
    """What a fork of *at* reads at its cut that no ledger of its line holds, filed on its mint beside the ask: the
    candidate it names, and the rounds *at*'s cap has left, the ones on screen, which an offshoot takes."""
    rounds = None if payload.keep_rounds else fork_remainder(stores, at.hop).rounds
    return CutRead(candidate=named_candidate(payload), rounds=rounds)


def fork_lay(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> CycleConfig:
    """A fork of *at* laid before its cut, as its mint reads back (`bench/fork.py::fork_config`). Refused where
    its asker may not babysit its steer (decisions.md § 0005), then by the lay itself: a steer the rounds it keeps would
    overrule, an evaluator that asks another reply than they were sent under or a grader they hold no reply of, an
    unknown candidate, a knob its optimizer does not take, and of what is typed a clear of nothing and a value off the
    free tier."""
    steer = payload.start.config.block("pipeline_overlay")
    if steer_verdict(stores, permitted_models(stores, at), steer) == "refused":
        raise NotFoundError("Not found", code="not_found")
    if payload.keep_rounds and steer:
        named = ", ".join(f"{node}.{key}" for node, keys in steer.items() for key in keys)
        said = f"A rewind keeps rounds that carry their own settings, so its steer of {named} would never run."
        raise OperatorInputError(f"{said} Steer without `--rewind` (`keep_rounds`) to start from an edited origin.")
    cut = cut_read(stores, at, payload)
    stood, laid = (fork_config(stores, at, start, cut) for start in (CycleStart(), payload.start))
    forked = replace(ran := replace(resolved(stores, at), reads_menu=True), cycle=laid)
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
    return laid


def fork_press(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> ForkCyclePayload:
    """*payload* as asked, its start cut to what moved off what the fork of *at* starts from: the named candidate's
    own start (its prompts, and each row its pipeline read serves at it), or with none named what the cut lays with
    no arm under it (`campaign_store.py::CampaignStore.cut_span`: no prompt, and each row *at* serves). A prompt node
    rides where its fields differ, an overlay key where its value differs or its node's `model` moves, which drops what
    the old one was sent with, a snippet version where a prompt that rides holds its text, all else as asked."""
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
    texts = [text for prompt in prompts.values() for text in prompt.fields.values()]
    versions = [v for v in start.snippet_versions or () if any(v.text in text for text in texts)]
    cut = CycleStart(
        origin_prompts=prompts, config=ConfigPatch.model_validate(config), snippet_versions=versions or None
    )
    return ForkCyclePayload(**{**dict(payload), "start": cut})


class Planned(NamedTuple):
    """One run a start begins: its cycle's plan, what it asks of money, and the source its mint lands, none where its
    cycle or its parent stands already."""

    plan: CyclePlan
    ask: LaunchAsk
    source: OpenedSource | None = None


@dataclass(frozen=True, slots=True)
class _Start[P: LaunchPayload]:
    """What one command asks to begin, whole when made (`start_of`), off disk alone: its preview, its handler and its
    job's process read this one object."""

    stores: Stores
    payload: P
    command_id: str
    holders: tuple[CampaignLaunch, ...]
    # The cycle it is asked on, a resume's own; a mint's and a fork's is named past their place.
    hop: CycleHop | None = None
    # A host's own.
    program: object | None = None
    rows: Sequence[Sample] | None = None
    documents: DefinitionDocuments | None = None

    def planned(self, label: str | None = None) -> AbstractAsyncContextManager[list[Planned]]:
        """What it begins (the one root of it named *label*, for its own job), planned as a read on what its backend
        serves now: each refusal a plan owes is raised here."""
        raise NotImplementedError(type(self).__name__)

    @asynccontextmanager
    async def asked(self) -> AsyncIterator[list[Planned]]:
        """Planned as its press asks it, on the press's one wait for its backends (`RunScope.press`), then refused what
        its money refuses: nothing billed, held or written. Its place is no part of what an offer says: it frees with no
        line the offer is read again on."""
        with scoped(press=PressWait()):
            async with self.planned() as planned:
                await asyncio.to_thread(refuse_money, self.stores, [each.ask for each in planned])
                yield planned


@asynccontextmanager
async def _bound(stores: Stores, at: CampaignCycle, program: object | None) -> AsyncIterator[Session]:
    """*at*'s session on what its backend serves now, that backend asked first."""
    dataset = campaign_dataset(stores, at.campaign)
    await refuse_unreachable(stores, dataset, CONNECTORS.get(at.campaign.connector), dataset.endpoint)
    async with bind_cycle_session(stores, at, dataset, program=program) as session:
        yield session


class _Resume(_Start[StartRunPayload]):
    @asynccontextmanager
    async def planned(self, label: str | None = None) -> AsyncIterator[list[Planned]]:  # noqa: ARG002 -- it names no root
        stores, payload = self.stores, self.payload
        at = stores.campaigns.campaign_cycle(payload.hop)
        if (after := payload.mode.from_round) is not None:
            stores.campaigns.rewind_enters(at.hop, after)
        async with _bound(stores, at, self.program) as session:
            plan = resolve_resume(session, at.campaign, session.bank.samples)
            yield [Planned(plan, resume_ask(stores, at, payload.budget, payload.step_rounds))]


class _Fork(_Start[ForkCyclePayload]):
    def laid(self) -> tuple[CampaignCycle, CycleConfig, LaunchAsk]:
        """Its parent, the cycle its cut will mint and what that asks of money, off disk alone. It inherits no standing
        budget of its parent's cycle."""
        stores, payload = self.stores, self.payload
        parent = stores.campaigns.campaign_cycle(payload.hop)
        laid = fork_lay(stores, parent, payload)
        sends = sends_on(stores, laid.config, CONNECTORS.get(parent.campaign.connector))
        armed, declared = stores.campaigns.read_campaign_ceiling(parent.campaign), laid.config.optimization.budget
        return parent, laid, LaunchAsk(None, parent.campaign, declared, sends, armed, payload.budget)

    @asynccontextmanager
    async def planned(self, label: str | None = None) -> AsyncIterator[list[Planned]]:  # noqa: ARG002 -- it names no root
        parent, laid, ask = self.laid()
        async with _bound(self.stores, parent, self.program) as session:
            forking = (laid, self.payload.budget)
            yield [Planned(resolve_resume(session, parent.campaign, session.bank.samples, forking=forking), ask)]

    def cut(self, opening: Opening) -> None:
        """Its cycle, in the step that gave *opening*'s job its place and its money, landed on its campaign's ceiling, so
        no sibling reads it admitted and uncut; its job's exit withdraws one that never STARTs (`Opening`)."""
        stores, payload = self.stores, self.payload
        parent = stores.campaigns.campaign_cycle(payload.hop)
        library.bank_versions(stores, payload.start, experiment=parent.campaign.campaign_id)
        fork = cut_operator_fork(stores, payload, cut_read(stores, parent, payload))
        try:
            land_admitted(opening, parent._replace(cycle_id=fork.cycle_id))
        except BaseException:
            opening.withdrawn(fork)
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
    async def planned(self, label: str | None = None) -> AsyncIterator[list[Planned]]:
        """What it mints: its named roots, else the one root its source declares, which stands in no campaign."""
        payload = self.payload
        async with self._opened() as opened:
            session = opened.session
            if (asked := _roots_asked(self.stores, self.holders[0].dataset_name, payload, self.command_id)) is not None:
                plans = await root_plans(
                    session,
                    asked.over(opened.layers),
                    asked.roots,
                    session.bank.samples,
                    campaign_name=asked.campaign_name,
                    compared=asked.compared,
                    copies=asked.copies,
                    only=label,
                    start=opened.start,
                )
            else:
                laid, config = laid_session(session, opened.layers)
                plans = [resolve_cycle_plan(laid, config, Optimize(), laid.bank.samples, start=opened.start)]
            # A fenced root's plan declares the act's budget; any other's keeps its own, and this launch asks the act's.
            requested = Budget() if asked is not None and asked.fenced else payload.budget
            steps = payload.step_rounds if isinstance(payload, MintCampaignPayload) else None
            planned = []
            for plan in plans:
                refuse_untasked(plan, owed=(owed := description_owed(plan, self.task_text)))
                config = effective_config(plan.spec, self.stores.root)
                sends = sends_on(self.stores, config, plan.session.backend_client.connector)
                ask = LaunchAsk(None, None, config.optimization.budget, sends, requested=requested, step_rounds=steps)
                if owed is not None:
                    ask = ask._replace(call=await checkin_ask(_framing_asked(plan.session, owed), self.stores))
                planned.append(Planned(plan, ask, opened))
            yield planned

    async def minted(self, opening: Opening, planned: Planned, label: str | None) -> CycleHop:
        """*planned*'s campaign, minted on *opening*'s job on the framing its launch paid for, once its source landed."""
        assert planned.source is not None, "a mint plans on a source"
        await asyncio.to_thread(planned.source.land)
        plan, adopting = planned.plan, _adopted_draft(self, label)
        async with framing_paid(plan, self.task_text, opening, adopting=adopting) as (draft_id, framing):
            framed = replace(plan, session=plan.session.framed(framing))
            (hop,) = [minted.hop async for minted in mint([framed], openings=[opening], adopting=draft_id)]
            return hop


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
        name = at.campaign.dataset_name
        if isinstance(payload, StartRunPayload):
            return _Resume(stores, payload, command_id, (CampaignLaunch(name, slot),), at.hop, program)
        holder, press = CampaignLaunch(name, slot, campaign_id=at.campaign.campaign_id), fork_press(stores, at, payload)
        return _Fork(stores, press, command_id, (holder,), program=program)
    if isinstance(payload, StartCheckinPayload):
        # Named for its queue by a draft's label alone (`DraftFile.dataset_name`); every decision reads the draft.
        draft = owned_draft(stores, payload.draft_id)
        holder = CampaignLaunch(draft.dataset_name, slot, draft_id=draft.draft_id)
    else:
        name = payload.dataset_name if documents else offered_dataset(stores, payload.dataset_name).name
        holder = CampaignLaunch(name, slot)
    holders = tuple(replace(holder, label=root.label) for root in payload.roots) or (holder,)
    return _Mint(stores, payload, command_id, holders, program=program, rows=rows, documents=documents)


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
            plans, costs = [each.plan for each in planned], []
            for plan in plans:
                framed = description_owed(plan, start.task_text) is None
                costs.append(await start_cost(plan, asked.budget, framed=framed))
            price = unpriced = None
            try:
                price = price_roots(plans, asked.budget, on=_priced_on(stores, asked)) if asked.roots else None
            except OperatorInputError as unread:
                if unread.code not in UNPRICED:
                    raise
                unpriced = Refusal.of(unread)
            said = costs_text(costs, await panel_estimate(plans, asked.budget))
            return StartPreview(press=asked, costs=said, price=price, unpriced=unpriced)
    except (OperatorInputError, ConflictError, SendRefusedError) as refused:
        return StartPreview(press=None, refusal=Refusal.of(refused))


def _priced_on(stores: Stores, asked: StartCheckinPayload | MintCampaignPayload) -> str | None:
    """The dataset a campaign can buy its first cell on; none for an upload no Start committed."""
    if isinstance(asked, MintCampaignPayload):
        return asked.dataset_name
    draft = owned_draft(stores, asked.draft_id)
    return None if draft_source(stores, draft).dataset is None else draft.dataset_name


UNSENT_LOOKAHEAD = Said(
    key="lookahead",
    tone="attention",
    label="Look-ahead not sent",
    sub="The roots of one act start one at a time: press each root's own look-ahead once it runs.",
)


async def begin(dispatched: Dispatched[Any]) -> LaunchAnswer:
    """THE handler of every launch kind: refused what its place refuses, off disk, so no one waits on a backend to hear of
    a deploy, then what its plan and its money do (`_Start.asked`), then asked at the one door (`request_jobs`), and
    nothing else written: the rest is each job's (`job_act`), in its own process or at the door that asked
    (`CommandCall.here`). One that waits holds neither place nor money, and its job takes them. Asking and starting are one
    step, run to its end if its asker leaves, and any raise withdraws what it began (`Asked`). Called AFTER everything a
    person types."""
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

    def asked_of(asks: Sequence[LaunchAsk]) -> Asked:
        sweep(stores.root)
        with request_jobs(
            stores=stores,
            job_registry=jobs,
            holder=start.holders,
            asks=asks,
            hop=start.hop,
            command=command,
            waits=len(asks) == 1 and not call.no_wait,
        ) as asked:
            if isinstance(dispatched, DispatchedToDraft):
                # Its job's asked line holds the draft from here (`JobRegistry.draft_starts`); its act takes the claim again.
                dispatched.claim.release()
            for job in asked.jobs:
                if call.here:
                    jobs.adopt_here(job.job_id)
                elif job.admitted:
                    jobs.start(job.job_id)
            jobs.promote()
            return asked

    await asyncio.to_thread(refuse_place, stores, jobs, start.holders, start.hop)
    asked = Asked()
    try:
        async with start.asked() as planned:
            asked = await admitted_off_loop(functools.partial(asked_of, [each.ask for each in planned]))
    except BaseException as gone:
        await asked.withdraw(gone)
        raise
    return LaunchAnswer(command_id=dispatched.command_id, launches=[LaunchedJob.of(job) for job in asked.jobs])


async def cancel_launch(dispatcher: CommandDispatcher, launched: list[Job], door: Door) -> None:
    """A launch's `cancel`, THE stop of a whole start at every door: each job in flight, one holding no cycle ended
    (`JobRegistry.withdraw`), first, so no pause hands a root its turn, any other's run paused on the cycle it holds
    now, keyed by the job so a retried cancel acts once. No job's refusal keeps the stop from the next; the first one
    of a run still in flight is raised once every job was asked."""
    jobs, workspace = dispatcher.job_registry, dispatcher.stores.campaigns.workspace
    live = [job for job in launched if jobs.in_flight(job)]
    for job in live:
        if not job.runs_in(workspace):
            raise ConflictError(f"{job.what} runs in a workspace this caller does not hold", code="task_uncancellable")
    held = [job.job_id for job in live if not await asyncio.to_thread(jobs.withdraw, job.job_id)]
    refused: PotterError | None = None
    for job_id in held:
        while jobs.in_flight(job := jobs.known(job_id)):
            assert job.hop is not None, "a job no withdrawal ended holds a cycle"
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
    if session.dataset is None or session.framing:
        return None
    return session.dataset.framing.description or None


@asynccontextmanager
async def framing_paid(
    plan: CyclePlan, task_text: str | None, opening: Opening, *, adopting: str | None
) -> AsyncIterator[tuple[str | None, TaskDecomposition]]:
    """The draft a launch's mint adopts and the framing it files, for the block that mints: a Start's own (*adopting*,
    its turns decomposed its task), else the one the decomposition it owes is paid on here, on its job's own hold
    (*opening*'s, whose ask counted it: `_Start.planned`). Its door's *task_text* frames this campaign alone; its
    dataset's own description is committed to the dataset under its framing claim, so a launch racing it waits there and
    reads that framing. Asked after every refusal its plan owes, so a refused launch
    pays nothing; a raise inside the block discards the draft paid on."""
    session, framing = plan.session, plan.session.framing
    if adopting is not None:
        yield adopting, framing
        return
    stores, dataset, draft_id = session.store, session.measured_dataset, None
    try:
        if (description := description_owed(plan, task_text)) is not None:
            with await await_lock(stores.tenant_datasets.task_context_claim(dataset)):
                framing = TaskDecomposition() if task_text else committed_task_context(stores, session.dataset)
                if not framing:
                    draft_id = mint_draft_id()
                    make_dirs(stores.drafts.draft_dir(draft_id))
                    framing = await _decomposed(session, draft_id, description, opening)
                    framing.check_budget(source=f"the framing of {'its task text' if task_text else dataset}")
                    if not task_text:
                        stores.tenant_datasets.save_task_context(dataset, framing)
        yield draft_id, framing
    except BaseException:
        if draft_id is not None:
            stores.drafts.discard(stores.drafts.hold(draft_id))
        raise


def _framing_asked(session: Launch, description: str) -> Consultation:
    # Each prompt field the chain's prompt nodes declare, once per node declaring it.
    fields = (f for node in session.pipeline_read.declared_schema().prompt_nodes() for f in node.prompt_fields)
    return Consultation(
        "The user has provided a raw context description. Parse it into "
        f"structured Layer 1 prompt fields.\n\nContext:\n{description}",
        "Return a JSON object with exactly these keys. Be concise and actionable.",
        checkin_output(fields),
    )


async def _decomposed(session: Launch, draft_id: str, description: str, opening: Opening) -> TaskDecomposition:
    stores, asked = session.store, _framing_asked(session, description)
    with checkin_readout(stores, draft_id), scoped(ledger=draft_ledger(stores, draft_id)), paying_call(opening):
        answer, _ = await run_checkin(asked, stores)
    return TaskDecomposition.from_dict({**answer.task_context.model_dump(), "raw_description": description})


async def _taken(dispatcher: CommandDispatcher, parent: CycleHop, fork: CycleHop, door: Door) -> None:
    """*fork* once its cycle opened, so one that fails names no parent superseded: its parent left on the fork's own
    authority (its launch still queued withdrawn, else its run paused), then its act on it, from which the fork stands.
    A parent no job holds is asked no pause: no run would take one, and its refusal would read on a trail whose asker
    never asked it. One no pause reaches stays as it stands, its refusal the pause's own outcome, on the parent's log."""
    if (holder := dispatcher.stores.campaigns.holder(parent)) is not None and (
        await asyncio.to_thread(dispatcher.job_registry.cancel_queued, holder.job.job_id) is None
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
    # One comparison, whatever its count: admitted all or none, each minted in its turn.
    compared: bool
    budget: Budget
    # Its one root is its source again, whole.
    copies: bool = False
    # Each is fenced, so it declares the act's budget, as its fence does.
    fenced: bool = True

    def over(self, layers: ConfigLayers) -> ConfigLayers:
        budget = self.budget.model_dump(mode="json", exclude_unset=True)
        return layers.beside({"optimization": {"budget": budget}}) if self.fenced and budget else layers


def _roots_asked(stores: Stores, dataset_name: str, payload: RootsPayload, command_id: str) -> _RootsAsked | None:
    """*payload*'s roots, each source by its whole address, and the campaign they join (`campaign_asked`)."""
    if not payload.roots:
        return None
    roots, held = [], None
    for root in payload.roots:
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
    compared, copies = len(roots) > 1, payload.copies
    named = campaign_asked(stores, payload.into, command_id, held if copies else None)
    own = Optimize() if held is None else held.declaration.purpose
    purpose = root_purpose(stores, named, own, compared=compared)
    # Started into a comparison it was never fenced in, it is that comparison's root, not its source again.
    copies = copies and purpose.kind == own.kind
    fenced = not copies and not isinstance(purpose, Optimize)
    return _RootsAsked(roots, named, compared=compared, copies=copies, fenced=fenced, budget=payload.budget)


async def _root_turn(payload: RootsPayload, job: Job, label: str | None, jobs: JobRegistry, root: Root) -> None:
    """A root mints in its turn, the order its act asked them in: once each before it STARTed or ended, read off
    their lines. So its draw follows the ones filed before it, and a framing its dataset owes and a check-in's draft
    are each one root's at a time, as when one act minted them in a row."""
    order, command = [each.label for each in payload.roots], job.command
    if not (before := set(order[: order.index(label)] if label in order else ())):
        return

    def turn(box: Box) -> bool | None:
        waits = any(
            isinstance(job.holder, CampaignLaunch) and job.holder.label in before and job.started_at is None
            for job in box.jobs.values()
            if not job.released and job.command == command
        )
        return None if waits else True

    async with deaths_swept(root):
        await jobs.until(turn)


def _adopted_draft(start: _Mint, label: str | None) -> str | None:
    """The draft this mint adopts, paid toward the cycle that adopts it: its one cycle, or its last root's, every root
    before it having planned on the draft; one refused may be asked on it again, so it then stands."""
    stores, payload = start.stores, start.payload
    if not isinstance(payload, StartCheckinPayload):
        return None
    if not payload.roots:
        return payload.draft_id
    joined, book = campaign_asked(stores, payload.into, start.command_id, None), stores.commands.book()
    asks = [filed.payload for r in refused_roots(stores, [joined]) if (filed := book.filing(r.command_id))]
    owed = any(isinstance(ask, StartCheckinPayload) and ask.draft_id == payload.draft_id for ask in asks)
    return None if owed or label != payload.roots[-1].label else payload.draft_id


async def _cycle_of(start: _Resume | _Fork | _Mint, opening: Opening) -> CycleHop:
    """The cycle *opening*'s job holds: the one it was asked on, else the one it cuts or mints here; a job that waited
    takes its place and its money here, on its plan. A check-in's draft is held to its mint's end."""
    jobs, job = opening.job_registry, opening.job_registry.known(opening.job_id)
    if job.hop is not None and job.admitted:
        return job.hop
    label = holder.label if isinstance(holder := job.holder, CampaignLaunch) else None
    if isinstance(start, _Mint):
        await _root_turn(start.payload, job, label, jobs, start.stores.root)

    def turn(planned: Planned) -> bool:
        # Work asked already waits its turn at the gate, as long as it is held.
        opening.stores.charges.ready()
        with jobs.admission_gate():
            jobs.refuse_withdrawn(job.job_id)
            if (taken := claim_place(planned.ask, opening)) and isinstance(start, _Fork):
                start.cut(opening)
            return taken

    drafted = start.payload.draft_id if isinstance(start.payload, StartCheckinPayload) else None
    with contextlib.ExitStack() as held:
        if drafted is not None:
            held.callback(start.stores.drafts.claim(drafted).release)
        async with start.planned(label) as (planned,):
            if not job.admitted:
                # To its end whatever cancels it: a cancel surfacing mid-turn would leave a fork no scope knows it cut.
                taken, owed = await completing(asyncio.to_thread(turn, planned))
                if owed is not None or not taken:
                    raise owed or asyncio.CancelledError
            if (hop := jobs.known(job.job_id).hop) is not None:
                return hop
            assert isinstance(start, _Mint), "a resume and a fork hold their cycle with their place"
            return await start.minted(opening, planned, label)


async def _unless_ended(jobs: JobRegistry, job_id: str, act: Awaitable[CycleHop]) -> CycleHop:
    """*act*, its sends and waits cut where *job_id* is ended from outside before it holds a cycle
    (`JobRegistry.withdraw`), whose refusal it then raises; no job holding a cycle is ended so."""
    acting = asyncio.ensure_future(act)
    ended = asyncio.create_task(jobs.until(lambda box: True if box.jobs[job_id].released else None))
    try:
        await asyncio.wait((acting, ended), return_when=asyncio.FIRST_COMPLETED)
    finally:
        for task in (acting, ended):
            task.cancel()
        await asyncio.gather(acting, ended, return_exceptions=True)
    jobs.refuse_withdrawn(job_id)
    return acting.result()


def job_act(
    program: object | None = None, rows: Sequence[Sample] | None = None, documents: DefinitionDocuments | None = None
) -> JobAct:
    """THE act of a job for the command it names, handed to its run (`runner/entry.py::run_job`) by whoever runs it:
    its own process, or the door that asked it (a host's on its own *program*, *rows* and *documents*). Read off its
    lines and its command's filing alone: one whose filing is gone refuses, and its rung is asked again, as its asker's
    account stands now. Its cycle held (`_cycle_of`), it is opened on what its backend serves now and drift-checked as a
    resume's, and its depth press is filed before its START. A raise is its job's refusal (its exit), never the cycle's
    stop: the cycle keeps the one it had."""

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
        start = start_of(stores, payload, command.command_id, program=program, rows=rows, documents=documents)
        hop = await _unless_ended(jobs, job.job_id, _cycle_of(start, opening))
        async with _bound(stores, at := stores.campaigns.campaign_cycle(hop), program) as bound:
            session = resumed_session(resolve_resume(bound, at.campaign, bound.bank.samples))
            parent: CycleHop | None
            if isinstance(start, _Fork):
                # It spends the arm's ceiling and moves its parent, so the campaign leaves its comparison.
                stores.campaigns.act(parent := start.payload.hop, ArmAct.FORK)
            else:
                # A fork whose own launch died before it took: the launch that runs it takes it, or both lines run on.
                parent = await asyncio.to_thread(untaken_parent, stores, hop)
            if parent is not None:
                await _taken(dispatcher, parent, hop, command.door)
            if payload.lookahead is not None:
                # Before the walk's first cell, so an origin's cells are held ahead too.
                pressed = SetSampleLookaheadPayload(address=hop.address, **dict(payload.lookahead))
                await dispatcher.dispatch(CommandCall(pressed, door=command.door))
            yield session

    return act
