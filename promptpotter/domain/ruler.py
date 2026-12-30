import math
from collections import Counter
from collections.abc import Iterable, Mapping
from enum import StrEnum
from statistics import NormalDist
from typing import Literal, NamedTuple, TypeGuard

from pydantic import Field, computed_field

from promptpotter.domain.paired_reading import Estimate
from promptpotter.domain.said import Tone
from promptpotter.domain.scoring import CellSheet, GradedCell, PartFacts
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.domain.units import level_text
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.worded import Worded


def is_prior_dominated(rows: Iterable[GradedCell], part: str, facts: PartFacts) -> bool:
    """All at the bottom or all at the top of *part*'s derived range (*facts*); never where its top is not derived."""
    if facts.lo is None or facts.hi is None:
        return False
    graded = {cell.value(part) for cell in rows if cell.scored(part)}
    return bool(graded) and (max(graded) <= facts.lo or min(graded) >= facts.hi)


# A bare δ is 1PL (a ≡ 1); a ``(δ, a)`` pair is 2PL.
RulerEntry = float | tuple[float, float]
# Keyed by what the cell IS (`Sample.key`), never its position: one scale reads every shape alike.
Ruler = Mapping[str, RulerEntry]

# ``(archive address, Sample.key, graded response)``: one individual's answer to one cell.
type RulerRow = tuple[str, str, float]


class RulerScope(FrozenModel):
    """What one δ scale spans: the cells of one dataset read by one composite part, never compared across datasets.
    Keyed by that part's closure id, the one number it reads: a map's other parts move no ruler."""

    part: str
    dataset: str


class RulerFold(FrozenModel):
    """One line of the tenant's ruler: an election's rows, folded after it. The line count is the
    version, so a version is a prefix and a re-fit at it is the fit an election read."""

    scope: RulerScope
    rows: list[RulerRow]
    # The campaign whose election folded it, by its path (`campaign_store.py::CampaignStore.campaign_address`): an
    # L4 seat's id repeats under every outer cycle that asks it.
    campaign: str


class RulerOwn(FrozenModel):
    """A compare arm's or an L4 cell's reach past its pin: its own campaign's lines alone, by its path."""

    campaign: str
    since: int = Field(ge=0)


class RulerReach(FrozenModel):
    """Which lines a fit reads: every line before ``version``, except past ``own.since`` only ``own.campaign``'s."""

    version: int = Field(ge=0)
    own: RulerOwn | None

    def holds(self, line: int, fold: RulerFold) -> bool:
        return self.own is None or line < self.own.since or fold.campaign == self.own.campaign


class RulerStamp(FrozenModel):
    """The δ scale a reading was taken on: the tenant ruler at ``version`` less ``excluded``."""

    id: str
    version: int = Field(ge=0)
    own: RulerOwn | None
    scope: RulerScope
    # Archive addresses, sorted; only those the version held, so one scale is one stamp.
    excluded: tuple[str, ...]

    @property
    def cold(self) -> bool:
        return self.id.startswith(_FLAT_PREFIX)

    @property
    def reach(self) -> RulerReach:
        return RulerReach(version=self.version, own=self.own)


# ``E[σ(N(m, v))] ≈ σ(m / √(1 + π·v/8))``.
PROBIT_SCALE = math.pi / 8.0

# A cold id carries the OBJECTIVE: flat δ depends on no fit, so nothing else separates two readings; a
# fitted anchor is a hex digest, so the prefix cannot collide with one.
_FLAT_PREFIX = "flat"

# ``None`` beside these is a third state (cold ruler, θ is logit-fitness); never collapse it to "1PL".
CalibrationModel = Literal["1PL", "2PL"]

# The share of a round's cells on a shared δ; a chosen value, unvalidated against banked rounds.
PRIOR_PINNED_RATIO = 0.5
# A FRACTION of the ruler's own δ range; a chosen value, unvalidated against banked rounds.
BAND_COLLAPSE_RATIO = 0.20
# The absolute floor in LOGITS: on a collapsed ruler the ratio measures against the thing under test.
BAND_COLLAPSE_LOGITS = 1.0


