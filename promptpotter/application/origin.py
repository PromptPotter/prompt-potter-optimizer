from __future__ import annotations

from dataclasses import dataclass, replace
from typing import ClassVar

from promptpotter.application import optimizer_contract as contract
from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.bench.held_out import measure_noise_floor
from promptpotter.application.bench.line import LaunchWord, bench_origin, declare_line_bench
from promptpotter.application.bench.task_context import campaign_framing
from promptpotter.application.datasets.authored import DatasetDefinition
from promptpotter.application.datasets.loaders import sample_dataset
from promptpotter.application.datasets.prompts import StartLayer, starting_prompts
from promptpotter.application.initialization.scoring_scope import scorer_setup
from promptpotter.application.optimizer_contract import NodeContext, ReadArm
from promptpotter.application.optimizer_manifest import ReferenceRead, RoundPlan
from promptpotter.application.pipeline_resolve import configured
from promptpotter.application.scoring.arm_states import conclude, measuring
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.application.scoring.formula.compiler import (
    DIALS_KEY,
    campaign_terms,
    origin_anchors,
    parse_dials,
    realize_dials,
)
from promptpotter.application.scoring.walk import filed_entry
from promptpotter.application.session import Session
from promptpotter.domain.arm_reading import DisplayMetric
from promptpotter.domain.arms import ArmPosition, Concluded, Proposed
from promptpotter.domain.bank import Sample
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.opt_search_point import OptSearchPoint, VariationMode
from promptpotter.domain.origin_panel import RoundEnding
from promptpotter.domain.phases import CampaignPhase, StopReason
from promptpotter.domain.pipeline_overlay import overlay_is_locked_axis_only
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.records.decision import OriginGatePass, decision
from promptpotter.domain.records.lineage import OPERATOR_ORIGIN_SOURCES, CycleStart, OriginSource
from promptpotter.domain.records.run_wiring import ScoringLockedRecord
from promptpotter.domain.results_health import health_reading, origin_said
from promptpotter.domain.round import Round
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.store.dataset_access import ORIGIN_FILE
from promptpotter.infrastructure.store.read_model import Moment
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.measurement_context import MeasurementRole

ORIGIN_POSITION = ArmPosition(round=0, idx=0, total=1)


@dataclass(frozen=True)
class CheckInSeat(contract.Sampler, contract.Proposer, contract.Selector):
    """Check-in's one member, the bench's own (`OPERATOR_SEAT`'s precedent): round 0's cells."""

    # A fork's edge cells (`edge_cells`), else the prefix of the line's search split.
    cells: list[Sample]
    name: ClassVar[str] = "check_in_seat"
    kind: ClassVar[NodeKind] = NodeKind.ALGORITHM
    size_knob: ClassVar[None] = None
    proposes: ClassVar[contract.Proposing] = "opens"
    variation_mode: ClassVar[VariationMode] = "operator"
    elects_on: ClassVar[DisplayMetric] = "fitness"
    elects_partial: ClassVar[bool] = False

    def drawn(self, _knobs: object, search: int, _pipeline: str) -> contract.DrawSize:
        return contract.DrawSize(cells=min(len(self.cells), search), block_size=1)

    def draw(self, _ctx: NodeContext, _pool: list[Sample]) -> contract.RoundSamples:
        cells = self.cells
        return contract.RoundSamples(cells=cells, order=[], block_size=max(len(cells), 1))

    def opening(self, _ctx: NodeContext, bench: contract.RoundOpening) -> contract.RoundOpening:
        return replace(bench, arms=0)

    async def propose(self, _ctx: NodeContext, _given: contract.Proposals) -> contract.Proposals:
        return contract.Proposals([])

    def select(self, _ctx: NodeContext, measured: contract.MeasuredRound) -> contract.Selection:
        adopted = RoundEnding.ADOPTED
        return contract.Selection(measured.parent.key, adopted, 0, verdict_reason=None, ranked=())


def checkin_plan(cycle: Cycle) -> RoundPlan:
    """Round 0's, gated, then its noise floor, on the cells a fork's edge measured, else the
    search's prefix: it runs at any round number."""
    session, config = cycle.session, cycle.config
    search = list(session.state.scoring.partition.search)
    edge = edge_cells(session, cycle.origin)
    cells = (
        sample_dataset(search, config.sp_budget_origin)
        if edge is None
        else [s for s in search if s.key in edge]
    )
    member = CheckInSeat(cells)
    return replace(
        cycle.session.optimizer.plan,
        initial_population=(),
        gate="off",
        sampler=member,
        proposers=(member,),
        eliminator=None,
        selector=member,
        survivor=None,
        adapters=(),
        controller=None,
        reference=ReferenceRead(MeasurementRole.ORIGIN, CampaignPhase.ORIGIN, permanent=True),
        crown="origin_gate",
        verify="noise_floor",
    )


