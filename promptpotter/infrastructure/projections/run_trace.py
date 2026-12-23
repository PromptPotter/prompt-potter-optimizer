"""A cycle's ledger as one viewer-neutral tree: each stretch between two round entries is a trace, holding its
candidates, their cells and every model call, an L4 inner run under the cell that asked for it. It states what the ledger
filed and nothing else: a price no bill read, or a call whose cell its lines cannot tell from another's, is said unknown."""

import math
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, NamedTuple

from promptpotter.domain.arms import Cut, Measured
from promptpotter.domain.money_fold import Money
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import SpawnedBy
from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.records.money import TokenUsageRecord
from promptpotter.domain.records.passes import PassGradedRecord, SampleScoredRecord, SampleStartedRecord
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord, RoundEnteredRecord
from promptpotter.domain.records.run_phase import Ended, ErrorRecord, Paused, RunPhaseRecord
from promptpotter.domain.records.run_wiring import RunWiringRecord
from promptpotter.domain.scoring import PartValue
from promptpotter.domain.spend import StepUsage, TokenAccount
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.file_kinds import RECORD_TYPE
from promptpotter.infrastructure.store.io import complete_lines, open_bytes_robust
from promptpotter.infrastructure.store.layout import CycleLayout, inner_cycle_ledgers
from promptpotter.infrastructure.store.read_model import ledger_record
from promptpotter.shared.clock import epoch_seconds
from promptpotter.shared.hashing import stable_hash

_READ: tuple[type[CycleRecord], ...] = (
    *(RoundEnteredRecord, RoundClosedRecord, ArmRecord, PassGradedRecord, SampleStartedRecord, SampleScoredRecord),
    *(TokenUsageRecord, LLMCallRecord, RunWiringRecord, RunPhaseRecord, ErrorRecord),
)
_MODELS = {kind.encode(): arm for kind, arm in RECORDS.registered().items() if arm in _READ}

# A ledger's line with the byte it starts at.
Line = tuple[int, bytes]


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

    def span_id(self, span: Span) -> str:
        return stable_hash([self.id, span.key], length=16)


class Segment(NamedTuple):
    """A ledger's lines from one round entry to the next; its first opens at INIT."""

    ledger: Path
    lines: list[Line]
    # When the next round was entered; ``None`` on the ledger's last stretch, which may still grow.
    until: float | None

    @property
    def start(self) -> int:
        return self.lines[0][0]

    @property
    def end(self) -> int:
        at, raw = self.lines[-1]
        return at + len(raw)

    def records(self) -> Iterator[tuple[str, CycleRecord]]:
        run = _run_of(self.ledger)
        for at, raw in self.lines:
            if (record := _record(self.ledger, at, raw)) is not None:
                yield f"{run}@{at}", record


def _run_of(ledger: Path) -> str:
    cycle = CycleLayout.of_ledger(ledger).cycle_dir
    return f"{cycle.parent.parent.name}/{cycle.name}"


def _record(ledger: Path, at: int, raw: bytes) -> CycleRecord | None:
    kind = RECORD_TYPE.search(raw)
    model = None if kind is None else _MODELS.get(kind[1])
    return None if model is None else ledger_record(model.model_validate_json, raw, ledger=ledger, offset=at)


def _at(record: CycleRecord) -> float:
    return epoch_seconds(record.timestamp) or 0.0


def _lines(ledger: Path, start: int) -> Iterator[Line]:
    with open_bytes_robust(ledger) as fh:
        fh.seek(start)
        for raw in complete_lines(fh):
            yield start, raw
            start += len(raw)


def _split(ledger: Path, lines: Iterable[Line]) -> Iterator[Segment]:
    held: list[Line] = []
    for at, raw in lines:
        if held and b'"round_entered"' in raw:
            entered = _record(ledger, at, raw)
            # A ``--from``'s entry displaces rounds and opens none: the loop's own follows it.
            if isinstance(entered, RoundEnteredRecord) and not entered.rewound:
                yield Segment(ledger, held, _at(entered))
                held = []
        held.append((at, raw))
    if held:
        yield Segment(ledger, held, None)


def segments(ledger: Path, start: int = 0) -> Iterator[Segment]:
    """Every stretch from byte *start* on, itself a stretch's first."""
    return _split(ledger, _lines(ledger, start))


