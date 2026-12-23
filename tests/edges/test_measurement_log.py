"""A dataset scope's measurement log (`application/views/measurement_log.py`): it holds no criterion of
its own, so each measurement reads under the campaign that bought it, and one no campaign claims reads ungraded
(`read_params.py::DatasetCellsParams`)."""

import asyncio

from offline_run import CRITERION_DIALS, CRITERION_HALVED, DATASET, campaign_config, stated
from world import Ran, Script, World

from promptpotter.application.caller import Caller
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.read_params import DatasetCellsParams
from promptpotter.domain.cell_rows import CellsResponse
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget

# The fewest rows a split leaves a search to draw from.
_ROWS = 24


def _origin(world: World, parts: dict[str, str], temperature: float) -> Ran:
    """A campaign's origin measured under *parts*; *temperature* keys its cells, so it buys its own."""
    config = campaign_config("potter", 0, bench_trigger="at_end")
    config = config.model_copy(
        update={
            "evaluator": {**config.evaluator, **parts},
            "pipeline_overlay": {"llm_only": NodeCall(temperature=temperature)},
        }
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


def test_each_campaign_scope_reads_and_a_deleted_campaigns_cells_are_served_ungraded(world: World) -> None:
    ours, theirs = (_origin(world, *parts).hop.campaign_id for parts in (CRITERION_DIALS, CRITERION_HALVED))
    whole, halved = _log(world, ours), _log(world, theirs)
    assert whole.total_measurements == halved.total_measurements > 0
    # A deleted campaign's cells outlive it in the archive, and no record says what graded them: each is served
    # ungraded and counted. What stands reads under the map its campaign laid, never the definition's live one (a
    # level no campaign ran on). A dataset scope holds the bench's cells beside the
    # search's, a campaign's its search alone.
    assert world.stores.campaigns.delete_campaign(theirs, keep_results=False)
    own, log = _log(world, ours), _log(world)
    assert {(c.position, c.fitness) for c in own.cells} <= {(c.position, c.fitness) for c in log.cells}
    assert log.ungraded_measurements == log.total_measurements > 0, "an unclaimed cell was graded or went uncounted"
    assert log.scale_thresholds == own.scale_thresholds
