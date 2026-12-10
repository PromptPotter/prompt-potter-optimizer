"""A job's own process (`application/worker.py`): its job id alone runs its launch."""

import asyncio
import subprocess
import sys

import pytest
from world import World

from promptpotter.application import worker
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.initialization.stages import Launched
from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import StartRunPayload
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.phases import StopOutcome


def _started(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each job id a process is started on, that process taking its job at once: the worker runs here (`work`)."""
    started: list[str] = []

    def start(job_id: str, **_log: object) -> subprocess.Popen[bytes]:
        started.append(job_id)
        said = f"import sys; sys.stdout.buffer.write({spawning._ADOPTED!r})"
        return subprocess.Popen([sys.executable, "-c", said], stdout=subprocess.PIPE)

    monkeypatch.setattr(spawning, "start", start)
    monkeypatch.setattr(worker, "tell_spawner", lambda: None)
    return started


async def test_a_job_id_alone_runs_its_launch_held_past_admission_or_promoted_off_the_queue(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The last pass's campaign is archived past its handoff: its job ends refused, released, never crashed.
    hop = (await world.campaign(rounds=0)).hop
    started, stores = _started(monkeypatch), world.stores
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    step = StartRunPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, step_rounds=1)
    for queued, archived in ((False, False), (True, False), (False, True)):
        taken = None if not queued else await asyncio.to_thread(
            machine.request_slot, user_id="ada-id", principal_id="ada-id",
            workspace=stores.campaigns.workspace, holder=CampaignLaunch("ds1", slot="machine"),
        )  # fmt: skip
        launch = await CommandDispatcher(stores, job_registry=machine).dispatch(CommandCall(step, door=Door.HOST))
        assert isinstance(launch.result, Launched)
        (asked,) = launch.result.launches
        if taken is not None:
            assert asked.job_id not in started, "guard: the launch did not queue"
            await asyncio.to_thread(machine.release, taken.job_id)
        assert started[-1] == asked.job_id, f"queued={queued}: its process was started on another job"
        if archived:
            await asyncio.to_thread(stores.campaigns.archive_campaign, hop.campaign_id)
        ran = await worker.work(started[-1])
        job = machine.get(asked.job_id)
        assert job is not None and job.released, f"queued={queued}, archived={archived}: its job was never released"
        if archived:
            assert ran is StopOutcome.FAILED and machine.refusal(asked.job_id) is not None, "ran past its refusal"
            continue
        assert machine.refusal(asked.job_id) is None, f"queued={queued}: refused {machine.refusal(asked.job_id)}"
        assert job.started_at is not None and ran is not StopOutcome.FAILED, f"queued={queued}: it never ran"
