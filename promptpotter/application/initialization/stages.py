"""A launch through its stages: requested (`LaunchRequest`), admitted (its ``openings``), held (`hold`: its cycle
on disk, its job landed on it) and answered as one `Launched`, each job left to this process, detached to its own, or
queued. Whoever runs a job opens its cycle off its lines (`job_cycle`) and runs it by its id (`entry.py::run_job`)."""

import asyncio
from collections.abc import AsyncIterator, Coroutine
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager
from dataclasses import dataclass, field, replace
from typing import Any

from promptpotter.application.bench.fork import cut_operator_fork, fork_config
from promptpotter.application.datasets.authored import ConfigLayers, RunnableDefinition, effective_config
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.startability import campaign_dataset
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
from promptpotter.application.jobs.launcher.admission import (
    Asked,
    admit_job,
    campaign_sends,
    draft_sends,
    land_admitted,
    refuse_as_busy,
    refuse_campaign,
    request_jobs,
    sends_on,
)
from promptpotter.application.jobs.launcher.held import spawn_job
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import (
    ServedPipeline,
    cycle_config,
    draft_source,
    laid_config,
    source_config,
)
from promptpotter.application.preflight import refuse_unreachable
from promptpotter.application.session import Session
from promptpotter.connectors import CONNECTORS
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign import Campaign, CampaignCycle, Optimize
from promptpotter.domain.command_effects import LaunchedJob
from promptpotter.domain.command_payloads import ForkCyclePayload, HeadToHeadRequest
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import CampaignLaunch, Job, LaunchCommand
from promptpotter.domain.money_admit import LaunchAsk, Send
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.draft_store import DraftClaim
from promptpotter.infrastructure.store.stores import Stores


@dataclass(frozen=True, slots=True)
class ForkAsk:
    """Admitted on its parent's campaign before any cut, so a refused fork writes nothing."""

    parent: CampaignCycle
    payload: ForkCyclePayload
    start: CycleStart  # the one its mint holds (`commands/launching.py::fork_start`)


@dataclass(frozen=True, slots=True)
class MintAsk:
    """A cycle its open mints, or a head-to-head's *arms*; a check-in's Start under its *claim*, on
    *checkin*, its one backend read; an L4 inner seat landing back on the *campaign_id* it ran."""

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
    """Held in this process: a person's terminal, a host's run, or a queued launch's own process."""

    no_wait: bool = False
    hosted: Hosted | None = None
    claimed: Job | None = None


