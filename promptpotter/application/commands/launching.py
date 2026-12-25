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
    RunnableDefinition,
    committed_task_context,
    effective_config,
)
from promptpotter.application.datasets.draft_build import checkin_provider, draft_launch_refusal
from promptpotter.application.datasets.draft_campaign import draft_ledger, mint_draft_id, owned_draft
from promptpotter.application.datasets.startability import campaign_dataset, draft_bank, offered_dataset
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.head_to_head_price import (
    StartPreview,
    arm_resolutions,
    capped_cost,
    costs_text,
    price_head_to_head,
    start_cost,
)
from promptpotter.application.initialization.mint import (
    CyclePlan,
    OpenedSource,
    assert_origin_ready,
    laid_over,
    mint,
    open_source,
    refuse_unjoinable,
    resolve_cycle_plan,
    resolve_resume,
    resumed_session,
    root_lay,
    root_plans,
    root_purpose,
    root_source,
)
from promptpotter.application.initialization.open_cycle import completing
from promptpotter.application.initialization.wiring import bind_cycle_session, laid_session
from promptpotter.application.jobs.launcher.admission import (
    Asked,
    account_wallet,
    admit_alone,
    admit_job,
    admitted_off_loop,
    campaign_sends,
    cycle_launch_refusal,
    draft_sends,
    land_admitted,
    paid_call,
    refuse_as_busy,
    refuse_campaign,
    request_jobs,
    sends_on,
)
from promptpotter.application.jobs.launcher.opening import Opening, supersede_parent
from promptpotter.application.jobs.reaper import deaths_swept, sweep
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import (
    DraftSource,
    Resolution,
    ServedPipeline,
    cycle_config,
    draft_pipeline,
    draft_source,
    laid_config,
    merge_outside_run,
    permitted_narrowing,
    source_served,
    steer_verdict,
    unrunnable_refusal,
)
from promptpotter.application.pipeline_responses import ForkPreviewResponse, resolve_pipeline_for_campaign
from promptpotter.application.preflight import refuse_unreachable
from promptpotter.application.runner.entry import JobAct
from promptpotter.application.session import Launch, Session
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import Campaign, CampaignCycle, Compare, Optimize
from promptpotter.domain.campaign_config import CampaignConfig, CycleConfig, LaidSpan
from promptpotter.domain.checkin_draft import DraftFile
from promptpotter.domain.command_effects import LaunchAnswer, LaunchedEffect, LaunchedJob
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    ArmRequest,
    CancelQueuedRunPayload,
    CommandPayload,
    ForkCyclePayload,
    HeadToHeadRequest,
    LaunchPayload,
    MintCampaignPayload,
    MintHeadToHeadPayload,
    PauseCyclePayload,
    RootPatch,
    RootStart,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
    StartRunPayload,
    sent,
)
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.job import CampaignLaunch, Job, LaunchCommand
from promptpotter.domain.layer_fold import wire_value
from promptpotter.domain.money_admit import LaunchAsk, declare_run_budget, launch_refusal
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
from promptpotter.shared.errors import ConflictError, NotFoundError, OperatorInputError, SendRefusedError
from promptpotter.shared.hashing import stable_hash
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
    and what it runs. A refusal past the steer is the lay's own, raised: an unknown candidate, a knob its optimizer
    does not take."""
    steer = steer_verdict(stores, permitted_narrowing(stores, at), payload.start.laid)
    if steer == "refused":
        return steer, NotFoundError("Not found", code="not_found")
    cut = cut_read(stores, at, payload)
    laid = fork_config(stores, at, payload.start, cut)
    select_optimizer(laid.config.optimization, stores.root)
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
    """Whether *asked* lays other than *rows*' own intents: each row's padlock as served, its menu whole."""
    own = [ParamIntent(key=row.key, open=bool(row.movable_by), allowed=row.options) for row in rows]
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


def fork_refusal(
    stores: Stores, at: CampaignCycle, payload: ForkCyclePayload, config: CampaignConfig
) -> SendRefusedError | None:
    """THE money refusal a fork of *at* laid as *config* meets, answered, never raised, on the ask its act admits
    (`_fork_ask`): its handler raises it at the ask, its preview serves it."""
    ask = _fork_ask(stores, at, payload, config)
    asked, _ = declare_run_budget(ask.declared, armed=ask.armed, requested=ask.requested)
    return launch_refusal(account_wallet(stores), asked, ask.sends, tier=tier_ceiling(stores), refusing=None)


def fork_preview(stores: Stores, hop: CycleHop, payload: ForkCyclePayload) -> ForkPreviewResponse:
    """What *payload*, a fork cut at *hop*, would meet, asked without forking: its press (`fork_press`), the press's
    steer and lay (`fork_lay`), then the press's preflight (`fork_refusal`)."""
    at = stores.campaigns.campaign_cycle(hop)
    press = fork_press(stores, at, payload)
    steer, lay = fork_lay(stores, at, press)
    permitted = permitted_models_from_narrowing(permitted_narrowing(stores, at))
    if isinstance(lay, NotFoundError):
        return ForkPreviewResponse(steer=steer, permitted=permitted, refusal=Refusal.of(lay), press=None)
    refused = fork_refusal(stores, at, press, lay[1].config)
    return ForkPreviewResponse(
        steer=steer, permitted=permitted, refusal=None if refused is None else Refusal.of(refused), press=press
    )


