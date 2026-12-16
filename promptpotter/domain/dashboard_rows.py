from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from typing import Any, Literal, NamedTuple, get_args

from pydantic import Field, computed_field

from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.arms import ArmState, Proposed, arm_name
from promptpotter.domain.bench import BenchReading
from promptpotter.domain.failures import ValidationFailure
from promptpotter.domain.l4.proxies import PanelPrecision, panel_precision
from promptpotter.domain.layer_fold import Unbounded
from promptpotter.domain.money_text import CEILING_METER_LABELS, count_text, usd_text
from promptpotter.domain.opt_search_point import EvidenceGrounding, NodePrompt
from promptpotter.domain.origin_panel import LineRate, OverlapReading, line_by_individual, newest_line
from promptpotter.domain.paired_reading import ArmKey, ArmName, Estimate, PairedReading, ReadingState
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phase_acts import RowsRan
from promptpotter.domain.phases import RUN_PHASE_INFO, STOP_REASON_INFO, RunState, stop_mark
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.records.run_phase import ErrorRecord
from promptpotter.domain.results_health import health_reading, origin_said
from promptpotter.domain.round import OptimizerFact
from promptpotter.domain.round_ending import RoundAdvance, RoundEnding
from promptpotter.domain.round_health import HEALTH_GRADE_INFO, HealthGrade, HealthReading
from promptpotter.domain.ruler import LevelSeries, ThetaCaveat
from promptpotter.domain.said import Said, Tone, pinned
from promptpotter.domain.scoring import Grade, GradedCell, MeasuredCell, SampleStatus, is_hit
from promptpotter.domain.spend import (
    CAP_AXIS_INFO,
    CAP_BOOK_WORDS,
    CAP_CLAMP_WORDS,
    Budget,
    CapAxis,
    CeilingMeter,
    Overshoot,
    SpendCount,
)
from promptpotter.domain.spend_rollup import BilledSpend, SpendRollup
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.verification import VerifyReading
from promptpotter.shared.clock import duration_words
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded

#: `noise`: the cells were measured no more sharply than they landed apart; `spread`: they differ.
PrecisionVerdict = Literal["noise", "spread"]

PRECISION_VERDICT_ADVICE: Worded[PrecisionVerdict, str] = Worded(
    {
        "noise": "The panel is re-reading its own noise — sharpen the cells before buying more of them.",
        "spread": "The cells genuinely differ — that spread is signal about where this optimizer prompt works.",
    }
)


def precision_verdict(precision: PanelPrecision) -> PrecisionVerdict:
    return "noise" if precision.estimation_sd >= precision.observed_sd else "spread"


#: Against the last earlier round that measured any; `readded` was measured before, but not in it.
SampleMovement = Literal["new", "readded", "gained", "lost", "kept"]

SAMPLE_MOVEMENT_LABELS: Worded[SampleMovement, str] = Worded(
    {"new": "new", "readded": "re-added", "gained": "gained position", "lost": "lost position", "kept": "kept position"}
)
assert SAMPLE_MOVEMENT_LABELS.keys() == set(get_args(SampleMovement))
#: The ink a movement is drawn in; a re-added sample reads as new.
SAMPLE_MOVEMENT_TONE: Worded[SampleMovement, Tone] = Worded(
    {"new": "attention", "readded": "attention", "gained": "success", "lost": "warn", "kept": "quiet"}
)


def sample_status(facts: MeasuredCell, grade: Grade) -> SampleStatus:
    """`ERR` and `UNSC` are asked BEFORE the grade: an errored row grades `fitness = 0.0`, which reads as a MISS."""
    if facts.errored:
        return "ERR"
    if grade.unscored is not None:
        return "UNSC"
    return "HIT" if is_hit(grade.fitness) else "MISS"


