import asyncio
import random
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, Literal, Unpack, cast

from pydantic import BaseModel

from promptpotter.application.bench.children import (
    admission_failures,
    carried_writes,
    length_failures,
    overlay_failures,
    placeholder_failures,
    skill_body_failures,
)
from promptpotter.application.bench.line import dropped_rounds, line_reads
from promptpotter.application.bench.llm_call import LLMCallContext, answer, llm_call
from promptpotter.application.mask.backprop import select_branch_round
from promptpotter.application.mask.load import load_lineage_spine
from promptpotter.application.optimizer_contract import (
    Bounds,
    Calls,
    Children,
    CycleRead,
    Lineage,
    NodeContext,
    Parent,
    Parts,
    Progress,
    ReadArm,
    Replay,
    RoundPanel,
    Ruler,
    Target,
    Transcript,
    Write,
)
from promptpotter.application.optimizer_manifest import running_prompt
from promptpotter.application.pipeline_resolve import configured
from promptpotter.application.scoring.arm_states import conclude, measuring
from promptpotter.application.scoring.formula.compiler import CompiledExpression, Selected, compile_expression
from promptpotter.application.scoring.paired import MemberRows
from promptpotter.application.scoring.round_analysis import ended_on
from promptpotter.application.scoring.search_point_scorer import drive_pass
from promptpotter.application.scoring.turns import armed_window
from promptpotter.application.scoring.walk import WalkOpening, filed_entry
from promptpotter.domain.arms import ArmRole, Proposal, Proposed, Replied, arm_name, joined_items, walked_short
from promptpotter.domain.bank import Sample
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.cycle_state import StandingRounds
from promptpotter.domain.evaluator import PartReading
from promptpotter.domain.failures import COLLAPSE_WORDS, ValidationFailure, ValidationReason
from promptpotter.domain.l4.proxies import nodes_banked
from promptpotter.domain.opt_search_point import Author, Locus, OptSearchPoint, Variation, loci_of, node_source, taken
from promptpotter.domain.optimizer_template import FilledPrompt, OptimizerPromptTemplate
from promptpotter.domain.paired_reading import CellSetName, PairedReading, ReadPair, RoundArm
from promptpotter.domain.phase_acts import StepClosed, StepOpened, fold_fitness
from promptpotter.domain.pipeline_schema import PipelineNode, PipelineSchema
from promptpotter.domain.pool import DemoPool, PoolEntry, laid_in
from promptpotter.domain.records.decision import DecisionInputs, decision
from promptpotter.domain.records.passes import RaceStandingRecord
from promptpotter.domain.records.rounds import (
    ArmRecord,
    LevelSeriesRecord,
    RoundClosedRecord,
    RoundProposedRecord,
    WalkRead,
)
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.round import Election, Round, initial_arms, initial_round, initial_rows, sealed
from promptpotter.domain.round_ending import Reelection, RoundEnding
from promptpotter.domain.run_standing import walked_position
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell
from promptpotter.domain.search_point import SHOTS_KEY, JobSearchPoint, braced, unfilled
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.store.archive_queries import buying_cycle
from promptpotter.shared.errors import SendRefusedError
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.bench.cycle import Cycle, RoundContext
    from promptpotter.application.bench.difficulty import DifficultyView
    from promptpotter.application.optimizer_contract import NodeMember, Proposer, RaceSnapshot


def line_series(closing: Round, prior: Sequence[Round], difficulty: DifficultyView) -> LevelSeriesRecord:
    """*closing*'s line read on the δ scale at its close, banked beside the close."""
    line = [*(rr for rr in prior if rr.round < closing.round), closing]
    [series] = difficulty.level_series([line])
    return LevelSeriesRecord(round=closing.round, series=series)


