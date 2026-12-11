"""A dataset scope's measurement log (`application/views/measurement_log.py`): it holds no criterion of
its own, so each measurement reads under the campaign that bought it, through the one read every door mounts
(`read_params.py::DatasetCellsParams`)."""

import asyncio
import contextlib
import json
import sys
from typing import Any

import pytest
from factories import fact_root
from fastapi.testclient import TestClient
from offline_run import DATASET, campaign_config, stated
from world import Ran, Script, World

from promptpotter.application.caller import Caller
from promptpotter.application.embedded_run import answer_read, run_campaign
from promptpotter.application.host_surface import CallTool, HostSession
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import DatasetCellsParams
from promptpotter.config.settings import settings
from promptpotter.domain.cell_rows import CellsResponse
from promptpotter.domain.command_kinds import ReadKind
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.identity.accounts import build_identity_bundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.store.io import rewrite_lines
from promptpotter.main import app
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import ConflictError, PotterError

# The fewest rows a split leaves a search to draw from.
_ROWS = 24
_MATCH = "label_match(predicted, ground_truth)"
_HALVED = {"per_sample": _MATCH, "per_cell": "fitness / 2"}


def _origin(world: World, scoring: dict[str, str], temperature: float) -> Ran:
    """A campaign's origin measured under *scoring*; *temperature* keys its cells, so it buys its own."""
    config = campaign_config("potter", 0, bench_trigger="at_end").model_copy(
        update={"scoring": scoring, "pipeline_overlay": {"llm_only": NodeCall(temperature=temperature)}}
    )
    world._lay(Script(config, _ROWS, 0))  # `World.campaign` states no criterion
    session, result = asyncio.run(
        run_campaign(
            DATASET,
            stated(config),
            stores=world.stores,
            readout_sink=lambda _line: None,
            budget=Budget(),
            step_rounds=None,
            mode=RunMode(),
        )
    )
    return Ran(session, result)


def _log(world: World, campaign_id: str | None = None) -> CellsResponse:
    asked = DatasetCellsParams(name=DATASET, limit=_ROWS)
    if campaign_id is not None:
        asked = asked.model_copy(update={"scope": "campaign", "campaign_id": campaign_id})
    return asked.answer(Caller(world.stores))


def test_a_dataset_log_refuses_campaigns_locked_on_two_criteria_and_each_campaign_scope_reads(world: World) -> None:
    # Graded under one of them, the other campaign's cells would read a fitness no run of theirs decided on.
    ours, theirs = (
        _origin(world, scoring, t).hop.campaign_id for scoring, t in (({"per_sample": _MATCH}, 0.1), (_HALVED, 0.2))
    )
    with pytest.raises(ConflictError) as refused:
        _log(world)
    assert refused.value.code == "log_criteria_differ"
    named = refused.value.details["campaigns_by_scorer"]
    assert sorted(named.values()) == sorted([[ours], [theirs]]), named
    whole, halved = _log(world, ours), _log(world, theirs)
    assert whole.total_measurements == halved.total_measurements > 0


def test_a_dataset_log_grades_a_dials_campaigns_cells_under_the_criterion_it_locked(world: World) -> None:
    # The definition's live block is another formula: read under it, a level no campaign ran on is served.
    ran = _origin(world, {"per_sample": f"1 - {_MATCH}", "dials": "tokens=0.5"}, 0.1)
    own, log = _log(world, ran.hop.campaign_id), _log(world)
    # A dataset scope holds the bench's cells beside the search's, a campaign's its search alone.
    assert {(c.position, c.fitness) for c in own.cells} <= {(c.position, c.fitness) for c in log.cells}
    assert own.total_measurements > 0 and log.ungraded_measurements == 0
    assert log.scale_thresholds == own.scale_thresholds


