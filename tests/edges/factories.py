"""The edge tier's builders: what several edge files build through a door (a spend book, an opened round, an L4
panel, a held cycle), beside `factories.py`, which keeps the values both tiers build."""

import asyncio
import functools
import selectors
import shutil
import time
import uuid
from collections.abc import AsyncIterator, Callable, Coroutine, Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from dataclasses import replace
from pathlib import Path
from types import EllipsisType, MappingProxyType
from typing import Any

import pytest
from factories import LAUNCHED_DATASET, fake_connector, installed_family, pipeline_schema, priced, prompted, scorer_of
from offline_run import stand_in_fetch, text_templates
from offline_world import Asked, Router

from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import job_act, mint_campaign
from promptpotter.application.datasets.authored import RunnableDefinition, dataset_campaign_block, runnable_definition
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.embedded_run import enter
from promptpotter.application.initialization.mint import run_spec
from promptpotter.application.initialization.open_cycle import close_init, enter_cycle, open_launch
from promptpotter.application.jobs.launcher.admission import spawned_of
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.runner.entry import JobAct, launch_scope, open_line, run_job
from promptpotter.application.runner.loop import enter_round
from promptpotter.application.runner.round import round_context, run_init
from promptpotter.application.scoring.formula.matchers import MATCHERS
from promptpotter.application.session import Launch, Session
from promptpotter.config.paths import install_datasets_root, research_datasets_root
from promptpotter.connectors.protocol import Connector
from promptpotter.connectors.termnorm import CONNECTOR as TERMNORM
from promptpotter.domain.arms import ArmPosition, ArmRole, Proposed
from promptpotter.domain.bank import Sample, sample_key
from promptpotter.domain.campaign import Purpose, RunDeclaration
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_effects import LaunchAnswer
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import MintCampaignPayload
from promptpotter.domain.connector import PROBE_WORKLOAD
from promptpotter.domain.cycle_paths import PROJECTS_DIR, CycleDir, CycleHop, WorkspaceDir
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.job import CampaignLaunch, LaunchMove, PaidCall
from promptpotter.domain.l4.cells import InnerCells
from promptpotter.domain.money_admit import job_hold
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.optimizer_state import StateSlice
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.money import Bill, ChargeLine, Hold, SentPart, TokenUsageRecord
from promptpotter.domain.records.passes import Draw, FoldBasisRecord, SampleScoredRecord
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.records.run_wiring import RunWiringRecord
from promptpotter.domain.round import Round
from promptpotter.domain.run_handles import LaunchClock, Spawner
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.scoring import GradedCell, MeasuredCell, WalkedCell
from promptpotter.domain.spend import Budget, CeilingMeter, HeldBudget, KeySource, TokenUsageKind
from promptpotter.domain.stop import CycleResult
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, FAMILY_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import append_jsonl, read_yaml, write_yaml
from promptpotter.infrastructure.store.layout import inner_tree_dir, tenant_workspace
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.measurement_context import MeasurementRole


class _SpentWaits(selectors.DefaultSelector):
    """A selector that spends a wait on the clock instead of sitting through it."""

    now = 0.0

    def select(self, timeout: float | None = None) -> Any:
        if timeout is None:  # nothing scheduled: only real I/O can wake the loop
            return super().select(None)
        self.now += max(timeout, 0.0)
        return super().select(0)


class _JumpingClockLoop(asyncio.SelectorEventLoop):
    """Its clock jumps to the next timer: sleeps keep their ORDER and cost no wall clock."""

    def __init__(self) -> None:
        self._waits = _SpentWaits()
        super().__init__(self._waits)

    def time(self) -> float:
        return self._waits.now


def jumping_clock[T](main: Coroutine[Any, Any, T]) -> T:
    with asyncio.Runner(loop_factory=_JumpingClockLoop) as runner:
        return runner.run(main)


def on_jumping_clock[**P, T](test: Callable[P, Coroutine[Any, Any, T]]) -> Callable[P, T]:
    @functools.wraps(test)
    def run(*args: P.args, **kwargs: P.kwargs) -> T:
        return jumping_clock(test(*args, **kwargs))

    return run


