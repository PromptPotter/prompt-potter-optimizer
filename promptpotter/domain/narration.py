from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, datetime, timedelta
from typing import ClassVar, Literal, NamedTuple, assert_never, get_args

from promptpotter.domain.arms import ArmState, Cut, Measured, Measuring, Proposed, arm_end, arm_name
from promptpotter.domain.backend import BackpressureReading
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.change import change_text, changed_from
from promptpotter.domain.cycle_paths import ArmKey, CycleHop
from promptpotter.domain.draft_edit import LookaheadAbreast
from promptpotter.domain.failures import failure_text, fatal_validation_failures
from promptpotter.domain.fitness_fold import ArmFold, FoldBasis, role_level
from promptpotter.domain.l4.proxies import outer_cells
from promptpotter.domain.money_text import budget_text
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
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell, SampleStatus, sample_status
from promptpotter.domain.spend import prefix_reading
from promptpotter.domain.spend_rows import MONEY_STOPS
from promptpotter.domain.strict_model import FrozenModel, StrictModel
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
        "measurements stay the same, and the run still counts as a controlled one.",
        "holds_this_round": "Runs this round's scoring with these calls in flight, up to "
        "{pick_max} per candidate, then resets to one at a time. A cut discards at most one call. "
        "The measurements stay the same, and the run still counts as a controlled one.",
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


class ScoredRow(FrozenModel):
    """The row a scored line is about, as its mark stood under the basis it landed on."""

    # Its slot in the bank its cycle drew.
    position: int
    status: SampleStatus
    # The archive's address of its answer; ``None`` where nothing was filed.
    answer: str | None


class Narrated(NamedTuple):
    """One record's line, composed once: the readout writes it, the chat keeps it while it lives."""

    said: Said
    lifetime: Lifetime
    round: int | None
    arm: ArmKey | None
    scored: ScoredRow | None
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


class StandingArm(NamedTuple):
    """One arm of one round: what its lines say until its round closes, then what the close states, which no later line
    moves."""

    state: ArmState
    # Its own walks' rows by the walk fill, those its race's catch-ups drew, and the basis they fold under. They stand
    # to the next entry.
    own: CellSheet = NO_CELLS
    catch_ups: CellSheet = NO_CELLS
    basis: FoldBasis | None = None
    # The fold its last arm line or its close stated, which no cell line resets, and the one its rows fold to, once read.
    told: ArmFold | None = None
    folded: ArmFold | None = None
    # Its cells whose first line its race's catch-up drew.
    caught: tuple[str, ...] = ()
    # The sample ids its walks' openers asked, in the order asked; none once its round closes.
    asked: tuple[int, ...] = ()
    # Each cell's bank slot, off the first line that names it.
    slots: Mapping[str, int] = {}
    # The last turn it took in a block race (`Measuring.block`).
    block: dict[str, int] | None = None
    # The ordinal its next walk opens on: one past the last its opener or a cell of it filed.
    walk: int = 0
    # The cells an inner run wrote, as its close found them: a re-close with no rows keeps them.
    outer: tuple[GradedCell, ...] = ()
    closed: bool = False

    @property
    def rows(self) -> CellSheet:
        """Its own walks' cells where they read them, then each cell only a catch-up drew."""
        return self.own.filled_from(self.catch_ups)

    @property
    def fold(self) -> ArmFold | None:
        return None if isinstance(self.state, Proposed) else self.told or self.folded

    @property
    def tape(self) -> list[tuple[int, GradedCell]]:
        return [(self.slots[cell.key], cell) for cell in self.rows]

    def announced(self, record: ArmRecord) -> StandingArm:
        state, asked, block = record.state, self.asked, self.block
        walk = self.walk if isinstance(state, Proposed) else state.walk + 1
        if self.closed:
            return self._replace(walk=walk)
        if isinstance(state, Measuring):
            asked, block = tuple(dict.fromkeys([*asked, *state.sample_order])), state.block or block
        held = self._replace(state=state, told=record.fold, asked=asked, block=block, walk=walk)
        return held.read() if isinstance(state, Cut | Measured) else held

    def took(self, record: SampleScoredRecord, basis: FoldBasis) -> StandingArm:
        key, line = record.result.key, basis.sheet([record.result])
        if record.draw == "own":
            held = self._replace(own=self.own.filled_from(line))
        else:
            # A cell's first line states its draw.
            caught = self.caught if self.closed or key in self.slots else (*self.caught, key)
            held = self._replace(catch_ups=self.catch_ups.filled_from(line), caught=caught)
        slots = self.slots if key in self.slots else {**self.slots, key: record.position}
        # A reference read of a walking arm announces nothing: its cells alone file its ordinal.
        walk = max(self.walk, (record.walk or 0) + 1)
        return held._replace(basis=None if self.closed else basis, folded=None, slots=slots, walk=walk)

    def read(self) -> StandingArm:
        """With the fold its rows fold to, made once per row they take."""
        if (
            self.told
            or self.folded
            or self.basis is None
            or isinstance(self.state, Proposed)
            or not (rows := self.rows)
        ):
            return self
        return self._replace(folded=self.basis.fold(rows.cells))

    def stated(self, close: RoundClosedRecord, key: ArmKey) -> StandingArm:
        """As *close* states it: its fold covers the reference reads too."""
        rows, caught = self.rows, tuple(close.caught.get(key, ()))
        outer = outer_cells(rows.cells) if rows else self.outer
        held = self._replace(state=close.arms[key], told=close.folds.get(key), caught=caught, outer=outer, closed=True)
        return held._replace(basis=None, folded=None, asked=())

    def emptied(self) -> StandingArm:
        return self._replace(own=NO_CELLS, catch_ups=NO_CELLS, slots={})

    def handed(self) -> StandingArm:
        """What a read of the standing rounds holds: a walking arm's rows as one sheet, none once its round closed."""
        if not self.slots:
            return self
        rows = NO_CELLS if self.closed else self.rows
        return self._replace(own=rows, catch_ups=NO_CELLS, basis=None, slots={})