class DashboardSample(StrictModel):
    """One scored sample as `dashboard.json` serves it, display-trimmed and one shape in any state."""

    position: int = Field(description="The sample's slot in the bank the cycle drew, not its place in the walk.")
    sample_key: str = Field(description="What the sample IS (`Sample.key`).")
    status: SampleStatus = Field(description="The grading verdict.")
    fitness: float | None = Field(
        default=None, description="The graded per-cell score `status` is the verdict of; null on an errored row."
    )
    terminal_node: str | None = Field(
        default=None, description="The deepest pipeline node the row reached; null where it names none."
    )
    cached: bool = Field(
        default=False, description="Measurement reused from a prior identical searchpoint, not a fresh call."
    )
    cost_s: float | None = Field(
        default=None, description="Seconds producing this row cost, summed off `step_timings`; null without them."
    )
    predicted: str = Field(default="", description="Prediction, trimmed for display; empty on a verifier-graded row.")
    ground_truth: str = Field(
        default="", description="Ground truth, trimmed for display; empty declares a verifier-graded row."
    )
    ground_truth_text: str = Field(description="`ground_truth` as a surface shows it (`scoring::ground_truth_text`).")
    query: str = Field(default="", description="Query, trimmed for display.")
    input_tokens: int | None = Field(default=None)
    output_tokens: int | None = Field(default=None)
    cache_read_tokens: int | None = Field(
        default=None, description="Input tokens the provider served off its prefix cache; null where unreported."
    )


class DashboardCandidate(FrozenModel):
    """One candidate as `dashboard.json` serves it, the same shape live or closed."""

    reading: ArmReading

    def spend_line(self, unread: str) -> str:
        """Its own bill as the terminal prints it, *unread* where none is served."""
        spend = self.reading.spend
        return f"  {self.reading.arm.label} {unread if spend is None else spend.reading}"


class ServedArm(DashboardCandidate):
    """One arm as every round read serves it: its reading, its searchpoint and why it was refused."""

    rank: int | None = Field(
        description="`Round.ranked`'s rank over every arm the round read, the re-read parent included, so a place "
        "the parent held is a gap among the served arms; null where nothing is ranked (unfiled or live)."
    )
    prompts: dict[str, NodePrompt] | None = Field(
        default=None, description="`OptSearchPoint.prompts`; null until the candidate is announced."
    )
    resolved_params: dict[str, Any] | None = None
    validation_failures: list[ValidationFailure] = Field(default_factory=list)
    evidence_grounding: EvidenceGrounding | None = None

    @classmethod
    def of(cls, reading: ArmReading, arm: ArmState, rank: int | None) -> ServedArm:
        return cls(
            reading=reading,
            rank=rank,
            prompts=arm.individual.prompts,
            evidence_grounding=arm.individual.lineage.evidence_grounding,
            resolved_params=None if isinstance(arm, Proposed) else arm.resolved_params,
            validation_failures=arm.validation_failures,
        )


class LiveCandidate(ServedArm):
    """A candidate of the round in flight, with its sample tape beside its served arm."""

    pipeline_overlay: dict[str, dict[str, Any]] | None = None
    samples: list[DashboardSample] = Field(default_factory=list)
    open_cells: list[int] = Field(
        default_factory=list,
        description="The positions of this arm's cells out now, oldest first; empty between its walks.",
    )


class LineArm(DashboardCandidate):
    """One arm of a cycle's served line, a closed row and a live one in one shape."""

    address: str = Field(description="The candidate's address on the cycle that ran it.")
    in_flight: bool = Field(description="Whether a cell of it is out now; false on a closed round.")
    verify: VerificationMark | None = Field(description="This arm's latest verify pass, in flight or ended.")
    bench: VerificationMark | None = Field(description="The same, of its held-out bench pass.")
    overlap: LineRate | None = Field(description="Overlap on the pinned subset, else the origin panel, or null.")


class AheadArm(FrozenModel):
    """A candidate the head holds that a past moment does not: where it sits on the axis, and no value."""

    address: str = Field(description="The candidate's address on the cycle that ran it, as its `LineArm`'s.")
    arm: ArmName


AHEAD_LABELS: Worded[Literal["ahead"], str] = Worded({"ahead": "not yet measured at this moment"})


# A series the Candidates chart draws beside a metric's own bar, each named by its legend.
type CandidateSeries = Literal["mask", "overlap", "verify", "bench", "cached"]


class CandidateSeriesWords(NamedTuple):
    legend: str
    hint: str


