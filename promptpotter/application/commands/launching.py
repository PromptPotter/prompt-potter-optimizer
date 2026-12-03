from __future__ import annotations

import asyncio
import contextlib
from collections.abc import Awaitable
from contextlib import AsyncExitStack, ExitStack
from dataclasses import replace
from typing import Any, cast

from promptpotter.application import library
from promptpotter.application.commands.dispatcher import (
    Applier,
    CommandCall,
    CommandDispatcher,
    CommandOutcome,
    Dispatched,
    DispatchedToCycle,
    DispatchedToDraft,
    RejectedError,
    Replaying,
)
from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.startability import campaign_dataset, offered_dataset
from promptpotter.application.free_tier import tier_ceiling
from promptpotter.application.initialization.mint import assert_origin_ready
from promptpotter.application.initialization.stages import ForkAsk, HeldLaunch, Launched, LaunchRequest, MintAsk, admit
from promptpotter.application.jobs.launcher.admission import account_wallet, admitted_off_loop
from promptpotter.application.jobs.launcher.held import launched_as
from promptpotter.application.jobs.launcher.opening import ForkCut
from promptpotter.application.optimizer_manifest import select_optimizer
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
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.campaign_config import CycleConfig, LaidSpan
from promptpotter.domain.command_effects import LaunchedEffect, LaunchedJob
from promptpotter.domain.command_events import CommandEffect, QueuedLaunch
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    CancelQueuedRunPayload,
    CommandPayload,
    ForkCyclePayload,
    ForkStart,
    HeadToHeadRequest,
    LaunchPayload,
    LookaheadPress,
    MintCampaignPayload,
    MintHeadToHeadPayload,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    StartCheckinPayload,
    StartRunPayload,
    sent,
)
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.job import InnerRun, Job
from promptpotter.domain.layer_fold import wire_value
from promptpotter.domain.money_admit import declare_run_budget, launch_refusal
from promptpotter.domain.phases import INNER_PAUSE_REFUSAL
from promptpotter.domain.pipeline_overlay import permitted_models_from_narrowing
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import NodeSearchNarrowing, PipelineSchema, narrowing_of
from promptpotter.domain.records.lineage import ArmAct, CycleStart, OriginSource
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, NotFoundError, OperatorInputError, TaskUncancellableError
from promptpotter.shared.identity import Asker, acting_principal, require_capability


def _typed_steer(overlay: dict[str, Any], schema: PipelineSchema) -> dict[str, NodeCall]:
    """Each steered value in its param's declared type at *schema*, as every door sends it
    (`layer_fold.py::wire_value`)."""
    typed: dict[str, NodeCall] = {}
    for node, cfg in overlay.items():
        declared = schema.get_node(node)
        if declared is None:
            names = ", ".join(n.name for n in schema.declared_nodes) or "(none)"
            raise OperatorInputError(f"payload.start steers no node called {node!r}; nodes: {names}")
        params: dict[str, Any] = {}
        for param, value in cfg.items():
            kind = declared.param_types.get(param)
            if kind is None:
                known = ", ".join(sorted(declared.param_types)) or "(none)"
                raise OperatorInputError(f"payload.start: {node!r} carries no {param!r}; params: {known}")
            if isinstance(value, str):
                try:
                    value = wire_value(value, text=kind == "string")
                except ValueError as exc:
                    raise OperatorInputError(f"payload.start steers {node}.{param}, declared {kind}: {exc}") from None
            params[param] = value
        typed[node] = OperatorInputError.validating(NodeCall, params, under=("start", "pipeline_overlay", node))
    return typed


