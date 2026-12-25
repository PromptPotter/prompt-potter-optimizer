"""The round's MEASURE phase: its population walked on the round's cells beside the adopted pick's
re-read, and after the election the line topped up and read on the origin panel (`measure_overlap`).

Why the origin panel is fixed at C0 rather than re-chosen: ``domain/origin_panel.py::origin_panel``."""

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.bench.node_context import BenchContext, measure_reference
from promptpotter.application.optimizer_contract import DrawSize, MeasuredRound, Proposals, ReadArm, RoundSamples
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.run_stop import RUN_STOPS, budget_cut
from promptpotter.application.scoring.arm_states import conclude, cut_invalid, measuring
from promptpotter.application.scoring.closed_rounds import walked_rows
from promptpotter.application.scoring.paired import MemberRows, fresh_cells
from promptpotter.application.scoring.search_point_scorer import drive_pass, reread_cells
from promptpotter.application.scoring.turns import CatchUps, PriorPass, Turn
from promptpotter.application.scoring.walk import SCORING_ERROR_ABORT, Walk, WalkOpening, filed_entry
from promptpotter.domain.arms import (
    Concluded,
    Cut,
    Measured,
    Measuring,
    Proposed,
    arm_name,
    is_electable,
    leaves_reading,
    walked_short,
)
from promptpotter.domain.bank import Sample
from promptpotter.domain.fitness_fold import arm_folds
from promptpotter.domain.origin_panel import OverlapReading, PanelTrigger, TriggeredReading, origin_panel, panel_trigger
from promptpotter.domain.paired_reading import ArmKey, CellSetName, PairedReading, ReadingState, UnreadState
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.round import Round
from promptpotter.domain.run_standing import LineStep, best_line, walked_position
from promptpotter.domain.scoring import NO_CELLS, CellSheet, WalkedCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import append_record
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import Eliminator
    from promptpotter.application.optimizer_manifest import RoundPlan
    from promptpotter.application.scoring.race_protocol import RoundRace


def line_origin_panel(ctx: RoundContext, scoring_pool: list[Sample]) -> tuple[int, ...]:
    """The panel the origin's round filed; where it filed none, it is cut from the cells that round scored."""
    origin = ctx.cycle.rounds[0]
    if filed := origin.origin_panel.positions:
        return filed
    by_key = {s.key: s for s in scoring_pool}
    return origin_panel(
        [by_key[key] for key in dict.fromkeys(cell.key for cell in origin.results if origin.results.scored(cell))],
        size=ctx.cycle.config.origin_panel_cells,
    )


async def measure_overlap(ctx: RoundContext, scoring_pool: list[Sample]) -> tuple[OverlapReading, StopLoop | None]:
    """After the election, one `overlap` pass buys each line member (C0 and every pick) the panel cells
    no walk of it filed, so every pick reads over C0 on the WHOLE panel. No election, crown or stop reads
    the reading; the cells it bought are the member's own, which a later round's walks reuse as they reuse
    any banked cell. A kept budget cut reads `pass_stopped` and is handed back; an arm off the line buys
    nothing and reads where its walks hold the whole panel, else `pass_stopped`. Off (`origin_panel_cells`
    0), it buys and reads nothing."""
    cycle = ctx.cycle
    # The line INCLUDING this round, which may have made its own result the new best.
    ordered = sorted(best_line(cycle.rounds), key=lambda s: s.arm.round)
    if not cycle.config.origin_panel_cells:
        same = len(ordered) == 1
        return OverlapReading.unpaired(ReadingState.SAME_INDIVIDUAL if same else ReadingState.NOT_HELD), None
    session = cycle.session
    panel = line_origin_panel(ctx, scoring_pool)
    pairs = cycle.pairs
    by_slot = {int(s.id): s for s in scoring_pool}
    on_line = {s.opt_sp.id for s in ordered}
    fired = [
        (step, trigger)
        for step, trigger in panel_triggers(cycle.rounds, cycle.config.optimization.elimination_n_min)
        if step.opt_sp.id not in on_line
    ]

    def rows(step: LineStep, topped: Mapping[str, CellSheet]) -> CellSheet:
        return cycle.in_run_cells.sheet(step.opt_sp.id).filled_from(topped.get(step.opt_sp.id, NO_CELLS))

    def short(step: LineStep, topped: Mapping[str, CellSheet]) -> list[Sample]:
        held = rows(step, topped).by_key()
        return [by_slot[sid] for sid in panel if by_slot[sid].key not in held]

    held = _topped_up(cycle)
    owed = {
        ArmKey(step.opt_sp.id): WalkOpening(cycle.points.job(step.opt_sp), gaps, step.opt_sp.pass_arm)
        for step in ordered
        if (gaps := short(step, held))
    }
    bought: dict[str, int] = {}
    cut = None
    if owed:
        driven = await drive_pass(owed, session, kind=MeasurementRole.OVERLAP)
        if driven.stop is not None and (cut := budget_cut(driven.stop)) is None:
            raise driven.stop
        bought = {key: fresh_cells(walk.sheet) for key, walk in driven.walks.items() if walk is not None}
    topped = _topped_up(cycle)

    def read(a: LineStep, b: LineStep, unread: UnreadState | None) -> PairedReading:
        def member(step: LineStep) -> MemberRows:
            return pairs.member(
                ArmKey(step.opt_sp.id),
                rows(step, topped),
                name=step.arm,
                # A fold over every pass report scope may see, so no one pass names it.
                role=None,
                cut=bool(short(step, topped)),
                report=bought.get(step.opt_sp.id, 0),
            )

        return pairs.read(
            member(a),
            member(b),
            cell_set=CellSetName.ORIGIN_PANEL,
            cells=[by_slot[sid].key for sid in panel],
            measurands=pairs.measurands,
            unread=unread,
        )

    stopped: UnreadState | None = (
        ReadingState.NOT_HELD
        if not panel
        else ReadingState.PASS_STOPPED
        if any(short(step, topped) for step in ordered)
        else None
    )

    def off_line(step: LineStep) -> UnreadState | None:
        return stopped or (ReadingState.PASS_STOPPED if short(step, topped) else None)

    c0, *picks = ordered
    readings = [read(c0, pick, stopped) for pick in picks]
    reading = OverlapReading(
        positions=panel,
        lead=readings[-1] if readings else read(c0, c0, ReadingState.SAME_INDIVIDUAL),
        earlier=tuple(readings[:-1]),
        triggered=tuple(
            TriggeredReading(trigger=trigger, reading=read(c0, step, off_line(step))) for step, trigger in fired
        ),
    )
    return reading, cut