def bank_proposals(round_: RoundContext, proposals: Sequence[Proposal], *, command_id: str | None) -> None:
    """Banked beside what they were composed from; *command_id* is the press whose answer they are, none on a
    proposer's."""
    cycle, rnd, session = round_.cycle, round_.round_num, round_.cycle.session
    key_of = {int(s.id): s.key for s in session.drawn.training}
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    append_record(
        RoundProposedRecord(
            round=rnd,
            proposals=list(proposals),
            walked=cycle.round_state(rnd),
            reads=[
                WalkRead(
                    individual_id=arm.state.individual.id, cells=[key_of[sid] for sid in arm.asked], role=arm.state.role
                )
                for arm in standing.at(rnd).arms.values()
            ],
            opened_on=cycle.difficulty.stamp.reach,
            submitted=command_id is not None,
            command_id=command_id,
        )
    )


async def reread_walk(round_: RoundContext, reads: Sequence[WalkRead]) -> None:
    """A replayed walk makes the reads its first walk made, each a replay off the archive."""
    cycle = round_.cycle
    pool = {s.key: s for s in cycle.session.drawn.training}
    for read in reads:
        arm = cycle.measured(read.individual_id)
        cells = [pool[key] for key in read.cells]
        await measure_reference(round_, arm.individual, cycle.points.measured(arm), cells, role=read.role)


async def measure_reference(
    round_: RoundContext, individual: OptSearchPoint, sp: JobSearchPoint, cells: list[Sample], *, role: ArmRole
) -> ReadArm:
    """A reference read is an arm of the round whoever asked, and a walk of its own: its lines file under an
    ordinal no walk of the arm holds."""
    cycle, rnd = round_.cycle, round_.round_num
    session = cycle.session
    key = ArmKey(individual.id)
    # The walk so far is what its lines file: the arm's state and the ids its openers asked.
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    held = None if (walking := standing.at(rnd).arms.get(key)) is None else walking.state
    kept = NO_CELLS
    # A proposed arm keeps its own state: a read of it adds only its cells' records, and a cell its
    # walk scored already is read off its row, never filed again.
    announce, ordinal = True, standing.walk(rnd, key)
    if walking is not None and not isinstance(held, Proposed | None) and held.role.is_proposal:
        announce = False
        kept = walking.rows.where(lambda cell: walking.rows.scored(cell) and cell.key in {s.key for s in cells})
        cells = [s for s in cells if s.key not in {cell.key for cell in kept}]
    arm = measuring(
        Proposed(role=role, position=walked_position(cycle.rounds, key), individual=individual, built_from=[]),
        sp,
        filed_entry(sp, session),
        walk=ordinal,
        expected=len({*standing.asked(rnd, key), *(int(s.id) for s in cells)}),
        sample_order=[s.id for s in cells],
    )
    # Only an announced walk files its end, so only its skip stands to be replayed.
    skip_at = standing.at(rnd).skipped.get((key, ordinal)) if announce else None
    if announce:
        append_record(ArmRecord(round=rnd, arm=key, state=arm, fold=None))
    walk = None
    if cells:
        opening = WalkOpening(sp, cells, individual.pass_arm, skip_at, walk=ordinal)
        driven = await drive_pass({key: opening}, session, kind=role)
        if (stop := driven.stop) is not None:
            raise stop
        walk = driven.only
    # A partial pass is kept: `RoundPairs.read` pairs each arm on the cells both scored.
    rows = kept if walk is None else kept.filled_from(walk.sheet)
    # The root's origin closes the selection `rows=origin` names: its rows are re-graded under the values filed before
    # it concludes, and its Measured line states their fold.
    at_origin = rnd == 0 and session.hop == session.campaign.root_hop and role is round_.plan.reference.role
    closes = announce and at_origin and bool(session.evaluator.pending)
    if closes:
        rows = _bind_origin(round_, rows)
    read = ReadArm(key, conclude(arm, walk, round_num=rnd), rows)
    if announce:
        fold = cycle.session.basis.fold(rows.cells) if closes else None
        append_record(ArmRecord(round=rnd, arm=key, state=read.state, fold=fold))
    return read


