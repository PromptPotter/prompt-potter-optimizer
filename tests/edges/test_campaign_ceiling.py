"""A campaign's ceiling (`domain/spend.py`): the stop it reads across a relaunch."""

from world import World

from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import ChangeRunLimitsPayload
from promptpotter.domain.phases import StopReason
from promptpotter.domain.spend import Budget


async def test_a_launch_sweeps_no_ceiling_its_cycle_declared(world: World) -> None:
    # The declared ceiling lives on the ledger alone, so a relaunch's flag sweep cannot take it.
    paused = await world.campaign(rounds=3, rows=24, step_rounds=1)
    hop = paused.hop
    capped = ChangeRunLimitsPayload(address=hop.address, budget=Budget(rounds=1))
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
