"""The round's MEASURE phase: its population walked on the round's cells, and the origin
panel's overlap measured beside it (`measure_overlap`).

Why the origin panel is fixed at C0 rather than re-chosen: ``domain/origin_panel.py::origin_panel``."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from typing import TYPE_CHECKING

from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.bench.node_context import (
    BenchContext,
    measure_as_parent,
)
from promptpotter.application.optimizer_contract import (
    MeasuredRound,
    Proposals,
    ReadArm,
    RoundSamples,
)
from promptpotter.application.origin import lock_criterion
from promptpotter.application.scoring.arm_states import (
    conclude,
    cut_invalid,
    cut_past_draw,
    measuring,
)
from promptpotter.application.scoring.closed_rounds import walked_rows
from promptpotter.application.scoring.paired import (
    MemberRows,
    RoundPairs,
    fresh_cells,
    grade_measurands,
    read_pair,
)
from promptpotter.application.scoring.search_point_scorer import drive_pass, reread_cells
from promptpotter.application.scoring.turns import CatchUps, Turn
from promptpotter.application.scoring.walk import (
    SCORING_ERROR_ABORT,
    Walk,
    WalkOpening,
    filed_entry,
)
from promptpotter.domain.arms import (
    Concluded,
    Cut,
    Elimination,
    Measured,
    Measuring,
    Proposed,
    arm_name,
    is_electable,
    is_leader_eligible,
    walked_short,
)
from promptpotter.domain.bank import Sample
from promptpotter.domain.cell_fold import measured_cells
from promptpotter.domain.fitness_fold import arm_folds
from promptpotter.domain.origin_panel import (
    OverlapReading,
    PanelTrigger,
    TriggeredReading,
    origin_panel,
    panel_trigger,
)
from promptpotter.domain.paired_reading import (
    ArmKey,
    CellSetName,
    MemberAddress,
    PairedReading,
    ReadingState,
    UnreadState,
)
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.round import InRunCells, Round
from promptpotter.domain.run_standing import (
    LineStep,
    best_line,
    walked_position,
)
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import append_record
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import Eliminator
    from promptpotter.application.optimizer_manifest import RoundPlan
    from promptpotter.application.scoring.race_protocol import Decider, RoundRace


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
        line_cells=set[int]().union(
            *(set(_slots(_report_rows(s, held), position_of)) for s in ordered[1:])
        ),
        poolable={s.id for s in scoring_pool},
        benchmark_of={s.id: s.measured_dataset for s in scoring_pool},
        size=ctx.optimizer.round_cells(len(scoring_pool)) if size is None else size,
    )


async def read_origin_panel(
    cycle: Cycle,
    members: Sequence[tuple[LineStep, CellSheet]],
    panel: Sequence[int],
    scoring_pool: list[Sample],
    *,
    buys: bool,
    race: RoundRace | None,
) -> tuple[dict[str, CellSheet], dict[ArmKey, Elimination]]:
    """Each member on the panel cells its draw left, for the election to pool; where *buys* is false the archive alone answers.
    The round's *race* walks on over what it buys, and each arm it reads as beaten there is returned cut."""
    want = set(panel)
    gaps = {
        step.opt_sp.id: (step, samples)
        for step, drawn in members
        if (
            samples := [
                s for s in scoring_pool if s.id in want and s.key not in {c.key for c in drawn}
            ]
        )
    }
    if not buys:
        return {
            member: reread_cells(
                cycle.points.job(step.opt_sp), samples, cycle.session, kind=MeasurementRole.OVERLAP
            )
            for member, (step, samples) in gaps.items()
        }, {}
    top_up = None if race is None else race.top_up
    scored = await _measure_gaps(cycle, gaps, top_up=top_up)
    cuts: dict[ArmKey, Elimination] = {}
    if race is not None and top_up is not None:
        labels = {ArmKey(member): step.arm.label for member, (step, _) in gaps.items()}
        for member, walk in scored.items():
            if (cut := race.judge(walk.signal, ArmKey(member), labels)) is not None:
                cuts[ArmKey(member)] = cut
    return {member: walk.sheet for member, walk in scored.items()}, cuts


