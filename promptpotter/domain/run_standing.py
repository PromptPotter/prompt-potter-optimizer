from collections.abc import Callable, Iterable, Sequence
from typing import NamedTuple

from pydantic import Field, computed_field

from promptpotter.domain.arms import ArmPosition, Concluded, arm_name
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.paired_reading import ArmName, Estimate, RoundArm
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Reelection, RoundAdvance, RoundEnding, StallEffect
from promptpotter.domain.strict_model import FrozenModel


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
    """Every individual a line's elections read, at its lift over the ladder's foot (`lift_levels`): ``fitness_lift`` by
    individual id (its latest reading), ``picks`` each electing round's ended-on arm's as that round left it. One absent,
    or a ``None`` pick, was never read under ``parts``, the fitness part all of it reads: stated, never zero."""

    fitness_lift: dict[str, float]
    picks: dict[int, float | None]
    parts: dict[str, str]

    @property
    def foot(self) -> str | None:
        """The individual at 0: levels over two feet do not compare."""
        return next(iter(self.fitness_lift), None)


def lift_levels(rounds: Iterable[Round]) -> LiftLevels:
    """The paired-lift ladder: each of a round's `Election.rungs` sits at its adopted's level plus its lift, the origin
    at 0. Lifts on fresh draws from one row population telescope; only single readings' order is noisy. A rung read under
    another fitness part sums onto no level: the ladder starts anew, its adopted at 0 and every pick below unread."""
    fitness_lift: dict[str, float] = {}
    picks: dict[int, float | None] = {}
    parts: dict[str, str] = {}
    for rr in rounds:
        election = rr.election
        if election.ending is RoundEnding.ADOPTED:
            fitness_lift.setdefault(election.ended_on, 0.0)
        for key, pair in election.rungs.items():
            adopted, read = pair.a.address.individual_id, pair.headline.measurand.parts
            if parts and read != parts:
                fitness_lift, picks = {adopted: 0.0}, dict.fromkeys(picks)
            parts = read
            if (bar := fitness_lift.get(adopted)) is not None:
                # Equal levels tie whatever order their floats summed in; a reader's stable order breaks the tie.
                fitness_lift[key] = round(bar + pair.headline.estimate.value, 12)
        picks[rr.round] = fitness_lift.get(election.ended_on)
    return LiftLevels(fitness_lift, picks, parts)


class LineOutlay(FrozenModel):
    """What the line had paid when a round closed, stamped by its close."""

    search_usd: float | None
    worked_s: float | None


class RunStanding(FrozenModel):
    """Where the run stands after a round, off the line's closes alone."""

    rounds_without_advance: int
    selection: ArmName | None = Field(description="The declared pick, as first measured; null before round 0 closes.")
    reelection: Reelection | None = Field(
        description="How a layer re-elected `selection`; null where its selector did."
    )
    changes: str = Field(description="What `selection` changed, in its proposer's words; empty on the origin.")
    start: Estimate | None = Field(description="The start prompt's fitness on the training questions round 0 asked it.")
    level: Estimate | None = Field(description="`selection`'s fitness on the training questions that chose it.")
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
        pick = self.selection
        return "nothing selected" if pick is None else f"{pick.label} (round {pick.round})"

    @classmethod
    def after(cls, rounds: Sequence[Round], *, outlay: LineOutlay) -> RunStanding:
        declared = declared_selection(rounds)
        picked = [key for rr in rounds if (key := rr.election.selected) is not None]
        chosen = picked[-1]
        arms: dict[str, ArmName] = {arm.key: arm for arm in pick_line(rounds)}
        after_origin = [rr for rr in rounds if rr.round > 0]
        start, level = (None if (fold := rr.fold) is None else fold.role("fitness") for rr in (rounds[0], declared))
        return cls(
            start=start,
            level=level,
            rounds_without_advance=rounds_without_advance(rounds),
            selection=arms[chosen],
            reelection=next(rr.election.reelection for rr in reversed(rounds) if rr.election.selected == chosen),
            changes="" if arms[chosen].round == 0 else declared.arms[chosen].changes_description,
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