def parse_cycle_start(sent: ForkStart, stores: Stores, at: CampaignCycle) -> CycleStart:
    of, hop = at.campaign, at.hop
    narrowing: dict[str, NodeSearchNarrowing] = {}
    if sent.node_narrowing:
        # The rows served at *hop*, not the root's: a row's menu is its cycle's own declaration.
        rows = resolve_pipeline_for_campaign(stores, of, at=Subject.of((hop,))).node_config_schema
        try:
            narrowing = {node: narrowing_of(rows.get(node, []), asked) for node, asked in sent.node_narrowing.items()}
        except ValueError as exc:
            raise OperatorInputError(f"payload.start.node_narrowing invalid: {exc}") from exc
    verdict = steer_verdict(stores, permitted_narrowing(stores, at), sent.laid)
    if verdict == "refused":
        raise NotFoundError("Not found", code="not_found")
    overlay = _typed_steer(sent.laid, resolved(stores, at).declared) if sent.laid else {}
    for node, call in overlay.items():
        allowed = narrowing[node].param_allowed_values if node in narrowing else {}
        for param, value in call.laid_keys().items():
            if param in allowed and str(value) not in allowed[param]:
                raise OperatorInputError(
                    f"payload.start steers {node}.{param}={value!r} outside its own node_narrowing {allowed[param]}"
                )
    start = CycleStart(
        origin_prompts=sent.origin_prompts,
        pipeline_overlay=overlay,
        optimizer_narrowing=narrowing,
        config_overrides=sent.config_overrides,
        origin_source=OriginSource.FORK_START,
    )
    # Over what *hop* runs, so a knob its parent's start set refuses before a fork is minted.
    parent = cycle_config(stores, at).config
    select_optimizer(
        CycleConfig.laid(parent, [LaidSpan(start=start, scoring_lock=None)]).config.optimization, stores.root
    )
    return start


def fork_preview(stores: Stores, hop: CycleHop, overlay: dict[str, Any]) -> ForkPreviewResponse:
    """What a fork cut at *hop* would meet, asked without forking: its steer, then its press's preflight."""
    at = CampaignCycle(stores.campaigns.campaign(hop.campaign_id), hop.cycle_id)
    narrowing = permitted_narrowing(stores, at)
    steer = steer_verdict(stores, narrowing, overlay)
    refused = None
    if steer != "refused":
        payload = ForkCyclePayload(**dict(hop), start=ForkStart(pipeline_overlay=overlay))
        start = parse_cycle_start(payload.start, stores, at)
        fork = LaunchRequest(campaign_dataset(stores, at.campaign), payload.budget, ForkAsk(at, payload, start))
        declared, sends = fork.declares(stores)
        asked, _ = declare_run_budget(declared, armed=fork.armed_budget(stores), requested=fork.budget)
        refused = launch_refusal(account_wallet(stores), asked, sends, tier=tier_ceiling(stores), refusing=None)
    return ForkPreviewResponse(
        steer=steer,
        permitted=permitted_models_from_narrowing(narrowing),
        refusal=None if refused is None else Refusal.of(refused),
    )


def _press_admitted(dispatcher: CommandDispatcher, payload: LaunchPayload) -> None:
    """A launch at depth needs the press's own rung, refused before anything is admitted."""
    if payload.lookahead is not None:
        kind = CommandKind.SET_SAMPLE_LOOKAHEAD
        require_capability(dispatcher.stores.identity, kind.capability, subject=f"command {kind}")


async def _admitted[P: CommandPayload](dispatched: Dispatched[P], request: LaunchRequest) -> LaunchRequest:
    """*request*, held where its dispatcher holds it (`Inline`), planned (`LaunchRequest.planned`),
    then admitted for the command it acts, off the loop: its sweep and its admission wait on the
    gate. A refusal closes what its arms planned off. A queued one's ask names that command, which
    its own process acts again (`QueuedLaunch`), filed in the same act, so an asker gone meanwhile
    leaves neither."""
    dispatcher = dispatched.dispatcher
    stores, jobs = dispatcher.stores, dispatcher.job_registry
    request = await replace(request, inline=dispatcher.inline).planned(stores)

    def admitted_and_asked() -> LaunchRequest:
        admitted = admit(request, stores=stores, job_registry=jobs)
        for job in (opening.job for opening in admitted.openings if opening.job.queued):
            with ExitStack() as unasked:
                unasked.callback(jobs.cancel_queued, job.job_id)
                jobs.file_ask(
                    QueuedLaunch(
                        **dict(launched_as(stores, jobs.jobs_dir, job.job_id)),
                        asker=Asker.of(stores.identity),
                        command_id=dispatched.command_id,
                        door=dispatched.door,
                    )
                )
                unasked.pop_all()
        return admitted

    async with AsyncExitStack() as refused:
        refused.push_async_exit(request.closing)
        admitted = await admitted_off_loop(admitted_and_asked)
        refused.pop_all()
    return admitted


