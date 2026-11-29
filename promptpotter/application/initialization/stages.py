"""A launch's three stages: its request (`mint.py::LaunchRequest`, or a head-to-head's `Arms`), its
admission of one run or N arms (`Admitted`), and each opening held (`HeldLaunch`), answered as one
`Launched` however many it ran: held here, detached to its own process, or queued."""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import Awaitable, Callable, Coroutine
from contextlib import AbstractAsyncContextManager, AsyncExitStack, ExitStack
from dataclasses import dataclass, field
from typing import Any, assert_never

from promptpotter.application.datasets.authored import (
    ConfigLayers,
    effective_config,
    runnable_definition,
)
from promptpotter.application.initialization.mint import (
    CheckinStart,
    CyclePlan,
    Hosted,
    LaunchRequest,
    OpenedCheckin,
    arm_plans,
    mint,
    open_checkin,
)
from promptpotter.application.initialization.wiring import init_services
from promptpotter.application.jobs.holds import sends_on
from promptpotter.application.jobs.launcher.admission import (
    admit_arms,
    admitted_ask,
    refuse_as_busy,
    refuse_campaign,
    request_jobs,
)
from promptpotter.application.jobs.launcher.held import JobSpec, launched_as, spawn_job
from promptpotter.application.jobs.launcher.opening import Opening, slotless_opening
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import ServedPipeline
from promptpotter.application.preflight import refuse_unreachable
from promptpotter.application.session import Launch, Session
from promptpotter.domain.command_effects import LaunchedJob
from promptpotter.domain.command_events import QueuedLaunch
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import HeadToHeadRequest
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.draft_edit import CampaignLayer
from promptpotter.domain.job import CampaignLaunch, EmbeddedRun, InnerRun, Job
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.llm.wallet import Send
from promptpotter.infrastructure.store.dataset_access import ResolvedDataset
from promptpotter.infrastructure.store.draft_store import DraftClaim
from promptpotter.infrastructure.store.stores import Stores


@dataclass(frozen=True, slots=True)
class Inline:
    """A launch answered held in this process: a person's terminal, a host's run (*hosted*), which
    the launch kinds open slotless, or a queued launch's own process, its job *claimed* for it."""

    no_wait: bool = False
    hosted: Hosted | None = None
    claimed: Job | None = None


@dataclass(frozen=True, slots=True)
class Asked:
    """The command a launch acts for, which a queued one's process acts again (`QueuedLaunch`)."""

    command_id: str
    door: Door


@dataclass(frozen=True, slots=True)
class HeldLaunch:
    """A launch past its admission, its cycle on disk: what is left is the run-invocation, an entry
    point's ONE act. *session* is its cycle opened here (`opened`), ``None`` where :meth:`detach`
    hands it to its own process, which opens it (`runner/entry.py::run_job`); each act closes its
    opening's exit (*closing*)."""

    opening: Opening
    hop: CycleHop
    closing: AsyncExitStack
    mode: RunMode  # `Admitted.mode`'s: no door re-derives it
    session: Session | None

    def opened(self) -> Session:
        if self.session is None:
            raise RuntimeError(f"{self.hop} is opened in its own process, never here")
        return self.session

    def job_spec(self) -> JobSpec:
        opening = self.opening
        launched = launched_as(opening.stores, opening.job_registry.jobs_dir, opening.job_id)
        return JobSpec(**dict(launched), hop=self.hop, mode=self.mode, budget=opening.granted)

    async def detach(self) -> asyncio.Task[None]:
        async with self.closing:
            # Until a process takes the job (its spec unbuilt among them), nothing else will ever
            # hand its slot back or stamp its cycle: the opening's exit does, on a raise.
            self.opening.owns(self.hop)
            return await spawn_job(self.opening, self.job_spec())


async def run_each[T](held: list[HeldLaunch], act: Callable[[HeldLaunch], Awaitable[T]]) -> list[T]:
    """*act* on each held launch in order, each closing its own (`HeldLaunch.closing`); a raise
    closes every one after it, whose share no other process would ever hand back."""
    async with AsyncExitStack() as unrun:
        for launch in held:
            # One *act* closed is empty here: the stack closes only the launches it never reached.
            unrun.push_async_exit(launch.closing)
        return [await act(launch) for launch in held]


