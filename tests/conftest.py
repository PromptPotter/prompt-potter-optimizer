import json
import os
import subprocess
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
from typing import Any, NamedTuple

import offline_world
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


@pytest.fixture(autouse=True)
def refused_network() -> Iterator[None]:
    """No fact sends for real: every send is refused and named, so a fact needing a network edge
    asks for `offline`, whose world answers over this one for its span."""
    refused: set[str] = set()
    restore = refuse_network(refused)
    yield
    restore()
    assert not refused, f"a fact sent without asking for `offline`: {sorted(refused)}"


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Each fact's data root is its own: a door that resolves the home (`store/root.py::Root.from_env`)
    lands in this fact's tree, never the session's, which no fact leaves a file in. A directory of
    `tmp_path`, never `tmp_path` itself: a landing proves every file of the data root, and a fact's
    scratch is none of them; pytest's retention takes it with `tmp_path`. Its account is bound as a
    sending entry binds the terminal's, so a spend book (`factories.py::spend_book`) draws on it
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
    `rates` — then `pricing.refresh_rates(force=True)` fetches them)."""
    with offline_network(monkeypatch) as world:
        yield world


_DSPY_CHILD = """
import json, sys
from pathlib import Path
from test_connectors import dspy_cells
from test_spend import dspy_billed
out = Path(sys.argv[1])
(out / "spend").mkdir(); (out / "connectors").mkdir()
paid = {"spend": dspy_billed(world, out / "spend"), "connectors": dspy_cells(world, out / "connectors")}
print(json.dumps(paid))
"""


# The stdio server as a host spawns it, on its tenant's account in the child's home.
_STDIO_HOST = """
import sys
from promptpotter.presentation.cli.main import main
sys.argv = ["promptpotter", "--tenant", sys.argv[2], "mcp"]
main()
"""


class Child(NamedTuple):
    """A child the suite reads: its process, its data root, and the tenant it acts in, if named."""

    process: subprocess.Popen[str]
    home: Path
    tenant: str | None


# Each child by the session fixture that reads it.
_started: dict[str, tuple[Child, tempfile.TemporaryDirectory[str]]] = {}
_pays_session_setup: list[str] = []


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """The facts reading the dspy child run last, so the child has finished beside the others."""
    items.sort(key=lambda item: "dspy_child" in getattr(item, "fixturenames", ()))


def pytest_terminal_summary(terminalreporter: Any) -> None:
    """Names the facts whose setup pays a session fixture (`cold_start`, `dspy_child`), the ones a
    phase ceiling exempts (that ceiling waits on `line`'s cost: debt §14)."""
    terminalreporter.write_line(f"session setup: {' '.join(_pays_session_setup)}")


def _start(name: str, code: str, tenant: str | None) -> Child:
    """*code* run in a child on a home of its own, off the data root as the box's is; held in
    `_started` so the directory outlives the child."""
    held = tempfile.TemporaryDirectory(prefix=f"pp-{name}-", ignore_cleanup_errors=True)
    out, tests = Path(held.name), Path(__file__).parent
    with (out / "stderr").open("w") as stderr:
        process = subprocess.Popen(
            offline_world.child(code, str(out), *([tenant] if tenant else [])),
            cwd=tests,
            env={
                **os.environ,
                # The repo root first: the child imports the promptpotter this suite runs.
                "PYTHONPATH": os.pathsep.join((str(tests.parent), str(tests), str(tests.parent / "scripts"))),
                "PROMPTPOTTER_HOME": str(out / "home"),
                "PROMPTPOTTER_ENV_FILE": str(out / ".env"),
            },
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=stderr,
            # A child speaks UTF-8 (`-X utf8`); the locale's codec, cp1252 on CI's Windows,
            # fails on its first non-ASCII line.
            encoding="utf-8",
        )
    _started[name] = (Child(process, out / "home", tenant), held)
    return _started[name][0]


def pytest_collection_finish(session: pytest.Session) -> None:
    """The dspy child starts here, while this process is still small, and computes beside the
    first facts: the gate meters the two together (`scripts/processes.py::close_job`). A session
    that runs no fact reading it starts none."""
    # The payers are named from the items that will run, `-k`'s deselection made.
    reading = [i for i in session.items if "dspy_child" in getattr(i, "fixturenames", ())]
    _pays_session_setup[:] = [i.nodeid for i in (session.items[:1] + reading[:1])]
    if reading:
        _start("dspy_child", _DSPY_CHILD, None)


def pytest_sessionfinish() -> None:
    """A child its fact left running ends with the session."""
    for child, _ in _started.values():
        if child.process.poll() is None:
            child.process.kill()
            child.process.communicate()


@pytest.fixture(scope="session")
def dspy_child() -> dict[str, Any]:
    """What every dspy cell paid, run once for the suite in a child, where dspy is imported."""
    child, held = _started["dspy_child"]
    stdout, _ = child.process.communicate()
    stderr = (Path(held.name) / "stderr").read_text(encoding="utf-8", errors="replace")
    assert child.process.returncode == 0, f"the dspy cells did not run: {stderr[-2000:]}"
    paid: dict[str, Any] = json.loads(stdout.splitlines()[-1])
    return paid


@pytest.fixture(scope="session")
def stdio_host() -> Child:
    """The stdio server a host spawns, started at its one fact's setup, which speaks to it and
    ends it (`test_security.py::_stdio_host`). It boots beside that fact's in-process answers and
    lives only as long as the fact, so the suite's memory peak never carries it."""
    return _start("stdio_host", _STDIO_HOST, "stdio-host")


@pytest.fixture(autouse=True, scope="session")
def cold_start(request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory) -> None:
    """The process's first run pays its cold start (its first imports, the landing's key): paid
    once here, by an origin measured through the entry that lands (`embedded_run.py`), never by
    whichever fact or shared run comes first, beside the children that started at collection; a
    session running no world pays none."""
    asked = [getattr(item, "fixturenames", ()) for item in request.session.items]
    if any("world" in names for names in asked):
        shared_run(tmp_path_factory, lambda world: world.campaign(rounds=0))


@pytest.fixture(scope="session")
def ran_24(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """One potter round on 24 rows, run once for every fact of the suite that reads a run's line
    (~0.5 s once, ~25 ms a fact that adopts it, none one that reads it in place)."""

    async def act(world: World) -> CycleHop:
        return (await world.campaign(rows=24)).hop

    return shared_run(tmp_path_factory, act)


@pytest.fixture
def world(built_stores: Stores, offline: Router, tmp_path: Path) -> World:
    """The edge tier's world (`world.py`): campaigns run through the real entry, offline."""
    return World(built_stores, offline, tmp_path / "world")
