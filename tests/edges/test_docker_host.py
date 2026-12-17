"""A sweep deletes nothing outside the home (`promptpotter/infrastructure/docker_host.py`)."""

from pathlib import Path

import pytest

from promptpotter.infrastructure import docker_host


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