def _bind_origin(round_: RoundContext, rows: CellSheet) -> CellSheet:
    """*rows* re-GRADED under each ``rows=origin`` value they give (`Resolution.over_origin`), nothing re-measured."""
    cycle = round_.cycle
    held = cycle.session.bound_resolution
    if (res := held.over_origin([cell.facts for cell in rows])) is held:
        return rows
    cycle.session = session = cycle.session.on(res)
    session.file_bound_origin()
    # The fitness part's id keys the difficulty ruler, so the round is read on the bound one's.
    cycle.reopen_difficulty()
    return session.evaluator.sheet(cell.facts for cell in rows)


def _drawn(round_: RoundContext, member: NodeMember, kind: type[DemoPool]) -> tuple[Sample, ...]:
    """The one reading of a pool, by its reader's draw: its entries in draw order, none where it draws none."""
    cycle = round_.cycle
    if kind not in round_.optimizer.draws(member):
        return ()
    return cycle.slices.get(kind).drawn({s.key: s for s in cycle.session.drawn.demo})


def _parents(cycle: Cycle, child: OptSearchPoint) -> list[OptSearchPoint]:
    """The individuals *child*'s lineage names: population members first, else arms a closed round measured."""
    carried = {individual.id: individual for individual in cycle.population}
    pool = cycle.measured_pool()
    return [carried[pid] if pid in carried else pool[pid][0] for pid in child.lineage.parent_ids]


def _lineage(round_: RoundContext, _member: NodeMember) -> Lineage:
    cycle, session = round_.cycle, round_.cycle.session

    def stood_on_reading(at: RoundArm) -> PairedReading:
        pairs, rounds = cycle.pairs, cycle.rounds

        def member(key: ArmKey) -> MemberRows:
            rr = next(rr for rr in reversed(rounds) if key in rr.arms)
            arm = rr.arms[key]
            return pairs.member(
                key, cycle.in_run_cells.sheet(key), name=arm_name(key, arm, rr.round), role=None, cut=walked_short(arm)
            )

        return pairs.read(
            member(ArmKey(cycle.parent.id)),
            member(at.arm),
            cell_set=CellSetName.MEASURED_BY_BOTH,
            cells=None,
            measurands=pairs.measurands[:1],
        )

    def reelected(at: RoundArm, reelection: Reelection, reading: ReadPair) -> RoundClosedRecord:
        held = next(rr for rr in cycle.rounds if rr.round == at.round)
        restated = {"leading": at.arm, "ending": RoundEnding.REELECTED, "deciding_pair": reading}
        stated = ended_on(
            Election(**dict(held.election) | restated | {"reelection": reelection, "behind": {}}),
            round=held.round,
            arms=held.arms,
            folds=held.folds,
            caught=held.caught,
            rows=held.held_rows,
            priors=cycle.rounds,
            permanent=session.optimizer.plan.reference.permanent,
        )
        rr = held.model_copy(
            update={
                "election": stated.election,
                "health": stated.health,
                "optimizer_state": held.closed_state.model_copy(update={"population": [held.arms[at.arm].individual]}),
            }
        )
        standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
        return RoundClosedRecord.of(rr, position_of=session.bank.position_of, outlay=standing.rounds[at.round].outlay)

    return Lineage(
        parent=cycle.parent,
        adopted=cycle.adopted.individual,
        origin=cycle.origin,
        population=cycle.population,
        rounds=cycle.sealed_rounds,
        dropped=lambda: sealed(dropped_rounds(session)),
        parents=lambda child: _parents(cycle, child),
        measured=lambda: tuple(individual for individual, _ in cycle.measured_pool().values()),
        own_rows=lambda individual_id: cycle.in_run_cells.sheet(individual_id),
        lift_levels=lambda: session.store.campaigns.lift_levels(session.hop).fitness_lift,
        line_reads=lambda: line_reads(session),
        stood_on_reading=stood_on_reading,
        reelected=reelected,
        # Stood on the last close: a layer fires in the opening of the round after it.
        branch_round=lambda: select_branch_round(
            load_lineage_spine(session.store, session.hop),
            cycle_id=session.cycle_id,
            current_round=cycle.rounds[-1].round,
            origin_id=cycle.origin.id,
        ),
    )


