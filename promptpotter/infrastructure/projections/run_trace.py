"""A cycle's ledger as one viewer-neutral tree: each stretch between two round entries is a trace, holding its
candidates, their cells and every model call, an L4 inner run under the cell that asked for it. It states what the ledger
filed and nothing else: a price no bill read is said unknown."""

import math
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from functools import partial
from itertools import chain
from pathlib import Path
from typing import Literal, NamedTuple

from promptpotter.domain.arms import Cut, Measured
from promptpotter.domain.money_fold import Money
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import CycleMintedRecord, SpawnedBy
from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.records.money import TokenUsageRecord
from promptpotter.domain.records.passes import PassGradedRecord, SampleScoredRecord, SampleStartedRecord
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord, RoundEnteredRecord
from promptpotter.domain.records.run_phase import Ended, ErrorRecord, Paused, RunPhaseRecord
from promptpotter.domain.records.run_wiring import RunWiringRecord
from promptpotter.domain.scoring import PartValue
from promptpotter.domain.spend import TokenAccount
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.layout import CycleLayout, inner_cycle_ledgers
from promptpotter.infrastructure.store.read_model import folded
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.hashing import stable_hash


class Call(NamedTuple):
    """One ``token_usage`` line: a send's part, or a replay, which sent nothing and cost nothing."""

    model: str | None
    provider: str | None
    tokens: TokenAccount
    # ``None`` where no bill or rate priced it: unknown, never free.
    usd: float | None
    replayed: bool


@dataclass(slots=True)
class Span:
    # The ledger place its id is minted from, so a stretch sent again names each span as before.
    key: str
    name: str
    kind: Literal["run", "round", "candidate", "cell", "step", "call"]
    start: float = math.inf
    end: float = -math.inf
    asked: object = None
    answered: object = None
    said: dict[str, object] = field(default_factory=dict)
    error: str | None = None
    call: Call | None = None
    scores: dict[str, float] = field(default_factory=dict)
    children: list[Span] = field(default_factory=list)

    def covers(self, start: float, end: float) -> None:
        self.start, self.end = min(self.start, start), max(self.end, end)

    def grade(self, parts: Iterable[tuple[str, PartValue]]) -> None:
        for name, value in parts:
            self.scores |= {f"{name}.{k}": v for k, v in value.items()} if isinstance(value, dict) else {name: value}

    def walk(self, parent: Span | None = None) -> Iterator[tuple[Span, Span | None]]:
        yield self, parent
        for child in self.children:
            yield from child.walk(self)


class Trace(NamedTuple):
    id: str
    # The run it is a stretch of: `<campaign>/<cycle>`.
    session: str
    root: Span
    # Its first line, the last it read, and the next stretch's first; ``None`` on the last, which may still grow.
    at: int
    through: int
    until: int | None

    def span_id(self, span: Span) -> str:
        return stable_hash([self.id, span.key], length=16)


class _Stretch(NamedTuple):
    """Where a stretch of a ledger opens: its first line, when, and the outer ask an L4 inner run was then seated for."""

    at: int
    opened: float
    seated_by: SpawnedBy | None


class _Stretches:
    """A ledger's stretches from line *since* on, each from one round entry to the next; the first opens at INIT."""

    records = (CycleMintedRecord, RoundEnteredRecord, RunWiringRecord)
    at_offset = -1

    def __init__(self, since: int) -> None:
        self._since = since
        self._held: list[_Stretch] = []
        self._seated_by: SpawnedBy | None = None

    def feed(self, record: CycleRecord) -> None:
        if isinstance(record, RunWiringRecord):
            self._seated_by = record.seated_by
            if len(self._held) == 1:  # INIT's first lines stand before its wiring
                self._held[0] = self._held[0]._replace(seated_by=record.seated_by)
        # A ``--from``'s entry displaces rounds and opens none: the loop's own follows it.
        elif not (isinstance(record, RoundEnteredRecord) and record.rewound):
            at = self.at_offset if self._held else self._since
            self._held.append(_Stretch(at, _at(record), self._seated_by))

    def value(self) -> list[_Stretch]:
        return self._held


def _run_of(ledger: Path) -> str:
    cycle = CycleLayout.of_ledger(ledger).cycle_dir
    return f"{cycle.parent.parent.name}/{cycle.name}"


def _at(record: CycleRecord) -> float:
    return epoch_seconds(record.timestamp) or 0.0


