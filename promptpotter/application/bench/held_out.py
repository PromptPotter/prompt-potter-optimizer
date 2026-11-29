"""The held-out passes that read a line: verify and round 0's noise floor, each filed on its cycle's
ledger; the line bench's own pass is `line.py::score_on_bench`, its verb `commands/measuring.py`."""

from __future__ import annotations

import random
from collections.abc import Iterable, Mapping, Sequence
from contextlib import AbstractContextManager
from typing import TYPE_CHECKING

from promptpotter.application.bench.difficulty import (
    judging_ruler,
    ruler_clock,
    session_ruler_scope,
)
from promptpotter.application.bench.line import (
    cycle_verify,
    own_level,
)
from promptpotter.application.initialization.scoring_scope import (
    diagnostic_pass,
    open_diagnostic,
    verb_ledger,
)
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.application.run_stop import budget_stop
from promptpotter.application.scoring.closed_rounds import walked_rows
from promptpotter.application.scoring.paired import MemberRows, grade_measurands, read_pair
from promptpotter.application.scoring.search_point_scorer import drive_pass, pass_bracket
from promptpotter.application.scoring.walk import WalkOpening
from promptpotter.domain.arms import BankedSearchPointError, Concluded, arm_name
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import COLUMN_GRADE, PASS_REFUSAL_INFO, BenchColumn
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_effects import VerifySaturated
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import VERIFY_LEDGER
from promptpotter.domain.paired_reading import (
    ArmKey,
    ArmName,
    CellSetName,
    Estimate,
    MeasurandUnit,
    MemberAddress,
    ReadingState,
)
from promptpotter.domain.pass_kinds import PASSES, individual_cells
from promptpotter.domain.phase_acts import PassOpened
from promptpotter.domain.pipeline_params import laid_chain
from promptpotter.domain.records.passes import PassGradedRecord
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.scoring import MAX_PASS_ROWS, ROW_GRADES, CellSheet, Scorer, WalkedCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.verification import (
    NoiseBand,
    NoiseFloorPass,
    VerifyPass,
    VerifyReading,
    VerifyStrategy,
)
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.read_model import line_walks
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import DiagnosticError
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
from promptpotter.shared.statistics import difference_interval, paired_mean_t

if TYPE_CHECKING:
    from promptpotter.application.session import Session


_VERIFY_LIFT_CAP = 5


def derive_verify_samples(
    *, round_cell_budget: int, rounds_unverified: int, unmeasured: int
) -> int:
    lift = min(max(rounds_unverified, 1), _VERIFY_LIFT_CAP)
    return max(0, min(round_cell_budget * lift, unmeasured, MAX_PASS_ROWS))


def rounds_since_verified(verified_rounds: Iterable[int], *, round_num: int) -> int:
    """Over the cycle's OWN passes: a fork inherits its parent's measurements, not its assurance."""
    return round_num - max(verified_rounds, default=0)


def _bracketed(enter: PassOpened) -> AbstractContextManager[None]:
    return pass_bracket(
        PhaseRecord(phase=PASSES[enter.verification].bracket, step="enter", act=enter)
    )


def pick_fresh(
    unmeasured: Sequence[Sample],
    n: int,
    *,
    strategy: VerifyStrategy,
    rng: random.Random,
    delta: Mapping[str, float],
) -> list[Sample]:
    if strategy == "random":
        return rng.sample(unmeasured, n)
    placed = sorted((s for s in unmeasured if s.key in delta), key=lambda s: (-delta[s.key], s.id))
    unplaced = [s for s in unmeasured if s.key not in delta]
    return [*placed, *rng.sample(unplaced, len(unplaced))][:n]


