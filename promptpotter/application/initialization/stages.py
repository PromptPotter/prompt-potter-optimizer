"""A launch, one object through its stages: its request (`LaunchRequest`, one run or a
head-to-head's N arms), admitted (its ``openings``), and each opening held (`HeldLaunch`),
answered as one `Launched` however many it ran: held here, detached to its own process, or
queued."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable, Coroutine
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager
from dataclasses import dataclass, field, replace
from typing import Any, assert_never

from promptpotter.application.bench.fork import cut_operator_fork, fork_config, operator_start
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    RunnableDefinition,
    effective_config,
)
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.initialization.mint import (
    CyclePlan,
    Hosted,
    arm_plans,
    mint,
    open_source,
    resolve_cycle_plan,
    resolve_resume,
    resumed_session,
)
from promptpotter.application.initialization.wiring import bind_cycle_session, laid_session
from promptpotter.application.jobs.holds import LaunchAsk, campaign_sends, draft_sends, sends_on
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
from promptpotter.application.pipeline_resolve import (
    ServedPipeline,
    cycle_config,
    draft_config,
    laid_config,
)
from promptpotter.application.preflight import refuse_unreachable
from promptpotter.application.session import Session
from promptpotter.connectors import CONNECTORS
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign import Campaign, CampaignCycle, Optimize
from promptpotter.domain.command_effects import LaunchedJob
from promptpotter.domain.command_payloads import ForkCyclePayload, HeadToHeadRequest
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import CampaignLaunch, EmbeddedRun, InnerRun, Job
from promptpotter.domain.money_admit import Send
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.draft_store import DraftClaim
from promptpotter.infrastructure.store.stores import Stores


@dataclass(frozen=True, slots=True)
class ForkAsk:
    """An operator's fork of *parent*, admitted on its parent's campaign before any cut: its
    request's `stand` cuts the child, so a refused fork writes nothing."""

    parent: CampaignCycle
    payload: ForkCyclePayload
    start: CycleStart  # as `parse_cycle_start` froze it; `operator_start` lays it for the cut


@dataclass(frozen=True, slots=True)
class MintAsk:
    """A cycle its open mints, or a head-to-head's *arms*: on *layers*; a check-in's Start on its
    draft, under its *claim* (which refuses every edit until the mint closes) and on *checkin*, its
    one backend read; an L4 inner seat landing back on the *campaign_id* it ran."""

    layers: ConfigLayers | None = None
    task_text: str | None = None
    checkin: ServedPipeline | None = None
    claim: DraftClaim | None = None
    # A check-in's queue label alone (`DraftFile.dataset_name`); every decision reads the draft.
    label: str | None = None
    arms: HeadToHeadRequest | None = None
    campaign_id: str | None = None


@dataclass(frozen=True, slots=True)
class Inline:
    """A launch answered held in this process: a person's terminal, a host's run (*hosted*), which
    the launch kinds open slotless, or a queued launch's own process, its job *claimed* for it."""

    no_wait: bool = False
    hosted: Hosted | None = None
    claimed: Job | None = None


