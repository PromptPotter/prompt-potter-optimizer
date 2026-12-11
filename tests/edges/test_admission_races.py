"""A job whose producer died, whose asker cancelled, or whose release raced its admission holds no
money and no slot (`promptpotter/application/jobs/launcher/admission.py`)."""

import asyncio
import contextlib
import subprocess
import sys
import threading
from collections.abc import Callable
from datetime import datetime, tzinfo
from pathlib import Path
from typing import IO, Any, NamedTuple

import pytest
from factories import workspace
from offline_world import Router
from world import World

from edges.factories import box_workspace, claimed
from edges.security_world import _held_slot, _HostTenant, _promoted, _who
from promptpotter.application import worker
from promptpotter.application.commands import launching
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.initialization.stages import admit
from promptpotter.application.jobs import registry as registry_module
from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.launcher import admission as admission_module
from promptpotter.application.jobs.launcher.admission import (
    account_wallet,
    admit_job,
    paid_call,
    paid_pass,
    request_jobs,
)
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.reaper import sweep
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import StartRunPayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import CampaignLaunch, Job, LaunchMoveError
from promptpotter.domain.money_admit import BackendCells, LaunchAsk
from promptpotter.domain.phases import StopOutcome
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.llm.spend_book import SpendBook
from promptpotter.infrastructure.store.read_model import money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError
from promptpotter.shared.measurement_context import MeasurementRole

pytestmark = pytest.mark.usefixtures("served_home")


# Cells on the box's keys: they draw the coupon.
_HOST_CELLS = (BackendCells("termnorm", "host", priced=True),)


def _metered(stores: Stores) -> Stores:
    """*stores*' account, its coupon holding $0.30."""
    stores.charges.grant(Budget(usd=0.30), afresh=False, opened_at="2000-01-01T00:00:00Z")
    return stores


def _slot_of(stores: Stores, registry: JobRegistry, hop: CycleHop | None = None) -> Job:
    user = str(stores.identity.user_id)
    return registry.request_slot(
        user_id=user,
        principal_id=user,
        workspace=stores.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=hop,
    )


def _admit(stores: Stores, registry: JobRegistry, job: Job) -> None:
    """*job* past its money admission, its reserve the whole coupon: a slot asked first and admitted apart, a race's
    two steps, which the door takes as one (`request_jobs`)."""
    with registry.admission_gate():
        admit_job(LaunchAsk(None, None, Budget(usd=0.15), _HOST_CELLS), Opening(stores, registry, job.job_id))


def _admitted_run(stores: Stores, registry: JobRegistry) -> Job:
    ask = LaunchAsk(None, None, Budget(usd=0.15), _HOST_CELLS)
    holder = CampaignLaunch("ds1", slot="machine")
    (job,) = request_jobs(stores=stores, job_registry=registry, holder=holder, asks=(ask,)).jobs
    return job


def _killed_holding(stores: Stores, hop: CycleHop) -> tuple[dict[str, bool], Job | None]:
    """A job holding a slot, *hop* and its claim of it, the coupon and a set-aside, its producer
    killed (as its exit lets its lock go) and no sweep since: whether each reads free, then its
    adoption."""
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    job = _slot_of(stores, registry, hop)
    _admit(stores, registry, job)
    claimed(stores, hop, job.job_id, Budget(usd=0.10))
    book = SpendBook(charges=stores.charges, hold_id=job.job_id, metered_on=None, meters="bill")
    book.set_aside(0.05, 0, paid_by="host")
    claim = stores.campaigns.claim(hop, job.job_id)
    assert claim is not None and claim.hold_id in stores.charges.money().open, "vacuous: unclaimed"
    producer_lock.retire_producer(stores.jobs_dir)
    counted, money = book.count(), stores.charges.money()
    freed = {
        "its slot": not registry.list_running(),
        "its hold of the cycle": stores.campaigns.holder(hop) is None,
        "its money and its claim of the cycle, in one read": job.job_id not in money.open
        and claim.hold_id not in money.open,
        "the account's wallet": account_wallet(stores).headroom.usd == pytest.approx(0.30),
        "the count its ceiling binds on": not (counted.set_aside.usd or counted.out.usd),
    }
    return freed, registry.adopt(job.job_id)


