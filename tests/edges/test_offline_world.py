"""The offline world's own faults (`scripts/offline_world.py`): a fault in its policy raises past
the call it answers."""

from pathlib import Path
from typing import Any, NoReturn

import pytest
from offline_world import PolicyFault, Router

from edges.factories import spend_book
from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.scoring import MeasuredCell, PipelineData
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped


async def test_a_fault_in_the_worlds_policy_raises_past_the_call_it_answers(offline: Router, tmp_path: Path) -> None:
    def stale(_body: dict[str, Any]) -> NoReturn:
        raise KeyError("a key the policy no longer finds")

    offline.llm.says = stale
    spec = JudgeSpec(
        name="answer_grounding", stages=[JudgeStage(role="grade", temperature=0.0, model="gpt-4o", provider="openai")]
    )
    cell = MeasuredCell(sample_key="k0", predicted="1891", pipeline=PipelineData(reasoning_trace="read the docs"))
    ledger = tmp_path / "ledger.jsonl"
    with scoped(ledger=CycleEventLog(ledger)), scoped(book=spend_book()), pytest.raises(PolicyFault) as raised:
        await ANSWER_GROUNDING.grade(spec, cell)
    assert isinstance(raised.value.__cause__, KeyError), "the policy's own fault, as it raised"
    filed = ledger.read_text(encoding="utf-8") if ledger.exists() else ""
    assert "KeyError" not in filed, "the harness's fault was filed as the call's answer"
