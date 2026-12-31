"""A round's sequence over the bench's phases (`domain/phases.py::CampaignPhase`): its opening (ADAPT off the round
before, then the controller's act), PROPOSE (the operator's arms among them), MEASURE (`runner/measure.py`), SELECT, and
its close at the election. The round's arms are the operator's answer: a kept draft passes untouched, an arm of theirs
edits the parent, or a draft. The gate's wait (`hold_for_operator`) writes nothing of its own, so it rides the shared heartbeat."""

import asyncio
import json
from collections.abc import Callable, Iterator, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, NamedTuple

from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.bench.difficulty import ruler_clock
from promptpotter.application.bench.held_out import verify_on_saturation
from promptpotter.application.bench.line import line_outlay, line_reads, reserve_selection_pass
from promptpotter.application.bench.node_context import (
    BenchChildren,
    BenchContext,
    BenchParent,
    bank_proposals,
    line_series,
    reread_walk,
)
from promptpotter.application.optimizer_contract import (
    OPERATOR_SEAT,
    ClosingRound,
    MeasuredRound,
    Proposals,
    RoundOpening,
    RoundWalk,
)
from promptpotter.application.origin import checkin_plan, noise_floor, origin_gate
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.run_stop import panel_gate_tripped, standing_tripped
from promptpotter.application.runner.measure import measure_population, measure_targets
from promptpotter.application.scoring.round_analysis import ended_on
from promptpotter.application.session import Session
from promptpotter.domain.arms import ArmState, Measured, Proposal, gene_sources, joined_items, leaves_reading
from promptpotter.domain.bank import Sample
from promptpotter.domain.command_payloads import SubmittedArm
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.cycle_state import LINE_ASKED, CycleState
from promptpotter.domain.failures import ValidationFailure, ValidationReason, failure_text, fatal_validation_failures
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, loci_of
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phase_acts import CountFact, MeasureOpened, ProposeClosed, ProposeOpened, TextFact
from promptpotter.domain.phases import CampaignPhase, PauseCause, StopReason
from promptpotter.domain.pipeline_schema import INITIAL_POPULATION
from promptpotter.domain.records.decision import PanelCoverage, PanelGatePass, decision
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord, GeneSourcesRecord
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord, RoundTargetsRecord
from promptpotter.domain.records.run_phase import ArmsGate, PhaseRecord, Running, RunPhaseRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.round import Election, Round, RoundRows
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.stop import RunEnd, StopLoop
from promptpotter.infrastructure.heartbeat import CallBeat, heartbeat
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.io import Listening
from promptpotter.infrastructure.store.read_model import closing_audit, round_audits
from promptpotter.shared.errors import SendRefusedError, fault_said

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import Adapter, Proposer, Selection
    from promptpotter.domain.campaign_config import GateMode


async def hold_for_operator[T](
    session: Session, take: Callable[[], T | None], *, node: str, round_num: int
) -> T | None:
    """What *take* first answers, or ``None`` where a pause reached the hold before an answer did:
    both are commands on its control's log, whose append rings the hold."""
    control = run_control()

    def answered() -> tuple[T | None] | None:
        if control.pause_requested():
            return (None,)
        return None if (arms := take()) is None else (arms,)

    async with heartbeat(CallBeat(f"{node}:{session.cycle_id}", node), round_num=round_num):
        return (await Listening().until(answered, *control.rung_by))[0]