class ThetaCaveat(StrEnum):
    """A state in which θ is NOT ability, read off the cells a θ is read on, or would be."""

    # A warm ruler carries none of the scored cells: no θ stands, so no prior stops one. Only `UnreadAbility` says it.
    NO_CARRIED_CELL = "no_carried_cell"
    # All-miss or all-hit: θ is wherever the prior stops it, so a lift from it reads the prior.
    PRIOR_DOMINATED = "prior_dominated"
    # No δ scale: θ is logit-fitness, read on the cells an arm shares with the adopted it is judged over.
    COLD_RULER = "cold_ruler"
    # The INSTRUMENT: the ruler itself spans almost nothing, so no draw could have been wider.
    FLAT_RULER = "flat_ruler"
    # The ACQUISITION: a thin slice of a wide ruler. Silent: the id matches and every number renders.
    COLLAPSED_BAND = "collapsed_band"
    # Most cells sit on a δ shared with other cells: the prior, whose pin MOVES with the version. Silent.
    PRIOR_PINNED = "prior_pinned"
    # θ skips cells the ruler does not carry, so it is read on fewer cells than fitness. A FOOTNOTE:
    # on one scale a Rasch θ is item-free, so two levels read on different cells still difference.
    UNMEASURED_DELTA = "unmeasured_delta"

    @property
    def withholds(self) -> bool:
        """The one fact: θ under this caveat is not ability, so no level or lift reads it."""
        return self is not ThetaCaveat.UNMEASURED_DELTA


def withheld(caveat: ThetaCaveat | None) -> TypeGuard[ThetaCaveat]:
    """Every reader's "is θ withheld", over an optional caveat (``None``: θ is ability)."""
    return caveat is not None and caveat.withholds


class ThetaCaveatInfo(NamedTuple):
    """One caveat as a `domain/said.py::Said` row, worded for any level: the operator's screen and
    the L4 optimizer's prompt read the same words."""

    label: str
    detail: str
    tone: Tone


# A footnote to a θ, never an alarm: the reading stands, read with this in mind; `no_carried_cell` says why no θ stands.
THETA_CAVEAT_INFO: Worded[ThetaCaveat, ThetaCaveatInfo] = Worded(
    {
        ThetaCaveat.NO_CARRIED_CELL: ThetaCaveatInfo(
            "No θ: none of its samples is rated yet",
            "No sample it answered has a difficulty rating yet: ratings come from other candidates' answers, and none "
            "of those covers these samples. Its fitness stands; θ appears once other candidates answer them.",
            "attention",
        ),
        ThetaCaveat.COLD_RULER: ThetaCaveatInfo(
            "θ is plain fitness so far",
            "Too few earlier answers to rate how hard each sample is, so θ is fitness on another "
            "scale. A lift over the adopted holds; θ compared across rounds or candidates does not.",
            "attention",
        ),
        ThetaCaveat.FLAT_RULER: ThetaCaveatInfo(
            "θ is plain fitness here",
            "Every sample of this dataset rates as equally hard, so θ ranks candidates exactly as "
            "fitness does. No round can change that.",
            "attention",
        ),
        ThetaCaveat.COLLAPSED_BAND: ThetaCaveatInfo(
            "θ is plain fitness this round",
            "This round's samples were all about equally hard, so θ ranks candidates exactly as "
            "fitness does. A round drawing harder and easier samples reads differently.",
            "attention",
        ),
        ThetaCaveat.PRIOR_PINNED: ThetaCaveatInfo(
            "θ shifts between rounds",
            "Most samples this round got the default difficulty, because every candidate answered them alike. That "
            "default moves as rounds come in, so compare θ within a round, not across rounds.",
            "attention",
        ),
        ThetaCaveat.UNMEASURED_DELTA: ThetaCaveatInfo(
            "θ leaves some samples out",
            "Some samples have no difficulty rating yet, so θ reads fewer samples than the fitness "
            "beside it, and two candidates may be read on different ones. A later round includes them.",
            "attention",
        ),
        ThetaCaveat.PRIOR_DOMINATED: ThetaCaveatInfo(
            "No θ for an all-wrong or all-right candidate",
            "It missed, or got right, every sample it answered, so θ has no edge to measure: its θ is where the prior "
            "stopped it, and a lift taken from it reads the prior. Other candidates are unaffected.",
            "attention",
        ),
    },
    covers=ThetaCaveat,
)


