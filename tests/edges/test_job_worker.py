"""A job's own process (`application/worker.py`): a head-to-head's arm refused at its mint reads by its key."""

import asyncio
import subprocess
import sys

import httpx
import pytest
from offline_run import DATASET, campaign_config
from world import Shared, World

from promptpotter.application import worker
from promptpotter.application.command_reading import read_command, refused_arms
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.evidence.read import select_evidence
from promptpotter.application.head_to_head_price import price_head_to_head
from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import MintHeadToHeadPayload
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.head_to_head_plan import HeadToHeadPlan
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
    monkeypatch.setattr(worker, "say_into", lambda _log: None)
    return started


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
    assert await worker.work(started[0], stores.root) is not StopOutcome.FAILED, "arm a never ran"
    backend.faults["/pipeline"] = [httpx.ConnectError("offline: the backend is dead")] * 8
    assert await worker.work(started[1], stores.root) is StopOutcome.FAILED, "arm b ran on a dead backend"
    backend.faults.clear()
    await dispatcher.dispatch(CommandCall(joining, door=Door.HOST))
    assert await worker.work(started[2], stores.root) is not StopOutcome.FAILED, "arm c never joined past a refused arm"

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
