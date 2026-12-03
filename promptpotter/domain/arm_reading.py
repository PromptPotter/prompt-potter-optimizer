from __future__ import annotations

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
from promptpotter.domain.cell_fold import CellFold, ScoreSummary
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
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.verification import VerifyReading
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded


def order_floor(score: float | None) -> float:
    return score if score is not None else -math.inf


ScoreboardRankKey = tuple[bool, bool, float, float]


def scoreboard_rank_key(
    composite_fitness: float | None,
    fitness: float | None,
    *,
    is_leading: bool = False,
    is_partial: bool = False,
) -> ScoreboardRankKey:
    """A mask lens (``mask/divergence.py``) passes no `is_leading`: pinned to rank 1 it cannot disagree."""
    return (
        is_leading,
        # The round order is stratified, so a walk cut short kept a biased slice, not a smaller sample.
        not is_partial,
        order_floor(composite_fitness),
        order_floor(fitness),
    )


class ScoreboardRow(FrozenModel):
    """One rank-ordered row of a round's scoreboard: an arm's reading at its rank."""

    rank: int
    reading: ArmReading


type DisplayMetric = Literal["fitness", "composite"]


def fold_fitness_text(fold: CellFold | None) -> str:
    return "—" if fold is None else level_text(fold.fitness, fold.fitness_unit)


def fitness_terms_text(terms: Mapping[str, float]) -> str:
    """Each scoring-formula term's round mean, as the composite block prints one."""
    return "  ".join(f"{name}={value:.3f}" for name, value in terms.items())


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
            "Mean per-cell fitness under the scoring formula, over the candidate's measured subset "
            "(subset-relative).",
            "score",
        ),
        "composite": DisplayMetricInfo(
            "composite",
            "∑",
            "Composite fitness under the active scoring formula (equals fitness when no formula is "
            "set).",
            "score",
        ),
    }
)
if set(DISPLAY_METRIC_INFO) != set(get_args(DisplayMetric.__value__)):
    raise RuntimeError(
        "DISPLAY_METRIC_INFO is out of step with DisplayMetric (domain/arm_reading.py)"
    )


Crown = Literal["elected", "uncontested"]


class ArmSamples(FrozenModel):
    """The cells one arm holds, beside the walk its round asked of it: its own walk's, and those
    its race caught it up on, as its lines drew them. The one owner of its count sentence."""

    scored: int | None = Field(
        description="Cells the arm holds, those its race caught it up on past its own walk "
        "included. Null on an arm with no score report — never measured, which is not a walk of "
        "zero cells."
    )
    expected: int | None = Field(
        description="The walk's length; null until its first cell announces it."
    )
    cached: int | None = Field(
        description="Of `scored`, how many were replayed from the archive rather than measured. "
        "Null on an arm never measured."
    )
    cached_share: float | None = Field(
        description="`cached` over `scored`. Null where either is, and on a walk holding no cell."
    )
    own: int | None = Field(
        description="Of `scored`, the cells its own walks drew. Null on an arm never measured."
    )
    caught: int | None = Field(
        description="Of `scored`, the cells its race caught it up on past its own walk, as their "
        "lines drew them. Null on an arm never measured: unknown, never 0."
    )
    count: Said | None = Field(
        description="Its count sentence: `value` the caption, `detail` the sentence. Null where "
        "its own walk took all it was asked and nothing was caught up, and on an arm never "
        "measured. Never whether a stop ended the walk (`walked_short`)."
    )

    @property
    def short(self) -> bool:
        """Its own walks drew fewer cells than its walk asked: a stop ended it, or none has yet."""
        return self.own is not None and self.expected is not None and self.own < self.expected

    @classmethod
    def of(cls, arm: ArmState, fold: ScoreSummary | None, caught: int) -> ArmSamples:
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
            count=None if own is None else _count(own, caught, expected),
        )


def _count(own: int, caught: int, expected: int | None) -> Said | None:
    short = expected is not None and own < expected
    if not short and not caught:
        return None
    took = f"{own}/{expected}" if short else f"{own}"
    asked = f" of the {expected} samples asked" if short else ""
    more = f"; its race caught it up on {caught} more" if caught else ""
    return Said(
        key="arm_count",
        tone="quiet",
        label="Partial panel" if short else "Caught up",
        value=f"{took} +{caught} caught" if caught else took,
        detail=f"Its own walk took {own}{asked}{more}"
        + (" — a partial panel, not a verdict." if short else "."),
    )


class ArmElection(FrozenModel):
    """What one arm's round decided about it. Built by :meth:`of` alone."""

    held: bool = Field(
        description="The arm's round has held its election. `selected: false` reads the same on a "
        "round still scoring and on one that crowned nobody; only this tells them apart."
    )
    selected: bool
    leading: bool = Field(
        description="The ONE arm its round is read off, as the selector named it "
        "(`Election.leading`); false until the election."
    )
    crown: Crown | None = Field(
        description="How a selected arm advanced, read off the election's electable count; null "
        "on every arm the election did not select."
    )

    @classmethod
    def of(
        cls,
        key: ArmKey,
        *,
        held: bool,
        selected: ArmKey | None,
        leading: ArmKey | None,
        electable: int | None,
    ) -> ArmElection:
        won = key == selected
        crown: Crown | None = None
        if won and electable is not None:
            crown = "elected" if electable > 1 else "uncontested"
        return cls(held=held, selected=won, leading=key == leading, crown=crown)


