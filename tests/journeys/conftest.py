"""The journey tier: each fact judges the legs the gate's `offline-run` laid in this tree's folder
(`processes.py::legs_home`) before this tier runs, or those a run hands it (`--legs DIR`). It builds none,
and one it lacks fails the fact naming it."""

from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from multiprocessing import get_context
from pathlib import Path

import pytest
from last_green import CONTROLLED, NESTED
from processes import legs_home

from journeys.served_leg import INVARIANTS, judged
from promptpotter.application.maintenance.landing import complete_registries

# The processes judging at once, each holding one leg's records (~0.5 GB).
JUDGES = 3


@dataclass(frozen=True)
class Legs:
    """The legs under *home*, `<workspace>/<leg>/`: a workspace per optimizer, its straight run in it."""

    home: Path
    # The legs of `offline_run.py::WINDOWS_LEGS` alone: a fact reading another is Linux's.
    windows: bool = False

    def __call__(self, workspace: str, leg: str = "") -> Path:
        at = self.home / workspace / leg
        if self.windows and not at.is_dir():
            pytest.skip(f"no Windows leg: {workspace}/{leg}")
        assert at.is_dir(), f"{at}: the offline run laid no such leg"
        return at

    def names(self) -> list[str]:
        """The optimizers that ran."""
        return sorted(d.name for d in self.home.iterdir() if d.name not in (CONTROLLED, NESTED))

    def roots(self) -> Iterator[Path]:
        """Every data root a leg's process ran in (`offline_run.py::data_root`), an interrupted
        launch's as `new` left it included; the nested L4 leg runs in its workspace's."""
        for depth in ("*/", "*/*/", "*/*/*/"):
            yield from sorted(d for d in self.home.glob(f"{depth}data") if (d / "projects").is_dir())

    def leg_of(self, root: Path) -> str:
        """The leg a data root of `roots` is, as an invariant names its legs (`served_leg.py::Invariant`): its
        directory under its optimizer's workspace, `""` the straight run; `CONTROLLED` and `NESTED` their own."""
        workspace, *leg = root.parent.relative_to(self.home).parts
        return workspace if workspace in (CONTROLLED, NESTED) else "/".join(leg)


def pytest_addoption(parser: pytest.Parser) -> None:
    # Registered because the tier is run by path, so this conftest loads at startup; a bare `pytest`
    # (the rules and edges) never sees it.
    parser.addoption("--legs", type=Path, metavar="DIR", help="judge the legs in this folder, whichever it holds")
    parser.addoption("--windows", action="store_true", help="judge the legs CI's `windows` job builds alone")


@pytest.fixture(scope="session")
def legs(request: pytest.FixtureRequest) -> Legs:
    return Legs(request.config.getoption("legs") or legs_home(), request.config.getoption("windows"))


@pytest.fixture(scope="session")
def otherwise_than_filed(legs: Legs, request: pytest.FixtureRequest) -> dict[str, list[str]]:
    """Per invariant (`served_leg.py::INVARIANTS`), what each leg's stores serve at the tree, the
    dashboard and the head-to-head that its ledger lines and archive rows do not say: every data
    root judged once, by one of `JUDGES` processes (`served_leg.py::judged`), since a root's verdict
    needs no other root's. Over the whole run, an invariant no leg feeds is found too: it held vacuously."""
    found: dict[str, list[str]] = {rule.__name__: [] for rule, _ in INVARIANTS}
    # The longest reads first, so none starts as the rest end.
    roots = sorted(legs.roots(), key=_bytes, reverse=True)
    assert roots, f"{legs.home} holds no leg"
    with ProcessPoolExecutor(JUDGES, get_context("spawn"), complete_registries) as judges:
        for wrong in judges.map(judged, roots):
            for name, said in wrong.items():
                found[name] += said
    held = {legs.leg_of(root) for root in roots}
    for rule, fed_by in [] if legs.windows or request.config.getoption("legs") else INVARIANTS:
        if not held.intersection(fed_by):
            found[rule.__name__].append(f"no leg feeds it: the run laid none of {sorted(fed_by)}")
    return found


def _bytes(root: Path) -> int:
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
