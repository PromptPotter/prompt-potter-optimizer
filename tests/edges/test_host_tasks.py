"""A host's task reads what its run returned, and a held task asks its host once
(`promptpotter/application/host_surface.py`)."""

import asyncio
import dataclasses
import json
import uuid
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, Literal, NamedTuple

import pytest
from factories import fact_root
from offline_world import Router
from world import World

from edges.factories import box_workspace, claimed, run_holding
from edges.security_world import _HostTenant, _producer_died, _promoted
from promptpotter.application import worker
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import _on_cycle
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import launch_cancels
from promptpotter.application.host_surface import (
    IDEMPOTENCY_KEY,
    AnswerHold,
    CallTool,
    HostHold,
    HostSession,
    HostTask,
    TaskResultOf,
    TaskStatusOf,
)
from promptpotter.application.initialization import mint as init_mint
from promptpotter.application.jobs import quota
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import HierarchySubtreeParams
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import CommandPayload, StartRunPayload
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.hierarchy import HierarchyCycle, entries_under
from promptpotter.domain.job import CampaignLaunch, Job, LaunchMove
from promptpotter.domain.phases import PauseCause, StopOutcome, StopReason
from promptpotter.domain.records.run_phase import ArmsGate, Ended, Paused, RunPhaseRecord
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.io import write_bytes
from promptpotter.infrastructure.store.layout import cycle_dir_for
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, NoApiKeyError, ServerFaultError
from promptpotter.shared.identity import acting_principal

pytestmark = pytest.mark.usefixtures("served_home")


class _Launches(NamedTuple):
    registry: JobRegistry
    launch: Callable[[], Job]
    read: Callable[..., str]


@pytest.fixture
def launches(host_tenant: _HostTenant) -> _Launches:
    """A one-place machine the host's account launches on, and the status a task reads of each."""
    caller = host_tenant.caller
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    principal = acting_principal(caller.stores.identity).id

    def launch() -> Job:
        (job,) = request_jobs(
            stores=caller.stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine")
        ).jobs
        return job

    def read(job: Job) -> str:
        read_back = registry.launched_by([job.job_id], principal_id=principal)
        assert read_back is not None, "a held job read as another's"
        return _on_cycle(caller.stores, registry, read_back[0]).status

    return _Launches(registry, launch, read)


def test_a_task_reads_what_its_run_returned(host_tenant: _HostTenant, launches: _Launches) -> None:
    # Its cycle's stop since its launch: a stepped pause done, a spent budget failed, an asked
    # pause cancelled; a gate's hold waiting on its caller.
    caller, (registry, launch, read) = host_tenant.caller, launches
    ended: dict[Paused | Ended, str] = {
        Paused(stop_reason=StopReason.PAUSED, cause=PauseCause.STEP): "completed",
        Ended(stop_reason=StopReason.SPEND_BUDGET): "failed",
        Paused(stop_reason=StopReason.PAUSED, cause=PauseCause.COMMAND): "cancelled",
        Ended(stop_reason=StopReason.TARGET_HIT): "completed",
        Ended(stop_reason=StopReason.CRASHED): "failed",
    }
    for i, (stop, status) in enumerate(ended.items()):
        job, hop = launch(), CycleHop(campaign_id="c1", cycle_id=f"k{i}")
        assert read(job) == "working"
        registry.move(job.job_id, LaunchMove.ADMIT)
        registry.move(job.job_id, LaunchMove.LAND, hop=hop)
        run_dir = cycle_dir_for(caller.stores.campaigns.workspace, hop)
        run_dir.mkdir(parents=True)
        ledger = CycleEventLog.open(CycleDir(run_dir))
        ledger.append(RunPhaseRecord(state=ArmsGate()))
        registry.move(job.job_id, LaunchMove.START)
        claimed(caller.stores, hop, job.job_id, Budget())
        assert read(job) == "input_required", "a run held at its gate read as working"
        ledger.append(RunPhaseRecord(state=stop))
        if i % 2:
            # Its producer died after its run said how it ended: the run's words stand.
            _producer_died(registry, job.job_id)
        else:
            registry.release(job.job_id)
        assert read(job) == status, f"a run that ended {stop} misread"