def _difference(
    fresh: CellSheet, recorded: CellSheet, column: BenchColumn, unit: MeasurandUnit
) -> Estimate | None:
    """Fresh − recorded in *column*, with the band of the difference of two independent means
    (`difference_interval`); ``None`` where a side reads no cell."""
    grade = COLUMN_GRADE[column]
    a, b = (list(sheet.column(ROW_GRADES[grade]).values()) for sheet in (fresh, recorded))
    if not a or not b:
        return None
    lo, hi = difference_interval(a, b, binary=grade in fresh.two_valued) or (None, None)
    value = sum(a) / len(a) - sum(b) / len(b)
    return Estimate(
        value=value, ci_lo=lo, ci_hi=hi, n=len(a) + len(b), se=None, unit=unit, form="lift"
    )


def _held(strategy: VerifyStrategy, difference: Estimate | None) -> bool | None:
    """The difference's band reaches 0: the fresh cells cannot tell the level fell."""
    if strategy != "random" or difference is None or difference.ci_hi is None:
        return None
    return difference.ci_hi >= 0.0


def verify_member(
    hop: CycleHop,
    arm: ArmName,
    sheet: CellSheet,
    *,
    bought: int,
    instrument_id: str,
) -> MemberRows:
    return MemberRows(
        address=MemberAddress(
            path=(hop,),
            individual_id=arm.key,
            arm=arm,
            # A fold over every pass report scope may see, so no one pass names it.
            pass_role=None,
        ),
        sheet=sheet,
        bought=bought,
        cut=False,
        scope=RoleScope.REPORT,
        instrument_id=instrument_id,
        dataset_hash=None,
        cell_set_id=None,
    )


def verify_reading(
    banked: VerifyPass,
    *,
    scorer: Scorer,
    fresh: CellSheet,
    recorded: CellSheet,
    measured: MemberRows,
    origin: MemberRows,
) -> VerifyReading:
    """Fresh beside recorded, never pooled: a pooled rate moves with how many cells each holds."""
    unit = scorer.fitness_unit
    fresh_level, recorded_level = own_level(fresh, unit), own_level(recorded, unit)
    difference = _difference(fresh, recorded, "fitness", unit)
    strategy = banked.strategy
    return VerifyReading(
        label=banked.arm.label,
        scorer_id=scorer.id,
        strategy=strategy,
        fresh=fresh_level,
        recorded=recorded_level,
        fitness_difference=difference,
        composite_difference=_difference(fresh, recorded, "composite", "score"),
        vs_origin=read_pair(
            a=origin,
            b=measured,
            cell_set=CellSetName.MEASURED_BY_BOTH,
            cells=None,
            masked=False,
            dataset_hash=None,
            measurands=grade_measurands(scorer),
            scope=RoleScope.REPORT,
            instrument_id=measured.instrument_id,
        ),
        held=_held(strategy, difference),
    )


def read_verify(stores: Stores, hop: CycleHop, banked: VerifyPass, scorer: Scorer) -> VerifyReading:
    # A pass is read before it is banked, so it joins the walks whether or not the ledger holds it.
    walks = [*line_walks(stores.campaigns.cycle_dir(hop), moment=None), banked.walk()]

    def rows(cells: list[WalkedCell]) -> CellSheet:
        return walked_rows(stores, cells, scorer)

    def folded(individual_id: str, scope: RoleScope) -> CellSheet:
        return rows(individual_cells(walks, individual_id, scope)).standing()

    fresh = rows(list(banked.walk().cells))
    if not fresh:
        raise DiagnosticError(
            f"the verify pass of {banked.arm.label} holds no answer in the archive."
        )
    standing = stores.campaigns.standing_rounds(hop, moment=None).rounds
    if 0 not in standing:
        raise DiagnosticError(
            f"{hop.campaign_id}/{hop.cycle_id} holds no closed round 0, so {banked.arm.label} has "
            "no origin to be read over."
        )
    instrument_id = drawn_partition(stores.campaigns, hop).instrument_id
    c0 = standing[0].origin
    origin = ArmName(key=ArmKey(c0.individual.id), round=0, label=c0.label)
    measured = banked.arm.key
    return verify_reading(
        banked,
        scorer=scorer,
        fresh=fresh,
        recorded=folded(measured, RoleScope.DECISION),
        measured=verify_member(
            hop,
            banked.arm if origin.key != measured else origin,
            folded(measured, RoleScope.REPORT),
            bought=sum(1 for *_, replayed in banked.cells if not replayed),
            instrument_id=instrument_id,
        ),
        origin=verify_member(
            hop,
            origin,
            folded(origin.key, RoleScope.REPORT),
            bought=0,
            instrument_id=instrument_id,
        ),
    )


