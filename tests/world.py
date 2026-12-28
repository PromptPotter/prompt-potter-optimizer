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
from collections.abc import AsyncIterator, Callable, Coroutine, Iterator
from contextlib import asynccontextmanager, contextmanager, nullcontext
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from factories import fact_root, installed_family, ledger_records, workspace
from offline_run import DATASET, campaign_config, stand_in_fetch, stated, synthetic_rows, text_templates
from offline_world import NOT_A_KEY, PROVIDER_KEYS, Asked, Router, install_network, refuse_network
from processes import REPO
from pydantic import SecretStr

from promptpotter import connectors
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_cycle, job_act
from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.initialization.mint import CyclePlan, mint, resolve_cycle_plan
from promptpotter.application.initialization.scoring_scope import arm_diagnostic_scoring
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.application.maintenance.landing import complete_registries
from promptpotter.application.runner.entry import run_job
from promptpotter.config.paths import install_datasets_root, long_form
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import FAMILY_FILE, ORIGIN_FILE
from promptpotter.infrastructure.store.io import read_yaml, write_yaml
from promptpotter.shared.plugin_registry import Registry

if TYPE_CHECKING:
    from promptpotter.application.session import Launch, Session
    from promptpotter.domain.bank import Sample
    from promptpotter.domain.records import CycleRecord
    from promptpotter.domain.stop import CycleResult
    from promptpotter.infrastructure.store.stores import Stores


# A child's import path: the repo root first, so the child imports the promptpotter this suite runs.
CHILD_PYTHONPATH = os.pathsep.join(map(str, (REPO, REPO / "tests", REPO / "scripts")))


@dataclass(frozen=True)
class Ran:
    """One campaign the world ran: the session its entry opened and what the cycle returned."""

    session: Session
    result: CycleResult

    @property
    def hop(self) -> CycleHop:
        return self.session.hop


@dataclass(frozen=True)
class Script:
    """What the network answers a campaign with: its config's templates and its rows; each derived
    once a script, however many facts adopt the run it laid."""

    config: CampaignConfig
    rows: int

    @cached_property
    def samples(self) -> list[Sample]:
        return synthetic_rows(self.rows)

    @cached_property
    def templates(self) -> dict[str, Asked]:
        return text_templates(self.config)


@functools.cache
def scripted(rounds: int, rows: int, optimizer: str = "potter") -> Script:
    """One script a shape for the session: every fact running it is answered off the same frozen config."""
    return Script(campaign_config(optimizer, rounds, bench_trigger="at_end"), rows)