async def _hand_over(
    dispatcher: CommandDispatcher,
    door: Door,
    press: LookaheadPress | None,
    admitted: LaunchRequest,
    holding: Awaitable[list[HeldLaunch]] | None = None,
) -> Launched:
    """*admitted* handed where its runs go (*holding*: a held step acting once the run is held, a
    fork's cut on its parent; else its hold), its depth *press* filed as `set-sample-lookahead` on
    each cycle its runs now hold: before the walk's first cell, so an origin's cells are held ahead
    too."""

    async def at_depth() -> list[HeldLaunch]:
        held = await (holding or admitted.handed())
        if press is None:
            return held
        async with AsyncExitStack() as pressing:
            for launch in held:
                pressing.push_async_exit(launch.closing)
            for launch in held:
                hop = launch.hop
                pressed = SetSampleLookaheadPayload.model_validate(
                    {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id, **press.model_dump()}
                )
                await dispatcher.dispatch(CommandCall(pressed, door=door))
            pressing.pop_all()
        return held

    return await admitted.launched(at_depth())


def _launched_effect(ran: Launched) -> CommandEffect:
    """Every launch kind's ack: each job its act launched or admitted."""
    return LaunchedEffect(launches=ran.launches)


async def relaunched(replaying: Replaying[Any]) -> Launched:
    """Every launch kind's retry: each job its first act's ack recorded, read live as
    `read_command` reads them (the cycle a queued mint took since that ack included), as the ack
    recorded them once a record is reaped; arm by arm where it asked a head-to-head, watching no
    exit (another act owns them)."""
    if not isinstance(effect := replaying.end.effect, LaunchedEffect):
        raise replaying.misread(f"a launch's ack names no job, its effect is {effect.kind!r}")
    recorded = effect.launches
    live = await asyncio.to_thread(
        replaying.jobs.launched_by,
        [launch.job_id for launch in recorded],
        principal_id=acting_principal(replaying.stores.identity).id,
    )
    launches = recorded if live is None else [LaunchedJob.of(job) for job in live]
    arms: HeadToHeadRequest | None = None
    if isinstance(payload := replaying.payload, MintHeadToHeadPayload | StartCheckinPayload):
        arms = payload.head_to_head
    asked = 1 if arms is None else len(arms.arms)
    # Arms never queue, so every arm names its cycle.
    if len(launches) != asked or (arms is not None and any(at.hop is None for at in launches)):
        raise replaying.misread(f"a launch's ack names {len(launches)} jobs for {asked} asked")
    return Launched(launches)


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
        if isinstance(job.holder, InnerRun):
            raise TaskUncancellableError(f"{job.what}: {INNER_PAUSE_REFUSAL}")
        if job.hop is None:
            raise TaskUncancellableError(f"{job.what} names no cycle to pause yet; cancel again")
        if job.workspace != str(stores.campaigns.workspace):
            raise TaskUncancellableError(f"{job.what} runs in a workspace this caller does not hold")
        if refusal := stores.campaigns.run_state(job.hop).pause_refusal:
            raise TaskUncancellableError(f"{job.what}: {refusal}")
        pause = PauseCyclePayload(
            campaign_id=job.hop.campaign_id, cycle_id=job.hop.cycle_id, reason="command cancelled"
        )
        acts.append(CommandCall(pause, key, door=door))
    return acts


