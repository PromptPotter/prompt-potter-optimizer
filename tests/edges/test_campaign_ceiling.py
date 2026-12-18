"""A campaign's ceiling (`domain/spend.py`, `store/wallet_store.py`): the stop it reads, across a
relaunch and mid-run."""

from factories import fact_root
from offline_world import Router
from world import World

from edges.factories import claimed
from edges.spend_world import _armed, _held, _minted, _sent_on, _stopped_on
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.initialization.wiring import declare_run_wiring
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.run_stop import budget_stop
from promptpotter.application.runner.loop import pause_round
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import ChangeRunLimitsPayload
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records.money import StandingBudgetRecord
from promptpotter.domain.spend import CYCLE_AXES, MONEY_AXES, Budget
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook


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
    # A launch admitted below its declared cap: the wiring, the loop's stop and the close read the
    # admitted cap, run state on the span, and the config keeps the one it declared.
    ran = await world.campaign(rounds=3, rows=24, budget=Budget(rounds=1))
    limits = world.stores.campaigns.run_limits(ran.session.at)
    assert limits is not None
    read = (limits.budget.rounds, ran.result.final.round_budget, ran.result.end.reason)
    assert read == (1, 1, StopReason.ROUNDS_BUDGET), f"a launch admitted at 1 round read {read}"
    assert cycle_config(world.stores, ran.session.at).config.optimization.budget.rounds == 3, (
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
    other = ChargeBook(built_stores.charges.account_dir)
    filed = other.money().of_subject("cycle", on, declared.job_id)
    assert filed is not None, "the running job's claim is filed"
    other.file(filed.restated(Budget(usd=0.50)))
    assert _stopped_on(book) is StopReason.SPEND_BUDGET, (
        "a share another process moved was hidden from the running book"
    )
    declare(Budget(rounds=UNBOUNDED))
    assert session.run_budget().rounds is None, (
        "a LIFT of the round cap reads as no cap, never a fall back to the config's"
    )