def theta_caveat(ruler: DeltaRuler | None, sheet: CellSheet) -> ThetaCaveat | None:
    """The one deriver, over the rows a θ is read on; the order is severity. ``None``: θ is ability, or no row is
    scored, so nothing is read. Read on the `composite` role's part, the column θ is fit on
    (`rasch.py::responses_of`)."""
    part = sheet.part("composite")
    cells = [cell.key for cell in sheet if cell.scored(part)]
    if not cells:
        return None
    if ruler is not None and not any(key in ruler.delta for key in cells):
        return ThetaCaveat.NO_CARRIED_CELL
    if is_prior_dominated(sheet, part, sheet.evaluator.role("composite")):
        return ThetaCaveat.PRIOR_DOMINATED
    if ruler is None:
        return ThetaCaveat.COLD_RULER
    if (band := ruler.band_span(cells)) is not None:
        round_span, ruler_span = band
        if ruler_span <= BAND_COLLAPSE_LOGITS:
            return ThetaCaveat.FLAT_RULER
        if round_span <= max(BAND_COLLAPSE_LOGITS, BAND_COLLAPSE_RATIO * ruler_span):
            return ThetaCaveat.COLLAPSED_BAND
        if (pinned := ruler.pinned_share(cells)) is not None and pinned >= PRIOR_PINNED_RATIO:
            return ThetaCaveat.PRIOR_PINNED
    return ThetaCaveat.UNMEASURED_DELTA if ruler.unlinked(cells) else None


def flat_ruler_id(scope: RulerScope) -> str:
    return f"{_FLAT_PREFIX}:{scope.part}"


def ruler_entry(value: RulerEntry) -> tuple[float, float]:
    if isinstance(value, tuple):
        return float(value[0]), float(value[1])
    return float(value), 1.0


def anchor_id_of(
    delta: Mapping[str, float], mu_delta: float, sigma_delta: float, calibration_model: CalibrationModel
) -> str:
    """A hash of the δ themselves: two versions that fit one scale are one id, and comparable."""
    return stable_hash([[[key, delta[key]] for key in sorted(delta)], mu_delta, sigma_delta, calibration_model])


class DeltaRuler(FrozenModel):
    delta: dict[str, float]
    delta_se: dict[str, float]
    # 2PL only; empty under 1PL, where a ≡ 1.
    discrimination: dict[str, float] = Field(default_factory=dict)
    mu_delta: float
    sigma_delta: float
    sigma_theta: float
    calibration_model: CalibrationModel
    anchor_id: str

    def entries(self) -> dict[str, RulerEntry]:
        """Each θ is read under δ ~ N(δ̂, se²): the probit rule folds the δ's SE into its slope."""
        return {
            key: (d, a / math.sqrt(1.0 + PROBIT_SCALE * (a * self.delta_se[key]) ** 2))
            for key, d in self.delta.items()
            for a in (self.discrimination.get(key, 1.0),)
        }

    @property
    def delta_span(self) -> float:
        """In logits; near zero, θ is logit-fitness plus a constant, whatever the cell count."""
        return max(self.delta.values()) - min(self.delta.values()) if self.delta else 0.0

    def band_span(self, cells: Iterable[str]) -> tuple[float, float] | None:
        """``(round_span, ruler_span)``. Inside a thin band 1PL reduces to ``θ = logit(fitness) + c``."""
        on = [self.delta[key] for key in cells if key in self.delta]
        if len(on) < 2 or len(self.delta) < 2:
            return None
        return (max(on) - min(on), self.delta_span)

    def pinned_share(self, cells: Iterable[str]) -> float | None:
        """A continuous fit produces no ties, so a shared δ is the PRIOR standing in for a measurement."""
        shared = {d for d, n in Counter(self.delta.values()).items() if n > 1}
        on = [self.delta[key] for key in cells if key in self.delta]
        if not on:
            return None
        return sum(1 for d in on if d in shared) / len(on)

    def unlinked(self, cells: Iterable[str]) -> int:
        return sum(1 for key in set(cells) if key not in self.delta)