def _scored_candidate(stores: Stores, hop: CycleHop, candidate_id: str) -> tuple[int, Concluded]:
    # Newest first: a repair re-measures an arm in place without re-proposing it.
    for round_num, held in reversed(
        stores.campaigns.standing_rounds(hop, moment=None).rounds.items()
    ):
        arm = held.arms.get(ArmKey(candidate_id))
        if isinstance(arm, Concluded) and arm.role.is_proposal:
            return round_num, arm
    raise DiagnosticError(
        f"no round of {hop.campaign_id}/{hop.cycle_id} scored candidate {candidate_id!r}."
    )


async def verify_candidate(
    *,
    stores: Stores,
    at: CampaignCycle,
    candidate_id: str,
    samples: int | None,
    strategy: VerifyStrategy,
    seed: int | None,
    acting: str | None = None,
) -> PassGradedRecord | VerifySaturated:
    """The graded pass, or what was already measured where that is every sample."""
    hop = at.hop
    round_num, entry = _scored_candidate(stores, hop, candidate_id)
    arm = arm_name(ArmKey(candidate_id), entry, round_num)
    label = arm.label

    async with open_diagnostic(stores, at, acting=acting) as opened:
        session, campaign_config, campaign = opened.session, opened.config, at.campaign
        schema = session.bound_resolution.chain
        # Before a cell is bought: fresh cells of another searchpoint would read as this one's.
        jsp = opened.points.measured(entry)
        sp_hash = schema.sp_hash(jsp.pipeline_params)
        # Carries the prompt: keyed on config alone, candidates sharing a model read as one.
        predicate = dict(
            laid_chain(schema.node_configs(jsp.pipeline_params.keyed_by(session.cell_identity)))
        )

        # By sample key under every bank: a re-cut bank re-measures none of the rows it kept.
        prior = stores.archive.measurements_for_config(predicate)
        measured_keys = {m.cell.sample_key for m in prior} & session.bank.position_of.keys()
        # Search split only: `verify_on_saturation` runs inside the loop, which must decide on no bench row.
        search = session.state.scoring.partition.search
        unmeasured = [s for s in search if s.key not in measured_keys]
        round_cells = select_optimizer(campaign_config.optimization).round_cells(len(search))
        if not unmeasured:
            return VerifySaturated(
                dataset_name=campaign.dataset_name, already_measured=len(measured_keys)
            )

        stores.campaigns.ledger(hop)
        budget = derive_verify_samples(
            round_cell_budget=round_cells,
            rounds_unverified=rounds_since_verified(
                (
                    banked.arm.round
                    for banked, _ in stores.campaigns.read(hop, VERIFY_LEDGER).graded.values()
                ),
                round_num=round_num,
            ),
            unmeasured=len(unmeasured),
        )
        if samples is not None and samples > budget:
            raise DiagnosticError(
                f"{samples} samples is above this candidate's verify budget of {budget} "
                f"({round_cells} cells per candidate per round, lifted by the "
                f"rounds run since the last verification, capped at {len(unmeasured)} unmeasured "
                f"and at {MAX_PASS_ROWS} per pass). "
                "Ask for fewer, or verify again after more rounds.",
                next_acts=(
                    NextAct(
                        kind=CommandKind.VERIFY_CANDIDATE,
                        field="samples",
                        value=f"{budget} or fewer",
                    ),
                ),
            )
        # The ruler the campaign's elections read now, less the candidate under verification.
        ruler = judging_ruler(
            stores.ruler,
            session_ruler_scope(session),
            ruler_clock(session),
            {sp_hash},
            objective_id=session.state.scoring.scorer.id,
            n_min=campaign_config.optimization.elimination_n_min,
        ).ruler
        picked = pick_fresh(
            unmeasured,
            budget if samples is None else samples,
            strategy=strategy,
            rng=random.Random(seed),
            delta={} if ruler is None else ruler.delta,
        )

        # Bound at the candidate's round: each cell's record names one, and the pass bills there.
        enter = PassOpened(
            verification=MeasurementRole.VERIFY,
            subject=None,
            arm=arm,
            sp_hash=sp_hash,
            rows=len(picked),
            strategy=strategy,
        )
        with verb_ledger(stores, hop), scoped(round=round_num), _bracketed(enter):
            driven = await diagnostic_pass(
                drive_pass(
                    {candidate_id: WalkOpening(jsp, picked, candidate_id)},
                    session,
                    kind=MeasurementRole.VERIFY,
                ),
                session,
            )
            cells = driven.only.sheet.addresses()
            if driven.halt is not None:
                # A pause stops on no outcome, so the rows it took are a fresh pick of their own.
                picked = [s for s in picked if s.key in {key for key, _, _ in cells}]
                if not picked:
                    raise DiagnosticError(
                        f"the verify pass of {label!r} was paused before it measured a cell."
                    ) from None
            banked = VerifyPass(
                arm=arm,
                sp_hash=sp_hash,
                cells=cells,
                sample_keys=[s.key for s in picked],
                stop=None,
                scorer_id=session.state.scoring.scorer.id,
                strategy=strategy,
                seed=seed,
            )
            reading = read_verify(stores, hop, banked, session.state.scoring.scorer)
            if reading.fresh.fitness is None:
                raise DiagnosticError(
                    f"the fresh cells of {label!r} produced no scoreable sample — there is "
                    "nothing to read beside the recorded measurement."
                )
            graded = PassGradedRecord(
                verification=banked,
                subject=None,
                tolerance=None,
                reserve_usd=None,
                reserve_tokens=None,
                reading=reading,
                state=ReadingState.READ,
                refusal=None,
            )
            append_record(graded)
        return graded