CANDIDATE_SERIES_WORDS: Worded[CandidateSeries, CandidateSeriesWords] = Worded(
    {
        "mask": CandidateSeriesWords(
            "masked", "Every score re-read under the criterion you built — the on-disk composite is untouched."
        ),
        "overlap": CandidateSeriesWords(
            "overlap",
            "Read on the same cells — the only bars here that can be differenced against each other, and a candidate "
            "that did not answer all of them is blank rather than short. By default the cells C0 and each new best "
            "since all answered; pin your own with the set below.",
        ),
        "verify": CandidateSeriesWords(
            "verify",
            "An open diamond: this candidate on search cells its rounds never bought, read on those fresh cells alone "
            "— the check on the level its bar claims. Picked hardest-first, they sit below that level by construction.",
        ),
        "bench": CandidateSeriesWords(
            "bench · held out",
            "A filled diamond: this candidate on the held-out bench set — questions no round of the search ever read. "
            "Graded for the origin as the run starts and for the selection as it ends, so most bars carry none.",
        ),
        "cached": CandidateSeriesWords(
            "share from cache",
            "Share of each candidate's scored panel that was replayed from the archive rather than measured.",
        ),
    }
)


class OptimizerLimit(FrozenModel):
    """One knob an optimizer declares as bounding its run, which a fork may reconcile."""

    node: str
    knob: str
    label: str
    # ``None`` where the knob is declared off; ``unbounded`` where it binds nothing.
    value: float | Unbounded | None
    # A whole count; otherwise a fraction in [0, 1].
    integer: bool


class RunLimits(StrictModel):
    """A cycle's limits: its launch's wiring and every standing patch, folded in arrival order."""

    # Its money axes are the CAMPAIGN's ceiling, which every live cycle shares.
    budget: Budget = Budget()
    overshoot: bool = Field(
        default=False, description="Whether a call holds its node's mean billed cost rather than its worst case."
    )
    optimizer: list[OptimizerLimit] = Field(default_factory=list)


class CapReading(FrozenModel):
    """One cap as it binds, read against its own book, every figure in the axis's wire unit."""

    axis: CapAxis
    asked: float | None = Field(description="What the operator asked; null asked no cap.")
    armed: float | None = Field(description="The cap the next launch binds at; null is no cap.")
    used: float | None = Field(description="What the axis's book has used; null where it reads nothing now.")
    meter: CeilingMeter | None = Field(description="What a money axis's book counts; null on rounds and the clock.")
    count: SpendCount | None = Field(description="A money axis's book by part; null on rounds, the clock and a replay.")
    fill: float | None = Field(description="`used` over `armed`, where both stand: the one meter a surface draws.")

    @classmethod
    def of(
        cls,
        axis: CapAxis,
        *,
        asked: float | None,
        armed: float | None,
        used: float | None,
        meter: CeilingMeter | None,
        count: SpendCount | None,
    ) -> CapReading:
        if count is not None:
            used = getattr(count.counted, axis)
        fill = None if armed is None or used is None else used / armed if armed else 1.0
        return cls(axis=axis, asked=asked, armed=armed, used=used, meter=meter, count=count, fill=fill)

    @computed_field(description="The cap's rows in words: `cap` or `clamp`, `used`, `book`.")  # type: ignore[prop-decorator]
    @property
    def lines(self) -> list[Said]:
        info = CAP_AXIS_INFO[self.axis]
        cap = "no cap" if self.armed is None else _cap_words(self.axis, self.armed)
        asked = self.asked
        clamped = asked is not None and asked != self.armed
        if asked is not None and clamped:
            cap = f"armed {cap} (asked {_cap_words(self.axis, asked)}, {CAP_CLAMP_WORDS['allowance']})"
        rows = [Said(key="clamp" if clamped else "cap", tone="attention" if clamped else "quiet", label=cap)]
        if self.used is not None:
            rows.append(Said(key="used", tone="quiet", label=f"{_cap_words(self.axis, self.used)} {info.used}"))
        book = [CAP_BOOK_WORDS[info.book]]
        if self.meter is not None:
            label = CEILING_METER_LABELS[self.meter]
            face = {"usd": Budget(usd=0.0), "tokens": Budget(tokens=0)}.get(self.axis)
            parts = None if self.count is None or face is None else count_text(self.count, label, on=face)
            book.append(parts or label)
        rows.append(Said(key="book", tone="quiet", label=" · ".join(book)))
        return rows

    def terminal_lines(self) -> list[str]:
        """THE terminal wording of the row: the head, then the rows' words; a clamp takes its own line."""
        head = f"{CAP_AXIS_INFO[self.axis].short.lower():<7}"
        first, *rest = (row.label for row in self.lines)
        if self.lines[0].key != "clamp":
            return [head + " · ".join([first, *rest])]
        return [head + first, " " * len(head) + " · ".join(rest)]


