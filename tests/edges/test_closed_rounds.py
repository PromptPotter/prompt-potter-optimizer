"""A round closed and filed on a run: an authored round, a round file the disk refuses, a record's
wording, a walk's untaken buys (`application/scoring/closed_rounds.py::files_due`)."""

import dataclasses
from pathlib import Path
from types import MappingProxyType
from typing import Any

import pytest
from world import World

from promptpotter import connectors
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.scoring import closed_rounds
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import SetSampleLookaheadPayload, SubmittedArm
from promptpotter.domain.records.passes import SampleStartedRecord, UntakenBoughtRecord
from promptpotter.domain.records.rounds import RoundClosedRecord, RoundWarningRecord
from promptpotter.infrastructure.store.io import write_json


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