class _Seat(NamedTuple):
    """An L4 inner run's lines under one launch of it, by the outer ask it was seated for."""

    by: SpawnedBy | None
    at: float
    run: Span


def _seats(segment: Segment, book: Money) -> Iterator[_Seat]:
    """Each inner run launched while *segment* ran: every launch falls in one stretch, so none is sent twice."""
    since = 0.0 if segment.start == 0 else (_stamped(segment.ledger, segment.lines[0]) or 0.0)
    until = math.inf if segment.until is None else segment.until
    for ledger in inner_cycle_ledgers(segment.ledger):
        launches: list[tuple[RunWiringRecord | None, list[Line]]] = [(None, [])]
        for at, raw in _lines(ledger, 0):
            if b'"run_wiring"' in raw and isinstance(wiring := _record(ledger, at, raw), RunWiringRecord):
                # Its INIT's lines stand before its first wiring.
                if launches[-1][0] is None:
                    launches[-1] = (wiring, launches[-1][1])
                else:
                    launches.append((wiring, []))
            launches[-1][1].append((at, raw))
        for wiring, lines in launches:
            opened = _at(wiring) if wiring is not None else _stamped(ledger, lines[0]) if lines else None
            if opened is None or not since <= opened < until:
                continue
            run = Span(f"{_run_of(ledger)}@{lines[0][0]}/run", f"inner run {_run_of(ledger)}", "run")
            run.children = [_round(inner, book) for inner in _split(ledger, lines)]
            yield _Seat(None if wiring is None else wiring.seated_by, opened, run)


def _stamped(ledger: Path, line: Line) -> float | None:
    """When a line of any kind was filed."""
    model = RECORDS.registered()[RECORD_TYPE.findall(line[1])[0].decode()]
    record = ledger_record(model.model_validate_json, line[1], ledger=ledger, offset=line[0])
    return None if record is None else _at(record)