async def measure_parent(round_: RoundContext, individual_id: str, cells: list[Sample]) -> CellSheet:
    arm = round_.cycle.measured(individual_id)
    point = round_.cycle.points.measured(arm)
    return (await measure_reference(round_, arm.individual, point, cells, role=MeasurementRole.PROPOSER)).rows


def _parent(round_: RoundContext, _member: NodeMember) -> Parent:
    cycle, at = round_.cycle, round_.cycle.line_reference
    return Parent(
        point=cycle.parent_point,
        fitness=fold_fitness(next(rr for rr in cycle.rounds if rr.round == at.round).folds.get(at.arm)),
        measure=lambda individual_id, cells: measure_parent(round_, individual_id, cells),
    )


def _ruler(round_: RoundContext, _member: NodeMember) -> Ruler:
    difficulty = round_.cycle.difficulty
    return Ruler(difficulty.ruler, difficulty.judging.frontier, round_.cycle.session.bank.position_of)


def _spend_used_usd() -> float:
    count = (book := require_spend_book("the run's spend")).count()
    if (usd := count.counted.usd) is None:
        raise book.unknown(count, "the run's next send")
    return usd


def _bounds(round_: RoundContext, _member: NodeMember) -> Bounds:
    config, session = round_.cycle.config, round_.cycle.session
    return Bounds(
        elimination_n_min=config.optimization.elimination_n_min,
        admission=round_.optimizer.admission,
        goal=None if session.backend_client.connector.self_optimization else config.goal,
        round_cells=round_.optimizer.round_cells(len(session.drawn.search)),
        budget_rounds=lambda: session.run_budget().rounds,
        spend_cap_usd=lambda: require_spend_book("the run's spend cap").purse.usd,
        spend_used_usd=_spend_used_usd,
    )


def _target(round_: RoundContext, _member: NodeMember) -> Target:
    cycle, session = round_.cycle, round_.cycle.session
    client, bank, inner_runs = session.backend_client, session.bank, dict[str, str | None]()

    def transcript(cell: GradedCell) -> Transcript | None:
        pipeline = cell.facts.pipeline
        if (read := client.connector.cell_transcript) is not None:
            seen = cell.facts.answer or cell.key
            if seen not in inner_runs:
                # Read off the ledgers, never memory: Optimize and Compare read a replay's buyer alike.
                answer, store = cell.facts.answer, session.store
                walk = store.campaigns.walk_campaigns(lifecycle="all")
                buyer = None if answer is None else buying_cycle(store, walk, answer)
                inner_runs[seen] = read(client.workload, buyer, pipeline)
            said = inner_runs[seen]
            return None if said is None else Transcript("INNER RUN", said)
        if trace := pipeline.reasoning_trace:
            return Transcript("MODEL REASONING", trace)
        reply = cell.facts.predicted
        return Transcript("MODEL REPLY", reply) if reply.strip() else None

    def pool_blocks(node: PipelineNode) -> tuple[PoolEntry, ...]:
        assert node.prompt_info is not None
        names = bank.names_on(node.prompt_info.template_variables)
        return tuple(block for block in session.bound_resolution.cycle.blocks if not unfilled(block.text, names))

    def names_said(node: PipelineNode) -> str:
        assert node.prompt_info is not None
        theirs = node.prompt_info.template_variables
        if bank.samples[0].kept_columns or unfilled(cycle.origin.render(node), ("query", "question", *theirs)):
            return f"A prompt here may hold {braced(bank.names_on(theirs))}, filled as it is sent, and no other name."
        return ""

    def nodes_ran() -> frozenset[str] | None:
        # A remote backend's cell stays unobserved: a node its reply leaves out may have answered from a cache.
        if client.connector.in_process_run is None:
            return None
        cells = (cell.facts.pipeline for rnd in cycle.rounds for cell in rnd.results)
        return frozenset(node for pipeline in cells for node in nodes_banked(pipeline)) or None

    return Target(
        schema=session.bound_resolution.chain,
        framing=session.framing,
        demo_split=session.drawn.demo,
        shown=session.drawn.shown,
        measured_unit=client.connector.measured_unit,
        contract_rows=session.evaluator.contract_rows,
        transcript=transcript,
        prompt_delivery=lambda individual: client.connector.prompt_delivery(individual.pipeline_params),
        graded=session.evaluator.graded,
        runtime_failures=cycle.runtime_failures,
        pool_blocks=pool_blocks,
        names_said=names_said,
        nodes_ran=nodes_ran,
    )