@dataclass(frozen=True, slots=True)
class LaunchRequest:
    """What every launch states, its admission's half as data (`ask`). *plans* are set where it
    planned before admission (an L4 inner seat, a head-to-head's arms); admitted, it carries its
    *openings*, and nothing of any cycle is written yet."""

    # Resolved and read once, where the request is built (`commands/launching.py`); a check-in's
    # definition is its draft's, read at its open.
    dataset: RunnableDefinition | None
    budget: Budget
    cycle: CampaignCycle | ForkAsk | MintAsk
    step_rounds: int | None = None
    # The command it acts for, which its jobs name (`Job.command`); ``None`` for an embedded or an inner run.
    command: LaunchCommand | None = None
    # Where a person or a host holds it in this process; a head-to-head's arms never are (`_here`).
    inline: Inline | None = None
    spawner: Spawner | None = None
    plans: tuple[CyclePlan, ...] = ()
    # What opened the session its planned arms share, which its admission's act closes.
    closing: AsyncExitStack = field(default_factory=AsyncExitStack)
    openings: Asked = field(default_factory=Asked)

    @property
    def hosted(self) -> Hosted | None:
        return None if self.inline is None else self.inline.hosted

    @property
    def arms(self) -> HeadToHeadRequest | None:
        return self.cycle.arms if isinstance(self.cycle, MintAsk) else None

    @property
    def _here(self) -> bool:
        return self.inline is not None and (self.arms is None or self.hosted is not None)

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
        """A fork inherits no standing budget of its parent's cycle."""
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
    def holder(self) -> CampaignLaunch:
        """On the machine's slot unless an enclosing run or a host schedules it."""
        name = self.dataset_name
        if self.spawner is not None:
            return CampaignLaunch(name, slot="spawner")
        match self.cycle:
            case ForkAsk(parent=parent):
                return CampaignLaunch(name, slot="machine", campaign_id=parent.campaign.campaign_id)
            case MintAsk(claim=DraftClaim() as claim):
                return CampaignLaunch(name, slot="machine", draft_id=claim.draft_id)
        return CampaignLaunch(name, slot="machine" if self.hosted is None else "host")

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
        """A spawner's run sends nothing of its own: each send is admitted by its book AND the ROOT's."""
        if self.spawner is not None:
            return self.plans[0].cycle.config.optimization.budget, ()
        match self.cycle:
            case CampaignCycle() as at:
                budget = cycle_config(stores, at).config.optimization.budget
                return budget, campaign_sends(stores, at)
            case ForkAsk(parent=parent, start=start):
                config = fork_config(stores, parent, start).config
            case MintAsk(claim=DraftClaim() as claim):
                draft = owned_draft(stores, claim.draft_id)
                budget = source_config(stores, draft_source(stores, draft)).optimization.budget
                return budget, draft_sends(stores, draft)
            case MintAsk(layers=ConfigLayers() as layers):
                # Bound to no node: what the mint admits and sends reads no pipeline.
                config = laid_config(stores, layers, connector=self.connector, schema=None)[0]
            case _:
                raise AssertionError(f"a mint states its layers or its draft: {self.cycle}")
        return config.optimization.budget, sends_on(stores, config, self.connector)

    def ask(self, stores: Stores) -> LaunchAsk:
        declared, sends = self.declares(stores)
        armed = self.armed_budget(stores)
        return LaunchAsk(self.at, self.campaign, declared, sends, armed, self.budget, self.step_rounds, self.spawner)

    def stand(self, opening: Opening) -> LaunchRequest:
        """Under its admission's gate: a fork minted, its admission filed on it before any sibling reads it."""
        if not isinstance(fork := self.cycle, ForkAsk):
            return self
        # Its exit withdraws the fork until it is taken.
        minted = opening.fork = cut_operator_fork(opening.stores, fork.payload, fork.start)
        child = fork.parent._replace(cycle_id=minted.cycle_id)
        land_admitted(opening, child)
        return replace(self, cycle=child)

    def release(self) -> None:
        """A check-in's claim ends with its launch, however it ends."""
        if isinstance(self.cycle, MintAsk) and self.cycle.claim is not None:
            self.cycle.claim.release()

    async def _plans(self, stores: Stores, stack: AsyncExitStack) -> list[CyclePlan]:
        """Every refusal each plan owes is asked before its draft lands."""
        cycle = self.cycle
        assert isinstance(cycle, MintAsk), "a mint plans; a campaign's cycle resumes"
        hosted = None if cycle.arms is not None else self.hosted
        source = open_source(stores, self.dataset, cycle.layers, claim=cycle.claim, served=cycle.checkin, hosted=hosted)
        opened = await stack.enter_async_context(source)
        session, override = opened.session, opened.origin_override
        if cycle.arms is not None:
            plans = await arm_plans(session, opened.layers, cycle.arms, session.bank.samples, origin_override=override)
        else:
            laid, config = laid_session(session, opened.layers)
            plans = [resolve_cycle_plan(laid, config, Optimize(), laid.bank.samples, origin_override=override)]
        await asyncio.to_thread(opened.land)
        return plans

    async def planned(self, stores: Stores) -> LaunchRequest:
        """A head-to-head's arms planned before any is admitted; any other plans past its slot."""
        if self.arms is None:
            return self
        await refuse_unreachable(stores, self.dataset, self.connector, self.endpoint)
        async with AsyncExitStack() as refused:
            closing = AsyncExitStack()
            refused.push_async_exit(closing)
            plans = await self._plans(stores, closing)
            refused.pop_all()
        return replace(self, plans=tuple(plans), closing=closing)

    async def minted(self) -> list[CycleHop]:
        """Its cycles minted, one per opening, past its plans' refusals, and what the mint opened closed: nothing
        before the slot is HELD touches a lone check-in's draft."""
        openings, cycle = self.openings, self.cycle
        assert isinstance(cycle, MintAsk), "a mint mints; a campaign's cycle is on disk"
        # A check-in's draft paid toward its first cycle, which adopts it.
        adopting = None if cycle.claim is None else cycle.claim.draft_id
        async with AsyncExitStack() as source:
            plans = list(self.plans) or await self._plans(openings[0].stores, source)
            minting = mint(
                plans, openings=openings, task_text=cycle.task_text, adopting=adopting, campaign_id=cycle.campaign_id
            )
            return [session.hop async for session in minting]

    @property
    def launches(self) -> list[LaunchedJob]:
        return [LaunchedJob.of(job) for job in self.openings.jobs]

    @property
    def answer(self) -> Launched:
        return Launched(self.launches, admitted=self)

    async def withdraw(self, exc: BaseException) -> None:
        """Each slot or place given back, where the act that admitted it raised before any run held it."""
        async with self.closing:
            for opening, job in zip(self.openings, self.openings.jobs, strict=True):
                if job.queued:
                    await asyncio.to_thread(opening.job_registry.cancel_queued, opening.job_id)
                else:
                    await opening.withdraw(exc)

    async def launched(self, holding: Coroutine[Any, Any, list[CycleHop]] | None = None) -> Launched:
        """*holding* (`hold`, or a step acting once the runs are held) awaited, then each job detached to its own
        process unless this one runs it; a queued one answers its place (`JobRegistry.promote`). A raise before a job
        is handed on is its opening's exit: no other process would ever hand its share back."""
        if any(job.queued for job in self.openings.jobs):
            if holding is not None:
                holding.close()
            self.release()
            return Launched(self.launches)
        async with self.closing, AsyncExitStack() as unrun:
            for opening in self.openings:
                unrun.push_async_exit(opening)
            hops = await (hold(self) if holding is None else holding)
            held = list(zip(self.openings, hops, strict=True))
            exits = [] if self._here else [await spawn_job(opening, hop) for opening, hop in held]
            unrun.pop_all()
        launches = [LaunchedJob.of(job, hop) for job, hop in zip(self.openings.jobs, hops, strict=True)]
        return Launched(launches, launches if self._here else [], exits)


