"""A round closed and filed on a run: an authored round, a round file the disk refuses, a record's
wording, a walk's untaken buys (`application/scoring/closed_rounds.py::files_due`)."""

import asyncio
import dataclasses
from pathlib import Path
from types import MappingProxyType
from typing import Any

import httpx
import pytest
from factories import ledger_records
from world import Shared, World, shared_run

from promptpotter import connectors
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.scoring import closed_rounds
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain.arm_reading import ArmReading, sent_nothing
from promptpotter.domain.arms import Cut
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import PauseCyclePayload, SetSampleLookaheadPayload, SubmittedArm
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.phases import StopReason
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.passes import SampleScoredRecord, SampleStartedRecord, UntakenBoughtRecord
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord, RoundWarningRecord
from promptpotter.domain.spend_rollup import BilledSpend
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.stores import Stores


@pytest.mark.usefixtures("optimizing_memory")
async def test_an_authored_round_measures_the_operators_arm_and_asks_no_proposer(world: World) -> None:
    # The world holds the round for its arms, answered at the hold the run's own ledger reads.
    measured: list[str] = []

    def operator_solves(prompt: str, _query: str) -> bool:
        measured.append(prompt)
        return "Operator" in prompt

    wrote = SubmittedArm(
        prompt_fields={"llm_only": {"instruction": "Operator wrote this."}},
        changes_description="the operator's own wording",
    )
    ran = await world.authored([wrote], operator_solves)
    # The seat is the whole proposer side: no critique, no L2 or L3 reads what it would write.
    asked = [body.get("response_format", {}).get("json_schema", {}).get("name") for body in world.net.llm.sent]
    assert asked == [], f"an authored campaign billed the optimizer: {asked}"
    closed = [r for r in world.records(ran.hop) if isinstance(r, RoundClosedRecord) and r.round == 1]
    assert closed, "the authored round never closed"
    [arm] = closed[-1].proposed.values()
    assert arm.individual.prompts["llm_only"].fields["instruction"] == "Operator wrote this.", "the operator's arm ran"
    assert any("Operator wrote this." in prompt for prompt in measured), "it was measured"
    assert [made.mode for made in arm.individual.lineage.variations] == ["operator"]


async def test_a_round_file_the_disk_refuses_is_one_warning_and_the_next_round_files_its_own(
    monkeypatch: pytest.MonkeyPatch, world: World
) -> None:
    # Round 2, on a resume, closes over the round 1 whose file the disk refused.
    def refusing(path: Path, data: Any) -> None:
        if path.name == "round_0001.json":
            raise OSError("full")
        write_json(path, data)

    with monkeypatch.context() as unwritable:
        unwritable.setattr(closed_rounds, "write_json", refusing)
        hop = (await world.campaign("capo", rounds=2, step_rounds=1)).hop
    await world.resume(hop)
    records = world.records(hop)
    warned = [r.kind for r in records if isinstance(r, RoundWarningRecord)]
    closed = [r.round for r in records if isinstance(r, RoundClosedRecord)]
    assert warned == ["derived_file_stale"] and closed == [0, 1, 2], (
        "a round file's disk fault unwound its close or went unreported"
    )
    round_files = world.stores.campaigns.layout(hop)
    assert round_files.round_file(2).exists(), "a round file's disk fault stopped the next"


async def test_a_cell_started_under_an_every_round_press_is_filed_as_standing(world: World) -> None:
    hop = await world.minted()
    pressed = SetSampleLookaheadPayload(**hop.model_dump(), cells=2, auto=True)
    await CommandDispatcher(world.stores).dispatch(CommandCall(pressed, door=Door.TERMINAL))
    await world.resume(hop)
    started = [r for r in world.records(hop) if isinstance(r, SampleStartedRecord)]
    armed = [r for r in started if r.sample_lookahead > 1]
    assert armed, "vacuous: no cell started under the press"
    assert not any(r.lookahead_expires for r in armed), "an every-round press was filed as expiring"