@dataclass(frozen=True, slots=True)
class Launched:
    """A launch's answer, one run's or a head-to-head's N arms, each job as its ack records it in
    its request's order: ``held`` the runs held here (`Inline`), ``exits`` ending as each detached
    run's process does. A queued run, or a retry under its key, holds and watches none."""

    launches: list[LaunchedJob]
    held: list[HeldLaunch] = field(default_factory=list)
    exits: list[asyncio.Task[None]] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class DatasetArms:
    """Arms on a committed dataset: a framing it still owes is paid once, for every arm. *closing*
    closes what opened the session every arm shares, once the act ends."""

    session: Launch
    layers: ConfigLayers
    closing: AsyncExitStack


@dataclass(frozen=True, slots=True)
class CheckinArms:
    """Arms a check-in's Start mints: the draft's ledger bills the first, and the mint closes it.
    Carries the claim, which refuses every edit of the draft until then."""

    claim: DraftClaim
    opened: OpenedCheckin
    closing: AsyncExitStack


type ArmSource = DatasetArms | CheckinArms


async def dataset_arms(
    stores: Stores, dataset: ResolvedDataset, stated: CampaignLayer | None
) -> DatasetArms:
    """*stated* is a declaration in place of the dataset's own (`ConfigLayers.of`)."""
    definition = runnable_definition(dataset)
    await refuse_unreachable(stores, dataset.name, definition.owner, definition.endpoint)
    closing = AsyncExitStack()
    session = await closing.enter_async_context(
        init_services(dataset_name=dataset.name, identity=stores.identity, stores=stores)
    )
    return DatasetArms(session, ConfigLayers.of(dataset, stated), closing)


async def checkin_arms(
    stores: Stores, claim: DraftClaim, request: HeadToHeadRequest, served: ServedPipeline
) -> CheckinArms:
    await refuse_unreachable(stores, None, served.connector, served.endpoint)
    overlays = [request.declared_optimization(arm) for arm in request.arms]
    closing = AsyncExitStack()
    opened = await closing.enter_async_context(
        open_checkin(stores, claim.draft_id, served, overlays=overlays)
    )
    return CheckinArms(claim, opened, closing)


def _opened(source: ArmSource) -> tuple[Launch, ConfigLayers, OpenedCheckin | None]:
    match source:
        case DatasetArms(session=session, layers=layers):
            return session, layers, None
        case CheckinArms(opened=opened):
            return opened.session, opened.layers, opened
        case _:
            assert_never(source)


@dataclass(frozen=True, slots=True)
class Arms:
    """A head-to-head's request: every arm planned off one *source*, in *request*'s order."""

    source: ArmSource
    request: HeadToHeadRequest
    plans: list[CyclePlan]

    async def minted(self, openings: list[Opening]) -> list[HeldLaunch]:
        """All arms minted, each job landed on its cycle as it lands, each arm's opening riding its
        own `HeldLaunch.closing`; a failure closes every arm, stamping every cycle minted before it.
        Each arm's session is the source's, which the admission's act closes past every hand-off."""
        closings = [AsyncExitStack() for _ in openings]
        try:
            async with AsyncExitStack() as every:
                for closing, opening in zip(closings, openings, strict=True):
                    closing.push_async_exit(opening)
                    every.push_async_exit(closing)
                # A check-in's draft paid toward its first arm, which adopts it.
                _, _, opened = _opened(self.source)
                minting = mint(
                    self.plans,
                    openings=openings,
                    adopting=None if opened is None else opened.draft.draft_id,
                )
                minted = [cycle async for cycle in minting]
                every.pop_all()
        finally:
            if isinstance(self.source, CheckinArms):
                self.source.claim.release()
        return [
            HeldLaunch(opening, cycle.hop, closing, RunMode(), cycle)
            for opening, cycle, closing in zip(openings, minted, closings, strict=True)
        ]