def author_arm(ctx: RoundContext, start: OptSearchPoint | Proposal, arm: SubmittedArm, command_id: str) -> Proposal:
    """*arm* as the press *command_id* wrote it over *start*, the round's parent or a draft. An undeclared node or field, or a shot no proposer of the round could draw, fails at ``Children``."""
    writer, cap = BenchChildren(ctx, OPERATOR_SEAT, command_id), ctx.optimizer.shot_cap
    shots = {Locus(node, SHOTS_KEY): keys for node, keys in arm.shots.items()}
    over = [
        ValidationFailure(
            axis=locus.name, value=str(len(keys)), allowed=[str(cap)], reason=ValidationReason.SHOTS_OVER_CAP
        )
        for locus, keys in shots.items()
        if len(keys) > cap
    ]
    prompts = {**loci_of(arm.prompt_fields), **shots}
    said = arm.changes_description or ""
    if isinstance(start, OptSearchPoint):
        return writer.child(
            [start], overlay=arm.pipeline_overlay, failures=over, prompt_loci=prompts, changes_description=said
        )
    # The next prompts read a title as what the arm did, so the draft's alone would claim what was taken out of it.
    drafted = start.individual.lineage.changes_description.rstrip(".")
    said = said or ", then ".join(filter(None, [drafted, "changed by hand"]))
    made = writer.edit(start, overlay=arm.pipeline_overlay, prompt_loci=prompts, changes_description=said)
    return made.model_copy(update={"validation_failures": [*made.validation_failures, *over]})


def _arms_refusal(
    asked: Sequence[SubmittedArm], authored: Sequence[Proposal], drafts: Sequence[Proposal]
) -> Refusal | None:
    """Every edit of the operator's own arms the round cannot run as written, one it would strip included; what was
    stripped of a draft before they changed it is the draft's."""

    def unrun(arm: SubmittedArm, made: Proposal) -> Iterator[str]:
        start = None if arm.draft is None else drafts[arm.draft]
        held = [] if start is None else start.validation_failures
        failed = [f for f in made.validation_failures if f not in held or fatal_validation_failures([f])]
        yield from (f"{failure_text(failure)}{lifted(arm, failure)}" for failure in failed)
        if not failed and start is not None and made.individual.id == start.individual.id:
            yield f"it changes nothing of draft {arm.draft}"

    def lifted(arm: SubmittedArm, failure: ValidationFailure) -> str:
        """The edit spelled one level up, where what was laid at the failed key is a mapping of keys allowed there."""
        for node, params in arm.pipeline_overlay.items():
            for key, laid in params.items():
                if failure.axis == f"{node}.{key}" and isinstance(laid, dict) and laid:
                    return f"; write {json.dumps({node: laid})}" if laid.keys() <= set(failure.allowed) else ""
        return ""

    said = [
        f"arm {idx} ({made.individual.lineage.changes_description}): {why}"
        for idx, (arm, made) in enumerate(zip(asked, authored, strict=True))
        for why in unrun(arm, made)
    ]
    if not said:
        return None
    message = f"No arm was taken and the round still holds, as it cannot run {'; '.join(said)}."
    return Refusal(code="payload_invalid", message=message, details={})


async def operator_arms(ctx: RoundContext, drafts: list[Proposal]) -> list[Proposal]:
    """Holds once per round: an answer standing for the round IS the round's arms. One holding an arm of the
    operator's own that cannot run is refused whole, which its door waits for (`cycle_acts.py::arms_word`)."""
    session = ctx.cycle.session
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    if (answered := standing.at(ctx.round_num).submitted) is not None:
        return list(answered.proposals)
    append_record(gate := RunPhaseRecord(state=ArmsGate(drafts=list(drafts))))

    def _take() -> list[Proposal] | None:
        while (standing := run_control().standing_submission(gate.timestamp)) is not None:
            command_id, asked = standing
            starts = [ctx.cycle.parent if arm.draft is None else drafts[arm.draft] for arm in asked.arms]
            authored = [author_arm(ctx, start, arm, command_id) for start, arm in zip(starts, asked.arms, strict=True)]
            if (refusal := _arms_refusal(asked.arms, authored, drafts)) is None:
                break
            run_control().refuse_submission(command_id, refusal)
        else:
            return None
        arms = [*(drafts[idx] for idx in asked.keep), *authored]
        # Recorded and banked BEFORE the ack: a producer lost between them re-reads the answer, and the run
        # boundary files the press the bank names applied.
        if len(asked.keep) < len(arms) or len(arms) < len(drafts):
            named = [arm.draft for arm in asked.arms]
            changed, wrote = len({*named} - {None}), named.count(None)
            did, rnd = ArmAct.SUBMIT_ARMS, ctx.round_num
            append_record(ArmActRecord(act=did, round=rnd, command_id=command_id, changed=changed, wrote=wrote))
        bank_proposals(ctx, arms, command_id=command_id)
        run_control().take_submission(command_id)
        return arms

    arms = await hold_for_operator(session, _take, node=OPERATOR_SEAT.name, round_num=ctx.round_num)
    if arms is None:
        raise StopLoop(StopReason.PAUSED)
    append_record(RunPhaseRecord(state=Running()))
    run_control().void_submissions()
    return arms