@dataclass(frozen=True, slots=True)
class LaunchRequest:
    """What every launch states, all `hold` reads, its admission's half as data (`ask`): the
    *cycle* it opens, a campaign's, a fork its `stand` cuts, or one its open mints. *plans* are
    set where it planned before admission (a *spawner*'s L4 inner seat, a head-to-head's arms off
    their source), and its open then plans nothing. Admitted (`admit`), it carries its
    *openings*: each holding its slot, or, for one run alone, its place in the queue; nothing of
    any cycle is written yet."""

    # Resolved and read once, where the request is built (`commands/launching.py`); a check-in's
    # definition is its draft's, read at its open.
    dataset: RunnableDefinition | None
    budget: Budget
    cycle: CampaignCycle | ForkAsk | MintAsk
    step_rounds: int | None = None
    # How its run walks a line that has rounds: a rewind or a divergence's answer.
    mode: RunMode = field(default_factory=RunMode)
    # Where a person or a host holds it in this process; a head-to-head's arms never are (`_here`).
    inline: Inline | None = None
    spawner: Spawner | None = None
    plans: tuple[CyclePlan, ...] = ()
    # What opened the session its planned arms share, which its admission's act closes.
    closing: AsyncExitStack = field(default_factory=AsyncExitStack)
    openings: tuple[Opening, ...] = ()

    @property
    def hosted(self) -> Hosted | None:
        return None if self.inline is None else self.inline.hosted

    @property
    def arms(self) -> HeadToHeadRequest | None:
        return self.cycle.arms if isinstance(self.cycle, MintAsk) else None

    @property
    def _here(self) -> bool:
        return self.inline is not None and self.arms is None

    @property
    def at(self) -> CampaignCycle | None:
        return self.cycle if isinstance(self.cycle, CampaignCycle) else None

    @property
    def campaign(self) -> Campaign | None:
        """What it spends on: its cycle's campaign, a fork's parent's, none where it mints one."""
        if isinstance(self.cycle, ForkAsk):
            return self.cycle.parent.campaign
        return None if self.at is None else self.at.campaign

    def armed_budget(self, stores: Stores) -> Budget:
        """The axes an operator named: its campaign's money and its cycle's own; a fork inherits
        no standing budget of its parent's cycle."""
        if isinstance(self.cycle, ForkAsk):
            return stores.campaigns.read_campaign_ceiling(self.cycle.parent.campaign)
        return Budget() if self.at is None else stores.campaigns.armed_budget(self.at)

    @property
    def dataset_name(self) -> str:
        if self.dataset is not None:
            return self.dataset.name
        assert isinstance(self.cycle, MintAsk) and self.cycle.label is not None, "a check-in's"
        return self.cycle.label

    @property
    def holder(self) -> CampaignLaunch | EmbeddedRun | InnerRun:
        """Slotted unless a host or an enclosing run schedules it."""
        name = self.dataset_name
        if self.spawner is not None:
            return InnerRun(name)
        match self.cycle:
            case ForkAsk(parent=parent):
                return CampaignLaunch(name, campaign_id=parent.campaign.campaign_id)
            case MintAsk(claim=DraftClaim() as claim):
                return CampaignLaunch(name, draft_id=claim.draft_id)
        return CampaignLaunch(name) if self.hosted is None else EmbeddedRun(name)

    @property
    def connector(self) -> Connector:
        """Its campaign's, as minted; else what its definition names or a check-in's backend read."""
        if self.campaign is not None:
            return CONNECTORS.get(self.campaign.connector)
        return self.dataset.owner if self.dataset is not None else self._served.connector

    @property
    def endpoint(self) -> str | None:
        return self.dataset.endpoint if self.dataset is not None else self._served.endpoint

    @property
    def _served(self) -> ServedPipeline:
        assert isinstance(self.cycle, MintAsk) and self.cycle.checkin is not None, "a check-in's"
        return self.cycle.checkin

    def declares(self, stores: Stores) -> tuple[Budget, tuple[Send, ...]]:
        """The budget its config declares and what that config sends, read once; a spawner's run
        sends nothing of its own: each send is admitted by its book AND the ROOT's."""
        if self.spawner is not None:
            return self.plans[0].cycle.config.optimization.budget, ()
        match self.cycle:
            case CampaignCycle() as at:
                budget = cycle_config(stores, at).config.optimization.budget
                return budget, campaign_sends(stores, at)
            case ForkAsk(parent=parent, payload=payload, start=start):
                config = fork_config(stores, parent, operator_start(stores, payload, start)).config
            case MintAsk(claim=DraftClaim() as claim):
                draft = owned_draft(stores, claim.draft_id)
                return draft_config(stores, draft).optimization.budget, draft_sends(stores, draft)
            case MintAsk(layers=ConfigLayers() as layers):
                # Bound to no node: what the mint admits and sends reads no pipeline.
                config = laid_config(stores, layers, connector=self.connector, schema=None)[0]
            case _:
                raise AssertionError(f"a mint states its layers or its draft: {self.cycle}")
        return config.optimization.budget, sends_on(stores, config, self.connector)

    def ask(self, stores: Stores) -> LaunchAsk:
        """What its admission reads, as data, in the process its run holds in."""
        declared, sends = self.declares(stores)
        armed, requested = self.armed_budget(stores), self.budget
        at, campaign, step_rounds = self.at, self.campaign, self.step_rounds
        return LaunchAsk(
            self.holder, at, campaign, declared, armed, requested, step_rounds, sends, self.spawner
        )

    def stand(self, opening: Opening) -> LaunchRequest:
        """What it opens once admitted, under its admission's gate: itself, but a fork cut, its
        share landed on the child, so no sibling admitted after it reads the campaign without that
        share, and a refusal before here cut nothing."""
        if not isinstance(fork := self.cycle, ForkAsk):
            return self
        # Its exit withdraws the cut until the fork takes it.
        cut = opening.cut = cut_operator_fork(opening.stores, fork.payload, fork.start)
        opening.land(cut.child)
        return replace(self, cycle=fork.parent._replace(cycle_id=cut.child.cycle_id))

    def release(self) -> None:
        """A check-in's claim ends with its launch, however it ends."""
        if isinstance(self.cycle, MintAsk) and self.cycle.claim is not None:
            self.cycle.claim.release()

    async def _plans(self, stores: Stores, stack: AsyncExitStack) -> list[CyclePlan]:
        """Its plans off its source opened on *stack*, every refusal each owes asked before its
        draft lands: a head-to-head's arms, else its one cycle's."""
        cycle = self.cycle
        assert isinstance(cycle, MintAsk), "a mint plans; a campaign's cycle resumes"
        hosted = None if cycle.arms is not None else self.hosted
        source = open_source(
            stores,
            self.dataset,
            cycle.layers,
            claim=cycle.claim,
            served=cycle.checkin,
            hosted=hosted,
        )
        opened = await stack.enter_async_context(source)
        session, override = opened.session, opened.origin_override
        if cycle.arms is not None:
            samples = session.bank.samples
            plans = await arm_plans(
                session, opened.layers, cycle.arms, samples, origin_override=override
            )
        else:
            laid, config = laid_session(session, opened.layers)
            plans = [
                resolve_cycle_plan(
                    laid, config, Optimize(), laid.bank.samples, origin_override=override
                )
            ]
        await asyncio.to_thread(opened.land)
        return plans

    async def planned(self, stores: Stores) -> LaunchRequest:
        """A head-to-head's arms planned before any is admitted, its source closing on a raise
        here, else with its admission's act; any other plans past its slot."""
        if self.arms is None:
            return self
        await refuse_unreachable(stores, self.dataset, self.connector, self.endpoint)
        async with AsyncExitStack() as refused:
            closing = AsyncExitStack()
            refused.push_async_exit(closing)
            plans = await self._plans(stores, closing)
            refused.pop_all()
        return replace(self, plans=tuple(plans), closing=closing)

    @asynccontextmanager
    async def open(self) -> AsyncIterator[list[Session]]:
        """Its cycles, one per opening, in the process its run runs in: a campaign's bound and
        drift-checked, a mint's past its plans' refusals, so a refused one writes nothing; a mint
        lands each job on its cycle once its ledger exists (`Opening.land`). Nothing before the
        slot is HELD touches a lone check-in's draft: it plans, lands, mints and closes here."""
        if self.spawner is not None:
            # On the span every fork of the run shares, which its book arms nested in.
            self.plans[0].session.span.spawner = self.spawner
        openings, cycle = self.openings, self.cycle
        stores = openings[0].stores
        assert not isinstance(cycle, ForkAsk), "a fork opens the child its `stand` cut"
        if isinstance(cycle, CampaignCycle):
            if self.plans:
                yield [resumed_session(self.plans[0])]
                return
            assert self.dataset is not None, "a campaign's launch names its definition"
            async with bind_cycle_session(stores, cycle, self.dataset) as bound:
                yield [resumed_session(resolve_resume(bound, cycle.campaign, bound.bank.samples))]
            return
        # A check-in's draft paid toward its first cycle, which adopts it.
        adopting = None if cycle.claim is None else cycle.claim.draft_id
        async with AsyncExitStack() as source:
            plans = list(self.plans) or await self._plans(stores, source)
            minting = mint(
                plans,
                openings=openings,
                task_text=cycle.task_text,
                adopting=adopting,
                campaign_id=cycle.campaign_id,
            )
            yield [c async for c in minting]

    @property
    def launches(self) -> list[LaunchedJob]:
        return [LaunchedJob.of(opening.job) for opening in self.openings]

    @property
    def answer(self) -> Launched:
        """Its launch answered admitted, handed on past its ack."""
        return Launched(self.launches, admitted=self)

    async def withdraw(self, exc: BaseException) -> None:
        """Each slot or place given back, where the act that admitted it raised before any run
        held it."""
        async with self.closing:
            for opening in self.openings:
                if opening.job.queued:
                    await asyncio.to_thread(opening.job_registry.cancel_queued, opening.job_id)
                else:
                    await opening.withdraw(exc)

    async def held(self) -> list[HeldLaunch]:
        """Each run held here: past the queue, the money admission and its cycle's session."""
        return await hold(self, here=True)

    async def handed(self) -> list[HeldLaunch]:
        """Held for where each run goes: inline, its session opened here; else in its own process."""
        return await hold(self, here=self._here)

    async def run_here[T](self, act: Callable[[HeldLaunch], Awaitable[T]]) -> list[T]:
        """*act* on each run held here, in order, inside what opened them (a host's arms)."""
        async with self.closing:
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
            self.release()
            return Launched(self.launches)
        async with self.closing:
            held = await (self.handed() if holding is None else holding)
            exits = [] if self._here else await run_each(held, HeldLaunch.detach)
        launches = [LaunchedJob.of(launch.opening.job, launch.hop) for launch in held]
        return Launched(launches, held if self._here else [], exits)