def _progress(round_: RoundContext, member: NodeMember) -> Progress:
    rnd = round_.round_num

    def race_standing(snapshot: RaceSnapshot) -> None:
        append_record(
            RaceStandingRecord(
                round=rnd,
                member=member.name,
                current=snapshot.current,
                n_samples=int(snapshot.n_samples),
                p_best=float(snapshot.p_best),
                paired_breakdown=dict(snapshot.paired_breakdown),
            )
        )

    def phase(phase: str, step: Literal["enter", "exit"], act: StepOpened | StepClosed) -> None:
        append_record(PhaseRecord(phase=phase, step=step, round=rnd, act=act))

    return Progress(phase, race_standing)


def _round_panel(round_: RoundContext, _member: NodeMember) -> RoundPanel:
    return RoundPanel(round_.panel.order[: round_.panel.block_size])


class _BenchRead:
    def __init__(self, round_: RoundContext, member: NodeMember) -> None:
        self._round, self._cycle, self._member = round_, round_.cycle, member


class BenchCalls(_BenchRead, Calls):
    def prompt(self, node: str | None = None) -> OptimizerPromptTemplate:
        node, selected = node or self._member.name, self._round.optimizer
        return running_prompt(node, selected.node_config(node), selected.manifest)

    def _context(self, idx: int | None) -> LLMCallContext:
        session, node, round_num = self._cycle.session, self._member.name, self._round.round_num
        return LLMCallContext(
            node=node,
            config=self._round.optimizer.node_config(node),
            template=self.prompt(),
            round_num=round_num,
            cache=session.store.optimizer_reuse,
            # A resume replays its reply, a repeat anywhere else samples.
            seed=self._cycle.rng(round_num, f"{node}:{idx}:request").getrandbits(31),
        )

    async def ask(self, prompt: str | FilledPrompt, idx: int | None = None) -> Replied[str]:
        replied = await llm_call(prompt, context=self._context(idx))
        return Replied(replied.said.content, replied.call_id, replied.node)

    async def answer[M: BaseModel](self, reply: type[M], filled: FilledPrompt) -> Replied[M]:
        bound, _repairs = await answer(self._context(None), reply, filled)
        return bound

    async def ask_each(self, prompts: Mapping[int, str] | Mapping[int, FilledPrompt]) -> list[Replied[str]]:
        asked: list[tuple[int, str | FilledPrompt]] = list(prompts.items())
        places = asyncio.Semaphore(armed_window(self._cycle.session).most(len(asked)))

        async def placed(prompt: str | FilledPrompt, idx: int) -> Replied[str]:
            async with places:
                return await self.ask(prompt, idx)

        landed = await asyncio.gather(*(placed(p, idx) for idx, p in asked), return_exceptions=True)
        replies: list[Replied[str]] = []
        for (idx, prompt), reply in zip(asked, landed, strict=True):
            if isinstance(reply, SendRefusedError):
                reply = await self.ask(prompt, idx)
            if isinstance(reply, BaseException):
                raise reply
            replies.append(reply)
        return replies


