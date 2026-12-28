"""The journey tier: each fact judges legs the leg store filed (`leg_store.py::Stored`), the
entries the gate's `offline-run` builds (the full, controlled and nested ones) before this tier runs,
or the straight entries a run hands it by path (`--entry NAME=HOME`).
It builds none: an entry the store lacks fails the tier, naming it."""

from collections.abc import Iterator, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from multiprocessing import get_context
from pathlib import Path

import pytest
from last_green import STRAIGHT
from leg_store import EntriesAsked, where, workspace_of

from journeys.served_leg import INVARIANTS, judged
from promptpotter.application.maintenance.landing import complete_registries

# The processes judging at once, each holding one leg's records (~0.5 GB): the `journeys` check's cap and cores
# (`gatehouse/graph.py`) were read at it. On 4-core Linux two take 126 s, three 90 s, four 78 s (12-24).
JUDGES = 3


@dataclass(frozen=True)
class Legs:
    """The store's entries as the gate's checks ask for them, by kind, then workspace: each a home
    laid out as one run lays its legs (`<home>/<workspace>/<leg>/`)."""

    homes: dict[str, dict[str, Path]]
    # The legs of `offline_run.py::WINDOWS_LEGS` alone: a fact reading another is Linux's.
    windows: bool = False

    def __call__(self, optimizer: str, leg: str = "", *, kind: str = "full") -> Path:
        """*optimizer*'s leg *leg* (its straight run's, `""`): a fact reading a sibling names it here,
        so a leg its entry lacks fails the fact."""
        if self.windows and not (kind in self.homes and (self.homes[kind][optimizer] / optimizer / leg).is_dir()):
            pytest.skip(f"no Windows leg: {optimizer}/{leg}")
        at = self.homes[kind][optimizer] / optimizer / leg
        assert at.is_dir(), f"{at}: the store filed an entry without this leg"
        return at

    def names(self, kind: str = "full") -> list[str]:
        return list(self.homes[kind])

    def roots(self) -> Iterator[Path]:
        """Every data root a leg's process ran in (`offline_run.py::data_root`), an interrupted
        launch's as `new` left it included; the nested entry's L4 leg runs in potter's."""
        for entries in self.homes.values():
            for name, home in entries.items():
                for depth in ("", "*/", "*/*/"):
                    yield from sorted(d for d in (home / name).glob(f"{depth}data") if (d / "projects").is_dir())

    def leg_of(self, root: Path) -> tuple[str, str]:
        """The leg a data root of `roots` is, as an invariant names its legs (`served_leg.py::Invariant`):
        its entry's kind and its directory under its workspace, `""` the run its legs stand beside."""
        for kind, entries in self.homes.items():
            for name, home in entries.items():
                if root.is_relative_to(home / name):
                    return kind, "/".join(root.parent.relative_to(home / name).parts)
        raise LookupError(f"{root}: no entry holds this data root")


def pytest_addoption(parser: pytest.Parser) -> None:
    # Registered because the tier is run by path, so this conftest loads at startup; a bare `pytest`
    # (the rules and edges) never sees it.
    parser.addoption(
        "--entry",
        action="append",
        default=[],
        metavar="NAME=HOME",
        help="judge this straight entry alone (repeatable): a home laid out as a straight run lays it; no plan is read",
    )
    parser.addoption("--windows", action="store_true", help="judge the legs CI's `windows (legs)` job builds alone")


def legs_over(handed: Sequence[str], *, windows: bool = False) -> Legs:
    """The legs a journey judges. Over the entries *handed* (`--entry NAME=HOME`), those homes alone,
    each a straight entry's, and no plan is read: a check that built one entry of its own names it
    (`gatehouse/optimizer_plugin.py`). None handed: the entries the default run asks
    (`leg_store.py::Plan`; *windows*, those legs' alone), as this tree's store holds them, and one the store lacks fails the tier,
    naming it (`leg_store.py::where`)."""
    homes: dict[str, dict[str, Path]] = {}
    for name, _, home in (entry.partition("=") for entry in handed):
        homes.setdefault(STRAIGHT, {})[name] = Path(home)
    if not handed:
        for name, entry in where(EntriesAsked(windows=windows)).items():
            homes.setdefault(entry.kind, {})[workspace_of(name, entry).name] = entry.home
    return Legs(homes, windows)


def _handed(legs: Legs) -> list[str]:
    """The straight entries handed by path (`--entry NAME=HOME`), each judged as it filed: no plan
    is read, so none is the leg an invariant names."""
    return list(legs.homes.get(STRAIGHT, {}))


@pytest.fixture(scope="session")
def legs(request: pytest.FixtureRequest) -> Legs:
    return legs_over(request.config.getoption("entry"), windows=request.config.getoption("windows"))


@pytest.fixture(scope="session")
def otherwise_than_filed(legs: Legs) -> dict[str, list[str]]:
    """Per invariant (`served_leg.py::INVARIANTS`), what each leg's stores serve at the tree, the
    dashboard and the head-to-head that its ledger lines and archive rows do not say: every data
    root judged once, by one of `JUDGES` processes (`served_leg.py::judged`), since a root's verdict
    needs no other root's. Under the plan, an invariant none of whose legs the store holds is found
    too, named: it held vacuously."""
    found: dict[str, list[str]] = {rule.__name__: [] for rule, _ in INVARIANTS}
    # The longest reads first, so none starts as the rest end.
    roots = sorted(legs.roots(), key=_bytes, reverse=True)
    with ProcessPoolExecutor(JUDGES, get_context("spawn"), complete_registries) as judges:
        for wrong in judges.map(judged, roots):
            for name, said in wrong.items():
                found[name] += said
    held = {legs.leg_of(root) for root in roots}
    for rule, fed_by in [] if _handed(legs) or legs.windows else INVARIANTS:
        if not held.intersection(fed_by):
            found[rule.__name__].append(f"no stored leg feeds it: the store holds none of {sorted(fed_by)}")
    return found


def _bytes(root: Path) -> int:
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
