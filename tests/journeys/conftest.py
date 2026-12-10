"""The journey tier: each fact judges legs the leg store filed (`offline_run.py::Stored`), the
entries the gate's `offline-run` builds (the full, controlled and walk ones) before this tier runs.
It builds none: an entry the store lacks fails the tier, naming it."""

import asyncio
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import offline_run
import pytest
from last_green import WALK, LastGreen
from world import _tree_digest

from journeys.served_leg import INVARIANTS, ServedLeg
from promptpotter.application.maintenance.landing import entry_root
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


@pytest.fixture(scope="session")
def legs() -> Legs:
    """The entries the default run asks (`offline_run.py::Plan`), as this tree's store holds them.
    Its keys read the optimizers' manifests, so it enters as `offline_run.py::main` does."""
    entry_root()
    tree = LastGreen.of_tree()
    assert tree is not None, "git lists no tree, so no leg has a key to stand under"
    plan = offline_run.planned(tree, offline_run.parser().parse_args([]))
    missing = offline_run.unbuilt(plan.entries())
    assert not missing, f"the store holds no entry for {missing}: `gate.py --only offline-run` builds them"
    homes: dict[str, dict[str, Path]] = {}
    for name, entry in plan.entries().items():
        homes.setdefault(entry.kind, {})[entry.owner if entry.kind == WALK else name] = entry.home
    return Legs(homes)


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
