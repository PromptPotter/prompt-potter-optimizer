"""An embedded launch (`application/embedded_run.py`): what it refuses before its mint, how it is filed, the
host's program its cells are handed at a resume, and what says the end of its held job's run
(`application/runner/entry.py::run_job`), by the window a raise falls in."""

import asyncio
import functools
import inspect
import threading
from collections import Counter
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
from factories import LAUNCHED_DATASET, defaulted_config, fake_connector, inner_cells, samples
from offline_world import Router
from rules.identity_values import _GEOMETRY
from world import Shared, World

from edges.factories import launched_bank, spend_book
from edges.identity_world import _INNER_NODES
from edges.spend_world import _inner_seat
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands import launching
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.initialization import open_cycle
from promptpotter.application.inner import spawn
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.runner import entry as run_entry
from promptpotter.connectors import termnorm
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.connector import BackendUnreachableError, InProcessWorkload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import LAUNCH_CLOCKS
from promptpotter.domain.phases import ProducerState, StopReason
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.domain.spend import Budget
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.stores import Stores, inner_tree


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


async def test_a_resumed_hosts_cells_are_answered_by_the_program_it_resumed_under(world: World) -> None:
    # A resume that ran the mint's program would score the host's old code as its new.
    answered: Counter[object] = Counter()

    async def ran(workload: InProcessWorkload, _sample: Any, payload: dict[str, Any], _pairs: Any) -> dict[str, Any]:
        answered[workload.program] += 1
        return world.net.backend.matches(payload)

    hosted = fake_connector(
        "hosted",
        execution="in_process",
        in_process_run=ran,
        endpoint=None,
        pipeline_declaration=world.net.backend.declared,
    )
    # A host's own keys pay its cells, so no rate of ours bounds them: the run is bounded in tokens.
    tokens = Budget.model_validate({"usd": "unbounded", "tokens": 10**7})
    with world.served_by(hosted):
        paused = await world.campaign(rows=24, step_rounds=0, budget=tokens, program="A")
        minted, cells = answered["A"], world.net.backend.cells
        await world.resume(paused.hop, program="B")
    assert minted > 0 and answered == {"A": minted, "B": world.net.backend.cells - cells} and answered["B"], (
        f"the resumed round's cells were answered otherwise than by the program it resumed under: {answered}"
    )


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


# A window of `run_job`, as the call its statement makes: the mode read (landed, no START line yet), the projections'
# build (START filed, no RUNNING yet), the dead bench's close (RUNNING appended, before the run's region) and the
# launch's opening (inside the region). The first three are one step off the loop (`entry.py::_start`).
_WINDOWS: dict[str, tuple[Any, str]] = {
    "landed": (run_entry, "job_run_mode"),
    "started": (open_cycle, "cycle_projections"),
    "entered": (open_cycle, "close_dead_bench"),
    "region": (run_entry, "open_launch"),
}


async def _ended(
    run: Callable[[], Awaitable[object]],
    patching: pytest.MonkeyPatch,
    window: str | tuple[Any, str],
    thrown: BaseException | None,
) -> None:
    """*run* to its end with *thrown* raised in *window*, or (``None``) its task cancelled while it stands there."""
    module, name = _WINDOWS[window] if isinstance(window, str) else window
    real = getattr(module, name)
    reached, go = threading.Event(), threading.Event()

    def held(*args: Any, **kwargs: Any) -> Any:
        if thrown is not None:
            raise thrown
        reached.set()
        go.wait()
        return real(*args, **kwargs)

    async def awaited(*_args: Any, **_kwargs: Any) -> None:
        if thrown is not None:
            raise thrown
        reached.set()
        await asyncio.Event().wait()

    with patching.context() as patched:
        patched.setattr(module, name, awaited if inspect.iscoroutinefunction(real) else held)
        task = asyncio.ensure_future(run())
        if thrown is None:
            await asyncio.to_thread(reached.wait)
            task.cancel()
            # One turn of the loop: the cancel is delivered while the step still stands in its window.
            await asyncio.sleep(0)
            go.set()
        await asyncio.wait([task])
        if not task.cancelled():
            # Read, so no raise is left unretrieved: the fact reads what the raise left on disk.
            task.exception()


