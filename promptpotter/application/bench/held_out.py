"""The held-out passes that read a line: verify and round 0's noise floor, each a `line.py::one_pass`
filed on its cycle's ledger; the line bench's verb is `commands/measuring.py`."""

import random
from asyncio import CancelledError
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

from promptpotter.application.bench.difficulty import judging_ruler, ruler_clock, session_ruler_scope
from promptpotter.application.bench.line import cycle_verify, file_graded, one_pass, own_level, pass_stop
from promptpotter.application.initialization.scoring_scope import open_diagnostic, verb_ledger
from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.run_stop import budget_stop
from promptpotter.application.scoring.closed_rounds import LineCells, walked_rows
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, grade_measurands
from promptpotter.domain.arms import BankedSearchPointError, Concluded, arm_name
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import BENCH_COLUMNS, PASS_REFUSAL_INFO, BenchColumn, PassStop
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_effects import VerifySaturated
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import VERIFY_LEDGER
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.paired_reading import ArmKey, ArmName, CellSetName, Estimate, MeasurandUnit, ReadingState
from promptpotter.domain.phases import stop_refused
from promptpotter.domain.pipeline_params import laid_chain
from promptpotter.domain.records.passes import PassGradedRecord
from promptpotter.domain.scoring import MAX_PASS_ROWS, CellSheet, WalkedCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.domain.verification import NoiseBand, NoiseFloorPass, VerifyPass, VerifyReading, VerifyStrategy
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


def derive_verify_samples(*, round_cell_budget: int, rounds_unverified: int, unmeasured: int) -> int:
    lift = min(max(rounds_unverified, 1), _VERIFY_LIFT_CAP)
    return max(0, min(round_cell_budget * lift, unmeasured, MAX_PASS_ROWS))


def verify_due(round_num: int, last: int | None) -> bool:
    """A pick at full marks of *round_num* is owed a fresh check, its cycle's *last* one that many rounds behind it."""
    return last is None or round_num - last >= _VERIFY_LIFT_CAP


def _verified(stores: Stores, hop: CycleHop) -> list[int]:
    """The rounds of the cycle's OWN verify passes: a fork inherits its parent's measurements, not its assurance."""
    stores.campaigns.ledger(hop)
    graded = stores.campaigns.read(hop, VERIFY_LEDGER).graded.values()
    return [banked.arm.round for banked, _ in graded]


def pick_fresh(
    unmeasured: Sequence[Sample], n: int, *, strategy: VerifyStrategy, rng: random.Random, delta: Mapping[str, float]
) -> list[Sample]:
    if strategy == "random":
        return rng.sample(unmeasured, n)
    placed = sorted((s for s in unmeasured if s.key in delta), key=lambda s: (-delta[s.key], s.id))
    unplaced = [s for s in unmeasured if s.key not in delta]
    return [*placed, *rng.sample(unplaced, len(unplaced))][:n]


def _difference(fresh: CellSheet, recorded: CellSheet, column: BenchColumn, unit: MeasurandUnit) -> Estimate | None:
    """Fresh − recorded in *column*, with the band of the difference of two independent means
    (`difference_interval`); ``None`` where a side reads no cell."""
    role = BENCH_COLUMNS[column].role
    a, b = (list(sheet.column(role).values()) for sheet in (fresh, recorded))
    if not a or not b:
        return None
    lo, hi = difference_interval(a, b, binary=fresh.evaluator.role(role).binary) or (None, None)
    value = sum(a) / len(a) - sum(b) / len(b)
    return Estimate(value=value, ci_lo=lo, ci_hi=hi, n=len(a) + len(b), se=None, unit=unit, form="lift")


def _held(strategy: VerifyStrategy, difference: Estimate | None) -> bool | None:
    """The difference's band reaches 0: the fresh cells cannot tell the level fell."""
    if strategy != "random" or difference is None or difference.ci_hi is None:
        return None
    return difference.ci_hi >= 0.0