async def admit_and_hold(request: LaunchRequest, opening: Opening) -> LaunchRequest:
    """The request's money admission, in the process its run holds in, past the launch probe:
    its ask's share and its stand under one gate, what it was granted held on *opening*, answered
    with what it opens (`LaunchRequest.stand`)."""
    stores = opening.stores
    await refuse_unreachable(
        stores, request.dataset_name, request.connector(stores), request.endpoint(stores)
    )
    ask = request.ask(stores)

    def admitted() -> LaunchRequest:
        with admitted_ask(ask, opening):
            return request.stand(opening)

    # Offloaded: the wallet read scans every cycle ledger and must not block the event loop.
    return await asyncio.to_thread(admitted)


async def hold(
    request: LaunchRequest, opening: Opening, mode: RunMode, *, here: bool
) -> HeldLaunch:
    """THE way into a held run: past the queue and the money admission, then the request's cycle
    opened, its session and the opening's exit riding the held run's ``closing``. One with no hop
    yet mints it, so a refusal before then leaves nothing written and one after stamps the minted
    cycle; an existing one is never stamped, and is opened only *here*, never twice: a detached
    run opens it in its own process. A check-in's claim ends with this hold however it ends."""
    try:
        async with AsyncExitStack() as closing:
            closing.push_async_exit(opening)
            standing = await admit_and_hold(request, opening)
            if standing.at is not None and not here:
                return HeldLaunch(opening, standing.at.hop, closing.pop_all(), mode, None)
            opened = await closing.enter_async_context(standing.open(opening))
            # The opened cycle is what it reads back as, which a detached run rebuilds: a mint
            # lays the one span it writes, a resume reads its line.
            return HeldLaunch(opening, opened.hop, closing.pop_all(), mode, opened)
    finally:
        if isinstance(request, CheckinStart):
            request.claim.release()


@dataclass(frozen=True, slots=True)
class Admitted:
    """A launch's admission, of one run or a head-to-head's N arms (*asked*): each opening holding
    its slot, or, for one run alone, its place in the queue; nothing of any cycle is written yet."""

    openings: list[Opening]
    asked: LaunchRequest | Arms
    mode: RunMode
    inline: Inline | None

    @property
    def launches(self) -> list[LaunchedJob]:
        return [LaunchedJob.of(opening.job) for opening in self.openings]

    def _source(self) -> AbstractAsyncContextManager[object]:
        """What opened the session every arm shares, closed once the act ends."""
        if isinstance(self.asked, Arms):
            return self.asked.source.closing
        return contextlib.nullcontext()

    async def withdraw(self, exc: BaseException) -> None:
        """Each slot or place given back, where the act that admitted it raised before any run
        held it."""
        async with self._source():
            for opening in self.openings:
                if opening.job.queued:
                    await asyncio.to_thread(opening.job_registry.cancel_queued, opening.job_id)
                else:
                    await opening.abandon(exc)

    async def _holding(self, *, here: bool) -> list[HeldLaunch]:
        match self.asked:
            case Arms() as arms:
                return await arms.minted(self.openings)
            case request:
                (opening,) = self.openings
                return [await hold(request, opening, self.mode, here=here)]

    async def held(self) -> list[HeldLaunch]:
        """Each run held here: past the queue, the money admission and its cycle's session."""
        return await self._holding(here=True)

    async def handed(self) -> list[HeldLaunch]:
        """Held for where each run goes: inline, its session opened here; else in its own process."""
        return await self._holding(here=self.inline is not None)

    async def run_here[T](self, act: Callable[[HeldLaunch], Awaitable[T]]) -> list[T]:
        """*act* on each run held here, in order, inside what opened them (a host's arms)."""
        async with self._source():
            return await run_each(await self.held(), act)

    async def launched(
        self, holding: Coroutine[Any, Any, list[HeldLaunch]] | None = None
    ) -> Launched:
        """*holding* — `handed`, or a held step that acts once the runs are held (a fork's cut on
        its parent, a press) — awaited where the runs go: inline or detached. A queued one answers
        its place: its own process holds it once a slot frees (`JobRegistry.promote`)."""
        if any(opening.job.queued for opening in self.openings):
            if holding is not None:
                holding.close()
            if isinstance(self.asked, CheckinStart):
                self.asked.claim.release()
            return Launched(self.launches)
        async with self._source():
            held = await (self.handed() if holding is None else holding)
            exits = [] if self.inline is not None else await run_each(held, HeldLaunch.detach)
        launches = [LaunchedJob.of(launch.opening.job, launch.hop) for launch in held]
        return Launched(launches, held if self.inline is not None else [], exits)


