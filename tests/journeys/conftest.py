"""The journey tier: each fact judges legs the leg store filed (`leg_store.py::Stored`), the
entries the gate's `offline-run` builds (the full, controlled and walk ones) before this tier runs,
or the straight entries a run hands it by path (`--entry NAME=HOME`).
It builds none: an entry the store lacks fails the tier, naming it."""

import asyncio
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

import pytest
from last_green import STRAIGHT
from leg_store import EntriesAsked, where, workspace_of
from world import _tree_digest

from journeys.served_leg import INVARIANTS, ServedLeg
from promptpotter.config.paths import INSTALL_CACHE_DIR
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.identity import default_identity


@dataclass(frozen=True)
class Legs:
    """The store's entries as the gate's checks ask for them, by kind, then workspace: each a home
    laid out as one run lays its legs (`<home>/<workspace>/<leg>/`)."""

    homes: dict[str, dict[str, Path]]

    def __call__(self, optimizer: str, leg: str = "", *, kind: str = "full") -> Path:
        """*optimizer*'s leg *leg* (its straight run's, `""`): a fact reading a sibling names it here,
        so a leg its entry lacks fails the fact."""
        at = self.homes[kind][optimizer] / optimizer / leg
        assert at.is_dir(), f"{at}: the store filed an entry without this leg"
        return at

    def names(self, kind: str = "full") -> list[str]:
        return list(self.homes[kind])

    def roots(self) -> Iterator[Path]:
        """Every data root a leg's process ran in (`offline_run.py::data_root`), an interrupted
        launch's as `new` left it included; an L4 leg nested in a walk runs in potter's."""
        for entries in self.homes.values():
            for name, home in entries.items():
                for depth in ("", "*/", "*/*/"):
                    yield from sorted(d for d in (home / name).glob(f"{depth}data") if (d / "projects").is_dir())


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


def legs_over(handed: Sequence[str]) -> Legs:
    """The legs a journey judges. Over the entries *handed* (`--entry NAME=HOME`), those homes alone,
    each a straight entry's, and no plan is read: a check that built one entry of its own names it
    (`gatehouse/optimizer_plugin.py`). None handed: the entries the default run asks
    (`leg_store.py::Plan`), as this tree's store holds them, and one the store lacks fails the tier,
    naming it (`leg_store.py::where`)."""
    homes: dict[str, dict[str, Path]] = {}
    for name, _, home in (entry.partition("=") for entry in handed):
        homes.setdefault(STRAIGHT, {})[name] = Path(home)
    if not handed:
        for name, entry in where(EntriesAsked()).items():
            homes.setdefault(entry.kind, {})[workspace_of(name, entry).name] = entry.home
    return Legs(homes)


@pytest.fixture(scope="session")
def legs(request: pytest.FixtureRequest) -> Legs:
    return legs_over(request.config.getoption("entry"))


@pytest.fixture(scope="session")
def otherwise_than_filed(legs: Legs) -> dict[str, list[str]]:
    """Per invariant (`served_leg.py::INVARIANTS`), what each leg's stores serve at the tree, the
    dashboard and the head-to-head that its ledger lines and archive rows do not say: every data
    root read once, in place, as its process's stores read it (~60 s once, none a fact)."""
    found: dict[str, list[str]] = {rule.__name__: [] for rule in INVARIANTS}
    for root in legs.roots():
        before = _records(root)
        with pytest.MonkeyPatch.context() as home:
            home.setenv("PROMPTPOTTER_HOME", str(root))
            leg = asyncio.run(ServedLeg.read(build_stores(default_identity(), root=Root.from_env())))
        after = _records(root)
        moved = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
        assert not moved, f"{root}: a read in place wrote its records: {sorted(moved)[:5]}"
        for rule in INVARIANTS:
            found[rule.__name__] += [f"{root}: {said}" for said in rule(leg)]
    return found


def _records(root: Path) -> dict[str, tuple[int, int]]:
    """Each file under *root* but its cache (`paths.py::INSTALL_CACHE_DIR`), whose fold checkpoints
    name each file by its inode, so a store entry's copied root folds them afresh on its first read."""
    return {k: v for k, v in _tree_digest(root).items() if not k.startswith(f"{INSTALL_CACHE_DIR}/")}
