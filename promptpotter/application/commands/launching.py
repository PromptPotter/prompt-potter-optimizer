import asyncio
import contextlib
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping, Sequence
from contextlib import AbstractAsyncContextManager, AsyncExitStack, asynccontextmanager
from dataclasses import dataclass, replace
from typing import Any
from uuid import uuid4

from promptpotter.application import library
from promptpotter.application.bench.fork import cut_operator_fork, fork_config, fork_remainder, named_candidate
from promptpotter.application.bench.task_context import checkin_output, run_checkin
from promptpotter.application.command_reading import refused_roots
from promptpotter.application.commands.dispatcher import (
    CommandCall,
    CommandDispatcher,
    Dispatched,
    DispatchedToCycle,
    DispatchedToDraft,
    Handled,
    Replaying,
)
from promptpotter.application.cycle_addressing import resolve_cycle, resolve_subject
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    DatasetDefinition,
    committed_task_context,
    effective_config,
)
from promptpotter.application.datasets.draft_build import checkin_provider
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
    laid_over,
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
    typed_shares,
)
from promptpotter.application.initialization.open_cycle import completing
from promptpotter.application.initialization.roots import campaign_asked
from promptpotter.application.initialization.wiring import bind_cycle_session, laid_session
from promptpotter.application.jobs.launcher.admission import (
    Asked,
    admit_alone,
    admit_job,
    admitted_off_loop,
    ask_refusal,
    campaign_sends,
    cycle_launch_refusal,
    land_admitted,
    paid_call,
    refuse_as_busy,
    refuse_campaign,
    request_jobs,
    sends_on,
)
from promptpotter.application.jobs.launcher.opening import Opening, supersede_parent
from promptpotter.application.jobs.reaper import deaths_swept, sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import (
    cycle_config,
    draft_pipeline,
    draft_source,
    permitted_narrowing,
    resolved,
    source_served,
    steer_verdict,
)
from promptpotter.application.pipeline_responses import ForkPreviewResponse, resolve_pipeline_for_campaign
from promptpotter.application.preflight import refuse_unreachable
from promptpotter.application.runner.entry import JobAct
from promptpotter.application.scoring.formula.compiler import fitness_rows
from promptpotter.application.session import Launch, Session
from promptpotter.application.views.readout import checkin_readout
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import Campaign, CampaignCycle, Optimize
from promptpotter.domain.campaign_config import CampaignConfig, CycleConfig
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedEffect, LaunchedJob
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    ForkCyclePayload,
    LaunchPayload,
    MintCampaignPayload,
    PauseCyclePayload,
    RootsPayload,
    RootStart,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
    StartRunPayload,
    sent,
)
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.job import CampaignLaunch, Job, LaunchCommand
from promptpotter.domain.layer_fold import wire_value
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.pipeline_overlay import SteerVerdict, permitted_models_from_narrowing
from promptpotter.domain.pipeline_schema import NodeConfigParam, ParamIntent, narrowing_of
from promptpotter.domain.records.box import Box
from promptpotter.domain.records.lineage import ArmAct, CutRead, CycleStart
from promptpotter.domain.refusal import Refusal, RefusalError
from promptpotter.domain.said import Said
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.io import await_lock, make_dirs
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, NotFoundError, OperatorInputError, PotterError, SendRefusedError
from promptpotter.shared.identity import Asker, acting_principal


