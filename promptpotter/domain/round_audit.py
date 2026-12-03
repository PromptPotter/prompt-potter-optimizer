"""One shape in both homes: live on ``dashboard.json::current_round.nodes``, at rest as :class:`RoundAudit` dumped."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.records.rounds import RoundWarningKind, RoundWarningSeverity
from promptpotter.domain.spend import PrefixReading, TokenAccount
from promptpotter.domain.strict_model import FrozenModel, StrictModel


class LoopWarning(StrictModel):
    """One optimizer-loop degradation the self-healing rails recovered from."""

    ts: str
    kind: RoundWarningKind
    severity: RoundWarningSeverity
    message: str
    round: int | None = None
    detail: dict[str, Any] = Field(default_factory=dict)


class NodeInput(FrozenModel):
    """What a node's call was asked: the template it rendered, or its bare messages where it rendered none."""

    template_name: str | None = None
    template_fields: dict[str, Any] = Field(default_factory=dict)
    messages: list[dict[str, Any]] = Field(default_factory=list)


class NodeOutput(FrozenModel):
    """What a node's call answered."""

    response: Any
    reasoning: str | None = Field(
        description="The model's own thinking, where the provider returned one. For a human "
        "reader only: nothing derives, scores, sorts or gates on it."
    )
    error: str | None = Field(description="Why the call failed; null on an answered call.")


class RepairAttempt(FrozenModel):
    """One attempt a call's repair ladder re-asked past: why it stopped, what it spent, never its text."""

    finish_reason: str | None = Field(description="``length`` is a ``max_tokens`` hit.")
    usage: TokenAccount | None = Field(
        description="Its own account: ``reasoning`` beside ``output`` tells reasoning that spent "
        "the budget from a runaway answer. Null where the provider reported none."
    )
    chars: int = Field(description="The length of its visible content.")
    broke: str = Field(description="The schema rules it broke, and the head of what it emitted.")


class NodeBlock(FrozenModel):
    """One optimizer node's call in one round: what it was asked, what it answered and what that cost."""

    input: NodeInput
    output: NodeOutput
    timestamp: str
    config: dict[str, Any] = Field(
        description="The config the call ASKED for — the only place a model's routing suffix "
        "survives."
    )
    model: str | None = Field(
        description="The provider's echo of the model that answered, which a gateway returns "
        "without its routing suffix."
    )
    asked_model: str = Field(
        description="The model the call asked for, its routing suffix kept: `config`'s, else "
        "the provider's echo; empty where neither names one"
    )
    usage: TokenAccount | None
    tokens_total: int | None = Field(
        description="`usage`'s input and output tokens summed; null where the provider reported none"
    )
    prefix: PrefixReading | None = Field(
        description="The provider's prefix-cache reading of `usage` — `replayed` where our own "
        "reuse cache answered and the counts are the banked call's."
    )
    duration_s: float | None
    finish_reason: str | None
    schema_repair_errors: list[RepairAttempt] = Field(
        description="Each attempt re-asked past; non-empty means a second round-trip was paid."
    )


class RoundAudit(StrictModel):
    """One round's audit twin: each optimizer node's call in firing order, and the warnings the round raised."""

    round: int
    started_at: str | None = Field(
        description="Null where the calls landed before the round's entry."
    )
    finished_at: str | None = Field(description="Null until the round closes.")
    nodes: dict[str, NodeBlock]
    warnings: list[LoopWarning]


def build_node_block(record: LLMCallRecord) -> NodeBlock:
    payload = record.payload
    usage = record.usage
    rendered = "template_name" in payload
    config = payload.get("config") or {}
    return NodeBlock(
        input=NodeInput(
            template_name=payload.get("template_name"),
            template_fields=payload.get("template_fields") or {},
            messages=[] if rendered else payload.get("messages") or [],
        ),
        output=NodeOutput(
            response=payload.get("response"),
            reasoning=payload.get("reasoning") or None,
            error=payload.get("error"),
        ),
        timestamp=record.timestamp,
        config=config,
        model=payload.get("model"),
        asked_model=asked
        if isinstance(asked := config.get("model"), str)
        else payload.get("model") or "",
        usage=usage,
        tokens_total=None if usage is None else usage.total,
        # A replay's counts are the banked call's: a share of them is a discount this run never got.
        prefix=None if usage is None else usage.prefix(replayed=bool(payload.get("cached"))),
        duration_s=payload.get("duration_s"),
        finish_reason=payload.get("finish_reason") or None,
        schema_repair_errors=payload.get("schema_repair_errors") or [],
    )