def spend_book(
    usd_cap: float | None = None,
    *,
    usd_reserve: float | EllipsisType | None = ...,
    meters: CeilingMeter = "bill",
    wall_clock_s: float | None = None,
    metered_on: Path | None = None,
    spawner: SpendBook | None = None,
    kind: TokenUsageKind = "backend",
    **spent: Any,
) -> SpendBook:
    """A run's book on the bound account, its job's hold the reserve (a *spawner*'s run's held
    and nested as production holds it, filed as *kind*); *metered_on* meters a cycle's ledger,
    else what the job's hold drew."""
    spent.setdefault("opened", time.monotonic())
    account = account_stores("a test's book")
    charges = account.charges
    reserve = Budget(usd=usd_cap if usd_reserve is ... else usd_reserve)
    # A job in flight in this process, admitted as `admit_job` admits it: a hold no live job
    # names holds nothing. Asked off any loop, as its gate refuses one.
    with ThreadPoolExecutor(1) as off_loop:
        job = off_loop.submit(_admitted_job, account, reserve, spawner, kind).result()
    book = SpendBook(
        declared=Budget(wall_clock_s=wall_clock_s),
        share=Budget(usd=usd_cap),
        charges=charges,
        hold_id=job,
        headroom=Budget(),
        metered_on=metered_on,
        meters=meters,
        **spent,
    )
    book.enclosing = spawner
    return book


def _admitted_job(account: Stores, reserve: Budget, spawner: SpendBook | None, kind: TokenUsageKind) -> str:
    registry = JobRegistry.attach(account.jobs_dir)
    job = registry.create(
        user_id=str(account.identity.user_id),
        principal_id=str(account.identity.user_id),
        workspace=account.campaigns.workspace,
        hop=None,
        holder=PaidCall("turn"),
    ).job_id
    if spawner is None:
        account.charges.file(job_hold(job, reserve, None))
    else:
        assert spawner.ledger is not None, "a spawner's run bills its ledger"
        spawned = spawned_of(account, Spawner(spawner, kind, None, None, spawner.ledger.path), spawner.charges.money())
        account.charges.file(job_hold(job, Budget(), spawned))
    registry.move(job, LaunchMove.ADMIT)
    return job


def box_workspace(home: Path, tenant: str = "ada") -> WorkspaceDir:
    """*tenant*'s workspace under *home*, for a job of a fact that reads no store: a job runs in no other directory."""
    return tenant_workspace(home / PROJECTS_DIR, tenant)


def claimed(stores: Stores, hop: CycleHop, job_id: str, share: Budget) -> None:
    """*job_id* holding *hop*'s cycle by its claim of it at *share*, as a land files it."""
    stores.charges.file_claim(job_id, stores.campaigns.ledger(hop), share)


def run_holding(stores: Stores, hop: CycleHop, *, started: bool = True) -> str:
    """Minted *hop* held by a *started* run's job walking its loop, in this process, or by one its run has yet to
    START: its claim of the cycle, the one hold of it (`holders.py::holder_of`). The job's id; its release lets the
    cycle go."""
    registry = JobRegistry.attach(stores.jobs_dir)
    job = registry.create(
        user_id=str(stores.identity.user_id),
        principal_id=str(stores.identity.user_id),
        workspace=stores.campaigns.workspace,
        hop=hop,
        holder=CampaignLaunch(dataset_name="d", slot="machine"),
    )
    # Its hold on the account, as admission files it: a claim holds while its job's hold does (`Money.leased`).
    stores.charges.file(job_hold(job.job_id, Budget(), None))
    granted = HeldBudget(admitted=Budget(), standing=Budget(), job_id=job.job_id, step_rounds=None, share=Budget())
    registry.move(job.job_id, LaunchMove.ADMIT, granted=granted)
    if started:
        registry.move(job.job_id, LaunchMove.START)
    claimed(stores, hop, job.job_id, Budget())
    return job.job_id


def backend_client(jobs_dir: Path, **declared: Any) -> BackendClient[Connector]:
    return BackendClient(fake_connector(**declared), endpoint=None, workload=PROBE_WORKLOAD, jobs_dir=jobs_dir)


def archive_row(query: str, *, truth: str = "g", **wire: Any) -> MeasuredCell:
    """An answer to *query*, keyed on its content as a bank keys it; *wire* bends any fact."""
    key = sample_key(query=query, ground_truth=truth, question=None, source_pin=None)
    return MeasuredCell.from_wire({"sample_key": key, "query": query, "ground_truth": truth, **wire})


