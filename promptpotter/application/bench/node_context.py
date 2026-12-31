import asyncio
import random
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, Literal, cast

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
    Dropped,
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
from promptpotter.domain.arms import (
    ArmRole,
    Proposal,
    Proposed,
    Replied,
    ReplyItem,
    arm_name,
    joined_items,
    walked_short,
)
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import RunGoal
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.cycle_state import StandingRounds
from promptpotter.domain.evaluator import PartReading
from promptpotter.domain.failures import COLLAPSE_WORDS, RuntimeFailure, ValidationFailure, ValidationReason
from promptpotter.domain.fork import ForkDecline
from promptpotter.domain.l4.proxies import nodes_banked
from promptpotter.domain.opt_search_point import (
    Author,
    EvidenceGrounding,
    Locus,
    OptSearchPoint,
    Variation,
    loci_of,
    node_source,
    taken,
)
from promptpotter.domain.optimizer_state import RoundOutput, StatePart, StateSlice
from promptpotter.domain.optimizer_template import FilledPrompt, OptimizerPromptTemplate
from promptpotter.domain.paired_reading import CellSetName, PairedReading, ReadPair, RoundArm
from promptpotter.domain.phase_acts import CellFormula, FitnessFact, StepClosed, StepOpened, fold_fitness
from promptpotter.domain.pipeline_schema import PipelineNode, PipelineSchema
from promptpotter.domain.pool import DemoPool, PoolEntry, laid_in
from promptpotter.domain.records import CycleRecord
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
from promptpotter.domain.ruler import AbilityReading, DeltaRuler, UnreadAbility
from promptpotter.domain.run_standing import walked_position
from promptpotter.domain.scoring import NO_CELLS, CellSheet, GradedCell
from promptpotter.domain.search_point import SHOTS_KEY, JobSearchPoint, TaskDecomposition, braced, unfilled
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.value_tree import Delivery
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.store.archive_queries import buying_cycle
from promptpotter.shared.errors import SendRefusedError
from promptpotter.shared.measurement_context import MeasurementRole

if TYPE_CHECKING:
    from promptpotter.application.bench.cycle import Cycle, RoundContext
    from promptpotter.application.bench.difficulty import DifficultyView
    from promptpotter.application.optimizer_contract import Controller, NodeMember, Proposer, RaceSnapshot


def line_series(closing: Round, prior: Sequence[Round], difficulty: DifficultyView) -> LevelSeriesRecord:
    """*closing*'s line read on the δ scale at its close, banked beside the close."""
    line = [*(rr for rr in prior if rr.round < closing.round), closing]
    [series] = difficulty.level_series([line])
    return LevelSeriesRecord(round=closing.round, series=series)


def bank_proposals(round_: RoundContext, proposals: Sequence[Proposal], *, command_id: str | None) -> None:
    """Banked beside what they were composed from; *command_id* is the press whose answer they are, none on a
    proposer's."""
    cycle, rnd, session = round_.cycle, round_.round_num, round_.cycle.session
    key_of = {int(s.id): s.key for s in session.drawn.search}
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
    pool = {s.key: s for s in cycle.session.drawn.search}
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
    # The composite part's id keys the difficulty ruler, so the round is read on the bound one's.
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


class _BenchRead:
    def __init__(self, round_: RoundContext, member: NodeMember) -> None:
        self._round = round_
        self._cycle = round_.cycle
        self._member = member

    def prompt_delivery(self, individual: OptSearchPoint) -> Delivery:
        """Read off *individual*'s own params: they choose whether its body ships as a `SKILL.md`."""
        return self._cycle.session.backend_client.connector.prompt_delivery(individual.pipeline_params)

    def _body_failures(self, individual: OptSearchPoint, schema: PipelineSchema) -> list[ValidationFailure]:
        connector = self._cycle.session.backend_client.connector
        return skill_body_failures(
            individual, schema, self.prompt_delivery(individual), max_lines=connector.prompt_body_max_lines
        )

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