@dataclass(frozen=True, slots=True)
class Launched:
    """Every launch kind's one answer: ``inline`` the jobs this process runs (`job_cycle`, `entry.py::run_job`),
    ``exits`` ending as each detached run's process does; a Start answers at its *admitted* stage
    (`launching.py::launched`)."""

    launches: list[LaunchedJob]
    inline: list[LaunchedJob] = field(default_factory=list)
    exits: list[asyncio.Task[None]] = field(default_factory=list)
    admitted: LaunchRequest | None = None

    async def withdraw(self, exc: BaseException) -> None:
        if self.admitted is not None:
            await self.admitted.withdraw(exc)


async def admit_and_hold(request: LaunchRequest, opening: Opening) -> LaunchRequest:
    """The money admission in the process its run holds in: its share and its stand under one gate."""
    stores = opening.stores
    await refuse_unreachable(stores, request.dataset, request.connector, request.endpoint)
    ask = request.ask(stores)

    def admitted() -> LaunchRequest:
        # Under the one gate its stand is a step of: a sibling admitted after it reads its claim.
        with opening.job_registry.admission_gate():
            admit_job(ask, opening)
            return request.stand(opening)

    # Offloaded: the wallet read scans every cycle ledger and must not block the event loop.
    return await asyncio.to_thread(admitted)


async def hold(request: LaunchRequest) -> list[CycleHop]:
    """THE way into held runs, under the exits its caller holds: past the queue and a lone run's money admission, each
    job on its cycle on disk, one the one mint wrote or the one it asked. Nothing of a cycle stays open: whoever runs
    the job opens it (`job_cycle`)."""
    try:
        standing = request
        if not (lone := request.openings[0]).job_registry.known(lone.job_id).admitted:
            standing = await admit_and_hold(request, lone)
        return [standing.at.hop] if standing.at is not None else await standing.minted()
    finally:
        request.release()


@asynccontextmanager
async def job_cycle(stores: Stores, job_id: str, *, program: object | None = None) -> AsyncIterator[Session]:
    """THE opener of a held job's cycle, off its lines, in whichever process runs it (`entry.py::run_job`): its
    campaign asked again here under its claim, its cycle bound on what its backend serves now and drift-checked as a
    resume's, on a host's *program*. Until it is open a raise is the job's refusal (its exit), never the cycle's stop:
    the cycle keeps the one it had."""
    opening = await asyncio.to_thread(Opening.of, stores, job_id)
    async with AsyncExitStack() as bound:
        async with AsyncExitStack() as refused:
            refused.push_async_exit(opening)
            if (hop := opening.job_registry.known(job_id).hop) is None:
                raise RuntimeError(f"job {job_id} holds no cycle to open")
            refuse_campaign(stores, (at := stores.campaigns.campaign_cycle(hop)).campaign)
            dataset = campaign_dataset(stores, at.campaign)
            session = await bound.enter_async_context(bind_cycle_session(stores, at, dataset, program=program))
            session = resumed_session(resolve_resume(session, at.campaign, session.bank.samples))
            refused.pop_all()
        yield session


def admit(request: LaunchRequest, *, stores: Stores, job_registry: JobRegistry) -> LaunchRequest:
    """Call AFTER everything a person types: a slot held across an interactive check-in is lost. It
    waits on the gate, so every async door offloads it; a head-to-head's arms are all or none."""
    hop = None if request.at is None else request.at.hop
    holder, inline = request.holder, request.inline
    if request.arms is not None:
        assert holder.slot != "spawner", "an inner seat asks no head-to-head"
        sweep(stores.root)
        configs = [(effective_config(p.spec), p.session.backend_client.connector) for p in request.plans]
        asks = [LaunchAsk(None, None, c.optimization.budget, sends_on(stores, c, on)) for c, on in configs]
        # Every arm's opening holding what its budget and sends were granted, or none.
        openings = request_jobs(
            stores=stores, job_registry=job_registry, holder=holder, count=len(asks), command=request.command, asks=asks
        )
        return replace(request, openings=openings)
    if inline is not None and inline.claimed is not None:
        claimed = Asked.of(stores, job_registry, (inline.claimed,))
        with ExitStack() as refused:
            refused.push(claimed)
            # The slot door's claim held off an archive or a delete, never a moved definition.
            if (campaign := request.campaign) is not None:
                refuse_campaign(stores, campaign)
            refused.pop_all()
        return replace(request, openings=claimed)
    if holder.slot == "machine":
        sweep(stores.root)
    # A queued job's own process, started when a slot frees, holds it and releases it; its ask is filed by the
    # command it acts for (`launching.py::_admitted`).
    asked = request_jobs(stores=stores, job_registry=job_registry, holder=holder, hop=hop, command=request.command)
    if (job := asked.jobs[0]).queued and inline is not None and inline.no_wait:
        refuse_as_busy(job_registry, job)
    return replace(request, openings=asked)