@dataclass(frozen=True)
class Shared:
    """A run several facts read: the home it left, what its act returned, and the script it ran on,
    none where its act opened its round through `edges/factories.py::opened_round` on answers it declared."""

    home: Path
    made: Any
    script: Script | None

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
    ran: list[Ran] = field(default_factory=list)
    script: Script | None = None

    def __post_init__(self) -> None:
        installed_family(self.stores)

    @contextmanager
    def family(self) -> Iterator[dict[str, Any]]:
        """The world's dataset family as its install tier holds it, edited as an operator edits a
        definition: written back as the block exits, for every later opening to read."""
        assert self.stores.root.install_datasets_root != install_datasets_root(), "the wheel's tier"
        path = self.stores.root.install_datasets_root / DATASET.split("/")[0] / FAMILY_FILE
        held = read_yaml(path)
        yield held
        write_yaml(path, held)

    def _answer(self, script: Script) -> None:
        """The network answers *script*: every later run of this world, resumes and forks included."""
        self.net.scripted(self.scratch / f"requests-{len(self.ran)}", script.templates, script.samples)
        self.script = script

    def _lay(self, script: Script) -> None:
        """*script* answered, its rows the cut of the definition's source."""
        self._answer(script)
        stand_in_fetch(self.stores, script.samples)

    def adopt(self, shared: Shared) -> World:
        """This fact's own copy of *shared*'s home, read and run on as if this world had run it: the
        copy holds the run's cut, so only the network is laid, by its script or by the fact."""
        # Long forms both sides: an inner cycle's files pass `MAX_PATH` on Windows.
        shutil.copytree(long_form(shared.home), long_form(fact_root().home), dirs_exist_ok=True)
        adopted = World(workspace(), self.net, self.scratch)
        if shared.script is not None:
            adopted._answer(shared.script)
        return adopted

    async def campaign(
        self,
        optimizer: str = "potter",
        *,
        rounds: int = 1,
        rows: int = 24,
        step_rounds: int | None = None,
        budget: Budget | None = None,
    ) -> Ran:
        """A fresh campaign of *optimizer* over *rows* synthetic rows, run through the real entry;
        *step_rounds* pauses it at that round's boundary, as `--step` does, and *budget* cuts it."""
        self._lay(script := scripted(rounds, rows, optimizer))
        session, result = await run_campaign(
            DATASET,
            stated(script.config),
            stores=self.stores,
            readout_sink=lambda _line: None,
            budget=budget or Budget(),
            step_rounds=step_rounds,
            mode=RunMode(),
        )
        return self._ran(session, result)

    async def minted(self, rows: int = 24) -> CycleHop:
        """A fresh potter campaign minted as `run_campaign` mints it (`initialization/mint.py::mint`),
        no round run and no job admitted: its root cycle, for a fact reading what a mint writes."""
        self._lay(script := scripted(0, rows))
        async with init_services(offered_dataset(self.stores, DATASET), stores=self.stores) as session:
            assert session.dataset is not None, "a dataset session resolved its dataset"
            layers = ConfigLayers.of(self.stores.root, session.dataset, stated(script.config))
            laid, config = laid_session(session, layers)
            (running,) = await minted_now(laid, config)
        return running.hop

    async def resume(self, hop: CycleHop, *, step_rounds: int | None = None) -> Ran:
        """The cycle at *hop*, resumed through the same entry: paused at *step_rounds*' boundary as
        `resume --step` does."""
        session, result = await run_campaign(
            hop,
            stores=self.stores,
            readout_sink=lambda _line: None,
            budget=Budget(),
            step_rounds=step_rounds,
            mode=RunMode(),
        )
        return self._ran(session, result)

    async def fork(self, hop: CycleHop, round_num: int, **asked: Any) -> Ran:
        """A fork of *hop* at *round_num* through the `fork_cycle` command door, run inline."""
        payload = ForkCyclePayload(address=hop.address, round=round_num, **asked)
        dispatched = await CommandDispatcher(self.stores).answer(
            fork_cycle, CommandCall(payload, door=Door.TERMINAL, here=True)
        )
        (launch,) = dispatched.result.launches
        session, result = await run_job(launch.job_id, self.stores, job_act())
        return self._ran(session, result)

    def _ran(self, session: Session, result: CycleResult) -> Ran:
        ran = Ran(session, result)
        self.ran.append(ran)
        return ran

    def ledger(self, hop: CycleHop) -> CycleEventLog:
        return CycleEventLog.open(CycleDir(self.stores.campaigns.cycle_dir(hop)))

    def records(self, hop: CycleHop) -> list[CycleRecord]:
        return ledger_records(self.ledger(hop))

    @asynccontextmanager
    async def opened(self, rows: int = 24, *, connector: Connector | None = None) -> AsyncIterator[Session]:
        """A session on the world's dataset as every door opens one, scoring as a pass outside a
        run does (`scoring_scope.py::open_diagnostic`); its client closes as the block exits.
        *connector* serves the dataset as a plugin's does: registered (`serving`), named by its
        family (`served_by`)."""
        self._answer(script := scripted(0, rows))
        with self.served_by(connector) if connector is not None else nullcontext():
            stand_in_fetch(self.stores, script.samples)
            async with init_services(offered_dataset(self.stores, DATASET), stores=self.stores) as session:
                laid, config = laid_session(session, ConfigLayers.stating(self.stores.root, stated(script.config)))
                (minted,) = await minted_now(laid, config)
                with arm_diagnostic_scoring(minted):
                    yield minted

    @contextmanager
    def served_by(self, connector: Connector) -> Iterator[None]:
        """The world's dataset served by *connector* as a plugin's is, for the block: registered
        (`serving`), named by its family, which then lays no node and ships no origin where the graph
        is the connector's own; an in-process one declares the world's graph
        (`pipeline_declaration=world.net.backend.declared`)."""
        with pytest.MonkeyPatch.context() as mp:
            serving(mp, connector)
            graph = (connector.pipeline_declaration or self.net.backend.declared)(self.stores, None)["nodes"]
            with self.family() as held:
                declared = held["pipeline"]["nodes"]
                if graph.keys() != declared.keys():
                    # A node the family never declared runs on the family's task model.
                    owned = {"config": {"model": declared["llm_only"]["config"]["model"]}}
                    held["pipeline"]["nodes"] = {n: declared.get(n, owned) for n in graph}
                    origin = self.stores.root.install_datasets_root / DATASET / ORIGIN_FILE
                    origin.unlink()
                held["pipeline"]["connector"] = connector.name
            yield