async def start_preview(
    stores: Stores,
    asked: StartCheckinPayload | MintCampaignPayload,
    arms: Sequence[ArmRequest] = (),
    head_to_head_id: str | None = None,
) -> StartPreview:
    """The press a start posts as *asked*, and the most it may cost, whether it starts a draft or a named dataset. A
    draft's is refused where its Start's read refuses (`_checkin_served`): no arm, the launch as asked; arms, one
    head-to-head on the launch's bound, priced on the source its Start opens. Run init's refusal of a config it lays
    withholds the press; an unpriced cell only the price."""
    if isinstance(asked, MintCampaignPayload):
        return await _named_preview(stores, asked)
    draft, served, pipeline = await _checkin_served(stores, asked.draft_id)
    source = draft_source(stores, draft)
    if head_to_head_id is None:
        refused = unrunnable_refusal(pipeline, draft.dataset_name, source.dataset)
        if refused is not None:
            return StartPreview(press=None, refusal=Refusal.of(refused))
        purpose = root_purpose(stores, asked.into, Optimize(), compared=False)
        budget, _ = declare_run_budget(
            pipeline.cycle.config.optimization.budget, armed=Budget(), requested=asked.budget
        )
        return StartPreview(press=asked, costs=costs_text([capped_cost(purpose, budget)]))
    request = HeadToHeadRequest(head_to_head_id=head_to_head_id, arms=list(arms), budget=asked.budget)
    launch = {name: value for name, value in dict(asked).items() if name not in ("budget", "lookahead")}
    press = StartCheckinPayload(**{**launch, "head_to_head": request})
    unsent = [] if asked.lookahead is None else [UNSENT_LOOKAHEAD]
    bank = draft_bank(stores, draft, source.dataset)
    assert bank is not None, "a draft its Start's read passed holds its bank: its open cut it, its columns confirmed"
    try:
        merges = arm_resolutions(stores, [press], source, served, bank, name=draft.dataset_name)
    except OperatorInputError as refused:
        return StartPreview(press=None, unsent=unsent, refusal=Refusal.of(refused))
    costs = costs_text([capped_cost(Compare(ruler_version=None), m.cycle.config.optimization.budget) for m in merges])
    try:
        price = price_head_to_head(stores, [press], merges, source, bank, name=draft.dataset_name)
    except OperatorInputError as unpriced:
        if unpriced.code != "cell_unpriced":
            raise
        return StartPreview(press=press, unsent=unsent, unpriced=Refusal.of(unpriced), costs=costs)
    return StartPreview(press=press, unsent=unsent, price=price, costs=costs)