OWED_WRITE_ATTEMPTS = 3
"""Each is a whole call: the client's backpressure and 5xx retries sit INSIDE one attempt and do not count against this."""


def round_context(cycle: Cycle, round_num: int) -> RoundContext:
    """THE writer of a round's plan, at its entry: check-in's until round 0 closes, so it sees the
    session the round runs on (a fork's own), then the optimizer's."""
    plan = cycle.session.optimizer.plan if cycle.rounds[0].at_offset is not None else checkin_plan(cycle)
    return RoundContext(cycle, round_num, plan)


def run_init(cycle: Cycle, round_num: int) -> None:
    """Once per cycle, before round 0's adapters: a cycle whose origin closed already holds what it wrote."""
    if cycle.rounds[0].optimizer_state is not None:
        return
    ctx, plan = round_context(cycle, round_num), cycle.session.optimizer.plan
    for initializer in plan.initializers:
        initializer.initialize(BenchContext(ctx, initializer))
    search = list(cycle.session.drawn.search)
    plan.sampler.seed(BenchContext(ctx, plan.sampler), search)


async def _adapted(ctx: RoundContext, adapter: Adapter) -> None:
    last: Exception | None = None
    for _ in range(OWED_WRITE_ATTEMPTS):
        try:
            await adapter.adapt(BenchContext(ctx, adapter))
            return
        # A refused send is decided: swallowed, it halts as a PAUSE that `resume` re-enters forever.
        except KeyboardInterrupt, asyncio.CancelledError, SendRefusedError:
            raise
        except Exception as exc:  # noqa: BLE001 -- the last fault is the halt's detail
            last = exc
    assert last is not None, "a run that never landed raised"
    said = f"round {ctx.round_num} {adapter.name}, run {OWED_WRITE_ATTEMPTS}x"
    raise StopLoop(StopReason.ADAPTER_OWED, detail=f"{said}: {fault_said(last)[0]}") from last


async def open_round(ctx: RoundContext) -> None:
    """A round's opening, until its walk is banked: ADAPT onto it off the round before, then the
    controller acts on the rule that round's close banked. An adapter that never lands HALTS the
    walk (``ADAPTER_OWED``, resumable), and the re-entry opens the round again."""
    cycle = ctx.cycle
    # A replayed walk takes up the state its opening left (`Cycle.seat_walk`).
    if cycle.banked_walk(ctx.round_num) is not None:
        return
    prior, plan = cycle.rounds[-1], ctx.plan
    if plan.adapters and prior.results:
        append_record(PhaseRecord(phase=CampaignPhase.ADAPT, step="enter", round=ctx.round_num))
        for adapter in plan.adapters:
            await _adapted(ctx, adapter)
        append_record(PhaseRecord(phase=CampaignPhase.ADAPT, step="exit", round=ctx.round_num))
    if (controller := plan.controller) is not None and prior.controller_rule is not None:
        await controller.act(BenchContext(ctx, controller), prior.controller_rule)


