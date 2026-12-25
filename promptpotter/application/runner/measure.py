"""The round's MEASURE phase: its population walked on the round's cells beside the adopted pick's
re-read, and after the election the line topped up and read on the origin panel (`measure_overlap`).

Why the origin panel is fixed at C0 rather than re-chosen: ``domain/origin_panel.py::origin_panel``."""

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.bench.node_context import BenchContext, measure_reference
from promptpotter.application.optimizer_contract import MeasuredRound, Proposals, ReadArm, RoundSamples
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.run_stop import budget_cut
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
    is_leader_eligible,
    walked_short,
)
from promptpotter.domain.bank import Sample
from promptpotter.domain.fitness_fold import arm_folds
from promptpotter.domain.origin_panel import OverlapReading, PanelTrigger, TriggeredReading, origin_panel, panel_trigger
from promptpotter.domain.paired_reading import ArmKey, CellSetName, PairedReading, ReadingState, UnreadState
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.round import InRunCells, Round
from promptpotter.domain.run_standing import LineStep, best_line, walked_position
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell, WalkedCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import append_record
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import Eliminator
    from promptpotter.application.optimizer_manifest import RoundPlan
    from promptpotter.application.scoring.race_protocol import RoundRace


def round_origin_panel(ctx: RoundContext, scoring_pool: list[Sample]) -> list[int]:
    """Fixed before the round's election, so its own pick joins the line's cells from the next."""
    cycle = ctx.cycle
    position_of = cycle.session.bank.position_of
    ordered = sorted(best_line(cycle.rounds), key=lambda s: s.arm.round)
    held = cycle.in_run_cells
    # The origin's OWN round, never every cell read since: a later re-score would move the exam.
    origin_round = next(rr for rr in cycle.rounds if rr.round == ordered[0].arm.round)
    size = cycle.config.origin_panel_cells
    return origin_panel(
        _slots(origin_round.results, position_of),
        line_cells=set[int]().union(*(set(_slots(_report_rows(s, held), position_of)) for s in ordered[1:])),
        poolable={s.id for s in scoring_pool},
        benchmark_of={s.id: s.measured_dataset for s in scoring_pool},
        size=ctx.optimizer.round_cells(len(scoring_pool)) if size is None else size,
    )


async def measure_overlap(ctx: RoundContext, scoring_pool: list[Sample]) -> tuple[OverlapReading, StopLoop | None]:
    """After the election, one `overlap` pass buys each line member (C0 and every pick) the panel cells
    no walk of it filed, so every pick reads over C0 on the WHOLE panel. No election, crown or stop reads
    the reading; the cells it bought are the member's own, which a later round's walks reuse as they reuse
    any banked cell. A kept budget cut reads `pass_stopped` and is handed back; an arm off the line buys
    nothing and reads where its walks hold the whole panel, else `pass_stopped`."""
    cycle = ctx.cycle
    session = cycle.session
    panel = round_origin_panel(ctx, scoring_pool)
    pairs = cycle.pairs
    by_slot = {int(s.id): s for s in scoring_pool}
    # The line INCLUDING this round, which may have made its own result the new best.
    ordered = sorted(best_line(cycle.rounds), key=lambda s: s.arm.round)
    on_line = {s.opt_sp.id for s in ordered}
    fired = [
        (step, trigger)
        for step, trigger in panel_triggers(cycle.rounds, cycle.config.optimization.elimination_n_min)
        if step.opt_sp.id not in on_line
    ]

    def rows(step: LineStep, topped: Mapping[str, CellSheet]) -> CellSheet:
        return _report_rows(step, cycle.in_run_cells).filled_from(topped.get(step.opt_sp.id, NO_CELLS))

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
        positions=tuple(panel),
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


def _report_rows(step: LineStep, held: InRunCells) -> CellSheet:
    return held.sheet(step.opt_sp.id)


def _slots(rows: CellSheet, position_of: Mapping[str, int]) -> list[int]:
    """By bank slot, in the order the rows were walked: the panel is served as the sample ids the
    operator selects on."""
    return list(dict.fromkeys(position_of[cell.key] for cell in rows if rows.scored(cell)))