async def test_every_jobs_cancel_is_resolved_before_any_is_dispatched(
    tmp_path: Path, host_tenant: _HostTenant, launches: _Launches, world: World
) -> None:
    # One that no command cancels refuses all, a cycle refusing the pause among them.
    caller, (registry, launch, read) = host_tenant.caller, launches
    # The admission gate refuses the event loop: each registry act is offloaded.
    running, queued = await asyncio.to_thread(launch), await asyncio.to_thread(launch)
    assert queued.queued and not running.queued

    def cancels(*jobs: Job) -> Awaitable[list[CommandCall[CommandPayload]]]:
        return asyncio.to_thread(launch_cancels, list(jobs), caller.stores, Door.HOST)

    def landed(job: Job, hop: CycleHop) -> Job:
        registry.move(job.job_id, LaunchMove.ADMIT)
        registry.move(job.job_id, LaunchMove.LAND, hop=hop)
        return registry.get(job.job_id) or job

    async with World(caller.stores, world.net, world.scratch).walking() as run_hop:
        running = await asyncio.to_thread(landed, running, run_hop)
        acts = await cancels(queued, running)
        assert [(a.payload.kind, a.idempotency_key) for a in acts] == [
            (CommandKind.CANCEL_QUEUED, f"cancel:{queued.job_id}"),
            (CommandKind.PAUSE, f"cancel:{running.job_id}"),
        ]
        elsewhere = dataclasses.replace(running, workspace=str(tmp_path / "inner tree"))
        with pytest.raises(ConflictError, check=lambda e: e.code == "task_uncancellable"):
            await cancels(queued, elsewhere)
    # Its run ended: its cycle refuses the pause.
    with pytest.raises(ConflictError, check=lambda e: e.code == "task_uncancellable"):
        await cancels(queued, running)
    assert await asyncio.to_thread(registry.cancel_queued, queued.job_id) is not None
    assert await asyncio.to_thread(read, queued) == "cancelled", "a withdrawn launch reads as run"


# The quota reads the launch whose run died beside the launches after it.
def test_a_launch_whose_run_died_reads_failed_and_the_daily_quota_counts_only_what_spent(
    host_tenant: _HostTenant, launches: _Launches
) -> None:
    # Its run's process died without a release: no lock holds its producer, so it never will end.
    caller, (registry, launch, read) = host_tenant.caller, launches
    running = launch()
    _producer_died(registry, running.job_id)
    assert read(running) == "failed", "a launch whose run died reads as still working"
    # The daily quota counts a launch admitted or in flight, never one that spent nothing: one withdrawn from the
    # queue or interrupted before its start is cancelled, a raise before its admission refuses it, and a launch
    # whose producer is gone counts no more before the sweep releases it than after.
    slotted, waiting = launch(), launch()
    assert waiting.queued and not slotted.queued
    user_id = str(caller.stores.identity.user_id)
    assert quota.campaigns_today(caller.stores, registry, user_id) == 2
    for job, thrown, status in (
        (waiting, asyncio.CancelledError(), "cancelled"),
        (slotted, ServerFaultError("its probe failed"), "failed"),
    ):
        assert registry.stops(job.job_id, thrown) is None, "a launch that never ran read a run's stop"
        registry.release(job.job_id, thrown)
        assert read(job) == status, f"a launch whose {thrown} ended it read {read(job)}"
    assert registry.refusal(slotted.job_id) is not None, "a refused launch kept no refusal"
    spent = launch()
    registry.move(spent.job_id, LaunchMove.ADMIT)
    registry.release(spent.job_id)
    # Refused at its release after admission: no campaign minted, so it spent nothing.
    refused = launch()
    registry.move(refused.job_id, LaunchMove.ADMIT)
    registry.release(refused.job_id, ServerFaultError("its launch was refused"))
    assert quota.campaigns_today(caller.stores, registry, user_id) == 1, (
        "the daily quota counted a launch that spent nothing, or lost one that did"
    )


