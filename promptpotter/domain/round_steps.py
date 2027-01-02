"""A round's steps: each optimizer node's part of it, timed by the lines its ledger holds of it."""

from typing import Literal, NamedTuple

from pydantic import Field

from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.records.llm_calls import LLMCallProgressRecord, LLMCallRecord, LLMCallStartRecord
from promptpotter.domain.records.passes import CellBeatRecord, SampleScoredRecord, SampleStartedRecord
from promptpotter.domain.records.run_phase import ArmsGate, Ended, Paused, PhaseRecord, RunPhaseRecord
from promptpotter.domain.records.run_wiring import RunWiringRecord
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.worded import Worded

type StepState = Literal["running", "held", "stopped", "done"]

#: What a step says before its time; one that ran to its end says its time alone.
STEP_STATE_WORDS: Worded[StepState, str | None] = Worded(
    {"running": "running", "held": "holding for you", "stopped": "stopped", "done": None}
)


class RoundStep(FrozenModel):
    """One node's part of a round."""

    node: str = Field(description="The optimizer's node it ran as: the step's key within its round.")
    state: StepState = Field(
        description="`held` while the run waits for an operator's arms in it; `stopped` where a stop or a vanished "
        "process cut it and it has not run again."
    )
    seconds: float | None = Field(
        description="What its brackets took up to the last line heard in each, one run again after a stop included; "
        "null while it runs, and where none was heard."
    )
    billed_usd_text: str | None = Field(
        default=None,
        description="SERVED: the bill of its own calls, the measurement's that of the answers it scored; null where "
        "the round filed none.",
    )


class NodeSpan(NamedTuple):
    """One bracket: its phase, the node that ran in it (``None`` until its first call names one), and the stamps of
    its opening and of the last line heard in it."""

    phase: str
    node: str | None
    opened: str
    heard: str | None = None
    state: StepState = "running"

    @property
    def took(self) -> float | None:
        opened, heard = epoch_seconds(self.opened), epoch_seconds(self.heard)
        return None if opened is None or heard is None else max(0.0, heard - opened)


type Spans = tuple[NodeSpan, ...]
# A launch's lines and a stop's name no round: they are every round's.
RunLine = RunWiringRecord | RunPhaseRecord
StepLine = (
    PhaseRecord
    | LLMCallStartRecord
    | LLMCallProgressRecord
    | LLMCallRecord
    | SampleStartedRecord
    | SampleScoredRecord
    | CellBeatRecord
)


def spans_past(spans: Spans, record: RunLine | StepLine, node: str | None) -> Spans:
    """A round's brackets past *record*, one after the other: a phase opens its own (as *node*), each line in it is
    heard, and its exit ends it. A stop cuts the open one, and so does a launch, where a vanished process filed none.
    The adapters' bracket names no node, so each call of another one in it opens that one's."""
    at = record.timestamp
    if isinstance(record, PhaseRecord) and record.step == "enter":
        return (*spans, NodeSpan(record.phase, node, at))
    if not spans or spans[-1].state in ("stopped", "done"):
        return spans
    *past, last = spans
    match record:
        case SampleStartedRecord(arm=None) | SampleScoredRecord(arm=None) | CellBeatRecord(arm=None):
            # A pass no arm walks (a verify), which a person can ask of a round left open.
            return spans
        case RunWiringRecord() | RunPhaseRecord(state=Paused() | Ended()):
            return (*past, last._replace(state="stopped"))
        case RunPhaseRecord(state=ArmsGate()):
            return (*past, last._replace(state="held"))
        case RunPhaseRecord() if last.state == "held":
            return (*past, last._replace(state="done"), NodeSpan(last.phase, last.node, at))
        case RunPhaseRecord():
            return spans
        case PhaseRecord():
            return (*past, last._replace(heard=at, state="done"))
        case LLMCallStartRecord() if last.phase == CampaignPhase.ADAPT and last.node != record.node:
            if last.node is not None:
                return (*past, last._replace(heard=at, state="done"), NodeSpan(last.phase, record.node, at))
            last = last._replace(node=record.node)
    return (*past, last._replace(heard=at))


def steps_of(spans: Spans, *, live: bool) -> list[RoundStep]:
    """A step a node, in the order each first ran; where no process is *live*, an open one was cut."""
    ran: dict[str, list[NodeSpan]] = {}
    for span in spans:
        if span.node is not None:
            ran.setdefault(span.node, []).append(span)
    steps: list[RoundStep] = []
    for node, own in ran.items():
        state: StepState = own[-1].state if live or own[-1].state == "done" else "stopped"
        took = [] if state == "running" else [s.took for s in own if s.took is not None]
        steps.append(RoundStep(node=node, state=state, seconds=sum(took) if took else None))
    return steps