def test_a_measurement_no_campaign_claims_is_served_ungraded_and_counted(world: World) -> None:
    # A deleted campaign's cells outlive it in the archive, and no record says what graded them.
    ran = _origin(world, {"per_sample": _MATCH}, 0.1)
    held = _log(world)
    assert held.total_measurements > 0 and held.ungraded_measurements == 0
    assert world.stores.campaigns.delete_campaign(ran.hop.campaign_id, keep_results=False)
    log = _log(world)
    assert (log.total_measurements, log.ungraded_measurements, log.cells) == (0, held.total_measurements, [])
    assert log.fitness_unit is None and log.mean_fitness is None and log.ruler.state == "not_fitted"


def _at_every_door(world: World, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> dict[str, Any]:
    """The dataset log's body, or its refusal's code, as each door serves it on the world's home."""
    asked, caller = DatasetCellsParams(name=DATASET, limit=_ROWS), Caller(world.stores)

    def said(act: Any) -> Any:
        try:
            return asyncio.run(act())
        except PotterError as refused:
            return refused.code

    async def host() -> Any:
        tool = CallTool(ReadKind.DATASET_CELLS.value, {"name": DATASET, "limit": _ROWS})
        return (await HostSession(caller).answer(tool)).value

    async def embedded() -> Any:
        answer = await answer_read(asked, world.stores)
        assert isinstance(answer, CellsResponse)
        return answer.model_dump(mode="json")

    doors = {"host": said(host), "embedded": said(embedded)}
    monkeypatch.setattr(sys, "argv", ["promptpotter", "--json", "measurement-log", DATASET, "--limit", str(_ROWS)])
    capsys.readouterr()
    with contextlib.suppress(SystemExit):  # a refusal exits, its code the last line; a body is printed whole
        cli_main.main()
    out = capsys.readouterr().out
    printed = json.loads(out.splitlines()[-1] if '"code"' in out.splitlines()[-1] else out)
    doors["cli"] = printed.get("code", printed)
    machine = JobRegistry(fact_root().jobs_dir, capacity=lambda _: 1)
    monkeypatch.setattr(app.state, "job_registry", machine, raising=False)
    monkeypatch.setattr(settings, "PROMPTPOTTER_AUTH", "off")
    monkeypatch.setattr(app.state, "root", fact_root(), raising=False)
    signed_in = build_identity_bundle(IdentityPaths(fact_root().projects_root))
    monkeypatch.setattr(app.state, "identity_bundle", signed_in, raising=False)
    served = TestClient(app).get(f"/api/v1/datasets/{DATASET}/cells", params={"limit": _ROWS})
    doors["rest"] = served.json() if served.status_code == 200 else served.json()["code"]
    return doors


def test_every_door_refuses_a_two_criteria_dataset_log_with_one_code(
    world: World, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    for scoring, t in (({"per_sample": _MATCH}, 0.1), (_HALVED, 0.2)):
        _origin(world, scoring, t)
    doors = _at_every_door(world, monkeypatch, capsys)
    assert set(doors.values()) == {"log_criteria_differ"}, doors


def test_an_unreadable_campaign_ledger_is_named_and_its_cells_read_ungraded_at_every_door(
    world: World, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Refusing the whole log hid every other campaign's cells; grading its cells took a criterion nobody resolved.
    torn, _kept = (_origin(world, {"per_sample": _MATCH}, t).hop for t in (0.1, 0.2))
    whole = _log(world)
    assert whole.unreadable_campaigns == {} and whole.ungraded_measurements == 0
    # A fresh file: a ledger index takes a same-inode growth for an append.
    undeclared = '{"record_type": "resolved_run", "a_field_no_build_declares": true}\n'
    rewrite_lines(world.stores.campaigns.layout(torn).ledger, lambda lines: ([*lines, undeclared], None))
    log = _log(world)
    assert log.unreadable_campaigns == {torn.campaign_id: "ledger_unreadable"}, log.unreadable_campaigns
    assert 0 < log.total_measurements < whole.total_measurements, "the readable campaign's cells went with the torn one"
    assert log.total_measurements + log.ungraded_measurements == whole.total_measurements
    doors = _at_every_door(world, monkeypatch, capsys)
    counted = {door: (body["ungraded_measurements"], body["unreadable_campaigns"]) for door, body in doors.items()}
    assert set(map(str, counted.values())) == {str((log.ungraded_measurements, log.unreadable_campaigns))}, counted
