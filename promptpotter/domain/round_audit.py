"""One shape in both homes: live on ``dashboard.json::current_round.nodes``, at rest as :class:`RoundAudit` dumped."""

from typing import Any

from pydantic import Field

from promptpotter.domain.records.llm_calls import FiledReply, LLMCallRecord
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.spend import PrefixReading, TokenAccount
from promptpotter.domain.strict_model import FrozenModel, StrictModel


class NodeInput(FrozenModel):
    """What a node's call was asked: the template it rendered, or its bare messages where it rendered none."""

    template_name: str | None = None
    template_fields: dict[str, Any] = Field(default_factory=dict)
    messages: list[dict[str, Any]] = Field(default_factory=list)


class NodeOutput(FrozenModel):
    """What a node's call answered."""

    reply: FiledReply | None = Field(description="The parsed reply, read by its kind; null where none is filed.")
    content: str | None = Field(description="The reply as the provider sent it; null on a call that failed unsent.")
    reasoning: str | None = Field(description="The model's own thinking, where returned; for a human reader only.")
    error: str | None = Field(description="Why the call failed; null on an answered call.")


class RepairAttempt(FrozenModel):
    """One attempt a call's repair ladder re-asked past: why it stopped, what it spent, never its text."""

    finish_reason: str | None = Field(description="``length`` is a ``max_tokens`` hit.")
    usage: TokenAccount | None = Field(description="Its own token account; null where the provider reported none.")
    chars: int = Field(description="The length of its visible content.")
    reasoning_chars: int | None = Field(
        description="The length of the reasoning it returned; null where the host returned none, so unobserved."
    )
    broke: str = Field(description="The schema rules it broke, and the head of what it emitted.")


class NodeBlock(FrozenModel):
    """One optimizer node's call in one round: what it was asked, what it answered and what that cost."""

    call_id: str = Field(description="Its `llm_call` line's: the key an arm's `built_from` names it by.")
    input: NodeInput
    output: NodeOutput
    timestamp: str
    config: dict[str, Any] = Field(description="The config the call asked for: its model's routing suffix kept.")
    model: str | None = Field(description="The provider's echo of the model that answered, suffix dropped.")
    asked_model: str = Field(description="The model the call asked for, suffix kept; empty where none names one.")
    usage: TokenAccount | None
    tokens_total: int | None = Field(description="`usage`'s input plus output tokens; null where unreported.")
    prefix: PrefixReading | None = Field(description="The provider's prefix-cache reading of `usage`, or `replayed`.")
    duration_s: float | None
    finish_reason: str | None
    schema_repair_errors: list[RepairAttempt] = Field(description="Each attempt re-asked past; non-empty paid twice.")


class RoundAudit(StrictModel):
    """One round's audit twin: each optimizer node's calls in firing order, and the warnings the round raised."""

    round: int
    started_at: str | None = Field(description="Null where the calls landed before the round's entry.")
    finished_at: str | None = Field(description="Null until the round closes.")
    nodes: dict[str, list[NodeBlock]] = Field(description="Each node's calls in the round, in firing order.")
    warnings: list[RoundWarningRecord] = Field(description="Each self-heal the round continued past, as its record.")

    def newest(self, node: str) -> NodeBlock | None:
        """*node*'s last call in the round: after a resume that re-asked, the one its arms came from."""
        return calls[-1] if (calls := self.nodes.get(node)) else None


def build_node_block(record: LLMCallRecord) -> NodeBlock:
    payload = record.payload
    usage = record.usage
    rendered = "template_name" in payload
    config = payload.get("config") or {}
    return NodeBlock(
        call_id=record.call_id,
        input=NodeInput(
            template_name=payload.get("template_name"),
            template_fields=payload.get("template_fields") or {},
            messages=[] if rendered else payload.get("messages") or [],
        ),
        output=NodeOutput(
            reply=record.reply,
            content=payload.get("content"),
            reasoning=payload.get("reasoning") or None,
            error=payload.get("error"),
        ),
        timestamp=record.timestamp,
        config=config,
        model=payload.get("model"),
        asked_model=asked if isinstance(asked := config.get("model"), str) else payload.get("model") or "",
        usage=usage,
        tokens_total=None if usage is None else usage.total,
        # A replay's counts are the banked call's: a share of them is a discount this run never got.
        prefix=None if usage is None else usage.prefix(replayed=bool(payload.get("cached"))),
        duration_s=payload.get("duration_s"),
        finish_reason=payload.get("finish_reason") or None,
        schema_repair_errors=payload.get("schema_repair_errors") or [],
    )