async def measure_overlap(
    cycle: Cycle, round_result: Round, scoring_pool: list[Sample], panel: Sequence[int]
) -> tuple[OverlapReading, dict[str, CellSheet]]:
    """After the election, on the panel it pooled; a member the election's pass read is never topped up again.
    What it buys is the panel's `bought`, never the race the election read."""
    passed = {key: round_result.held_rows.panel[key] for key in round_result.origin_panel.raced}
    election = round_result.election
    assert election is not None, "the origin panel is read after the round's election"
    ending = election.ending
    not_separated = cycle.config.optimization.not_separated_stall
    session = cycle.session
    position_of = session.bank.position_of
    key_of = {int(s.id): s.key for s in scoring_pool}
    # The line INCLUDING this round, which may have made its own result the new best.
    ordered = sorted(best_line(cycle.rounds), key=lambda s: s.arm.round)
    held = cycle.in_run_cells
    origin = ordered[0]
    keep = set(panel)
    bought: dict[str, CellSheet] = {}

    def spent() -> dict[str, int]:
        return {cid: fresh_cells(rows) for cid, rows in (passed | bought).items()}

    def measured(step: LineStep, cells: InRunCells) -> set[int]:
        return set(_slots(_report_rows(step, cells), position_of))

    def read(
        a: LineStep,
        b: LineStep,
        cells: InRunCells,
        paid: Mapping[str, int],
        unread: UnreadState | None = None,
    ) -> PairedReading:
        def member(step: LineStep) -> MemberRows:
            return MemberRows(
                address=MemberAddress(
                    path=(session.hop,),
                    individual_id=step.opt_sp.id,
                    arm=step.arm,
                    # A fold over every pass report scope may see, so no one pass names it.
                    pass_role=None,
                ),
                sheet=_report_rows(step, cells),
                bought=paid.get(step.opt_sp.id, 0),
                # Its walk over the panel, the raced top-up included, stopped short of it.
                cut=bool(keep - measured(step, cells)),
                scope=RoleScope.REPORT,
                instrument_id=session.instrument_id,
                dataset_hash=session.bank.dataset_hash,
                cell_set_id=None,
            )

        return read_pair(
            a=member(a),
            b=member(b),
            cell_set=CellSetName.ORIGIN_PANEL,
            cells=[key_of[sid] for sid in keep],
            masked=False,
            dataset_hash=session.bank.dataset_hash,
            measurands=grade_measurands(session.state.scoring.scorer),
            scope=RoleScope.REPORT,
            instrument_id=session.instrument_id,
            unread=unread,
        )

    def not_read(state: UnreadState) -> OverlapReading:
        return OverlapReading.of(
            ending,
            positions=panel,
            lead=read(origin, ordered[-1], held, spent(), state),
            earlier=(),
            triggered=(),
            vs_previous_pick=None,
            not_separated=not_separated,
        )

    def gaps(step: LineStep) -> set[int]:
        return keep - measured(step, held)

    on_line = {s.opt_sp.id for s in ordered}
    fired = [
        (step, trigger)
        for step, trigger in panel_triggers(
            cycle.rounds, cycle.config.optimization.elimination_n_min
        )
        if step.opt_sp.id not in on_line
    ]
    if len(ordered) < 2 and not fired:
        return not_read(ReadingState.SAME_INDIVIDUAL), bought
    if not panel:
        return not_read(ReadingState.NOT_HELD), bought

    # A member short of the set breaks the one claim the reading makes; one the election's pass
    # left short is never topped up, so it breaks the claim before anything is bought.
    if any(gaps(step) and step.opt_sp.id in passed for step in ordered):
        return not_read(ReadingState.PASS_STOPPED), bought
    owed = {
        step.opt_sp.id: (step, [s for s in scoring_pool if s.id in short])
        for step in [*ordered, *(step for step, _ in fired)]
        if (short := gaps(step)) and step.opt_sp.id not in passed
    }
    scored = await _measure_gaps(cycle, owed)
    bought |= {member: walk.sheet for member, walk in scored.items() if walk.stopped is None}

    def whole(step: LineStep) -> bool:
        topped = scored.get(step.opt_sp.id)
        return not gaps(step) or (topped is not None and topped.stopped is None)

    if not all(whole(step) for step in ordered):
        return not_read(ReadingState.PASS_STOPPED), bought
    # Monitoring, never the line's claim: an arm short of the set reads as stopped, the line stands.
    held_whole = [(step, trigger) for step, trigger in fired if whole(step)]
    stopped = [(step, trigger) for step, trigger in fired if not whole(step)]

    # Read again off the round as it will CLOSE, so what was bought joins by the one read.
    closing = round_result.read_on_panel(round_result.origin_panel.reading, bought)
    closed = [closing if rr.round == round_result.round else rr for rr in cycle.rounds]
    c0, *picks = sorted(best_line(closed), key=lambda s: s.arm.round)
    topped_up = InRunCells(closed)
    paid = spent()
    readings = [read(c0, pick, topped_up, paid) for pick in picks]
    reading = OverlapReading.of(
        ending,
        positions=panel,
        lead=readings[-1] if readings else read(c0, c0, held, paid, ReadingState.SAME_INDIVIDUAL),
        earlier=readings[:-1],
        triggered=[
            *(
                TriggeredReading(trigger=trigger, reading=read(c0, step, topped_up, paid))
                for step, trigger in held_whole
            ),
            *(
                TriggeredReading(
                    trigger=trigger,
                    reading=read(c0, step, held, paid, ReadingState.PASS_STOPPED),
                )
                for step, trigger in stopped
            ),
        ],
        vs_previous_pick=read(picks[-2], picks[-1], topped_up, paid) if len(picks) >= 2 else None,
        not_separated=not_separated,
    )
    return reading, bought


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
    return held.sheet(step.opt_sp.id, RoleScope.REPORT)


