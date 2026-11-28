"""One shape in both homes: live on ``dashboard.json::current_round.nodes``, at rest as :class:`RoundAudit` dumped."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import Field

from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.records.rounds import (
    RoundClosedRecord,
    RoundEnteredRecord,
    RoundWarningKind,
    RoundWarningRecord,
    RoundWarningSeverity,
)
from promptpotter.domain.records.run_phase import Ended, Paused, RunPhaseRecord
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
    usage: TokenAccount | None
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


type _Record = (
    LLMCallRecord | RoundClosedRecord | RoundEnteredRecord | RoundWarningRecord | RunPhaseRecord
)


def build_node_block(record: LLMCallRecord) -> NodeBlock:
    payload = record.payload
    usage = record.usage
    rendered = "template_name" in payload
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
        config=payload.get("config") or {},
        model=payload.get("model"),
        usage=usage,
        # A replay's counts are the banked call's: a share of them is a discount this run never got.
        prefix=None if usage is None else usage.prefix(replayed=bool(payload.get("cached"))),
        duration_s=payload.get("duration_s"),
        finish_reason=payload.get("finish_reason") or None,
        schema_repair_errors=payload.get("schema_repair_errors") or [],
    )


class RoundAudits:
    """Each round's audit, folded off the cycle's OWN ledger: nothing is carried across a fork's cut.
    A round answers once its close lands, an open one once the run's stop lands (``interrupted``);
    a call landing after a close merges into the round just closed."""

    records: ClassVar[RecordClasses] = (
        LLMCallRecord,
        RoundClosedRecord,
        RoundEnteredRecord,
        RoundWarningRecord,
        RunPhaseRecord,
    )

    def __init__(self) -> None:
        self._audits: dict[int, RoundAudit] = {}
        self._round = 0
        self._closed = False
        self._nodes: dict[str, NodeBlock] = {}
        self._warnings: list[LoopWarning] = []
        self._started_at: str | None = None
        self._finished_at: str | None = None

    def feed(self, record: _Record) -> None:
        if isinstance(record, RoundEnteredRecord):
            self._settle()
            self._round, self._closed = record.round, False
            self._started_at, self._finished_at = record.timestamp, None
            if record.rewound:
                # A displaced round's audit is no round the cycle ran.
                self._audits = {n: a for n, a in self._audits.items() if n < record.round}
            return
        if isinstance(record, RoundClosedRecord):
            # A round stated again (a restatement) closes nothing.
            if record.round != self._round or self._closed:
                return
            self._closed, self._finished_at = True, record.timestamp
            self._settle()
            return
        if isinstance(record, RunPhaseRecord):
            if isinstance(record.state, Paused | Ended):
                self._settle()
            return
        if isinstance(record, LLMCallRecord):
            self._nodes[record.node] = build_node_block(record)
        else:
            self._warnings.append(
                LoopWarning(
                    ts=record.timestamp,
                    kind=record.kind,
                    severity=record.severity,
                    message=record.message,
                    round=record.round,
                    detail=dict(record.detail),
                )
            )
        if self._closed:
            self._settle()

    def _settle(self) -> None:
        prior = self._audits.get(self._round)
        # A close ends the round's audit, fresh calls or none: a resumed round closes it too.
        if not self._nodes and not self._warnings and not (self._closed and prior is not None):
            return
        self._audits[self._round] = RoundAudit(
            round=self._round,
            started_at=(prior.started_at if prior else None) or self._started_at,
            finished_at=self._finished_at,
            nodes={**(prior.nodes if prior else {}), **self._nodes},
            warnings=[*(prior.warnings if prior else []), *self._warnings],
        )
        self._nodes, self._warnings = {}, []

    def value(self) -> dict[int, RoundAudit]:
        return dict(self._audits)