async def test_a_start_refused_on_an_existing_cycle_reads_on_that_cycle(world: World) -> None:
    # Its release files the refusal its run never declared, its one home: the cycle declares no
    # stop, serves it as its last claim's ending, and a later claim of the cycle clears it.
    hop = await world.minted()
    stores = world.stores
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 2)
    holder = CampaignLaunch(stores.campaigns.campaign(hop.campaign_id).dataset_name, slot="machine")

    def start() -> Job:
        (job,) = request_jobs(stores=stores, job_registry=registry, holder=holder, hop=hop).jobs
        return job

    def refused_then_claimed() -> None:
        opening = Opening.of(stores, start().job_id)
        refusal = NoApiKeyError(provider="openai", key="K")
        opening.__exit__(type(refusal), refusal, None)
        assert stores.campaigns.run_state(hop).stop is None, "a refusal stamped its cycle's stop"
        tree = HierarchySubtreeParams(address=hop.campaign_id).answer(Caller(stores))
        [cycle] = [e for e in entries_under(tree) if isinstance(e, HierarchyCycle)]
        ended = cycle.state.admission.refused_with
        assert ended is not None and ended.code == "no_api_key", "a refused Start read as unrun"
        start()
        assert stores.campaigns.run_state(hop).refused_with is None, "a later claim read refused"

    await asyncio.to_thread(refused_then_claimed)


def test_the_daily_quota_counts_each_campaign_minted_today_never_a_resume_of_an_older_one(
    host_tenant: _HostTenant, launches: _Launches, offline: Router, tmp_path: Path
) -> None:
    stores, registry = host_tenant.caller.stores, launches.registry
    user_id = str(stores.identity.user_id)
    with pytest.MonkeyPatch.context() as then:
        then.setattr(init_mint, "utcnow_iso", lambda: "2026-01-01T00:00:00Z")
        older = asyncio.run(World(stores, offline, tmp_path).minted())
    fresh = asyncio.run(World(stores, offline, tmp_path).minted())
    # A resume of the older campaign, then the fresh one's mint and its resume.
    for hop in (older, fresh, fresh):
        job = registry.create(
            user_id=user_id,
            principal_id=user_id,
            workspace=stores.campaigns.workspace,
            hop=hop,
            holder=CampaignLaunch("ds1", slot="machine"),
        )
        registry.move(job.job_id, LaunchMove.ADMIT)
    assert quota.campaigns_today(stores, registry, user_id) == 1, (
        "the daily quota counted a resume as a fresh campaign, or one campaign twice"
    )


async def test_an_ended_queued_launchs_retry_replays_it_and_its_task_reads_the_jobs_own_ending(
    tmp_path: Path, host_tenant: _HostTenant, offline: Router
) -> None:
    # A queued launch records the cycle its job already knows; its retry is never a relaunch.
    caller = host_tenant.caller
    step_hop = await World(caller.stores, offline, tmp_path).minted()
    queuing = JobRegistry(tmp_path / "queue" / "jobs", capacity=lambda _live: 0)
    stepping = HostSession(Caller(caller.stores, queuing))
    step = StartRunPayload(campaign_id=step_hop.campaign_id, cycle_id=step_hop.cycle_id, step_rounds=1)
    # Its cycle's stop, the terminal one last: a stepped pause, a withdrawal, a crash.
    endings = {
        "completed": (StopReason.PAUSED, PauseCause.STEP),
        "cancelled": None,
        "failed": (StopReason.CRASHED, None),
    }
    for status, ending in endings.items():
        key = uuid.uuid4().hex
        ran = await CommandDispatcher(caller.stores, job_registry=queuing).dispatch(
            CommandCall(step, key, door=Door.HOST)
        )
        assert isinstance(ran.result, LaunchAnswer)
        (launched,) = ran.result.launches
        assert launched.hop == step_hop, "a queued step recorded no cycle its job knew"
        if ending is None:
            assert await asyncio.to_thread(queuing.cancel_queued, launched.job_id)
        else:
            stop = RunPhaseRecord.stop(ending[0], cause=ending[1])
            await asyncio.to_thread(caller.stores.campaigns.declare_stop, step_hop, stop)
            await asyncio.to_thread(queuing.release, launched.job_id)
        retried = {**step.model_dump(mode="json"), "idempotency_key": key}
        task = (await stepping.answer(CallTool("start-run", retried))).task
        assert task is not None
        await stepping.answer(TaskResultOf(task.task_id))
        read_back = await stepping.answer(TaskStatusOf(task.task_id))
        assert read_back.status == status, f"a reaped {status} launch read {read_back.status}"
        assert not queuing.list_queued(), "a retried launch launched again"