class DeltaState(StrEnum):
    LINKED = "linked"
    UNLINKED = "unlinked"
    NOT_FITTED = "not_fitted"
    COMPOSITES_DIFFER = "composites_differ"
    THRESHOLDS_DIFFER = "thresholds_differ"


DELTA_STATE_LABEL: Worded[DeltaState, str | None] = Worded(
    {
        DeltaState.LINKED: None,
        DeltaState.UNLINKED: "not on the ruler yet",
        DeltaState.NOT_FITTED: "ruler not fitted yet",
        DeltaState.COMPOSITES_DIFFER: "no ruler: its runs score different objectives",
        DeltaState.THRESHOLDS_DIFFER: "no ruler: its runs set different elimination thresholds",
    },
    covers=DeltaState,
)

# Why a scope has no ruler: none fitted yet, or its runs share no one scale to fit.
RulerLack = Literal["not_fitted", "composites_differ", "thresholds_differ"]


class RulerStanding(FrozenModel):
    """Whether a scope has a δ ruler, and on what model, or why none."""

    state: Literal["fitted"] | RulerLack
    calibration_model: CalibrationModel | None = Field(description="Null while not fitted.")

    @classmethod
    def of(cls, ruler: DeltaRuler | RulerLack) -> RulerStanding:
        if isinstance(ruler, DeltaRuler):
            return cls(state="fitted", calibration_model=ruler.calibration_model)
        return cls(state=ruler, calibration_model=None)

    @property
    def label(self) -> str | None:
        """What to print in place of every δ of the scope; ``None`` once the ruler is fitted."""
        return DELTA_STATE_LABEL[self.delta_state(True)]

    def delta_state(self, carried: bool) -> DeltaState:
        if self.state != "fitted":
            return DeltaState(self.state)
        return DeltaState.LINKED if carried else DeltaState.UNLINKED


_POWER_Z = NormalDist().inv_cdf(0.8)


def theta_lift(theta: float, se: float, bar_theta: float, bar_se: float) -> Estimate:
    """θ over a bar's θ, and the noise of the DIFFERENCE, never either side's own SE."""
    return Estimate.normal(theta - bar_theta, math.hypot(se, bar_se), unit="theta", form="lift", n=None)


def detectable(se: float, admission: float) -> float:
    """The true θ lift `clears` meets at 80% power on *se*."""
    return (NormalDist().inv_cdf(admission) + _POWER_Z) * se


