"""A launch's cycle (`application/initialization/open_cycle.py`): its pause, its observers and its stop record."""

import asyncio
import json
from typing import Any, NamedTuple
from unittest.mock import Mock

import pytest
from offline_world import Router

from edges.factories import arm_walk, booked, held_on, run_holding, spend_book
from edges.identity_world import _DeclaredLaunch, _MintedRoot
from edges.security_world import _producer_died
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher, Opened
from promptpotter.application.cycle_reads import served_round
from promptpotter.application.datasets.authored import effective_config
from promptpotter.application.hierarchy_listing import entries_version
from promptpotter.application.initialization import open_cycle
from promptpotter.application.initialization.open_cycle import EnteredCycle, drain_cycle, enter_cycle
from promptpotter.application.initialization.scoring_scope import verb_ledger
from promptpotter.application.initialization.wiring import bind_resolution, declare_run_wiring
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.run_phase_control import RunBoundary
from promptpotter.application.runner.entry import declare_run_stop, run_job
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.campaign_config import CycleConfig
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    PauseCyclePayload,
    SkipSearchpointPayload,
    SubmitArmsPayload,
    SubmittedArm,
)
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.phases import PauseCause, RunPhase, StopReason
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord
from promptpotter.domain.records.money import Bill, CallPrice, Hold
from promptpotter.domain.records.run_phase import ArmsGate, Running, RunPhaseRecord
from promptpotter.domain.spend import Budget
from promptpotter.domain.stop import RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.projections.live_dashboard import DashboardCheckout
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.session_pointer import read_active_pointer
from promptpotter.infrastructure.store.stores import Stores


class _Launch(NamedTuple):
    """A launch whose wiring is declared and whose observers are not yet built."""

    stores: Stores
    opened: Any
    campaign: Campaign
    config: Any
    ledger: CycleEventLog
    root_dir: CycleDir

    def pause(self, key: str) -> str:
        address = {"campaign_id": self.opened.hop.campaign_id, "cycle_id": self.opened.hop.cycle_id}
        call = CommandCall(PauseCyclePayload(**address), key, door=Door.HOST)
        return asyncio.run(CommandDispatcher(self.stores).dispatch(call)).accepted.command_id

    def acked(self, command_id: str) -> str | None:
        return self.stores.commands.book().status(command_id)

    def let_go(self) -> bool:
        """Its ledger's index no longer held."""
        return not LedgerIndex.of(self.ledger.path).pinned


@pytest.fixture
def launch(built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot) -> _Launch:
    opened, campaign = minted_root
    root_dir = CycleDir(built_stores.campaigns.cycle_dir(campaign.root_hop))
    config = effective_config(declared_launch.declared.spec)
    # The wiring a launch declares before its observers build.
    declare_run_wiring(opened, config.optimization.budget)
    return _Launch(built_stores, opened, campaign, config, CycleEventLog.open(root_dir), root_dir)


def test_a_pause_filed_while_a_launch_claims_or_folds_its_cycle_is_that_launchs_to_take(
    monkeypatch: pytest.MonkeyPatch, launch: _Launch
) -> None:
    # A pause filed while a live launch claims the cycle (bl1.B11), queued, or while the launch
    # folds its ledger (bl1.B10), is that launch's to take.
    stores, opened = launch.stores, launch.opened
    queue = JobRegistry(stores.jobs_dir, capacity=lambda _live: 0)
    (claiming,) = request_jobs(
        stores=stores, job_registry=queue, holder=CampaignLaunch("ds1", slot="machine"), hop=opened.hop
    ).jobs
    claimed = launch.pause("claimed")
    folding: list[str] = []
    voids = CampaignStore.void_inbox

    def void_after_a_pause(minted_root: CampaignStore, hop: CycleHop, *, sparing: str | None = None) -> None:
        folding.append(launch.pause("fold"))
        voids(minted_root, hop, sparing=sparing)

    with monkeypatch.context() as filing:
        filing.setattr(CampaignStore, "void_inbox", void_after_a_pause)
        entered = enter_cycle(opened)
    assert read_active_pointer(stores.base_dir) == opened.hop, (
        "a run held its cycle, and the latest launch names another"
    )
    assert [launch.acked(claimed), launch.acked(folding[0])] == ["accepted"] * 2, (
        "the launch voided a pause filed under its own claim or hold"
    )
    queue.cancel_queued(claiming.job_id)
    entered.release()


