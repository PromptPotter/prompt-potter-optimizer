import gc
import os
import tempfile

# CI's configuration wherever the suite is launched, set before anything reads it: no desk `.env`,
# no desk workspace.
_HOME = tempfile.TemporaryDirectory(prefix="pp-tests-", ignore_cleanup_errors=True)
os.environ["PROMPTPOTTER_HOME"] = _HOME.name
os.environ["PROMPTPOTTER_ENV_FILE"] = os.path.join(_HOME.name, ".env")
# Off the data root, as the box's is: a child process seals under it, a fact under its own.
_BOX = tempfile.TemporaryDirectory(prefix="pp-tests-box-", ignore_cleanup_errors=True)
os.environ["BOX_KEY_FILE"] = os.path.join(_BOX.name, "box.key")
# A fact needing the release check stubs its fetch (`release_notice.py::_fetched`).
os.environ["RELEASE_CHECK"] = "false"

from collections.abc import Iterator
from pathlib import Path

import pytest
from factories import workspace
from offline_world import Router, refuse_network
from world import Shared, World, offline_network, shared_run

from promptpotter.application.maintenance.landing import complete_registries
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import OpenAt
from promptpotter.infrastructure.store.stores import Stores


@pytest.fixture(autouse=True, scope="session")
def completed_registries() -> None:
    complete_registries()


@pytest.fixture
def refused_network() -> Iterator[None]:
    """No edge sends for real: every send is refused and named, so a fact needing a network edge
    asks for `offline`, whose world answers over this one for its span."""
    refused: set[str] = set()
    restore = refuse_network(refused)
    yield
    restore()
    assert not refused, f"a fact sent without asking for `offline`: {sorted(refused)}"


@pytest.fixture
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Each edge's data root is its own: a door that resolves the home (`store/root.py::Root.from_env`)
    lands in this fact's tree, never the session's, which no fact leaves a file in. A directory of
    `tmp_path`, never `tmp_path` itself: a landing proves every file of the data root, and a fact's
    scratch is none of them; pytest's retention takes it with `tmp_path`. Its account is bound as a
    sending entry binds the terminal's, so a spend book (`edges/factories.py::spend_book`) draws on it
    with no network asked for. Its box key sits beside its data root, as the box's sits off it."""
    monkeypatch.setenv("PROMPTPOTTER_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(settings, "BOX_KEY_FILE", str(tmp_path / "box.key"))
    with scoped(account=workspace()):
        yield


@pytest.fixture
def optimizing_memory() -> Iterator[None]:
    """What an optimizing run remembers (`scoring_scope.py::run_memory`), for a test driving a cycle
    outside the entry that scopes it; unasked, a memory read raises as it does outside a run."""
    with scoped(memory=OpenAt()):
        yield


@pytest.fixture
def built_stores() -> Stores:
    return workspace()


@pytest.fixture
def offline(monkeypatch: pytest.MonkeyPatch) -> Iterator[Router]:
    """The offline run's world; a journey sets what its edges answer (`llm.says`, `backend.faults`,
    `rates` — then `pricing.refresh_rates(fact_root().home, force=True)` fetches them)."""
    with offline_network(monkeypatch) as world:
        yield world


def pytest_collection_finish() -> None:
    """The engine's modules are loaded for good: frozen, no collection walks them, the exit's included (~2 s)."""
    gc.freeze()


@pytest.fixture(autouse=True, scope="session")
def cold_start(request: pytest.FixtureRequest) -> None:
    """The process's first run pays its cold start (its first imports, the landing's key): paid
    once here, by `ran_24`, never by whichever fact comes first; a session running no world pays none."""
    asked = [getattr(item, "fixturenames", ()) for item in request.session.items]
    if any("world" in names for names in asked):
        request.getfixturevalue("ran_24")


@pytest.fixture(scope="session")
def ran_24(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """One potter round on 24 rows, run once for every fact of the suite that reads a run's line
    (~0.5 s once, ~25 ms a fact that adopts it, none one that reads it in place)."""

    async def act(world: World) -> CycleHop:
        return await world.campaign()

    return shared_run(tmp_path_factory, act)


@pytest.fixture
def world(built_stores: Stores, offline: Router, tmp_path: Path) -> World:
    """The edge tier's world (`world.py`): campaigns run through the real entry, offline."""
    return World(built_stores, offline, tmp_path / "world")