@dataclass(frozen=True, slots=True)
class HeldLaunch:
    """A launch past its admission, its cycle on disk: what is left is the run-invocation, an entry
    point's ONE act. *session* is its cycle opened here (`opened`), ``None`` where :meth:`detach`
    hands it to its own process, which opens it (`runner/entry.py::run_job`); each act closes its
    opening's exit (*closing*). It runs as its *request* asks (`LaunchRequest.mode`)."""

    request: LaunchRequest
    opening: Opening
    hop: CycleHop
    closing: AsyncExitStack
    session: Session | None

    def opened(self) -> Session:
        if self.session is None:
            raise RuntimeError(f"{self.hop} is opened in its own process, never here")
        return self.session

    def job_spec(self) -> JobSpec:
        opening = self.opening
        stores = opening.stores
        launched = launched_as(stores, opening.job_registry.jobs_dir, opening.job_id)
        mode, budget = self.request.mode, opening.granted
        return JobSpec(
            **dict(launched), identity=stores.identity, hop=self.hop, mode=mode, budget=budget
        )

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
    """Every launch kind's one answer, one run's or a head-to-head's N arms, each job as its ack
    records it in its request's order: ``held`` the runs held here (`Inline`), ``exits`` ending as
    each detached run's process does. A queued run, or a retry under its key, holds and watches
    none. A Start, and a host's head-to-head, answer at their *admitted* stage, handed on past
    the ack (`launching.py::launched`, `LaunchRequest.run_here`)."""

    launches: list[LaunchedJob]
    held: list[HeldLaunch] = field(default_factory=list)
    exits: list[asyncio.Task[None]] = field(default_factory=list)
    admitted: LaunchRequest | None = None

    async def withdraw(self, exc: BaseException) -> None:
        """What its admission holds given back, where the act raised past its answer."""
        if self.admitted is not None:
            await self.admitted.withdraw(exc)