# One journey: each step's state is the next's input (the run's holders, then its stop and release).
def test_a_launchs_observers_hold_its_ledgers_projections_only_while_the_run_lives(launch: _Launch) -> None:
    # Another holder joins the very ones they hold; one that drained leaves neither its ledger's
    # index nor its cycle held once released.
    stores, opened, ledger_path = launch.stores, launch.opened, launch.ledger.path
    root = launch.campaign.root_hop
    producer = run_holding(stores, root)
    entered = enter_cycle(opened)
    with LedgerIndex.of(ledger_path).projecting() as joiner:
        fresh = DashboardCheckout(launch.root_dir)
        assert joiner.add(fresh) is not fresh, (
            "a second holder folded a dashboard beside the run's, each writing its own file"
        )
    # A store-door append during the run lands through the run's own `index.json` writer, at once.
    stores.campaigns.append(root, ArmActRecord(act=ArmAct.SKIP))
    manifest = CycleLayout(launch.root_dir).manifest
    stamped = json.loads(manifest.read_text())["intervened_at"]
    assert LedgerIndex.of(ledger_path).pinned and stamped is not None, (
        "a store-door append let go of the run's projections, or left its index.json stale"
    )
    # A pause filed between the stop's declaration and the drain dies at the release (B16): only a
    # producer that stops on a pause takes it, so none reads "answered" on a run that never paused.
    declare_run_stop(opened, RunEnd(StopReason.ROUNDS_BUDGET), job_id=producer)
    late = launch.pause("late")
    # The drain, then the run's `finally`.
    drain_cycle(opened, entered)
    entered.release()
    JobRegistry.attach(stores.jobs_dir).release(producer)
    assert launch.let_go(), "a released run kept its ledger's projections"
    assert launch.acked(late) == "voided", "a release took a pause no producer stopped on"
    # Outside a run, the store door holds its one-shot only while its line lands.
    stores.campaigns.append(root, ArmActRecord(act=ArmAct.SKIP))
    assert not LedgerIndex.of(ledger_path).pinned, "a store-door append pinned its ledger's index past its own line"


def test_a_build_that_raises_past_its_projections_checkout_lets_go_of_them(
    monkeypatch: pytest.MonkeyPatch, launch: _Launch
) -> None:
    with monkeypatch.context() as broken, pytest.raises(OSError, match="no observers"):
        broken.setattr(CampaignStore, "void_inbox", Mock(side_effect=OSError("no observers")))
        enter_cycle(launch.opened)
    assert launch.let_go(), "a build that raised kept its ledger's projections or its cycle"


class _WiringError(Exception):
    """A fault of the run's own, raised as its launch opens."""


def test_a_run_whose_exit_unwound_on_an_error_drains_nothing_and_lets_go(
    monkeypatch: pytest.MonkeyPatch, launch: _Launch, offline: Router
) -> None:
    # An exit on an error drains nothing: a drain's own fault would replace the error in flight.
    drained = Mock()
    monkeypatch.setattr(DashboardCheckout, "drain", drained)
    offline.rates = {}
    # Its wiring's declaration raises inside the run, past its observers' build.
    monkeypatch.setattr(open_cycle, "declare_run_wiring", Mock(side_effect=_WiringError))
    cycle = CycleConfig.laid(launch.config, [])
    held = run_holding(launch.stores, launch.opened.hop, started=False)
    # Read as its job's exit opens: the stop that exit stamps checks the dashboard out through the store's own door.
    unwound: list[bool] = []
    job_exit = Opening.__exit__

    def exiting(opening: Opening, *raised: Any) -> None:
        unwound.append(drained.called or not launch.let_go())
        job_exit(opening, *raised)

    monkeypatch.setattr(Opening, "__exit__", exiting)
    with pytest.raises(_WiringError):
        asyncio.run(run_job(held, launch.stores, held_on(bind_resolution(launch.opened, cycle))))
    assert unwound == [False], "a run that raised drained its dashboard on the way out, or kept its projections"


