"""The edge tier's one world: a fact's stores at its own data root, every network edge answered
by `scripts/offline_world.py`, and campaigns minted and run through the real entry
(`embedded_run.py::run_campaign`) on the offline run's script (`scripts/offline_run.py`). A fact
reads what a run left through the doors that serve it; it never seats a cycle by hand.

The `world` fixture (`conftest.py`) builds one per fact and releases it at teardown; a run several
facts read is run once (`shared_run`) and each fact reads its own copy (`World.adopt`)."""

import asyncio
import functools
import os
import shutil
from collections.abc import Callable, Coroutine, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from factories import fact_root, installed_family, workspace
from offline_run import DATASET, campaign_config, stand_in_fetch, stated, synthetic_rows, text_templates
from offline_world import NOT_A_KEY, PROVIDER_KEYS, Asked, Router, install_network, refuse_network
from processes import REPO
from pydantic import SecretStr

from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.initialization.mint import mint, resolve_cycle_plan
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.config.paths import long_form
from promptpotter.config.settings import settings
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped

if TYPE_CHECKING:
    from promptpotter.application.session import Launch, Session
    from promptpotter.domain.bank import Sample
    from promptpotter.infrastructure.store.stores import Stores


# A child's import path: the repo root first, so the child imports the promptpotter this suite runs.
CHILD_PYTHONPATH = os.pathsep.join(map(str, (REPO, REPO / "tests", REPO / "scripts")))


@dataclass(frozen=True)
class Script:
    """What the network answers a campaign with: its config's templates and its rows; each derived
    once a script, however many facts adopt the run it laid."""

    config: CampaignConfig

    @cached_property
    def samples(self) -> list[Sample]:
        return synthetic_rows(24)

    @cached_property
    def templates(self) -> dict[str, Asked]:
        return text_templates(self.config)


@functools.cache
def scripted(rounds: int) -> Script:
    """One script a shape for the session: every fact running it is answered off the same frozen config."""
    return Script(campaign_config("potter", rounds))


@dataclass(frozen=True)
class Shared:
    """A run several facts read: the home it left, what its act returned, and the script it ran on."""

    home: Path
    made: Any
    script: Script

    @contextmanager
    def reading(self) -> Iterator[Stores]:
        """Its home as the data root, for a fact or fixture reading what it left in place, never a
        copy: an inner tree is a workspace of the data root its outer cycle ran under. A read that
        wrote fails at its exit, since every later reader shares the home."""
        before = _tree_digest(self.home)
        with pytest.MonkeyPatch.context() as home:
            home.setenv("PROMPTPOTTER_HOME", str(self.home))
            yield workspace()
        after = _tree_digest(self.home)
        moved = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
        assert not moved, f"a read in place wrote its shared home: {sorted(moved)[:5]}"


def _tree_digest(root: Path) -> dict[str, tuple[int, int]]:
    """Each file under *root*, to its size and write time: a write moves one, a rewrite of the same
    bytes included. Never its bytes, since a lock this process holds (its producer token,
    `producer_lock.py::this_producer`) refuses a read on Windows."""
    return {
        p.relative_to(root).as_posix(): ((st := p.stat()).st_size, st.st_mtime_ns)
        for p in root.rglob("*")
        if p.is_file()
    }


@dataclass
class World:
    stores: Stores
    net: Router
    scratch: Path
    script: Script | None = None

    def __post_init__(self) -> None:
        installed_family(self.stores)

    def _answer(self, script: Script) -> None:
        """The network answers *script*: every later run of this world."""
        self.net.scripted(self.scratch / "requests", script.templates, script.samples)
        self.script = script

    def _lay(self, script: Script) -> None:
        """*script* answered, its rows the cut of the definition's source."""
        self._answer(script)
        stand_in_fetch(self.stores, script.samples)

    def adopt(self, shared: Shared) -> World:
        """This fact's own copy of *shared*'s home, read and run on as if this world had run it: the
        copy holds the run's cut, so only the network is laid."""
        # Long forms both sides: an inner cycle's files pass `MAX_PATH` on Windows.
        shutil.copytree(long_form(shared.home), long_form(fact_root().home), dirs_exist_ok=True)
        adopted = World(workspace(), self.net, self.scratch)
        adopted._answer(shared.script)
        return adopted

    async def campaign(self) -> CycleHop:
        """A fresh potter campaign of one round over 24 synthetic rows, run through the real entry."""
        self._lay(script := scripted(1))
        session, _ = await run_campaign(
            DATASET,
            stated(script.config),
            stores=self.stores,
            readout_sink=lambda _line: None,
            budget=Budget(),
            step_rounds=None,
            mode=RunMode(),
        )
        return session.hop

    async def minted(self) -> CycleHop:
        """A fresh potter campaign minted as `run_campaign` mints it (`initialization/mint.py::mint`),
        no round run and no job admitted: its root cycle, for a fact reading what a mint writes."""
        self._lay(script := scripted(0))
        async with init_services(offered_dataset(self.stores, DATASET), stores=self.stores) as session:
            assert session.dataset is not None, "a dataset session resolved its dataset"
            layers = ConfigLayers(session.dataset.campaign_layers, stated(script.config).stated)
            laid, config = laid_session(session, layers)
            running = await minted_now(laid, config)
        return running.hop

    def ledger(self, hop: CycleHop) -> CycleEventLog:
        return CycleEventLog.open(CycleDir(self.stores.campaigns.cycle_dir(hop)))


def shared_run[T](factory: pytest.TempPathFactory, act: Callable[[World], Coroutine[Any, Any, T]]) -> Shared:
    """*act* run once on a world at its own home, for a module- or session-scoped fixture: each fact
    reading it takes its own copy (`World.adopt`), so no fact reads what another left."""
    home = factory.mktemp("shared") / "home"
    refused: set[str] = set()
    unrefuse = refuse_network(refused)
    try:
        with pytest.MonkeyPatch.context() as mp:
            mp.setenv("PROMPTPOTTER_HOME", str(home))
            with offline_network(mp) as net, scoped(account=workspace()):
                ran = World(workspace(), net, home.parent / "world")
                made = asyncio.run(act(ran))
    finally:
        unrefuse()
    assert not refused, f"a shared run sent what the world does not answer: {refused}"
    assert ran.script is not None, "a shared run laid no script"
    return Shared(home, made, ran.script)


@contextmanager
def offline_network(monkeypatch: pytest.MonkeyPatch) -> Iterator[Router]:
    """The account it sends on is the one its caller bound, its pacing its own `Root`'s."""
    for key in PROVIDER_KEYS:
        monkeypatch.setattr(settings, key, SecretStr(NOT_A_KEY))
    world = Router.idle()
    restore = install_network(world)
    try:
        yield world
    finally:
        restore()
    # A refused request reads as a provider error, which a journey can assert past unseen.
    assert not world.unrouted, f"a journey sent what the world does not answer: {world.unrouted}"


async def minted_now(session: Launch, config: CampaignConfig) -> Session:
    """An optimize run's plan minted as a fresh launch's door mints it (`initialization/mint.py::mint`), no job
    admitted."""
    plan = resolve_cycle_plan(session, config, Optimize(), session.bank.samples)
    (minted,) = [cycle async for cycle in mint([plan], adopting=None, campaign_id=None)]
    return minted