async def start_run(dispatched: DispatchedToCycle[StartRunPayload]) -> Applier[Launched]:
    dispatcher, payload, hop = dispatched.dispatcher, dispatched.payload, dispatched.at.hop
    stores = dispatcher.stores
    _press_admitted(dispatcher, payload)

    # A retry under its key answers its ack (`relaunched`) before this start refusal is asked; a
    # promoted launch's own claim is on the cycle since it queued, and refuses nothing.
    claimed = None if dispatcher.inline is None else dispatcher.inline.claimed

    async def _apply_start() -> Launched:
        run_state = stores.campaigns.run_state(hop, own_job=None if claimed is None else claimed.job_id)
        if run_state.start_refusal:
            raise RejectedError(run_state.start_refusal)
        # Refused before a slot is taken: a rewind past the last close is the operator's to fix.
        if (after := payload.mode.from_round) is not None:
            stores.campaigns.rewind_enters(hop, after)
        at = dispatched.at
        request = LaunchRequest(
            campaign_dataset(stores, at.campaign),
            payload.budget,
            at,
            step_rounds=payload.step_rounds,
            mode=payload.mode,
        )
        admitted = await _admitted(dispatched, request)
        return await _hand_over(dispatcher, dispatched.door, payload.lookahead, admitted)

    return Applier(_apply_start, effect_fn=_launched_effect)


async def fork_cycle(dispatched: DispatchedToCycle[ForkCyclePayload]) -> Applier[Launched]:
    dispatcher, payload, at = dispatched.dispatcher, dispatched.payload, dispatched.at
    stores = dispatcher.stores
    _press_admitted(dispatcher, payload)
    start = parse_cycle_start(payload.start, stores, at)

    async def _apply_fork() -> Launched:
        # The start's prompt edits bank before a slot is asked, as a draft's edit banks its own.
        await asyncio.to_thread(library.bank_versions, stores, payload.start, experiment=payload.campaign_id)
        # Bounded as a start-run is: the payload's own budget, admitted from what the parent leaves.
        dataset = campaign_dataset(stores, at.campaign)
        fork = ForkAsk(at, payload, start)
        request = LaunchRequest(dataset, payload.budget, fork, mode=payload.mode)
        admitted = await _admitted(dispatched, request)
        held = _held_fork(dispatched, admitted)
        return await _hand_over(dispatcher, dispatched.door, payload.lookahead, admitted, held)

    return Applier(_apply_fork, effect_fn=_launched_effect)


async def _held_fork(dispatched: Dispatched[ForkCyclePayload], admitted: LaunchRequest) -> list[HeldLaunch]:
    """Its parent untouched until the fork's run is held: a refused fork cut nothing, and leaves
    its parent's line, inbox, pointer and comparison as they stood. A held fork then leaves its
    parent and the comparison, BEFORE the cut is taken, so a fork that fails names no parent
    superseded; its opening's exit withdraws the cut."""
    dispatcher = dispatched.dispatcher
    (held,) = await admitted.handed()
    cut = held.opening.cut
    assert cut is not None, "a fork's admission cut it"
    async with AsyncExitStack() as closing:
        closing.push_async_exit(held.closing)
        # It spends the arm's ceiling and moves its parent, so the campaign leaves.
        dispatcher.stores.campaigns.act(cut.parent, ArmAct.FORK)
        await _leave_parent(dispatcher, cut, dispatched.door)
        await asyncio.to_thread(held.opening.take_cut)
        closing.pop_all()
    return [held]


async def _leave_parent(dispatcher: CommandDispatcher, cut: ForkCut, door: Door) -> None:
    """On the fork's own authority over its parent: the parent's launch still queued is withdrawn,
    otherwise its run paused; a parent no pause reaches is left as it stands, its refusal the
    pause's own outcome, filed on the parent's log."""
    stores, parent = dispatcher.stores, cut.parent
    holder = stores.campaigns.holder(parent)
    job = None if holder is None else holder.job
    cancel = dispatcher.job_registry.cancel_queued
    if job is not None and await asyncio.to_thread(cancel, job.job_id) is not None:
        return
    pause = PauseCyclePayload(
        campaign_id=parent.campaign_id, cycle_id=parent.cycle_id, reason=f"superseded by fork {cut.child.cycle_id}"
    )
    with contextlib.suppress(ConflictError):
        await dispatcher.dispatch(CommandCall(pause, door=door))