class BenchLineage(_BenchRead, Lineage):
    @property
    def parent(self) -> OptSearchPoint:
        return self._cycle.parent

    @property
    def adopted(self) -> OptSearchPoint:
        return self._cycle.adopted.individual

    @property
    def origin(self) -> OptSearchPoint:
        return self._cycle.origin

    @property
    def population(self) -> Sequence[OptSearchPoint]:
        return self._cycle.population

    def parents(self, child: OptSearchPoint) -> list[OptSearchPoint]:
        return _parents(self._cycle, child)

    @property
    def measured(self) -> tuple[OptSearchPoint, ...]:
        return tuple(individual for individual, _ in self._cycle.measured_pool().values())

    def own_rows(self, individual_id: str) -> CellSheet:
        return self._cycle.in_run_cells.sheet(individual_id)

    @property
    def lift_levels(self) -> Mapping[str, float]:
        session = self._cycle.session
        return session.store.campaigns.lift_levels(session.hop).fitness_lift

    @property
    def rounds(self) -> Sequence[Round]:
        return self._cycle.sealed_rounds

    @property
    def line_reads(self) -> Mapping[str, int]:
        return line_reads(self._cycle.session)

    def stood_on_reading(self, at: RoundArm) -> PairedReading:
        cycle = self._cycle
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

    def reelected(self, at: RoundArm, reelection: Reelection, reading: ReadPair) -> RoundClosedRecord:
        cycle = self._cycle
        session = cycle.session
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
            permanent=cycle.session.optimizer.plan.reference.permanent,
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

    def branch_round(self, *, changing: bool) -> int | ForkDecline:
        return select_branch_round(
            load_lineage_spine(self._cycle.session.store, self._cycle.session.hop),
            cycle_id=self._cycle.session.cycle_id,
            # The last close: a layer fires in the opening of the round after it.
            current_round=self._cycle.rounds[-1].round,
            origin_id=self.origin.id,
            changing=changing,
        )


class BenchDropped(_BenchRead, Dropped):
    def rounds(self) -> Sequence[Round]:
        return sealed(dropped_rounds(self._cycle.session))


class BenchParent(_BenchRead, Parent):
    @property
    def point(self) -> JobSearchPoint:
        return self._cycle.parent_point

    @property
    def fitness(self) -> FitnessFact | None:
        at = self._cycle.line_reference
        return fold_fitness(next(rr for rr in self._cycle.rounds if rr.round == at.round).folds.get(at.arm))

    async def measure(self, individual_id: str, cells: list[Sample]) -> CellSheet:
        arm = self._cycle.measured(individual_id)
        read = await measure_reference(
            self._round, arm.individual, self._cycle.points.measured(arm), cells, role=MeasurementRole.PROPOSER
        )
        return read.rows


class BenchRuler(_BenchRead, Ruler):
    @property
    def delta_ruler(self) -> DeltaRuler | None:
        return self._cycle.difficulty.ruler

    def frontier(self, sheet: CellSheet) -> AbilityReading | UnreadAbility | None:
        return self._cycle.difficulty.judging.frontier(sheet)

    @property
    def position_of(self) -> Mapping[str, int]:
        return self._cycle.session.bank.position_of


class BenchBounds(_BenchRead, Bounds):
    @property
    def elimination_n_min(self) -> int:
        return self._cycle.config.optimization.elimination_n_min

    @property
    def admission(self) -> float | None:
        return self._round.optimizer.admission

    @property
    def goal(self) -> RunGoal | None:
        outer = self._cycle.session.backend_client.connector.self_optimization
        return None if outer else RunGoal.of(self._cycle.config)

    @property
    def budget_rounds(self) -> int | None:
        return self._cycle.session.run_budget().rounds

    @property
    def round_cells(self) -> int:
        return self._round.optimizer.round_cells(len(self._cycle.session.drawn.search))

    def spend_cap_usd(self) -> float | None:
        return require_spend_book("the run's spend cap").purse.usd

    def spend_used_usd(self) -> float:
        count = (book := require_spend_book("the run's spend")).count()
        if (usd := count.counted.usd) is None:
            raise book.unknown(count, "the run's next send")
        return usd