async def test_a_job_whose_producer_died_holds_nothing_in_the_same_read_and_none_adopts_it(
    offline: Router, tmp_path: Path
) -> None:
    stores = _metered(workspace(_who("ada-id")))
    hop = await World(stores, offline, tmp_path).minted()
    freed, adopted = await asyncio.to_thread(_killed_holding, stores, hop)
    assert all(freed.values()), f"a dead job held {[on for on, free in freed.items() if not free]}"
    assert adopted is None, "a job read dead was adopted back, its holds with it"


# A process start refused, as the memory pressure that killed the run would refuse it.
def test_a_sweep_whose_promotion_fails_claims_no_launch(monkeypatch: pytest.MonkeyPatch) -> None:
    stores = _metered(workspace(_who("ada-id")))
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    _admitted_run(stores, registry)
    waiting = _slot_of(stores, registry)
    registry.file_ask(waiting.job_id)
    producer_lock.retire_producer(stores.jobs_dir)

    def refused(*_args: object, **_kwargs: object) -> subprocess.Popen[bytes]:
        raise OSError("no memory to start a process")

    monkeypatch.setattr(spawning, "start", refused)
    sweep(stores.root)
    claimed = registry.get(waiting.job_id)
    assert claimed is None or claimed.queued or claimed.released, (
        "a queued launch stood claimed for a process that never started"
    )


class _HeldUp[T](NamedTuple):
    """An act held at its start until `go`, its asker's cancel landing meanwhile: `gated` is set
    once it reached its start, `landed` once it ended."""

    act: Callable[..., T]
    gated: threading.Event
    go: threading.Event
    landed: threading.Event

    @classmethod
    def of(cls, act: Callable[..., T]) -> _HeldUp[T]:
        gated, go, landed = threading.Event(), threading.Event(), threading.Event()

        def held(*args: Any, **kwargs: Any) -> T:
            gated.set()
            go.wait()
            try:
                return act(*args, **kwargs)
            finally:
                landed.set()

        return cls(held, gated, go, landed)

    async def cancelled(self, asking: asyncio.Task[Any]) -> None:
        """*asking* cancelled at the act's start, then the act let go and run to its end."""
        await asyncio.to_thread(self.gated.wait)
        asking.cancel()
        self.go.set()
        with contextlib.suppress(asyncio.CancelledError):
            await asking
        await asyncio.to_thread(self.landed.wait)


# The asker cancelled (a closed tab, a dropped connection) while its call is admitted off the loop.
async def test_a_paid_call_whose_asker_is_cancelled_mid_admission_gives_its_hold_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stores = _metered(workspace(_who("ada-id")))
    held = _HeldUp.of(admission_module.request_jobs)
    monkeypatch.setattr(admission_module, "request_jobs", held.act)
    ran: list[bool] = []

    async def calling() -> None:
        async with paid_call(stores=stores, bucket="turn", provider="openrouter"):
            ran.append(True)

    await held.cancelled(asyncio.create_task(calling()))
    assert not ran, "the call ran past its asker's cancel"
    live = JobRegistry.attach(stores.jobs_dir).list_holding_spend(user_id="ada-id")
    assert not live, "a call cancelled mid-admission left its job holding until a restart"
    assert not money_on(stores.charges.path).open, "a call cancelled mid-admission left a hold"


async def test_a_queued_launch_whose_asker_is_cancelled_mid_admission_leaves_nothing_queued(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, host_tenant: _HostTenant, offline: Router
) -> None:
    stores = host_tenant.caller.stores
    hop = await World(stores, offline, tmp_path).minted()
    full = JobRegistry(stores.jobs_dir, capacity=lambda _live: 0)
    held = _HeldUp.of(admit)
    monkeypatch.setattr(launching, "admit", held.act)
    step = StartRunPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, step_rounds=1)
    dispatcher = CommandDispatcher(stores, job_registry=full)
    await held.cancelled(asyncio.create_task(dispatcher.dispatch(CommandCall(step, door=Door.API))))
    assert not full.list_queued(), "a launch cancelled mid-admission stayed queued for a slot"
    assert not read_box(full.jobs_dir).asks, "its ask stayed filed"