def _topped_up(cycle: Cycle) -> dict[str, CellSheet]:
    """Each individual's overlap passes on the line's ledger, graded by the evaluator that reads the round."""
    session = cycle.session
    walked: dict[str, list[WalkedCell]] = {}
    for (_, individual_id, role), sheet in cycle.closes.passes.items():
        if role is MeasurementRole.OVERLAP:
            walked.setdefault(individual_id, []).extend(sheet.addresses())
    return {
        individual_id: walked_rows(session.store, cells, session.evaluator_setup.evaluator).standing()
        for individual_id, cells in walked.items()
    }


def panel_triggers(rounds: Sequence[Round], n_min: int) -> list[tuple[LineStep, PanelTrigger]]:
    """Every arm of the cycle walked to its draw's end a trigger fired for, by first walk."""
    fired: dict[str, tuple[LineStep, PanelTrigger]] = {}
    for rr in rounds:
        for key, arm in rr.arms.items():
            trigger = panel_trigger(arm, rr.rows(key), n_min)
            if trigger is not None and arm.individual.id not in fired:
                step = LineStep(arm=arm_name(key, arm, rr.round), opt_sp=arm.individual)
                fired[arm.individual.id] = (step, trigger)
    return list(fired.values())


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
    # A second reference, walked where the adopted's is: the parent the line moved to uncrowned. A cut buys it none.
    parent = None
    if cut is None:
        try:
            adopted = adopted or await measure_reference(
                ctx, cycle.adopted.individual, cycle.adopted_point, cells, role=role
            )
            if selector.pools_parent(ctx.optimizer) and cycle.parent.id not in (adopted.key, *arms):
                parent = await measure_reference(
                    ctx, cycle.parent, cycle.parent_point, cells, role=MeasurementRole.PROPOSER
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
    if parent is not None:
        readings[parent.key] = pairs.over_reference(against, member(parent))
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

    raced_rows = {**rows, adopted.key: adopted.rows}
    walked = _walked_arms(ctx, raced_rows if parent is None else raced_rows | {parent.key: parent.rows})
    filed = {key: walked[key] for key in arms} | {key: read for key, read in walked.items() if key not in arms}
    return MeasuredRound(
        arms=arms,
        rows=rows,
        adopted=adopted,
        parent=parent,
        filed=filed,
        folds=arm_folds(
            {key: read.state for key, read in filed.items()},
            {key: read.rows for key, read in filed.items()},
            cycle.session.bound_resolution.chain,
        ),
        vs_reference=readings,
        electable=electable,
        coverage_floor=coverage_floor,
        cut=cut,
        raced=raced_rows,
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
    walks = {key: standing.walk(round_num, key) for key in walking}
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
        key: _arm_opening(arm, sps[key], panel, walks[key], standing.skip_at(round_num, key, walks[key]))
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


def _walked_arms(ctx: RoundContext, elected: Mapping[ArmKey, CellSheet] | None = None) -> dict[ArmKey, ReadArm]:
    """Each arm the round walked, every read of it and each cell its race caught it up on, as its
    lines file them, read off the archive (a line holds a cell's address, never every fact an
    evaluator reads) by the evaluator that reads the round, a part awaiting a grader's reply in the words its line
    holds. An arm the election read off the *elected* rows is read without the replies those lacked."""
    session = ctx.cycle.session
    evaluator, stores = session.evaluator_setup.evaluator, session.store
    standing = stores.campaigns.standing_rounds(session.hop, moment=None)
    lacked = {key: sheet.unanswered() for key, sheet in (elected or {}).items()}
    return {
        key: ReadArm(
            key, state, walked_rows(stores, arm.rows.addresses(), evaluator, lacked.get(key, ())).said_by(arm.rows)
        )
        for (rnd, key), arm in standing.arms.items()
        if rnd == ctx.round_num and isinstance(state := arm.state, Cut | Measured)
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
    elimination = race.judge(signal, key, labels) if race is not None else None
    # Every cell taken, or locked in, so a later arm races the leader, caught up where it stopped;
    # never a walk the gateway gave up on, whose rows are synthetic.
    gave_up = signal is not None and signal.check_name == SCORING_ERROR_ABORT
    locked = signal is not None and signal.outcome == "locked_in"
    if race is not None and (walk.stopped is None or locked) and not gave_up:
        race.admit(key, walk.sheet.cells)
    return conclude(arm, walk, round_num=ctx.round_num, elimination=elimination)