def _round_result(ctx: RoundContext, measured: MeasuredRound, selection: Selection) -> Round:
    cycle = ctx.cycle
    declared = cycle.selection
    assert declared.election.selected is not None
    adopted = RoundArm(round=declared.round, arm=declared.election.selected)
    assert adopted.arm == measured.adopted.key, "a round re-reads the adopted on its draw"
    # Off the fold: the cells each arm's lines drew as a catch-up.
    standing = cycle.session.store.campaigns.standing_rounds(cycle.session.hop, moment=None)
    arms = standing.at(ctx.round_num).arms
    caught = {key: list(held.caught) for key in measured.filed if (held := arms.get(key)) is not None and held.caught}
    return ended_on(
        Election(
            leading=selection.leading,
            ending=selection.ending,
            # A round ending on the adopted headlines it RE-SCORED on this draw, never a union.
            adopted=adopted,
            electable=selection.electable,
            vs_reference=measured.vs_reference,
            deciding_pair=selection.deciding_pair,
            behind=selection.behind,
            refused=selection.refused,
            crowned_at=selection.crowned_at,
        ),
        priors=cycle.rounds,
        permanent=ctx.plan.reference.permanent,
        round=ctx.round_num,
        arms={key: read.state for key, read in measured.filed.items()},
        folds=measured.folds,
        caught=caught,
        rows=RoundRows(cells={key: read.rows for key, read in measured.filed.items()}),
    )


def _unbought_cells(arm: ArmState, rows: CellSheet, cut: StopLoop | None) -> int:
    # Under a cut, a MEASURED arm short of its panel was stopped by no rule and no operator.
    if cut is None or not isinstance(arm, Measured) or arm.locked_in is not None:
        return 0
    return max(0, arm.expected_samples - len(rows))


class PanelGate(NamedTuple):
    holes: dict[ArmKey, int]
    # The arms leaving a reading that it holes, each with its cells that are (`CellSheet.hole`; a charged error is
    # none): a broken arm's error rows its own outcome charges.
    holed: dict[ArmKey, CellSheet]
    tripped: StopLoop | None


def panel_gate_on(round_result: Round, cut: StopLoop | None, mode: GateMode) -> PanelGate:
    """The panel gate's decision on a round's election: each arm's holes, a cut's unbought cells
    among them, so a round the budget cut stops in the cut's words only where it left an arm short."""
    proposed = round_result.proposed
    sheets = {key: round_result.rows(key) for key in proposed}
    unbought = {key: _unbought_cells(arm, sheets[key], cut) for key, arm in proposed.items()}
    held = {key: sheet.where(sheet.hole) for key, sheet in sheets.items()}
    holes = {key: len(held[key]) + unbought[key] for key in proposed}
    holed = {key: held[key] for key in sorted(proposed) if leaves_reading(proposed[key]) and holes[key]}
    tripped = panel_gate_tripped(list(holed.values()), cut if any(unbought[key] for key in holed) else None, mode)
    return PanelGate(holes, holed, tripped)


async def _panel_gate(ctx: RoundContext, round_result: Round, cut: StopLoop | None) -> None:
    """A holed panel halts its round unclosed; the launch that resumes that halt re-walks the round and elects it
    once every cell a re-walk can fill is filled (`CellSheet.fillable`), naming those left without a grade."""
    gate = panel_gate_on(round_result, cut, ctx.cycle.config.optimization.panel_gate)
    # Sink is the LEDGER: the halt below unwinds before `close_round`.
    coverage = PanelCoverage(holes_by_arm=gate.holes)
    append_record(decision(coverage, list(gate.holed), node=None, round=ctx.round_num))
    if (halt := gate.tripped) is None:
        return
    campaigns, hop = ctx.cycle.session.store.campaigns, ctx.cycle.session.hop
    resumed = campaigns.state(hop, CycleState.facts).resumed_ending is halt.reason is StopReason.PANEL_HOLE
    # The launch's first round is the one that halted; a later round's holes halt it on their own.
    if (
        not resumed
        or ctx.round_num != campaigns.state(hop, CycleState.resumed_from_round)
        or any(sheet.fillable(cell) for sheet in gate.holed.values() for cell in sheet)
    ):
        raise halt
    ungraded = {key: {c.key: str(sheet.lacks(c)) for c in sheet} for key, sheet in gate.holed.items()}
    passed = PanelGatePass(ungraded=ungraded, said=halt.detail)
    append_record(decision(passed, "proceed", node=None, round=ctx.round_num))