def sent_call(
    book: ChargeBook,
    ledger: Path,
    cost_usd: float | None = None,
    *,
    kind: TokenUsageKind = "optimizer",
    key_source: KeySource = "host",
    parent: str | None = None,
    **fields: Any,
) -> TokenUsageRecord:
    """One call sent onto *ledger* (under *parent*'s hold), its hold and its bill laid on the
    account's *book* as a settle files them, priced as `priced` prices *fields*' price terms; the
    rest of *fields* bend its ledger line, which is returned for its caller to append."""
    terms = {term: fields.pop(term) for term in ("model", "provider", "rate_priced_usd") if term in fields}
    record: dict[str, Any] = {"node": "l1_generate", "input_tokens": 1, "output_tokens": 0, "arm": None} | fields
    hold_id = uuid.uuid4().hex
    call = Hold(
        hold_id=hold_id,
        on="account",
        parent=parent,
        key_source=key_source,
        bound=Budget(),
        resource=kind,
        node=record["node"],
        ledger=book.held_on(ledger),
    )
    tokens = record["input_tokens"] + record["output_tokens"]
    bill = Bill(
        hold_id=hold_id, part=0, key_source=key_source, price=priced(cost_usd, kind=kind, **terms),
        tokens=tokens,
    )  # fmt: skip
    booked(book, call, bill)
    return TokenUsageRecord(money=SentPart(hold_id=hold_id, part=0, kind=kind), **record)


def booked(book: ChargeBook, *lines: ChargeLine) -> None:
    """*lines* laid on an account's charge book as they stand there, past the verbs that build them."""
    append_jsonl(book.path, *(line.model_dump(mode="json") for line in lines))


def launched_bank(stores: Stores, world: Router, bank: Sequence[Sample]) -> None:
    """`LAUNCHED_DATASET` installed in *stores* on *bank*, the offline *world* answering it."""
    world.backend.truth |= {s.query: s.ground_truth for s in bank}
    # The family walks the graph the world serves (`FakeBackend.nodes`); a node it never declared
    # runs as `llm_only` does, on its connector's route and the family's task model.
    family_file = installed_family(stores) / FAMILY_FILE
    held = read_yaml(family_file)
    declared = held["pipeline"]["nodes"]
    route = TERMNORM.node_templates["llm_only"]["config"]
    owned = {"config": {**route, "model": declared["llm_only"]["config"]["model"]}}
    held["pipeline"]["nodes"] = {n: declared.get(n, owned) for n in world.backend.nodes}
    write_yaml(family_file, held)
    stand_in_fetch(stores, list(bank))


L4_PANEL = "promptpotter-self/mixed"


# Each seat's inner optimizer, narrowed to the fewest cells its run init and two rounds walk.
_SEAT_NODES: dict[str, dict[str, Any]] = {
    "potter": {
        "adaptive_queue": {"config": {"sp_budget_round": 2}},
        "l1_generate": {"config": {"n_variants": 1, "k_max": 0}},
    },
    "capo": {
        "blocks": {"config": {"block_size": 2, "max_blocks": 2}},
        "survival": {"config": {"size": 2}},
        "capo_init": {"config": {"size": 2, "k_max": 0}},
    },
}