def _said(stores: Stores, hop: CycleHop) -> tuple[str, bool]:
    """What says how *hop*'s one job ended (its END line's refusal, else its cycle's stop, else nothing: ``running``
    where the cycle then owes a producer, ``unsaid`` where it reads as it stood), and whether the cycle's projections
    were let go."""
    registry = JobRegistry.attach(stores.jobs_dir)
    (job,) = [job for job in registry.list_all() if job.hop == hop]
    assert job.released, "the run's exit left its job unended"
    state = stores.campaigns.run_state(hop)
    if registry.refusal(job.job_id) is not None:
        said = "refused"
    elif state.stop is not None:
        said = str(state.stop.stop_reason)
    else:
        said = "running" if state.producer.state is ProducerState.SILENT else "unsaid"
    return said, not LedgerIndex.of(stores.campaigns.ledger(hop)).pinned


async def _read(
    world: World, patching: pytest.MonkeyPatch, window: str, thrown: BaseException | None
) -> tuple[str, bool]:
    """A freshly minted cycle's run, resumed at the host's door and ended in *window*, as `_said` reads it."""
    hop = await world.minted(24)

    def resumed() -> Awaitable[object]:
        return run_campaign(hop, stores=world.stores, budget=Budget(), mode=RunMode())

    await _ended(resumed, patching, window, thrown)
    return _said(world.stores, hop)