class BenchTarget(_BenchRead, Target):
    def __init__(self, round_: RoundContext, member: NodeMember) -> None:
        super().__init__(round_, member)
        self._inner_runs: dict[str, str | None] = {}

    def transcript(self, cell: GradedCell) -> Transcript | None:
        pipeline = cell.facts.pipeline
        client = self._cycle.session.backend_client
        if (read := client.connector.cell_transcript) is not None:
            seen = cell.facts.answer or cell.key
            if seen not in self._inner_runs:
                # Read off the ledgers, never memory: Optimize and Compare read a replay's buyer alike.
                answer, store = cell.facts.answer, self._cycle.session.store
                walk = store.campaigns.walk_campaigns(lifecycle="all")
                buyer = None if answer is None else buying_cycle(store, walk, answer)
                self._inner_runs[seen] = read(client.workload, buyer, pipeline)
            said = self._inner_runs[seen]
            return None if said is None else Transcript("INNER RUN", said)
        if trace := pipeline.reasoning_trace:
            return Transcript("MODEL REASONING", trace)
        reply = cell.facts.predicted
        return Transcript("MODEL REPLY", reply) if reply.strip() else None

    @property
    def schema(self) -> PipelineSchema:
        return self._cycle.session.bound_resolution.chain

    @property
    def prompt_node(self) -> PipelineNode:
        (node,) = self.schema.prompt_nodes()
        return node

    @property
    def framing(self) -> TaskDecomposition:
        return self._cycle.session.framing

    @property
    def demo_split(self) -> tuple[Sample, ...]:
        return self._cycle.session.drawn.demo

    @property
    def measured_unit(self) -> MeasuredUnit:
        return self._cycle.session.backend_client.connector.measured_unit

    def graded(self, cells: Iterable[GradedCell]) -> CellSheet:
        return self._cycle.session.evaluator.graded(cells)

    @property
    def composite_text(self) -> str | None:
        formula = CellFormula.of(self._cycle.session.evaluator)
        return formula.formula if formula.overridden else None

    @property
    def contract_rows(self) -> tuple[str, ...]:
        return self._cycle.session.evaluator.contract_rows

    def runtime_failures(self) -> list[RuntimeFailure]:
        return self._cycle.runtime_failures()

    def pool_blocks(self, node: PipelineNode) -> tuple[PoolEntry, ...]:
        assert node.prompt_info is not None
        session = self._cycle.session
        names = session.bank.names_on(node.prompt_info.template_variables)
        return tuple(block for block in session.bound_resolution.cycle.blocks if not unfilled(block.text, names))

    def names_said(self, node: PipelineNode) -> str:
        assert node.prompt_info is not None
        bank, theirs = self._cycle.session.bank, node.prompt_info.template_variables
        if bank.samples[0].kept_columns or unfilled(self._cycle.origin.render(node), ("query", "question", *theirs)):
            return f"A prompt here may hold {braced(bank.names_on(theirs))}, filled as it is sent, and no other name."
        return ""

    @property
    def nodes_ran(self) -> frozenset[str] | None:
        # A remote backend's cell stays unobserved: a node its reply leaves out may have answered from a cache.
        if self._cycle.session.backend_client.connector.in_process_run is None:
            return None
        cells = (cell.facts.pipeline for rnd in self._cycle.rounds for cell in rnd.results)
        return frozenset(node for pipeline in cells for node in nodes_banked(pipeline)) or None


