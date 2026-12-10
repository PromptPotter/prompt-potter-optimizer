"""A round the budget cuts, under a strict or an off panel gate (`application/run_stop.py::panel_gate_tripped`)."""

from world import World

from promptpotter.domain.spend import Budget
from promptpotter.domain.stop import CycleResult

# A world cell priced at 1.0 USD (`FakeBackend.cell_usd`), held at the $0.0193 the world's backend
# serves; the origin's walk is 24 cells. The bench's set-aside ($11.00 at this price) and the cells
# themselves are what the share counts. The proposer's calls stay at $0 (their model is unlisted),
# which keeps the cut on the cells.
_CELL_USD = 1.0


_ORIGIN_CELLS = 24


async def _cut_after(world: World, usd_past_origin: int, panel_gate: str) -> CycleResult:
    """A 3-round campaign whose share is the origin's cells plus *usd_past_origin* less half a
    cell, the bench's $11 set-aside among them. The cut lands somewhere in a round (16 cells fly
    at once), never at its nth cell, so a fact reads the stop and the rounds that stood. One cut
    a fact: the archive is the dataset's, so a second campaign would read the first's cells free."""
    usd = (_ORIGIN_CELLS + usd_past_origin) * _CELL_USD - _CELL_USD / 2
    # The cut's stop and its spend under the share are `capped_leg`'s.
    ran = await world.campaign(rounds=3, cell_usd=_CELL_USD, panel_gate=panel_gate, budget=Budget(usd=usd))
    return ran.result


async def test_a_round_the_budget_cuts_under_a_strict_panel_gate_halts_on_the_round_before_it(world: World) -> None:
    # Cut in round 1: the origin alone stands.
    assert (await _cut_after(world, 52, "strict")).n_rounds_after_origin == 0, "an arm was crowned on a holed panel"


async def test_a_round_the_budget_cuts_past_an_off_panel_gate_elects_and_stands_once_closed(world: World) -> None:
    # The same cut under `off` elects what the round read, and the round stands.
    assert (await _cut_after(world, 52, "off")).n_rounds_after_origin == 1, (
        "a round closes at its election, so the stop that follows keeps it"
    )


async def test_a_second_round_the_budget_cuts_halts_on_its_first_under_a_strict_panel_gate(world: World) -> None:
    assert (await _cut_after(world, 70, "strict")).n_rounds_after_origin == 1


async def test_a_second_round_the_budget_cuts_stands_once_closed_under_an_off_panel_gate(world: World) -> None:
    assert (await _cut_after(world, 70, "off")).n_rounds_after_origin == 2


async def test_a_round_cut_before_an_arm_was_read_stands_no_round_under_an_off_panel_gate(world: World) -> None:
    # Cut 5 cells into round 1: no arm has a panel its selector could elect on.
    assert (await _cut_after(world, 16, "off")).n_rounds_after_origin == 0, (
        "a cut round stood with no arm its selector could read"
    )