def test_a_stop_declared_inside_its_run_scope_reaches_dashboard_json(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # The scope lends the door its handle, and the door's own hold still checks the dashboard out.
    stores = built_stores
    opened, held_campaign = minted_root
    hop = held_campaign.root_hop
    launched = effective_config(declared_launch.declared.spec)
    declare_run_wiring(opened, launched.optimization.budget)
    root_dir = CycleDir(stores.campaigns.cycle_dir(hop))
    with scoped(ledger=CycleEventLog.open(root_dir)):
        stores.campaigns.declare_stop(hop, RunPhaseRecord.stop(StopReason.ROUNDS_BUDGET))
    dashboard = json.loads(CycleLayout(root_dir).dashboard.read_text())
    assert dashboard["declared_phase"] == RunPhase.TERMINAL, (
        "a stop declared inside its run scope left dashboard.json without it"
    )


def test_an_arm_landing_in_the_unfiled_round_moves_the_round_reads_validator(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # The round read 304s on the leaf store's version: an arm it missed would stay missing, unsaid.
    stores = built_stores
    opened, held_campaign = minted_root
    hop = held_campaign.root_hop
    launched = effective_config(declared_launch.declared.spec)
    declare_run_wiring(opened, launched.optimization.budget)
    stood = entries_version([stores])
    arm_walk(CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(hop))), [], individual="c0")
    assert entries_version([stores]) != stood, (
        "an arm landed in the unfiled round and its read's validator stood: a 304 hides the arm"
    )
    served = served_round(stores, hop, 0, moment=None)
    assert served is not None and served.unfiled, "the round in flight was not served unfiled"
    assert [arm.reading.arm.key for arm in served.candidates] == ["c0"], (
        "the round read missed the arm its validator moved on"
    )


def test_a_verb_refuses_a_scope_it_would_not_land_on_before_it_opens_its_cycle(
    built_stores: Stores, minted_root: _MintedRoot
) -> None:
    # A scope bound on another ledger would take the verb's lines.
    stores = built_stores
    hop = CycleHop(campaign_id=minted_root.campaign.campaign_id, cycle_id="cycle_unopened")
    elsewhere = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(minted_root.campaign.root_hop)))
    with scoped(ledger=elsewhere), pytest.raises(RuntimeError), verb_ledger(stores, hop):
        pass
    assert not stores.campaigns.cycle_dir(hop).exists(), "a refused verb opened its cycle"


def test_a_stopped_runs_stop_record_counts_its_priceless_cells_and_its_set_aside(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # The stop record's lines read the count the book stopped on, never the bills alone. A pause
    # grades no selection, so its record lands with the set-aside held (`entry.py::_run_line`);
    # the caps bind the campaign, so a sibling cycle's priceless cell counts against them, while
    # the stopping cycle's own line reads its book alone.
    stores = built_stores
    opened, held_campaign = minted_root
    launched = effective_config(declared_launch.declared.spec)
    ledger = CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held_campaign.root_hop)))
    sibling = CycleHop(campaign_id=held_campaign.campaign_id, cycle_id="cycle_sibling")
    stores.campaigns.mint_cycle(sibling)
    declare_run_wiring(opened, launched.optimization.budget)
    entered = enter_cycle(opened)
    with scoped(account=stores):
        book = spend_book(1.0, metered_on=ledger.path)
    stores.charges.file_claim(book.hold_id, stores.campaigns.ledger(opened.hop), Budget())
    bound = Budget(usd=0.25, tokens=0)
    priceless = CallPrice(kind="backend", model=None, provider=None, read="unread", usd=None)
    for cell, parent, on in (
        ("priceless-cell", book.hold_id, ledger.path),
        ("sibling-cell", None, stores.campaigns.ledger(sibling)),
    ):
        booked(
            stores.charges,
            Hold(
                hold_id=cell,
                on="account",
                parent=parent,
                key_source="host",
                bound=bound,
                resource="backend",
                node="cell",
                ledger=stores.charges.held_on(on),
            ),
            Bill(hold_id=cell, part=0, key_source="host", price=priceless, tokens=0),
        )
    book.set_aside(0.125, 0, paid_by="host")
    with scoped(book=book):
        declare_run_stop(opened, RunEnd(StopReason.PAUSED, cause=PauseCause.INTERRUPT), job_id=book.hold_id)
    drain_cycle(opened, entered)
    entered.release()
    stop = stores.campaigns.last(opened.hop, RunPhaseRecord)
    assert stop is not None and stop.spend is not None, "vacuous — no stop record landed"
    counted = book.count()
    assert counted.unreported.usd_amount and counted.set_aside.usd_amount, "vacuous — nothing held"
    spent = stop.spend
    assert (spent.campaign.unreported.usd_amount, spent.campaign.set_aside, spent.cycle.unreported) == (
        counted.unreported.usd_amount + bound.usd_amount,
        counted.set_aside,
        counted.unreported,
    ), (
        "the stop record's campaign count dropped a priceless cell, its sibling's or the set-aside its "
        "book stopped on, or the cycle's count took the sibling's"
    )
    cycle_line = stop.spend.meter_lines()[0]
    assert usd_text(counted.counted.usd_amount) in cycle_line, (
        f"the stop record's cycle line set the bills alone against its share: {cycle_line}"
    )