# One journey: the step queues, its asker gone, the freed slot promotes it, and its process runs it.
async def test_a_step_queued_behind_a_running_cycle_runs_in_its_own_process_once_the_slot_frees(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, host_tenant: _HostTenant, offline: Router
) -> None:
    stores = host_tenant.caller.stores
    hop = await World(stores, offline, tmp_path).minted()
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    running = await asyncio.to_thread(
        machine.request_slot, user_id="ada-id", principal_id="ada-id",
        workspace=box_workspace(tmp_path), holder=CampaignLaunch("ds1", slot="machine"),
    )  # fmt: skip
    step = StartRunPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, step_rounds=1)
    asked = await CommandDispatcher(stores, job_registry=machine).dispatch(CommandCall(step, door=Door.TERMINAL))
    assert isinstance(asked.result, LaunchAnswer)
    (queued,) = machine.list_queued()
    asks = _promoted(monkeypatch)
    await asyncio.to_thread(machine.release, running.job_id)
    assert asks == [queued.job_id], "the freed slot promoted nothing"
    # The terminal's ask, which no grant and no block names: neither file is read for it.
    paths = IdentityPaths(fact_root().projects_root)
    for torn in (paths.grants, paths.blocklist):
        write_bytes(torn, b"")
    outcome = await worker.work(queued.job_id)
    assert outcome is not StopOutcome.FAILED, "the promoted step failed"
    # A mint closes no round: the origin's round 0 is the step's.
    assert stores.campaigns.standing_rounds(hop, moment=None).last_closed == 0, "the promoted step ran no round"
    assert not machine.list_running() and not machine.list_queued(), "its job outlived its run"


class _HeldTask(NamedTuple):
    session: HostSession
    task: HostTask
    producer: str
    job: Job
    queuing: JobRegistry


async def _held_at_arms_gate(tmp_path: Path, stores: Stores, offline: Router) -> _HeldTask:
    """A host's start-run task whose run holds at its arms gate, asking for its input."""
    hop = await World(stores, offline, tmp_path).minted()
    queuing = JobRegistry(tmp_path / "queue" / "jobs", capacity=lambda _live: 0)
    session = HostSession(Caller(stores, queuing))
    step = {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id, "step_rounds": 1}
    task = (await session.answer(CallTool("start-run", {**step, IDEMPOTENCY_KEY: "go"}))).task
    assert task is not None
    (job,) = queuing.list_queued()
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop)))
    await asyncio.to_thread(ledger.append, RunPhaseRecord(state=ArmsGate()))
    producer = await asyncio.to_thread(run_holding, stores, hop)
    return _HeldTask(session, task, producer, job, queuing)


def _arms_filed(stores: Stores) -> list[str]:
    book = stores.commands.book()
    return [r.command_id for _, r in book.lines() if r.kind == CommandKind.SUBMIT_ARMS]


_ARM = {"prompt_fields": {"solve": {"instruction": "Held."}}, "changes_description": "mine"}