def _slots(rows: Iterable[GradedCell], position_of: Mapping[str, int]) -> list[int]:
    """By bank slot, in the order the rows were walked: the panel is served as the sample ids the
    operator selects on."""
    return list(dict.fromkeys(position_of[cell.key] for cell in rows if cell.scored))


async def _measure_gaps(
    cycle: Cycle,
    gaps: Mapping[str, tuple[LineStep, list[Sample]]],
    *,
    top_up: Decider[ArmKey] | None = None,
) -> dict[str, Walk]:
    """Every member's gaps in ONE pass, each on its OWN configuration, never the round subject's;
    *top_up* races them on."""
    if not gaps:
        return {}
    raced = await drive_pass(
        {
            ArmKey(member): WalkOpening(cycle.points.job(step.opt_sp), samples, step.opt_sp.id)
            for member, (step, samples) in gaps.items()
        },
        cycle.session,
        # One run per (member, cell set), so a re-run of the same round replays it free.
        kind=MeasurementRole.OVERLAP,
        race=top_up,
    )
    walks = raced.walks
    return {member: walk for member in gaps if (walk := walks[ArmKey(member)]) is not None}


async def measure_population(
    ctx: RoundContext,
    population: Proposals,
    pool: list[Sample],
    eliminator: Eliminator | None,
    race: RoundRace | None,
    plan: RoundPlan,
) -> MeasuredRound:
    cycle, selector, role = ctx.cycle, plan.selector, plan.reference.role
    panel = ctx.panel
    arms, rows, cut, caught = await _walk_population(
        ctx, population, eliminator, race, keep_cut=selector.elects_partial
    )
    # Clamped so a tiny dataset stays electable.
    coverage_floor = min(cycle.config.optimization.elimination_n_min, len(panel.cells))
    seat = BenchContext(ctx, selector)

    def readable(key: ArmKey, parent: CellSheet) -> bool:
        answered = {cell.key for cell in parent.scoreable}
        return selector.covered(ctx.optimizer, rows[key], answered) >= coverage_floor

    # The REPLICATION cohort, deliberately the looser predicate: the election admits on `is_electable`.
    scored = [key for key, arm in arms.items() if is_leader_eligible(arm)]
    cells = selector.parent_cells(seat, panel, rows)
    if cut is not None:
        # The spent budget buys the parent no cell: it is read where the archive already holds it.
        held = reread_cells(cycle.parent_point, cells, cycle.session, kind=role)
        on_disk = held.by_key()
        cells = [sample for sample in cells if sample.key in on_disk]
        # Nothing the cut left can be elected, so the round is unwound as an unkept cut is.
        if not cells or not any(readable(key, held) for key in rows):
            raise cut
    # The criterion locks on the read where the config still declares dials: the seat's alone.
    parent = lock_criterion(
        ctx, await measure_as_parent(ctx, cycle.parent, cycle.parent_point, cells, role=role)
    )
    if parent.key not in arms and caught.get(parent.key):
        # The cells its race caught the parent up on are its round reading's rows, as an arm's are.
        parent = _walked_arms(ctx)[parent.key]
    key_of = {s.id: s.key for s in pool}
    origin_panel = {slot: key_of[slot] for slot in round_origin_panel(ctx, pool)}
    on_panel, topped_cuts = await read_origin_panel(
        cycle,
        [
            *(
                (LineStep(arm_name(key, arm, ctx.round_num), arm.individual), rows[key])
                for key, arm in arms.items()
                # A stopped arm buys no cell after its stop: the election reads it on its draw.
                if len(measured_cells(rows[key])) >= coverage_floor and not walked_short(arm)
            ),
            (
                LineStep(arm_name(parent.key, parent.state, ctx.round_num), parent.individual),
                parent.rows,
            ),
        ],
        list(origin_panel),
        pool,
        buys=cut is None,
        race=race,
    )
    for key, elimination in topped_cuts.items():
        topped = arms[key]
        assert isinstance(topped, Measured), "only an arm walked to its draw's end is topped up"
        arms[key] = stopped = cut_past_draw(topped, elimination)
        append_record(ArmRecord(round=ctx.round_num, arm=key, state=stopped))
    raced = {
        key: sheet.merged(on_panel.get(key, NO_CELLS))
        for key, sheet in {**rows, parent.key: parent.rows}.items()
    }
    # Never in a `finally`: an unwound round did not score.
    cycle.session.span.control.spend_sample_lookahead()
    # The shared anchor's single-draw noise is correlated across arms, so it favours none.
    session = cycle.session
    pairs = RoundPairs(
        path=(session.hop,),
        instrument_id=session.instrument_id,
        dataset_hash=session.bank.dataset_hash,
        measurands=tuple(grade_measurands(session.state.scoring.scorer)),
    )
    # A re-read individual is named by this round's slot, never the one it was first walked in.
    names = {
        key: arm_name(key, arm, rr.round) for rr in cycle.rounds for key, arm in rr.arms.items()
    } | {key: arm_name(key, arm, ctx.round_num) for key, arm in arms.items()}

    def member(read: ReadArm) -> MemberRows:
        return pairs.member(
            read.key,
            read.rows,
            name=names.get(read.key),
            role=read.state.role,
            cut=walked_short(read.state),
        )

    against = member(parent)
    readings = {
        key: pairs.read(
            against,
            member(ReadArm(key, arm, rows[key])),
            cell_set=CellSetName.REFERENCE_CELLS,
            cells=[cell.key for cell in parent.rows],
            measurands=pairs.measurands,
        )
        for key, arm in arms.items()
        if key in rows
    }
    rejects = eliminator is not None and eliminator.stop_disqualifies
    electable: list[ArmKey] = []
    for key in scored:
        arm = arms[key]
        # A collapsed arm is read above and still refused entry — it keeps its reading.
        if not is_electable(arm, rows[key].cells, parent.rows):
            continue
        if rejects and isinstance(arm, Cut) and arm.kind == "eliminated":
            continue
        # An arm the selector cannot read for a reason other than elimination: an operator skip.
        if not readable(key, parent.rows):
            continue
        electable.append(key)

    walked = _walked_arms(ctx)
    filed = {key: walked[key] for key in arms} | {
        key: read for key, read in walked.items() if key not in arms
    }
    return MeasuredRound(
        arms=arms,
        rows=rows,
        parent=parent,
        filed=filed,
        folds=arm_folds(
            {key: read.state for key, read in filed.items()},
            {key: read.rows for key, read in filed.items()},
            cycle.session.state.scoring.scorer,
            cycle.session.bound_resolution.chain,
        ),
        vs_reference={key: read for key in arms if (read := readings.get(key)) is not None},
        electable=electable,
        coverage_floor=coverage_floor,
        cut=cut,
        origin_panel=origin_panel,
        on_panel=on_panel,
        raced=raced,
        pairs=pairs,
    )


