from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass
from typing import NamedTuple, assert_never

from promptpotter.application.intelligence.rasch import (
    Observation,
    fit_theta,
    graduate_ruler_model,
    responses_binary,
    responses_of,
)
from promptpotter.application.session import Session
from promptpotter.domain.arms import Concluded
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.measurement_provenance import grade_answer, meets_grade
from promptpotter.domain.round import InRunCells, Round
from promptpotter.domain.ruler import (
    AbilityReading,
    DeltaRuler,
    LevelSeries,
    RulerOwn,
    RulerReach,
    RulerRow,
    RulerScope,
    RulerStamp,
    ThetaCaveat,
    UnreadAbility,
    flat_ruler_id,
    theta_caveat,
)
from promptpotter.domain.scoring import CellSheet, MeasuredCell
from promptpotter.infrastructure.store.archive_queries import ArmOf, OpenAt, every_campaign_now, memory_scope
from promptpotter.infrastructure.store.read_model import LedgerIndex, derived
from promptpotter.infrastructure.store.ruler_store import RulerStore
from promptpotter.shared.measurement_context import MeasurementRole

# Not a knob: the ruler PoBB cuts with and the heatmap the operator reads must be the same scale.
_RULER_GRADE = "A"


def calibrate_delta_ruler(obs: list[Observation], n_min: int) -> DeltaRuler | None:
    """``None`` is cold and reads FLAT."""
    # ≥2 ARMS: with one, the anchor pins θ and δ collapses to that arm's own hit pattern.
    if len({o.key for o in obs}) < n_min or len({o.candidate_id for o in obs}) < 2:
        return None
    fitted, post = graduate_ruler_model(obs)
    if len(post.delta) < n_min:
        return None
    return post.anchored(fitted)


class JudgingRuler(NamedTuple):
    """What a θ is minted on: one judging fit, on the one `RulerScope` its session's fold writes."""

    ruler: DeltaRuler | None
    stamp: RulerStamp

    def frontier(self, sheet: CellSheet) -> AbilityReading | UnreadAbility | None:
        """The SOLE stamping site: θ, its scale and its caveat are minted together; the absence where a warm scale
        carries none of the scored cells; ``None`` where none is scored."""
        responses = responses_of(sheet)
        if not responses:
            return None
        scored = [cell for cell in sheet.scoreable if cell.key in responses]
        ruler = self.ruler
        caveat = theta_caveat(ruler, sheet)
        if caveat is ThetaCaveat.NO_CARRIED_CELL:
            return UnreadAbility(cells=len(scored))
        theta = fit_theta(responses, ruler.entries() if ruler is not None else None, binary=responses_binary(sheet))
        assert theta is not None, "a scored cell on the scale reads a θ"
        # The flat scale carries every cell.
        on = [c.key for c in scored if ruler is None or c.key in ruler.delta]
        band = ruler.band_span(on) if ruler is not None else None
        return AbilityReading(
            theta=theta[0],
            se=theta[1],
            ruler=self.stamp,
            cells=len(on),
            ruler_span=ruler.delta_span if ruler is not None else None,
            round_span=band[0] if band is not None else None,
            calibration_model=ruler.calibration_model if ruler is not None else None,
            caveat=caveat,
            unlinked=ruler.unlinked(responses) if ruler is not None else 0,
            pinned_share=ruler.pinned_share(on) if ruler is not None else None,
        )


def judging_ruler(
    store: RulerStore, scope: RulerScope, reach: RulerReach, judged: Collection[str], *, n_min: int
) -> JudgingRuler:
    """The ONE anchoring fit: the tenant ruler within *reach* less every row of *judged*, the
    parent line, so no election reads a δ the individual it judges against moved."""
    rows = store.rows(scope, reach)
    excluded = tuple(sorted({address for address, _, _ in rows} & set(judged)))
    held = [Observation(a, key, y) for a, key, y in rows if a not in excluded]
    key = ("judging_ruler", store.path, scope, reach, excluded, n_min)
    # A version is a prefix of an append-only file, so its fit never moves under the key.
    ruler = (
        derived(key, of=[store.path], sig=reach.version, compute=lambda: calibrate_delta_ruler(held, n_min))
        if held
        else None
    )
    stamp = RulerStamp(
        id=ruler.anchor_id if ruler is not None else flat_ruler_id(scope),
        version=reach.version,
        own=reach.own,
        scope=scope,
        excluded=excluded,
    )
    return JudgingRuler(ruler, stamp)


def restamped(store: RulerStore, stamp: RulerStamp, *, n_min: int) -> JudgingRuler:
    """The scale a banked reading was taken on, re-fit off its stamp."""
    return judging_ruler(store, stamp.scope, stamp.reach, stamp.excluded, n_min=n_min)


def session_ruler_scope(session: Session) -> RulerScope:
    composite = session.evaluator_setup.evaluator.role("composite").id
    return RulerScope(part=composite, dataset=session.measured_dataset)