class _Tree:
    """One stretch's tree: each send stands under the cell or the optimizer call its line names."""

    records = (
        *(RoundEnteredRecord, RoundClosedRecord, ArmRecord, PassGradedRecord, SampleStartedRecord, SampleScoredRecord),
        *(TokenUsageRecord, LLMCallRecord, RunPhaseRecord, ErrorRecord),
    )
    at_offset = -1

    def __init__(self, run: str, stretch: _Stretch, book: Money) -> None:
        self.root = Span(f"{run}@{stretch.at}/round", "init", "round", start=stretch.opened, end=stretch.opened)
        if stretch.seated_by is not None:
            self.root.said["inner_run"] = run
        self._run, self._book = run, book
        self._entered = 0
        # By the call each bills (`TokenUsageRecord.call_id`), until that call's own line takes them.
        self._sends: defaultdict[str | None, list[tuple[TokenUsageRecord, Span]]] = defaultdict(list)
        self._opened: dict[str, float] = {}
        self._candidates: dict[tuple[int, str, str], Span] = {}
        self._individuals: dict[str, OptSearchPoint] = {}

    def feed(self, record: CycleRecord) -> None:
        key = f"{self._run}@{self.at_offset}"
        match record:
            case RoundEnteredRecord(rewound=False):
                self._entered, self.root.name = record.round, f"round {record.round}"
            case TokenUsageRecord():
                self._sends[record.call_id].append((record, self._call(key, record)))
            case LLMCallRecord():
                self.root.children.append(self._asked(key, record))
            case SampleStartedRecord():
                self._opened[record.call_id] = _at(record)
            case SampleScoredRecord():
                self._cell(key, record)
            case ArmRecord():
                self._arm(record)
            case PassGradedRecord(verification=done):
                read = None if record.reading is None else filed_dump(record.reading)
                said = {"state": record.state, "reading": read, "refusal": record.refusal}
                # Its cells may be an earlier round's, whose number this line does not name.
                of = [span for (_, *walked), span in self._candidates.items() if walked == [done.arm.key, done.kind]]
                (of[-1] if of else self.candidate(self._entered, done.arm.key, done.kind)).said |= said
            case RoundClosedRecord():
                self._closed(record)
            case ErrorRecord():
                self.root.error = record.message
            case RunPhaseRecord(state=Paused() | Ended() as state):
                self.root.said["stopped"] = state.stop_reason.value
            case _:
                return
        self.root.covers(_at(record), _at(record))

    def candidate(self, round_num: int, individual: str, role: str) -> Span:
        held = self._candidates.get(at := (round_num, individual, role))
        if held is None:
            held = Span(f"{self.root.key}/{round_num}/{individual}/{role}", f"{role} {individual[:8]}", "candidate")
            held.said |= {"individual": individual, "round": round_num, "role": role}
            self._candidates[at] = held
            self.root.children.append(held)
        return held

    def _call(self, key: str, record: TokenUsageRecord) -> Span:
        booked, replayed, end = self._book.booked(record.money), record.sent is None, _at(record)
        price = None if booked is None else booked.price
        tokens = TokenAccount(
            input=record.input_tokens,
            output=record.output_tokens,
            reasoning=record.reasoning_tokens,
            cache_read=record.cache_read_tokens,
            cache_write=record.cache_write_tokens,
        )
        usd = None if price is None or replayed else price.usd
        model, provider = (None, None) if price is None else (price.model, price.provider)
        span = Span(key, record.node, "call", call=Call(model, provider, tokens, usd, replayed))
        if replayed:
            span.said |= {"replayed": True, "first_took_s": record.duration_s}
            span.covers(end, end)
        else:
            span.said["price"] = "unknown" if usd is None or price is None else price.read
            span.covers(min(epoch_seconds(record.sent_at) or end - record.duration_s, end), end)
        if record.served_by is not None:
            span.said["served_by"] = record.served_by
        return span

    def _asked(self, key: str, record: LLMCallRecord) -> Span:
        payload, sends = dict(record.payload), [span for _, span in self._sends.pop(record.call_id, [])]
        took, replayed = payload.pop("duration_s", None) or 0.0, bool(payload.pop("cached", False))
        if len(sends) == 1:
            span = sends[0]
        else:
            # A repaired reply is several sends; a call whose sends reported nothing, or a replay priced before, none.
            span = Span(f"{key}/step", record.node, "step", children=sends)
            span.covers(_at(record) - (0.0 if replayed else took), _at(record))
            if replayed:
                span.said["replayed"] = True
            elif not sends:
                span.said["usage"] = "unknown"
        prompt = ("messages", "template_name", "template_fields")
        span.asked = {name: payload.pop(name) for name in prompt if name in payload}
        span.answered, span.error = payload.pop("content", None), payload.pop("error", None)
        span.said |= payload | {"call_id": record.call_id}
        return span

    def _cell(self, key: str, record: SampleScoredRecord) -> None:
        facts, grade = record.result.facts, record.result.grade
        host = self.candidate(record.round, record.individual_id, record.role)
        cell = Span(f"{key}/cell", f"cell {record.position}", "cell", asked=facts.query, answered=facts.predicted)
        cell.covers(self._opened.pop(record.call_id, _at(record)), _at(record))
        cell.said |= {"sample": facts.sample_key, "expected": facts.ground_truth, "replayed": facts.cached}
        cell.said |= {"unscored": dict(grade.unscored)} if grade.unscored else {}
        cell.error = facts.error
        cell.grade(grade.parts.items())
        individual, pipeline = self._individuals.get(record.individual_id), facts.pipeline
        last = None
        for send, span in self._sends.pop(record.call_id, []):
            cell.children.append(span)
            step = pipeline.step_tokens.get(send.node)
            if step is not None and span.call is not None and span.call.model is None:
                span.call = span.call._replace(model=step.model, provider=step.provider)
            if send.node in pipeline.step_timings:
                prompt = None if individual is None else individual.prompts.get(send.node)
                span.asked = {"prompt": None if prompt is None else filed_dump(prompt), "query": facts.query}
                last = span if send.node == pipeline.terminal_node else last
        if last is not None:
            # The ledger files a cell's one answer, its last node's last send's.
            last.answered = facts.predicted
        host.children.append(cell)

    def _arm(self, record: ArmRecord) -> None:
        state = record.state
        self._individuals[record.arm] = state.individual
        span = self.candidate(record.round, record.arm, state.role)
        if state.position is not None:
            span.name = state.position.label
        span.asked = filed_dump(state.individual)
        span.said["state"] = state.state
        if isinstance(state, Cut):
            span.said["cut"] = None if state.reason is None else filed_dump(state.reason)
        if isinstance(state, Cut | Measured) and record.fold is not None:
            span.grade(record.fold.values().items())
        span.covers(_at(record), _at(record))

    def _closed(self, record: RoundClosedRecord) -> None:
        self.root.said |= {"leading": record.election.leading, "ending": record.election.ending.value}
        for arm, state in record.arms.items():
            span, fold = self._candidates.get((record.round, arm, state.role)), record.folds.get(arm)
            if span is not None and fold is not None:
                span.grade(fold.values().items())

    def seat(self, by: SpawnedBy | None, inner: Span) -> None:
        host = self.root
        if by is not None and by.individual_id is not None and by.role is not None:
            host = self.candidate(by.round, by.individual_id, by.role)
            asked = [c for c in host.children if c.kind == "cell" and c.asked == by.task and c.end >= inner.start]
            host = min(asked, key=lambda cell: cell.end, default=host)
        host.children.append(inner)

    def value(self) -> Span:
        for record, span in chain.from_iterable(self._sends.values()):
            host = self.root
            if record.arm is not None and record.role is not None:
                host = self.candidate(record.round or 0, record.arm, record.role)
            if record.call_id is not None:
                span.said["call"] = f"{record.call_id}, which this stretch files no answer of"
            host.children.append(span)
        _spread(self.root)
        return self.root


