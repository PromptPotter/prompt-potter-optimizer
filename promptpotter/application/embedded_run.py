"""The embedded launch entry: a host program drives one campaign in its own loop, holding a share
of its ceiling and no machine slot."""

import asyncio
from collections.abc import Awaitable, Callable, Sequence
from contextlib import AsyncExitStack

from promptpotter.application.account import registered_or_default_identity
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Dispatched
from promptpotter.application.commands.launching import job_act, mint_campaign, mint_head_to_head, start_run
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.maintenance import landing
from promptpotter.application.maintenance.archive_maintenance import reindex_measurement_archive
from promptpotter.application.read_params import CycleDashboardParams, ReadParams
from promptpotter.application.release_notice import entry_line
from promptpotter.application.runner.entry import JobAct, run_job
from promptpotter.application.session import Session
from promptpotter.application.views.readout import StatusFn
from promptpotter.config.logging import setup_logging
from promptpotter.domain.bank import Sample
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    HeadToHeadRequest,
    MintCampaignPayload,
    MintHeadToHeadPayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.draft_edit import CampaignLayer
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.domain.stop import CycleResult
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments, write_own_definition
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import NotFoundError, OperatorInputError

# This module IS the embedded surface: a capability it does not name is one a host cannot find.
# Every verb but the run is a command the host files through `host_dispatcher`, and every read a
# host may call it answers through `answer_read` (a cycle's dashboard: `CycleDashboardParams`).
__all__ = [
    "CommandCall",
    "CycleDashboardParams",
    "DefinitionDocuments",
    "Door",
    "answer_read",
    "enter",
    "host_dispatcher",
    "reindex_measurement_archive",
    "run_campaign",
    "run_head_to_head",
    "run_roots",
]


async def _opened() -> Root:
    """The host door's one open of its root."""
    setup_logging()
    return await asyncio.to_thread(landing.entry_root)


def _account(root: Root, stores: Stores | None) -> Stores:
    return build_stores(registered_or_default_identity(root), root=root) if stores is None else stores


async def enter(stores: Stores | None = None) -> Stores:
    """The embedded door, first wherever a host enters it: *stores* (the local account's where none),
    landed and swept off the loop, as no server ticks for a host. A sync host awaits `asyncio.run`."""
    root = await _opened()
    await asyncio.to_thread(landing.land_at_entry, root, every_treatment=False)
    stores = _account(root, stores)
    await asyncio.to_thread(sweep, stores.root)
    return stores


async def host_dispatcher(stores: Stores | None = None) -> CommandDispatcher:
    """What a host files every command through, past `enter`."""
    return CommandDispatcher(await enter(stores))


async def answer_read(params: ReadParams, stores: Stores | None = None) -> object:
    """*params*' read answered as every door answers it (the body its route serves), past `read_entry`,
    which refuses where `enter` lands; a read no host calls is refused before it, as the host registry
    refuses an absent tool."""
    if not params.host:
        raise NotFoundError(f"no read {params.read.value!r} at a host's door")
    root = await _opened()
    served = _account(root, stores)
    # The refusal is for the root the read serves: a host's *stores* may stand on another than the environment's.
    await asyncio.to_thread(landing.read_entry, served.root)
    return await params.answered(Caller(served))


async def _tell_release(readout_sink: StatusFn | None) -> None:
    """A security notice or a newer release, first on the run's readout, where the host watches it."""
    if readout_sink is not None and (line := await asyncio.to_thread(entry_line)) is not None:
        readout_sink(line)