async def verify_on_saturation(
    *,
    stores: Stores,
    at: CampaignCycle,
    round_num: int,
    fitness: float | None,
    winner_id: str | None,
    seed: int,
) -> None:
    """A verify the round owed and could not send banks its refusal on the pass, never stopping the run."""
    if fitness is None or fitness < 1.0 or not winner_id:
        return
    # Asked here: the loop consults its own ceiling only at the next round boundary, after this.
    if budget_stop(require_spend_book("the saturation verify")) is not None:
        return
    stores.campaigns.ledger(at.hop)
    mine = [
        banked.arm.round
        for banked, _ in stores.campaigns.read(at.hop, VERIFY_LEDGER).graded.values()
    ]
    if mine and rounds_since_verified(mine, round_num=round_num) < _VERIFY_LIFT_CAP:
        return
    try:
        await verify_candidate(
            stores=stores,
            at=at,
            candidate_id=winner_id,
            samples=None,
            strategy="random",
            seed=seed,
        )
    except (DiagnosticError, BankedSearchPointError) as exc:
        refused = VerifyPass(
            # No round may name the winner here, so its id is its label.
            arm=ArmName(key=ArmKey(winner_id), round=round_num, label=winner_id),
            sp_hash="",
            cells=[],
            sample_keys=[],
            stop=None,
            scorer_id="",
            strategy="random",
            seed=seed,
        )
        append_record(
            PassGradedRecord(
                verification=refused,
                subject=None,
                tolerance=None,
                reserve_usd=None,
                reserve_tokens=None,
                reading=None,
                state=ReadingState.MEMBER_UNSCOREABLE,
                refusal=str(exc),
            ),
        )


