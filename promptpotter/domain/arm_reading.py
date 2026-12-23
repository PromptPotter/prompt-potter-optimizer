import math
from collections.abc import Mapping
from typing import Literal, NamedTuple, get_args

from pydantic import Field, computed_field

from promptpotter.domain.arms import (
    ARM_END_INFO,
    ArmEnd,
    ArmRole,
    ArmState,
    ArmStateKind,
    Cut,
    Proposed,
    Refused,
    arm_end,
    walked_short,
)
from promptpotter.domain.bench import BenchReading, OwnLevel
from promptpotter.domain.fitness_fold import ArmFold
from promptpotter.domain.origin_panel import LineRate
from promptpotter.domain.paired_reading import (
    ArmKey,
    ArmName,
    Estimate,
    MeasurandUnit,
    PairedReading,
    level_text,
    lift_versus,
)
from promptpotter.domain.said import Said
from promptpotter.domain.spend import PrefixReading, TokenAccount
from promptpotter.domain.spend_rollup import BilledSpend, SpendRollup
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.verification import VerifyReading
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded


def order_floor(score: float | None) -> float:
    return score if score is not None else -math.inf


ScoreboardRankKey = tuple[bool, bool, float, float]


def scoreboard_rank_key(
    composite: float | None, fitness: float | None, *, is_leading: bool = False, is_partial: bool = False
) -> ScoreboardRankKey:
    """A mask lens (``mask/divergence.py``) passes no `is_leading`: pinned to rank 1 it cannot disagree."""
    return (
        is_leading,
        # A walk cut short read the prefix its race chose, a biased slice, not a smaller sample.
        not is_partial,
        order_floor(composite),
        order_floor(fitness),
    )


class ScoreboardRow(FrozenModel):
    """One rank-ordered row of a round's scoreboard: an arm's reading at its rank."""

    rank: int
    reading: ArmReading


type DisplayMetric = Literal["fitness", "composite"]


def fold_fitness_text(fold: ArmFold | None) -> str:
    fitness = None if fold is None else fold.role("fitness")
    return "—" if fitness is None else level_text(fitness.value, fitness.unit)


def criterion_reads_text(reads: Mapping[str, float]) -> str:
    """Each level the composite's text reads, as the composite block prints one."""
    return "  ".join(f"{name}={value:.3f}" for name, value in reads.items())


class DisplayMetricInfo(NamedTuple):
    label: str
    glyph: str
    title: str
    unit: MeasurandUnit


#: IN PICK ORDER — the tiebreak where the elected column is not among those shown.
DISPLAY_METRIC_INFO: Worded[DisplayMetric, DisplayMetricInfo] = Worded(
    {
        "fitness": DisplayMetricInfo(
            "fitness",
            "ƒ",
            "Mean per-cell fitness under the scoring formula, over the candidate's measured subset (subset-relative).",
            "score",
        ),
        "composite": DisplayMetricInfo(
            "composite",
            "∑",
            "The composite part of the campaign's evaluator (equals fitness under the defaults map).",
            "score",
        ),
    }
)
if set(DISPLAY_METRIC_INFO) != set(get_args(DisplayMetric.__value__)):
    raise RuntimeError("DISPLAY_METRIC_INFO is out of step with DisplayMetric (domain/arm_reading.py)")


Crown = Literal["elected", "uncontested"]


class ArmSamples(FrozenModel):
    """The cells one arm holds beside the walk its round asked of it; the one owner of its count sentence."""

    scored: int | None = Field(description="Cells the arm holds, catch-ups included; null on an arm never measured.")
    expected: int | None = Field(description="The walk's length; null until its first cell announces it.")
    cached: int | None = Field(description="Of `scored`, those replayed from the archive; null if never measured.")
    cached_share: float | None = Field(description="`cached` over `scored`; null where either is, or `scored` is 0.")
    own: int | None = Field(description="Of `scored`, the cells its own walks drew. Null on an arm never measured.")
    caught: int | None = Field(description="Of `scored`, the cells its race caught it up on; null if never measured.")

    @property
    def short(self) -> bool:
        """Its own walks drew fewer cells than its walk asked: a stop ended it, or none has yet."""
        return self.own is not None and self.expected is not None and self.own < self.expected

    # Null where its own walk took all it was asked and nothing was caught up; never whether a stop ended it.
    @computed_field(description="Its count sentence: `value` the caption, `detail` the sentence.")  # type: ignore[prop-decorator]
    @property
    def count(self) -> Said | None:
        own, caught, expected, short = self.own, self.caught or 0, self.expected, self.short
        if own is None or (not short and not caught):
            return None
        took = f"{own}/{expected}" if short else f"{own}"
        asked = f" of the {expected} samples asked" if short else ""
        more = f"; its race caught it up on {caught} more" if caught else ""
        return Said(
            key="arm_count",
            tone="quiet",
            label="Partial panel" if short else "Caught up",
            value=f"{took} +{caught} caught" if caught else took,
            detail=f"Its own walk took {own}{asked}{more}" + (" — a partial panel, not a verdict." if short else "."),
        )

    @classmethod
    def of(cls, arm: ArmState, fold: ArmFold | None, caught: int) -> ArmSamples:
        """*caught* is the cells its lines drew as a catch-up (`StandingArm.caught`)."""
        expected = None if isinstance(arm, Proposed) else arm.expected_samples
        scored, cached = (None, None) if fold is None else (fold.walked, fold.cached)
        own = None if scored is None else scored - caught
        return cls(
            scored=scored,
            expected=expected,
            cached=cached,
            cached_share=cached / scored if scored and cached is not None else None,
            own=own,
            caught=None if scored is None else caught,
        )


