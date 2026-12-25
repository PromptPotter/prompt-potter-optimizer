from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from datetime import UTC, datetime, timedelta
from typing import ClassVar, Literal, NamedTuple, assert_never, get_args

from promptpotter.domain.arms import ArmState, Cut, Measured, Measuring, Proposed, arm_end, arm_name
from promptpotter.domain.backend import BackpressureReading
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.command_payloads import LookaheadAbreast
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.failures import failure_text, fatal_validation_failures
from promptpotter.domain.fitness_fold import ArmFold, FoldBasis, role_level
from promptpotter.domain.l4.proxies import outer_cells
from promptpotter.domain.money_text import budget_text
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phase_acts import InitOpened, PassOpened
from promptpotter.domain.phases import (
    LOOKAHEAD_NO_RUN,
    STOP_REASON_INFO,
    CampaignPhase,
    StopOutcome,
    stop_mark,
    stop_said,
)
from promptpotter.domain.pipeline_schema import sent_effort
from promptpotter.domain.records.decision import DecisionRecord, PanelGatePass
from promptpotter.domain.records.lineage import SpawnedBy
from promptpotter.domain.records.llm_calls import LLMCallProgressRecord, LLMCallRecord, LLMCallStartRecord
from promptpotter.domain.records.money import SendAdmitted, SendWaiting
from promptpotter.domain.records.passes import (
    CellBeatRecord,
    FoldBasisRecord,
    RaceStandingRecord,
    SampleScoredRecord,
    SampleStartedRecord,
)
from promptpotter.domain.records.provider import ProviderEasedRecord, ProviderHoldRecord
from promptpotter.domain.records.rounds import (
    ArmRecord,
    RoundClosedRecord,
    RoundProposedRecord,
    RoundWarningRecord,
    line_standing,
)
from promptpotter.domain.records.run_phase import ArmsGate, ErrorRecord, PhaseRecord, Running, RunPhaseRecord
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell, GradedParts
from promptpotter.domain.spend import prefix_reading
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.clock import duration_words
from promptpotter.shared.worded import Worded

# What the narration reads, `Narration.read` total over it.
NarratedRecord = (
    LLMCallStartRecord
    | LLMCallRecord
    | LLMCallProgressRecord
    | CellBeatRecord
    | ArmRecord
    | RaceStandingRecord
    | SampleScoredRecord
    | SampleStartedRecord
    | FoldBasisRecord
    | PhaseRecord
    | RunPhaseRecord
    | RoundClosedRecord
    | RoundProposedRecord
    | RoundWarningRecord
    | DecisionRecord
    | ErrorRecord
    | ProviderHoldRecord
    | ProviderEasedRecord
    | SendWaiting
    | SendAdmitted
)

# The look-ahead worded, the panel's and the readout's; `{name}` is `SampleLookahead`'s field.
LOOKAHEAD_WORDS: Worded[str, str] = Worded(
    {
        "one_at_a_time": "This backend runs one sample at a time — a single call has no latency to overlap.",
        "settled": "This cycle has settled: no walk is left to hold calls ahead for.",
        "followed": "This run follows its enclosing run's Max speed; switch it off there.",
        "no_run": LOOKAHEAD_NO_RUN.message,
        "past_money": "The spend limits afford {affordable} more call(s) out.",
        "past_most": "The stop rules allow {pick_max} out at most.",
        "flight": "{in_flight} of {most} out · {axes} {scope} · {discards} discarded so far.",
        "scope_every_round": "every round",
        "scope_this_round": "this round",
        "no_further_cell": "holds no further cell",
        "more_affordable": "more affordable",
        "holds_every_round": "Every round's scoring runs with these calls in flight, up to "
        "{pick_max} per candidate, until switched off. A cut discards at most one call. The "
        "measurement is unchanged and the cycle is NOT marked babysat.",
        "holds_this_round": "Runs this round's scoring with these calls in flight, up to "
        "{pick_max} per candidate, then resets to one at a time. A cut discards at most one call. "
        "The measurement is unchanged and the cycle is NOT marked babysat.",
        "depth_one": "One at a time",
        "depth_many": "Hold {cells} in flight per candidate",
        "depth_max": "Max · {ceiling}",
        "depth_max_hint": "Hold as many in flight per candidate as the backend admits: {ceiling} "
        "now, and more if its ceiling rises.",
        "abreast_one": "One after another",
        "abreast_one_hint": "Only the deciding candidate sends ahead; what it sent stays out.",
        "abreast_many": "{abreast} candidates send ahead at once",
        "abreast_all": "All",
        "abreast_all_hint": "Every candidate still walking sends ahead at once.",
        "axes": "depth {held} per candidate · {abreast} candidates send ahead",
        "axes_one": "depth {held} per candidate · one candidate sends ahead",
        "axes_all": "depth {held} per candidate · every candidate sends ahead",
        "max_speed": "Max speed",
        "max_speed_hint": "Both rows at their right end: as many calls per candidate as the "
        "backend admits, every candidate at once. The backend's ceiling and the spend limits "
        "still bound the calls out.",
    }
)