class _Tree:
    """One stretch's tree. A call's line names its round, node and candidate but not its cell or its prompt's line:
    those claim it by its tokens and seconds, only where one call alone matches."""

    def __init__(self, root: Span, book: Money) -> None:
        self.root = root
        self._book = book
        self._entered = 0
        self._unclaimed: list[tuple[TokenUsageRecord, Span]] = []
        self._opened: dict[tuple[object, ...], float] = {}
        self._candidates: dict[tuple[int, str, str], Span] = {}
        self._individuals: dict[str, OptSearchPoint] = {}

    def feed(self, key: str, record: CycleRecord) -> None:
        match record:
            case RoundEnteredRecord(rewound=False):
                self._entered, self.root.name = record.round, f"round {record.round}"
            case TokenUsageRecord():
                self._unclaimed.append((record, self._call(key, record)))
            case LLMCallRecord():
                self.root.children.append(self._asked(key, record))
            case SampleStartedRecord():
                self._opened[_cell_of(record)] = _at(record)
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

    def _claim(self, *asks: Callable[[TokenUsageRecord], bool]) -> Span | None:
        """The one unclaimed call every ask holds for, each narrowing the last while more than one is left."""
        left = self._unclaimed
        for ask in asks:
            if len(left := [one for one in left if ask(one[0])]) < 2:
                break
        if len(left) != 1:
            return None
        self._unclaimed.remove(left[0])
        return left[0][1]

    def _asked(self, key: str, record: LLMCallRecord) -> Span:
        payload, usage = dict(record.payload), record.usage
        took, replayed = payload.pop("duration_s", None) or 0.0, bool(payload.pop("cached", False))

        def own(one: TokenUsageRecord) -> bool:
            return (one.round, one.node, one.sent is None) == (record.round, record.node, replayed)

        def counted(one: TokenUsageRecord) -> bool:
            return usage is not None and _counted(one, usage)

        span = self._claim(
            lambda one: own(one) and counted(one), lambda one: math.isclose(one.duration_s, took, abs_tol=0.011)
        )
        if span is None:
            # A repaired reply is several sends: their counts sum to the call's.
            span = Span(f"{key}/step", record.node, "step", said={"replayed": True} if replayed else {})
            span.covers(_at(record) - (0.0 if replayed else took), _at(record))
            sends = [one for one in self._unclaimed if own(one[0])]
            total = (sum(one.input_tokens for one, _ in sends), sum(one.output_tokens for one, _ in sends))
            if sends and usage is not None and total == (usage.input, usage.output):
                self._unclaimed = [one for one in self._unclaimed if one not in sends]
                span.children = [call for _, call in sends]
            elif not replayed:
                span.said["usage"] = "unknown" if usage is None else "on a call beside this one"
        prompt = ("messages", "template_name", "template_fields")
        span.asked = {name: payload.pop(name) for name in prompt if name in payload}
        span.answered, span.error = payload.pop("content", None), payload.pop("error", None)
        span.said |= payload | {"call_id": record.call_id}
        return span

    def _cell(self, key: str, record: SampleScoredRecord) -> None:
        facts, grade = record.result.facts, record.result.grade
        host = self.candidate(record.round, record.individual_id, record.role)
        cell = Span(f"{key}/cell", f"cell {record.position}", "cell", asked=facts.query, answered=facts.predicted)
        cell.covers(self._opened.pop(_cell_of(record), _at(record)), _at(record))
        cell.said |= {"sample": facts.sample_key, "expected": facts.ground_truth, "replayed": facts.cached}
        cell.said |= {"unscored": dict(grade.unscored)} if grade.unscored else {}
        cell.error = facts.error
        cell.grade(grade.parts.items())
        for node, took in facts.pipeline.step_timings.items():
            step = facts.pipeline.step_tokens.get(node)

            def ran(one: TokenUsageRecord, node: str = node, took: float = took) -> bool:
                where = (one.round, one.role, one.arm, one.node)
                return where == (record.round, record.role, record.individual_id, node) and one.duration_s == took

            def counted(one: TokenUsageRecord, step: StepUsage | None = step) -> bool:
                return step is not None and _counted(one, step.tokens)

            if (span := self._claim(ran, counted)) is None or span.call is None:
                continue
            if step is not None and span.call.model is None:
                span.call = span.call._replace(model=step.model, provider=step.provider)
            individual = self._individuals.get(record.individual_id)
            prompt = None if individual is None else individual.prompts.get(node)
            span.asked = {"prompt": None if prompt is None else filed_dump(prompt), "query": facts.query}
            # The ledger files a cell's one answer, its last node's.
            span.answered = facts.predicted if node == facts.pipeline.terminal_node else None
            cell.children.append(span)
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

    def seat(self, seat: _Seat) -> None:
        by, host = seat.by, self.root
        if by is not None and by.individual_id is not None and by.role is not None:
            host = self.candidate(by.round, by.individual_id, by.role)
            asked = [c for c in host.children if c.kind == "cell" and c.asked == by.task and c.end >= seat.at]
            host = min(asked, key=lambda cell: cell.end, default=host)
        host.children.append(seat.run)

    def finish(self) -> Span:
        for record, span in self._unclaimed:
            host = self.root
            if record.arm is not None and record.role is not None:
                host = self.candidate(record.round or 0, record.arm, record.role)
                span.said["cell"] = "unknown: its line names none, and no one cell alone matches it"
            host.children.append(span)
        _spread(self.root)
        return self.root


def _counted(one: TokenUsageRecord, tokens: TokenAccount) -> bool:
    return (one.input_tokens, one.output_tokens) == (tokens.input, tokens.output)


def _cell_of(record: SampleStartedRecord | SampleScoredRecord) -> tuple[object, ...]:
    return record.round, record.individual_id, record.role, record.walk, record.position


def _spread(span: Span) -> None:
    """Each parent's times over its children's; a child no line timed stands at its parent's start."""
    for child in span.children:
        _spread(child)
        span.covers(child.start, child.end)
    for child in span.children:
        if math.isinf(child.start):
            child.covers(span.start, span.start)


def _round(segment: Segment, book: Money, seats: Iterable[_Seat] = ()) -> Span:
    tree = _Tree(Span(f"{_run_of(segment.ledger)}@{segment.start}/round", "init", "round"), book)
    opened = _stamped(segment.ledger, segment.lines[0]) or 0.0
    tree.root.covers(opened, opened)
    for key, record in segment.records():
        tree.feed(key, record)
    for seat in seats:
        tree.seat(seat)
    return tree.finish()


def trace_of(segment: Segment, book: Money) -> Trace:
    """*segment* priced off *book*, its account's charge book; its id is its own bytes', so no copy mints a second."""
    run = _run_of(segment.ledger)
    trace_id = stable_hash([run, segment.start, segment.lines[0][1].decode()], length=32)
    return Trace(trace_id, run, _round(segment, book, _seats(segment, book)))