def verify_reading(
    banked: VerifyPass,
    *,
    pairs: RoundPairs,
    fresh: CellSheet,
    recorded: CellSheet,
    measured: MemberRows,
    origin: MemberRows,
) -> VerifyReading:
    """Fresh beside recorded, never pooled: a pooled rate moves with how many cells each holds.
    *pairs* reads under the verify's evaluator, *fresh*'s."""
    evaluator_id = fresh.evaluator.id
    unit = pairs.measurands[0].unit
    fresh_level, recorded_level = own_level(fresh), own_level(recorded)
    difference = _difference(fresh, recorded, "fitness", unit)
    strategy = banked.strategy
    return VerifyReading(
        label=banked.arm.label,
        evaluator_id=evaluator_id,
        strategy=strategy,
        fresh=fresh_level,
        recorded=recorded_level,
        fitness_difference=difference,
        composite_difference=_difference(fresh, recorded, "composite", "score"),
        vs_origin=pairs.read(
            origin, measured, cell_set=CellSetName.MEASURED_BY_BOTH, cells=None, measurands=pairs.measurands
        ),
        held=_held(strategy, difference),
    )


def read_verify(stores: Stores, hop: CycleHop, banked: VerifyPass, evaluator: Evaluator) -> VerifyReading | None:
    """``None`` where its fresh cells read no scoreable sample: nothing to read beside the recorded measurement."""
    # A pass is read before it is banked, so it joins the walks whether or not the ledger holds it.
    walks = line_walks(stores.campaigns.cycle_dir(hop), moment=None)
    walks.setdefault(banked.arm.key, []).append(banked.walk())

    folded = LineCells(stores, walks, evaluator).sheet
    fresh = walked_rows(stores, list(banked.walk().cells), evaluator)
    if not fresh:
        return None
    standing = stores.campaigns.standing_rounds(hop, moment=None).rounds
    drawn = drawn_partition(stores.campaigns, hop)
    pairs = RoundPairs(
        path=(hop,),
        instrument_id=drawn.instrument_id,
        dataset_hash=drawn.dataset_hash,
        measurands=tuple(grade_measurands(evaluator)),
    )
    c0 = standing[0].origin
    origin = ArmName(key=ArmKey(c0.individual.id), round=0, label=c0.label)
    measured = banked.arm if origin.key != banked.arm.key else origin
    bought = sum(1 for *_, replayed in banked.cells if not replayed)
    reading = verify_reading(
        banked,
        pairs=pairs,
        fresh=fresh,
        recorded=folded(measured.key, RoleScope.DECISION),
        # A fold over every pass report scope may see, so no one pass names it.
        measured=pairs.member(measured.key, folded(measured.key), name=measured, role=None, cut=False, report=bought),
        origin=pairs.member(origin.key, folded(origin.key), name=origin, role=None, cut=False, report=0),
    )
    return None if reading.fresh.fitness is None else reading


def _scored_candidate(stores: Stores, hop: CycleHop, candidate_id: str) -> tuple[int, Concluded]:
    """Asked before a cell is bought: the round that scored *candidate_id*, over a closed round 0 to read it over."""
    standing = stores.campaigns.standing_rounds(hop, moment=None).rounds
    if 0 not in standing:
        raise DiagnosticError(
            f"{hop.campaign_id}/{hop.cycle_id} holds no closed round 0, so {candidate_id!r} has no origin to be read over."
        )
    # Newest first: a repair re-measures an arm in place without re-proposing it.
    for round_num, held in reversed(standing.items()):
        arm = held.arms.get(ArmKey(candidate_id))
        if isinstance(arm, Concluded) and arm.role.is_proposal:
            return round_num, arm
    raise DiagnosticError(f"no round of {hop.campaign_id}/{hop.cycle_id} scored candidate {candidate_id!r}.")


def _verify_pass(
    arm: ArmName,
    *,
    sp_hash: str = "",
    cells: list[WalkedCell] | None = None,
    picked: Sequence[Sample] = (),
    stop: PassStop | None = None,
    evaluator_id: str = "",
    strategy: VerifyStrategy = "random",
    seed: int | None,
) -> VerifyPass:
    """The one builder of a verify pass: what its walk took, or a refusal's, which bought nothing."""
    return VerifyPass(
        arm=arm,
        sp_hash=sp_hash,
        cells=cells or [],
        sample_keys=[s.key for s in picked],
        stop=stop,
        evaluator_id=evaluator_id,
        strategy=strategy,
        seed=seed,
    )