def announce_opening(ctx: RoundContext, walk: RoundWalk) -> RoundOpening:
    cycle = ctx.cycle
    bench = RoundOpening(
        facts={
            "rounds without advance": CountFact(value=rounds_without_advance(cycle.rounds)),
            "seeds the population": TextFact(value=INITIAL_POPULATION) if walk.seeding else None,
        },
        arms=None if walk.pipeline == INITIAL_POPULATION else ctx.optimizer.arms_per_round,
        replayed=cycle.banked_walk(ctx.round_num) is not None,
    )
    opening = walk.lead.opening(BenchContext(ctx, walk.lead), bench)
    append_record(
        PhaseRecord(
            phase=CampaignPhase.PROPOSE,
            step="enter",
            round=ctx.round_num,
            act=ProposeOpened(
                node=walk.proposer,
                budget_rounds=cycle.session.run_budget().rounds,
                parent_round=cycle.line_reference.round,
                arms=opening.arms,
                facts=opening.facts,
                model=ctx.optimizer.model(walk.proposer),
            ),
        )
    )
    return opening


def _standing_candidates(ctx: RoundContext) -> dict[str, tuple[RoundArm, OptSearchPoint]]:
    """Each individual's newest valid arm a closed round before this one proposed, by id."""
    return {
        arm.individual.id: (RoundArm(round=rr.round, arm=key), arm.individual)
        for rr in ctx.cycle.closed_rounds
        if rr.round < ctx.round_num
        for key, arm in rr.arms.items()
        if arm.role.is_proposal and not arm.invalid
    }


def announce_population(ctx: RoundContext, opening: RoundOpening, population: Proposals) -> None:
    arms = population.arms(ctx.round_num, ctx.labels_held)
    earlier = _standing_candidates(ctx)
    append_record(
        *(ArmRecord(round=ctx.round_num, arm=key, state=arm, fold=None) for key, arm in arms.items()),
        GeneSourcesRecord(
            round=ctx.round_num, arms={key: gene_sources(arm.individual, earlier) for key, arm in arms.items()}
        ),
        PhaseRecord(
            phase=CampaignPhase.PROPOSE, step="exit", round=ctx.round_num, act=ProposeClosed(replayed=opening.replayed)
        ),
    )


async def _walk(ctx: RoundContext, proposers: Sequence[Proposer]) -> Proposals:
    proposals = Proposals([])
    for proposer in proposers:
        proposals = await proposer.propose(BenchContext(ctx, proposer), proposals)
    return proposals


def _one_arm_each(ctx: RoundContext, proposals: list[Proposal]) -> list[Proposal]:
    seen: dict[ArmKey, Proposal] = {}
    for idx, proposal in enumerate(proposals):
        key = proposal.key(ctx.round_num, idx)
        if (arm := seen.get(key)) is None:
            seen[key] = proposal
            continue
        lineage = arm.individual.lineage
        edges = list(dict.fromkeys([*lineage.parent_ids, *proposal.individual.lineage.parent_ids]))
        individual = arm.individual
        if edges != lineage.parent_ids:
            individual = individual.model_copy(update={"lineage": lineage.model_copy(update={"parent_ids": edges})})
        built_from = joined_items(arm.built_from, proposal.built_from)
        seen[key] = arm.model_copy(update={"individual": individual, "built_from": built_from})
    return list(seen.values())


def bank_walk(ctx: RoundContext, proposals: list[Proposal]) -> None:
    """Once per round, with the state the walk left and the decisions it made."""
    # An EMPTY bank replays as zero arms on every resume: a permanent failure to propose.
    if not proposals:
        return
    flush_pending_decisions(ctx.cycle)
    bank_proposals(ctx, proposals, command_id=None)