async def measure_noise_floor(
    session: Session, origin_sp: JobSearchPoint, k: int
) -> PassGradedRecord:
    """Round 0's origin re-scored *k* times fresh on the rows it recorded, one pass on the run's
    ledger; a band it cannot read files the pass unread, never stopping the run."""
    stores = session.store
    round_file = stores.campaigns.standing_rounds(session.hop, moment=None).rounds[0]
    assert round_file.election is not None, "round 0 elects the origin it adopted"
    origin = round_file.origin
    recorded_cells = round_file.cells[round_file.election.ended_on]
    sample_keys = {key for key, _, _ in recorded_cells}
    scoring_set = [s for s in session.bank.samples if s.key in sample_keys]
    scorer = session.state.scoring.scorer
    kept = {s.key for s in scoring_set}
    # Re-folded on exactly the rows the band re-scores, never round 0's whole fold (bl3.B2).
    recorded = own_level(
        walked_rows(stores, [c for c in recorded_cells if c[0] in kept], scorer).standing(),
        scorer.fitness_unit,
    )
    arm = ArmName(key=ArmKey(origin.individual.id), round=0, label=origin.label)
    sp_hash = session.bound_resolution.chain.sp_hash(origin_sp.pipeline_params)
    cells: list[WalkedCell] = []
    composites: list[float] = []
    fitnesses: list[float] = []
    enter = PassOpened(
        verification=MeasurementRole.NOISE_FLOOR,
        subject=None,
        arm=arm,
        sp_hash=sp_hash,
        rows=k * len(scoring_set),
        strategy=None,
    )
    with _bracketed(enter):
        for _ in range(k):
            walk = (
                await drive_pass(
                    {arm.key: WalkOpening(origin_sp, scoring_set, arm.key)},
                    session,
                    kind=MeasurementRole.NOISE_FLOOR,
                )
            ).only
            cells += walk.sheet.addresses()
            fitness, composite = walk.scores.fitness, walk.scores.composite_fitness
            if walk.stopped is None and fitness is not None and composite is not None:
                composites.append(composite)
                fitnesses.append(fitness)
        # The run-to-run spread, never the support's bound: k replicates of one prompt.
        band = paired_mean_t(composites, [0.0] * k) if len(composites) == k else None

        reading = (
            None
            if band is None or recorded.composite is None
            else NoiseBand(
                raw=composites,
                band=Estimate(
                    value=band[0],
                    ci_lo=band[1],
                    ci_hi=band[2],
                    n=k,
                    se=band[4],
                    unit="score",
                    form="level",
                ),
                fresh_fitness=Estimate(
                    value=sum(fitnesses) / len(fitnesses),
                    ci_lo=None,
                    ci_hi=None,
                    n=len(fitnesses),
                    se=None,
                    unit=scorer.fitness_unit,
                    form="level",
                ),
                recorded=recorded,
            )
        )
        graded = PassGradedRecord(
            verification=NoiseFloorPass(
                arm=arm,
                sp_hash=sp_hash,
                cells=cells,
                sample_keys=[s.key for s in scoring_set],
                stop=None,
                scorer_id=scorer.id,
            ),
            subject=None,
            tolerance=None,
            reserve_usd=None,
            reserve_tokens=None,
            reading=reading,
            state=ReadingState.MEMBER_UNSCOREABLE if reading is None else ReadingState.READ,
            refusal=(
                f"{len(composites)} of {k} replicates and "
                f"{'no' if recorded.composite is None else 'a'} recorded composite read on its "
                "rows: a band would describe the outage, not the backend."
            )
            if reading is None and not cells
            else None,
        )
        append_record(graded)
    return graded


def refuse_unverifiable(stores: Stores, at: CampaignCycle) -> None:
    """An asked verify is admitted exactly where the served answer says so
    (`CycleEntryFacts.verify`), read before its own pass holds the cycle; the loop's own verify
    runs under the loop's hold and asks nothing."""
    if (refusal := cycle_verify(stores, at).refusal) is not None:
        raise DiagnosticError(PASS_REFUSAL_INFO[refusal])