async def mint_campaign(dispatched: Dispatched[MintCampaignPayload]) -> Applier[Launched]:
    dispatcher, payload = dispatched.dispatcher, dispatched.payload
    _press_admitted(dispatcher, payload)

    async def _apply_mint() -> Launched:
        dataset = offered_dataset(dispatcher.stores, payload.dataset_name)
        layers = ConfigLayers.of(dataset, payload.campaign_config).over(sent(payload.optimization))
        ask = MintAsk(layers, payload.task_text)
        request = LaunchRequest(dataset, payload.budget, ask, step_rounds=payload.step_rounds)
        # Refused here, before a slot is asked for: a queued mint would refuse it only later.
        request.declares(dispatcher.stores)
        admitted = await _admitted(dispatched, request)
        return await _hand_over(dispatcher, dispatched.door, payload.lookahead, admitted)

    return Applier(_apply_mint, effect_fn=_launched_effect)


async def mint_head_to_head(dispatched: Dispatched[MintHeadToHeadPayload]) -> Applier[Launched]:
    """A host's arms answer at their admission, run in its own loop (`LaunchRequest.run_here`)."""
    dispatcher, payload = dispatched.dispatcher, dispatched.payload
    stores, request, name = dispatcher.stores, payload.head_to_head, payload.dataset_name

    async def _act() -> Launched:
        dataset = offered_dataset(stores, name)
        ask = MintAsk(ConfigLayers.of(dataset, payload.campaign_config), arms=request)
        admitted = await _admitted(dispatched, LaunchRequest(dataset, Budget(), ask))
        return admitted.answer if admitted.hosted is not None else await admitted.launched()

    return Applier(_act, effect_fn=_launched_effect, rides=Launched.withdraw)


async def start_checkin(dispatched: DispatchedToDraft[StartCheckinPayload]) -> Applier[Launched]:
    dispatcher, start, claim = dispatched.dispatcher, dispatched.payload, dispatched.claim
    stores = dispatcher.stores
    _press_admitted(dispatcher, start)

    # The claim and the slot ride the admitted launch to its mint; a second Start refuses while it
    # holds the claim, and is not found once it minted. A retry under its key answers the first
    # launch, minted or not (`relaunched`). Arms land its draft once every arm passed its refusals.
    async def _run() -> Launched:
        # Refused before the ack, on the Start's one backend read, which its open lands on.
        draft = owned_draft(stores, claim.draft_id)
        served = await source_served(stores, draft_source(stores, draft))
        assert_origin_ready(draft, draft_pipeline(stores, draft, served))
        ask = MintAsk(checkin=served, claim=claim, label=draft.dataset_name, arms=start.head_to_head)
        return (await _admitted(dispatched, LaunchRequest(None, start.budget, ask))).answer

    return Applier(_run, effect_fn=_launched_effect, ack="accepted", rides=Launched.withdraw)


async def launched(result: Launched, payload: CommandPayload, dispatcher: CommandDispatcher, door: Door) -> Launched:
    """A launch kind's act carried past its ack: a Start's admission, minted and launched at the
    depth it asked, as every door that waits on the launch takes it."""
    if result.admitted is None:
        return result
    press = payload.lookahead if isinstance(payload, LaunchPayload) else None
    return await _hand_over(dispatcher, door, press, result.admitted)


async def dispatch_launch[P: CommandPayload](
    dispatcher: CommandDispatcher, call: CommandCall[P]
) -> CommandOutcome[Launched, P]:
    """A launch kind dispatched and carried past its ack (`launched`), as every door waiting on its
    launch serves it."""
    outcome = cast("CommandOutcome[Launched, P]", await dispatcher.dispatch(call))
    return replace(outcome, result=await launched(outcome.launch, outcome.payload, dispatcher, call.door))