async def run_campaign(
    target: str | CycleHop | DefinitionDocuments,
    campaign_config: CampaignLayer | None = None,
    *,
    stores: Stores | None = None,
    program: object | None = None,
    rows: Sequence[Sample] | None = None,
    readout_sink: StatusFn | None = None,
    budget: Budget,
    step_rounds: int | None = None,
    mode: RunMode,
) -> tuple[Session, CycleResult]:
    """*target* is a dataset (a host's, written past the one `enter`, since a landing refuses a
    definition written before it that does not load), whose campaign the run mints under *campaign_config* (the dataset's own where none),
    or a cycle, which it resumes under its campaign's declaration and *mode*. Filed as `mint-campaign` or `start-run` at
    the host's door, its job run here on the host's slot (`CommandCall.here`). Answers the session bound to the cycle the run ended on, whose backend client
    it closes on every exit. Under ``origin_gate: strict`` an unhealthy origin halts it, and a resume proceeds; under an
    ``arm_gate`` it blocks until ``submit-arms`` answers."""
    stores = await enter(stores)
    await _tell_release(readout_sink)
    if isinstance(target, DefinitionDocuments):
        write_own_definition(stores, target)
        target = target.slug
    payload: StartRunPayload | MintCampaignPayload
    if isinstance(target, CycleHop):
        if campaign_config is not None or rows is not None:
            raise OperatorInputError(
                f"{target.cycle_id} resumes under its campaign's declaration and bank: pass "
                "no config and no rows to resume it",
                code="resume_declared",
            )
        payload = StartRunPayload(address=target.address, budget=budget, step_rounds=step_rounds, mode=mode)
    else:  # a mint has no record for *mode* to rewind or diverge from
        payload = MintCampaignPayload(
            dataset_name=target, budget=budget, step_rounds=step_rounds, campaign_config=campaign_config
        )
    handler = start_run if isinstance(payload, StartRunPayload) else mint_campaign
    call = CommandCall(payload, door=Door.HOST, here=True, slot="host")
    (launch,) = (await CommandDispatcher(stores).answer(handler, call)).result.launches
    return await run_job(launch.job_id, stores, job_act(program, rows), readout_sink=readout_sink)


async def run_head_to_head(
    dataset_name: str,
    campaign_config: CampaignLayer,
    request: HeadToHeadRequest,
    *,
    stores: Stores | None = None,
    readout_sink: StatusFn | None = None,
) -> list[tuple[str, Session, CycleResult]]:
    """Arms of one head-to-head on *dataset_name*, each answered by its key: filed as `head-to-head` at the host's door,
    every arm planned and admitted before any is minted, then run one after another in the host's loop, on the one
    backend client it closes on every exit. Each arm is a mint, so no mode rewinds or diverges it.

    Raises what ``head-to-head`` refuses the browser's and the terminal's act on.
    """
    payload = MintHeadToHeadPayload(dataset_name=dataset_name, head_to_head=request, campaign_config=campaign_config)
    ran = await _run_each(mint_head_to_head, payload, job_act(), stores, readout_sink)
    return [(arm.arm_key, *run) for arm, run in zip(request.arms, ran, strict=True)]


async def run_roots(
    start: MintCampaignPayload,
    *,
    stores: Stores | None = None,
    program: object | None = None,
    rows: Sequence[Sample] | None = None,
    readout_sink: StatusFn | None = None,
) -> list[tuple[str, Session, CycleResult]]:
    """The named roots of one *start*, each answered by its label: filed as `mint-campaign` at the host's door, two or
    more planned and admitted together before any is minted, then run one after another in the host's loop."""
    if not start.roots:
        raise OperatorInputError("`run_roots` starts named roots; `run_campaign` starts a dataset's one")
    ran = await _run_each(mint_campaign, start, job_act(program, rows), stores, readout_sink)
    return [(root.label, *run) for root, run in zip(start.roots, ran, strict=True)]


async def _run_each[P: CommandPayload](
    handler: Callable[[Dispatched[P]], Awaitable[LaunchAnswer]],
    payload: P,
    act: JobAct,
    stores: Stores | None,
    readout_sink: StatusFn | None,
) -> list[tuple[Session, CycleResult]]:
    stores = await enter(stores)
    await _tell_release(readout_sink)
    call = CommandCall(payload, door=Door.HOST, here=True, slot="host")
    asked = (await CommandDispatcher(stores).answer(handler, call)).result.launches
    async with AsyncExitStack() as unrun:
        # A raise closes every job after it, whose share no other process would ever hand back; one
        # that ran has ended, and its exit here finds nothing to end.
        for job in asked:
            unrun.push_async_exit(await asyncio.to_thread(Opening.of, stores, job.job_id))
        return [await run_job(job.job_id, stores, act, readout_sink=readout_sink) for job in asked]
