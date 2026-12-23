from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Literal, NamedTuple

from pydantic import Field, computed_field

from promptpotter.domain.arms import ArmPosition, Concluded, arm_name
from promptpotter.domain.bench import COST_ABSENCE_WORDS, LiftCost
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import (
    READING_STATE_INFO,
    UNIT_FORMATS,
    ArmKey,
    ArmName,
    Measurand,
    PairedReading,
    ReadingState,
    RoundArm,
    level_text,
    lift_text,
    lift_versus,
)
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Reelection, RoundAdvance, RoundEnding, StallEffect
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.clock import duration_words
from promptpotter.shared.worded import Worded


def closed_after_origin(rounds: Sequence[int]) -> int:
    return sum(1 for number in rounds if number > 0)


def rounds_without_advance(rounds: Sequence[Round]) -> int:
    depth = 0
    for rr in reversed(rounds):
        match rr.election.stall:
            case StallEffect.STARTS | StallEffect.RESETS:
                break
            case StallEffect.COUNTS:
                depth += 1
            case StallEffect.SKIPS:
                pass
    return depth


def stalls_left(rounds: Sequence[Round], lives: tuple[int, int]) -> int:
    """A round no arm reached the election of banks nothing: evidence about the proposer, not the search."""
    start, cap = lives
    bank = max(0, min(cap, start))
    for rr in rounds:
        if not rr.election.electable:
            continue
        match rr.election.stall:
            case StallEffect.RESETS:
                bank = min(cap, bank + 1)
            case StallEffect.COUNTS:
                bank = max(0, bank - 1)
            case StallEffect.STARTS | StallEffect.SKIPS:
                pass
    return bank


# A life bank's words: one pip per banked life, one per spent one, a skull on an empty bank.
type LivesWord = Literal["banked", "spent_pip", "empty", "empty_sentence", "life", "lives"]
LIVES_WORDS: Worded[LivesWord, str] = Worded(
    {
        "banked": "♥",
        "spent_pip": "♡",
        "empty": "💀",
        "empty_sentence": "No lives left — the run stops after this round",
        "life": "life",
        "lives": "lives",
    }
)


class LivesReading(FrozenModel):
    """A run's life bank: what is left of it, and its cap."""

    left: int
    cap: int | None = Field(description="Null where the bank has no cap.")

    @property
    def spent(self) -> bool:
        """The bank is empty: the run stops after this round."""
        return self.left <= 0

    @property
    def bar(self) -> str:
        if self.spent:
            return LIVES_WORDS["empty"]
        spent = 0 if self.cap is None or self.cap < self.left else self.cap - self.left
        return LIVES_WORDS["banked"] * self.left + LIVES_WORDS["spent_pip"] * spent

    @property
    def label(self) -> str:
        if self.spent:
            return LIVES_WORDS["empty_sentence"]
        noun = LIVES_WORDS["life" if self.left == 1 else "lives"]
        if self.cap is None or self.cap < self.left:
            return f"{self.left} {noun} left"
        return f"{self.left} of {self.cap} {noun} left"


class LineStep(NamedTuple):
    """``opt_sp`` re-measures the member: another arm's prompt would read under this one's label."""

    arm: ArmName
    opt_sp: OptSearchPoint


def best_line(rounds: Sequence[Round]) -> list[LineStep]:
    """The declared picks, never a high-water of each round's composite: those sat different rows."""
    individuals = {head.individual.id: head.individual for rr in rounds for head in (rr.head,)}
    return [LineStep(arm=arm, opt_sp=individuals[arm.key]) for arm in pick_line(rounds)]


def pick_line(rounds: Sequence[Round]) -> list[ArmName]:
    picks: dict[ArmKey, ArmName] = {}
    for rr in rounds:
        if (key := rr.election.selected) is not None:
            picks.setdefault(key, arm_name(key, rr.arms[key], rr.round))
    return list(picks.values())


class RoundClocks(NamedTuple):
    """``rounds_to_improved`` adopts on a bare point estimate; quote ``rounds_to_separable``."""

    rounds_to_separable: int | None
    rounds_to_improved: int | None


def round_clocks(rounds: Sequence[Round]) -> RoundClocks:
    def first(holds: Callable[[Round], bool]) -> int | None:
        return next((r.round for r in rounds if holds(r)), None)

    return RoundClocks(
        rounds_to_separable=first(lambda r: r.election.advance is RoundAdvance.ADVANCED),
        rounds_to_improved=first(lambda r: r.improved),
    )


def line_reference(rounds: Sequence[Round], *, origin: ArmKey) -> RoundArm:
    """The candidate a line of *rounds* stands on going into the next round: its *origin* until a round ends on an arm
    of its own (`Election.ended_on`), crowned or its uncrowned leader, never the parent it re-read."""
    return next(
        (
            RoundArm(round=rr.round, arm=rr.election.ended_on)
            for rr in reversed(rounds)
            if rr.election.ending.moves_line
        ),
        RoundArm(round=0, arm=origin),
    )