async def test_a_paid_pass_whose_asker_is_cancelled_mid_admission_lets_its_cycle_go(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, host_tenant: _HostTenant, offline: Router
) -> None:
    stores = host_tenant.caller.stores
    hop = await World(stores, offline, tmp_path).minted()
    held = _HeldUp.of(admission_module.request_jobs)
    monkeypatch.setattr(admission_module, "request_jobs", held.act)
    ran: list[bool] = []

    async def scoring() -> None:
        at = stores.campaigns.campaign_cycle(hop)
        async with paid_pass(stores=stores, pass_kind=MeasurementRole.BENCH, at=at, declared=Budget(), sends=()):
            ran.append(True)

    await held.cancelled(asyncio.create_task(scoring()))
    assert not ran, "the pass ran past its asker's cancel"
    assert not JobRegistry.attach(stores.jobs_dir).list_running(), "its slot stayed taken"
    assert stores.campaigns.holder(hop) is None, "its cycle stayed held by a pass no one runs"


# Its word to its spawner refused, as a spawner that exited since refuses it.
async def test_a_promoted_launch_whose_word_to_its_spawner_fails_releases_its_job(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry, _, held = await asyncio.to_thread(_held_slot, tmp_path)
    waiting = await asyncio.to_thread(
        registry.request_slot, user_id="ada-id", principal_id="ada-id",
        workspace=box_workspace(tmp_path), holder=CampaignLaunch("ds1", slot="machine"),
    )  # fmt: skip
    await asyncio.to_thread(registry.file_ask, waiting.job_id)
    asks = _promoted(monkeypatch)
    await asyncio.to_thread(registry.release, held.job_id)
    (job_id,) = asks

    def refused() -> None:
        raise BrokenPipeError("its spawner's end of the pipe is closed")

    monkeypatch.setattr(worker, "tell_spawner", refused)
    assert await worker.work(job_id) is StopOutcome.FAILED
    taken = registry.get(job_id)
    assert taken is None or taken.released, (
        "a promoted launch's process died past taking its job, and left the job held"
    )


def test_a_job_dead_between_its_book_hold_and_its_admit_line_ends_refused_and_holds_no_money(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stores = _metered(workspace(_who("ada-id")))
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    job = _slot_of(stores, registry)

    def crashed(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("the process died past its money write")

    with monkeypatch.context() as dying:
        dying.setattr(registry, "move", crashed)
        with pytest.raises(RuntimeError):
            _admit(stores, registry, job)
    assert job.job_id in money_on(stores.charges.path).open, "vacuous: no hold was filed before the crash"
    producer_lock.retire_producer(stores.jobs_dir)
    registry.reap_orphans()
    refused = registry.refusal(job.job_id)
    assert refused is not None and "before its admission was stamped" in refused.message, (
        "a death between a job's money and its admit line ended unsaid"
    )
    assert job.job_id not in stores.charges.money().open, "its hold outlived the job that filed it"


def test_a_promoted_launch_dying_before_it_takes_its_job_is_refused_with_its_last_words(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry, _, held = _held_slot(tmp_path)
    waiting = registry.request_slot(
        user_id="ada-id",
        principal_id="ada-id",
        workspace=box_workspace(tmp_path),
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    registry.file_ask(waiting.job_id)

    def start(_job_id: str, log: IO[bytes]) -> subprocess.Popen[bytes]:
        said = "import sys; sys.exit('no memory to import the run')"
        return subprocess.Popen([sys.executable, "-c", said], stdout=subprocess.PIPE, stderr=log)

    monkeypatch.setattr(spawning, "start", start)
    # Told in this thread, so the fact reads the ending its adoption filed.
    monkeypatch.setattr(spawning, "on_adoption", lambda child, _job_id, then: then(spawning.adopted(child)))
    registry.release(held.job_id)
    refused = registry.refusal(waiting.job_id)
    assert refused is not None and "no memory to import the run" in refused.message, (
        "a promoted launch that died before taking its job was refused with no cause"
    )


def test_an_ended_jobs_history_outlives_every_sweep(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    registry, _, held = _held_slot(tmp_path)
    registry.release(held.job_id, ConflictError("withdrawn before its start"))

    class _Later(datetime):
        @classmethod
        def now(cls, tz: tzinfo | None = None) -> _Later:
            return cls(2999, 1, 1, tzinfo=tz)

    monkeypatch.setattr(registry_module, "datetime", _Later)
    registry.reap_orphans()
    assert registry.launched_by([held.job_id], principal_id="ada-id") is not None, "a sweep cut an ended job"
    assert registry.refusal(held.job_id) is not None, "a sweep cut how an ended job ended"


def test_one_accounts_unreadable_charge_book_holds_back_no_other_accounts_dead_run() -> None:
    kept, torn = _metered(workspace(_who("ada-id"))), _metered(workspace(_who("eve-id")))
    registry = JobRegistry(kept.jobs_dir, capacity=lambda _live: 2)
    kept_run = _admitted_run(kept, registry)
    # Admitted after, so listed first.
    _admitted_run(torn, registry)
    torn.charges.path.write_text('{"record_type": "hold"}\n', encoding="utf-8")
    producer_lock.retire_producer(kept.jobs_dir)
    sweep(kept.root)
    assert kept_run.job_id not in kept.charges.money().open, (
        "one account's unreadable charge book left another's dead run holding its coupon"
    )


# The opening's exit on a cancel, while the act it was opened for still admits it in a thread.
def test_a_runs_release_racing_its_own_admission_leaves_no_hold_held(monkeypatch: pytest.MonkeyPatch) -> None:
    stores = _metered(workspace(_who("ada-id")))
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    job = _slot_of(stores, registry)
    opening = Opening.of(stores, job.job_id)
    gated, releasing = threading.Event(), threading.Event()
    release = JobRegistry.release

    def released(self: JobRegistry, job_id: str, ended: BaseException | None = None) -> CycleHop | None:
        releasing.set()
        return release(self, job_id, ended)

    def admitting() -> None:
        with registry.admission_gate():
            gated.set()
            releasing.wait()
            _admit(stores, registry, job)

    monkeypatch.setattr(JobRegistry, "release", released)
    admission = threading.Thread(target=admitting)
    admission.start()
    gated.wait()
    cancelled = asyncio.CancelledError()
    opening.__exit__(type(cancelled), cancelled, None)
    admission.join()
    assert job.job_id not in stores.charges.money().open, (
        "a run's release raced its own admission, and the hold it landed still held the coupon"
    )


# The other order: the opening's exit took the gate before the admission's thread did.
def test_an_admission_reaching_the_gate_past_its_runs_release_holds_nothing() -> None:
    stores = _metered(workspace(_who("ada-id")))
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    job = _slot_of(stores, registry)
    cancelled = asyncio.CancelledError()
    Opening.of(stores, job.job_id).__exit__(type(cancelled), cancelled, None)
    with pytest.raises(LaunchMoveError):
        _admit(stores, registry, job)
    assert job.job_id not in stores.charges.money().open, (
        "an admission past its run's release held the coupon for a run nothing ends"
    )


def test_a_limit_moved_as_its_runs_line_ends_holds_nothing_once_its_job_ends() -> None:
    stores = _metered(workspace(_who("ada-id")))
    registry = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    job = _admitted_run(stores, registry)
    # The set-limits read the run's hold; its job's exit closed it and ended the job before its restate landed.
    read = stores.charges.money().open[job.job_id]
    Opening.of(stores, job.job_id).__exit__(None, None, None)
    stores.charges.file(read.restated(read.bound.over(Budget(usd=0.10))))
    assert job.job_id not in stores.charges.money().open, (
        "a limit moved as its run's line ended held the coupon past its job's end"
    )