def admit(
    request: LaunchRequest,
    mode: RunMode,
    *,
    stores: Stores,
    job_registry: JobRegistry,
    inline: Inline | None,
    asked: Asked | None = None,
) -> Admitted:
    """Call AFTER everything a person types: a slot held across an interactive check-in is lost.
    Every slotted launch first reclaims what a dead producer left, so the machine it counts is
    live; its sweep and its admission wait on the gate, so every async door offloads it once. A
    queued one files its ask and waits on disk; its process asks its campaign again."""
    hop = None if request.at is None else request.at.hop
    match holder := request.holder:
        case CampaignLaunch() if inline is not None and inline.claimed is not None:
            opening = Opening.of(stores, job_registry, inline.claimed)
            with ExitStack() as refused:
                refused.push(opening)
                # The slot door's claim held off an archive or a delete, never a moved definition.
                if (campaign := request.campaign) is not None:
                    refuse_campaign(stores, campaign)
                refused.pop_all()
        case CampaignLaunch():
            sweep(stores.projects_root)
            (job,) = request_jobs(stores=stores, job_registry=job_registry, holder=holder, hop=hop)
            if job.queued:
                if inline is not None and inline.no_wait:
                    refuse_as_busy(job_registry, job)
                assert asked is not None, "a slotted launch acts for a command"
                launch = launched_as(stores, job_registry.jobs_dir, job.job_id)
                ask = QueuedLaunch(**dict(launch), command_id=asked.command_id, door=asked.door)
                job_registry.file_ask(ask)
            opening = Opening.of(stores, job_registry, job)
            if job.queued:
                # Its own process, started when a slot frees, holds it and releases it.
                opening.hand_off()
        case EmbeddedRun():
            if (campaign := request.campaign) is not None:
                refuse_campaign(stores, campaign)
            opening = slotless_opening(stores, job_registry, holder, hop)
        case InnerRun():
            opening = slotless_opening(stores, job_registry, holder, hop)
        case _:
            assert_never(holder)
    return Admitted([opening], request, mode, inline)


async def admit_head_to_head(
    source: ArmSource,
    request: HeadToHeadRequest,
    *,
    job_registry: JobRegistry,
    holder: CampaignLaunch | EmbeddedRun,
) -> Admitted:
    """Every arm planned and admitted before any is minted. Each arm's budget is its own
    declaration's, so an arm binds on what it declared alone. A refusal closes *source*, whose
    session nothing else would close."""
    session, layers, opened = _opened(source)
    async with AsyncExitStack() as refused:
        refused.push_async_exit(source.closing)
        plans = await arm_plans(
            session,
            layers,
            request,
            session.bank.samples,
            origin_override=None if opened is None else opened.origin_override,
        )
        # The arms share the session's dataset, so its connector.
        connector = session.backend_client.connector
        configs = [effective_config(plan.spec) for plan in plans]
        asks = [
            (config.optimization.budget, sends_on(session.store, config, connector))
            for config in configs
        ]
        # Off the loop, once: the sweep and the admission wait on the gate and scan every ledger.
        admitted = await asyncio.to_thread(_admit, asks, session.store, job_registry, holder)
        refused.pop_all()
    return Admitted(admitted, Arms(source, request, plans), RunMode(), None)


def _admit(
    asks: list[tuple[Budget, tuple[Send, ...]]],
    stores: Stores,
    job_registry: JobRegistry,
    holder: CampaignLaunch | EmbeddedRun,
) -> list[Opening]:
    sweep(stores.projects_root)
    return admit_arms(asks, stores=stores, job_registry=job_registry, holder=holder)