def l4_panel(stores: Stores, world: Router, scratch: Path) -> None:
    """`L4_PANEL` installed in *stores*: `promptpotter-self/e2e`'s outer over one potter and one
    CAPO seat, each on a copy of `LAUNCHED_DATASET`'s family selecting its optimizer, the offline
    *world* answering both optimizers' calls (`offline_world.py::ByCallIdentity`)."""
    root = stores.install_datasets_root
    family, leaf = LAUNCHED_DATASET.split("/")
    seats = {name: f"{family}-{name}/{leaf}" for name in _SEAT_NODES}
    templates: dict[str, Asked] = {}
    for name, nodes in _SEAT_NODES.items():
        seat_family = root / seats[name].split("/")[0]
        shutil.copytree(install_datasets_root() / family, seat_family, dirs_exist_ok=True)
        held = read_yaml(seat_family / FAMILY_FILE)
        held["campaign"]["optimization"] = {"optimizer": name, "nodes": nodes}
        write_yaml(seat_family / FAMILY_FILE, held)
        block = dataset_campaign_block(runnable_definition(resolve_dataset(stores, seats[name])))
        templates |= text_templates(CampaignConfig.model_validate(block))
    tier = research_datasets_root()
    assert tier is not None, "a checkout holds the research tier"
    research, outer = tier / "promptpotter-self", root / "promptpotter-self"
    (outer / "mixed").mkdir(parents=True, exist_ok=True)
    shutil.copy(research / "task.md", outer / "task.md")
    # The panel's `inner_nodes` lay potter's over the potter seat alone: no copy narrows it.
    for layer in (FAMILY_FILE, f"e2e/{DEFINITION_FILE}"):
        held = read_yaml(research / layer)
        if layer != FAMILY_FILE:
            held["panel"]["tasks"] = [
                {"kind": "seat", "id": name, "inner_dataset": dataset} for name, dataset in seats.items()
            ]
        write_yaml(outer / layer.replace("e2e/", "mixed/"), held)
    world.answering(scratch, templates)


def declaration_of(session: Launch, config: CampaignConfig, purpose: Purpose) -> RunDeclaration:
    """*config* declared under *purpose*, as a mint numbers an arm."""
    return RunDeclaration(spec=run_spec(session, config, purpose), purpose=purpose)


@asynccontextmanager
async def opened_round(
    stores: Stores,
    world: Router,
    bank: Sequence[Sample],
    *,
    round_num: int = 1,
    optimization: dict[str, Any] | None = None,
    split: dict[str, int] | None = None,
    layer: dict[str, Any] | None = None,
    dataset: str = LAUNCHED_DATASET,
) -> AsyncIterator[RoundContext]:
    """Round *round_num* of a cycle run init opened on *dataset*, as every door opens one: the
    offline *world* answers *bank*'s origin walk and an empty price list, admission holds the
    budget, the mint declares the campaign, unframed, *layer* laid over it. An L4 *dataset*'s
    cells are inner campaigns on `LAUNCHED_DATASET`'s *bank*. Held open inside the launch's scope,
    so the block walks the round on the run's own ledger, book and client; a sync journey runs it
    on `jumping_clock`. Its origin gate is off: a fact's bank may answer none of its cells right."""
    launched_bank(stores, world, bank)
    raw = dict(dataset_campaign_block(runnable_definition(resolve_dataset(stores, dataset))))
    held = raw["optimization"]
    if "optimizer" in (optimization or {}):
        # The template's node overlay is written for the optimizer it selects, and only that one.
        held.pop("nodes", None)
    raw |= {
        "optimization": held | {"budget": {"usd": 1000.0}, "origin_gate": "off"} | (optimization or {}),
        "dataset_split": split or {"bench": 0, "demo": 0},
        "task_framing": "off",
    } | (layer or {})
    call = CommandCall(
        MintCampaignPayload.model_validate({"dataset_name": dataset, "campaign_config": raw}),
        door=Door.HOST,
        here=True,
        slot="host",
    )
    (launch,) = (await CommandDispatcher(await enter(stores)).answer(mint_campaign, call)).result.launches
    async with (
        Opening.of(stores, launch.job_id) as opening,
        job_act()(opening) as session,
        launched(session, round_num=round_num) as ctx,
    ):
        yield ctx


async def run_here(dispatcher: CommandDispatcher, call: CommandCall[Any]) -> tuple[Session, CycleResult]:
    """A lone launch dispatched and its job run in this process, as a door that runs its job here does."""
    answer = (await dispatcher.dispatch(replace(call, here=True))).answer
    assert isinstance(answer, LaunchAnswer), f"{call.kind} answers no launch"
    (launch,) = answer.launches
    return await run_job(launch.job_id, dispatcher.stores, job_act())


def held_on(session: Session) -> JobAct:
    """A job's act that holds it on *session*, bound by the fact: for a run on a session no command's act opens."""

    @asynccontextmanager
    async def act(_: Opening) -> AsyncIterator[Session]:
        yield session

    return act