def declared_selection[R: Round](rounds: Sequence[R]) -> R:
    return next(rr for rr in reversed(rounds) if rr.election.selected is not None)


class LiftLevels(NamedTuple):
    """Every individual a line's elections read, at its fitness lift over the origin: ``fitness_lift`` by
    individual id (its latest reading), ``picks`` each electing round's ended-on arm's as that round left it.
    An individual absent, or a ``None`` pick, sits on a rung that was never read: stated, never zero."""

    fitness_lift: dict[str, float]
    picks: dict[int, float | None]


def lift_levels(rounds: Iterable[Round], *, on: Mapping[str, float] | None = None) -> LiftLevels:
    """The paired-lift ladder: each of a round's `Election.rungs` sits at its adopted's level plus its lift, on *on*
    (a fork's parent's ladder), where an adopted origin absent is the line's 0. Lifts on fresh draws from one row
    population telescope, so a level estimates a lift over the origin; only single readings' order is noisy."""
    fitness_lift = {} if on is None else dict(on)
    picks: dict[int, float | None] = {}
    for rr in rounds:
        election = rr.election
        if election.ending is RoundEnding.ADOPTED:
            fitness_lift.setdefault(election.ended_on, 0.0)
        for key, pair in election.rungs.items():
            if (bar := fitness_lift.get(pair.a.address.individual_id)) is not None:
                # Equal levels tie whatever order their floats summed in; a reader's stable order breaks the tie.
                fitness_lift[key] = round(bar + pair.headline.estimate.value, 12)
        picks[rr.round] = fitness_lift.get(election.ended_on)
    return LiftLevels(fitness_lift, picks)


class LineOutlay(FrozenModel):
    """What the line had paid when a round closed, stamped by its close: the denominators of its climb."""

    search_usd: float | None
    worked_s: float | None


type ClimbKey = Literal["lift_per_usd", "lift_per_candidate", "time_per_lift"]


class ClimbRate(NamedTuple):
    """``value`` is ``None`` where its denominator is absent or zero; ``sub`` says which."""

    key: ClimbKey
    label: str
    per: str
    value: str | None
    sub: str


class Climb(NamedTuple):
    """The selection's lift over C0, priced by what the line paid. Its lift over the pick it displaced is its
    crowning round's `Election.crown`."""

    candidate: str
    lift: str
    over_origin: str
    measurand: str
    rates: list[ClimbRate]

    @property
    def line(self) -> str:
        """The lead line: who, the lift as named, every rate (an absent one as `—` with its reason)."""
        return f"{self.candidate}: {self.lift} {self.over_origin} · " + " · ".join(
            f"— {rate.per} ({rate.sub})" if rate.value is None else f"{rate.value} {rate.per}" for rate in self.rates
        )


class StandingLift(FrozenModel):
    level: float = Field(description="The declared pick's level on the paired-lift ladder, origin 0.")
    measurand: Measurand = Field(description="The measurand the rung it sits on read.")


def _climb(standing: RunStanding) -> Climb | None:
    tested = standing.candidates_tested
    if standing.lift is None:
        return None
    lift, measurand = standing.lift.level, standing.lift.measurand
    unit = measurand.unit
    fmt = UNIT_FORMATS[unit]
    gained = fmt.scale * lift
    usd, worked = standing.search_usd, standing.worked_s
    cost = LiftCost.of(lift, usd)
    if cost.absent is not None:
        searched = COST_ABSENCE_WORDS[cost.absent]
    else:
        assert usd is not None, "a lift priced per dollar names what the search incurred"
        searched = f"{usd_text(usd)} of search"
    return Climb(
        candidate=standing.selection_name,
        lift=lift_text(lift, unit),
        over_origin=lift_versus("origin", None),
        measurand=measurand.key,
        rates=[
            ClimbRate(
                "lift_per_usd",
                "Lift per search $",
                "per $",
                None if cost.lift_per_usd is None else lift_text(cost.lift_per_usd, unit),
                searched,
            ),
            ClimbRate(
                "lift_per_candidate",
                "Lift per candidate",
                "per candidate",
                lift_text(lift / tested, unit) if tested else None,
                f"{tested} tested",
            ),
            ClimbRate(
                "time_per_lift",
                f"Time per {fmt.lift_name}",
                f"per {fmt.lift_name}",
                duration_words(worked / gained) if worked and gained > 0 else None,
                "no lift to time"
                if gained <= 0
                else "no launch's clock parsed"
                if worked is None
                else f"{duration_words(worked)} worked",
            ),
        ],
    )