# One journey: the hold's elicitation is answered, that answer filed, and the task's result
# then reads the run that went on past it.
async def test_a_task_held_at_its_arms_gate_asks_its_host_and_its_answer_acts_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, host_tenant: _HostTenant, offline: Router
) -> None:
    import mcp.types as mcp_types
    from mcp import Client
    from mcp.client.session import ClientRequestContext

    from promptpotter.presentation.mcp.server import host_server

    stores = host_tenant.caller.stores
    session, task, producer, job, queuing = await _held_at_arms_gate(tmp_path, stores, offline)
    arm = _ARM
    asked: list[mcp_types.ElicitRequestParams] = []
    answered = asyncio.Event()
    answer_hold = AnswerHold.answered_by

    async def spied(self: AnswerHold, session: HostSession) -> None:
        try:
            await answer_hold(self, session)
        finally:
            answered.set()

    monkeypatch.setattr(AnswerHold, "answered_by", spied)

    async def answer(
        context: ClientRequestContext, params: mcp_types.ElicitRequestParams
    ) -> mcp_types.ElicitResult | mcp_types.ErrorData:
        del context
        asked.append(params)
        return mcp_types.ElicitResult(action="accept", content={"arms": json.dumps([arm])})

    async def the_loop_takes_it() -> None:
        # The run's side of the hold: it takes the answer, goes on and ends.
        await answered.wait()
        # The same hold answered again, as a host retrying its answer sends it.
        again = await session.answer(TaskResultOf(task.task_id))
        assert isinstance(again, HostHold), "a hold already answered stopped reading as held"
        await session.answer(AnswerHold(again, {"arms": json.dumps([arm])}))
        await asyncio.to_thread(JobRegistry.attach(stores.jobs_dir).release, producer)
        stop = RunPhaseRecord.stop(StopReason.TARGET_HIT)
        assert job.hop is not None, "the held job names no cycle"
        await asyncio.to_thread(stores.campaigns.declare_stop, job.hop, stop)
        await asyncio.to_thread(queuing.release, job.job_id)

    async with Client(host_server(session), mode="legacy", elicitation_callback=answer) as host:
        result_of = mcp_types.GetTaskPayloadRequest(params=mcp_types.GetTaskPayloadRequestParams(task_id=task.task_id))
        result, _ = await asyncio.gather(
            host.session.send_request(result_of, mcp_types.CallToolResult), the_loop_takes_it()
        )
    assert len(asked) == 1 and asked[0].meta is not None, "a held task sent no input request"
    tied = dict(asked[0].meta).get("io.modelcontextprotocol/related-task")
    assert tied == {"taskId": task.task_id}, "the input request named no task"
    assert not result.is_error, result.content
    assert len(_arms_filed(stores)) == 1, "an answer retried filed a second submit-arms"


async def test_a_task_held_on_a_2026_wire_asks_on_its_status_and_takes_its_answer_by_update(
    tmp_path: Path, host_tenant: _HostTenant, offline: Router
) -> None:
    import mcp.types as mcp_types
    from mcp import Client

    from promptpotter.presentation.mcp.server import UpdateTaskParams, host_server

    class Update(mcp_types.Request[UpdateTaskParams, Literal["tasks/update"]]):
        method: Literal["tasks/update"] = "tasks/update"
        params: UpdateTaskParams

    class Status(mcp_types.GetTaskResult):
        input_requests: dict[str, dict[str, Any]]

    stores = host_tenant.caller.stores
    held = await _held_at_arms_gate(tmp_path, stores, offline)
    task_id = held.task.task_id
    status_of = mcp_types.GetTaskRequest(params=mcp_types.GetTaskRequestParams(task_id=task_id))
    async with Client(host_server(held.session)) as host:
        assert host.session.protocol_version in mcp_types.version.MODERN_PROTOCOL_VERSIONS
        status = await host.session.send_request(status_of, Status)
        (key,) = status.input_requests
        assert status.input_requests[key]["method"] == "elicitation/create", (
            "a held task on a 2026 wire asked for no input"
        )
        accepted = mcp_types.ElicitResult(action="accept", content={"arms": json.dumps([_ARM])})
        update = Update(params=UpdateTaskParams(task_id=task_id, input_responses={key: accepted}))
        for _ in range(2):  # a host retrying its answer sends it again
            await host.session.send_request(update, mcp_types.EmptyResult)
    assert len(_arms_filed(stores)) == 1, "a task's update filed no answer, or filed it twice"