async def origin_gate(ctx: RoundContext, result: Round, _cut: StopLoop | None) -> None:
    """A strict gate's unhealthy origin halts its round unclosed, unless a pass stands or the
    launch resumes that halt (the operator's override, banked); approval opens the line's bench.
    Every launch asks it: at round 0's crown, or replayed at the loop's start (`run_round_loop`)."""
    cycle, health = ctx.cycle, result.health
    session, config = cycle.session, cycle.config
    # Its two readings, each by name: an unclean pipeline, and an origin no reply of which is right.
    words: list[str] = []
    if (reading := health_reading(ctx.round_num, health)) is not None:
        words.append(f"{reading.title}: {reading.advice}")
    if (start := result.start) is not None and start.none_right:
        said = origin_said(start, health)
        assert said is not None, "an origin read none right says so"
        words.append(f"{said.label}: {said.detail}")
    if (
        config.optimization.origin_gate == "strict"
        and words
        and not origin_gate_passed(session, ctx.round_num)
    ):
        halt = StopReason.ORIGIN_GATE
        if session.store.campaigns.read(session.hop, CYCLE_FACTS).resumed_ending is not halt:
            error = f" Last error: {health.last_error}" if health.last_error else ""
            raise StopLoop(halt, detail=" ".join(words) + error)
        append_record(
            decision(OriginGatePass(by="resume"), "proceed", node=None, round=ctx.round_num)
        )
    # Approved: the origin's bench pass, priced aside under the search's ceiling; the bench declared.
    if config.bench_trigger != "manual" and session.state.scoring.partition.bench:
        book = require_spend_book("the bench's set-aside")
        cycle.bench_passes = await bench_origin(
            session, cycle.points.job(cycle.origin), origin_id=cycle.origin.id
        )
        if cycle.bench_passes is not None and book.binds("bench"):
            passes = cycle.bench_passes
            paid_by = session.backend_client.cells_paid_by(session.pipeline_params)
            book.set_aside(passes.reserve_usd, passes.reserve_tokens, paid_by=paid_by)
    declare_line_bench(session, launch=LaunchWord(ending=None))


def origin_gate_passed(session: Session, round_num: int) -> bool:
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    return any(isinstance(d.inputs, OriginGatePass) for d in standing.decisions.get(round_num, ()))


async def noise_floor(cycle: Cycle, result: Round) -> None:
    """Check-in's post-close pass: the origin re-scored fresh, never on an overridden gate."""
    replicates = cycle.config.origin_replicates
    if replicates is None or origin_gate_passed(cycle.session, result.round):
        return
    await measure_noise_floor(cycle.session, cycle.points.job(cycle.origin), replicates)


def lock_criterion(ctx: RoundContext, read: ReadArm) -> ReadArm:
    """Locked once, on the seat's read; *read* is re-GRADED under it and re-seated, nothing
    re-measured. ``pipeline_resolve.py::cycle_config`` reads the record back."""
    cycle, session = ctx.cycle, ctx.cycle.session
    block = cycle.config.scoring
    if not isinstance(block, dict) or DIALS_KEY not in block:
        return read
    terms = campaign_terms(session.backend_client.connector)
    formula = realize_dials(
        parse_dials(block[DIALS_KEY], terms), origin_anchors(read.rows, terms), terms
    )
    locked = {k: v for k, v in block.items() if k != DIALS_KEY} | {"per_cell": formula}
    append_record(ScoringLockedRecord(declared=dict(block), locked=locked))
    # The lock is the cycle's resolution from here, as `cycle_config` reads the record back.
    res = session.bound_resolution.configured_as(
        cycle.config.model_copy(update={"scoring": locked})
    )
    cycle.session = session = replace(session, resolution=res)
    session.state.scoring = scorer_setup(session, res, partition=session.state.scoring.partition)
    # The scorer's id keys the difficulty ruler, so round 0 is read on the locked one's.
    cycle.reopen_difficulty()
    sheet = session.state.scoring.scorer.sheet(cell.facts for cell in read.rows)
    return ReadArm(read.key, read.state, sheet)