ArmVerdict = Literal[
    "retired",
    "invalid",
    "origin",
    "elected",
    "uncontested",
    "selected",
    "not_elected",
    "unmeasured",
    "awaiting",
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


def _own_level(fold: ScoreSummary) -> OwnLevel | None:
    fitness, composite = fold.fitness, fold.composite_fitness
    if fitness is None and composite is None:
        return None
    return OwnLevel(
        fitness=fold.fitness_band,
        composite=None
        if composite is None
        else Estimate(
            value=composite,
            ci_lo=None,
            ci_hi=None,
            n=fold.total,
            se=None,
            unit="score",
            form="level",
        ),
        n=fold.total,
    )


class ArmReading(FrozenModel):
    """One arm of one round, read: the one carrier every surface that lists or ranks arms embeds.

    Each part lands when its fact exists, so an arm in flight is this type with fewer parts set.
    """

    arm: ArmName = Field(description="THE key, and where the arm was walked.")
    role: ArmRole = Field(
        description="What the arm IS in this round: its origin, one of its proposals, or a "
        "`parent` re-read on its cells as a reference — never one of the round's proposals, "
        "whatever round `arm` names."
    )
    sp_hash: str = Field(
        description="This arm's id, what it sends (the archive's `prompt_fields_id`; its address "
        "is `config_key`). Not a key: a re-proposed configuration shares it across rounds. Empty "
        "before it is measured."
    )
    changes_description: str
    state: ArmStateKind = Field(
        description="Where the arm's walk stands: proposed, being measured, or ended — cut "
        "short against it, or measured."
    )
    end: ArmEnd | None = Field(
        description="How its walk ended short of its panel: cut against it (`invalid` refused it "
        "before a cell), or `locked_in` — settled FOR it by the eliminator. Null on a walk still "
        "running and one that ran its panel."
    )
    walked_short: bool = Field(
        description="`end` names a stop of its walk, for it or against it: false on an `invalid` "
        "arm, which never started one."
    )
    refused_parameter: str | None = Field(
        description="The request parameter the endpoint refused, where `end` is `refused`; null "
        "on every other arm."
    )
    own: OwnLevel | None = Field(
        description="The arm's own level on its round's cells: fitness with the band the "
        "gateway folds per cell, the composite beside it, over `n` rows carrying a verdict. Null "
        "before the first row is graded, and on an `invalid` arm, which holds no cell."
    )
    fitness_terms: dict[str, float] = Field(
        description="The round mean of each term the scoring formula reads, `fitness` aside, over "
        "the cells that answered it: an L4 outer arm's `held_out_lift` and `floored` share."
    )
    samples: ArmSamples
    tokens: TokenAccount | None = Field(
        description="What measuring it consumed, the BACKEND bucket alone, replayed rows "
        "excluded; null until its score report folds an account."
    )
    prefix: PrefixReading | None = Field(
        description="The provider's prefix-cache reading of `tokens.input`; null beside a null "
        "`tokens`."
    )
    vs_reference: PairedReading | None = Field(
        description="This arm (`b`) over the individual it was judged against (`a`), on the "
        "cells both scored. Null on the origin and until the election stamps it."
    )
    election: ArmElection
    bench: BenchReading | None = Field(
        description="This arm's individual on the held-out bench set; null unless a pass graded it."
    )
    verify: VerifyReading | None = Field(
        description="Its last `verify` pass, on search cells its rounds never bought."
    )
    on_origin_panel: LineRate | None = Field(
        description="Its individual's rate on the origin panel, as the newest overlap reading "
        "holds it: the one level two arms of different rounds may be differenced on. Null for an "
        "arm neither on the best-so-far line nor triggered, and where it does not hold the whole "
        "panel."
    )

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: `vs_reference`'s lift named: over the parent, on the cells its own "
        "reading was read on. Null beside a null `vs_reference`."
    )
    @property
    def vs_reference_name(self) -> str | None:
        pair = self.vs_reference
        return None if pair is None else lift_versus("parent", pair.cell_set)

    @classmethod
    def of(
        cls,
        name: ArmName,
        arm: ArmState,
        *,
        fold: ScoreSummary | None,
        caught: int,
        election: ArmElection,
        vs_reference: PairedReading | None,
    ) -> ArmReading:
        """*fold* is its round's, or `narration.py::Narration.fold` in flight, *caught* the cells
        its lines drew as a catch-up; *vs_reference* the election's pairing of it, ``None`` until held."""
        walked = None if isinstance(arm, Proposed) else arm
        tokens = None if fold is None else fold.tokens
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
            own=None if fold is None else _own_level(fold),
            fitness_terms={} if fold is None else fold.term_means,
            samples=ArmSamples.of(arm, fold, caught),
            tokens=tokens,
            prefix=None if tokens is None else tokens.prefix(replayed=False),
            vs_reference=vs_reference,
            election=election,
            bench=None,
            verify=None,
            on_origin_panel=None,
        )

    def on_line(self, line: Mapping[str, LineRate]) -> ArmReading:
        return self.model_copy(update={"on_origin_panel": line.get(self.arm.key)})