class BenchCalls(_BenchRead, Calls):
    """Its own node's model, called under the run's ledger and reuse cache."""

    def prompt(self, node: str | None = None) -> OptimizerPromptTemplate:
        node, selected = node or self._member.name, self._round.optimizer
        return running_prompt(node, selected.node_config(node), selected.manifest)

    def levers(self, node: str | None = None) -> dict[str, Any]:
        return self._round.optimizer.levers(node or self._member.name)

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

    async def ask(self, prompt: str, idx: int | None = None) -> Replied[str]:
        replied = await llm_call([{"role": "user", "content": prompt}], context=self._context(idx))
        return Replied(replied.said.content, replied.call_id, replied.node)

    async def answer[M: BaseModel](
        self, reply: type[M], filled: FilledPrompt, *, response_schema: dict[str, Any] | None = None
    ) -> Replied[M]:
        bound, _repairs = await answer(self._context(None), reply, filled, response_schema=response_schema)
        return bound

    async def ask_each(self, prompts: Mapping[int, str]) -> list[Replied[str]]:
        places = asyncio.Semaphore(armed_window(self._cycle.session).most(len(prompts)))

        async def placed(prompt: str, idx: int) -> Replied[str]:
            async with places:
                return await self.ask(prompt, idx)

        landed = await asyncio.gather(*(placed(p, idx) for idx, p in prompts.items()), return_exceptions=True)
        replies: list[Replied[str]] = []
        for (idx, prompt), reply in zip(prompts.items(), landed, strict=True):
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

    def child(
        self,
        parents: Sequence[OptSearchPoint],
        *,
        overlay: dict[str, dict[str, Any]] | None = None,
        failures: Sequence[ValidationFailure] = (),
        take: Mapping[Locus, int] | None = None,
        prompt_loci: Mapping[Locus, Any] | None = None,
        changes_description: str = "",
        evidence_grounding: EvidenceGrounding | None = None,
        targets_rows: Sequence[int] = (),
        built_from: Sequence[ReplyItem] = (),
    ) -> Proposal:
        schema = self._cycle.session.bound_resolution.chain
        hosted = next((item.node for item in built_from if item.node != self._member.name), self._member.name)
        asked = overlay or {}
        prompts, config, carried = carried_writes(
            schema,
            writer=cast("Proposer", self._member).variation_mode,
            prompt_loci=prompt_loci or {},
            overlay=asked,
            demo=self._demo_keys(prompt_loci or {}, lambda: parents),
        )
        derived = OptSearchPoint.derive(
            parents,
            schema=schema,
            variation=self._variation(hosted, parents[0], prompts),
            take=take,
            changes={**loci_of(config), **prompts},
            changes_description=changes_description,
            evidence_grounding=evidence_grounding,
            targets_rows=targets_rows,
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

    def edit(
        self,
        proposal: Proposal,
        *,
        prompt_loci: Mapping[Locus, Any] | None = None,
        overlay: dict[str, dict[str, Any]] | None = None,
        take: Mapping[Locus, int] | None = None,
        changes_description: str | None = None,
        built_from: Sequence[ReplyItem] = (),
    ) -> Proposal:
        schema = self._cycle.session.bound_resolution.chain
        asked = {node: dict(keyed) for node, keyed in (overlay or {}).items()}
        prompt_loci = dict(prompt_loci or {})
        donors = _parents(self._cycle, proposal.individual) if take else []
        for locus, value in taken(donors, take or {}, schema).items():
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
            donated=take or {},
            changes_description=changes_description,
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
                "built_from": joined_items(proposal.built_from, list(built_from)),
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
    """What a resume re-derives as the run first did: its seeded draws and its decisions."""

    def rng(self, tag: str = "") -> random.Random:
        return self._cycle.rng(self._round.round_num, f"{self._member.name}{tag}")

    def decide[O](self, inputs: DecisionInputs, outcome: O) -> O:
        self._cycle.pending_decisions.append(
            decision(inputs, outcome, node=self._member.name, round=self._round.round_num)
        )
        return outcome


class BenchProgress(_BenchRead, Progress):
    """What the operator watches it do: its phases and its race's standing."""

    def phase(self, phase: str, step: Literal["enter", "exit"], act: StepOpened | StepClosed) -> None:
        append_record(PhaseRecord(phase=phase, step=step, round=self._round.round_num, act=act))

    def race_standing(self, snapshot: RaceSnapshot) -> None:
        append_record(
            RaceStandingRecord(
                round=self._round.round_num,
                member=self._member.name,
                current=snapshot.current,
                n_samples=int(snapshot.n_samples),
                p_best=float(snapshot.p_best),
                paired_breakdown=dict(snapshot.paired_breakdown),
            )
        )


class BenchRoundPanel(_BenchRead, RoundPanel):
    def block(self) -> list[Sample]:
        panel = self._round.panel
        return panel.order[: panel.block_size]


class BenchParts(_BenchRead, Parts):
    """A knob's text read on the round's filed rows, graded by the session's evaluator."""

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


_IMPLEMENTED: dict[type[CycleRead], type[_BenchRead]] = {
    Parts: BenchParts,
    Lineage: BenchLineage,
    Dropped: BenchDropped,
    Parent: BenchParent,
    Ruler: BenchRuler,
    Bounds: BenchBounds,
    Target: BenchTarget,
    Calls: BenchCalls,
    Children: BenchChildren,
    Replay: BenchReplay,
    Progress: BenchProgress,
    RoundPanel: BenchRoundPanel,
}


class BenchContext(NodeContext):
    def __init__(self, round_: RoundContext, member: NodeMember) -> None:
        self._round = round_
        self._member = member

    @property
    def node(self) -> str:
        return self._member.name

    def read[R: CycleRead](self, kind: type[R]) -> R:
        if kind not in self._member.sees:
            raise KeyError(f"{self.node!r} reads the cycle's {kind.__name__} and does not see it")
        return cast("R", _IMPLEMENTED[kind](self._round, self._member))

    @property
    def round_num(self) -> int:
        return self._round.round_num

    def knobs[T: StrictModel](self, kind: type[T]) -> T:
        return self._round.optimizer.reached_knobs(self._member, kind)

    def fire[M](self, member: type[M]) -> tuple[M, NodeContext]:
        if member not in cast("Controller", self._member).fires:
            raise KeyError(f"{self.node!r} fires {member.__name__} and does not declare it")
        fired = self._round.optimizer.member(self.row(member))
        return cast("M", fired), BenchContext(self._round, fired)

    def row(self, member: type) -> str:
        return self._round.optimizer.roster_one(member)

    def _declares(self, kind: type[StatePart], *, writes: bool) -> None:
        member = self._member
        if kind not in (member.writes if writes else member.reads | member.writes):
            verb = "writes" if writes else "reads"
            raise KeyError(f"{self.node!r} {verb} the {kind.kind!r} state and does not declare it")

    def slice[S: StateSlice](self, kind: type[S]) -> S:
        self._declares(kind, writes=False)
        return self._round.cycle.slices.get(kind)

    def put(self, value: StateSlice) -> None:
        self._declares(type(value), writes=True)
        self._round.cycle.slices.put(value)

    def recall[O: RoundOutput](self, kind: type[O], round_num: int) -> O:
        self._declares(kind, writes=False)
        return self._round.cycle.output(kind, round_num)

    def emit(self, output: RoundOutput) -> None:
        self._declares(type(output), writes=True)
        self._round.cycle.emit(output, self.round_num)

    def record(self, *records: CycleRecord) -> None:
        if records:
            append_record(*records)

    def drawn(self, kind: type[DemoPool]) -> tuple[Sample, ...]:
        owner = self._round.optimizer.draw_owner(self._member, kind)
        return _drawn(self._round, owner, kind)