def _spread(span: Span) -> None:
    """Each parent's times over its children's; a child no line timed stands at its parent's start."""
    for child in span.children:
        _spread(child)
        span.covers(child.start, child.end)
    for child in span.children:
        if math.isinf(child.start):
            child.covers(span.start, span.start)


def _stretches(ledger: Path, since: int = 0) -> Iterator[tuple[_Stretch, _Stretch | None]]:
    """Each stretch of *ledger* from line *since* on, itself a stretch's first, beside the one after it."""
    held = folded(ledger, partial(_Stretches, since), start=None, until=None, since=since).value()
    return zip(held, [*held[1:], None], strict=False)


def _tree(ledger: Path, stretch: _Stretch, after: _Stretch | None, book: Money) -> _Tree:
    made = partial(_Tree, _run_of(ledger), stretch, book)
    return folded(ledger, made, start=None, until=None if after is None else after.at, since=stretch.at)


def traces_of(ledger: Path, book: Money, since: int = 0) -> Iterator[Trace]:
    """Every stretch from line *since* on, priced off *book*, its account's charge book, each inner run's rounds
    entered while it ran under the outer cell they were asked for. Its id is its place's, so one sent again is one."""
    run = _run_of(ledger)
    for stretch, after in _stretches(ledger, since):
        tree = _tree(ledger, stretch, after, book)
        for inner in inner_cycle_ledgers(ledger):
            for one, following in _stretches(inner):
                if stretch.opened <= one.opened < (math.inf if after is None else after.opened):
                    tree.seat(one.seated_by, _tree(inner, one, following, book).value())
        trace_id = stable_hash([run, stretch.at], length=32)
        yield Trace(trace_id, run, tree.value(), stretch.at, tree.at_offset, None if after is None else after.at)