# A round's.
type StandingArms = Mapping[ArmKey, StandingArm]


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
    return None if standing is None else standing.selection_name


def row_basis(basis: FoldBasis | None, record: SampleScoredRecord) -> FoldBasis:
    """The basis *record*'s row folds under: its walk filed one before its first row."""
    assert basis is not None, f"a round {record.round} row lands before its fold basis"
    return basis


def _scored_row(record: SampleScoredRecord, basis: FoldBasis | None) -> ScoredRow:
    cell = record.result
    status = sample_status(cell, row_basis(basis, record).evaluator.graded_parts)
    return ScoredRow(position=record.position, status=status, answer=cell.facts.answer)


def blocks_said(arms: Iterable[StandingArm]) -> list[Said]:
    """The first block a round's *arms* raced and each one ended in: how many took it, whom it cut, how many survive."""
    # An arm's own walk ended in the block its cells reach, its race's catch-ups aside.
    took: list[tuple[int, ArmState]] = []
    of = 0
    for held in arms:
        if held.block is not None and (fold := held.fold) is not None:
            of, own = held.block["of"], fold.walked - len(held.caught)
            took.append((-(-own // held.block["size"]), held.state))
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


class Narration:
    """The ledger narrated once: each record kind's row, and the labels and holds every row reads. The arms it speaks of
    are its `CycleState`'s, handed in."""

    records: ClassVar[tuple[type[StrictModel], ...]] = get_args(NarratedRecord)

    def __init__(self) -> None:
        self.gate: ArmsGate | None = None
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
        self,
        sequence: int,
        record: NarratedRecord,
        arms: StandingArms,
        moved: StandingArms,
        closes: Closes,
        live: int | None,
        basis: FoldBasis | None,
        through: Callable[[int], Mapping[str, ArmState]],
    ) -> Narrated | None:
        """*arms* are its round's as the lines before *record* left them, *moved* those it moves, as it leaves them;
        *through* every arm up to a round, by its individual's id."""
        key = f"{record.record_type}-{sequence}"
        if (line := self._line(key, record, arms, moved, closes, live, basis, through)) is None:
            return None
        tone, label, detail, lifetime, at, arm = line
        scored = _scored_row(record, basis) if isinstance(record, SampleScoredRecord) else None
        said = Said(key=key, tone=tone, label=label, detail=detail)
        return Narrated(said, lifetime, at, arm, scored, self._declared, self._launched, self._entered)

    def _line(
        self,
        key: str,
        record: NarratedRecord,
        arms: StandingArms,
        moved: StandingArms,
        closes: Closes,
        live: int | None,
        basis: FoldBasis | None,
        through: Callable[[int], Mapping[str, ArmState]],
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
                return self._arm(record, moved[record.arm], arms.values(), through)
            case RaceStandingRecord():
                return self._race_standing(record, arms.get(record.current))
            case SampleScoredRecord():
                walking = None if record.arm is None else moved[record.arm]
                return self._sample_scored(record, walking, row_basis(basis, record))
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
                return self._decided(record, arms)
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

    def enter(self, round_num: int, live: int | None) -> None:
        """Every launch re-enters ``origin`` at round 0 to replay it."""
        if live is not None and round_num != live:
            self._entered += 1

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
            if (axis := MONEY_STOPS.get(stop.stop_reason)) is None or record.spend is None:
                return _Line(tone, label, _joined((stop.detail, stop.next_step)), "run")
            # Its sums are the run's state's (`dashboard_rows.py::run_said`).
            return _Line(tone, f"{label} of {record.spend.limit_text(axis)}", stop.next_step, "run")
        if (gate := self.gate) is None:
            return None
        # The arms gate's row, said while it holds; its drafts are served beside it (`change.py::Draft`).
        held = "The round" if live is None else f"Round {live}"
        drafts = f"{len(gate.drafts)} draft(s) to keep or change, arms of your own to add, or both"
        detail = drafts if gate.drafts else "no proposer ran: every arm this round measures is yours"
        return _Line("warn", f"{held} holds for your arms", detail, round=live)

    def _call_start(self, record: LLMCallStartRecord) -> _Line:
        chars = record.prompt_chars
        detail = _joined([record.model or "default", f"{chars:,}c prompt" if chars > 0 else None])
        return _Line("live", _node_label(record.node, record.round), detail, round=record.round)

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
    def _opening(arm: Measuring, before: Iterable[StandingArm]) -> str | None:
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

    def _decided(self, record: DecisionRecord, arms: StandingArms) -> _Line | None:
        """A round's election past a holed panel, *without* the cells that lack the part it is won on, else on them all;
        every other decision is its step's own line's to say."""
        if not isinstance(passed := record.inputs, PanelGatePass) or record.round is None:
            return None
        lacked = {part for cells in passed.ungraded.values() for part in cells.values()}
        without = passed.elects_on in lacked
        holed: list[str] = []
        for arm, cells in passed.ungraded.items():
            slots = arms[arm].slots
            if keys := [key for key, part in cells.items() if not without or part == passed.elects_on]:
                holed.append(f"{self._labels[arm]} {', '.join(sample_tag(slots[key]) for key in keys)}")
        reads = "without the cells nobody can grade"
        if not without:
            reads = f"on {passed.elects_on}, which every cell holds; {', '.join(sorted(lacked))} is missing on some"
        label = f"{_round_lead(record.round)} elects {reads}"
        return _Line("warn", label, f"{'; '.join(holed)}: {passed.said}", lifetime="run", round=record.round)

    def _race_standing(self, record: RaceStandingRecord, held: StandingArm | None) -> _Line | None:
        """An arm's P(best), said at its first reading; a block race says its blocks."""
        against = record.paired_breakdown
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

    def _arm(
        self,
        record: ArmRecord,
        held: StandingArm,
        before: Iterable[StandingArm],
        through: Callable[[int], Mapping[str, ArmState]],
    ) -> _Line:
        self._labels[record.arm] = record.state.label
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
                detail = change_text(changed_from(arm, through(record.round)))
            case Cut() | Measured():
                composite = None if held.fold is None else held.fold.role("composite")
                detail = None if composite is None else composite.point
        tone: Tone = "success" if isinstance(arm, Cut | Measured) else "quiet"
        return _Line(tone, arm.label, detail or None, round=record.round, arm=record.arm)

    def _sample_scored(self, record: SampleScoredRecord, walking: StandingArm | None, basis: FoldBasis) -> _Line:
        at = record.round
        self._waits.pop((at, record.arm, record.position), None)
        scored, total = (record.sample_idx or 0) + 1, record.sample_total
        count = f"{scored}/{total}" if total else None
        # A pass no arm walks (a bench pass, a verify) is no candidate of the round.
        if (arm := record.arm) is not None and walking is not None:
            label = f"{self._labels[arm]} · scoring"
            composite = role_level("composite", walking.rows, banded=False)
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