async def _walked(ctx: RoundContext, walk: RoundWalk) -> Proposals:
    cycle = ctx.cycle
    if (banked := cycle.banked_walk(ctx.round_num)) is not None:
        cycle.seat_walk(ctx.round_num, banked.walked)
        await reread_walk(ctx, banked.reads)
        return Proposals(list(banked.proposals))
    walked = walk.walked
    invalid: list[Proposal] = []
    if walked.seeds:
        seeded = await _walk(ctx, walked.seeds)
        cycle.population = [p.individual for p in seeded.proposals if not p.invalid]
        # An invalid seed is an arm of its round, as every invalid child is: its fault is served.
        invalid = [p for p in seeded.proposals if p.invalid]
    population = await _walk(ctx, walked.proposers)
    population = replace(population, proposals=[*population.proposals, *invalid])
    bank_walk(ctx, population.proposals)
    return population


async def _parent_blocks(ctx: RoundContext, arms: Sequence[Proposal]) -> None:
    """The round's block of each arm's parent, which a text over `parent` reads the arm against: a proposer buys the
    parent it drew alone, and an operator's arm is made from the line's."""
    campaigns, hop, block = ctx.cycle.session.store.campaigns, ctx.cycle.session.hop, ctx.panel.order
    block = block[: ctx.panel.block_size]
    for parent in dict.fromkeys(p for arm in arms if not arm.invalid for p in arm.individual.lineage.parent_ids):
        held = campaigns.standing_rounds(hop, moment=None).at(ctx.round_num).arms.get(ArmKey(parent))
        if held is None or any(sample.key not in held.rows.by_key() for sample in block):
            await BenchParent(ctx, OPERATOR_SEAT).measure(parent, block)


async def propose_population(ctx: RoundContext, walk: RoundWalk) -> Proposals:
    population = await _walked(ctx, walk)
    arms = _one_arm_each(ctx, population.proposals)
    if walk.walked.seated:
        arms = _one_arm_each(ctx, await operator_arms(ctx, arms))
        if ctx.optimizer.tests_parent:
            await _parent_blocks(ctx, arms)
    return replace(population, proposals=arms)


class RoundWalked(NamedTuple):
    ctx: RoundContext
    result: Round
    cut: StopLoop | None


async def _proposed(ctx: RoundContext) -> Proposals:
    walk = ctx.plan.walk(stands=bool(ctx.cycle.population))
    opening = announce_opening(ctx, walk)
    population = await propose_population(ctx, walk)
    announce_population(ctx, opening, population)
    return population


async def _measured(ctx: RoundContext, population: Proposals) -> MeasuredRound:
    plan = ctx.plan
    eliminator, bracket = plan.eliminator, plan.reference.bracket
    race = None if eliminator is None else eliminator.race(BenchContext(ctx, eliminator), ctx.panel)
    append_record(
        PhaseRecord(
            phase=bracket,
            step="enter",
            round=ctx.round_num,
            act=MeasureOpened(
                candidates=sum(not arm.invalid for arm in population.proposals),
                cells=len(ctx.panel.cells),
                rows="random" if race is None else race.rows_ran,
            ),
        )
    )
    measured = await measure_population(ctx, population, eliminator, race, plan)
    append_record(PhaseRecord(phase=bracket, step="exit", round=ctx.round_num))
    return measured


def _survivors(ctx: RoundContext, selection: Selection) -> list[OptSearchPoint]:
    survivor = ctx.plan.survivor
    if survivor is None:
        return list(selection.ranked)
    return list(survivor.survive(BenchContext(ctx, survivor), selection.ranked))


