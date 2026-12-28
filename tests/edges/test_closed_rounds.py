"""A run a refusal ended mid-walk files nothing once it returns
(`application/scoring/closed_rounds.py::files_due`)."""

import asyncio

import httpx
from world import World

from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import SetSampleLookaheadPayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.phases import StopReason


async def _filed_after_its_end(world: World, hop: CycleHop) -> list[str]:
    """What grew, its run returned, across loop turns: a call that outlived its phase files late."""

    def grown() -> tuple[int, int, int]:
        archive = world.stores.archive
        return (
            world.stores.campaigns.ledger(hop).stat().st_size,
            world.stores.charges.path.stat().st_size,
            sum(len(archive.population(entry)) for entry in archive.list_all()),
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


# CAPO pressed 4 cells abreast, on the world's own connector (it cannot cancel), refused for credit (a 402).
async def test_a_run_a_refusal_ended_files_nothing_once_it_returns(world: World) -> None:
    hop = (await world.campaign("capo", rows=32, step_rounds=0)).hop
    pressed = SetSampleLookaheadPayload(address=hop.address, cells=4, abreast="all", auto=True)
    await CommandDispatcher(world.stores).dispatch(CommandCall(pressed, door=Door.TERMINAL))
    backend, answered = world.net.backend, list[int]()

    async def refuse() -> None:
        answered.append(len(backend.out))
        if len(answered) == _REFUSED_AFTER:
            backend.faults["/matches"] = [httpx.Response(402, json={"detail": "Insufficient credits"})]

    backend.before_answer, backend.lag = refuse, 3
    ran = await world.resume(hop)
    assert ran.result.end.reason is StopReason.PROVIDER_CREDIT, f"guard: the run ended {ran.result.end.reason}"
    # `answered` counts the cell being answered, so a call out beside it reads above one.
    assert answered[_REFUSED_AFTER - 1] > 1, "guard: no other call was out as the refusal was armed"
    assert await _filed_after_its_end(world, hop) == [], "a call outlived its run and filed after it ended"
