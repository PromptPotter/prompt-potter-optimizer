"""A launch's refusals (`jobs/launcher/admission.py`): a bank holding a gold outside its matcher's contract is
never graded."""

from typing import Any

import pytest
from offline_run import DATASET, campaign_config, stand_in_fetch, stated, synthetic_rows, text_templates
from world import World

from edges.factories import revise_matcher
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.scoring.formula.matchers import FUNCTIONS
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.shared.errors import PayloadInvalidError

_EM = "em_match(predicted, ground_truth)"


async def test_a_refused_bank_is_never_graded_and_the_same_bank_less_that_row_is(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = campaign_config("potter", 0, bench_trigger="at_end")
    em = stated(config.model_copy(update={"evaluator": {**config.evaluator, "fitness": f"clamp({_EM})"}}))
    score, graded = FUNCTIONS.table["em_match"].call, []

    def spied(*said: Any) -> float:
        graded.append(said)
        return score(*said)

    revise_matcher(monkeypatch, "em_match", call=spied)
    rows = synthetic_rows(24)
    world.net.scripted(world.scratch / "requests", text_templates(config), rows)
    outside = rows[7].model_copy(update={"ground_truth": "A"})
    for bank, refused in (([*rows[:7], outside, *rows[8:]], "gold_outside_contract"), ([*rows[:7], *rows[8:]], None)):
        stand_in_fetch(world.stores, bank)
        code = None
        try:
            await run_campaign(DATASET, em, stores=world.stores, budget=Budget(), mode=RunMode())
        except PayloadInvalidError as exc:
            code = exc.code
        assert (code, bool(graded)) == (refused, refused is None), f"{len(bank)} rows: {code}, {len(graded)} graded"