def edge_cells(session: Session, origin: OptSearchPoint) -> frozenset[str] | None:
    """The cells a fork's edge arm measured, where *origin* measures what it did: its round 0
    re-walks them, so C0 stands on the cells the operator forked. ``None`` re-draws the prefix."""
    # A non-locked param edit changes what the origin measures → re-draw.
    start = session.bound_resolution.cycle.own_start
    if start and start.pipeline_overlay and not overlay_is_locked_axis_only(start.pipeline_overlay):
        return None
    store = session.store.campaigns
    index = store.load(session.hop, moment=None)
    if (
        index is None
        or index.fork is None
        or (parent := index.parent_cycle_id) is None
        or index.forked_at_offset is None
    ):
        return None
    named = index.fork.from_candidate
    parent_hop = CycleHop(campaign_id=session.campaign_id, cycle_id=parent)
    parent_round = closed_round(
        session.store,
        parent_hop,
        named.round,
        session.state.scoring.scorer,
        # The parent as the fork cut it: its line through the FORK_CUT, which the mint names.
        moment=Moment(store.ledger(parent_hop), index.forked_at_offset - 1),
    )
    if parent_round is None:
        return None
    cand, rows = parent_round.arms.get(named.arm), parent_round.rows(named.arm)
    # An operator edit changes the render or the shots → re-draw; so does a short or unfolded arm.
    if (
        not isinstance(cand, Concluded)
        or named.arm not in parent_round.folds
        or len(rows) < cand.expected_samples
        or origin.prompts != cand.individual.prompts
    ):
        return None
    return frozenset(cell.key for cell in rows)


_START_ORIGIN_LINEAGE = {
    OriginSource.FORK_START: "Operator-steered fork — edited searchpoint as origin",
    OriginSource.CAMPAIGN_ORIGIN: "Fresh campaign minted from a chosen prior origin",
}
assert set(_START_ORIGIN_LINEAGE) == OPERATOR_ORIGIN_SOURCES

_START_LAYER_LINEAGE: dict[StartLayer, str] = {
    "served": "the backend's served start",
    "dataset": f"the dataset's {ORIGIN_FILE}",
}


def resolve_origin_opt_search_point(
    dataset: DatasetDefinition | None = None,
    *,
    start: CycleStart | None = None,
    pipeline_params: PipelineParams,
    schema: PipelineSchema,
) -> OptSearchPoint:
    """Start → each prompt node's served start under its ``origin.yaml`` → empty."""
    origin: OptSearchPoint | None = None
    if start is not None and start.origin_prompts:
        # A step bearing no prompt reads none: a check-in seeds every active step alike.
        borne = {node.name for node in schema.prompt_nodes()}
        prompts = {n: p for n, p in start.origin_prompts.items() if n in borne}
        origin = OptSearchPoint(prompts=prompts).as_origin(
            changes_description=_START_ORIGIN_LINEAGE[start.origin_source]
        )
    elif (starting := starting_prompts(dataset, schema.prompt_nodes())).prompts:
        laid = " over ".join(_START_LAYER_LINEAGE[layer] for layer in reversed(starting.laid_by))
        origin = OptSearchPoint(prompts=starting.prompts).as_origin(
            changes_description=f"Origin from {laid} ({', '.join(starting.prompts)})"
        )
    if origin is None:
        origin = OptSearchPoint().as_origin(
            changes_description="Origin (no starting prompt — param-only optimization)"
        )
    return configured(origin.model_copy(update={"pipeline_params": pipeline_params}), schema)


def launch_origin(session: Session, dataset: list[Sample]) -> tuple[Concluded, TaskDecomposition]:
    """Round 0's head before its walk, unmeasured, and the framing it is read under. Check-in's
    plan walks it after INIT closes (`checkin_plan`); a line whose round 0 closed replays it."""
    cycle = session.bound_resolution.cycle
    campaign_config = cycle.config
    resolved_origin = resolve_origin_opt_search_point(
        dataset=session.dataset,
        start=cycle.origin,
        pipeline_params=session.pipeline_params,
        schema=session.bound_resolution.chain,
    )
    # The SAME read identity uses; handed in, it could be a value the cycle id never saw.
    framing = campaign_framing(session.store, campaign_config, session.dataset)
    sp = session.points(framing).job(resolved_origin)
    # Never infer "no program" from an empty searchpoint: the L4 outer origin's is empty too.
    dials = isinstance(campaign_config.scoring, dict) and DIALS_KEY in campaign_config.scoring
    if not dataset and dials:
        raise PayloadInvalidError(
            "the campaign declares scoring dials, and dials are anchored on the origin's "
            "measured cells — this origin measures none. Declare 'per_cell' instead.",
            code="pipeline_config_invalid",
        )
    scoring_set = sample_dataset(dataset, campaign_config.sp_budget_origin) if dataset else []
    proposed = Proposed(
        role=MeasurementRole.ORIGIN, position=ORIGIN_POSITION, individual=resolved_origin
    )
    unmeasured = measuring(
        proposed,
        sp,
        filed_entry(sp, session),
        walk=0,
        expected=len(scoring_set),
        sample_order=[s.id for s in scoring_set],
    )
    return conclude(unmeasured, None, round_num=0), framing
