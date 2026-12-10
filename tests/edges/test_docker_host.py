"""A sweep reclaims a dead producer's containers and claim, and nothing outside the home
(`promptpotter/infrastructure/docker_host.py`)."""

import asyncio
from pathlib import Path

import pytest
from factories import fact_root

from promptpotter.application.jobs.reaper import sweep, sweep_dead_cycles
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import PRODUCERS_DIR
from promptpotter.infrastructure import docker_host, producer_lock
from promptpotter.infrastructure.store.io import take_lock
from promptpotter.infrastructure.store.root import Root

pytestmark = pytest.mark.usefixtures("served_home")


def _docker_answering(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, listed: list[tuple[str, str]]) -> list[str]:
    """`docker ps` lists *listed* (container id, producer label); what `docker rm` was handed."""
    removed: list[str] = []

    async def answered(*args: str, **_: object) -> tuple[int, str]:
        if args[0] == "ps":
            return 0, "\n".join(f"{cid}|{label}|" for cid, label in listed)
        removed.extend(args[2:])
        return 0, ""

    monkeypatch.setattr(docker_host, "docker", answered)
    monkeypatch.setattr(docker_host, "_SCRATCH_HOME", tmp_path / "scratch", raising=False)
    return removed


async def test_a_container_labelled_with_a_path_deletes_nothing_outside_the_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "machine" / "producers"
    home.mkdir(parents=True)
    kept = tmp_path / "outside" / "kept"
    kept.mkdir(parents=True)
    removed = _docker_answering(monkeypatch, tmp_path, [("c-up", "../.."), ("c-abs", str(kept.parent))])
    await docker_host.reap_dead_producers(home, overlays=())
    assert kept.is_dir(), "a container's label deleted a directory outside the home"
    assert removed == [], "a container labelled with no token of ours was removed"


async def test_a_sweep_leaves_the_containers_of_a_producer_another_process_holds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "machine" / "producers"
    held, dead = take_lock(home / "live.lock", wait_s=0), take_lock(home / "dead.lock", wait_s=0)
    assert held is not None and dead is not None
    dead.release()
    (home / "dead.machine").touch()
    removed = _docker_answering(monkeypatch, tmp_path, [("c-live", "live"), ("c-dead", "dead")])
    try:
        await docker_host.reap_dead_producers(home, overlays=())
    finally:
        held.release()
    assert removed == ["c-dead"], "a sweep reaped a live producer's containers or kept a dead one's"
    assert not (home / "dead.lock").exists(), "a reaped producer's lock outlived it"


def test_one_sweep_reclaims_a_dead_producers_containers_and_then_its_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = Root.at(tmp_path / "home")
    home = root.jobs_dir / PRODUCERS_DIR
    dead = take_lock(home / "dead.lock", wait_s=0)
    assert dead is not None
    dead.release()
    (home / "dead.machine").touch()
    removed = _docker_answering(monkeypatch, tmp_path, [("c-dead", "dead")])
    sweep(root)
    assert removed == ["c-dead"], "a sweep left a dead producer's container"
    assert not (home / "dead.lock").exists(), "a sweep left a dead producer's lock"
    assert not (home / "dead.machine").exists(), "a sweep left a dead producer's claim"


async def test_a_dead_producer_that_claimed_no_machine_is_reclaimed_with_docker_failing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "machine" / "producers"
    dead = take_lock(home / "dead.lock", wait_s=0)
    assert dead is not None
    dead.release()

    async def refused(*_args: str, **_: object) -> tuple[int, str]:
        return 1, "Cannot connect to the Docker daemon"

    monkeypatch.setattr(docker_host, "docker", refused)
    await docker_host.reap_dead_producers(home, overlays=())
    assert not (home / "dead.lock").exists(), "a producer that left no container waited on docker"


async def test_a_sweep_called_on_the_event_loop_raises_and_files_no_fault(tmp_path: Path) -> None:
    root = Root.at(tmp_path / "home")
    with pytest.raises(RuntimeError):
        sweep_dead_cycles(root)
    assert JobRegistry.attach(root.jobs_dir).unswept() == [], "a loop's sweep was filed"


async def test_a_blocking_lock_refuses_on_the_event_loop_and_takes_nothing(tmp_path: Path) -> None:
    # A waiter on the loop stalls every request it serves for as long as another holder keeps it.
    gate = tmp_path / "gate.lock"
    with pytest.raises(RuntimeError):
        take_lock(gate, wait_s=1.0)
    with pytest.raises(RuntimeError), JobRegistry.attach(tmp_path / "jobs").admission_gate():
        pytest.fail("the admission gate was taken on the event loop")
    taken = await asyncio.to_thread(take_lock, gate, wait_s=1.0)
    assert taken is not None, "a refused wait on the loop left the lock taken"
    taken.release()


def test_a_retired_producer_takes_its_token_and_its_machine_claim(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # A token outliving its process reads as a live producer: its jobs are never reclaimed. A claim
    # outliving it would make the next sweep ask docker for a producer that is gone.
    monkeypatch.setattr(docker_host, "_SCRATCH_HOME", tmp_path / "scratch")
    root = fact_root()
    docker_host.claim_machine(root.jobs_dir)
    token = producer_lock.this_producer(root.jobs_dir)
    claim = producer_lock.producer_path(root.jobs_dir, token).with_suffix(".machine")
    assert claim.exists(), "the claim was never filed beside the lock"
    producer_lock.retire_producer(root.jobs_dir)
    assert not producer_lock.producer_path(root.jobs_dir, token).exists(), "the token stood"
    assert not claim.exists(), "the machine claim outlived its token"
    assert producer_lock.minted_producer(root.jobs_dir) is None, "the process still names it"