class ArmElection(FrozenModel):
    """What one arm's round decided about it. Built by :meth:`of` alone."""

    held: bool = Field(description="The round has held its election: what tells a crownless round from a scoring one.")
    selected: bool
    leading: bool = Field(description="The ONE arm its round is read off (`Election.leading`); false until then.")
    crown: Crown | None = Field(description="How a selected arm advanced; null on every arm not selected.")

    @classmethod
    def of(
        cls, key: ArmKey, *, held: bool, selected: ArmKey | None, leading: ArmKey | None, electable: int | None
    ) -> ArmElection:
        won = key == selected
        crown: Crown | None = None
        if won and electable is not None:
            crown = "elected" if electable > 1 else "uncontested"
        return cls(held=held, selected=won, leading=key == leading, crown=crown)


ArmVerdict = Literal[
    "retired", "invalid", "origin", "elected", "uncontested", "selected", "not_elected", "unmeasured", "awaiting"
]

ARM_VERDICT_LABELS: Worded[ArmVerdict, str] = Worded(
    {
        "retired": "retired",
        "invalid": f"{ARM_END_INFO['invalid'].label} — never measured",
        "origin": "origin",
        "elected": "won its round",
        "uncontested": "advanced uncontested",
        "selected": "selected",
        "not_elected": "not elected",
        "unmeasured": "no cell measured yet",
        "awaiting": "awaiting election",
    }
)
assert ARM_VERDICT_LABELS.keys() == set(get_args(ArmVerdict))


def arm_verdict(reading: ArmReading, *, retired: bool) -> ArmVerdict:
    if retired:
        return "retired"
    if reading.end == "invalid":
        return "invalid"
    if reading.role == MeasurementRole.ORIGIN:
        return "origin"
    election = reading.election
    if election.crown is not None:
        return election.crown
    if election.selected:
        return "selected"
    if election.held:
        return "not_elected"
    # A walked arm has cells (its state says how many of how many), so only a proposal has none.
    return "unmeasured" if reading.state == "proposed" else "awaiting"