async def test_a_cancelling_connector_names_the_cells_its_decided_walks_bought_untaken(world: World) -> None:
    # Where a cancel stops the bill, no call is waited out, so the naming rides every exit.
    table, origins = connectors.CONNECTORS._loaded
    cancelling = {n: dataclasses.replace(c, cancel_stops_billing=True) for n, c in table.items()}
    with pytest.MonkeyPatch.context() as mp:
        loaded = (MappingProxyType(cancelling), origins)
        mp.setitem(connectors.CONNECTORS.__dict__, "_loaded", loaded)
        hop = (await world.campaign("capo", rows=32, step_rounds=0)).hop
        pressed = SetSampleLookaheadPayload(**hop.model_dump(), cells=4, abreast="all", auto=True)
        await CommandDispatcher(world.stores).dispatch(CommandCall(pressed, door=Door.TERMINAL))
        await world.resume(hop)
    named = [a for r in world.records(hop) if isinstance(r, UntakenBoughtRecord) for a in r.answers]
    assert named, "a decided walk's bought-and-untaken cells stayed the campaign's own memory"
    assert await _filed_after_its_end(world, hop) == [], "guard: a cancelled call filed after its run ended"


def _answers(stores: Stores) -> dict[str, str]:
    """Each answer the archive holds, by its config key."""
    archive = stores.archive
    return {a.answer: a.config_key for entry in archive.list_all() for a in archive.population(entry)}


def _decided(records: list[CycleRecord]) -> set[str]:
    """The arms its race eliminated: walks decided while the round still ran."""
    return {
        r.arm for r in records if isinstance(r, ArmRecord) and isinstance(r.state, Cut) and r.state.kind == "eliminated"
    }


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
    pressed = SetSampleLookaheadPayload(**hop.model_dump(), cells=4, abreast="all", auto=True)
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


def test_a_refusal_names_every_answer_a_walk_decided_before_it_bought_and_none_took(refused_mid_walk: Shared) -> None:
    hop, before, _ = refused_mid_walk.made
    with refused_mid_walk.reading() as stores:
        records, filed = ledger_records(stores.campaigns.ledger(hop)), _answers(stores)
    taken = {r.result.facts.answer for r in records if isinstance(r, SampleScoredRecord)}
    decided = _decided(records)
    theirs = {
        filed[a]
        for r in records
        if isinstance(r, SampleScoredRecord) and r.individual_id in decided
        for a in [r.result.facts.answer]
        if a in filed
    }
    untaken = {a for a, key in filed.items() if a not in before and key in theirs and a not in taken}
    named = {a for r in records if isinstance(r, UntakenBoughtRecord) for a in r.answers}
    assert untaken, "vacuous: the decided walk bought no cell it never took"
    assert untaken <= named, (
        f"{len(untaken - named)} answers a decided walk bought untaken stayed the campaign's memory"
    )


def test_a_run_a_refusal_ended_files_nothing_once_it_returns(refused_mid_walk: Shared) -> None:
    _, _, grew = refused_mid_walk.made
    assert grew == [], "a call outlived its run and filed after it ended"


def _reads(world: World, hop: CycleHop, rnd: int) -> list[ArmReading]:
    """Round *rnd*'s arms as its closed series serves them."""
    dash = served_dashboard(world.stores, hop)
    assert isinstance(dash, ServedDashboard), "guard: the dashboard is warm"
    [closed] = [r for r in dash.rounds if r.round == rnd]
    return [c.reading for c in closed.candidates]


def _no_false_zero(reading: ArmReading) -> str | None:
    """Why *reading*, an arm with a launch line no replayed row answered, serves the empty bill, else ``None``."""
    if not reading.launches_unreplayed:
        return f"{reading.arm.label} read {reading.launches_unreplayed} launch lines not answered replayed"
    return f"{reading.arm.label} served the empty bill" if reading.spend == BilledSpend.empty() else None


async def test_a_walk_stopped_ahead_of_its_turn_names_every_send_on_a_launch_line(world: World) -> None:
    # Refused on its third answer, walks not yet seated hold sends out: each is its launch's, so files there.
    hop, _ = await _refused_mid_walk(world, after=3)
    lines = sum(isinstance(r, SampleStartedRecord) and r.round == 1 for r in world.records(hop))
    asked = sum(n == 1 for _, _, n in world.net.backend.sent)
    assert lines >= asked, f"round 1 sent {asked} cells and filed {lines} launch lines"