async def _crowned(ctx: RoundContext, measured: MeasuredRound, selection: Selection) -> Round:
    """The bench's close of the election: the round's result, gated by its plan, then absorbed."""
    cycle = ctx.cycle
    result = _round_result(ctx, measured, selection)
    append_record(PhaseRecord(phase=CampaignPhase.SELECT, step="exit", round=ctx.round_num))
    # A round its gate halts is unwound and re-run, never crowned.
    await _CROWN_GATES[ctx.plan.crown](ctx, result, measured.cut)
    cycle.absorb_round(result)
    return result


def _unread(cycle: Cycle) -> list[Sample]:
    """What a round may draw: the search split alone, a bench or demo row would elect on held-out rows; and where a
    writer reads (`BankPartition.shown`), none the line asked, whose answers it and the critique read since."""
    drawn, session = cycle.session.drawn, cycle.session
    if not drawn.shown:
        return list(drawn.search)
    asked = session.store.campaigns.read(session.hop, LINE_ASKED)
    # The round closing is on no ledger yet.
    asked |= {cell.key for sheet in cycle.rounds[-1].held_rows.cells.values() for cell in sheet}
    return [s for s in drawn.search if s.key not in asked]


async def walk_round(cycle: Cycle, round_num: int) -> tuple[RoundContext, Proposals]:
    """A round's open through its banked walk: a measured round's prefix."""
    pool = _unread(cycle)
    ctx = round_context(cycle, round_num)
    # ONE scale for the round, the closed round's rows in it: its adapters read it as its draw and election do.
    banked = cycle.banked_walk(round_num)
    reach = ruler_clock(cycle.session) if banked is None else banked.opened_on
    cycle.difficulty.open_round(cycle.rounds, reach)
    await open_round(ctx)
    # Again at the same clock: the controller may have re-elected the parent line it leaves out.
    cycle.difficulty.open_round(cycle.rounds, reach)
    sampler = ctx.plan.sampler
    ctx.drew = sampler.draw(BenchContext(ctx, sampler), pool)
    return ctx, await _proposed(ctx)


def rounds_end(cycle: Cycle, closed: int) -> RunEnd | None:
    """What ends the run once *closed* rounds stand after the origin, ``None`` where another is to come: its round cap,
    the round it was told to step to, or fewer unread questions than a round asks. Money, tokens and the clock end a run
    too, and nothing knows before where, so this reads none of them. Read live: a set-limits moves it mid-run."""
    session = cycle.session
    pause_at = session.store.campaigns.read_standing_budget(session.hop).pause_at_round
    cap = session.run_budget().rounds
    if cap is not None and closed >= cap:
        return RunEnd(StopReason.ROUNDS_BUDGET, detail=f"{closed} of {cap} rounds, its admitted cap")
    if pause_at is not None and closed >= pause_at:
        return RunEnd(StopReason.PAUSED, cause=PauseCause.STEP)
    drawn = session.drawn
    if closed >= 0 and drawn.shown and len(_unread(cycle)) < session.optimizer.round_cells(len(drawn.training)):
        return RunEnd(StopReason.OPTIMIZER_EXHAUSTED, detail="no unread question is left")
    return None


async def execute_round(cycle: Cycle, round_num: int) -> RoundWalked:
    """One round, each role handed what the ones before it left, closed at its election."""
    ctx, population = await walk_round(cycle, round_num)
    plan = ctx.plan
    measured = await _measured(ctx, population)
    append_record(PhaseRecord(phase=CampaignPhase.SELECT, step="enter", round=round_num))
    selection = plan.selector.select(BenchContext(ctx, plan.selector), measured)
    cycle.population = _survivors(ctx, selection)
    result = await _crowned(ctx, measured, selection)
    # δ folds after the election, which read the race's ruler: the round's cells reach the next draw.
    cycle.difficulty.fold(result)
    targets_cut = None
    if rounds_end(cycle, round_num) is None:
        on_targets, targets_cut = await measure_targets(cycle, result)
        result = cycle.lay(result.model_copy(update={"on_targets": on_targets}))
    if (controller := plan.controller) is not None:
        rule = controller.bank_round(BenchContext(ctx, controller), result)
        result = result.model_copy(update={"controller_rule": rule})
    closed = await close_round(cycle, result, round_num, cycle.session)
    return RoundWalked(ctx, closed, measured.cut or targets_cut)