def lookahead_axes(held: int | str, abreast: LookaheadAbreast) -> str:
    word = "axes_one" if abreast == 1 else "axes_all" if abreast == "all" else "axes"
    return LOOKAHEAD_WORDS[word].format(held=held, abreast=abreast)


# Each round's last close, as the line's standing holds them (`StandingRounds.rounds`).
type Closes = Mapping[int, RoundClosedRecord]

# `status` lasts to the next status or run-phase declaration, `hold` while its sender is held or its send waits for room,
# `round` to the next round, `run` to the next launch.
Lifetime = Literal["status", "hold", "round", "run"]
# What waits: an LLM call by its id, a scoring cell by its round, arm and bank row.
type _Wait = str | tuple[int | None, ArmKey | None, int]


class Narrated(NamedTuple):
    """One record's line, composed once: the readout writes it, the chat keeps it while it lives."""

    said: Said
    lifetime: Lifetime
    round: int | None
    arm: ArmKey | None
    # The narration's clocks when it was said, which `Narration.lives` reads.
    declared: int
    launched: int
    entered: int


class _Line(NamedTuple):
    tone: Tone
    label: str
    detail: str | None = None
    lifetime: Lifetime = "status"
    round: int | None = None
    arm: ArmKey | None = None


class _Stated(NamedTuple):
    """An arm's close, held once: its state, fold and caught cells as the close filed them, and the cells
    an inner run wrote, which a served round's `panel_precision` reads (the statement before it where a
    re-close finds no rows: a re-elected close after an entry)."""

    state: ArmState
    fold: ArmFold | None
    caught: tuple[str, ...]
    outer: tuple[GradedCell, ...]


class _Announced(NamedTuple):
    state: ArmState
    # Its own walks' rows by the walk fill, those its race's catch-ups drew, and their basis; their
    # fold once read. A line landing past the close joins the rows; the statement stands.
    own: CellSheet
    catch_ups: CellSheet
    basis: FoldBasis | None
    fold: ArmFold | None
    # Its cells whose first line its race's catch-up drew.
    caught: tuple[str, ...]
    # The sample ids its walks' openers asked, in the order asked: none a catch-up drew.
    asked: tuple[int, ...]
    # Each cell's bank slot, off the first line that names it.
    slots: dict[str, int]
    # The close's statement; ``None`` while the arm walks.
    stated: _Stated | None
    # The fold its last arm line stated (the read that closed a selection), which no cell line resets and the
    # close's statement replaces; ``None`` where its fold is what its lines fold to.
    told: ArmFold | None
    # The last turn it took in a block race (`Measuring.block`); ``None`` where its walk is no block's.
    block: dict[str, int] | None = None

    @property
    def rows(self) -> CellSheet:
        """Its own walks' cells where they read them, then each cell only a catch-up drew."""
        return self.own.filled_from(self.catch_ups)


class _BenchPass(NamedTuple):
    arm: ArmKey
    label: str | None
    who: str
    rows: int | None
    taken: list[GradedCell]