class AbilityReading(FrozenModel):
    """A Rasch θ and the δ scale it was read on, held as one value because apart they mean nothing."""

    theta: float
    se: float
    ruler: RulerStamp
    # The cells θ was READ on: a reading on none is no reading.
    cells: int = Field(ge=1)
    # Many cells inside a narrow span is a WARM ruler reading flat.
    ruler_span: float | None
    # A thin round on a wide ruler and a wide round on a thin one read identical θ. ``None`` below two cells.
    round_span: float | None
    # ``None`` = the ruler is cold (flat δ) and θ is plain logit-fitness — neither model.
    calibration_model: CalibrationModel | None
    # Stamped from `theta_caveat` at the one minting site, never re-derived, never `no_carried_cell` (`UnreadAbility`'s);
    # ``None`` = θ is ability.
    caveat: ThetaCaveat | None
    # The two counts `caveat` was decided on, beside it.
    unlinked: int
    pinned_share: float | None

    @computed_field(description="SERVED: `pinned_share` as a rate; null beside it.")  # type: ignore[prop-decorator]
    @property
    def pinned_share_text(self) -> str | None:
        return None if self.pinned_share is None else level_text(self.pinned_share, "rate")

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: θ as a level with its 95% band and se; null where the caveat withholds θ."
    )
    @property
    def level(self) -> Estimate | None:
        """θ ± se as an estimate, so its words are `Estimate`'s; ``None`` where its caveat withholds θ as ability."""
        if withheld(self.caveat):
            return None
        return Estimate.normal(self.theta, self.se, unit="theta", form="level", n=self.cells)

    def comparable_to(self, other: AbilityReading) -> bool:
        """Never on a cold ruler: its id names no cell set, so easy and hard cells read alike."""
        return not self.ruler.cold and self.ruler.id == other.ruler.id

    def lift_over(self, other: AbilityReading) -> Estimate | None:
        """``None`` where the two sit on different scales."""
        if not self.comparable_to(other):
            return None
        return theta_lift(self.theta, self.se, other.theta, other.se)

    def scale(self, *, named: bool = True) -> str:
        if self.ruler.cold:
            return f"{self.cells} cells, cold ruler"
        name = f"ruler {self.ruler.id} v{self.ruler.version}, " if named else ""
        return f"{name}{self.cells} cells, {self.calibration_model}"


class UnreadAbility(FrozenModel):
    """A θ not read, for its ONE reason: a warm ruler carries none of the sheet's scored cells."""

    caveat: Literal[ThetaCaveat.NO_CARRIED_CELL] = ThetaCaveat.NO_CARRIED_CELL
    # The scored cells the sheet held, none of them on the scale.
    cells: int = Field(ge=1)


class LevelSeries(FrozenModel):
    """Every round's ended-on individual read on ONE δ scale, so any two of its levels difference."""

    stamp: RulerStamp = Field(
        description="The scale every level is read on: the tenant ruler at the run's clock, less "
        "the run's parent line (the origin and every pick)."
    )
    levels: Mapping[int, AbilityReading | UnreadAbility | None] = Field(
        description="By round, round 0 the origin: the individual the round ended on "
        "(`Election.ended_on`), the next round's parent, read on all of its rows in the "
        "cycle, under its own round's caveat: one that withholds (`ThetaCaveat.withholds`) keeps "
        "that level alone from differencing. An `UnreadAbility` where a warm scale carries none of its scored cells; null "
        "where it holds no scored cell."
    )

    @property
    def rounds(self) -> list[int]:
        return sorted(self.levels)

    def level(self, rnd: int) -> AbilityReading | None:
        """The level two rounds may difference."""
        read = self.levels[rnd]
        return read if isinstance(read, AbilityReading) and not withheld(read.caveat) else None

    def hold(self, rnd: int, adopted: int) -> Estimate | None:
        """Round *rnd*'s arm over the adopted pick it was read against (`Election.adopted`, round *adopted*'s),
        each on every row it met in the cycle: the lift that held beside the one it was crowned on."""
        now, then = self.level(rnd), self.level(adopted)
        return None if now is None or then is None else now.lift_over(then)

    def withholding(self, rnd: int, adopted: int) -> ThetaCaveat | None:
        """The caveat that withholds round *rnd*'s `hold`: its own level's, else the adopted's; ``None``
        where neither withholds."""
        reads = (self.levels.get(rnd), self.levels.get(adopted))
        return next((read.caveat for read in reads if read is not None and withheld(read.caveat)), None)