class RunStanding(FrozenModel):
    """Where the run stands after a round: its selection and how it reads against C0, off the line's closes alone."""

    rounds_without_advance: int
    selection: ArmName | None = Field(description="The declared pick, as first measured; null before round 0 closes.")
    reelection: Reelection | None = Field(
        description="How a layer re-elected `selection`; null where its selector did."
    )
    changes: str = Field(description="What `selection` changed, in its proposer's words; empty on the origin.")
    vs_origin: PairedReading = Field(description="`selection` (`b`) over C0 (`a`): the newest origin-panel reading.")
    lift: StandingLift | None = Field(
        description="`selection`'s level on the line's paired-lift ladder, in the measurand its rung read; null where "
        "no rung of these closes read it (the origin, or a fork's pick whose rung sits in its parent's cut)."
    )
    rounds_closed: int = Field(description="Rounds closed AFTER the origin — the unit a rounds cap counts.")
    improved: int = Field(description="Of those, how many PROMOTED an arm: a bare point estimate, never a result.")
    advanced: int = Field(description="Of those, how many crowns cleared the adopted on their draw; never summed.")
    candidates_tested: int = Field(description="Proposals those rounds scored, a re-read leader once per read.")
    search_usd: float | None = Field(description="USD the SEARCH had incurred at this close; null on unpriced tokens.")
    worked_s: float | None = Field(description="Worked seconds of the line's launches; null where none parsed.")

    @computed_field(description="SERVED: `search_usd` in dollars; null beside it.")  # type: ignore[prop-decorator]
    @property
    def search_usd_text(self) -> str | None:
        return None if self.search_usd is None else usd_text(self.search_usd)

    @property
    def selection_name(self) -> str:
        """Who the selection is, without its rates: a figure beside the lift that carries them."""
        pick = self.selection
        return "nothing selected" if pick is None else f"{pick.label} (round {pick.round})"

    @property
    def score_line(self) -> str:
        """Both rates on the origin panel, or why there is no pair: the line beneath the climb."""
        pair = self.vs_origin
        if pair.state is not ReadingState.READ:
            return READING_STATE_INFO[pair.state].sentence
        unit = pair.headline.measurand.unit
        return (
            f"origin {level_text(pair.headline.rate_a, unit)} → {level_text(pair.headline.rate_b, unit)} on "
            f"{pair.coverage.scored} origin-panel cells"
        )

    @property
    def lead_line(self) -> str:
        """The ONE text reading of the standing: the climb, else who; then `score_line`."""
        lead = self.selection_name if (climb := self.climb) is None else climb.line
        return lead if self.selection is None else f"{lead} — {self.score_line}"

    @property
    def climb(self) -> Climb | None:
        """The selection's lift over C0 per search dollar, per candidate and per worked time; ``None`` with no pair."""
        return _climb(self)

    @classmethod
    def after(cls, rounds: Sequence[Round], *, outlay: LineOutlay) -> RunStanding:
        declared = declared_selection(rounds)
        picked = [key for rr in rounds if (key := rr.election.selected) is not None]
        chosen = picked[-1]
        arms: dict[str, ArmName] = {arm.key: arm for arm in pick_line(rounds)}
        vs_origin = next(
            (
                reading
                for rr in reversed(rounds)
                if rr.round >= declared.round
                for reading in (rr.origin_panel.lead, *rr.origin_panel.earlier)
                if reading.state is ReadingState.READ and reading.b.address.individual_id == chosen
            ),
            declared.origin_panel.lead,
        )
        rung = next((pair for rr in reversed(rounds) if (pair := rr.election.rungs.get(chosen)) is not None), None)
        level = lift_levels(rounds).fitness_lift.get(chosen)
        after_origin = [rr for rr in rounds if rr.round > 0]
        return cls(
            rounds_without_advance=rounds_without_advance(rounds),
            selection=arms[chosen],
            reelection=next(rr.election.reelection for rr in reversed(rounds) if rr.election.selected == chosen),
            changes=""
            if vs_origin.state is ReadingState.SAME_INDIVIDUAL
            else declared.arms[chosen].changes_description,
            vs_origin=vs_origin,
            lift=None
            if rung is None or level is None
            else StandingLift(level=level, measurand=rung.headline.measurand),
            rounds_closed=closed_after_origin([rr.round for rr in rounds]),
            improved=sum(1 for rr in after_origin if rr.improved),
            advanced=sum(1 for rr in after_origin if rr.election.advance is RoundAdvance.ADVANCED),
            candidates_tested=sum(rr.candidates_scored for rr in after_origin),
            search_usd=outlay.search_usd,
            worked_s=outlay.worked_s,
        )


def measured_arm(rounds: Sequence[Round], individual_id: str) -> Concluded:
    for rr in reversed(rounds):
        arm = rr.arms.get(ArmKey(individual_id))
        if isinstance(arm, Concluded):
            return arm
    raise KeyError(f"no closed round measured individual {individual_id}")


def walked_position(rounds: Sequence[Round], key: ArmKey) -> ArmPosition | None:
    """The candidate a re-read of *key* reads: its latest walk as a proposal; ``None`` for one no round walked."""
    return next(
        (
            arm.position
            for rr in reversed(rounds)
            if (arm := rr.arms.get(key)) is not None and arm.position is not None and arm.role.is_proposal
        ),
        None,
    )