async def admit_and_hold(request: LaunchRequest, opening: Opening) -> LaunchRequest:
    """The request's money admission, in the process its run holds in, past the launch probe:
    its ask's share and its stand under one gate, what it was granted held on *opening*, answered
    with what it opens (`LaunchRequest.stand`)."""
    stores = opening.stores
    await refuse_unreachable(stores, request.dataset, request.connector, request.endpoint)
    ask = request.ask(stores)

    def admitted() -> LaunchRequest:
        with admitted_ask(ask, opening):
            return request.stand(opening)

    # Offloaded: the wallet read scans every cycle ledger and must not block the event loop.
    return await asyncio.to_thread(admitted)


async def hold(request: LaunchRequest, *, here: bool) -> list[HeldLaunch]:
    """THE way into held runs: past the queue and a lone run's money admission (arms were granted
    theirs at `admit`), then the request's cycles opened through the one mint, each opening's exit
    riding its held run's ``closing``. One with no hop yet mints it, so a refusal before then
    leaves nothing written and one after stamps every cycle minted; an existing one is never
    stamped, and is opened only *here*, never twice: a detached run opens it in its own process.
    A check-in's claim ends with this hold however it ends."""
    openings = request.openings
    closings = [AsyncExitStack() for _ in openings]
    try:
        async with AsyncExitStack() as every:
            for closing, opening in zip(closings, openings, strict=True):
                closing.push_async_exit(opening)
                every.push_async_exit(closing)
            standing = request
            if (lone := openings[0]).held is None:
                standing = await admit_and_hold(request, lone)
                if standing.at is not None and not here:
                    every.pop_all()
                    return [HeldLaunch(standing, lone, standing.at.hop, closings[0], None)]
            # The opened cycle is what it reads back as, which a detached run rebuilds: a mint
            # lays the one span it writes, a resume reads its line.
            opened = await closings[0].enter_async_context(standing.open())
            every.pop_all()
    finally:
        request.release()
    return [
        HeldLaunch(standing, opening, session.hop, closing, session)
        for opening, session, closing in zip(openings, opened, closings, strict=True)
    ]


