"""The embedded launch entry: a host program drives one campaign in its own loop, holding a share
of its ceiling and no machine slot."""

import asyncio
from collections.abc import Sequence
from contextlib import AsyncExitStack

from promptpotter.application.account import registered_or_default_identity
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import job_act, mint_campaign, mint_head_to_head, start_run
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.maintenance import landing
from promptpotter.application.maintenance.archive_maintenance import reindex_measurement_archive
from promptpotter.application.read_params import CycleDashboardParams, ReadParams
from promptpotter.application.release_notice import entry_line
from promptpotter.application.runner.entry import run_job
from promptpotter.application.session import Session
from promptpotter.application.views.readout import StatusFn
from promptpotter.config.logging import setup_logging
from promptpotter.domain.bank import Sample
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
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
        payload = StartRunPayload(
            campaign_id=target.campaign_id, cycle_id=target.cycle_id, budget=budget, step_rounds=step_rounds, mode=mode
        )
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
    stores = await enter(stores)
    await _tell_release(readout_sink)

    payload = MintHeadToHeadPayload(dataset_name=dataset_name, head_to_head=request, campaign_config=campaign_config)
    call = CommandCall(payload, door=Door.HOST, here=True, slot="host")
    arms = (await CommandDispatcher(stores).answer(mint_head_to_head, call)).result.launches
    async with AsyncExitStack() as unrun:
        # A raise closes every arm after it, whose share no other process would ever hand back; an arm
        # that ran has ended, and its exit here finds nothing to end.
        for arm in arms:
            unrun.push_async_exit(await asyncio.to_thread(Opening.of, stores, arm.job_id))
        ran = [await run_job(arm.job_id, stores, job_act(), readout_sink=readout_sink) for arm in arms]
    return [(arm.arm_key, *run) for arm, run in zip(request.arms, ran, strict=True)]