def test_a_pause_admitted_as_its_run_releases_never_reaches_the_next_run(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # One journey: the pause run R0 admitted lands its accept after R1 took the cycle, which R0's
    # job held by its claim until it released, and that release ends the pause for its filer.
    stores = built_stores
    opened, held_campaign = minted_root
    launched = effective_config(declared_launch.declared.spec)
    CycleEventLog.open(CycleDir(stores.campaigns.cycle_dir(held_campaign.root_hop)))
    declare_run_wiring(opened, launched.optimization.budget)
    queue = JobRegistry(stores.jobs_dir, capacity=lambda _live: 0)
    address = {"campaign_id": opened.hop.campaign_id, "cycle_id": opened.hop.cycle_id}

    def launch() -> tuple[str, EnteredCycle]:
        (job,) = request_jobs(
            stores=stores, job_registry=queue, holder=CampaignLaunch("ds1", slot="machine"), hop=opened.hop
        ).jobs
        return job.job_id, enter_cycle(opened)

    def pause(key: str) -> Opened[object, Any]:
        call = CommandCall(PauseCyclePayload(**address), key, door=Door.HOST)
        return asyncio.run(CommandDispatcher(stores).open(call))

    first, r0 = launch()
    late = pause("late")
    declare_run_stop(opened, RunEnd(StopReason.ROUNDS_BUDGET), job_id=first)
    drain_cycle(opened, r0)
    r0.release()
    queue.cancel_queued(first)
    launch()
    r1 = RunBoundary(stores, opened.hop)
    asyncio.run(late.act)
    command = late.accepted.command_id
    assert not r1.control.pause_requested(), "a run took a pause admitted against another hold"
    assert stores.commands.book().status(command) == "voided", (
        "a pause whose hold released untaken reads as standing for a run forever"
    )
    own = pause("own")
    asyncio.run(own.act)
    assert r1.control.pause_requested(), "a run missed a pause admitted against its own hold"
    r1.release()


def test_a_gate_whose_producer_died_asks_its_resumed_run_again(launch: _Launch) -> None:
    # Seated as `test_host_tasks.py::_held_at_arms_gate` (no world door kills a producer at its gate): R0 walks, is
    # asked a skip, holds at its gate, is answered, and dies; R1 claims the cycle and enters it.
    stores, hop = launch.stores, launch.opened.hop
    r0 = run_holding(stores, hop)
    stores.campaigns.append(hop, RunPhaseRecord(state=Running()))

    def press(payload: CommandPayload) -> str:
        return asyncio.run(CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.HOST))).accepted.command_id

    address = {"campaign_id": hop.campaign_id, "cycle_id": hop.cycle_id}
    skip = press(SkipSearchpointPayload(**address))
    stores.campaigns.append(hop, gate := RunPhaseRecord(state=ArmsGate()))
    arm = SubmittedArm(prompt_fields={"solve": {"instruction": "Held."}}, changes_description="mine")
    answer = press(SubmitArmsPayload(**address, arms=[arm]))
    _producer_died(JobRegistry.attach(stores.jobs_dir), r0)
    assert launch.acked(answer) == "voided", "an answer to a dead producer's gate reads as standing"
    run_holding(stores, hop)
    entered = enter_cycle(launch.opened)
    r1 = RunBoundary(stores, hop).control
    # Asked of the gate it reads as R0's, so only its hold keeps it from R1.
    assert r1.standing_submission(gate.timestamp) is None, "a resumed gate took an answer given its dead run"
    assert launch.acked(skip) == "voided" and not r1.skip_requested(), "R1 took a skip asked of R0"
    entered.release()