def ruler_rows(session: Session, sheets: Iterable[tuple[str, CellSheet]]) -> list[RulerRow]:
    """A grade-A row on a search cell, by the archive address that answered it: a bench row reaches no ruler."""
    graded = _graded(session)
    out: list[RulerRow] = []
    for address, sheet in sheets:
        responses = responses_of(sheet)
        admitted = session.drawn.admitted_keys & responses.keys()
        for cell in sheet.scoreable:
            if cell.key in admitted and meets_grade(graded(cell.facts), _RULER_GRADE):
                out.append((address, cell.key, responses[cell.key]))
    return out


def _graded(session: Session) -> Callable[[MeasuredCell], str]:
    """The grade a round's row enters the ruler on. Where every campaign is memory it is its buyer's, so a babysat
    line's answer reaches none (decisions.md § 0005); a run remembering its own walks alone reads its own ask's,
    whoever bought the answer."""
    store = session.store
    if every_campaign_now():
        filed = store.archive.filed
        return lambda facts: "".join(held.provenance for held in filed([facts.answer] if facts.answer else ()).values())
    chain = session.bound_resolution.chain
    steered = LedgerIndex.of(store.campaigns.ledger(session.hop)).live(CycleState).intervened_at is not None
    # Every arm's pass is deliberate alike, so any one's kind grades the rows of all.
    return lambda facts: grade_answer(MeasurementRole.PANEL, facts, chain, human_intervened=steered)


def parent_line(rounds: Sequence[Round]) -> set[str]:
    """The origin and every arm a round ended on since, by archive address: the individuals each
    round judges against, a held round's re-read parent and an uncrowned leader included."""
    return {head.config_key for rr in rounds for head in (rr.head,)}


@dataclass
class DifficultyView:
    """The δ scale an election reads: the tenant ruler at the version its clock names, less the
    rows of the parent line."""

    session: Session
    n_min: int
    judged: frozenset[str]
    judging: JudgingRuler

    @classmethod
    def open(cls, session: Session, *, origin: str) -> DifficultyView:
        """Round 0's view: the origin is the one individual it judges."""
        opt = session.bound_resolution.cycle.config.optimization
        judged = frozenset({origin})
        n_min = opt.elimination_n_min
        judging = _session_ruler(session, ruler_clock(session), judged, n_min)
        return cls(session, n_min, judged, judging)

    @property
    def ruler(self) -> DeltaRuler | None:
        return self.judging.ruler

    @property
    def stamp(self) -> RulerStamp:
        return self.judging.stamp

    def open_round(self, rounds: Sequence[Round], reach: RulerReach) -> None:
        """At the round's open, before its adapters and its draw: the parent line is what the round judges so far."""
        self.judged = frozenset(parent_line(rounds))
        self.judging = _session_ruler(self.session, reach, self.judged, self.n_min)

    def fold(self, rr: Round) -> None:
        """After the round's election, which read the scale as the round opened: every cell the
        round bought (`Round.rows`) reaches the next round's draw and θ."""
        session = self.session
        assert session.campaign_id, "an election runs inside a campaign"
        sheets = [(arm.config_key, rr.rows(key)) for key, arm in rr.arms.items() if isinstance(arm, Concluded)]
        session.store.ruler.fold(
            session_ruler_scope(session),
            ruler_rows(session, sheets),
            campaign=session.store.campaigns.campaign_address(session.campaign_id),
            own=ruler_clock(session).own,
        )

    def level_series(self, lines: Sequence[Sequence[Round]]) -> list[LevelSeries]:
        session = self.session
        return level_series_of(
            session.store.ruler, session_ruler_scope(session), ruler_clock(session), lines, n_min=self.n_min
        )


def level_series_of(
    store: RulerStore, scope: RulerScope, reach: RulerReach, lines: Sequence[Sequence[Round]], *, n_min: int
) -> list[LevelSeries]:
    """ONE fit less every line's parents, so lines' levels sum; each level caveats on its own cells."""
    judged = frozenset(a for rounds in lines for a in parent_line(rounds))
    scale = judging_ruler(store, scope, reach, judged, n_min=n_min)
    return [
        LevelSeries(stamp=scale.stamp, levels={rnd: scale.frontier(sheets[i]) for rnd, i in ended.items()})
        for ended, sheets in map(_ended_on, lines)
    ]


def _ended_on(rounds: Sequence[Round]) -> tuple[dict[int, str], dict[str, CellSheet]]:
    """By round, the individual it ended on, and each one's decision rows on the line."""
    ended: dict[int, str] = {rr.round: rr.election.ended_on for rr in rounds}
    walks = InRunCells(rounds)
    return ended, {i: walks.sheet(i) for i in set(ended.values())}


def ruler_clock(session: Session) -> RulerReach:
    """The ruler lines a round opening now reads under its task's memory scope."""
    match scope := memory_scope():
        case OpenAt():
            return RulerReach(version=session.store.ruler.version(), own=None)
        case ArmOf(walks=walks, ruler_version=frozen):
            own = RulerOwn(campaign=walks.campaigns.campaign_address(walks.campaign_id), since=frozen)
            return RulerReach(version=session.store.ruler.version(), own=own)
        case _:
            assert_never(scope)


def _session_ruler(session: Session, reach: RulerReach, judged: Collection[str], n_min: int) -> JudgingRuler:
    return judging_ruler(session.store.ruler, session_ruler_scope(session), reach, judged, n_min=n_min)
