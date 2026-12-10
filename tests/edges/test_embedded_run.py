"""An embedded launch (`application/embedded_run.py`): what it refuses before its mint and how it is filed."""

import asyncio

import httpx
import pytest
from factories import LAUNCHED_DATASET, samples
from offline_world import Router
from rules.identity_values import _GEOMETRY
from world import World

from edges.factories import launched_bank
from edges.identity_world import _INNER_NODES
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.connectors import termnorm
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.connector import BackendUnreachableError
from promptpotter.domain.cycle_state import LAUNCH_CLOCKS
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")


def test_an_l4_launch_whose_inner_backend_is_unaddressed_is_refused_before_its_mint(
    built_stores: Stores, offline: Router, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Past the mint, every cell fails on its own once the cycle is billed.
    launched_bank(built_stores, offline, samples(80, "TRUE", query="claim "))
    seat = {"kind": "seat", "id": "seed-0", "run_seed": 0}
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("outer") / DEFINITION_FILE,
        {
            "pipeline": {"connector": "promptpotter"},
            "panel": {
                "inner_benchmark": LAUNCHED_DATASET,
                "inner_campaign": _GEOMETRY,
                "inner_nodes": _INNER_NODES,
                "tasks": [seat],
            },
        },
    )
    monkeypatch.setattr(termnorm.env_block, "ENDPOINTS", {})
    with pytest.raises(BackendUnreachableError) as refused:
        asyncio.run(run_campaign("outer", stores=built_stores, budget=Budget(), mode=RunMode()))
    assert refused.value.details["connector"] == "termnorm", "the refusal named another backend"
    assert built_stores.campaigns.list_campaign_ids() == [], "the refused launch minted"


def test_a_fresh_embedded_launch_on_a_dead_backend_opens_no_session(built_stores: Stores, offline: Router) -> None:
    launched_bank(built_stores, offline, samples(40, "TRUE", query="claim "))
    offline.backend.faults["/status"] = [httpx.ConnectError("offline: the backend is dead")]
    asked = len(offline.backend.asked)
    with pytest.raises(BackendUnreachableError):
        asyncio.run(run_campaign(LAUNCHED_DATASET, stores=built_stores, budget=Budget(), mode=RunMode()))
    assert offline.backend.asked[asked:] == ["/status"], (
        "the refused launch opened a session on its backend before its probe"
    )


def test_an_embedded_launch_is_filed_as_its_command(world: World) -> None:
    # The resume reads the cycle its mint left.
    ran = asyncio.run(world.campaign(rounds=0, rows=24))
    asyncio.run(world.resume(ran.hop))
    filed = [record.kind for _, record in world.stores.commands.book().lines()]
    assert filed == [CommandKind.MINT_CAMPAIGN, CommandKind.START_RUN], f"an embedded launch went unfiled: {filed}"


def test_a_launchs_clock_is_its_jobs_start_line(world: World) -> None:
    # `runner/entry.py::run_job`: one start instant a launch, minted and resumed; the resume reads the mint's cycle.
    ran = asyncio.run(world.campaign(rounds=0, rows=24))
    asyncio.run(world.resume(ran.hop))
    clocks = [clock.started_at for clock in world.stores.campaigns.read(ran.hop, LAUNCH_CLOCKS)]
    jobs = JobRegistry.attach(world.stores.jobs_dir).list_all()
    assert len(clocks) == 2, f"a mint and a resume banked {len(clocks)} launch clocks"
    assert clocks == sorted(job.started_at for job in jobs if job.started_at), (
        "a launch's clock started at another instant than its job's START line"
    )
