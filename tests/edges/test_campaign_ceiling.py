"""A campaign's ceiling (`domain/spend.py`, `store/wallet_store.py`): the stop it reads and what a
launch re-shares."""

import collections
from typing import Any

import pytest
from factories import fact_root
from offline_world import Router
from world import Shared, World

from edges.factories import claimed
from edges.spend_world import (
    _admitted,
    _armed,
    _at,
    _change_run_limits,
    _held,
    _line,
    _minted,
    _sent_on,
    _SharedCeiling,
    _stopped_on,
)
from promptpotter.application.commands import launching
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.initialization import mint, open_cycle
from promptpotter.application.initialization.wiring import declare_run_wiring
from promptpotter.application.jobs.launcher import admission
from promptpotter.application.jobs.launcher.admission import paid_pass
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.run_stop import budget_stop
from promptpotter.application.runner.loop import pause_round
from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import ChangeRunLimitsPayload
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import Hold, StandingBudgetRecord
from promptpotter.domain.spend import CYCLE_AXES, MONEY_AXES, Budget, HeldBudget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.read_model import Log, ledger_log
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.wallet_store import CHARGES_FILE, ChargeBook
from promptpotter.shared.measurement_context import MeasurementRole


async def test_a_ctrl_c_at_the_launchs_first_await_pauses_it_on_the_wiring_it_declared(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The close declares its stop on the run's wiring, so the wiring stands before anything awaits.
    def interrupted(*_args: object, **_kwargs: object) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(open_cycle, "refresh_rates", interrupted)
    ran = await world.campaign(rounds=0)
    assert ran.result.end.reason is StopReason.PAUSED, (
        f"a Ctrl+C before the launch priced its cells ended it {ran.result.end.reason}"
    )


def _admissions(monkeypatch: pytest.MonkeyPatch) -> list[collections.Counter[str]]:
    """Each admission's appends, by the file each lands on (the account's book or a ledger), and
    its reads of the account's money."""
    admissions: list[collections.Counter[str]] = []
    admit, append, read, live = admission.admit_job, Log.append, ChargeBook.money, [False]

    def admitting(*args: Any, **kwargs: Any) -> Any:
        admissions.append(collections.Counter())
        live[0] = True
        try:
            return admit(*args, **kwargs)
        finally:
            live[0] = False

    def appending(log: Log[Any], *rows: Any, **kwargs: Any) -> Any:
        if live[0]:
            admissions[-1]["book" if log.path.name == CHARGES_FILE else log.path.name] += 1
        return append(log, *rows, **kwargs)

    def reading(charges: ChargeBook) -> Any:
        if live[0]:
            admissions[-1]["money"] += 1
        return read(charges)

    monkeypatch.setattr(admission, "admit_job", admitting)
    monkeypatch.setattr(launching, "admit_job", admitting)
    monkeypatch.setattr(Log, "append", appending)
    monkeypatch.setattr(ChargeBook, "money", reading)
    return admissions


async def test_an_admission_on_a_cycle_is_one_book_write_and_no_ledger_line(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A resume's launch and a scoring pass each admit on a cycle its opener already holds.
    ran = await world.campaign(rounds=0)
    admissions = _admissions(monkeypatch)
    await world.resume(ran.hop)
    async with paid_pass(
        stores=world.stores,
        pass_kind=MeasurementRole.BENCH,
        at=world.stores.campaigns.campaign_cycle(ran.hop),
        declared=Budget(),
        sends=(),
    ):
        pass
    # Its admit line lands on the box log, through the same appender.
    assert [dict(counted) for counted in admissions] == [{"book": 1, "money": 1, BOX_LOG_FILE: 1}] * 2, (
        f"an admission wrote {admissions}, not one book write and no ledger line on one money read"
    )
    # Its control: a line on the cycle's ledger lands through the `Log.append` the spy counts.
    ledger = ledger_log(world.stores.campaigns.ledger(ran.hop))
    assert type(ledger) is Log, "vacuous: a ledger line lands past the spy"


async def test_a_fresh_mint_holds_its_reserve_from_its_ask_and_its_land_files_its_claim(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Held from its ask, no ask admitted later takes its room, so its LAND refuses nothing (a torn mint).
    filed: list[tuple[bool, list[str]]] = []
    append, land, landing_now = Log.append, admission.land_admitted, [False]

    def appending(log: Log[Any], *rows: Any, **kwargs: Any) -> Any:
        if log.path.name == CHARGES_FILE and isinstance(rows[0], Hold):
            filed.append((landing_now[0], [row.on for row in rows]))
        return append(log, *rows, **kwargs)

    def landing(*args: Any, **kwargs: Any) -> None:
        landing_now[0] = True
        land(*args, **kwargs)
        landing_now[0] = False

    monkeypatch.setattr(Log, "append", appending)
    monkeypatch.setattr(mint, "land_admitted", landing)
    await world.campaign(rounds=0)
    at_ask = [on for landed, on in filed if not landed]
    at_land = [on for landed, on in filed if landed]
    assert at_ask[:1] == [["account"]], f"a fresh mint held no reserve at its ask: {filed}"
    assert [on[:1] for on in at_land] == [["cycle"]], f"a fresh mint's LAND filed {at_land}, not its claim once"


def test_a_launch_moving_its_campaigns_ceiling_reshares_it_in_its_one_book_write(
    built_stores: Stores, world: World, ran_24: Shared, shared_ceiling: _SharedCeiling, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Fork b's $1.00 raises the ceiling fork a's $0.50 set, re-sharing it over the live cycles.
    _, launch, _, _ = shared_ceiling
    _, fork_a, fork_b, _ = _line(world, 3, ran_24)
    launch(fork_a, 0.5)
    admissions = _admissions(monkeypatch)
    launch(fork_b, 1.0)
    ceiling = built_stores.campaigns.read_ceiling(_at(built_stores, fork_b).campaign.campaign_id)
    assert ceiling is not None and ceiling.bound.usd == 1.0, "vacuous: the launch moved no ceiling"
    # Its live sibling's claim is read off the one money read, never a read of its own.
    assert [dict(counted) for counted in admissions] == [{"book": 1, "money": 1, BOX_LOG_FILE: 1}], (
        f"a launch re-sharing its ceiling wrote {admissions}, not one book write on one money read"
    )


async def test_a_launch_sweeps_no_ceiling_its_cycle_declared(world: World) -> None:
    # The declared ceiling lives on the ledger alone, so a relaunch's flag sweep cannot take it.
    paused = await world.campaign(rounds=3, rows=24, step_rounds=1)
    hop = paused.hop
    capped = ChangeRunLimitsPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, budget=Budget(rounds=1))
    await CommandDispatcher(world.stores).dispatch(CommandCall(capped, door=Door.HOST))
    resumed = await world.resume(hop)
    # Round 1 crowns its child over the adopted: the run ends on its round cap.
    assert resumed.result.end.reason is StopReason.ROUNDS_BUDGET
    assert world.stores.campaigns.standing_rounds(hop, moment=None).last_closed == 1, (
        "a launch swept the ceiling: its run went on past the declared round cap"
    )


async def test_a_launch_admitted_below_its_declared_cap_reads_one_budget(world: World) -> None:
    # The admitted cap is run state on the span: the wiring, the loop's stop and the close read it.
    ran = await world.campaign(rounds=3, rows=24, budget=Budget(rounds=1))
    stores, at = world.stores, ran.session.at
    limits = stores.campaigns.run_limits(at)
    assert limits is not None
    read = (limits.budget.rounds, ran.result.final.round_budget, ran.result.end.reason)
    assert read == (1, 1, StopReason.ROUNDS_BUDGET), f"a launch admitted at 1 round read {read}"
    assert stores.campaigns.standing_rounds(ran.hop, moment=None).last_closed == 1
    assert cycle_config(stores, at).config.optimization.budget.rounds == 3, (
        "the run's admitted cap was written onto the config, which keeps the one it declared"
    )


def test_a_mid_run_ceiling_reaches_the_running_book_and_the_loop(built_stores: Stores, offline: Router) -> None:
    # The declared ceiling lives on the ledger alone, so a launch's flag sweep cannot take it.
    campaigns = built_stores.campaigns
    session = _minted(built_stores, offline)
    hop = session.hop
    cycle_dir = campaigns.cycle_dir(hop)
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    declared = _held(built_stores, jobs, Budget())

    def declare(budget: Budget) -> None:
        # Money binds on the cycle's share, the rest on its own axes: both records, both live.
        campaigns.append(hop, StandingBudgetRecord(budget=budget.only(CYCLE_AXES)))
        claimed(built_stores, hop, declared.job_id, budget.only(MONEY_AXES))

    _sent_on(built_stores, CycleEventLog.open(CycleDir(cycle_dir)), 1.0, input_tokens=9_000)
    book = _armed(built_stores, hop, declared)
    assert budget_stop(book) is None, (
        "a run that declared NOTHING still holds a book, which stays silent until a ceiling exists"
    )
    declare(Budget(usd=0.50))
    assert _stopped_on(book) is StopReason.SPEND_BUDGET, "a mid-run ceiling reached no book"
    declare(Budget(tokens=5_000))
    assert _stopped_on(book) is StopReason.TOKEN_BUDGET, "a token ceiling bound nothing"
    declare_run_wiring(session, Budget(usd=0.025, rounds=50))
    declare(Budget(rounds=3))
    pause_at = pause_round(session)
    assert (session.run_budget().rounds, pause_at) == (3, None), "a mid-run round cap reached no loop"
    assert budget_stop(book) is None, "a lifted ceiling still governed the run"
    # Another PROCESS's reshare lands on the account's book, behind this process's own write of it.
    on = built_stores.charges.held_on(campaigns.ledger(hop))
    ChargeBook(built_stores.charges.account_dir).file(Hold.claim(declared.job_id, on, Budget(usd=0.50)))
    assert _stopped_on(book) is StopReason.SPEND_BUDGET, (
        "a share another process moved was hidden from the running book"
    )
    declare(Budget(rounds=UNBOUNDED))
    assert session.run_budget().rounds is None, (
        "a LIFT of the round cap reads as no cap, never a fall back to the config's"
    )


def test_moving_one_ceiling_leaves_the_other_at_its_launch_cap(built_stores: Stores, offline: Router) -> None:
    moved = _minted(built_stores, offline).hop
    moved_on = CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(moved)))
    _sent_on(built_stores, moved_on, 0.10, input_tokens=210_000)
    registry = JobRegistry(built_stores.jobs_dir, capacity=lambda _live: 1)
    job = registry.request_slot(
        user_id="default",
        principal_id="default",
        workspace=built_stores.campaigns.workspace,
        holder=CampaignLaunch("ds1", slot="machine"),
        hop=moved,
    )
    _admitted(built_stores, registry, job.job_id, Budget(usd=0.30, tokens=5_000_000))
    caps = HeldBudget(
        admitted=Budget(usd=0.30, tokens=210_000),
        standing=Budget(),
        job_id=job.job_id,
        share=Budget(usd=0.30, tokens=210_000),
        step_rounds=None,
    )
    moved_book = _armed(built_stores, moved, caps)
    assert _stopped_on(moved_book) is StopReason.TOKEN_BUDGET, "the token ceiling bound nothing"
    dispatcher = CommandDispatcher(built_stores, registry)
    armed = _change_run_limits(dispatcher, moved, Budget(usd=0.50))
    assert armed.usd == pytest.approx(0.50), "the change armed no ceiling a replay could stop the run at"
    assert _stopped_on(moved_book) is StopReason.TOKEN_BUDGET, "a USD raise lifted the token ceiling"
    assert moved_book.allotment.usd == pytest.approx(0.50), (
        "$0.50 ceiling, $0.10 of it this cycle's own: the running book binds another share"
    )
    _change_run_limits(dispatcher, moved, Budget(usd=UNBOUNDED))
    assert moved_book.allotment.usd is None, "a lifted ceiling still bounds the running share"
