"""The edge tier's builders: what several edge files build through a door (a spend book, an opened round,
a held cycle), beside `factories.py`, which keeps the values both tiers build."""

import asyncio
import selectors
import time
import uuid
from collections.abc import Coroutine, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import EllipsisType
from typing import Any

from factories import fact_root, fake_connector, installed_family, priced
from offline_run import stand_in_fetch
from offline_world import Router

from promptpotter.application.initialization.mint import run_spec
from promptpotter.application.jobs.launcher.admission import spawned_of
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.session import Launch
from promptpotter.connectors.protocol import Connector
from promptpotter.connectors.termnorm import CONNECTOR as TERMNORM
from promptpotter.domain.bank import Sample, sample_key
from promptpotter.domain.campaign import Purpose, RunDeclaration
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.connector import PROBE_WORKLOAD
from promptpotter.domain.cycle_paths import PROJECTS_DIR, CycleDir, CycleHop, WorkspaceDir
from promptpotter.domain.job import CampaignLaunch, Job, JobHolder, PaidCall
from promptpotter.domain.money_admit import job_hold
from promptpotter.domain.paired_reading import ArmKey, MeasuredPass, PassArm
from promptpotter.domain.records.box import JobStarted
from promptpotter.domain.records.money import Bill, ChargeLine, Hold, SentPart, TokenUsageRecord
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.domain.spend import Budget, CeilingMeter, HeldBudget, KeySource, TokenUsageKind
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.llm.wallet import account_stores
from promptpotter.infrastructure.store.dataset_access import FAMILY_FILE
from promptpotter.infrastructure.store.io import append_jsonl, make_workspace, read_yaml, write_yaml
from promptpotter.infrastructure.store.layout import inner_tree_dir, tenant_workspace
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import InputAuthor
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


_HOST = MeasuredPass(arm=PassArm(key=ArmKey("arm"), author=InputAuthor.OPTIMIZER), role=MeasurementRole.PANEL)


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
    # A job in flight in this process, holding as `request_jobs` files it: a hold no live job
    # names holds nothing. Asked off any loop, as its gate refuses one.
    with ThreadPoolExecutor(1) as off_loop:
        job = off_loop.submit(_admitted_job, account, reserve, spawner, kind).result()
    book = SpendBook(
        declared=Budget(wall_clock_s=wall_clock_s),
        share=Budget(usd=usd_cap),
        charges=charges,
        hold_id=job,
        metered_on=metered_on,
        meters=meters,
        **spent,
    )
    if spawner is not None:
        book.enclosing, book.root_pass = spawner, _HOST
    return book


def placed(
    registry: JobRegistry, *, user_id: str, workspace: WorkspaceDir, holder: JobHolder, hop: CycleHop | None = None
) -> Job:
    """A job of this process holding its place, as the door files one (`admission.py::request_jobs`), its hold its
    caller's to file."""

    line = registry.asking(user_id=user_id, principal_id=user_id, workspace=workspace, hop=hop, holder=holder)
    held = HeldBudget(admitted=Budget(), standing=Budget(), job_id=line.job_id, step_rounds=None, share=Budget())
    return registry.ask(line, held)


def _admitted_job(account: Stores, reserve: Budget, spawner: SpendBook | None, kind: TokenUsageKind) -> str:
    registry = JobRegistry.attach(account.jobs_dir)
    job = placed(
        registry, user_id=str(account.identity.user_id), workspace=account.campaigns.workspace, holder=PaidCall()
    ).job_id
    if spawner is None:
        account.charges.file(job_hold(job, reserve, None))
    else:
        assert spawner.ledger is not None, "a spawner's run bills its ledger"
        spawned = spawned_of(
            account, Spawner(spawner, kind, None, _HOST, spawner.ledger.path, "spawned"), spawner.charges.money()
        )
        account.charges.file(job_hold(job, Budget(), spawned))
    return job


def box_workspace(home: Path) -> WorkspaceDir:
    """A tenant's workspace under *home*, for a job of a fact that reads no store: a job runs in no other directory."""
    return tenant_workspace(home / PROJECTS_DIR, "ada")


def claimed(stores: Stores, hop: CycleHop, job_id: str, share: Budget) -> None:
    """*job_id* holding *hop*'s cycle by its claim of it at *share*, as a land files it."""
    stores.charges.file_claim(job_id, stores.campaigns.ledger(hop), share)


def run_holding(stores: Stores, hop: CycleHop, *, started: bool = True) -> str:
    """Minted *hop* held by a *started* run's job walking its loop, in this process, or by one its run has yet to
    START: its claim of the cycle, the one hold of it (`holders.py::holder_of`). The job's id; its release lets the
    cycle go."""
    registry = JobRegistry.attach(stores.jobs_dir)
    job = placed(
        registry,
        user_id=str(stores.identity.user_id),
        workspace=stores.campaigns.workspace,
        hop=hop,
        holder=CampaignLaunch(dataset_name="d", slot="machine"),
    )
    # Its hold on the account, as admission files it: a claim holds while its job's hold does (`Money.leased`).
    stores.charges.file(job_hold(job.job_id, Budget(), None))
    if started:
        registry.move(JobStarted(job_id=job.job_id, at=utcnow_iso()))
    claimed(stores, hop, job.job_id, Budget())
    return job.job_id


def backend_client(jobs_dir: Path, **declared: Any) -> BackendClient[Connector]:
    return BackendClient(
        fake_connector(**declared), endpoint=None, workload=PROBE_WORKLOAD, jobs_dir=jobs_dir, home=fact_root().home
    )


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
    record = dict[str, Any](call_id=None, node="l1_generate", input_tokens=1, output_tokens=0, arm=None) | fields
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


def declaration_of(session: Launch, config: CampaignConfig, purpose: Purpose) -> RunDeclaration:
    """*config* declared under *purpose*, as a mint numbers an arm."""
    return RunDeclaration(spec=run_spec(session, config, purpose), purpose=purpose)


def laid_ledger(cycle_dir: Path) -> CycleEventLog:
    """A scratch ledger in a directory laid as a mint lays one: `open` never creates the cycle."""
    cycle_dir.mkdir(parents=True, exist_ok=True)
    return CycleEventLog.open(CycleDir(cycle_dir))


def minted_inner_tree(stores: Stores, owner_campaign_id: str, owner_cycle_id: str) -> Stores:
    """An inner tree with one cycle minted, its owner held or not: an orphan is a tree no door leaves, so it is
    built at its address (the walk refuses an owner its tree does not hold)."""
    owner = CycleHop(campaign_id=owner_campaign_id, cycle_id=owner_cycle_id)
    tree = inner_tree_dir(stores.shared_root, (owner,))
    inner = build_stores(stores.identity, root=stores.root, projects_root=tree, inside=(owner,))
    make_workspace(inner.base_dir)
    inner.campaigns.mint_cycle(CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0"))
    return inner
