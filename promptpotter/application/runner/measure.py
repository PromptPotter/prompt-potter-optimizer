"""The round's MEASURE phase: its population walked on the round's cells beside the adopted pick's
re-read, and after the election each arm that could lead it asked its own targets (`measure_targets`)."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.bench.node_context import BenchContext, measure_reference
from promptpotter.application.optimizer_contract import DrawSize, MeasuredRound, Proposals, ReadArm, RoundSamples
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.run_stop import RUN_STOPS, budget_cut
from promptpotter.application.scoring.arm_states import conclude, cut_invalid, measuring
from promptpotter.application.scoring.closed_rounds import walked_rows
from promptpotter.application.scoring.paired import MemberRows
from promptpotter.application.scoring.search_point_scorer import drive_pass, reread_cells
from promptpotter.application.scoring.turns import CatchUps, PriorPass, Turn
from promptpotter.application.scoring.walk import Walk, WalkOpening, filed_entry
from promptpotter.domain.arms import (
    Concluded,
    Cut,
    Measured,
    Measuring,
    Proposed,
    arm_name,
    is_electable,
    is_leader_eligible,
    leaves_reading,
    walked_short,
)
from promptpotter.domain.campaign_config import RunGoal
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.failures import RunHealthStop
from promptpotter.domain.fitness_fold import arm_folds
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.round import Round, TargetsReading
from promptpotter.domain.run_standing import walked_position
from promptpotter.domain.scoring import NO_CELLS, CellSheet
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.domain.validators import StopSignal
from promptpotter.infrastructure.ledger import append_record
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import Eliminator
    from promptpotter.application.optimizer_manifest import RoundPlan
    from promptpotter.application.scoring.race_protocol import RoundRace


# Rows an arm is asked past the ones its walk holds: an edit answers a mechanism, and two rows show one. An edit may
# name every row its parent missed, and each is a bought answer.
TARGETS_ASKED = 2


async def measure_targets(cycle: Cycle, elected: Round) -> tuple[dict[ArmKey, TargetsReading], StopLoop | None]:
    """After *elected*'s election, one `targets` pass asks each arm no cut kept from leading, and not asked yet,
    `TARGETS_ASKED` of the rows its edit was written for that its walk does not hold, first named first: whether the
    edit does what it was meant to, never how good it is. A spent budget cuts the pass, and is handed back."""
    by_slot = {int(s.id): s for s in cycle.session.drawn.search}
    aimed = {
        key: rows
        for key in elected.election.electable
        if key not in elected.on_targets
        and is_leader_eligible(arm := elected.arms[key])
        and (rows := arm.individual.lineage.targets_rows)
    }
    owed: dict[ArmKey, WalkOpening] = {}
    for key, rows in aimed.items():
        held, individual = elected.rows(key).by_key(), elected.arms[key].individual
        if gaps := [by_slot[row] for row in rows if by_slot[row].key not in held]:
            owed[key] = WalkOpening(cycle.points.job(individual), gaps[:TARGETS_ASKED], individual.pass_arm)
    walks, cut = {}, None
    if owed:
        driven = await drive_pass(owed, cycle.session, kind=MeasurementRole.TARGETS)
        if driven.stop is not None and (cut := budget_cut(driven.stop)) is None:
            raise driven.stop
        walks = driven.walks
    readings: dict[ArmKey, TargetsReading] = {}
    for key, rows in aimed.items():
        walk = walks.get(key)
        hits = elected.rows(key).filled_from(NO_CELLS if walk is None else walk.sheet).column("hit")
        answered = {row: hit for row in rows if (hit := hits.get(by_slot[row].key)) is not None}
        readings[key] = TargetsReading(
            right=[row for row, hit in answered.items() if hit], wrong=[row for row, hit in answered.items() if not hit]
        )
    return readings, cut


async def measure_population(
    ctx: RoundContext, population: Proposals, eliminator: Eliminator | None, race: RoundRace | None, plan: RoundPlan
) -> MeasuredRound:
    cycle, selector, role = ctx.cycle, plan.selector, plan.reference.role
    panel = ctx.panel
    size = DrawSize(len(panel.cells), panel.block_size)
    # It races where its reading is the whole draw anyway, so the field holds it at no cell more.
    races = race is not None and race.races_adopted and selector.adopted_read(size) == size.cells
    arms, rows, cut = await _walk_population(ctx, population, race, races_adopted=races)
    # Clamped so a tiny dataset stays electable.
    coverage_floor = min(cycle.config.optimization.elimination_n_min, len(panel.cells))
    seat = BenchContext(ctx, selector)

    def readable(key: ArmKey, adopted: CellSheet) -> bool:
        answered = {cell.key for cell in adopted.scoreable}
        return selector.covered(ctx.optimizer, rows[key], answered) >= coverage_floor

    # The REPLICATION cohort, deliberately the looser predicate: the election admits on `is_electable`.
    scored = [key for key, arm in arms.items() if leaves_reading(arm)]
    cells = selector.adopted_cells(seat, panel, rows)
    # Raced, its walk is its round reading, cut or whole.
    adopted = _walked_arms(ctx).get(ArmKey(cycle.adopted.individual.id)) if races else None
    if cut is None:
        try:
            adopted = adopted or await measure_reference(
                ctx, cycle.adopted.individual, cycle.adopted_point, cells, role=role
            )
        except RUN_STOPS as stop:
            # Spent past its last arm, the round closes on what was measured, as a cut inside the arms' walks does.
            if (cut := budget_cut(stop)) is None:
                raise
    if cut is not None:
        # The spent budget buys the adopted no cell: unraced, it is read where the archive already holds it.
        held = reread_cells(cycle.adopted_point, cells, cycle.session, kind=role) if adopted is None else adopted.rows
        on_disk = held.by_key()
        cells = [sample for sample in cells if sample.key in on_disk]
        # Nothing the cut left can be elected, so the round is unwound as an unkept cut is.
        if not cells or not any(readable(key, held) for key in rows):
            raise cut
    adopted = adopted or await measure_reference(ctx, cycle.adopted.individual, cycle.adopted_point, cells, role=role)
    # Never in a `finally`: an unwound round did not score.
    run_control().spend_sample_lookahead()
    # The shared anchor's single-draw noise is correlated across arms, so it favours none.
    pairs = cycle.pairs
    # A re-read individual is named by this round's slot, never the one it was first walked in.
    names = {key: arm_name(key, arm, rr.round) for rr in cycle.rounds for key, arm in rr.arms.items()} | {
        key: arm_name(key, arm, ctx.round_num) for key, arm in arms.items()
    }

    def member(read: ReadArm) -> MemberRows:
        return pairs.member(
            read.key, read.rows, name=names.get(read.key), role=read.state.role, cut=walked_short(read.state)
        )

    against = member(adopted)
    readings = {key: pairs.over_reference(against, member(ReadArm(key, arm, rows[key]))) for key, arm in arms.items()}
    rejects = eliminator is not None and eliminator.stop_disqualifies
    electable: list[ArmKey] = []
    for key in scored:
        arm = arms[key]
        # A collapsed arm is read above and still refused entry — it keeps its reading.
        if not is_electable(arm, rows[key].cells, adopted.rows):
            continue
        if rejects and isinstance(arm, Cut) and arm.kind == "eliminated":
            continue
        # An arm the selector cannot read for a reason other than elimination: an operator skip.
        if not readable(key, adopted.rows):
            continue
        electable.append(key)

    walked = _walked_arms(ctx)
    filed = {key: walked[key] for key in arms} | {key: read for key, read in walked.items() if key not in arms}
    # An L4 cell is a whole inner run: its price is part of its score, never a wish beside it.
    goal = None if cycle.session.backend_client.connector.self_optimization else RunGoal.of(cycle.config)
    return MeasuredRound(
        arms=arms,
        rows=rows,
        adopted=adopted,
        filed=filed,
        folds=arm_folds(
            {key: read.state for key, read in filed.items()},
            {key: read.rows for key, read in filed.items()},
            cycle.session.bound_resolution.chain,
        ),
        vs_reference=readings,
        electable=electable,
        elects_on=cycle.session.optimizer.elects_on(cycle.config),
        wish=None if goal is None else goal.wish,
        taken={
            key: took
            for key in electable
            if goal is not None and (took := goal.taken(rows[key], adopted.rows)) is not None
        },
        coverage_floor=coverage_floor,
        cut=cut,
        pairs=pairs,
    )


async def _walk_population(
    ctx: RoundContext, population: Proposals, race: RoundRace | None, *, races_adopted: bool
) -> tuple[dict[ArmKey, Concluded], dict[ArmKey, CellSheet], StopLoop | None]:
    """The proposed arms walked, the adopted last among them where it races and is not one of them already."""
    cycle = ctx.cycle
    round_num = ctx.round_num
    panel = ctx.panel
    proposed = population.arms(round_num, ctx.labels_held)
    concluded: dict[ArmKey, Concluded] = {}

    labels = {key: arm.label for key, arm in proposed.items()}
    order = [int(s.id) for s in panel.order]
    sps = {key: cycle.points.job(arm.individual) for key, arm in proposed.items()}
    walking = dict(proposed)
    if race is not None and (adopted := ArmKey(cycle.adopted.individual.id)) not in proposed:
        at, individual = walked_position(cycle.rounds, adopted), cycle.adopted.individual
        # Announced as the proposed arms are, whether it walks here or is read after them.
        bar = Proposed(role=MeasurementRole.ADOPTED, position=at, individual=individual, built_from=[])
        append_record(ArmRecord(round=round_num, arm=adopted, state=bar, fold=None))
        if races_adopted:
            walking[adopted] = bar
            sps[adopted] = cycle.adopted_point
    session = cycle.session
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    walks, skipped = {key: standing.walk(round_num, key) for key in walking}, standing.at(round_num).skipped
    catch_ups = None
    if race is not None:
        catch_ups = CatchUps(
            race,
            {key: PriorPass(sps[key], arm.individual.pass_arm, arm.role, walks[key]) for key, arm in walking.items()},
        )
    states = {
        key: measuring(
            arm,
            sps[key],
            filed_entry(sps[key], cycle.session),
            walk=walks[key],
            expected=len({*standing.asked(round_num, key), *order}),
            sample_order=order,
        )
        for key, arm in walking.items()
    }
    openings = {
        key: _arm_opening(arm, sps[key], panel, walks[key], skipped.get((key, walks[key])))
        for key, arm in walking.items()
    }

    def on_turn(key: ArmKey, turn: Turn) -> None:
        states[key] = states[key].model_copy(
            update={
                # The rows its race chose, which the readout heads.
                "sample_order": order if turn.order is None else [int(s.id) for s in turn.order],
                "n_priors": race.n_priors if race is not None else 0,
                "block": None
                if turn.block is None
                else {
                    "n": turn.block + 1,
                    "of": -(-len(order) // panel.block_size),
                    "size": panel.block_size,
                    "racing": turn.racing,
                },
            }
        )
        append_record(ArmRecord(round=round_num, arm=key, state=states[key], fold=None))

    def on_decided(key: ArmKey, walk: Walk | None) -> None:
        concluded[key] = arm = _conclude_arm(ctx, states[key], walk, key, race, labels)
        append_record(ArmRecord(round=round_num, arm=key, state=arm, fold=None))

    driven = await drive_pass(
        openings,
        session,
        kind=MeasurementRole.PANEL,
        catch_ups=catch_ups,
        race=race,
        on_turn=on_turn,
        on_decided=on_decided,
    )
    cut = None if driven.stop is None else budget_cut(driven.stop)
    if driven.stop is not None and cut is None:
        raise driven.stop
    # An arm's round reading is what its lines file, the cells its race caught it up on included,
    # so the race and the election read one sheet.
    walked = _walked_arms(ctx)
    ranked = [key for key in proposed if key in concluded]
    return {key: concluded[key] for key in ranked}, {key: walked[key].rows for key in ranked}, cut


def _walked_arms(ctx: RoundContext) -> dict[ArmKey, ReadArm]:
    """Each arm the round walked, every read of it and each cell its race caught it up on, as its
    lines file them, read off the archive (a line holds a cell's address, never every fact an
    evaluator reads) by the evaluator that reads the round."""
    session = ctx.cycle.session
    evaluator, stores = session.evaluator, session.store
    standing = stores.campaigns.standing_rounds(session.hop, moment=None)
    return {
        key: ReadArm(key, state, walked_rows(stores, arm.rows.addresses(), evaluator))
        for key, arm in standing.at(ctx.round_num).arms.items()
        if isinstance(state := arm.state, Cut | Measured)
    }


def _arm_opening(
    arm: Proposed, sp: JobSearchPoint, panel: RoundSamples, walk: int, skip_at: int | None
) -> WalkOpening | None:
    if arm.invalid:
        return None
    # Handed to the driver rather than bound here, so no re-entrant asker inherits it.
    return WalkOpening(sp, panel.order, arm.individual.pass_arm, skip_at, walk, role=arm.role)


def _conclude_arm(
    ctx: RoundContext,
    arm: Measuring,
    walk: Walk | None,
    key: ArmKey,
    race: RoundRace | None,
    labels: Mapping[ArmKey, str],
) -> Concluded:
    if walk is None:
        return cut_invalid(arm)

    signal = walk.signal
    stop = signal if isinstance(signal, StopSignal) else None
    elimination = race.judge(stop, key, labels) if race is not None else None
    # Every cell taken, or locked in, so a later arm races the leader, caught up where it stopped;
    # never a walk the gateway gave up on, whose rows are synthetic.
    gave_up = isinstance(signal, RunHealthStop) and signal.aborted
    locked = stop is not None and stop.outcome == "locked_in"
    if race is not None and (walk.stopped is None or locked) and not gave_up:
        race.admit(key, walk.sheet.cells)
    return conclude(arm, walk, round_num=ctx.round_num, elimination=elimination)