class ArmedCaps(FrozenModel):
    """Every cap of a cycle as it binds, in `CAP_AXIS_INFO` order."""

    caps: list[CapReading]
    said: str = Field(description="The rows in words, one per line: the terminal's rendering.")

    @classmethod
    def of(cls, caps: list[CapReading]) -> ArmedCaps:
        return cls(caps=caps, said="\n".join(line for cap in caps for line in cap.terminal_lines()))


class ServedOvershoot(Overshoot):
    """`Overshoot` as the dashboard serves it: its numbers, and their sentence beside them."""

    @classmethod
    def of(cls, o: Overshoot) -> ServedOvershoot:
        return cls(**dict(o))

    @computed_field(description="Its calls billed past their hold, in words; null where none was.")  # type: ignore[prop-decorator]
    @property
    def said(self) -> Said | None:
        if self.calls == 0:
            return None
        noun = "call" if self.calls == 1 else "calls"
        return Said(key="overshot", tone="quiet", label=f"{self.calls} {noun} past their hold by {usd_text(self.usd)}")


def _cap_words(axis: CapAxis, value: float) -> str:
    if axis == "usd":
        return usd_text(value)
    if axis == "wall_clock_s":
        return duration_words(value)
    return f"{int(value):,}" if axis == "rounds" else f"{int(value):,} tokens"


VerificationState = Literal["running", "done", "failed"]


class VerificationMark(FrozenModel):
    """The latest verify or bench pass on one arm, as its records left it."""

    kind: MeasurementRole
    arm: ArmName = Field(description="The arm the pass measures; `arm.key` joins it to its row.")
    state: VerificationState
    rows: int = Field(description="Rows the pass sends.")
    scored: int = Field(description="Rows of it scored so far.")
    level: Estimate | None = Field(description="Fitness over the rows scored; null before a row and on a failed pass.")
    failed_as: ReadingState | None = Field(description="How a `failed` pass reads; null otherwise.")

    def scored_one(self, level: Estimate | None) -> VerificationMark:
        return self.model_copy(update={"scored": self.scored + 1, "level": level})

    def ended(self, *, scored: int, level: Estimate | None, failed_as: ReadingState | None) -> VerificationMark:
        state: VerificationState = "done" if failed_as is None else "failed"
        return self.model_copy(
            update={
                "state": state,
                "scored": scored,
                "level": level if failed_as is None else None,
                "failed_as": failed_as,
            }
        )

    def orphaned(self) -> VerificationMark:
        return self.ended(scored=self.scored, level=None, failed_as=ReadingState.PASS_STOPPED)


class RoundHealth(FrozenModel):
    """A round's degradation grade as a surface reads it, worded now off the facts its close stamped."""

    grade: HealthGrade
    reading: HealthReading | None = Field(description="Why the grade is not healthy; null if `healthy`/`unmeasured`.")
    origin: Said | None = Field(description="Round 0 read against its constant-answer floor; null where none.")

    @classmethod
    def of(cls, close: RoundClosedRecord) -> RoundHealth:
        return cls(
            grade=close.health.grade,
            reading=health_reading(close.round, close.health),
            origin=None if close.start is None else origin_said(close.start, close.health),
        )


ARM_SPLIT_UNKNOWN = (
    "A call of an arm's pass in this round was filed before calls named their arm, so which arm paid it is unknown."
)