async def measure_population(
    ctx: RoundContext, population: Proposals, eliminator: Eliminator | None, race: RoundRace | None, plan: RoundPlan
) -> MeasuredRound:
    cycle, selector, role = ctx.cycle, plan.selector, plan.reference.role
    panel = ctx.panel
    arms, rows, cut, caught = await _walk_population(ctx, population, eliminator, race)
    # Clamped so a tiny dataset stays electable.
    coverage_floor = min(cycle.config.optimization.elimination_n_min, len(panel.cells))
    seat = BenchContext(ctx, selector)

    def readable(key: ArmKey, adopted: CellSheet) -> bool:
        answered = {cell.key for cell in adopted.scoreable}
        return selector.covered(ctx.optimizer, rows[key], answered) >= coverage_floor

    # The REPLICATION cohort, deliberately the looser predicate: the election admits on `is_electable`.
    scored = [key for key, arm in arms.items() if is_leader_eligible(arm)]
    cells = selector.adopted_cells(seat, panel, rows)
    if cut is not None:
        # The spent budget buys the adopted no cell: it is read where the archive already holds it.
        held = reread_cells(cycle.adopted_point, cells, cycle.session, kind=role)
        on_disk = held.by_key()
        cells = [sample for sample in cells if sample.key in on_disk]
        # Nothing the cut left can be elected, so the round is unwound as an unkept cut is.
        if not cells or not any(readable(key, held) for key in rows):
            raise cut
    adopted = await measure_reference(ctx, cycle.adopted.individual, cycle.adopted_point, cells, role=role)
    if adopted.key not in arms and caught.get(adopted.key):
        # The cells its race caught the adopted up on are its round reading's rows, as an arm's are.
        adopted = _walked_arms(ctx)[adopted.key]
    # A second reference, walked where the adopted's is: the parent the line moved to uncrowned. A cut buys it none.
    parent = None
    if cut is None and selector.pools_parent(ctx.optimizer) and cycle.parent.id not in (adopted.key, *arms):
        parent = await measure_reference(ctx, cycle.parent, cycle.parent_point, cells, role=MeasurementRole.PROPOSER)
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
    ctx: RoundContext, population: Proposals, eliminator: Eliminator | None, race: RoundRace | None
) -> tuple[dict[ArmKey, Concluded], dict[ArmKey, CellSheet], StopLoop | None, Mapping[ArmKey, Sequence[GradedCell]]]:
    cycle = ctx.cycle
    round_num = ctx.round_num
    panel = ctx.panel
    proposed = population.arms(round_num, ctx.labels_held)
    concluded: dict[ArmKey, Concluded] = {}

    labels = {key: arm.label for key, arm in proposed.items()}
    order = [int(s.id) for s in panel.order]
    sps = {key: cycle.points.job(arm.individual) for key, arm in proposed.items()}
    session = cycle.session
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    walks = {key: standing.walk(round_num, key) for key in proposed}
    catch_ups: CatchUps | None = None
    if eliminator is not None and race is not None:
        if (adopted := ArmKey(cycle.adopted.individual.id)) not in proposed:
            # Announced before the walks, so its catch-up is its arm's pass, which its read continues.
            at = walked_position(cycle.rounds, adopted)
            state = Proposed(
                role=MeasurementRole.ADOPTED, position=at, individual=cycle.adopted.individual, built_from=[]
            )
            append_record(ArmRecord(round=round_num, arm=adopted, state=state, fold=None))
        catch_ups = CatchUps(
            race,
            {
                adopted: PriorPass(
                    cycle.adopted_point,
                    cycle.adopted.individual.pass_arm,
                    MeasurementRole.ADOPTED,
                    standing.walk(round_num, adopted),
                )
            }
            | {
                key: PriorPass(sp, proposed[key].individual.pass_arm, MeasurementRole.PANEL, walks[key])
                for key, sp in sps.items()
            },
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
        for key, arm in proposed.items()
    }
    openings = {
        key: _arm_opening(arm, sps[key], panel, walks[key], standing.skip_at(round_num, key, walks[key]))
        for key, arm in proposed.items()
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
    caught = driven.caught
    cut = None if driven.stop is None else budget_cut(driven.stop)
    if driven.stop is not None and cut is None:
        raise driven.stop
    # An arm's round reading is what its lines file, the cells its race caught it up on included,
    # so the race and the election read one sheet.
    walked = _walked_arms(ctx)
    ranked = [key for key in proposed if key in concluded]
    return ({key: concluded[key] for key in ranked}, {key: walked[key].rows for key in ranked}, cut, caught)


def _walked_arms(ctx: RoundContext, elected: Mapping[ArmKey, CellSheet] | None = None) -> dict[ArmKey, ReadArm]:
    """Each arm the round walked, every read of it and each cell its race caught it up on, as its
    lines file them, read off the archive (a line holds a cell's address, never every fact an
    evaluator reads) by the evaluator that reads the round. An arm the election read off the *elected* rows is read
    without the replies those lacked."""
    session = ctx.cycle.session
    evaluator, stores = session.evaluator_setup.evaluator, session.store
    standing = stores.campaigns.standing_rounds(session.hop, moment=None)
    lacked = {key: sheet.unanswered() for key, sheet in (elected or {}).items()}
    return {
        key: ReadArm(key, state, walked_rows(stores, arm.rows.addresses(), evaluator, lacked.get(key, ())))
        for (rnd, key), arm in standing.arms.items()
        if rnd == ctx.round_num and isinstance(state := arm.state, Cut | Measured)
    }


def _arm_opening(
    arm: Proposed, sp: JobSearchPoint, panel: RoundSamples, walk: int, skip_at: int | None
) -> WalkOpening | None:
    if arm.invalid:
        return None
    # Handed to the driver rather than bound here, so no re-entrant asker inherits it.
    return WalkOpening(sp, panel.order, arm.individual.pass_arm, skip_at, walk)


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