async def test_a_stop_with_calls_out_then_a_resume_serves_each_arm_it_sent_on_null_or_its_bill(
    world: World, refused_mid_walk: Shared
) -> None:
    adopted, (hop, _, _) = world.adopt(refused_mid_walk), refused_mid_walk.made
    sent = {r.individual_id for r in adopted.records(hop) if isinstance(r, SampleStartedRecord) and r.round == 1}
    live: list[ArmReading] = []

    async def read_live() -> None:
        if not live:
            dash = served_dashboard(adopted.stores, hop)
            assert isinstance(dash, ServedDashboard), "guard: the dashboard is warm"
            live.extend(c.reading for c in dash.current_round.candidates if c.reading.arm.key in sent)

    # Resumed on the lag its refused launch ran at.
    adopted.net.backend.before_answer, adopted.net.backend.lag = read_live, 3
    await adopted.resume(hop)
    closed = [r for r in _reads(adopted, hop, 1) if r.arm.key in sent]
    assert live and closed, "vacuous: no arm the stopped launch sent on was read"
    assert [w for w in map(_no_false_zero, [*live, *closed]) if w] == []


async def test_an_arm_no_call_names_whose_cells_a_pause_left_sent_ahead_serves_null_never_the_empty_bill(
    world: World,
) -> None:
    # Round 2 re-races arms whose rows all replay, so no call names them: only a launch line no replayed row
    # answered parts one that may have paid from a measured $0 (`arm_reading.py::sent_nothing`).
    hop = (await world.campaign("capo", rounds=2, rows=32, step_rounds=0)).hop
    pressed = SetSampleLookaheadPayload(**hop.model_dump(), cells=4, abreast="all", auto=True)
    await CommandDispatcher(world.stores).dispatch(CommandCall(pressed, door=Door.TERMINAL))
    paused = False

    async def pause_inside_round_two() -> None:
        # Pressed as a cell of round 2's walk is answered, its arms standing (`offline_run.py::pausing_in_walk`).
        nonlocal paused
        if paused or current_round() != 2:
            return
        if world.stores.campaigns.standing_rounds(hop, moment=None).proposals.get(2) is None:
            return
        paused = True
        pause = PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
        await CommandDispatcher(world.stores).dispatch(CommandCall(pause, door=Door.TERMINAL))

    world.net.backend.before_answer = pause_inside_round_two
    ran = await world.resume(hop)
    assert ran.result.end.reason is StopReason.PAUSED, f"guard: the run ended {ran.result.end.reason}"
    world.net.backend.before_answer = None
    await world.resume(hop)
    calls = world.stores.campaigns.spend(hop, LEDGER_SPEND, moment=None).by_round[2]
    assert not calls.arm_unknown, "guard: which arm paid is unknown, so every arm serves null"
    unnamed = [
        r
        for r in _reads(world, hop, 2)
        if calls.own_bill(r.arm.key) is None
        and r.launches_unreplayed
        and sent_nothing(r.samples, 0, verify=r.verify, bench=r.bench)
    ]
    assert unnamed, "vacuous: no arm replayed whole, no call naming it, with a line no replayed row answered"
    assert [w for w in map(_no_false_zero, unnamed) if w] == []


def _replayed(readings: list[ArmReading]) -> list[ArmReading]:
    return [r for r in readings if r.samples.scored and r.samples.cached == r.samples.scored]


@pytest.mark.usefixtures("optimizing_memory")
async def test_a_forks_cut_round_serves_each_arm_its_parent_sent_on_null_or_its_bill(
    world: World, line: Shared
) -> None:
    # A fork's fold stands on its parent's state at the cut, the span its spend line sums (`fork_chain`).
    adopted, (hop, _) = world.adopt(line), line.made
    fork = (await adopted.fork(hop, 1)).hop
    replayed = _replayed(_reads(adopted, fork, 1))
    assert replayed, "vacuous: the fork re-read no arm whole off the archive"
    assert [w for w in map(_no_false_zero, replayed) if w] == []


async def test_a_second_campaign_over_banked_cells_reads_each_line_answered_replayed(world: World) -> None:
    await world.campaign("potter", rounds=0, rows=32)
    again = (await world.campaign("potter", rounds=0, rows=32)).hop
    [origin] = _reads(world, again, 0)
    assert origin.samples.cached == origin.samples.scored, f"guard: the second campaign bought {origin.samples}"
    assert origin.launches_unreplayed == 0, f"{origin.launches_unreplayed} replayed lines read as sends"