class RoundRemainder(FrozenModel):
    """What a round billed beyond its arms' own (`ArmReading.spend`)."""

    spend: BilledSpend | None = Field(
        description="The calls its arms share (L1 generate, critique, L2, a panel's) and every pass on no arm of "
        "it (a parent re-read, a displaced arm); null where `unknown` says why."
    )
    unknown: str | None = Field(
        description="Why neither this nor any arm's own bill reads: which arm paid a call is unknown. Null where the "
        "split is known."
    )


# A closed arm served no bill where the split is known: no call names it, and a line of it may have sent.
ARM_BILL_UNKNOWN = "unknown: no call names it, it may have paid"


def round_spend_lines(rnd: int, remainder: RoundRemainder | None, arms: Sequence[DashboardCandidate]) -> list[str]:
    """A closed round's remainder, then each arm's own bill, a null one unknown: the terminal's rendering."""
    if remainder is None:
        head = "no call filed"
    elif remainder.spend is None:
        return [f"round {rnd} · {remainder.unknown}"]
    else:
        head = f"beyond its arms {remainder.spend.reading}"
    return [f"round {rnd} · {head}", *(arm.spend_line(ARM_BILL_UNKNOWN) for arm in arms)]


class ServedRound(FrozenModel):
    """A closed round as a dashboard serves it: its arms, its election and its health."""

    round: int
    leading: ArmName | None = Field(description="The one arm this round is read off, as its selector named it.")
    ending: RoundEnding | None = Field(description="How the round ended on `leading`; null where it holds no election.")
    advance: RoundAdvance | None = Field(description="Its election's advance of the line; null where it holds none.")
    # `leading` (`b`) over the adopted (`a`) on the round's draw, which `advance` reads; null with no election.
    crown: PairedReading | None
    decided_on: str | None = Field(
        default=None, description="The reading the round was decided on, worded; null where none is banked."
    )
    # The round's own arms: a reference it re-read is no row of it.
    candidates: list[DashboardCandidate] = Field(default_factory=list)
    # Measurement order, off the longest candidate sequence: PoBB truncates losers.
    selection: list[int] = Field(default_factory=list)
    health: RoundHealth
    # C0 and each new best since on ONE shared set of cells: the only basis two rounds can be differenced on.
    origin_panel: OverlapReading
    # ``None`` on a non-L4 round. The VERDICT rides `candidates[].reading.vs_reference`.
    panel_precision: PanelPrecision | None = None
    optimizer_facts: list[OptimizerFact] = Field(default_factory=list)
    panel_precision_verdict: PrecisionVerdict | None = Field(description="The lever `panel_precision` calls for.")
    selection_movement: list[SampleMovement] = Field(description="How each `selection` sample moved since measured.")
    measured: list[int] = Field(description="The samples `selection` holds, each once, in id order.")
    hold_up: Estimate | None = Field(description="This round's promotion read on every row it met; null if none.")
    hold_withheld: ThetaCaveat | None = Field(
        description="The caveat that withholds a promotion's `hold_up` (its level's or the adopted's, worded by "
        "`THETA_CAVEAT_INFO`); null where the hold is read or the round promoted none."
    )
    remainder: RoundRemainder | None = Field(
        description="What it billed beyond its arms' own; null where its ledger filed no call in it, and off the "
        "dashboard."
    )
    rows_ran: RowsRan | None = Field(description="How its last measure's rows ran; null where it recorded none.")

    def served(self, verify: Mapping[ArmKey, VerifyReading], spent: SpendRollup | None) -> ServedRound:
        """Each candidate with its arm's verify reading and its own calls' bill, the round with the rest of
        *spent* (its calls priced on the account's book; ``None`` where it filed none): only the serving seam
        holds them."""
        remainder = (
            None
            if spent is None
            else RoundRemainder(
                spend=spent.bill_beyond({row.reading.arm.key for row in self.candidates}),
                unknown=ARM_SPLIT_UNKNOWN if spent.arm_unknown else None,
            )
        )
        candidates = [
            DashboardCandidate(reading=row.reading.served(verify.get(row.reading.arm.key), spent))
            for row in self.candidates
        ]
        return self.model_copy(update={"candidates": candidates, "remainder": remainder})

    def spend_lines(self) -> list[str]:
        return round_spend_lines(self.round, self.remainder, self.candidates)


