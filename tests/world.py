"""The edge tier's one world: a fact's stores at its own data root, every network edge answered
by `scripts/offline_world.py`, and campaigns minted and run through the real entry
(`embedded_run.py::run_campaign`) on the offline run's script (`scripts/offline_run.py`). A fact
reads what a run left through the doors that serve it; it never seats a cycle by hand.

The `world` fixture (`conftest.py`) builds one per fact and releases it at teardown; a run several
facts read is run once (`shared_run`) and each fact reads its own copy (`World.adopt`)."""

import asyncio
import contextvars
import os
import shutil
import sys
import threading
import time
from collections.abc import AsyncIterator, Callable, Coroutine, Iterator
from contextlib import asynccontextmanager, contextmanager, nullcontext
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from factories import fact_root, installed_family, ledger_records, workspace
from offline_run import DATASET, campaign_config, stand_in_fetch, stated, synthetic_rows, text_templates
from offline_world import NOT_A_KEY, PROVIDER_KEYS, Asked, Router, install_network, refuse_network
from offline_world import child as child_line
from processes import REPO
from pydantic import SecretStr

from promptpotter import connectors
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_cycle, job_act
from promptpotter.application.datasets.authored import ConfigLayers, runnable_definition
from promptpotter.application.embedded_run import run_campaign, run_head_to_head
from promptpotter.application.initialization.mint import CyclePlan, mint, resolve_cycle_plan
from promptpotter.application.initialization.scoring_scope import arm_diagnostic_scoring
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.application.maintenance.landing import complete_registries
from promptpotter.application.optimizer_manifest import manifest_file, running_prompt, select_optimizer
from promptpotter.application.runner.entry import run_job
from promptpotter.config.paths import install_datasets_root, long_form
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    ArmRequest,
    ForkCyclePayload,
    HeadToHeadRequest,
    PauseCyclePayload,
    SubmitArmsPayload,
    SubmittedArm,
)
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.draft_edit import CampaignLayer, OptimizationOverrides
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.pipeline_manifest import prompt_key
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import ANSWER_AS_TEXT, SCHEMA_TOGGLE_PARAM
from promptpotter.domain.run_mode import OnDivergence, RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import FAMILY_FILE, ORIGIN_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import read_yaml, rung_until, write_yaml
from promptpotter.infrastructure.store.stores import inner_tree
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
    """What the network answers a campaign with: its config's templates, its rows, their hardness;
    each derived once a script, however many facts adopt the run it laid."""

    config: CampaignConfig
    rows: int
    hardness: int
    cell_usd: float = 0.0

    @cached_property
    def samples(self) -> list[Sample]:
        return synthetic_rows(self.rows)

    @cached_property
    def templates(self) -> dict[str, Asked]:
        return text_templates(self.config)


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


