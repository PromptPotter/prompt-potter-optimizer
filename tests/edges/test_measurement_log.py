"""A dataset scope's measurement log (`application/views/measurement_log.py`): it holds no criterion of
its own, so each measurement reads under the campaign that bought it, and one no campaign claims reads ungraded
(`read_params.py::DatasetCellsParams`)."""

import asyncio

import pytest
from offline_run import DATASET, campaign_config, stated
from world import Ran, Script, World

from promptpotter.application.caller import Caller
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.read_params import DatasetCellsParams
from promptpotter.domain.cell_rows import CellsResponse
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.shared.errors import ConflictError

# The fewest rows a split leaves a search to draw from.
_ROWS = 24
_MATCH = "label_match(predicted, ground_truth)"
_HALVED = {"per_sample": _MATCH, "per_cell": "fitness / 2"}


def _origin(world: World, scoring: dict[str, str], temperature: float) -> Ran:
    """A campaign's origin measured under *scoring*; *temperature* keys its cells, so it buys its own."""
    config = campaign_config("potter", 0, bench_trigger="at_end").model_copy(
        update={"scoring": scoring, "pipeline_overlay": {"llm_only": NodeCall(temperature=temperature)}}
    )
    world._lay(Script(config, _ROWS))  # `World.campaign` states no criterion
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
    dials = {"per_sample": f"1 - {_MATCH}", "dials": "tokens=0.5"}
    ours, theirs = (_origin(world, scoring, t).hop.campaign_id for scoring, t in ((dials, 0.1), (_HALVED, 0.2)))
    with pytest.raises(ConflictError) as refused:
        _log(world)
    assert refused.value.code == "log_criteria_differ"
    named = refused.value.details["campaigns_by_scorer"]
    assert sorted(named.values()) == sorted([[ours], [theirs]]), named
    whole, halved = _log(world, ours), _log(world, theirs)
    assert whole.total_measurements == halved.total_measurements > 0
    # A deleted campaign's cells outlive it in the archive, and no record says what graded them: each is served
    # ungraded and counted. What stands reads under the criterion its campaign locked, dials and all, never the
    # definition's live block (a level no campaign ran on). A dataset scope holds the bench's cells beside the
    # search's, a campaign's its search alone.
    assert world.stores.campaigns.delete_campaign(theirs, keep_results=False)
    own, log = _log(world, ours), _log(world)
    assert {(c.position, c.fitness) for c in own.cells} <= {(c.position, c.fitness) for c in log.cells}
    assert log.ungraded_measurements == log.total_measurements > 0, "an unclaimed cell was graded or went uncounted"
    assert log.scale_thresholds == own.scale_thresholds