async def test_an_interrupt_in_any_window_of_a_held_jobs_run_reads_as_a_pause_on_its_cycle(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Its START and its cycle's entry run to their end whatever cancels them, so the run's region declares the stop:
    # none is left to an exit that reads a started job's interrupt as its runner's to say.
    read = {window: await _read(world, monkeypatch, window, None) for window in _WINDOWS}
    assert read == dict.fromkeys(_WINDOWS, ("paused", True)), (
        "an interrupt of a held job's run ended it unsaid, or left its cycle RUNNING or its projections held"
    )


async def test_how_a_raise_in_each_window_of_a_held_jobs_run_reads(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # (window, a `RUN_STOPS` raise or any other) -> (what says the end, its projections let go)
    expected = {
        ("landed", True): ("refused", True),
        ("landed", False): ("refused", True),
        ("started", True): ("rounds_budget", True),
        ("started", False): ("crashed", True),
        ("entered", True): ("rounds_budget", True),
        ("entered", False): ("crashed", True),
        ("region", True): ("rounds_budget", True),
        ("region", False): ("crashed", True),
    }
    read = {
        (window, stops): await _read(
            world, monkeypatch, window, StopLoop(StopReason.ROUNDS_BUDGET) if stops else RuntimeError("its step broke")
        )
        for window, stops in expected
    }
    assert read == expected, "a raise in a held job's run moved what says its end"


async def test_a_stop_its_jobs_exit_could_not_declare_is_said_on_the_jobs_ended_line(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    hop = await world.minted(24)

    def torn(*_args: object, **_kwargs: object) -> None:
        raise OSError("the ledger tore")

    monkeypatch.setattr(CampaignStore, "declare_stop", torn)
    resumed = functools.partial(run_campaign, hop, stores=world.stores, budget=Budget(), mode=RunMode())
    await _ended(resumed, monkeypatch, "started", RuntimeError("its step broke"))
    registry = JobRegistry.attach(world.stores.jobs_dir)
    (job,) = [job for job in registry.list_all() if job.hop == hop]
    assert world.stores.campaigns.run_state(hop).stop is None, "vacuous: the stop was declared"
    undone = registry.undone(job.job_id) or ""
    assert job.released and hop.cycle_id in undone and "tore" in undone, (
        f"a stop its exit failed to declare is on no line of its job: {undone!r}"
    )


async def test_a_launch_interrupted_before_its_start_reads_cancelled_and_stamps_no_cycle(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # (the launch, the step of its opening the interrupt lands in): before START its ending is its END line's alone.
    registry, store = JobRegistry.attach(world.stores.jobs_dir), world.stores.campaigns
    paused = (await world.campaign(rounds=0, rows=24)).hop
    stood = store.last(paused, RunPhaseRecord)

    def interrupted(*_args: object, **_kwargs: object) -> None:
        raise asyncio.CancelledError

    launches: tuple[tuple[Callable[[], Awaitable[object]], str], ...] = (
        (lambda: world.resume(paused), "resolve_resume"),
        (lambda: world.campaign(rounds=0, rows=24), "resolve_cycle_plan"),
        (lambda: world.campaign(rounds=0, rows=24), "resolve_resume"),
    )
    for launch, step in launches:
        seen = {job.job_id for job in registry.list_all()}
        with monkeypatch.context() as patched:
            patched.setattr(launching, step, interrupted)
            with pytest.raises(asyncio.CancelledError):
                await launch()
        (job,) = [job for job in registry.list_all() if job.job_id not in seen]
        assert job.released and job.started_at is None and job.command is not None, "vacuous: the launch started"
        read = read_command(world.stores, registry, job.command.command_id)
        assert read.status == "cancelled", f"a launch stopped during {step} reads {read.status}: {read.said}"
        if job.hop is not None:
            state = store.run_state(job.hop)
            assert not state.start_refusal, f"a cycle its launch never started refuses a start: {state.start_refusal}"
            assert store.last(job.hop, RunPhaseRecord) == (stood if job.hop == paused else None), (
                f"a launch stopped during {step}, before its START, stamped its cycle"
            )


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_cancel_while_a_line_moves_onto_its_fork_reads_as_a_pause_on_the_fork(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    adopted, (hop, _) = world.adopt(line), line.made
    adopted.edit_proposer()
    cycles = {d.name for d in adopted.stores.campaigns.campaign_cycle_dirs(hop.campaign_id)}

    def diverged() -> Awaitable[object]:
        return adopted.resume(hop, on_divergence=OnDivergence.FORK)

    await _ended(diverged, monkeypatch, (open_cycle, "_rebased"), None)
    (fork,) = {d.name for d in adopted.stores.campaigns.campaign_cycle_dirs(hop.campaign_id)} - cycles
    assert _said(adopted.stores, CycleHop(campaign_id=hop.campaign_id, cycle_id=fork)) == ("paused", True), (
        "a cancel during the move onto a fork left the fork RUNNING, its projections held, or its end unsaid"
    )


@pytest.mark.usefixtures("run_bound")
async def test_an_interrupt_past_an_inner_seats_start_reads_as_a_pause_on_its_cycle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Router
) -> None:
    # The seat enters the same entry (`inner/spawn.py::_run_inner_campaign`): its cycle is its inner tree's.
    launched_bank(built_stores, offline, samples(40, "TRUE"))
    laid = defaulted_config({"optimization": {"optimizer": "potter", "degradation_threshold": 0.0}})
    seats = inner_cells("potter", dataset=LAUNCHED_DATASET, campaign=laid)
    workload, cell = _inner_seat(built_stores, seats)
    with (
        scoped(account=built_stores),
        scoped(ledger=CycleEventLog(tmp_path / "outer.jsonl")),
        scoped(book=spend_book(1000.0), round=0),
    ):
        await _ended(lambda: spawn.run_inner_cycle(workload, cell, {}), monkeypatch, "started", None)
    store = inner_tree(built_stores, (workload.spawn.inside[-1],))
    (campaign_id,) = store.campaigns.list_campaign_ids()
    campaign = store.campaigns.load_campaign(campaign_id)
    assert campaign is not None
    assert _said(store, campaign.root_hop) == ("paused", True), (
        "an interrupt past a seat's START ended it unsaid, or left its cycle RUNNING or its projections held"
    )