async def _named_preview(stores: Stores, asked: MintCampaignPayload) -> StartPreview:
    """A named start planned as its act plans it, and nothing minted: every refusal of its ask and of its plans, and
    each root's bound."""
    dataset, layers = _mint_layers(stores, asked)
    try:
        # Named for no act, so the campaign its act would name holds nothing here either.
        roots = _roots_asked(stores, dataset, asked, uuid4().hex)
        served = None
        if roots is None or not roots.compared:
            served, _ = await _mint_ask(stores, asked, dataset, layers, roots)
        async with open_source(stores, dataset, layers, served=served) as opened:
            plans = await _planned(stores, opened, roots)
            costs = [
                await start_cost(plan, asked.budget, framed=description_owed(plan.session, asked.task_text) is None)
                for plan in plans
            ]
    except (OperatorInputError, ConflictError) as refused:
        return StartPreview(press=None, refusal=Refusal.of(refused))
    return StartPreview(press=asked, costs=costs_text(costs))


async def _planned(
    stores: Stores, opened: OpenedSource, asked: _RootsAsked | None, *, only: str | None = None, into: str | None = None
) -> list[CyclePlan]:
    """What a start on *opened* mints: its named roots (*only* one of them, for its own job), else the one root its
    source declares, joining *into*."""
    session = opened.session
    if asked is not None:
        return await root_plans(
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
    laid, config = laid_session(session, opened.layers)
    purpose = root_purpose(stores, into, Optimize(), compared=False)
    plans = [
        replace(resolve_cycle_plan(laid, config, purpose, laid.bank.samples, start=opened.start), campaign_name=into)
    ]
    if into is not None:
        await refuse_unjoinable(plans)
    return plans


UNSENT_LOOKAHEAD = Said(
    key="lookahead",
    tone="attention",
    label="Look-ahead not sent",
    sub="A head-to-head's arms start one at a time: press each arm's own look-ahead once it runs.",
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
    cycle a mint took since that ack included), as the ack recorded them once a record is reaped; arm by arm where it
    asked a head-to-head."""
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
    arms = payload.head_to_head if isinstance(payload, MintHeadToHeadPayload | StartCheckinPayload) else None
    roots = payload.roots if isinstance(payload, MintCampaignPayload) else [] if arms is None else arms.arms
    asked = len(roots) or 1
    if len(launches) != asked:
        raise replaying.misread(f"a launch's ack names {len(launches)} jobs for {asked} asked")
    return LaunchAnswer(command_id=replaying.end.command_id, launches=launches)


def launch_cancels(jobs: list[Job], stores: Stores, door: Door) -> list[CommandCall[CommandPayload]]:
    """A launch's `cancel`: each live job's own act, resolved for every job before any is
    dispatched: a queued one withdrawn, a running run paused on its own cycle in *stores*, each
    keyed by the job so a retried cancel acts once. A job no command of *stores* cancels now — its
    cycle refusing the pause (`RunState.pause_refusal`) among them — refuses them all."""
    acts: list[CommandCall[CommandPayload]] = []
    for job in jobs:
        key = f"cancel:{job.job_id}"
        if job.released:
            continue
        if job.queued:
            acts.append(CommandCall(CancelQueuedRunPayload(job_id=job.job_id), key, door=door))
            continue
        if job.hop is None:
            raise ConflictError(f"{job.what} names no cycle to pause yet; cancel again", code="task_uncancellable")
        if not job.runs_in(stores.campaigns.workspace):
            raise ConflictError(f"{job.what} runs in a workspace this caller does not hold", code="task_uncancellable")
        if refusal := stores.campaigns.run_state(job.hop).pause_refusal:
            raise ConflictError(f"{job.what}: {refusal.message}", code="task_uncancellable")
        pause = PauseCyclePayload(address=job.hop.address, reason="command cancelled")
        acts.append(CommandCall(pause, key, door=door))
    return acts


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
    def door(self) -> Door:
        assert self.job.command is not None, "an act is its command's"
        return self.job.command.door

    @property
    def seat(self) -> str | None:
        """The arm its job is, where it acts for one of a head-to-head's."""
        return self.job.holder.arm if isinstance(self.job.holder, CampaignLaunch) else None

    @property
    def command_id(self) -> str:
        assert self.job.command is not None, "an act is its command's"
        return self.job.command.command_id

    async def minted(
        self,
        source: AbstractAsyncContextManager[OpenedSource],
        *,
        asked: _RootsAsked | None = None,
        into: str | None = None,
        task_text: str | None = None,
        adopting: str | None = None,
    ) -> CycleHop:
        """Its cycle planned on *source* (its own root of *asked*, the ones before it standing by then: `_root_turn`;
        else the one root *source* declares, joining *into*) and minted on its job, every refusal its plan owes asked
        before its draft lands; what the plan opened is closed with the mint."""
        async with source as opened:
            plans = await _planned(self.stores, opened, asked, only=self.seat, into=into)
            await asyncio.to_thread(opened.land)
            async with framing_paid(plans[0].session, task_text, adopting=adopting) as draft_id:
                (hop,) = [minted.hop async for minted in mint(plans, openings=[self.opening], adopting=draft_id)]
                return hop


def description_owed(session: Launch, task_text: str | None) -> str | None:
    """Its door's *task_text* unless its dataset's filed decomposition is of that text, else its dataset's own while no
    framing is committed; none under `task_framing: off`."""
    if session.bound_resolution.cycle.config.task_framing == "off":
        return None
    if task_text:
        filed = session.store.tenant_datasets.load_task_context(session.measured_dataset)
        return None if filed.raw_description == task_text else task_text
    if session.dataset is None or committed_task_context(session.store, session.dataset):
        return None
    return session.dataset.framing.description or None


@asynccontextmanager
async def framing_paid(session: Launch, task_text: str | None, *, adopting: str | None) -> AsyncIterator[str | None]:
    """The draft a launch's mint adopts, for the block that mints: a Start's own (*adopting*, its turns decomposed its
    task), else the one the decomposition it owes is paid on here and committed to its dataset, owed and paid under
    its dataset's framing claim, so a launch racing it waits there and reads that framing. Asked after every refusal
    its plan owes, so a refused launch pays nothing; a raise inside the block discards the draft paid on."""
    if adopting is not None:
        yield adopting
        return
    stores, dataset, draft_id = session.store, session.measured_dataset, None
    try:
        with await await_lock(stores.tenant_datasets.task_context_claim(dataset)):
            if (description := description_owed(session, task_text)) is not None:
                draft_id = mint_draft_id()
                make_dirs(stores.drafts.draft_dir(draft_id))
                framing = await _decomposed(session, draft_id, description)
                stores.tenant_datasets.save_task_context(dataset, framing)
        yield draft_id
    except BaseException:
        if draft_id is not None:
            stores.drafts.discard(stores.drafts.hold(draft_id))
        raise


async def _decomposed(session: Launch, draft_id: str, description: str) -> TaskDecomposition:
    stores = session.store
    provider = checkin_provider(stores)
    # Each prompt field the chain's prompt nodes declare, once per node declaring it.
    fields = (f for node in session.pipeline_read.declared_schema().prompt_nodes() for f in node.prompt_fields)
    with scoped(ledger=draft_ledger(stores, draft_id)):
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
    laid = fork_laid(stores, at, payload)[1]
    if (refused := await asyncio.to_thread(fork_refusal, stores, at, payload, laid.config)) is not None:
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
        except BaseException as exc:
            if cut is not None:
                opening.withdrawn(cut, exc)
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
        await _leave_parent(acting.dispatcher, parent.hop, fork, acting.door)
        # The fork's act on its parent: from here the fork stands.
        await asyncio.to_thread(supersede_parent, stores, fork)
    except BaseException as exc:
        await asyncio.to_thread(opening.withdrawn, fork, exc)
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
        budget = self.budget.model_dump(mode="json", exclude_unset=True)
        return layers.over({"budget": budget}) if self.fenced and budget else layers


def _head_to_head_roots(request: HeadToHeadRequest) -> _RootsAsked:
    """THE one place a head-to-head's arms become roots: a comparison whatever their count."""
    roots = [RootStart(label=arm.arm_key, patch=RootPatch(config_overrides=arm.optimization)) for arm in request.arms]
    return _RootsAsked(roots, request.head_to_head_id, compared=True, budget=request.budget)


def _roots_asked(
    stores: Stores, dataset: RunnableDefinition, payload: MintCampaignPayload, command_id: str
) -> _RootsAsked | None:
    """*payload*'s roots, each source by its whole address and their campaign named: as asked, else a copy's its
    source's, else one named for the act, so every job of the act names one."""
    if not payload.roots:
        return None
    roots, held = [], None
    for root in payload.roots:
        if root.from_ is not None:
            subject = Subject.parse_address(root.from_)
            address = (resolve_cycle if subject.cycle_id else resolve_subject)(stores, subject).address
            source = root_source(stores, address)[1]
            if source.dataset_name != dataset.name:
                raise OperatorInputError(
                    f"{address} measured {source.dataset_name}, this start {dataset.name}: start it on its own dataset"
                )
            root, held = RootStart(label=root.label, from_=address, patch=root.patch), source
        roots.append(root)
    compared, copies = len(roots) > 1, payload.copies
    standing = stores.campaigns.standing(held) if copies and held is not None else None
    named = payload.into or (standing and standing.campaign_name) or f"campaign-{stable_hash([command_id], length=8)}"
    own = Optimize() if held is None else held.declaration.purpose
    purpose = root_purpose(stores, named, own, compared=compared)
    # Started into a comparison it was never fenced in, it is that comparison's root, not its source again.
    copies = copies and purpose.kind == own.kind
    fenced = not copies and not isinstance(purpose, Optimize)
    return _RootsAsked(roots, named, compared=compared, copies=copies, fenced=fenced, budget=payload.budget)


def _mint_layers(stores: Stores, payload: MintCampaignPayload) -> tuple[RunnableDefinition, ConfigLayers]:
    dataset = offered_dataset(stores, payload.dataset_name)
    layers = ConfigLayers.of(stores.root, dataset, payload.campaign_config).over(sent(payload.optimization))
    if payload.dataset_split is not None:
        layers = laid_over(layers, {"dataset_split": sent(payload.dataset_split)})
    return dataset, layers


async def _mint_ask(
    stores: Stores,
    payload: MintCampaignPayload,
    dataset: RunnableDefinition,
    layers: ConfigLayers,
    asked: _RootsAsked | None,
) -> tuple[ServedPipeline, LaunchAsk]:
    """What the one campaign a mint starts reads of its backend and asks of money, refused as run init refuses it, as a
    check-in's Start is: before its job."""
    source = DraftSource(dataset, dataset.owner, dataset.endpoint, {}, stores.root)
    served, start = await source_served(stores, source), None
    if asked is None:
        config = None
    elif asked.copies:
        address = asked.roots[0].from_
        assert address is not None, "a copy names the root it copies"
        config = effective_config(root_source(stores, address)[1].declaration.spec, stores.root)
    else:
        layers, start = root_lay(stores, asked.over(layers), asked.roots[0], alone=True)
        config = None
    if config is None:
        res = merge_outside_run(stores, source.local, layers, served, bank=None)
        res = replace(res, cycle=CycleConfig.laid(res.cycle.config, [LaidSpan(start=start)]))
        if (refused := unrunnable_refusal(res, dataset.name, dataset)) is not None:
            raise refused
        config = laid_config(stores, layers, connector=dataset.owner, schema=None)[0]
    sends = sends_on(stores, config, dataset.owner)
    declared = config.optimization.budget
    return served, LaunchAsk(None, None, declared, sends, Budget(), payload.budget, payload.step_rounds)


async def mint_campaign(dispatched: Dispatched[MintCampaignPayload]) -> LaunchAnswer:
    # Its ask refuses here, before a slot is asked for: its job would refuse it only later.
    stores, payload = dispatched.dispatcher.stores, dispatched.payload
    dataset, layers = _mint_layers(stores, payload)
    asked = _roots_asked(stores, dataset, payload, dispatched.command_id)
    holder = CampaignLaunch(dataset.name, slot=dispatched.call.slot)
    if asked is not None and asked.compared:
        await refuse_unreachable(stores, dataset, dataset.owner, dataset.endpoint)
        return _answered(dispatched, await _together(dispatched, holder, asked, open_source(stores, dataset, layers)))
    await _mint_ask(stores, payload, dataset, layers, asked)
    return _answered(dispatched, await _asked(dispatched, holder))


async def _mint_act(acting: _Acting[MintCampaignPayload]) -> CycleHop:
    """Admits, plans, mints; one of a comparison's in its turn, its money its ask's."""
    stores, payload = acting.stores, acting.payload
    dataset, layers = _mint_layers(stores, payload)
    if (asked := _roots_asked(stores, dataset, payload, acting.command_id)) is not None and asked.compared:
        await _root_turn(acting, asked)
    await refuse_unreachable(stores, dataset, dataset.owner, dataset.endpoint)
    served = None
    if asked is None or not asked.compared:
        served, ask = await _mint_ask(stores, payload, dataset, layers, asked)
        await admit_alone(ask, acting.opening)
    source = open_source(stores, dataset, layers, served=served, program=acting.program, rows=acting.rows)
    return await acting.minted(source, asked=asked, task_text=payload.task_text)


async def _together[P: CommandPayload](
    dispatched: Dispatched[P],
    holder: CampaignLaunch,
    asked: _RootsAsked,
    source: AbstractAsyncContextManager[OpenedSource],
) -> Asked:
    """One comparison's roots planned as a read on one opened *source*, every plan's refusal and their all-or-none
    money answered here: asked together, each job naming its root and holding what its budget and sends were granted,
    or none. What the plans opened is closed before any is answered: each root's job plans it again."""
    stores = dispatched.dispatcher.stores
    steps = dispatched.payload.step_rounds if isinstance(dispatched.payload, MintCampaignPayload) else None
    async with source as opened:
        plans = await _planned(stores, opened, asked)
        await asyncio.to_thread(opened.land)
        configs = [(effective_config(p.spec, stores.root), p.session.backend_client.connector) for p in plans]
        asks = [
            LaunchAsk(None, None, c.optimization.budget, sends_on(stores, c, on), step_rounds=steps)
            for c, on in configs
        ]
        return await _asked(dispatched, [replace(holder, arm=root.label) for root in asked.roots], asks=asks)


async def _root_turn(acting: _Acting[Any], asked: _RootsAsked) -> None:
    """A root mints in its turn, the order its act asked them in: once each before it STARTed or ended, read off
    their lines. So its draw follows the ones filed before it, and a framing its dataset owes and a check-in's draft
    are each one root's at a time, as when one act minted them in a row."""
    order = [root.label for root in asked.roots]
    before = set(order[: order.index(acting.seat)] if acting.seat in order else ())

    def turn(box: Box) -> bool | None:
        ahead = (
            job for job in box.jobs.values() if job.command is not None and job.command.command_id == acting.command_id
        )
        waits = any(
            isinstance(job.holder, CampaignLaunch) and job.holder.arm in before and job.started_at is None
            for job in ahead
            if not job.released
        )
        return None if waits else True

    async with deaths_swept(acting.stores.root):
        await acting.dispatcher.job_registry.until(turn)


async def mint_head_to_head(dispatched: Dispatched[MintHeadToHeadPayload]) -> LaunchAnswer:
    """A host's arms are left for its own loop to run, one after another (`embedded_run.py::run_head_to_head`)."""
    stores, payload = dispatched.dispatcher.stores, dispatched.payload
    dataset = offered_dataset(stores, payload.dataset_name)
    await refuse_unreachable(stores, dataset, dataset.owner, dataset.endpoint)
    source = open_source(stores, dataset, ConfigLayers.of(stores.root, dataset, payload.campaign_config))
    holder = CampaignLaunch(dataset.name, slot=dispatched.call.slot)
    asked = _head_to_head_roots(payload.head_to_head)
    return _answered(dispatched, await _together(dispatched, holder, asked, source))


async def _arm_act(acting: _Acting[MintHeadToHeadPayload]) -> CycleHop:
    """Plans its own root of the head-to-head its act asked, in its turn, and mints it: its money was its ask's."""
    stores, payload = acting.stores, acting.payload
    asked = _head_to_head_roots(payload.head_to_head)
    await _root_turn(acting, asked)
    dataset = offered_dataset(stores, payload.dataset_name)
    source = open_source(stores, dataset, ConfigLayers.of(stores.root, dataset, payload.campaign_config))
    return await acting.minted(source, asked=asked)


async def _checkin_served(stores: Stores, draft_id: str) -> tuple[DraftFile, ServedPipeline, Resolution]:
    """Refused on the Start's one backend read, which its open lands on."""
    draft = owned_draft(stores, draft_id)
    served = await source_served(stores, draft_source(stores, draft))
    assert_origin_ready(draft, pipeline := draft_pipeline(stores, draft, served))
    return draft, served, pipeline


async def start_checkin(dispatched: DispatchedToDraft[StartCheckinPayload]) -> Handled[LaunchAnswer]:
    """Its job's asked line holds the draft from here (`JobRegistry.draft_starts`): a second Start refuses while it
    waits, and is not found once it minted. A retry under its key answers the first launch, minted or not
    (`relaunched`). The handler's own claim is let go before a job's process starts: its act takes it again."""
    stores, start, claim = dispatched.dispatcher.stores, dispatched.payload, dispatched.claim
    draft, served, pipeline = await _checkin_served(stores, claim.draft_id)
    # Named for its queue by the draft's label alone (`DraftFile.dataset_name`); every decision reads the draft.
    holder = CampaignLaunch(draft.dataset_name, slot=dispatched.call.slot, draft_id=claim.draft_id)
    if start.head_to_head is not None:
        await refuse_unreachable(stores, None, served.connector, served.endpoint)
        source = open_source(stores, None, None, claim=claim, served=served)
        asked = await _together(dispatched, holder, _head_to_head_roots(start.head_to_head), source)
    else:
        if refused := await asyncio.to_thread(draft_launch_refusal, stores, draft, pipeline, start.budget):
            raise refused
        asked = await _asked(dispatched, holder)
    claim.release()
    return Handled(_answered(dispatched, asked), ack="accepted")


async def _checkin_act(acting: _Acting[StartCheckinPayload]) -> CycleHop:
    """Admits, plans, mints, adopting its draft under the claim it takes here, which ends with its act however it
    ends: the draft is untouched until its job holds a slot. Arms each take it in their turn, their money their
    ask's, and the draft is paid toward the cycle that adopts it: its one cycle, or its last arm's, every arm before
    it having planned on the draft."""
    stores, start = acting.stores, acting.payload
    arms = None if start.head_to_head is None else _head_to_head_roots(start.head_to_head)
    if arms is not None:
        await _root_turn(acting, arms)
    owned_draft(stores, start.draft_id)
    claim = stores.drafts.claim(start.draft_id)
    try:
        draft, served, pipeline = await _checkin_served(stores, start.draft_id)
        if arms is None:
            await refuse_unreachable(stores, None, served.connector, served.endpoint)
            declared = pipeline.cycle.config.optimization.budget
            ask = LaunchAsk(None, None, declared, draft_sends(stores, draft), Budget(), start.budget)
            await admit_alone(ask, acting.opening)
        adopting = start.draft_id if arms is None or acting.seat == arms.roots[-1].label else None
        source = open_source(stores, None, None, claim=claim, served=served)
        return await acting.minted(source, asked=arms, into=start.into, adopting=adopting)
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
    CommandKind.HEAD_TO_HEAD: _arm_act,
    CommandKind.START_CHECKIN: _checkin_act,
}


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
        hop = await _ACTS[record.kind](_Acting(dispatcher, opening, job, payload, program, rows))
        if isinstance(payload, LaunchPayload) and payload.lookahead is not None:
            # Before the walk's first cell, so an origin's cells are held ahead too.
            pressed = SetSampleLookaheadPayload(address=hop.address, **dict(payload.lookahead))
            await dispatcher.dispatch(CommandCall(pressed, door=command.door))
        async with AsyncExitStack() as bound:
            yield await cycle_opened(stores, hop, bound, program=program)

    return act