def serving(mp: pytest.MonkeyPatch, *added: Connector) -> None:
    """*added* in the connector table beside the built-ins, as a plugin registers one, for *mp*'s
    span: the one table every module imported reads them, completed on them, so a connector its
    checks refuse raises here."""
    complete_registries()
    held = connectors.CONNECTORS
    members = [*connectors._builtins()]
    built_in = {c.name for _, c in members if isinstance(c, Connector)}
    members += [(c.name, c) for c in added if c.name not in built_in]
    table = Registry(held.group, members.copy, connectors._validate)
    table.complete(*held._above)
    mp.setitem(held.__dict__, "_loaded", table._loaded)
    complete_registries()


def shared_run[T](
    factory: pytest.TempPathFactory, act: Callable[[World], Coroutine[Any, Any, T]], *, on: Shared | None = None
) -> Shared:
    """*act* run once on a world at its own home, for a module- or session-scoped fixture: each fact
    reading it takes its own copy (`World.adopt`), so no fact reads what another left. *on* starts
    it from a copy of that shared run, so a run several fixtures build on is run once."""
    home = factory.mktemp("shared") / "home"
    if on is not None:
        shutil.copytree(long_form(on.home), long_form(home))
    refused: set[str] = set()
    unrefuse = refuse_network(refused)
    try:
        with pytest.MonkeyPatch.context() as mp:
            mp.setenv("PROMPTPOTTER_HOME", str(home))
            with offline_network(mp) as net, scoped(account=workspace()):
                ran = World(workspace(), net, home.parent / "world")
                if on is not None and on.script is not None:
                    ran._answer(on.script)
                made = asyncio.run(act(ran))
    finally:
        unrefuse()
    assert not refused, f"a shared run sent what the world does not answer: {refused}"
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


async def minted_now(session: Launch, config: CampaignConfig) -> list[Session]:
    """An optimize run's plan minted as a fresh launch's door mints it, no job admitted."""
    plan = resolve_cycle_plan(session, config, Optimize(), session.bank.samples)
    return await minted_plans([plan])


async def minted_plans(
    plans: list[CyclePlan], *, adopting: str | None = None, campaign_id: str | None = None
) -> list[Session]:
    """*plans* through `initialization/mint.py::mint`, each as it lands, no job admitted."""
    minting = mint(plans, adopting=adopting, campaign_id=campaign_id)
    return [cycle async for cycle in minting]


def mint_now(plans: list[CyclePlan], *, campaign_id: str | None = None) -> list[Session]:
    """`minted_plans` for a fact outside any loop."""
    return asyncio.run(minted_plans(plans, campaign_id=campaign_id))
