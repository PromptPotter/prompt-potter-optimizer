"""A run a refusal ended mid-walk files nothing once it returns
(`application/scoring/closed_rounds.py::files_due`)."""

import asyncio

import httpx
import pytest
from world import Shared, World, shared_run

from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import SetSampleLookaheadPayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.phases import StopReason
from promptpotter.infrastructure.store.stores import Stores


def _answers(stores: Stores) -> dict[str, str]:
    """Each answer the archive holds, by its config key."""
    archive = stores.archive
    return {a.answer: a.config_key for entry in archive.list_all() for a in archive.population(entry)}


async def _filed_after_its_end(world: World, hop: CycleHop) -> list[str]:
    """What grew, its run returned, across loop turns: a call that outlived its phase files late."""

    def grown() -> tuple[int, int, int]:
        return (
            world.stores.campaigns.ledger(hop).stat().st_size,
            world.stores.charges.path.stat().st_size,
            len(_answers(world.stores)),
        )

    ended = grown()
    for _ in range(64):
        await asyncio.sleep(0)
    return [
        name for name, was, now in zip(("ledger", "charge book", "archive"), ended, grown(), strict=True) if now != was
    ]


# The answer after which the next cell sent is refused: its walk takes the refusal after its race has
# eliminated a walk whose calls, sent ahead, are still out (red at a base that left them out).
_REFUSED_AFTER = 20


async def _refused_mid_walk(world: World, after: int = _REFUSED_AFTER) -> tuple[CycleHop, dict[str, str]]:
    """CAPO under the press `:89` presses, on the world's own connector (it cannot cancel), refused for credit
    (a 402) after *after* answers with calls out: the run and the answers filed before it."""
    hop = (await world.campaign("capo", rows=32, step_rounds=0)).hop
    pressed = SetSampleLookaheadPayload(address=hop.address, cells=4, abreast="all", auto=True)
    await CommandDispatcher(world.stores).dispatch(CommandCall(pressed, door=Door.TERMINAL))
    backend, before, answered = world.net.backend, _answers(world.stores), []

    async def refuse() -> None:
        answered.append(len(backend.out))
        if len(answered) == after:
            backend.faults["/matches"] = [httpx.Response(402, json={"detail": "Insufficient credits"})]

    backend.before_answer, backend.lag = refuse, 3
    ran = await world.resume(hop)
    assert ran.result.end.reason is StopReason.PROVIDER_CREDIT, f"guard: the run ended {ran.result.end.reason}"
    # `answered` counts the cell being answered, so a call out beside it reads above one.
    assert answered[after - 1] > 1, "guard: no other call was out as the refusal was armed"
    return hop, before


@pytest.fixture(scope="module")
def refused_mid_walk(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """`_refused_mid_walk` at `_REFUSED_AFTER`, run once for the module (~2.2 s, ~25 ms a fact adopting it): its hop,
    the answers filed before its resume, and what grew once that resume returned, read in its own loop."""

    async def act(world: World) -> tuple[CycleHop, dict[str, str], list[str]]:
        hop, before = await _refused_mid_walk(world)
        return hop, before, await _filed_after_its_end(world, hop)

    return shared_run(tmp_path_factory, act)


def test_a_run_a_refusal_ended_files_nothing_once_it_returns(refused_mid_walk: Shared) -> None:
    _, _, grew = refused_mid_walk.made
    assert grew == [], "a call outlived its run and filed after it ended"