class ArmReading(FrozenModel):
    """One arm of one round, read: every part lands when its fact exists, so an arm in flight sets fewer."""

    arm: ArmName = Field(description="THE key, and where the arm was walked.")
    role: ArmRole = Field(description="The origin, a proposal, or a reference (adopted, proposer) read on its cells.")
    sp_hash: str = Field(description="What it sends; not a key, a re-proposal shares it. Empty before measured.")
    changes_description: str
    state: ArmStateKind = Field(description="Where the arm's walk stands: proposed, being measured, or ended.")
    end: ArmEnd | None = Field(description="How its walk ended short of its panel; null while running or run whole.")
    walked_short: bool = Field(description="`end` names a stop of its walk; false on `invalid`, which never started.")
    refused_parameter: str | None = Field(description="The parameter the endpoint refused, where `end` is `refused`.")
    own: OwnLevel | None = Field(description="Its own level on its round's cells; null before a grade, or `invalid`.")
    criterion_reads: dict[str, float] = Field(description="Each level the composite's text reads, `fitness` aside.")
    samples: ArmSamples
    tokens: TokenAccount | None = Field(description="The BACKEND bucket, replays excluded; null until a report folds.")
    prefix: PrefixReading | None = Field(
        description="The prefix-cache reading of `tokens.input`; null beside `tokens`."
    )
    vs_reference: PairedReading | None = Field(description="Over the individual it was judged against; null on C0.")
    election: ArmElection
    bench: BenchReading | None = Field(description="On the held-out bench set; null unless a pass graded it.")
    verify: VerifyReading | None = Field(description="Its last `verify` pass, on search cells its rounds never bought.")
    launches_unreplayed: int | None = Field(
        description="Its launch lines no scored row answered replayed, in any launch: its walks' in its round, its "
        "verify and bench passes' in any. Null where unread (off the dashboard)."
    )
    spend: BilledSpend | None = Field(
        description="Its own calls' bill: every pass on it filed in its round, so far on the live round, a shared call "
        "never split in. Null where its round's split is unknown (`RoundRemainder.unknown`) and off the dashboard; "
        "where no call names it, the empty bill if it took its whole walk, all of it replayed, with no verify or "
        "bench reading and every launch line answered replayed (`launches_unreplayed` 0), else null."
    )
    # The one level two arms of different rounds may be differenced on; null off the best-so-far line and untriggered.
    on_origin_panel: LineRate | None = Field(
        description="Its rate on the origin panel, per the newest overlap reading."
    )

    @computed_field(description="SERVED: `vs_reference`'s lift named; null beside a null `vs_reference`.")  # type: ignore[prop-decorator]
    @property
    def vs_reference_name(self) -> str | None:
        pair = self.vs_reference
        return None if pair is None else lift_versus("parent", pair.cell_set)

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: it holds less than its panel: still measuring, or its own walks drew fewer cells than asked."
    )
    @property
    def partial_panel(self) -> bool:
        return self.state == "measuring" or self.samples.short

    @classmethod
    def of(
        cls,
        name: ArmName,
        arm: ArmState,
        *,
        fold: ArmFold | None,
        caught: int,
        election: ArmElection,
        vs_reference: PairedReading | None,
    ) -> ArmReading:
        """*fold* is its round's, or `narration.py::Narration.fold` in flight, *caught* the cells
        its lines drew as a catch-up; *vs_reference* the election's pairing of it, ``None`` until held."""
        walked = None if isinstance(arm, Proposed) else arm
        tokens = None if fold is None else fold.tokens
        fitness = None if fold is None else fold.role("fitness")
        composite = None if fold is None else fold.role("composite")
        return cls(
            arm=name,
            role=arm.role,
            sp_hash="" if walked is None else walked.sp_hash,
            changes_description=arm.changes_description,
            state=arm.state,
            end=arm_end(arm),
            walked_short=walked_short(arm),
            refused_parameter=arm.reason.parameter
            if isinstance(arm, Cut) and isinstance(arm.reason, Refused)
            else None,
            own=None
            if fold is None or (fitness is None and composite is None)
            else OwnLevel(
                fitness=fitness,
                composite=None
                if composite is None
                else Estimate.unbanded(composite.value, n=fold.total, unit=composite.unit),
                n=fold.total,
            ),
            criterion_reads={} if fold is None else fold.criterion_levels,
            samples=ArmSamples.of(arm, fold, caught),
            tokens=tokens,
            prefix=None if tokens is None else tokens.prefix(replayed=False),
            vs_reference=vs_reference,
            election=election,
            bench=None,
            verify=None,
            launches_unreplayed=None,
            spend=None,
            on_origin_panel=None,
        )

    def on_line(self, line: Mapping[str, LineRate]) -> ArmReading:
        return self.model_copy(update={"on_origin_panel": line.get(self.arm.key)})

    def launches(self, unreplayed: int) -> ArmReading:
        """With its launch lines not answered replayed, as the dashboard's fold reads them."""
        return self.model_copy(update={"launches_unreplayed": unreplayed})

    def served(self, verify: VerifyReading | None, spent: SpendRollup | None) -> ArmReading:
        """With its verify reading and its own bill off its round's calls (*spent*, priced on the
        account's book; ``None`` where the round filed none): only the serving seam holds them."""
        nothing = sent_nothing(self.samples, self.launches_unreplayed, verify=verify, bench=self.bench)
        return self.model_copy(update={"verify": verify, "spend": arm_bill(self.arm.key, spent, sent_nothing=nothing)})


def sent_nothing(
    samples: ArmSamples, unreplayed: int | None, *, verify: VerifyReading | None, bench: BenchReading | None
) -> bool:
    """Whether an arm no call line names sent nothing: it took the whole walk its round asked (a known
    length), held a cell, every one replayed, every launch line of it answered replayed (*unreplayed* 0;
    null is unread, never 0), and no verify or bench pass graded it."""
    own, expected, scored = samples.own, samples.expected, samples.scored
    whole = own is not None and expected is not None and own >= expected
    replayed = bool(scored) and samples.cached == scored and unreplayed == 0
    return whole and replayed and verify is None and bench is None


def arm_bill(arm: ArmKey, spent: SpendRollup | None, *, sent_nothing: bool) -> BilledSpend | None:
    """What *arm* billed in its round, off its round's calls (*spent*, ``None`` where it filed none):
    where none names it, the empty bill if it sent nothing (`sent_nothing`), else unknown."""
    filed = None if spent is None else spent.own_bill(arm)  # null where which arm paid is unknown
    if filed is not None or (spent is not None and spent.arm_unknown):
        return filed
    return BilledSpend.empty() if sent_nothing else None