async def _walk_population(
    ctx: RoundContext,
    population: Proposals,
    eliminator: Eliminator | None,
    race: RoundRace | None,
    *,
    keep_cut: bool,
) -> tuple[
    dict[ArmKey, Concluded],
    dict[ArmKey, CellSheet],
    StopLoop | None,
    Mapping[ArmKey, Sequence[GradedCell]],
]:
    cycle = ctx.cycle
    round_num = ctx.round_num
    panel = ctx.panel
    proposed = population.arms(round_num)
    concluded: dict[ArmKey, Concluded] = {}

    labels = {key: arm.label for key, arm in proposed.items()}
    order = [int(s.id) for s in panel.order]
    sps = {key: cycle.points.job(arm.individual) for key, arm in proposed.items()}
    session = cycle.session
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    walks = {key: standing.walk(round_num, key) for key in proposed}
    catch_ups: CatchUps | None = None
    if eliminator is not None and race is not None:
        if (parent := ArmKey(cycle.parent.id)) not in proposed:
            # Announced before the walks, so its catch-up is its arm's pass, which its read continues.
            at = walked_position(cycle.rounds, parent)
            state = Proposed(role=MeasurementRole.PARENT, position=at, individual=cycle.parent)
            append_record(ArmRecord(round=round_num, arm=parent, state=state))
        catch_ups = CatchUps(
            race,
            {parent: (cycle.parent_point, MeasurementRole.PARENT, standing.walk(round_num, parent))}
            | {key: (sp, MeasurementRole.PANEL, walks[key]) for key, sp in sps.items()},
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
        key: _arm_opening(
            arm, sps[key], panel, walks[key], standing.skip_at(round_num, key, walks[key])
        )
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
        append_record(ArmRecord(round=round_num, arm=key, state=states[key]))

    def on_decided(key: ArmKey, walk: Walk | None) -> None:
        concluded[key] = arm = _conclude_arm(ctx, states[key], walk, key, race, labels)
        append_record(ArmRecord(round=round_num, arm=key, state=arm))

    cut, caught = (
        await drive_pass(
            openings,
            session,
            kind=MeasurementRole.PANEL,
            keep_cut=keep_cut,
            catch_ups=catch_ups,
            race=race,
            on_turn=on_turn,
            on_decided=on_decided,
        )
    ).end
    # An arm's round reading is what its lines file, the cells its race caught it up on included,
    # so the race and the election read one sheet.
    walked = _walked_arms(ctx)
    ranked = [key for key in proposed if key in concluded]
    return (
        {key: concluded[key] for key in ranked},
        {key: walked[key].rows for key in ranked},
        cut,
        caught,
    )


def _walked_arms(ctx: RoundContext) -> dict[ArmKey, ReadArm]:
    """Each arm the round walked, every read of it and each cell its race caught it up on, as its
    lines file them, read off the archive (a line holds a cell's address, never every fact an
    evaluator reads) by the scorer that reads the round, the one a lock just set."""
    session = ctx.cycle.session
    scorer, stores = session.state.scoring.scorer, session.store
    standing = stores.campaigns.standing_rounds(session.hop, moment=None)
    return {
        key: ReadArm(key, state, walked_rows(stores, arm.rows.addresses(), scorer))
        for (rnd, key), arm in standing.arms.items()
        if rnd == ctx.round_num and isinstance(state := arm.state, Cut | Measured)
    }


def _arm_opening(
    arm: Proposed, sp: JobSearchPoint, panel: RoundSamples, walk: int, skip_at: int | None
) -> WalkOpening | None:
    if arm.invalid:
        return None
    # Handed to the driver rather than bound here, so no re-entrant asker inherits it.
    return WalkOpening(sp, panel.walked, arm.individual.id, skip_at, len(panel.order), walk)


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
