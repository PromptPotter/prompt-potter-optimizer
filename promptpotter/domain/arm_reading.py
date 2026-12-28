import math
from typing import Literal, get_args

from pydantic import Field, computed_field

from promptpotter.domain.arms import (
    ARM_END_INFO,
    ArmEnd,
    ArmRole,
    ArmState,
    ArmStateKind,
    Cut,
    Measured,
    Proposed,
    Refused,
    arm_end,
)
from promptpotter.domain.bench import OwnLevel
from promptpotter.domain.fitness_fold import ArmFold, Level
from promptpotter.domain.paired_reading import ArmKey, ArmName, Estimate, PairedReading, level_text, lift_versus
from promptpotter.domain.said import Said
from promptpotter.domain.spend import PrefixReading, TokenAccount
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded


def order_floor(score: float | None) -> float:
    return score if score is not None else -math.inf


class ScoreboardRow(FrozenModel):
    """One rank-ordered row of a round's scoreboard: an arm's reading at its rank."""

    rank: int
    reading: ArmReading


def fold_fitness_text(fold: ArmFold | None) -> str:
    fitness = None if fold is None else fold.role("fitness")
    return "—" if fitness is None else level_text(fitness.value, fitness.unit)


def level_said(name: str, held: Level) -> str:
    """One level under its own name, in its unit and on its own n; a map-valued part's per key."""
    keyed = {name: held} if isinstance(held, Estimate) else {f"{name}[{key}]": at for key, at in held.items()}
    return "  ".join(f"{said} {at.point} (n={at.n})" for said, at in keyed.items())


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
            detail=f"Its own walk took {own}{asked}{more}.",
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


def walk_end(arm: ArmState, samples: ArmSamples) -> ArmEnd | None:
    """How its walk ended short. One measured short that no rule settled was halted: its run stopped buying."""
    return arm_end(arm) or ("halted" if isinstance(arm, Measured) and samples.short else None)


def _why(decided: str | None, arm: ArmState, end: ArmEnd | None, samples: ArmSamples) -> str | None:
    """What its round *decided*, then how its walk ended short; a cut arm's own stop decided it."""
    if end is None or end == "invalid":
        return decided if end is None else ARM_END_INFO[end].sentence
    if decided is None or isinstance(arm, Cut):
        decided = "Stopped" + ("." if samples.own is None else f" after {samples.own} of {samples.expected} cells.")
    return f"{decided} {ARM_END_INFO[end].sentence}"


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
    """One arm of one round, read, off that round alone: an arm in flight sets fewer."""

    arm: ArmName = Field(description="THE key, and where the arm was walked.")
    role: ArmRole = Field(description="The origin, a proposal, or a reference (adopted, proposer) read on its cells.")
    sp_hash: str = Field(description="What it sends; not a key, a re-proposal shares it. Empty before measured.")
    changes_description: str
    state: ArmStateKind = Field(description="Where the arm's walk stands: proposed, being measured, or ended.")
    end: ArmEnd | None = Field(description="How its walk ended short of its panel; null while running or run whole.")
    walked_short: bool = Field(description="`end` names a stop of its walk; false on `invalid`, which never started.")
    refused_parameter: str | None = Field(
        description="What it sent that its endpoint or L4 seat refused, where `end` is `refused`."
    )
    own: OwnLevel | None = Field(description="Its own level on its round's cells; null before a grade, or `invalid`.")
    criterion_reads: str = Field(description="Each level the composite's text reads, `fitness` aside; empty if none.")
    samples: ArmSamples
    tokens: TokenAccount | None = Field(description="The BACKEND bucket, replays excluded; null until a report folds.")
    prefix: PrefixReading | None = Field(
        description="The prefix-cache reading of `tokens.input`; null beside `tokens`."
    )
    vs_reference: PairedReading | None = Field(description="Over the individual it was judged against; null on C0.")
    election: ArmElection
    why: str | None = Field(description="SERVED: why it won its round or did not; null while nothing settled it.")

    @computed_field(description="SERVED: `vs_reference`'s lift named; null beside a null `vs_reference`.")  # type: ignore[prop-decorator]
    @property
    def vs_reference_name(self) -> str | None:
        pair = self.vs_reference
        return None if pair is None else lift_versus("adopted", pair.cell_set)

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
        decided: str | None,
    ) -> ArmReading:
        """*fold* is its round's, or `narration.py::StandingArm.fold` in flight, *caught* the cells
        its lines drew as a catch-up; *vs_reference* the election's pairing of it and *decided* its words on it
        (`Election.why`), ``None`` until held."""
        walked = None if isinstance(arm, Proposed) else arm
        samples = ArmSamples.of(arm, fold, caught)
        end = walk_end(arm, samples)
        tokens = None if fold is None else fold.tokens
        fitness = None if fold is None else fold.role("fitness")
        composite = None if fold is None else fold.role("composite")
        return cls(
            arm=name,
            role=arm.role,
            sp_hash="" if walked is None else walked.sp_hash,
            changes_description=arm.changes_description,
            state=arm.state,
            end=end,
            walked_short=end not in (None, "invalid"),
            refused_parameter=arm.reason.parameter
            if isinstance(arm, Cut) and isinstance(arm.reason, Refused)
            else None,
            own=None
            if fold is None or (fitness is None and composite is None)
            else OwnLevel(fitness=fitness, composite=composite, n=fold.total),
            criterion_reads=""
            if fold is None
            else "  ".join(level_said(name, held) for name in fold.criterion_reads if (held := fold.level(name))),
            samples=samples,
            tokens=tokens,
            prefix=None if tokens is None else tokens.prefix(replayed=False),
            vs_reference=vs_reference,
            election=election,
            why=_why(decided, arm, end, samples),
        )


def sent_nothing(samples: ArmSamples, unreplayed: int, *, graded: bool) -> bool:
    """Whether an arm no call line names sent nothing: it took the whole walk its round asked (a known
    length), held a cell, every one replayed, every launch line of it answered replayed (*unreplayed* 0),
    and no verify or bench pass *graded* it."""
    own, expected, scored = samples.own, samples.expected, samples.scored
    whole = own is not None and expected is not None and own >= expected
    replayed = bool(scored) and samples.cached == scored and unreplayed == 0
    return whole and replayed and not graded