def _num(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def _node_label(node: str, at: int | None) -> str:
    return node if at is None else f"{node}·r{at}"


def _joined(bits: Iterable[str | None]) -> str | None:
    return " · ".join(b for b in bits if b) or None


def _round_lead(n: int) -> str:
    """A round's row's lead: its composers write it, an enclosing ray reads it back off an inner line."""
    return f"Round {n}"


def on_enclosing_ray(line: Narrated, by: SpawnedBy) -> Said:
    """An inner run's line as its enclosing cycle's ray says it: led by the cell it measures (its task whole: two
    cells of one arm share a tail) and the outer pass and round that bought it, its own round named the inner's. The
    outer arm is served beside it (`StepFacts.host`), which a surface labels."""
    host = "outside a measured pass" if by.role is None else f"{by.role} of outer round {by.round}"
    said, own = line.said, line.said.label
    if line.round is not None and own.startswith(lead := _round_lead(line.round)):
        own = f"inner round {line.round}{own.removeprefix(lead)}"
    # Every field `Narration` composes a line's `Said` from, the label alone re-said.
    return Said(key=said.key, tone=said.tone, label=f"{by.task} · {host} · {own}", detail=said.detail)


def _restated(record: RoundClosedRecord) -> _Line | None:
    """A close of a round already closed, worded as the round it restates: only a re-election
    says anything (a member banking its state restates the round in silence)."""
    election = record.election
    if not election.selected or (stated := election.reelection) is None:
        return None
    picked = arm_name(election.selected, record.arms[election.selected], record.round).label
    said = f"re-elected {picked} by {stated.by.display}: {stated.reason}"
    return _Line("quiet", f"{_round_lead(record.round)} restated", said, round=record.round)


def _answered(record: RoundProposedRecord) -> _Line | None:
    if not record.submitted:
        return None
    said = f"{len(record.proposals)} arm(s) answered the hold"
    return _Line("success", f"{_round_lead(record.round)} · your arms", said, round=record.round)


def _lead(closes: Closes) -> str | None:
    """The standing's lead line; ``None`` before its line's origin closes."""
    standing = line_standing(closes) if 0 in closes else None
    return None if standing is None else standing.lead_line


def row_basis(basis: FoldBasis | None, record: SampleScoredRecord) -> FoldBasis:
    """The basis *record*'s row folds under: its walk filed one before its first row."""
    assert basis is not None, f"a round {record.round} row lands before its fold basis"
    return basis


class Narration:
    """The ledger narrated once: each record kind's row, and the arms, labels and holds every row reads.

    Each announced arm's last state and the rows it walked are held by ``(round, key)``, folded on
    read under the basis its walk filed (`CycleState.filed_basis`, handed in); a re-read continues it.
    A closed arm reads its close's statement (`_Stated`), held once; its rows stand to the next entry.
    """

    records: ClassVar[tuple[type[StrictModel], ...]] = get_args(NarratedRecord)

    def __init__(self) -> None:
        self.gate: ArmsGate | None = None
        self._arms: dict[tuple[int, ArmKey], _Announced] = {}
        # Each arm's label by its key, off its records: a sample names its individual alone.
        self._labels: dict[ArmKey, str] = {}
        # Each held sender's hold and the row that said it: the one hold tracker every reader shares.
        self._held: dict[str, tuple[ProviderHoldRecord, str]] = {}
        # By the hold it waits to take, the row that said each send waiting for room other holds fill.
        self._unadmitted: dict[str, str] = {}
        # Each open wait's last said reading (its detail, its inner campaign), until its answer lands.
        self._waits: dict[_Wait, tuple[str | None, CycleHop | None]] = {}
        self._bench: _BenchPass | None = None
        # The look-ahead last said: cells per candidate, candidates at once, whether it expires.
        self._window: tuple[int, LookaheadAbreast, bool] | None = None
        # The arm whose race standing was last said.
        self._stood: ArmKey | None = None
        self._declared = 0
        self._launched = 0
        self._entered = 0

    @staticmethod
    def restates(record: RoundClosedRecord, closes: Closes, live: int | None) -> bool:
        """A close of a round the line's *closes* hold already, or of one other than the *live* one
        (a fork's branch round): the round it restates, never a round of its own."""
        return record.round in closes or record.round != live

    def read(
        self, sequence: int, record: NarratedRecord, closes: Closes, live: int | None, basis: FoldBasis | None
    ) -> Narrated | None:
        key = f"{record.record_type}-{sequence}"
        if (line := self._line(key, record, closes, live, basis)) is None:
            return None
        tone, label, detail, lifetime, at, arm = line
        said = Said(key=key, tone=tone, label=label, detail=detail)
        return Narrated(said, lifetime, at, arm, self._declared, self._launched, self._entered)

    def _line(
        self, key: str, record: NarratedRecord, closes: Closes, live: int | None, basis: FoldBasis | None
    ) -> _Line | None:
        """The table: one row per record kind."""
        match record:
            case LLMCallStartRecord():
                return self._call_start(record)
            case LLMCallRecord():
                return self._call(record)
            case LLMCallProgressRecord():
                return self._progress(record.call_id, record, _node_label(record.node, record.round))
            case CellBeatRecord():
                who = None if record.arm is None else self._labels.get(record.arm)
                wait = (record.round, record.arm, record.position)
                return self._progress(wait, record, f"{who or 'scoring'} · row {record.position}")
            case ArmRecord():
                return self._arm(record)
            case RaceStandingRecord():
                return self._race_standing(record)
            case SampleScoredRecord():
                return self._sample_scored(record, row_basis(basis, record))
            case SampleStartedRecord():
                return self._lookahead(record)
            case FoldBasisRecord():
                return None
            case PhaseRecord():
                return self._phase(record)
            case RunPhaseRecord():
                return self._run_phase(record, live)
            case RoundClosedRecord():
                self._unadmitted.clear()
                if self.restates(record, closes, live):
                    return _restated(record)
                lead = _lead({**closes, record.round: record})
                return _Line("success", _round_lead(record.round), lead, round=record.round)
            case RoundProposedRecord():
                return _answered(record)
            case RoundWarningRecord():
                tone: Tone = "danger" if record.severity == "error" else "warn"
                label = record.message or "round degraded"
                return _Line(tone, label, lifetime="round", round=record.round)
            case DecisionRecord():
                return self._decided(record)
            case ErrorRecord():
                stop = STOP_REASON_INFO[record.stop_reason].label
                return _Line("danger", record.message, stop, "run", record.round)
            case ProviderHoldRecord():
                return self._hold(key, record)
            case ProviderEasedRecord():
                if self._held.pop(record.sender, None) is None:
                    return None
                after = f"after {duration_words(record.held_s)}"
                return _Line("success", f"{record.sender} answers again", after)
            case SendWaiting():
                self._unadmitted[record.hold_id] = key
                out = Counter((held.node or "a run", budget_text(held.holds)) for held in record.waits_on)
                holds = "; ".join(f"{n} out for {node}, each up to {most}" for (node, most), n in out.items())
                return _Line("quiet", f"{record.node} waits for spend room", holds, "hold")
            case SendAdmitted():
                self._unadmitted.pop(record.hold_id, None)
                return None
            case _:
                assert_never(record)

    def lives(self, row: Narrated) -> bool:
        match row.lifetime:
            case "status":
                return row.declared == self._declared
            case "hold":
                return row.said.key in (*(said for _, said in self._held.values()), *self._unadmitted.values())
            case "round":
                return row.entered == self._entered
            case "run":
                return row.launched == self._launched
            case _:
                assert_never(row.lifetime)

    # -- the arms every reader of a round's walk shares --

    def __iter__(self) -> Iterator[tuple[int, ArmKey]]:
        return iter(self._arms)

    def announce(self, record: ArmRecord) -> None:
        held = self._arms.get((record.round, record.arm))
        held = held or _Announced(record.state, NO_CELLS, NO_CELLS, None, None, (), (), {}, None, None)
        if isinstance(state := record.state, Measuring):
            asked = tuple(dict.fromkeys([*held.asked, *state.sample_order]))
            held = held._replace(asked=asked, block=state.block or held.block)
        self._arms[record.round, record.arm] = held._replace(state=state, told=record.fold)
        self._labels[record.arm] = record.state.label

    def take(self, record: SampleScoredRecord, basis: FoldBasis) -> ArmKey | None:
        """The arm *record*'s cell continues; ``None`` for a pass no arm walks."""
        if (arm := record.arm) is None:
            return None
        if (held := self._arms.get((record.round, arm))) is None:
            raise LookupError(
                f"a round {record.round} cell names arm {arm}, which its own cycle file never "
                "announced: the SSE tail and the ray fold one file, so each file announces its arms"
            )
        caught, key, line = held.caught, record.result.key, basis.sheet([record.result])
        if record.draw == "own":
            held = held._replace(own=held.own.filled_from(line))
        else:
            # A cell's first line states its draw.
            if all(c.key != key for c in (*held.own.cells, *held.catch_ups.cells)):
                caught = (*caught, key)
            held = held._replace(catch_ups=held.catch_ups.filled_from(line))
        slots = held.slots if key in held.slots else {**held.slots, key: record.position}
        self._arms[record.round, arm] = held._replace(basis=basis, fold=None, caught=caught, slots=slots)
        return arm

    def close(self, record: RoundClosedRecord, keys: Iterable[ArmKey]) -> None:
        """The statement is each arm's last record: its fold covers the reference reads too. Its rows stand
        to the next entry, its live caches go."""
        for key in keys:
            held = self._arms.get((record.round, key))
            held = held or _Announced(record.arms[key], NO_CELLS, NO_CELLS, None, None, (), (), {}, None, None)
            rows = held.rows
            outer = outer_cells(rows.cells) if rows else () if held.stated is None else held.stated.outer
            stated = _Stated(record.arms[key], record.folds.get(key), tuple(record.caught.get(key, ())), outer)
            self._arms[record.round, key] = held._replace(
                basis=None, fold=None, caught=(), asked=(), stated=stated, told=None
            )

    def enter(self, round_num: int, live: int | None) -> None:
        """Every launch re-enters ``origin`` at round 0 to replay it; an entry reopens its round and
        every one past it, as the fold's standing rounds do, and empties the rows of every arm it keeps."""
        self._arms = {
            at: held._replace(own=NO_CELLS, catch_ups=NO_CELLS, slots={})
            for at, held in self._arms.items()
            if at[0] < round_num
        }
        if live is not None and round_num != live:
            self._entered += 1

    def state(self, round_num: int, key: ArmKey) -> ArmState:
        held = self._arms[round_num, key]
        return held.state if held.stated is None else held.stated.state

    def fold(self, round_num: int, key: ArmKey) -> ArmFold | None:
        held = self._arms[round_num, key]
        if held.stated is not None:
            return None if isinstance(held.stated.state, Proposed) else held.stated.fold
        if isinstance(held.state, Proposed):
            return None
        if held.told is not None:
            return held.told
        if held.fold is None and held.basis is not None and (rows := held.rows):
            held = self._arms[round_num, key] = held._replace(fold=held.basis.fold(rows.cells))
        return held.fold

    def caught(self, round_num: int, key: ArmKey) -> tuple[str, ...]:
        held = self._arms[round_num, key]
        return held.caught if held.stated is None else held.stated.caught

    def walked(self, round_num: int, key: ArmKey) -> tuple[CellSheet, tuple[int, ...]]:
        """The walking arm's rows by the walk fill, and the ids its walks were asked; none once stated."""
        held = self._arms[round_num, key]
        return (held.rows, held.asked) if held.stated is None else (NO_CELLS, ())

    def tape(self, round_num: int, key: ArmKey) -> tuple[GradedParts, list[tuple[int, GradedCell]]]:
        """The arm's rows by the walk fill, each with its bank slot: its walk's whole record to the next entry, and
        the parts its evaluator's roles read."""
        held = self._arms[round_num, key]
        rows = held.rows
        return rows.evaluator.graded_parts, [(held.slots[cell.key], cell) for cell in rows]

    def outer(self, round_num: int, key: ArmKey) -> tuple[GradedCell, ...]:
        """The closed arm's cells an inner run wrote; ``()`` where none stands."""
        held = self._arms.get((round_num, key))
        return () if held is None or held.stated is None else held.stated.outer

    def blocks(self, round_num: int) -> list[Said]:
        """The first block *round_num* raced and each an arm ended in: how many took it, whom it cut, how many survive."""
        # An arm's own walk ended in the block its cells reach, its race's catch-ups aside.
        took: list[tuple[int, ArmState]] = []
        of = 0
        for (at, key), held in self._arms.items():
            if at == round_num and held.block is not None and (fold := self.fold(at, key)) is not None:
                of, own = held.block["of"], fold.walked - len(self.caught(at, key))
                took.append((-(-own // held.block["size"]), self.state(at, key)))
        said: list[Said] = []
        for n in sorted({1, *(last for last, arm in took if arm_end(arm) is not None)} if took else ()):
            racing = sum(last >= n for last, _ in took)
            ended = [arm for last, arm in took if last == n and arm_end(arm) is not None]
            cut = [arm.label for arm in ended if isinstance(arm, Cut)]
            whom = f"cut {', '.join(cut)}" if cut else "none cut"
            value = f"{racing} raced · {whom} · {racing - len(cut)} survive"
            settled = " · settled" if len(cut) < len(ended) else ""
            said.append(Said(key=f"block_{n}", tone="quiet", label=f"block {n}/{of}:", value=value + settled))
        return said

    def label(self, key: ArmKey) -> str | None:
        return self._labels.get(key)

    def announced(self, round_num: int) -> list[ArmKey]:
        """*round_num*'s arms, in announcement order."""
        return [key for at, key in self._arms if at == round_num]

    @property
    def longest_hold(self) -> BackpressureReading | None:
        """The hold that has held longest: the one a single-sender field shows."""
        held = min((r for r, _ in self._held.values()), key=lambda r: r.gives_up_at, default=None)
        return None if held is None else held.reading

    # -- one row per kind --

    def _run_phase(self, record: RunPhaseRecord, live: int | None) -> _Line | None:
        # A declaration starts or stops the sends a hold describes; the hold lasts to the next.
        self._declared += 1
        self.gate = record.state if isinstance(record.state, ArmsGate) else None
        if isinstance(record.state, Running):
            self._launched += 1
        self._held.clear()
        self._unadmitted.clear()
        if (stop := record.stop_reading(None)) is not None:  # worded alone: a failed stop's line is its error's
            assert stop.stop_reason is not None, "a declared stop names its reason"
            if STOP_REASON_INFO[stop.stop_reason].outcome is StopOutcome.FAILED:  # its error's
                return None
            tone = stop_mark(stop.stop_reason)[1]
            label = stop_said(stop.stop_reason, cause=stop.cause, detail="")
            return _Line(tone, label, stop.detail or None, "run")
        if (gate := self.gate) is None:
            return None
        # The arms gate's row, said while it holds; its drafts are rows of their own (`arms.py::draft_rows`).
        held = "The round" if live is None else f"Round {live}"
        drafts = f"{len(gate.drafts)} draft(s) to keep, arms of your own to add, or both"
        detail = drafts if gate.drafts else "no proposer ran: every arm this round measures is yours"
        return _Line("warn", f"{held} holds for your arms", detail, round=live)

    def _call_start(self, record: LLMCallStartRecord) -> _Line:
        # The alarm is a REFUSED panel, never a big prompt: a mandatory floor is admitted whatever it costs.
        refused, chars = record.refused_panels, record.prompt_chars
        detail = _joined(
            [
                record.model or "default",
                f"{chars:,}c prompt" if chars > 0 else None,
                f"NO ROOM: {', '.join(refused[:3])}" if refused else None,
            ]
        )
        label = _node_label(record.node, record.round)
        return _Line("warn" if refused else "live", label, detail, round=record.round)

    def _call(self, record: LLMCallRecord) -> _Line:
        self._waits.pop(record.call_id, None)
        payload = record.payload
        replayed = bool(payload.get("cached"))
        bits: list[str] = []
        flags: list[str] = []
        if (duration := _num(payload.get("duration_s"))) is not None:
            bits.append(duration_words(duration))
        if (usage := record.usage) is not None:
            if usage.total > 0:
                bits.append(f"{usage.total} tok")
            if usage.reasoning and usage.output > 0:
                bits.append(f"{usage.reasoning / usage.output:.0%} reasoning")
            elif (effort := sent_effort(payload["config"].get("reasoning_effort"))) not in (None, "none"):
                if usage.reasoning is None:
                    bits.append("reasoning not reported")
                else:
                    flags.append(f"asked to think at {effort}, did not")
            prefix = prefix_reading(usage.cache_share(replayed=replayed), replayed=replayed)
            if prefix.state == "unreported":
                bits.append("prefix not reported")
            elif prefix.share is not None:
                bits.append(f"{prefix.share_text} prefix cached")
        # "replayed", not "cached": OUR archive served it, and `cached` names the provider's discount.
        if replayed:
            bits.append("replayed")
        if error := payload.get("error"):
            flags.append(f"FAILED {error[:120]}")
        if retries := len(payload.get("schema_repair_errors") or ()):
            flags.append(f"re-asked {retries}x")
        if payload.get("finish_reason") == "length":
            flags.append("TRUNCATED at max_tokens")
        label = _node_label(record.node, record.round)
        return _Line("warn" if flags else "success", label, _joined([*bits, *flags]), round=record.round)

    def _progress(self, wait: _Wait, record: LLMCallProgressRecord | CellBeatRecord, who: str) -> _Line | None:
        """A wait is a state with a start: said at its first beat, and again only where what it
        says moves (``detail`` VERBATIM, its inner campaign); its reader ages it off the start."""
        cell = record if isinstance(record, CellBeatRecord) else None
        inner = None if cell is None else cell.inner
        says = (record.detail, inner)
        if self._waits.get(wait) == says:
            return None
        self._waits[wait] = says
        inner_at = None if inner is None else f"inner {inner.campaign_id}/{inner.cycle_id}"
        start = datetime.fromisoformat(record.timestamp) - timedelta(seconds=record.elapsed_s)
        since = f"since {start.astimezone(UTC):%H:%M:%S}Z"
        arm = None if cell is None else cell.arm
        return _Line("quiet", f"{who} waiting", _joined([since, record.detail, inner_at]), round=record.round, arm=arm)

    def _hold(self, key: str, record: ProviderHoldRecord) -> _Line | None:
        sender, held = record.sender, record.reading
        shown = None if (was := self._held.get(sender)) is None else was[0].reading
        if shown == held:
            return None
        self._held[sender] = (record, key)
        going = shown is not None and shown.since == held.since
        bits = [f"throttle {record.strikes}" if going else record.scope]
        if held.detail and not going:
            bits.append(f'"{held.detail}"')
        if held.at_once is not None:
            bits.append(f"{held.at_once} at once")
        if held.since is not None:
            bits.append(f"the run stops if throttled past {duration_words(record.gives_up_at - held.since)}")
        label = f"{'still ' if going else ''}rate-limited · {sender}"
        return _Line("warn", label, _joined(bits), "hold")

    @staticmethod
    def _opening(arm: Measuring, before: Iterable[_Announced]) -> str | None:
        """What an arm's turn opens that no turn *before* it in its round had: the arms' one sample order, a block."""
        walked = [held for held in before if held.asked and held.state.role.is_proposal]
        order, block, said = tuple(arm.sample_order), arm.block, list[str]()
        if order and not any(held.block or held.asked == order for held in walked):
            head = ", ".join(sample_tag(sid) for sid in order[:3])
            priors = f"{arm.n_priors} candidate prior{'' if arm.n_priors == 1 else 's'}"
            said.append(f"shared order {head}, … ({len(order)} samples; {priors})")
        if block is not None and not any(held.block and held.block["n"] >= block["n"] for held in walked):
            racing = f"{block['racing']} arm{'' if block['racing'] == 1 else 's'} racing"
            said.append(f"block {block['n']}/{block['of']} · {block['size']} cells · {racing}")
        return _joined(said)

    def _decided(self, record: DecisionRecord) -> _Line | None:
        """A round's election past a holed panel, *without* the cells that lack the part it is won on, else on them all;
        every other decision is its step's own line's to say."""
        if not isinstance(passed := record.inputs, PanelGatePass) or record.round is None:
            return None
        lacked = {part for cells in passed.ungraded.values() for part in cells.values()}
        without = passed.elects_on in lacked
        holed: list[str] = []
        for arm, cells in passed.ungraded.items():
            slots = self._arms[record.round, arm].slots
            if keys := [key for key, part in cells.items() if not without or part == passed.elects_on]:
                holed.append(f"{self._labels[arm]} {', '.join(sample_tag(slots[key]) for key in keys)}")
        reads = "without the cells nobody can grade"
        if not without:
            reads = f"on {passed.elects_on}, which every cell holds; {', '.join(sorted(lacked))} is missing on some"
        label = f"{_round_lead(record.round)} elects {reads}"
        return _Line("warn", label, f"{'; '.join(holed)}: {passed.said}", lifetime="run", round=record.round)

    def _race_standing(self, record: RaceStandingRecord) -> _Line | None:
        """An arm's P(best), said at its first reading; a block race says its blocks."""
        held, against = self._arms.get((record.round, record.current)), record.paired_breakdown
        if held is None or held.block or record.current == self._stood:
            return None
        self._stood = record.current
        who, n = self._labels[record.current], len(against)
        detail = f"P(best)={record.p_best:.1%} @ q{record.n_samples}"
        if against:
            hardest, p = min(against.items(), key=lambda kv: kv[1])
            rival = self._labels.get(hardest, hardest[:6])
            detail += f" vs hardest {rival} (P(c>p)={p:.1%}) of {n} prior{'' if n == 1 else 's'}"
        return _Line("quiet", f"{who} · {record.member}", detail, round=record.round, arm=record.current)

    def _arm(self, record: ArmRecord) -> _Line:
        before = [held for (at, _), held in self._arms.items() if at == record.round]
        self.announce(record)
        arm, detail = record.state, None
        match arm:
            case Measuring() if arm.role.is_proposal:
                detail = self._opening(arm, before)
            case Proposed() if refused := fatal_validation_failures(arm.validation_failures):
                # Said as its round is proposed, and through it: no cell of its own ever says it.
                said = "; ".join(failure_text(vf) for vf in refused)
                label = f"{arm.label} is invalid and will not be measured"
                return _Line("warn", label, said, "round", record.round, record.arm)
            case Proposed():
                detail = " → ".join(
                    f"{v.node} ({v.mode}): {', '.join(v.loci) or 'nothing'}" for v in arm.individual.lineage.variations
                )
            case Cut() | Measured():
                fold = self.fold(record.round, record.arm)
                composite = None if fold is None else fold.role("composite")
                detail = None if composite is None else composite.point
        tone: Tone = "success" if isinstance(arm, Cut | Measured) else "quiet"
        return _Line(tone, arm.label, detail or None, round=record.round, arm=record.arm)

    def _sample_scored(self, record: SampleScoredRecord, basis: FoldBasis) -> _Line:
        at = record.round
        self._waits.pop((at, record.arm, record.position), None)
        scored, total = (record.sample_idx or 0) + 1, record.sample_total
        count = f"{scored}/{total}" if total else None
        # A pass no arm walks (a bench pass, a verify) is no candidate of the round.
        if (arm := self.take(record, basis)) is not None:
            label = f"{self._labels[arm]} · scoring"
            composite = role_level("composite", self._arms[at, arm].rows, banded=False)
            said = None if composite is None else composite.point
            return _Line("quiet", f"{label} {count}" if count else label, said, round=at, arm=arm)
        if self._bench is None:
            return _Line("quiet", f"scoring {count}" if count else "scoring", round=at)
        # The candidate and the count lead: a ray chip truncates.
        arm, candidate, who, rows, taken = self._bench
        tally = f"bench {scored}/{total or ('?' if rows is None else rows)}"
        taken.append(record.result)
        fitness = role_level("fitness", basis.sheet(taken), banded=False)
        label = f"{candidate} · {tally}" if candidate else tally
        return _Line("quiet", label, who if fitness is None else f"{who} · {fitness.point} so far", arm=arm)

    def _lookahead(self, record: SampleStartedRecord) -> _Line | None:
        """The look-ahead a walk runs under, said where it moves."""
        window = (record.sample_lookahead, record.sample_abreast)
        held, total = (*window, record.lookahead_expires), record.sample_total
        if held == self._window:
            return None
        opening, self._window = self._window is None, held
        armed = window != (1, 1)
        detail = (
            f"a {record.role.value} pass runs at Max speed; no press reaches it"
            if armed and PASSES[record.role].max_speed
            else (
                f"{total} samples run one at a time; `set-sample-lookahead N|max --abreast N|all` overlaps them"
                if total > 1
                else None
            )
            if opening and not armed
            else (f"of {total} samples, armed" if total else "armed")
            if opening
            else "armed — expires when this round finishes scoring"
            if armed and record.lookahead_expires
            else "armed — stands every round"
            if armed
            else "back to sequential"
        )
        axes = lookahead_axes(*window)
        return _Line("quiet", f"sample look-ahead {axes}", detail, "round", record.round)

    def _phase(self, record: PhaseRecord) -> _Line | None:
        if isinstance(record.act, InitOpened) and (notes := record.act.warnings):
            if len(notes) == 1:
                return _Line("warn", notes[0].title, notes[0].detail, "run")
            said = "; ".join(note.title for note in notes)
            return _Line("warn", f"{len(notes)} preflight warnings", said, "run")
        if record.phase != CampaignPhase.BENCH:
            return None
        # Without this bracket the pass's row ticks read as the last candidate scoring again.
        view = record.act
        if not isinstance(view, PassOpened):
            if record.step == "exit":
                self._bench = None
            return None
        candidate = view.arm.label or None
        who = "origin" if view.subject == "origin" else f"R{view.arm.round} selection"
        self._bench = _BenchPass(view.arm.key, candidate, who, view.rows, [])
        label = f"{candidate} · bench pass" if candidate else "bench pass"
        return _Line("quiet", label, f"{who} · {view.rows} held-out rows", arm=view.arm.key)