@asynccontextmanager
async def launched(running: Session, *, round_num: int) -> AsyncIterator[RoundContext]:
    """Run init on a held job's cycle as its door opens it, round 0 closed (`loop.py::enter_round`):
    round *round_num*, held open inside the launch's scope."""
    entered = await asyncio.to_thread(enter_cycle, running)
    try:
        with launch_scope(running, LaunchClock(started_at=utcnow_iso(), monotonic=time.monotonic())):
            origin, framing = await open_launch(running)
            cycle, entered = await open_line(origin, framing, session=running, entered=entered, mode=RunMode())
            close_init(cycle)
            run_init(cycle, 0)
            ended = await enter_round(cycle, 0)
            assert ended is None, f"round 0 ended the launch: {ended}"
            with scoped(round=round_num):
                yield round_context(cycle, round_num)
    finally:
        entered.release()


def set_cycle(
    cycle: Cycle,
    *,
    line: Sequence[Round] | None = None,
    population: Sequence[OptSearchPoint] | None = None,
    slices: Iterable[StateSlice] = (),
) -> None:
    if line is not None:
        cycle.restate_rounds(list(line))
    if population is not None:
        cycle.population = list(population)
    for held in slices:
        cycle.slices.put(held)


def run_wiring(measurement_node: str = "l1_score") -> RunWiringRecord:
    """A launch's wiring on one cell at a time, declaring no limit: what a dashboard folds first."""
    return RunWiringRecord(
        round_walk_cells_ceiling=1,
        display_metric="fitness",
        elects_on="fitness",
        max_cells_in_flight=1,
        measured_unit="sample",
        measurement_node=measurement_node,
        budget=Budget(),
        optimizer_limits=[],
        defaults_drift=None,
        backend_revision=None,
    )


def laid_ledger(cycle_dir: Path) -> CycleEventLog:
    """A scratch ledger in a directory laid as a mint lays one: `open` never creates the cycle."""
    cycle_dir.mkdir(parents=True, exist_ok=True)
    return CycleEventLog.open(CycleDir(cycle_dir))


def arm_walk(
    ledger: CycleEventLog,
    cells: Iterable[tuple[int, WalkedCell]],
    *,
    rnd: int = 0,
    individual: str = "c0",
    role: ArmRole = MeasurementRole.ORIGIN,
    walk: int = 0,
    draw: Draw = "own",
) -> list[SampleScoredRecord]:
    """*individual* announced as an arm of round *rnd*, then each filed cell scored at its slot on
    its *walk*, drawn as *draw*, under the default scorer's basis."""
    announced = Proposed(role=role, position=ArmPosition(round=rnd, idx=0, total=1), individual=prompted())
    ledger.append(ArmRecord(round=rnd, arm=ArmKey(individual), state=announced))
    ledger.append(FoldBasisRecord(basis=FoldBasis.of(scorer_of(), pipeline_schema([]))))
    rows = [
        SampleScoredRecord(
            round=rnd,
            individual_id=individual,
            role=role,
            walk=walk,
            draw=draw,
            position=slot,
            result=GradedCell.from_wire({"sample_key": key, "answer": answer}),
        )
        for slot, (key, answer, _) in cells
    ]
    for row in rows:
        ledger.append(row)
    return rows


def minted_inner_tree(stores: Stores, owner_campaign_id: str, owner_cycle_id: str) -> Stores:
    """An inner tree with one cycle minted, its owner held or not: an orphan is a tree no door leaves, so it is
    built at its address (the walk refuses an owner its tree does not hold)."""
    owner = CycleHop(campaign_id=owner_campaign_id, cycle_id=owner_cycle_id)
    tree = inner_tree_dir(stores.shared_root, (owner,))
    inner = build_stores(stores.identity, root=stores.root, projects_root=tree, inside=(owner,))
    inner.campaigns.mint_cycle(CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0"))
    return inner


def seat_definitions(stores: Stores, seats: InnerCells) -> dict[str, RunnableDefinition]:
    """Each seat dataset's definition, as the panel reads it with its cells."""
    return {name: offered_dataset(stores, name) for name in seats.by_dataset}


def revise_matcher(monkeypatch: pytest.MonkeyPatch, name: str, **declared: Any) -> None:
    """The registered matcher *name* declaring another contract (its ``revision``, its ``score``) for one fact."""
    table, origins = MATCHERS._loaded
    revised = MappingProxyType({**table, name: replace(table[name], **declared)})
    monkeypatch.setitem(vars(MATCHERS), "_loaded", (revised, origins))