def admit(request: LaunchRequest, *, stores: Stores, job_registry: JobRegistry) -> LaunchRequest:
    """Call AFTER everything a person types: a slot held across an interactive check-in is lost.
    Every slotted launch first reclaims what a dead producer left, so the machine it counts is
    live; its sweep and its admission wait on the gate, so every async door offloads it once. A
    queued one waits on disk; its process asks its campaign again. A
    head-to-head's arms, planned (`LaunchRequest.planned`), take slots and money under one gate,
    all or none, never queued: each binds on what it declared alone, and none is held inline."""
    hop = None if request.at is None else request.at.hop
    holder, inline = request.holder, request.inline
    if request.arms is not None:
        assert not isinstance(holder, InnerRun), "an inner seat asks no head-to-head"
        sweep(stores.projects_root)
        configs = [
            (effective_config(p.spec), p.session.backend_client.connector) for p in request.plans
        ]
        asks = [(c.optimization.budget, sends_on(stores, c, on)) for c, on in configs]
        openings = admit_arms(asks, stores=stores, job_registry=job_registry, holder=holder)
        return replace(request, openings=tuple(openings))
    match holder:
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
            if job.queued and inline is not None and inline.no_wait:
                refuse_as_busy(job_registry, job)
            opening = Opening.of(stores, job_registry, job)
            if job.queued:
                # Its own process, started when a slot frees, holds it and releases it; its ask is
                # filed by the command it acts for (`launching.py::_admitted`).
                opening.hand_off()
        case EmbeddedRun():
            if (campaign := request.campaign) is not None:
                refuse_campaign(stores, campaign)
            opening = slotless_opening(stores, job_registry, holder, hop)
        case InnerRun():
            opening = slotless_opening(stores, job_registry, holder, hop)
        case _:
            assert_never(holder)
    return replace(request, openings=(opening,))
