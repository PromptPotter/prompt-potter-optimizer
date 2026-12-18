"""A bare-answer backend, the n8n eval harness (`connectors/n8n.py::n8n_wire_adapter`)."""

import asyncio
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