async def verify_candidate(
    *,
    stores: Stores,
    at: CampaignCycle,
    candidate_id: str,
    samples: int | None,
    strategy: VerifyStrategy,
    seed: int | None,
) -> PassGradedRecord | VerifySaturated:
    """The graded pass however its walk ended, or what was already measured where that is every sample; only a
    refusal before the walk raises, and a halt that ends the run, once its pass is filed."""
    hop = at.hop
    round_num, entry = _scored_candidate(stores, hop, candidate_id)
    arm = arm_name(ArmKey(candidate_id), entry, round_num)
    label = arm.label

    async with open_diagnostic(stores, at) as opened:
        session, campaign = opened.session, at.campaign
        campaign_config = session.bound_resolution.cycle.config
        schema = session.bound_resolution.chain
        # Before a cell is bought: fresh cells of another searchpoint would read as this one's.
        jsp = opened.points.measured(entry)
        sp_hash = schema.sp_hash(jsp.pipeline_params)
        # Carries the prompt: keyed on config alone, candidates sharing a model read as one.
        predicate = dict(laid_chain(schema.node_configs(jsp.pipeline_params.keyed_by(session.cell_identity))))

        # By sample key under every bank: a re-cut bank re-measures none of the rows it kept.
        prior = stores.archive.measurements_for_config(predicate)
        measured_keys = {m.cell.sample_key for m in prior} & session.bank.position_of.keys()
        # Search split only: `verify_on_saturation` runs inside the loop, which must decide on no bench row.
        search = session.drawn.search
        unmeasured = [s for s in search if s.key not in measured_keys]
        round_cells = session.bound_resolution.optimizer.round_cells(len(search))
        if not unmeasured:
            return VerifySaturated(dataset_name=campaign.dataset_name, already_measured=len(measured_keys))

        budget = derive_verify_samples(
            round_cell_budget=round_cells,
            rounds_unverified=round_num - max(_verified(stores, hop), default=0),
            unmeasured=len(unmeasured),
        )
        if samples is not None and samples > budget:
            raise DiagnosticError(
                f"{samples} samples is above this candidate's verify budget of {budget} ({round_cells} cells per "
                "candidate per round, lifted by the rounds run since the last verification, capped at "
                f"{len(unmeasured)} unmeasured and at {MAX_PASS_ROWS} per pass). Ask for fewer, or verify again after "
                "more rounds.",
                next_acts=(NextAct(kind=CommandKind.VERIFY_CANDIDATE, field="samples", value=f"{budget} or fewer"),),
            )
        # The ruler the campaign's elections read now, less the candidate under verification.
        ruler = judging_ruler(
            stores.ruler,
            session_ruler_scope(session),
            ruler_clock(session),
            {sp_hash},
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
        with (
            verb_ledger(stores, hop),
            scoped(round=round_num),
            one_pass(
                session, MeasurementRole.VERIFY, arm, entry.individual.pass_arm, jsp, picked, strategy=strategy
            ) as one,
        ):
            driven = await one.drive()
            cells, halt, stop = driven.only.sheet.addresses(), driven.stop, pass_stop(driven)
            # A halt a pause or a stop asked ends no run; any other is raised again once its pass is filed.
            asked = isinstance(halt, StopLoop) or (
                isinstance(halt, KeyboardInterrupt | CancelledError) and run_control().paused(halt)
            )
            if stop is not None:
                # A stop takes no outcome, so the rows it took are a fresh pick of their own.
                picked = [s for s in picked if s.key in {key for key, _, _ in cells}]
            if not cells and halt is not None:
                if not asked:
                    raise halt
                if isinstance(halt, StopLoop):
                    raise stop_refused(halt.reason, unmeasured=halt.unmeasured) from None
                raise DiagnosticError(f"the verify pass of {label!r} was paused before it measured a cell.") from None
            banked = _verify_pass(
                arm,
                sp_hash=sp_hash,
                cells=cells,
                picked=picked,
                stop=stop,
                evaluator_id=session.evaluator_setup.evaluator.id,
                strategy=strategy,
                seed=seed,
            )
            reading = read_verify(stores, hop, banked, session.evaluator_setup.evaluator)
            filed = file_graded(
                banked, reading, ReadingState.MEMBER_UNSCOREABLE if reading is None else ReadingState.READ
            )
            if halt is not None and not asked:
                raise halt
            return filed


async def verify_on_saturation(
    *, stores: Stores, at: CampaignCycle, round_num: int, fitness: float | None, winner_id: str | None, seed: int
) -> None:
    """A verify the round owed and could not send banks its refusal on the pass, never stopping the run."""
    if fitness is None or fitness < 1.0 or not winner_id:
        return
    # Asked here: the loop consults its own ceiling only at the next round boundary, after this.
    if budget_stop(require_spend_book("the saturation verify")) is not None:
        return
    if not verify_due(round_num, max(_verified(stores, at.hop), default=None)):
        return
    try:
        await verify_candidate(stores=stores, at=at, candidate_id=winner_id, samples=None, strategy="random", seed=seed)
    except (DiagnosticError, BankedSearchPointError) as exc:
        # No round may name the winner here, so its id is its label.
        refused = _verify_pass(ArmName(key=ArmKey(winner_id), round=round_num, label=winner_id), seed=seed)
        file_graded(refused, None, ReadingState.MEMBER_UNSCOREABLE, refusal=str(exc))


async def measure_noise_floor(session: Session, origin_sp: JobSearchPoint, k: int) -> PassGradedRecord:
    """Round 0's origin re-scored *k* times fresh on the rows it recorded, one pass on the run's
    ledger; a band it cannot read files the pass unread, never stopping the run."""
    stores = session.store
    round_file = stores.campaigns.standing_rounds(session.hop, moment=None).rounds[0]
    origin = round_file.origin
    recorded_cells = round_file.cells[round_file.election.ended_on]
    sample_keys = {key for key, _, _ in recorded_cells}
    scoring_set = [s for s in session.bank.samples if s.key in sample_keys]
    evaluator = session.evaluator_setup.evaluator
    kept = {s.key for s in scoring_set}
    # Re-folded on exactly the rows the band re-scores, never round 0's whole fold (bl3.B2).
    recorded = own_level(walked_rows(stores, [c for c in recorded_cells if c[0] in kept], evaluator).standing())
    arm = ArmName(key=ArmKey(origin.individual.id), round=0, label=origin.label)
    cells: list[WalkedCell] = []
    composites: list[float] = []
    fitnesses: list[float] = []
    kind = MeasurementRole.NOISE_FLOOR
    with one_pass(session, kind, arm, origin.individual.pass_arm, origin_sp, scoring_set, times=k) as one:
        for _ in range(k):
            walk = (await one.drive()).only
            cells += walk.sheet.addresses()
            fitness, composite = walk.scores.value("fitness"), walk.scores.value("composite")
            if walk.stopped is None and fitness is not None and composite is not None:
                composites.append(composite)
                fitnesses.append(fitness)
        # The run-to-run spread of k replicates of one prompt: replicates that all agree read `constant_band`.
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
                    unit=evaluator.role("composite").unit,
                    form="level",
                ),
                fresh_fitness=Estimate.unbanded(
                    sum(fitnesses) / len(fitnesses), n=len(fitnesses), unit=evaluator.role("fitness").unit
                ),
                recorded=recorded,
            )
        )
        return file_graded(
            NoiseFloorPass(
                arm=arm,
                sp_hash=one.enter.sp_hash,
                cells=cells,
                sample_keys=[s.key for s in scoring_set],
                stop=None,
                evaluator_id=evaluator.id,
            ),
            reading,
            ReadingState.MEMBER_UNSCOREABLE if reading is None else ReadingState.READ,
            refusal=(
                f"{len(composites)} of {k} replicates and {'no' if recorded.composite is None else 'a'} recorded "
                "composite read on its rows: a band would describe the outage, not the backend."
            )
            if reading is None and not cells
            else None,
        )


def refuse_unverifiable(stores: Stores, at: CampaignCycle) -> None:
    """An asked verify is admitted exactly where the served answer says so (`CycleEntryFacts.verify`), read before its
    own pass holds the cycle; the loop's own verify runs under the loop's hold and asks nothing."""
    if (refusal := cycle_verify(stores, at).refusal) is not None:
        raise DiagnosticError(PASS_REFUSAL_INFO[refusal])