class BenchChildren(_BenchRead, Children):
    """The ONE way a child is written, so the bench admits it as it is made; the operator's seat names its *press*."""

    def __init__(self, round_: RoundContext, member: NodeMember, press: str | None = None) -> None:
        super().__init__(round_, member)
        self._press = press

    def _body_failures(self, individual: OptSearchPoint, schema: PipelineSchema) -> list[ValidationFailure]:
        connector = self._cycle.session.backend_client.connector
        delivery = connector.prompt_delivery(individual.pipeline_params)
        return skill_body_failures(individual, schema, delivery, max_lines=connector.prompt_body_max_lines)

    def _arm_refusals(self, individual: OptSearchPoint) -> list[ValidationFailure]:
        """What its backend refuses of *individual* whole, before a cell (`Connector.arm_refusals`), in its words,
        judged as its author's (a proposer's, or an operator's arm): on the loci it wrote, where any is refused."""
        client = self._cycle.session.backend_client
        if (judge := client.connector.arm_refusals) is None:
            return []
        sent = self._cycle.points.job(individual).pipeline_params
        refused = judge(self._cycle.session.store, client.workload.experiment, sent, individual.lineage.author)
        said = [
            ValidationFailure(axis=f"{node}.{key}", value=why[:300], reason=ValidationReason.TYPE_MISMATCH)
            for (node, key), why in refused.items()
        ]
        wrote = {locus for variation in individual.lineage.variations for locus in variation.loci}
        return [vf for vf in said if vf.axis in wrote] or said

    def child(
        self, parents: Sequence[OptSearchPoint], failures: Sequence[ValidationFailure] = (), **write: Unpack[Write]
    ) -> Proposal:
        schema = self._cycle.session.bound_resolution.chain
        built_from, prompt_loci = write.get("built_from", ()), write.get("prompt_loci", {})
        hosted = next((item.node for item in built_from if item.node != self._member.name), self._member.name)
        prompts, config, carried = carried_writes(
            schema,
            writer=cast("Proposer", self._member).variation_mode,
            prompt_loci=prompt_loci,
            overlay=write.get("overlay", {}),
            demo=self._demo_keys(prompt_loci, lambda: parents),
        )
        derived = OptSearchPoint.derive(
            parents,
            schema=schema,
            variation=self._variation(hosted, parents[0], prompts),
            take=write.get("take"),
            changes={**loci_of(config), **prompts},
            changes_description=write.get("changes_description") or "",
        )
        individual = configured(self._cycle.session.store.root.home, derived, schema)
        home, bank = self._cycle.session.store.root.home, self._cycle.session.bank
        admitted = [
            *admission_failures(individual, config, schema, carried=carried, home=home, bank=bank),
            *self._body_failures(individual, schema),
        ]
        convicted = {vf.axis for vf in (*failures, *admitted)}
        admitted += [vf for vf in self._arm_refusals(individual) if vf.axis not in convicted]
        bounded = length_failures(individual, parents[0], self._round.optimizer.length_budget)
        return Proposal(
            individual=individual,
            overlay=config,
            validation_failures=[*bounded, *failures, *admitted],
            built_from=list(built_from),
        )

    def edit(self, proposal: Proposal, **write: Unpack[Write]) -> Proposal:
        schema = self._cycle.session.bound_resolution.chain
        asked = {node: dict(keyed) for node, keyed in write.get("overlay", {}).items()}
        prompt_loci, take = dict(write.get("prompt_loci", {})), write.get("take", {})
        donors = _parents(self._cycle, proposal.individual) if take else []
        for locus, value in taken(donors, take, schema).items():
            if schema.locus_kind(*locus) == "config":
                asked.setdefault(locus.node, {})[locus.key] = value
            else:
                prompt_loci[locus] = value
        prompts, config, carried = carried_writes(
            schema,
            writer=cast("Proposer", self._member).variation_mode,
            prompt_loci=prompt_loci,
            overlay=asked,
            demo=self._demo_keys(prompt_loci, lambda: _parents(self._cycle, proposal.individual)),
        )
        edited = proposal.individual.edited(
            self._variation(self._member.name, proposal.individual, prompts),
            schema=schema,
            changes={**loci_of(config), **prompts},
            donated=take,
            changes_description=write.get("changes_description"),
        )
        individual = configured(self._cycle.session.store.root.home, edited, schema)
        # A verdict on what this edit writes, or on the individual whole, was read for what it replaces.
        written = {at.name for at in (*loci_of(config), *prompts)}
        failures = [
            *(f for f in proposal.validation_failures if f.axis not in written and f.reason not in COLLAPSE_WORDS),
            *carried,
            *overlay_failures(
                config, schema, running=individual.pipeline_params, home=self._cycle.session.store.root.home
            ),
        ]
        if individual.prompts != proposal.individual.prompts:
            # The verdicts its prompts were read for are replaced, never stacked.
            bank = self._cycle.session.bank
            was, now = (
                [*placeholder_failures(point, schema, bank), *self._body_failures(point, schema)]
                for point in (proposal.individual, individual)
            )
            failures = [*(f for f in failures if f not in was), *now]
            if (budget := self._round.optimizer.length_budget) is not None:
                # The verdict its mint booked is replaced, never stacked.
                main = _parents(self._cycle, proposal.individual)[0]
                stale = length_failures(proposal.individual, main, budget)
                fresh = length_failures(individual, main, budget)
                failures = [*(f for f in failures if f not in stale), *fresh]
        # Its backend judged it whole, so an edit replaces that verdict too.
        refused = self._arm_refusals(proposal.individual)
        failures = [f for f in failures if f not in refused]
        convicted = {vf.axis for vf in failures}
        failures += [vf for vf in self._arm_refusals(individual) if vf.axis not in convicted]
        held = proposal.overlay
        merged = {n: {**held.get(n, {}), **config.get(n, {})} for n in (*held, *config)}
        return proposal.model_copy(
            update={
                "individual": individual,
                "overlay": merged,
                "validation_failures": failures,
                "built_from": joined_items(proposal.built_from, list(write.get("built_from", ()))),
            }
        )

    def _demo_keys(self, loci: Mapping[Locus, Any], parents: Callable[[], Sequence[OptSearchPoint]]) -> frozenset[str]:
        """The shots this member may write, asked only where *loci* write one: what it draws of
        the demo pool, else what its child's *parents* hold there (a recombination, read through
        the `Lineage` a member drawing no pool sees: `optimizer_contract.py::_validate`)."""
        member = self._member
        if not (shots := [locus for locus in loci if locus.key == SHOTS_KEY]):
            return frozenset()
        if DemoPool in self._round.optimizer.draws(member):
            return frozenset(s.key for s in _drawn(self._round, member, DemoPool))
        return frozenset(k for p in parents() for at in shots for k in p.prompt(at.node).shots)

    def _variation(self, node: str, base: OptSearchPoint, prompts: Mapping[Locus, Any]) -> Variation:
        """*prompts* laid on *base* by *node*, or by the press the seat took: what a step that asks no model wrote of
        the block pool is said so."""
        if self._press is not None:
            return Variation(by=Author(kind="person", name=self._press))
        optimizer, stood, blocks = self._cycle.session.optimizer, base.loci(), dict[str, list[str]]()
        step = Author(kind="step", name=node_source(optimizer.name, node), model=self._round.optimizer.model(node))
        pool = self._cycle.session.bound_resolution.cycle.blocks if step.model is None else ()
        for at, text in prompts.items():
            if drawn := laid_in(at.key, text, pool) - laid_in(at.key, stood.get(at, ""), pool):
                blocks[at.name] = [f"block {block.id} of {block.source}" for block in pool if block in drawn]
        return Variation(by=step, blocks=blocks)