def sample_movements(selection: Sequence[int], previous: Sequence[int], seen: Collection[int]) -> list[SampleMovement]:
    """*seen* is every sample an earlier round measured; a sample listed twice stands at its last position."""
    was = {sample_id: at for at, sample_id in enumerate(previous)}
    now = {sample_id: at for at, sample_id in enumerate(selection)}

    def movement(sample_id: int) -> SampleMovement:
        before = was.get(sample_id)
        if before is None:
            return "readded" if sample_id in seen else "new"
        at = now[sample_id]
        return "gained" if at < before else "lost" if at > before else "kept"

    return [movement(sample_id) for sample_id in selection]


class SampleRounds(FrozenModel):
    sample_id: int
    in_every_round: bool = Field(description="Whether every measuring round measured it")
    said: Said = Field(description="How many of the measuring rounds measured it, and what a bar reads on it.")


class SampleCoverage(FrozenModel):
    """Every sample a closed round measured, in id order: the set a sample-set picker offers."""

    samples: list[SampleRounds]
    first_measured: list[int] = Field(description="The same samples in the order the rounds first measured them.")

    @classmethod
    def of(cls, rounds: Sequence[ServedRound]) -> SampleCoverage:
        measuring = [set(r.selection) for r in rounds if r.selection]
        counts = Counter(sample_id for ids in measuring for sample_id in ids)
        return cls(
            samples=[_sample_rounds(s, n, len(measuring)) for s, n in sorted(counts.items())],
            first_measured=list(dict.fromkeys(s for r in rounds for s in r.selection)),
        )


def _sample_rounds(sample_id: int, rounds: int, of: int) -> SampleRounds:
    every = rounds == of
    clause = "every bar can be read on it." if every else "a bar for a round that never bought it is blank, not zero."
    said = Said(key="sample_rounds", tone="quiet", label=f"Measured in {rounds}/{of} rounds — {clause}")
    return SampleRounds(sample_id=sample_id, in_every_round=every, said=said)


def _selection(close: RoundClosedRecord) -> list[int]:
    arms = close.cells
    longest = arms[max(arms, key=lambda k: (len(arms[k]), k))] if arms else []
    return list(dict.fromkeys(close.positions[key] for key, _, _ in longest))


_PASS_SENDS = frozenset({MeasurementRole.VERIFY, MeasurementRole.BENCH})

# A cell's launch line, as its `sample_started` and `sample_scored` both name it: round, individual, role, position.
type LaunchedCell = tuple[int, str, MeasurementRole, int]


class ArmSends:
    """Each arm's launch lines not answered replayed, every launch's: a line is answered replayed by the next
    scored row of its cell reading `cached`, before its cell launches again or the next launch wires. An arm's
    own and catch-up lines count by (round, arm), a verify or bench pass's by its individual across rounds;
    neither a launch nor an entry resets it, since a displaced walk paid."""

    def __init__(self) -> None:
        self._unreplayed: Counter[tuple[int | None, str]] = Counter()
        self._open: dict[LaunchedCell, tuple[int | None, str]] = {}

    def started(self, cell: LaunchedCell) -> bool:
        """Whether *cell*'s launch line is one an arm counts."""
        rnd, individual, role, _ = cell
        if not PASSES[role].arm and role not in _PASS_SENDS:
            return False
        of = (rnd if PASSES[role].arm else None, individual)
        self._unreplayed[of] += 1
        self._open[cell] = of
        return True

    def scored(self, cell: LaunchedCell, *, cached: bool) -> bool:
        """Whether *cell*'s scored row answered its open line replayed."""
        of = self._open.pop(cell, None)
        if of is None or not cached:
            return False
        self._unreplayed[of] -= 1
        return True

    def wired(self) -> None:
        """A launch wired: a line still open is never answered."""
        self._open.clear()

    def unreplayed(self, rnd: int, arm: ArmKey) -> int:
        return self._unreplayed[rnd, arm] + self._unreplayed[None, arm]