async def _verify_saturation(cycle: Cycle, closed: Round) -> None:
    session, fold, election = cycle.session, closed.fold, closed.election
    await verify_on_saturation(
        session,
        round_num=closed.round,
        fitness=None if fold is None else fold.value("fitness"),
        winner_id=election.selected,
        seed=cycle.rng(closed.round, "verify").getrandbits(31),
    )


# The plan's acts by value: `RoundPlan` sits below the bench and the runner that hold them.
_CROWN_GATES = {"panel_gate": _panel_gate, "origin_gate": origin_gate}
_POST_CLOSE = {"saturation": _verify_saturation, "noise_floor": noise_floor}


def flush_pending_decisions(cycle: Cycle) -> None:
    """The controller acts after its round persisted; unflushed at a stop, a resume re-spends the act."""
    append_record(*cycle.pending_decisions)
    cycle.pending_decisions.clear()


def closing_round(cycle: Cycle, stood: Round) -> ClosingRound:
    """The closing round beside its line's audits, a fork's below its cut included, and the campaign's framing."""
    line = [*(rr for rr in cycle.rounds if rr.round < stood.round), stood]
    cycle_dir = cycle.session.store.campaigns.cycle_dir(cycle.session.hop)
    audits = round_audits(cycle_dir, [rr.round for rr in line])
    if stood.at_offset is None:
        audits[-1] = closing_audit(cycle_dir, stood.round)
    return ClosingRound(
        round=stood, line=line, audits=audits, line_reads=line_reads(cycle.session), framing=cycle.session.framing
    )


async def close_round(cycle: Cycle, round_result: Round, round_num: int, session: Session) -> Round:
    stood = round_result.model_copy(update={"optimizer_state": cycle.close_state(round_num)})
    facts = cycle.session.optimizer.round_facts(closing_round(cycle, stood))
    closing = cycle.lay(stood.model_copy(update={"optimizer_facts": facts}))
    flush_pending_decisions(cycle)
    close = RoundClosedRecord.of(
        closing, position_of=cycle.session.bank.position_of, outlay=line_outlay(session, cycle.session.optimizer.phases)
    )
    # Before the close it reads beside: a series no close stands on is read by nothing.
    at = append_record(line_series(closing, cycle.rounds, cycle.difficulty), close)
    return cycle.lay(closing.model_copy(update={"at_offset": at}))


async def ask_left_targets(cycle: Cycle) -> StopLoop | None:
    """The targets the line's last round left unasked, as no round was to come (`rounds_end`): asked once one opens
    after all, whose critique reads them, and stated in the round they are of. Its budget's cut, where that ends it."""
    held = cycle.rounds[-1]
    if held.at_offset is None:
        return None
    with scoped(round=held.round):
        on_targets, cut = await measure_targets(cycle, held)
        if on_targets:
            asked = held.model_copy(update={"on_targets": held.on_targets | on_targets})
            facts = cycle.session.optimizer.round_facts(closing_round(cycle, asked))
            read = RoundTargetsRecord(round=held.round, on_targets=asked.on_targets, optimizer_facts=facts)
            cycle.lay(asked.model_copy(update={"optimizer_facts": facts, "at_offset": append_record(read)}))
    return cut


async def post_round(cycle: Cycle, walked: RoundWalked) -> None:
    # Before the stop below, so a perfect round that also ends the campaign still gets its check. The final test asks
    # the same better, so a pick no round follows is left to it.
    verify = walked.ctx.plan.verify
    if verify != "saturation" or rounds_end(cycle, walked.result.round) is None:
        await _POST_CLOSE[verify](cycle, walked.result)
    reserve_selection_pass(cycle)

    if (stop := standing_tripped(cycle.rounds, cycle.config)) is not None:
        raise StopLoop(stop)