class BenchReplay(_BenchRead, Replay):
    def rng(self, tag: str = "") -> random.Random:
        return self._cycle.rng(self._round.round_num, f"{self._member.name}{tag}")

    def decide[O](self, inputs: DecisionInputs, outcome: O) -> O:
        self._cycle.pending_decisions.append(
            decision(inputs, outcome, node=self._member.name, round=self._round.round_num)
        )
        return outcome


class BenchParts(_BenchRead, Parts):
    def _compiled(self, text: str) -> CompiledExpression:
        return compile_expression(text, source=f"{self._member.name}'s text")

    def references(self, text: str, arm: ArmKey) -> dict[str, tuple[ArmKey, CellSheet]]:
        session, rnd = self._cycle.session, self._round.round_num
        arms = session.store.campaigns.standing_rounds(session.hop, moment=None).at(rnd).arms
        out: dict[str, tuple[ArmKey, CellSheet]] = {}
        for name in self._compiled(text).aggregates:
            if name == "parent":
                lineage = arms[arm].state.individual.lineage
                if len(lineage.parent_ids) != 1:
                    raise ValueError(f"{text!r} reads arm {arm[:8]}'s parent, and it has {len(lineage.parent_ids)}")
                reference = ArmKey(lineage.parent_ids[0])
                if (filed := arms.get(reference)) is None or not filed.rows:
                    raise LookupError(
                        f"{text!r} reads arm {arm[:8]} against its {name} {reference[:8]}, which filed no cell in "
                        f"round {rnd}"
                    )
                out[name] = reference, session.evaluator.graded(filed.rows.cells)
        return out

    def read(
        self,
        text: str,
        arm: ArmKey,
        cells: Iterable[GradedCell],
        *,
        rival: Iterable[GradedCell] | None = None,
        walked: Mapping[ArmKey, Sequence[GradedCell]] | None = None,
    ) -> PartReading:
        session = self._cycle.session
        evaluator = session.evaluator
        compiled = self._compiled(text)
        held: dict[str, Selected] = {name: rows for name, (_, rows) in self.references(text, arm).items()}
        if rival is not None:
            held["rival"] = evaluator.graded(rival)
        if "initial" in compiled.aggregates:
            standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
            held["initial"] = self._initial(standing, walked or {})
        return compiled.read(evaluator.graded(cells), **held)

    def read_field(
        self,
        text: str,
        field: Mapping[ArmKey, Iterable[GradedCell]],
        adopted: Iterable[GradedCell] | None,
        *,
        admission: float | None = None,
    ) -> dict[ArmKey, PartReading]:
        evaluator = self._cycle.session.evaluator
        held: dict[str, Selected] = {} if adopted is None else {"adopted": evaluator.graded(adopted)}
        members = {key: evaluator.graded(cells) for key, cells in field.items()}
        compiled = self._compiled(text)
        return compiled.read_field(members, held, admission=admission)

    def _initial(
        self, standing: StandingRounds, walked: Mapping[ArmKey, Sequence[GradedCell]]
    ) -> tuple[CellSheet, ...]:
        """`initial`'s rows: a closed round's off the line, else the live round's as its race took them (the
        ledger's lines run ahead of the look being read), each arm a node of `initial_population` made."""
        cycle, rnd = self._cycle, self._round.round_num
        evaluator = cycle.session.evaluator
        made_by = cycle.session.optimizer.initial_sources
        if initial_round(cycle.closed_rounds, rnd) != rnd:
            sheets = initial_rows(cycle.closed_rounds, cycle.closed_rounds[-1], made_by)
            return tuple(evaluator.graded(sheet.cells) for sheet in sheets)
        live = {key: arm.state for key, arm in standing.at(rnd).arms.items()}
        return tuple(evaluator.graded(walked[key]) for key in initial_arms(live, made_by) if key in walked)


_READS: dict[type[CycleRead], Callable[[RoundContext, NodeMember], CycleRead]] = {
    Parts: BenchParts,
    Lineage: _lineage,
    Parent: _parent,
    Ruler: _ruler,
    Bounds: _bounds,
    Target: _target,
    Calls: BenchCalls,
    Children: BenchChildren,
    Replay: BenchReplay,
    Progress: _progress,
    RoundPanel: _round_panel,
}


def node_context(round_: RoundContext, member: NodeMember) -> NodeContext:
    cycle = round_.cycle
    return NodeContext(
        _member=member,
        round_num=round_.round_num,
        _selected=lambda: round_.optimizer,
        _read=lambda kind, reader: _READS[kind](round_, reader),
        _slice=cycle.slices.get,
        _put=cycle.slices.put,
        _output=cycle.output,
        _emit=cycle.emit,
        _drawn=lambda reader, kind: _drawn(round_, round_.optimizer.draw_owner(reader, kind), kind),
        record=append_record,
    )