def served_rounds(
    closes: Sequence[RoundClosedRecord],
    series: LevelSeries | None,
    bench: Mapping[int, BenchReading],
    outer: Mapping[tuple[int, ArmKey], Sequence[GradedCell]],
    rows_ran: Mapping[int, RowsRan],
    sends: ArmSends,
) -> list[ServedRound]:
    """*closes* as a dashboard serves them, each candidate read on the line's origin panel, the
    *bench* reading of its round where its point is the one benched, its leader's precision
    on the *outer* cells it and the origin hold (`narration.py::Narration.outer`), and how its rows ran."""
    ordered = sorted(closes, key=lambda r: r.round)
    head = ordered[0].election if ordered and ordered[0].round == 0 else None
    origin = () if head is None else outer.get((0, head.ended_on), ())
    line = line_by_individual(newest_line(r.origin_panel for r in reversed(ordered)))
    served: list[ServedRound] = []
    previous: Sequence[int] = ()
    seen: set[int] = set()
    for close in ordered:
        selection = _selection(close)
        movement = sample_movements(selection, previous, seen)
        if selection:
            previous = selection
            seen.update(selection)
        election, benched = close.election, bench.get(close.round)
        ending, leading = election.ending, election.leading
        held = election.adopted if ending.moves_line else None
        precision = (
            None
            if leading is None or ending is RoundEnding.ADOPTED
            else panel_precision(outer.get((close.round, leading), ()), origin)
        )
        readings = [
            r.on_line(line).launches(sends.unreplayed(close.round, r.arm.key))
            for r in close.arm_readings()
            if r.role.is_proposal
        ]
        served.append(
            ServedRound(
                round=close.round,
                leading=None if leading is None else arm_name(leading, close.arms[leading], close.round),
                ending=ending,
                advance=election.advance,
                crown=election.crown,
                decided_on=None if election.deciding_pair is None else election.deciding_pair.decided_text,
                candidates=[
                    DashboardCandidate(
                        reading=reading
                        if benched is None or reading.arm.key != benched.arm.key
                        else reading.model_copy(update={"bench": benched})
                    )
                    for reading in readings
                ],
                selection=selection,
                health=RoundHealth.of(close),
                origin_panel=close.origin_panel,
                panel_precision=precision,
                optimizer_facts=close.optimizer_facts,
                panel_precision_verdict=None if precision is None else precision_verdict(precision),
                selection_movement=movement,
                measured=sorted(set(selection)),
                hold_up=None if series is None or held is None else series.hold(close.round, held.round),
                hold_withheld=None if series is None or held is None else series.withholding(close.round, held.round),
                remainder=None,
                rows_ran=rows_ran.get(close.round),
            )
        )
    return served


def run_said(error: ErrorRecord | None, run: RunState, health: RoundHealth | None, *clocked: Said) -> Said | None:
    """The loudest of the stop the run ended or paused on, its fault, its last round's critical health and the *clocked*
    rows a read with a clock adds, where loud enough: the one line each medium pins for this run."""
    rows = list(clocked)
    # The run's stop, a pause's included, inked by its outcome: its words and the step past it,
    # ahead of its fault, whose message a failed stop's words carry.
    if (stop := run.stop) is not None and stop.stop_reason is not None:
        info = STOP_REASON_INFO[stop.stop_reason]
        tone = stop_mark(stop.stop_reason)[1]
        rows.append(Said(key="run_stop", tone=tone, label=stop.said, detail=info.next_step))
    if error is not None:
        rows.append(Said(key="run_fault", tone="danger", label=error.message, detail=error.detail))
    # A run holding for the operator says why on its own card.
    if health is not None and not RUN_PHASE_INFO[run.run_phase].awaits_operator:
        if health.grade == "critical" and health.reading is not None:
            rows.append(
                Said(
                    key="round_critical",
                    tone=HEALTH_GRADE_INFO["critical"].tone,
                    label=health.reading.title,
                    detail=health.reading.advice,
                )
            )
        if health.origin is not None and health.origin.tone == "danger":
            rows.append(health.origin)
    return pinned(rows)