# A run killed as its first cell is asked (`World.vanished`): the parent reads "parked", then kills it.
_VANISHING = """
import asyncio, sys, tempfile
from pathlib import Path
from offline_run import campaign_config, synthetic_rows, text_templates
from factories import workspace
from promptpotter.shared.identity import default_identity
from promptpotter.application.embedded_run import run_campaign
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget

async def park():
    # Bytes, as `spawning.tell_spawner` says it: a text stdout says "parked\\r\\n" on Windows.
    sys.stdout.buffer.write(b"parked\\n")
    sys.stdout.buffer.flush()
    await asyncio.Event().wait()

world.scripted(
    Path(tempfile.mkdtemp()),
    text_templates(campaign_config("potter", 1, bench_trigger="at_end")),
    synthetic_rows(int(sys.argv[3])),
)
world.backend.before_answer = park
hop = CycleHop(campaign_id=sys.argv[1], cycle_id=sys.argv[2])
asyncio.run(
    run_campaign(
        hop,
        stores=workspace(default_identity(tenant_id=sys.argv[4])),
        readout_sink=lambda _line: None, budget=Budget(), mode=RunMode()
    )
)
"""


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
        assert self.stores.install_datasets_root != install_datasets_root(), "the wheel's tier"
        path = self.stores.install_datasets_root / DATASET.split("/")[0] / FAMILY_FILE
        held = read_yaml(path)
        yield held
        write_yaml(path, held)

    def _answer(self, script: Script) -> None:
        """The network answers *script*: every later run of this world, resumes and forks included."""
        self.net.scripted(
            self.scratch / f"requests-{len(self.ran)}",
            script.templates,
            script.samples,
            hardness=script.hardness,
            cell_usd=script.cell_usd,
        )
        self.script = script

    def _lay(self, script: Script) -> None:
        """*script* answered, its rows the cut of the definition's source."""
        self._answer(script)
        stand_in_fetch(self.stores, script.samples)

    def adopt(self, shared: Shared) -> World:
        """This fact's own copy of *shared*'s home, read and run on as if this world had run it: the
        copy holds the run's cut, so only the network is laid, by its script or by the fact."""
        # Long forms both sides: a fold checkpoint under an inner cycle's mirror passes `MAX_PATH` on Windows.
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
        rows: int = 40,
        step_rounds: int | None = None,
        knobs: dict[str, dict[str, Any]] | None = None,
        hardness: int = 0,
        origin_gate: str | None = None,
        panel_gate: str | None = None,
        down: bool = False,
        formless: bool = False,
        budget: Budget | None = None,
        cell_usd: float = 0.0,
        inside: CycleHop | None = None,
        program: object | None = None,
    ) -> Ran:
        """A fresh campaign of *optimizer* over *rows* synthetic rows, run through the real entry (in the inner tree
        *inside* owns, if named, as an L4 cell's inner campaign is filed);
        *step_rounds* pauses it at that round's boundary, as `--step` does; *origin_gate* gates
        its origin, *panel_gate* its rounds' panels, and *down* has the backend refuse every cell, as the `--gated` leg launches; *formless* asks each cell in text and has half of them bury their answer out of the reply form. *cell_usd* is the cost each cell reports, which *budget*
        cuts a round by. *program* is the host's, handed to an in-process connector's cells (`served_by`)."""
        config = campaign_config(optimizer, rounds, bench_trigger="at_end", knobs=knobs)
        if formless:
            # A reply asked in one JSON slot is in form wherever the slot came back.
            in_text = {"llm_only": NodeCall.model_validate({SCHEMA_TOGGLE_PARAM: ANSWER_AS_TEXT})}
            config = config.model_copy(update={"pipeline_overlay": {**config.pipeline_overlay, **in_text}})
        gates = {
            gate: mode for gate, mode in (("origin_gate", origin_gate), ("panel_gate", panel_gate)) if mode is not None
        }
        if gates:
            gated = config.optimization.model_copy(update=gates)
            config = config.model_copy(update={"optimization": gated})
        self._lay(Script(config, rows, hardness, cell_usd))
        self.net.backend.down, self.net.backend.formless = down, formless
        session, result = await run_campaign(
            DATASET,
            stated(config),
            stores=self.stores if inside is None else inner_tree(self.stores, (inside,)),
            readout_sink=lambda _line: None,
            budget=budget or Budget(),
            step_rounds=step_rounds,
            mode=RunMode(),
            program=program,
        )
        return self._ran(session, result)

    @asynccontextmanager
    async def walking(self, until: RunPhase = RunPhase.RUNNING, *, rows: int = 40) -> AsyncIterator[CycleHop]:
        """A minted campaign's run walking in a thread of its own, its hop yielded once the run's own
        ledger reads *until*. RUNNING parks the run before its first cell is answered
        (`FakeBackend.before_answer`); GATE is where the run parks itself, at its arms hold
        (`arm_gate: review`). Leaving the block lets the run end."""
        assert until in (RunPhase.RUNNING, RunPhase.GATE), until
        config = campaign_config("potter", 1, bench_trigger="at_end")
        if until is RunPhase.GATE:
            held = config.optimization.model_copy(update={"arm_gate": "review"})
            config = config.model_copy(update={"optimization": held})
        self._lay(Script(config, rows, 0))
        loop, parked, released = asyncio.get_running_loop(), asyncio.Event(), threading.Event()

        async def park() -> None:
            loop.call_soon_threadsafe(parked.set)
            await asyncio.to_thread(released.wait)

        async def read() -> None:
            if until is RunPhase.RUNNING:
                await parked.wait()
            else:
                state = self.stores.campaigns.run_state
                await rung_until(lambda: state(hop).run_phase is until or None, self.stores.campaigns.ledger(hop))

        hop = await self.minted(rows, config=config)
        if until is RunPhase.RUNNING:
            self.net.backend.before_answer = park
        run = loop.run_in_executor(
            None,
            contextvars.copy_context().run,
            asyncio.run,
            run_campaign(hop, stores=self.stores, readout_sink=lambda _line: None, budget=Budget(), mode=RunMode()),
        )
        reading = asyncio.ensure_future(read())
        try:
            first: set[asyncio.Future[Any]] = {reading, run}
            await asyncio.wait(first, return_when=asyncio.FIRST_COMPLETED)
            assert reading.done(), f"the run ended before it read {until}"
            yield hop
        finally:
            reading.cancel()
            self.net.backend.before_answer = None
            released.set()
            if until is RunPhase.GATE:
                # A pause ends a hold resumably (`arm_gate`'s own words).
                await CommandDispatcher(self.stores).dispatch(
                    CommandCall(
                        PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id), door=Door.TERMINAL
                    )
                )
            await run

    @asynccontextmanager
    async def vanished(self, rows: int = 40) -> AsyncIterator[CycleHop]:
        """A minted run walked in a child process of its own (`offline_world.py::child`), its hop
        yielded while the child holds it parked as its first cell is asked. Leaving the block kills
        the child: its cycle says RUNNING and no producer holds it."""
        hop = await self.minted(rows, config=campaign_config("potter", 1, bench_trigger="at_end"))
        child = await asyncio.create_subprocess_exec(
            *child_line(_VANISHING, hop.campaign_id, hop.cycle_id, str(rows), self.stores.identity.tenant_id),
            stdout=asyncio.subprocess.PIPE,
            stderr=(said := (self.scratch / f"vanished-{hop.cycle_id}.err").open("w")),
            env={
                **os.environ,
                "PYTHONPATH": CHILD_PYTHONPATH,
                "BOX_KEY_FILE": settings.BOX_KEY_FILE,
                "PROMPTPOTTER_ENV_FILE": str(self.scratch / ".env"),
            },
        )
        assert child.stdout is not None
        try:
            assert await child.stdout.readline() == b"parked\n", (
                f"the child run ended before its cell; its stderr is {said.name}"
            )
            yield hop
        finally:
            if child.returncode is None:
                child.kill()
            await child.wait()
            said.close()
            # Windows releases a killed process's token when it gets to it, after its exit reads;
            # elsewhere the exit is the release, and a hold that outlives it fails at once.
            deadline = time.monotonic() + (5 if sys.platform == "win32" else 0)
            while await asyncio.to_thread(self.stores.campaigns.holder, hop) is not None:
                assert time.monotonic() < deadline, "the killed run's hold outlived it"
                await asyncio.sleep(0.01)

    async def minted(self, rows: int = 40, *, config: CampaignConfig | None = None) -> CycleHop:
        """A fresh potter campaign minted as `run_campaign` mints it (`initialization/mint.py::mint`),
        no round run and no job admitted: its root cycle, for a fact reading what a mint writes."""
        config = config or campaign_config("potter", 0, bench_trigger="at_end")
        self._lay(Script(config, rows, 0))
        async with init_services(
            runnable_definition(resolve_dataset(self.stores, DATASET)), stores=self.stores
        ) as session:
            assert session.dataset is not None, "a dataset session resolved its dataset"
            laid, config = laid_session(session, ConfigLayers.of(session.dataset, stated(config)))
            (running,) = await minted_now(laid, config)
        return running.hop

    async def authored(self, arms: list[SubmittedArm], answers: Callable[[str, str], bool], *, rows: int = 40) -> Ran:
        """A one-round potter campaign whose round holds for its arms (`arm_gate: author`), answered
        with *arms* through the command door once its own ledger reads the hold, then run to its end;
        the backend *answers* each cell right where it says (`FakeBackend.answers`)."""
        config = campaign_config("potter", 1, bench_trigger="at_end")
        config = config.model_copy(
            update={"optimization": config.optimization.model_copy(update={"arm_gate": "author"})}
        )
        hop = await self.minted(rows, config=config)
        self.net.backend.answers = answers
        run = asyncio.ensure_future(
            run_campaign(hop, stores=self.stores, readout_sink=lambda _line: None, budget=Budget(), mode=RunMode())
        )
        state = self.stores.campaigns.run_state
        held = asyncio.ensure_future(
            rung_until(lambda: state(hop).run_phase is RunPhase.GATE or None, self.stores.campaigns.ledger(hop))
        )
        await asyncio.wait({run, held}, return_when=asyncio.FIRST_COMPLETED)
        held.cancel()
        assert not run.done(), "the run ended before it held for its arms"
        payload = SubmitArmsPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, arms=arms)
        await CommandDispatcher(self.stores).dispatch(CommandCall(payload, "arms-at-the-hold", door=Door.HOST))
        return self._ran(*await run)

    async def resume(
        self,
        hop: CycleHop,
        *,
        from_round: int | None = None,
        on_divergence: OnDivergence = OnDivergence.HALT,
        step_rounds: int | None = None,
        program: object | None = None,
    ) -> Ran:
        """The cycle at *hop*, resumed through the same entry: rewound to *from_round* when named,
        paused at *step_rounds*' boundary as `resume --step` does, its cells handed *program*."""
        session, result = await run_campaign(
            hop,
            stores=self.stores,
            readout_sink=lambda _line: None,
            budget=Budget(),
            step_rounds=step_rounds,
            mode=RunMode(from_round=from_round, on_divergence=on_divergence),
            program=program,
        )
        return self._ran(session, result)

    async def fork(self, hop: CycleHop, round_num: int, *, door: Door = Door.TERMINAL, **asked: Any) -> Ran:
        """A fork of *hop* at *round_num* through the `fork_cycle` command door, filed at *door*, run inline."""
        payload = ForkCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, round=round_num, **asked)
        dispatched = await CommandDispatcher(self.stores).answer(fork_cycle, CommandCall(payload, door=door, here=True))
        (launch,) = dispatched.result.launches
        session, result = await run_job(launch.job_id, self.stores, job_act())
        return self._ran(session, result)

    def edit_proposer(self) -> None:
        """The proposer's template edited in this home's shadow of its manifest, as an operator's
        edit lands (`optimizer_manifest.py::manifest_file`): a resume after it diverges."""
        assert self.script is not None, "a proposer is edited under a campaign's script"
        root = fact_root()
        selected = select_optimizer(self.script.config.optimization, root)
        node_config = selected.node_config(selected.proposer)
        key = prompt_key(node_config)
        held = running_prompt(selected.proposer, node_config, selected.manifest)
        for directory in selected.directories:
            authored = yaml.safe_load(manifest_file(root, directory).read_text("utf-8"))
            if key in (authored.get("resolved_prompts") or {}):
                break
        else:
            raise AssertionError(f"no manifest of {selected.name!r} holds {key!r}")
        # Appended, so the network still knows the node by its template's opening.
        authored["resolved_prompts"][key]["problem_description"] = f"{held.problem_description}\n\nEdited on resume."
        shadow = root.home / "optimizers" / directory.name / "pipeline.yaml"
        shadow.parent.mkdir(parents=True, exist_ok=True)
        shadow.write_text(yaml.safe_dump(authored, sort_keys=False, allow_unicode=True), "utf-8")
        assert manifest_file(root, directory) == shadow, "the manifest shadow is not read"

    def _ran(self, session: Session, result: CycleResult) -> Ran:
        ran = Ran(session, result)
        self.ran.append(ran)
        return ran

    def ledger(self, hop: CycleHop) -> CycleEventLog:
        return CycleEventLog.open(CycleDir(self.stores.campaigns.cycle_dir(hop)))

    def records(self, hop: CycleHop) -> list[CycleRecord]:
        return ledger_records(self.ledger(hop))

    async def head_to_head(self, arms: dict[str, str], h2h_id: str, *, rounds: int = 1, rows: int = 40) -> list[Ran]:
        """Arms of one head-to-head, minted in one act through the real entry
        (`embedded_run.py::run_head_to_head`): *arms* maps each arm's key to its optimizer, each
        laying its optimizer and node knobs over the first's declaration, as `head-to-head` does."""
        configs = {key: campaign_config(name, rounds, bench_trigger="at_end") for key, name in arms.items()}
        first = next(iter(configs.values()))
        script = Script(first, rows, 0)
        stand_in_fetch(self.stores, script.samples)
        templates = {n: t for c in configs.values() for n, t in text_templates(c).items()}
        self.net.scripted(self.scratch / f"requests-{len(self.ran)}", templates, script.samples)
        self.script = script
        sent = {key: c.model_dump(mode="json", exclude_unset=True) for key, c in configs.items()}
        request = HeadToHeadRequest(
            head_to_head_id=h2h_id,
            arms=[
                ArmRequest(
                    arm_key=key,
                    optimization=OptimizationOverrides.model_validate(
                        {"optimizer": arms[key], "nodes": sent[key]["optimization"].get("nodes", {})}
                    ),
                )
                for key in arms
            ],
        )
        # What every arm shares: the first's declaration less what each arm lays over it.
        shared = sent[next(iter(arms))]
        for knob in ("optimizer", "nodes"):
            shared["optimization"].pop(knob, None)
        ran = await run_head_to_head(
            DATASET, CampaignLayer.model_validate(shared), request, stores=self.stores, readout_sink=lambda _line: None
        )
        return [self._ran(session, result) for _, session, result in ran]

    @asynccontextmanager
    async def opened(self, rows: int = 40, *, connector: Connector | None = None) -> AsyncIterator[Session]:
        """A session on the world's dataset as every door opens one, scoring as a pass outside a
        run does (`scoring_scope.py::open_diagnostic`); its client closes as the block exits.
        *connector* serves the dataset as a plugin's does: registered (`serving`), named by its
        family (`served_by`)."""
        config = campaign_config("potter", 1, bench_trigger="at_end")
        script = Script(config, rows, 0)
        self._answer(script)
        with self.served_by(connector) if connector is not None else nullcontext():
            stand_in_fetch(self.stores, script.samples)
            async with init_services(
                runnable_definition(resolve_dataset(self.stores, DATASET)), stores=self.stores
            ) as session:
                laid, config = laid_session(session, ConfigLayers.stating(stated(config)))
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
                    origin = self.stores.install_datasets_root / DATASET / ORIGIN_FILE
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