def cut_read(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> CutRead:
    """What a fork of *at* reads at its cut that no ledger of its line holds, filed on its mint beside the ask: the
    candidate it names, the rows *at* serves its asker for each node it narrows (a row's menu is its cycle's own
    declaration, never the root's), and the rounds *at*'s cap has left, the ones on screen, which an offshoot takes."""
    rows: dict[str, list[NodeConfigParam]] = {}
    if narrowed := payload.start.node_narrowing:
        served = resolve_pipeline_for_campaign(stores, at.campaign, at=Subject.of((at.hop,))).node_config_schema
        rows = {node: served.get(node, []) for node in narrowed}
    rounds = None if payload.keep_rounds else fork_remainder(stores, at.hop).rounds
    return CutRead(candidate=named_candidate(payload), rows=rows, rounds=rounds)


def fork_lay(
    stores: Stores, at: CampaignCycle, payload: ForkCyclePayload
) -> tuple[SteerVerdict, NotFoundError | tuple[CutRead, CycleConfig]]:
    """A fork of *at* laid before its cut, as its mint reads back (`bench/fork.py::fork_config`): its steer's verdict
    (decisions.md § 0005), then that steer's refusal, answered, where its asker may not babysit, else its cut's reads
    and what it runs. A refusal past the steer is the lay's own, raised: a steer the rounds it keeps would overrule, an
    evaluator that asks another reply than they were sent under, an unknown candidate, a knob its optimizer does not
    take, an optimizer that states a task its campaign never said (`mint.py::refuse_untasked`)."""
    steer = steer_verdict(stores, permitted_narrowing(stores, at), payload.start.laid)
    if steer == "refused":
        return steer, NotFoundError("Not found", code="not_found")
    if payload.keep_rounds and payload.start.pipeline_overlay:
        named = ", ".join(f"{node}.{key}" for node, keys in payload.start.pipeline_overlay.items() for key in keys)
        said = f"A rewind keeps rounds that carry their own settings, so its steer of {named} would never run."
        raise OperatorInputError(f"{said} Steer without `--rewind` (`keep_rounds`) to start from an edited origin.")
    cut = cut_read(stores, at, payload)
    laid = fork_config(stores, at, payload.start, cut)
    run = replace(ran := resolved(stores, at), cycle=laid)
    refuse_untasked(run, campaign_dataset(stores, at.campaign), raised=payload.budget)
    if payload.keep_rounds and not run.asks_as(ran):
        reads = ", ".join(fitness_rows(laid.config)) or "the evaluator's `fitness`"
        said = f"A rewind keeps rounds sent under their own reply form, and {reads} asks another: none would replay."
        raise OperatorInputError(f"{said} Fork without `--rewind` (`keep_rounds`) to measure from round 0 under it.")
    return steer, (cut, laid)


def fork_laid(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> tuple[CutRead, CycleConfig]:
    """The act's `fork_lay`: its steer's refusal raised."""
    _, lay = fork_lay(stores, at, payload)
    if isinstance(lay, NotFoundError):
        raise lay
    return lay


def fork_press(stores: Stores, at: CampaignCycle, payload: ForkCyclePayload) -> ForkCyclePayload:
    """*payload* as asked, its start cut to what moved off what the fork of *at* starts from: the named candidate's
    own start (its prompts, and each row its pipeline read serves at it), or with none named what the cut lays with
    no arm under it (`campaign_config.py::LaidSpan.at_cut`: no prompt, and each row *at* serves). A prompt node rides
    where its fields differ, an overlay key where its value differs in its row's type, a snippet version where a
    prompt that rides holds its text, a node's narrowing where it lays other than its rows' own intents."""
    start, named = payload.start, named_candidate(payload)
    subject, own = Subject.of((at.hop,)), {}
    if named is not None:
        subject = subject._replace(candidate_id=named.arm, round=named.round)
        arm = stores.campaigns.standing_rounds(at.hop, moment=None).arms.get((named.round, named.arm))
        own = {} if arm is None else arm.state.individual.prompts
    prompts = {n: p for n, p in start.origin_prompts.items() if n not in own or p.fields != own[n].fields}
    overlay: dict[str, dict[str, Any]] = {}
    if start.pipeline_overlay:
        rows = resolve_pipeline_for_campaign(stores, at.campaign, at=subject).node_config_schema
        for node, keys in start.pipeline_overlay.items():
            served = {row.key: row for row in rows.get(node, [])}
            if moved := {key: value for key, value in keys.items() if _moved(value, served.get(key))}:
                overlay[node] = moved
    narrowing = start.node_narrowing
    if narrowing:
        read = cut_read(stores, at, payload).rows
        narrowing = {node: asked for node, asked in narrowing.items() if _narrows(read.get(node, []), asked)}
    texts = [text for prompt in prompts.values() for text in prompt.fields.values()]
    versions = [v for v in start.snippet_versions or () if any(v.text in text for text in texts)]
    cut = CycleStart(
        origin_prompts=prompts,
        pipeline_overlay=overlay,
        config_overrides=start.config_overrides,
        node_narrowing=narrowing,
        snippet_versions=versions or None,
    )
    return ForkCyclePayload(**{**dict(payload), "start": cut})


def _moved(asked: object, row: NodeConfigParam | None) -> bool:
    """Whether *asked* differs from what *row* serves, read in the row's type: a word typed at a door is read as every
    door reads it (`layer_fold.py::wire_value`) where the row holds no text."""
    if row is None:
        return True
    if isinstance(asked, str) and row.value is not None and not isinstance(row.value, str):
        try:
            asked = wire_value(asked, text=False)
        except ValueError:
            return True
    return bool(asked != row.value)


def _narrows(rows: list[NodeConfigParam], asked: list[ParamIntent]) -> bool:
    """Whether *asked* lays other than *rows*' own intents: each row's padlock and ticks as served."""
    own = [ParamIntent(key=row.key, open=bool(row.movable_by), allowed=row.permitted) for row in rows]
    try:
        return narrowing_of(rows, asked) != narrowing_of(rows, own)
    except ValueError:
        return True


def _fork_ask(stores: Stores, parent: CampaignCycle, payload: ForkCyclePayload, config: CampaignConfig) -> LaunchAsk:
    """What a fork's money admission asks, on its parent's campaign before any cut, so a refused fork writes nothing:
    bounded as a start-run is, the payload's own budget, admitted from what the parent leaves. It inherits no standing
    budget of its parent's cycle."""
    sends = sends_on(stores, config, CONNECTORS.get(parent.campaign.connector))
    armed = stores.campaigns.read_campaign_ceiling(parent.campaign)
    return LaunchAsk(None, parent.campaign, config.optimization.budget, sends, armed, payload.budget)


def fork_preview(stores: Stores, hop: CycleHop, payload: ForkCyclePayload) -> ForkPreviewResponse:
    """What *payload*, a fork cut at *hop*, would meet, asked without forking: its press (`fork_press`), the press's
    steer and lay (`fork_lay`), then what its money refuses (`ask_refusal`)."""
    at = stores.campaigns.campaign_cycle(hop)
    press = fork_press(stores, at, payload)
    steer, lay = fork_lay(stores, at, press)
    permitted = permitted_models_from_narrowing(permitted_narrowing(stores, at))
    if isinstance(lay, NotFoundError):
        return ForkPreviewResponse(steer=steer, permitted=permitted, refusal=Refusal.of(lay), press=None)
    refused = ask_refusal(stores, _fork_ask(stores, at, press, lay[1].config))
    return ForkPreviewResponse(
        steer=steer, permitted=permitted, refusal=None if refused is None else Refusal.of(refused), press=press
    )


async def start_preview(stores: Stores, asked: StartCheckinPayload | MintCampaignPayload) -> StartPreview:
    """The press a start posts as *asked*, the most it may cost and what an L4 one is expected to, for a draft or a named
    dataset: asked as its handler asks it (`_Start.asked`), and nothing minted, so every refusal its Start meets at its
    ask withholds the press here."""
    # Named for no act, so the campaign its act would name holds nothing here either.
    start = await _start_of(stores, asked, uuid4().hex)
    try:
        async with start.asked() as (_, planned):
            plans, costs = [plan for plan, _ in planned], []
            for plan in plans:
                framed = description_owed(plan, start.task_text) is None
                costs.append(await start_cost(plan, asked.budget, framed=framed))
            price = unpriced = None
            try:
                price = price_roots(plans, asked.budget, on=start.priced_on) if asked.roots else None
            except OperatorInputError as unread:
                if unread.code not in UNPRICED:
                    raise
                unpriced = Refusal.of(unread)
            said = costs_text(costs, await panel_estimate(plans, asked.budget))
            return StartPreview(press=asked, costs=said, price=price, unpriced=unpriced)
    except (OperatorInputError, ConflictError, SendRefusedError) as refused:
        return StartPreview(press=None, refusal=Refusal.of(refused))


@dataclass(frozen=True, slots=True)
class _Start:
    """A start on its source, as its preview, its handler and its job's act each open it (`_start_of`)."""

    stores: Stores
    payload: MintCampaignPayload | StartCheckinPayload
    command_id: str
    dataset_name: str
    # The dataset a campaign can buy its first cell on; none for an upload no Start committed.
    priced_on: str | None
    source: AbstractAsyncContextManager[OpenedSource]

    @property
    def task_text(self) -> str | None:
        return self.payload.task_text if isinstance(self.payload, MintCampaignPayload) else None

    async def planned(self, opened: OpenedSource, *, only: str | None = None) -> list[tuple[CyclePlan, LaunchAsk]]:
        """What it mints: its named roots (*only* one of them, for its own job), else the one root its source declares,
        which stands in no campaign. Each beside what its run asks of money, the one ask its handler refuses and its
        job admits."""
        session, payload = opened.session, self.payload
        if (asked := _roots_asked(self.stores, self.dataset_name, payload, self.command_id)) is not None:
            plans = await root_plans(
                session,
                asked.over(opened.layers),
                asked.roots,
                session.bank.samples,
                campaign_name=asked.campaign_name,
                compared=asked.compared,
                copies=asked.copies,
                only=only,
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
            res, owed = plan.session.bound_resolution, description_owed(plan, self.task_text)
            refuse_untasked(res, plan.session.dataset, raised=requested, owed=owed)
            config = effective_config(plan.spec, self.stores.root)
            sends = sends_on(self.stores, config, plan.session.backend_client.connector)
            declared = config.optimization.budget
            planned.append((plan, LaunchAsk(None, None, declared, sends, requested=requested, step_rounds=steps)))
        return planned

    @asynccontextmanager
    async def asked(self) -> AsyncIterator[tuple[OpenedSource, list[tuple[CyclePlan, LaunchAsk]]]]:
        """Planned as a read, whatever its plans or their money refuse raised here, before any job is asked. What the
        plans opened is closed with the block: each root's job plans it again."""
        async with self.source as opened:
            planned = await self.planned(opened)
            if (refused := await asyncio.to_thread(ask_refusal, self.stores, *(ask for _, ask in planned))) is not None:
                raise refused
            yield opened, planned


async def _start_of(
    stores: Stores,
    payload: MintCampaignPayload | StartCheckinPayload,
    command_id: str,
    *,
    program: object | None = None,
    rows: Sequence[Sample] | None = None,
) -> _Start:
    """*payload*'s start, its dataset or its draft read and its backend asked before its source opens: a named
    dataset's on a host's own *program* and *rows*, a check-in's on the pipeline and bank read here."""
    if isinstance(payload, StartCheckinPayload):
        draft = owned_draft(stores, payload.draft_id)
        served = await source_served(stores, on := draft_source(stores, draft))
        assert_origin_ready(draft, pipeline := draft_pipeline(stores, draft, served))
        await refuse_unreachable(stores, None, served.connector, served.endpoint)
        source, name = open_draft(stores, draft, pipeline, served), draft.dataset_name
        return _Start(stores, payload, command_id, name, None if on.dataset is None else name, source)
    dataset = offered_dataset(stores, payload.dataset_name)
    layers = _typed_layers(stores, dataset, payload)
    if payload.dataset_split is not None:
        layers = laid_over(layers, {"dataset_split": sent(payload.dataset_split)})
    if payload.run_seed is not None:
        layers = laid_over(layers, {"run_seed": payload.run_seed})
    await refuse_unreachable(stores, dataset, dataset.owner, dataset.endpoint)
    source = open_source(stores, dataset, layers, program=program, rows=rows)
    return _Start(stores, payload, command_id, dataset.name, dataset.name, source)


def _typed_layers(stores: Stores, dataset: DatasetDefinition, payload: MintCampaignPayload) -> ConfigLayers:
    return ConfigLayers.of(stores.root, dataset, payload.campaign_config).over(sent(payload.optimization))


UNSENT_LOOKAHEAD = Said(
    key="lookahead",
    tone="attention",
    label="Look-ahead not sent",
    sub="The roots of one act start one at a time: press each root's own look-ahead once it runs.",
)


async def _asked[P: CommandPayload](
    dispatched: Dispatched[P],
    holder: CampaignLaunch | Sequence[CampaignLaunch],
    *,
    hop: CycleHop | None = None,
    asks: Sequence[LaunchAsk] = (),
) -> Asked:
    """A launch's jobs asked at the one door (`request_jobs`) for the command it acts, which each names
    (`Job.command`), off the loop: its sweep and its ask wait on the gate. Call AFTER everything a person types: a
    slot held across an interactive check-in is lost. A queued one's ask, which its own process acts (`worker.py`),
    is filed in the same act, so an asker gone meanwhile leaves neither; a call that does not wait refuses it instead.
    Nothing past the ask is its handler's: the rest is each job's act (`job_act`), in the process that runs it."""
    dispatcher, call = dispatched.dispatcher, dispatched.call
    stores, jobs = dispatcher.stores, dispatcher.job_registry
    command = LaunchCommand(dispatched.command_id, Asker.of(stores.identity), dispatched.door)

    def asked() -> Asked:
        if call.slot == "machine" or asks:
            sweep(stores.root)
        openings = request_jobs(stores=stores, job_registry=jobs, holder=holder, hop=hop, command=command, asks=asks)
        if (lone := openings.jobs[0]).queued and call.no_wait:
            refuse_as_busy(jobs, lone)
        with contextlib.ExitStack() as unasked:
            unasked.push(openings)
            for job in openings.jobs:
                if job.queued:
                    jobs.file_ask(job.job_id)
            unasked.pop_all()
        return openings

    return await admitted_off_loop(asked)


def _answered[P: CommandPayload](dispatched: Dispatched[P], asked: Asked) -> LaunchAnswer:
    """Every launch kind's one answer, its jobs as asked: one that took its slot started in its own process
    (`JobRegistry.start`) unless the door that asked runs it (`CommandCall.here`), a queued one left to the slot that
    frees."""
    if not dispatched.call.here:
        for job in asked.jobs:
            if not job.queued:
                dispatched.dispatcher.job_registry.start(job.job_id)
    return LaunchAnswer(command_id=dispatched.command_id, launches=[LaunchedJob.of(job) for job in asked.jobs])


async def relaunched(replaying: Replaying[Any]) -> LaunchAnswer:
    """Every launch kind's retry: each job its first act's ack recorded, read live as `read_command` reads them (the
    cycle a mint took since that ack included), as the ack recorded them once a record is reaped; root by root where it
    named them."""
    if not isinstance(effect := replaying.end.effect, LaunchedEffect):
        raise replaying.misread(f"a launch's ack names no job, its effect is {effect.kind!r}")
    recorded = effect.launches
    live = await asyncio.to_thread(
        replaying.jobs.launched_by,
        [launch.job_id for launch in recorded],
        principal_id=acting_principal(replaying.stores.identity).id,
    )
    launches = recorded if live is None else [LaunchedJob.of(job) for job in live]
    payload = replaying.payload
    asked = len(payload.roots) or 1 if isinstance(payload, RootsPayload) else 1
    if len(launches) != asked:
        raise replaying.misread(f"a launch's ack names {len(launches)} jobs for {asked} asked")
    return LaunchAnswer(command_id=replaying.end.command_id, launches=launches)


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


@dataclass(frozen=True, slots=True)
class _Acting[P: CommandPayload]:
    """A job's act past its ask: the payload its command filed, on the job, in the process that runs it, on a host's
    own *program* and *rows* where that process is one."""

    dispatcher: CommandDispatcher
    opening: Opening
    job: Job
    payload: P
    program: object | None
    rows: Sequence[Sample] | None

    @property
    def stores(self) -> Stores:
        return self.dispatcher.stores

    @property
    def command(self) -> LaunchCommand:
        assert self.job.command is not None, "an act is its command's"
        return self.job.command

    @property
    def label(self) -> str | None:
        """The root its job is, where its act named them."""
        return self.job.holder.label if isinstance(self.job.holder, CampaignLaunch) else None

    async def minted(self, start: _Start, *, adopting: str | None = None) -> CycleHop:
        """Its cycle planned on *start* (its own root, the ones before it standing by then: `_root_turn`; else the one
        root its source declares), admitted where its ask admitted no comparison, and minted on its job, every refusal
        its plan owes asked before its draft lands; what the plan opened is closed with the mint."""
        async with start.source as opened:
            ((plan, ask),) = await start.planned(opened, only=self.label)
            if self.job.granted is None:
                await admit_alone(ask, self.opening)
            await asyncio.to_thread(opened.land)
            async with framing_paid(plan, start.task_text, adopting=adopting) as (draft_id, framing):
                framed = replace(plan, session=plan.session.framed(framing))
                (hop,) = [minted.hop async for minted in mint([framed], openings=[self.opening], adopting=draft_id)]
                return hop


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
    plan: CyclePlan, task_text: str | None, *, adopting: str | None
) -> AsyncIterator[tuple[str | None, TaskDecomposition]]:
    """The draft a launch's mint adopts and the framing it files, for the block that mints: a Start's own (*adopting*,
    its turns decomposed its task), else the one the decomposition it owes is paid on here. Its door's *task_text*
    frames this campaign alone; its dataset's own description is committed to the dataset under its framing claim, so a
    launch racing it waits there and reads that framing. Asked after every refusal its plan owes, so a refused launch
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
                    framing = await _decomposed(session, draft_id, description)
                    framing.check_budget(source=f"the framing of {'its task text' if task_text else dataset}")
                    if not task_text:
                        stores.tenant_datasets.save_task_context(dataset, framing)
        yield draft_id, framing
    except BaseException:
        if draft_id is not None:
            stores.drafts.discard(stores.drafts.hold(draft_id))
        raise


async def _decomposed(session: Launch, draft_id: str, description: str) -> TaskDecomposition:
    stores = session.store
    provider = checkin_provider(stores)
    # Each prompt field the chain's prompt nodes declare, once per node declaring it.
    fields = (f for node in session.pipeline_read.declared_schema().prompt_nodes() for f in node.prompt_fields)
    with checkin_readout(stores, draft_id), scoped(ledger=draft_ledger(stores, draft_id)):
        async with paid_call(stores=stores, bucket="checkin", provider=provider):
            answer, _ = await run_checkin(
                response_model=checkin_output(fields),
                consultation_instruction="Return a JSON object with exactly these keys. Be concise and actionable.",
                user_content=(
                    "The user has provided a raw context description. Parse it into "
                    f"structured Layer 1 prompt fields.\n\nContext:\n{description}"
                ),
                stores=stores,
            )
    return TaskDecomposition.from_dict({**answer.task_context.model_dump(), "raw_description": description})


async def _reachable(stores: Stores, campaign: Campaign) -> None:
    dataset = campaign_dataset(stores, campaign)
    await refuse_unreachable(stores, dataset, CONNECTORS.get(campaign.connector), dataset.endpoint)


def _start_refused(stores: Stores, at: CampaignCycle, payload: StartRunPayload, *, own_job: str | None) -> None:
    """Refused at its ask, as its offer serves (`cycle_launch_refusal`), and again in its job's act, its own claim
    refusing nothing and its money its live admission's; a rewind past the last close is the operator's to fix."""
    run_state = stores.campaigns.run_state(at.hop, own_job=own_job)
    if refused := run_state.start_refusal:
        raise RefusalError(refused)
    if own_job is None and (barred := cycle_launch_refusal(stores, at, payload.budget)) is not None:
        raise barred
    if (after := payload.mode.from_round) is not None:
        stores.campaigns.rewind_enters(at.hop, after)


async def start_run(dispatched: DispatchedToCycle[StartRunPayload]) -> LaunchAnswer:
    stores, payload, at = dispatched.dispatcher.stores, dispatched.payload, dispatched.at
    await asyncio.to_thread(_start_refused, stores, at, payload, own_job=None)
    holder = CampaignLaunch(campaign_dataset(stores, at.campaign).name, slot=dispatched.call.slot)
    return _answered(dispatched, await _asked(dispatched, holder, hop=at.hop))


async def _start_run_act(acting: _Acting[StartRunPayload]) -> CycleHop:
    """Admits, on the cycle its job claimed at its ask."""
    stores, payload = acting.stores, acting.payload
    at = stores.campaigns.campaign_cycle(payload.hop)
    _start_refused(stores, at, payload, own_job=acting.job.job_id)
    await _reachable(stores, at.campaign)
    declared, armed = cycle_config(stores, at).config.optimization.budget, stores.campaigns.armed_budget(at)
    sends = campaign_sends(stores, at)
    ask = LaunchAsk(at, at.campaign, declared, sends, armed, payload.budget, payload.step_rounds)
    await admit_alone(ask, acting.opening)
    return at.hop


async def fork_cycle(dispatched: DispatchedToCycle[ForkCyclePayload]) -> LaunchAnswer:
    stores, payload, at = dispatched.dispatcher.stores, dispatched.payload, dispatched.at
    # Every refusal its start owes, before a slot is asked: its job's act lays the start again.
    ask = _fork_ask(stores, at, payload, fork_laid(stores, at, payload)[1].config)
    if (refused := await asyncio.to_thread(ask_refusal, stores, ask)) is not None:
        raise refused
    name, on = campaign_dataset(stores, at.campaign).name, at.campaign.campaign_id
    # The start's prompt edits bank before a slot is asked, as a draft's edit banks its own.
    await asyncio.to_thread(library.bank_versions, stores, payload.start, experiment=on)
    holder = CampaignLaunch(name, slot=dispatched.call.slot, campaign_id=on)
    return _answered(dispatched, await _asked(dispatched, holder))


async def _fork_act(acting: _Acting[ForkCyclePayload]) -> CycleHop:
    """Admits and stands under one gate, which a sibling admitted after it reads: its share, its cut and its admission
    filed on the cut, its parent untouched until the fork's run is held, so a refused fork minted nothing that stands
    and leaves its parent's line, inbox, pointer and comparison as they stood. A held fork then leaves its parent and
    the comparison, BEFORE it is taken, so a fork that fails names no parent superseded; from its cut to its take this
    scope withdraws it (`Opening.withdrawn`), its asker gone during its stand included. Its cycle is opened once here,
    before its parent is touched: one its run could not open refuses the fork."""
    stores, payload, opening = acting.stores, acting.payload, acting.opening
    parent = stores.campaigns.campaign_cycle(payload.hop)
    read, laid = fork_laid(stores, parent, payload)
    await _reachable(stores, parent.campaign)
    ask = _fork_ask(stores, parent, payload, laid.config)

    def stood() -> CycleHop:
        cut: CycleHop | None = None
        try:
            with opening.job_registry.admission_gate():
                admit_job(ask, opening)
                cut = cut_operator_fork(stores, payload, read)
                land_admitted(opening, parent._replace(cycle_id=cut.cycle_id))
                return cut
        except BaseException:
            if cut is not None:
                opening.withdrawn(cut)
            raise

    # To its end whatever cancels its asker: a cancel surfacing mid-stand would leave a fork no scope knows it cut.
    fork, owed = await completing(asyncio.to_thread(stood))
    try:
        if owed is not None:
            raise owed
        async with AsyncExitStack() as bound:
            await cycle_opened(stores, fork, bound)
        # It spends the arm's ceiling and moves its parent, so the campaign leaves.
        stores.campaigns.act(parent.hop, ArmAct.FORK)
        await _leave_parent(acting.dispatcher, parent.hop, fork, acting.command.door)
        # The fork's act on its parent: from here the fork stands.
        await asyncio.to_thread(supersede_parent, stores, fork)
    except BaseException:
        await asyncio.to_thread(opening.withdrawn, fork)
        raise
    return fork


async def _leave_parent(dispatcher: CommandDispatcher, parent: CycleHop, fork: CycleHop, door: Door) -> None:
    """On the fork's own authority over its parent: the parent's launch still queued is withdrawn,
    otherwise its run paused. A parent no job holds is left as it stands, no pause asked of it: no
    run would take one, and its refusal would read on a trail whose asker never asked it. A held
    parent no pause reaches is left as it stands, its refusal the pause's own outcome, filed on the
    parent's log."""
    holder = dispatcher.stores.campaigns.holder(parent)
    if holder is None:
        return
    if await asyncio.to_thread(dispatcher.job_registry.cancel_queued, holder.job.job_id) is not None:
        return
    pause = PauseCyclePayload(address=parent.address, reason=f"superseded by fork {fork.cycle_id}")
    with contextlib.suppress(RefusalError):
        await dispatcher.dispatch(CommandCall(pause, door=door))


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
        # An axis its launch leaves out keeps the definition's: only a config's own ``null`` clears one.
        budget = self.budget.model_dump(mode="json", exclude_unset=True, exclude_none=True)
        return layers.over({"budget": budget}) if self.fenced and budget else layers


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
            root, held = RootStart(label=root.label, from_=address, patch=root.patch), source
        roots.append(root)
    compared, copies = len(roots) > 1, payload.copies
    named = campaign_asked(stores, payload.into, command_id, held if copies else None)
    own = Optimize() if held is None else held.declaration.purpose
    purpose = root_purpose(stores, named, own, compared=compared)
    # Started into a comparison it was never fenced in, it is that comparison's root, not its source again.
    copies = copies and purpose.kind == own.kind
    fenced = not copies and not isinstance(purpose, Optimize)
    return _RootsAsked(roots, named, compared=compared, copies=copies, fenced=fenced, budget=payload.budget)


def asked_alone(
    stores: Stores, payload: RootsPayload, command_id: str, label: str, into: str
) -> MintCampaignPayload | StartCheckinPayload:
    """The start of the root *label* alone, joining *into*, as *payload*, the act *command_id* filed, asked it: its share
    of the nodes typed for that act on its own patch (`typed_shares`), none sent for the act. A draft's name their
    optimizer, so its start sends none."""
    body, roots = payload.model_dump(mode="json", exclude_unset=True), payload.roots
    typed = [loop for part in (body, body.get("campaign_config")) if (loop := (part or {}).get("optimization"))]
    if isinstance(payload, MintCampaignPayload) and any(loop.get("nodes") for loop in typed):
        asked = _roots_asked(stores, payload.dataset_name, payload, command_id)
        assert asked is not None, "an act that names a root asks roots"
        layers = _typed_layers(stores, offered_dataset(stores, payload.dataset_name), payload)
        roots = typed_shares(stores, layers, asked.roots, alone=not asked.compared)[1]
        for loop in typed:
            loop.pop("nodes", None)
    alone = [root.model_dump(mode="json", exclude_unset=True) for root in roots if root.label == label]
    press = type(payload).model_validate(body | {"roots": alone, "into": into})
    assert isinstance(press, MintCampaignPayload | StartCheckinPayload), "a start names roots"
    return press


async def mint_campaign(dispatched: Dispatched[MintCampaignPayload]) -> LaunchAnswer:
    return _answered(dispatched, await _start_asked(dispatched))


async def _start_asked[P: (MintCampaignPayload, StartCheckinPayload)](
    dispatched: Dispatched[P], *, draft_id: str | None = None
) -> Asked:
    """A start's jobs, each naming its root, once its ask refused nothing. Several are one comparison, all admitted
    here or none; a lone one's job admits it, since only its ask may queue."""
    payload, call = dispatched.payload, dispatched.call
    stores = dispatched.dispatcher.stores
    start = await _start_of(stores, payload, dispatched.command_id, program=call.program, rows=call.rows)
    # Named for its queue by a draft's label alone (`DraftFile.dataset_name`); every decision reads the draft.
    holder = CampaignLaunch(start.dataset_name, slot=call.slot, draft_id=draft_id)
    async with start.asked() as (opened, planned):
        if len(planned) > 1:
            await asyncio.to_thread(opened.land)
            holders = [replace(holder, label=root.label) for root in payload.roots]
            return await _asked(dispatched, holders, asks=[ask for _, ask in planned])
    return await _asked(dispatched, replace(holder, label=payload.roots[0].label) if payload.roots else holder)


async def _mint_act(acting: _Acting[MintCampaignPayload]) -> CycleHop:
    await _root_turn(acting)
    command_id, program, rows = acting.command.command_id, acting.program, acting.rows
    return await acting.minted(await _start_of(acting.stores, acting.payload, command_id, program=program, rows=rows))


async def _root_turn(acting: _Acting[Any]) -> None:
    """A root mints in its turn, the order its act asked them in: once each before it STARTed or ended, read off
    their lines. So its draw follows the ones filed before it, and a framing its dataset owes and a check-in's draft
    are each one root's at a time, as when one act minted them in a row."""
    order = [root.label for root in acting.payload.roots]
    if not (before := set(order[: order.index(acting.label)] if acting.label in order else ())):
        return

    def turn(box: Box) -> bool | None:
        waits = any(
            isinstance(job.holder, CampaignLaunch) and job.holder.label in before and job.started_at is None
            for job in box.jobs.values()
            if not job.released and job.command is not None and job.command.command_id == acting.command.command_id
        )
        return None if waits else True

    async with deaths_swept(acting.stores.root):
        await acting.dispatcher.job_registry.until(turn)


async def start_checkin(dispatched: DispatchedToDraft[StartCheckinPayload]) -> Handled[LaunchAnswer]:
    """Its job's asked line holds the draft from here (`JobRegistry.draft_starts`): a second Start refuses while it
    waits, and is not found once it minted. A retry under its key answers the first launch, minted or not
    (`relaunched`). The handler's own claim is let go before a job's process starts: its act takes it again."""
    asked = await _start_asked(dispatched, draft_id=dispatched.claim.draft_id)
    dispatched.claim.release()
    return Handled(_answered(dispatched, asked), ack="accepted")


async def _checkin_act(acting: _Acting[StartCheckinPayload]) -> CycleHop:
    """Mints, adopting its draft under the claim it takes here, which ends with its act however it ends: the draft is
    untouched until its job holds a slot. Named roots each take it in their turn, and the draft is paid toward the
    cycle that adopts it: its one cycle, or its last root's, every root before it having planned on the draft; one
    refused may be asked on it again, so it then stands."""
    stores, payload, command_id = acting.stores, acting.payload, acting.command.command_id
    await _root_turn(acting)
    owned_draft(stores, payload.draft_id)
    adopting: str | None = payload.draft_id
    if payload.roots:
        joined, book = campaign_asked(stores, payload.into, command_id, None), stores.commands.book()
        asks = [filed.payload for r in refused_roots(stores, [joined]) if (filed := book.filing(r.command_id))]
        owed = any(isinstance(ask, StartCheckinPayload) and ask.draft_id == payload.draft_id for ask in asks)
        adopting = None if owed or acting.label != payload.roots[-1].label else payload.draft_id
    claim = stores.drafts.claim(payload.draft_id)
    try:
        return await acting.minted(await _start_of(stores, payload, command_id), adopting=adopting)
    finally:
        claim.release()


async def cycle_opened(
    stores: Stores, hop: CycleHop, bound: AsyncExitStack, *, program: object | None = None
) -> Session:
    """THE open of a held job's cycle, in whichever process runs it: its campaign asked again under its claim, its
    cycle bound on what its backend serves now and drift-checked as a resume's, on a host's *program*; what it binds is
    closed by *bound*. A raise is its job's refusal (its exit), never the cycle's stop: the cycle keeps the one it had."""
    refuse_campaign(stores, (at := stores.campaigns.campaign_cycle(hop)).campaign)
    dataset = campaign_dataset(stores, at.campaign)
    session = await bound.enter_async_context(bind_cycle_session(stores, at, dataset, program=program))
    return resumed_session(resolve_resume(session, at.campaign, session.bank.samples))


_ACTS: Mapping[CommandKind, Callable[[_Acting[Any]], Awaitable[CycleHop]]] = {
    CommandKind.START_RUN: _start_run_act,
    CommandKind.FORK_CYCLE: _fork_act,
    CommandKind.MINT_CAMPAIGN: _mint_act,
    CommandKind.START_CHECKIN: _checkin_act,
}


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


def job_act(program: object | None = None, rows: Sequence[Sample] | None = None) -> JobAct:
    """THE act of a job for the command it names, handed to its run (`runner/entry.py::run_job`) by whoever runs it:
    its own process, or the door that asked it (a host's on its own *program* and *rows*). Read off its lines and its
    command's filing alone: one whose filing is gone refuses, and its rung is asked again, as its asker's account
    stands now. Its kind's act holds it on its cycle (past its money admission, each job on the cycle its mint wrote
    or its ask named), its depth press is filed on that cycle before its START, and the cycle is opened for the run."""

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
        await dispatcher.require_rung(payload)
        acting = _Acting(dispatcher, opening, job, payload, program, rows)
        hop = await _unless_ended(jobs, job.job_id, _ACTS[record.kind](acting))
        if isinstance(payload, LaunchPayload) and payload.lookahead is not None:
            # Before the walk's first cell, so an origin's cells are held ahead too.
            pressed = SetSampleLookaheadPayload(address=hop.address, **dict(payload.lookahead))
            await dispatcher.dispatch(CommandCall(pressed, door=command.door))
        async with AsyncExitStack() as bound:
            yield await cycle_opened(stores, hop, bound, program=program)

    return act
