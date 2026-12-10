"""A bare-answer backend, the n8n eval harness (`connectors/n8n.py::n8n_wire_adapter`)."""

import asyncio
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
from offline_world import FakeHarness, Router
from pydantic import SecretStr
from world import World

from edges.factories import spend_book
from promptpotter.application.scoring.sample_measurement import measure_sample
from promptpotter.config.settings import settings
from promptpotter.connectors import n8n
from promptpotter.domain.bank import Sample
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.scoring import NO_RESULT, MeasuredCell
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import SendRefusedError

_HARNESS_GOLD = '{"requires_action": ["true"]}'


_HARNESS_CONTRACT = {
    "output_schema": {"type": "object", "properties": {"requires_action": {"type": "string"}}},
    "answer_fields": ["requires_action"],
}


_HARNESS_CANDIDATE = {"prompt": "## requires_action\nTrue when the sender asks for a reply.", **_HARNESS_CONTRACT}


_HARNESS_ROW = Sample(id=0, query='{"subject": "Invoice 1023"}', ground_truth=_HARNESS_GOLD)


@pytest.fixture
def harness_cell(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, world: World) -> Callable[..., MeasuredCell]:
    monkeypatch.setattr(n8n.env_block, "ENDPOINTS", {"classify": FakeHarness.URL})
    monkeypatch.setattr(settings, "N8N_WEBHOOK_SECRET", SecretStr("harness-secret"))

    def cell(params: dict[str, Any], book_usd: float | None = None) -> MeasuredCell:
        async def measured() -> MeasuredCell:
            async with world.opened(connector=n8n.CONNECTOR) as session:
                with (
                    scoped(ledger=CycleEventLog(tmp_path / "harness.jsonl")),
                    scoped(round=1),
                    scoped(book=spend_book(book_usd, usd_reserve=None)),
                ):
                    return await measure_sample(_HARNESS_ROW, session, PipelineParams.model_validate(params))

        return asyncio.run(measured())

    return cell


def test_an_n8n_cell_delivers_the_candidate_and_reads_the_harnesss_answer(
    harness_cell: Callable[..., MeasuredCell], offline: Router
) -> None:
    read = harness_cell({"harness": {**_HARNESS_CANDIDATE, "model": "another/model"}})
    headers, sent = offline.harness.asked[-1]
    rode = (headers.get("x-webhook-secret"), headers.get("authorization"))
    assert rode == ("harness-secret", None), "the secret rode another header than every n8n webhook checks"
    assert sent == {
        "case_id": _HARNESS_ROW.key,
        "input": json.loads(_HARNESS_ROW.query),
        "expected": json.loads(_HARNESS_GOLD),
        "prompt": _HARNESS_CANDIDATE["prompt"],
        "params": _HARNESS_CONTRACT,
    }, "the harness was sent another candidate, or a model a dataset aimed it at"
    assert (read.predicted, read.error_category) == ("true", None), "the harness's answer was not what the cell read"
    assert read.cost_s is not None, "a harness cell's round trip went unclocked"


def test_an_n8n_object_answer_is_graded_as_its_fields(
    harness_cell: Callable[..., MeasuredCell], offline: Router
) -> None:
    offline.harness.says = lambda body: {"case_id": body["case_id"], "answer": {"a": "x"}}
    assert json.loads(harness_cell({"harness": _HARNESS_CANDIDATE}).predicted) == {"a": "x"}, (
        "an object answer was graded as anything but its fields"
    )


def test_an_unprompted_n8n_cell_asks_the_harness_for_its_production_text(
    harness_cell: Callable[..., MeasuredCell], offline: Router
) -> None:
    harness_cell({"harness": {}})
    assert offline.harness.asked[-1][1]["prompt"] == "", (
        "an unprompted cell asked the harness for anything but its production text"
    )


def test_an_n8n_harness_that_answered_nothing_is_a_hole_never_a_wrong_answer(
    harness_cell: Callable[..., MeasuredCell], offline: Router
) -> None:
    replies: tuple[Callable[[dict[str, Any]], dict[str, Any] | httpx.Response], ...] = (
        lambda body: {"case_id": body["case_id"], "answer": "  ", "raw": {}},
        lambda _body: httpx.Response(403, json={"message": "Authorization data is wrong!"}),
    )
    for reply in replies:
        offline.harness.says = reply
        hole = harness_cell({"harness": _HARNESS_CANDIDATE})
        assert hole.errored and hole.predicted != NO_RESULT, (
            "a harness that answered nothing was graded as a wrong answer"
        )


def test_an_n8n_cell_no_rate_prices_is_refused_under_a_dollar_ceiling(
    harness_cell: Callable[..., MeasuredCell], offline: Router
) -> None:
    asked = len(offline.harness.asked)
    with pytest.raises(SendRefusedError):
        harness_cell({"harness": _HARNESS_CANDIDATE}, book_usd=0.5)
    assert len(offline.harness.asked) == asked, (
        "a cell no rate prices was sent under a dollar ceiling it cannot be held to"
    )
