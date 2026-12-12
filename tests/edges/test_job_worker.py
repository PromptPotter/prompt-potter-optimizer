"""A job's own process (`application/worker.py`): its job id alone runs its launch."""

import asyncio
import json
import subprocess
import sys

import httpx
import pytest
from offline_run import DATASET, campaign_config, stated
from pydantic import SecretStr
from world import Shared, World

from edges.factories import run_here
from promptpotter.application import worker
from promptpotter.application.command_reading import read_command, refused_arms
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.evidence.read import select_evidence
from promptpotter.application.head_to_head_price import price_head_to_head
from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.interlock import deploy_lock
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.config.settings import settings
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    ForkCyclePayload,
    MintCampaignPayload,
    MintHeadToHeadPayload,
    StartRunPayload,
)
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.phases import StopOutcome
from promptpotter.domain.refusal import Refusal
from promptpotter.infrastructure.store.io import held_lock
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.shared.errors import PotterError


def _started(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each job id a process is started on, that process taking its job at once: the worker runs here (`work`)."""
    started: list[str] = []

    def start(job_id: str, **_log: object) -> subprocess.Popen[bytes]:
        started.append(job_id)
        said = f"import sys; sys.stdout.buffer.write({spawning._ADOPTED!r})"
        return subprocess.Popen([sys.executable, "-c", said], stdout=subprocess.PIPE)

    monkeypatch.setattr(spawning, "start", start)
    monkeypatch.setattr(worker, "tell_spawner", lambda: None)
    monkeypatch.setattr(worker, "say_into", lambda _log: None)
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
        assert isinstance(launch.result, LaunchAnswer)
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


async def test_a_start_a_fork_and_a_mint_each_answer_their_job_before_their_backend_is_read(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # What a kill between a launch's ack and its run leaves: a job ASKED, no hold on the book, no cycle minted. Its
    # own process then meets the dead backend, and the refusal its handler answered once is its END line's.
    adopted, (hop, _) = world.adopt(line), line.made
    started, stores, backend = _started(monkeypatch), adopted.stores, adopted.net.backend
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    dispatcher = CommandDispatcher(stores, job_registry=machine)
    at = {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id}
    payloads: list[CommandPayload] = [
        StartRunPayload(**at),
        ForkCyclePayload(**at, round=1),
        MintCampaignPayload(
            dataset_name=DATASET, campaign_config=stated(campaign_config("potter", 0, bench_trigger="at_end"))
        ),
    ]
    for payload in payloads:
        cycles, asked = stores.campaigns.cycle_hops(), len(backend.asked)

        answer = (await dispatcher.dispatch(CommandCall(payload, door=Door.HOST))).result
        assert isinstance(answer, LaunchAnswer)
        (launch,) = answer.launches
        job = machine.known(launch.job_id)
        assert backend.asked[asked:] == [], f"{payload.kind}: its handler read its backend before it answered"
        assert started[-1] == job.job_id and job.admitted_at is None and not job.released, (
            f"{payload.kind}: its ack left its job past ASKED, or started no process on it"
        )
        # Its claim of a named cycle is its ask's, unbounded; its account hold is its admission's.
        assert job.job_id not in money_on(stores.charges.path).open, f"{payload.kind}: its ack held money"
        assert stores.campaigns.cycle_hops() == cycles, f"{payload.kind}: its handler minted a cycle"
        backend.faults["/status"] = [httpx.ConnectError("offline: the backend is dead")]
        assert await worker.work(job.job_id) is StopOutcome.FAILED, f"{payload.kind}: it ran on a dead backend"
        refusal = machine.refusal(job.job_id)
        assert refusal is not None and refusal.code == "backend_unreachable", f"{payload.kind}: ended {refusal}"
        read = await asyncio.to_thread(read_command, stores, machine, answer.command_id)
        assert read.status == "failed" and stores.campaigns.cycle_hops() == cycles, (
            f"{payload.kind}: a refusal on its job's END line read {read.status}, or left a cycle"
        )


async def test_a_launch_run_here_files_the_job_lines_its_own_process_files_less_the_adoption(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A terminal, a host and a seat run their job here; REST, the webapp and a host tool start its process.
    adopted, (hop, _) = world.adopt(line), line.made
    started, stores = _started(monkeypatch), adopted.stores
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    dispatcher = CommandDispatcher(stores, job_registry=machine)
    at = {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id}

    def filed() -> dict[str, list[str]]:
        """Each job's line events in the box log, in the order filed, its adoption left out."""
        jobs: dict[str, list[str]] = {}
        for told in map(json.loads, (stores.jobs_dir / BOX_LOG_FILE).read_text(encoding="utf-8").splitlines()):
            if "job_id" in told and told["event"] != "adopted":
                jobs.setdefault(told["job_id"], []).append(told["event"])
        return jobs

    payloads: list[CommandPayload] = [
        ForkCyclePayload(**at, round=1),
        MintCampaignPayload(
            dataset_name=DATASET, campaign_config=stated(campaign_config("potter", 0, bench_trigger="at_end"))
        ),
    ]
    for payload in payloads:
        answer = (await dispatcher.dispatch(CommandCall(payload, door=Door.HOST))).result
        assert isinstance(answer, LaunchAnswer)
        assert await worker.work(started[-1]) is not StopOutcome.FAILED, f"{payload.kind}: its process ran refused"
        await run_here(dispatcher, CommandCall(payload, door=Door.HOST))
        *_, process, here = filed().values()
        assert here == process == ["asked", "admitted", "landed", "started", "ended"], (
            f"{payload.kind}: run here its job filed {here}, in its own process {process}"
        )


async def test_a_launch_refused_at_its_money_admission_reads_off_its_command_as_the_refusal_the_terminal_raises(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # No key pays its sends once it is acked: the refusal is its job's END line's, served whole by `read_command`
    # (`command_reading.py::LaunchStanding`), its code, details and acts those of the raise a door running it here gets.
    adopted, (hop, _) = world.adopt(line), line.made
    started, stores = _started(monkeypatch), adopted.stores
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 2)
    dispatcher = CommandDispatcher(stores, job_registry=machine)
    at = {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id}
    payloads: list[CommandPayload] = [
        StartRunPayload(**at),
        ForkCyclePayload(**at, round=1),
        MintCampaignPayload(
            dataset_name=DATASET, campaign_config=stated(campaign_config("potter", 0, bench_trigger="at_end"))
        ),
    ]
    for payload in payloads:
        with monkeypatch.context() as unpaid:
            answer = (await dispatcher.dispatch(CommandCall(payload, door=Door.HOST))).result
            assert isinstance(answer, LaunchAnswer)
            for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY"):
                unpaid.setattr(settings, key, SecretStr(""))
            assert await worker.work(started[-1]) is StopOutcome.FAILED, f"{payload.kind}: it ran with no key paying"
            with pytest.raises(PotterError) as raised:
                await run_here(dispatcher, CommandCall(payload, door=Door.HOST))
        read = await asyncio.to_thread(read_command, stores, machine, answer.command_id)
        (standing,) = read.standings
        served, here = standing.refusal, Refusal.of(raised.value)
        assert served is not None and not standing.started and read.status == "failed", (
            f"{payload.kind}: a refusal past its ack read {read.status}, typed {served}"
        )
        assert (served.code, served.details, served.next_acts) == (here.code, here.details, here.next_acts), (
            f"{payload.kind}: its command serves {served}, the door that runs it here raises {here}"
        )
        assert served.code == "no_api_key" and f": {served.code}: " in read.said, (
            f"{payload.kind}: its words {read.said!r} lost the code its refusal carries"
        )


async def test_a_head_to_heads_arm_refused_at_its_mint_reads_by_its_key_at_every_reader_of_the_head_to_head(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Two arms asked in one act (the plan's seed-1 keys) mint one by one, the second meeting a dead backend; a third joins the group after. It
    # stands at two cycles, and `evidence`, the price read and the act's end text each name the refused seat.
    adopted = world.adopt(line)
    started, stores, backend = _started(monkeypatch), adopted.stores, adopted.net.backend
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: 2)
    dispatcher = CommandDispatcher(stores, job_registry=machine)
    sent = campaign_config("potter", 0, bench_trigger="at_end").model_dump(mode="json", exclude_unset=True)
    arm = {"optimizer": sent["optimization"].pop("optimizer"), "nodes": sent["optimization"].pop("nodes", {})}
    asked = [
        {"head_to_head_id": "trio-p", "arms": [{"arm_key": f"{key}-s1", "optimization": arm} for key in keys]}
        for keys in ("ab", "c")
    ]
    mint, joining = (
        MintHeadToHeadPayload.model_validate(
            {"dataset_name": DATASET, "campaign_config": sent, "head_to_head": request}
        )
        for request in asked
    )
    plan = HeadToHeadPlan.model_validate(
        {
            "head_to_head_id": "trio",
            "dataset_name": DATASET,
            "arms": dict.fromkeys("abc", arm),
            "budgets": {"p": {"rounds": 1}},
        }
    )
    h2h_id = "trio-p"
    answer = (await dispatcher.dispatch(CommandCall(mint, "trio-key", door=Door.HOST))).result
    assert isinstance(answer, LaunchAnswer) and len(answer.launches) == 2
    # Retried under its key before any arm minted, it answers the jobs it asked.
    again = (await dispatcher.dispatch(CommandCall(mint, "trio-key", door=Door.HOST))).result
    assert isinstance(again, LaunchAnswer) and again.launches == answer.launches, f"its retry answered {again}"
    assert await worker.work(started[0]) is not StopOutcome.FAILED, "arm a never ran"
    backend.faults["/pipeline"] = [httpx.ConnectError("offline: the backend is dead")] * 8
    assert await worker.work(started[1]) is StopOutcome.FAILED, "arm b ran on a dead backend"
    backend.faults.clear()
    await dispatcher.dispatch(CommandCall(joining, door=Door.HOST))
    assert await worker.work(started[2]) is not StopOutcome.FAILED, "arm c never joined past a refused arm"

    minted = [job.hop for job in map(machine.known, started) if job.hop is not None]
    (refused,) = await asyncio.to_thread(refused_arms, stores, [h2h_id])
    assert len(minted) == 2 and (refused.arm_key, refused.refusal.code) == ("b-s1", "backend_unreachable"), (
        f"the group stands at {minted}, its refused arm reads {refused}"
    )
    read = await asyncio.to_thread(read_command, stores, machine, answer.command_id)
    assert read.status == "failed" and "arm b-s1 on" in read.said and ": backend_unreachable: " in read.said, (
        f"the act's end text lost its refused arm: {read.said!r}"
    )
    table = select_evidence(stores, subjects=[Subject(hop.campaign_id) for hop in minted]).head_to_head
    assert table is not None and [arm.arm_key for arm in table.refused_arms] == ["b-s1"], "evidence read an arm fewer"
    assert table.verdict is None, f"a group short of its refused arm gave a verdict: {table.verdict_line}"
    # Priced as the dataset declares it: its split fitted to this world's bank, as an operator edits a definition.
    with adopted.family() as held:
        held.setdefault("campaign", {})["dataset_split"] = {"bench": 10, "demo": 10, "tolerance": 0}
    price = await price_head_to_head(stores, plan)
    assert {arm.arm_key: arm.ended_refused and arm.ended_refused.refusal.code for arm in price.arms} == {
        "a-s1": None,
        "b-s1": "backend_unreachable",
        "c-s1": None,
    }, "the price read lost the arm that minted no campaign"


async def test_a_launch_queued_through_a_deploy_is_acted_by_the_landed_code_or_ends_on_a_typed_refusal(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Its ask waits on disk across the deploy: the code that landed promotes it and runs it through its command's
    # act (`launching.py::job_act`), and one its act refuses ends on its END line's refusal, never a crash or a wait.
    hop = (await world.campaign(rounds=0)).hop
    started, stores = _started(monkeypatch), world.stores
    room = [0]
    machine = JobRegistry(stores.jobs_dir, capacity=lambda _live: room[0])
    step = StartRunPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, step_rounds=1)
    for archived in (False, True):
        room[0] = 0
        launch = await CommandDispatcher(stores, job_registry=machine).dispatch(CommandCall(step, door=Door.HOST))
        assert isinstance(launch.result, LaunchAnswer)
        (asked,) = launch.result.launches
        deploy = held_lock(deploy_lock(stores.jobs_dir), wait_s=0)
        room[0] = 1
        await asyncio.to_thread(machine.promote)
        assert asked.job_id not in started, "a deploy in flight started a queued launch"
        deploy.release()
        await asyncio.to_thread(machine.promote)
        assert started[-1] == asked.job_id, "the landed code never promoted the launch queued before it"
        if archived:
            await asyncio.to_thread(stores.campaigns.archive_campaign, hop.campaign_id)
        ran = await worker.work(asked.job_id)
        refusal = machine.refusal(asked.job_id)
        assert machine.known(asked.job_id).released, f"archived={archived}: its job was never released"
        assert (ran is StopOutcome.FAILED and refusal is not None and refusal.code) if archived else refusal is None, (
            f"archived={archived}: it ended {ran} on {refusal}"
        )
