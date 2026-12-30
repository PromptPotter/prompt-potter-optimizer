from dataclasses import dataclass, replace
from pathlib import Path
from typing import ClassVar

from promptpotter.application import optimizer_contract as contract
from promptpotter.application.bench.cycle import Cycle, RoundContext
from promptpotter.application.bench.held_out import measure_noise_floor
from promptpotter.application.bench.line import bench_origin, declare_line_bench, untested_price
from promptpotter.application.datasets.authored import DatasetDefinition
from promptpotter.application.datasets.loaders import sample_dataset
from promptpotter.application.datasets.prompts import StartLayer, starting_prompts
from promptpotter.application.optimizer_contract import NodeContext
from promptpotter.application.optimizer_manifest import ReferenceRead, RoundPlan
from promptpotter.application.pipeline_resolve import configured
from promptpotter.application.scoring.arm_states import conclude, measuring
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.application.scoring.walk import filed_entry
from promptpotter.application.session import Session
from promptpotter.domain.arms import ArmPosition, Concluded, Proposed
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import RunGoal
from promptpotter.domain.cycle_config import LaidSpan
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.opt_search_point import OptSearchPoint, VariationMode
from promptpotter.domain.phases import CampaignPhase, StopReason
from promptpotter.domain.pipeline_overlay import overlay_is_locked_axis_only
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.records.decision import OriginGatePass, decision
from promptpotter.domain.results_health import health_reading, origin_said
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.scoring import CellSheet, GradedParts
from promptpotter.domain.spend import MeterAmount
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.store.dataset_access import ORIGIN_FILE
from promptpotter.infrastructure.store.read_model import Moment
from promptpotter.shared.errors import OperatorInputError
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

    def elects_on(self, _selected: contract.SelectedOptimizer, graded: GradedParts) -> str:
        return graded.fitness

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
        return contract.Selection(measured.adopted.key, RoundEnding.ADOPTED, [], ranked=())


def checkin_plan(cycle: Cycle) -> RoundPlan:
    """Round 0's, gated, then its noise floor, on the cells a fork's edge measured, else the
    search's prefix: it runs at any round number."""
    session, config = cycle.session, cycle.config
    search = list(session.drawn.search)
    edge = edge_cells(session, cycle.origin)
    cells = sample_dataset(search, config.sp_budget_origin) if edge is None else [s for s in search if s.key in edge]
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


async def origin_gate(ctx: RoundContext, result: Round, cut: StopLoop | None) -> None:
    """A strict gate's unhealthy origin halts its round unclosed, unless a pass stands or the
    launch resumes that halt (the operator's override, banked); one a *cut* ended is judged by none, and ends as that
    cut. Approval opens the line's bench.
    Every launch asks it: at round 0's crown, or replayed at the loop's start (`run_round_loop`)."""
    cycle, health = ctx.cycle, result.health
    session, config = cycle.session, cycle.config
    # Its two readings, each by name: an unclean pipeline, and an origin whose replies are none
    # right or mostly out of form.
    words: list[str] = []
    if (reading := health_reading(ctx.round_num, health)) is not None:
        words.append(f"{reading.title}: {reading.advice}")
    if (start := result.start) is not None and start.halts:
        said = origin_said(start, health)
        assert said is not None, "an origin that halts says why"
        words.append(f"{said.label}: {said.detail}")
    if config.optimization.origin_gate == "strict" and words and not origin_gate_passed(session, ctx.round_num):
        halt = StopReason.ORIGIN_GATE
        if session.store.campaigns.state(session.hop, CycleState.facts).resumed_ending is not halt:
            raise cut or StopLoop(halt, detail=" ".join(words))
        append_record(decision(OriginGatePass(by="resume"), "proceed", node=None, round=ctx.round_num))
    if cut is None and session.run_budget().rounds != 0:
        _refuse_unweighed(session, RunGoal.of(config), result.results)
    # Approved: what its held-out passes still cost, set aside under its ceiling, and the bench declared. A trigger that
    # sends them has sent the origin's; `manual` sends neither, and sets aside what both cost at the origin's own price.
    aside: MeterAmount | None = None
    if config.bench_trigger == "manual":
        aside = untested_price(session, result.results)
    elif session.drawn.bench:
        cycle.bench_passes = await bench_origin(session, cycle.points.job(cycle.origin), origin=cycle.origin)
        if (passes := cycle.bench_passes) is not None:
            aside = MeterAmount(usd=passes.reserve_usd, tokens=passes.reserve_tokens)
    if aside is not None:
        cycle.aside, paid_by = aside, session.cells_paid_by(session.pipeline_params)
        require_spend_book("the bench's set-aside").set_aside(aside.usd, aside.tokens, paid_by=paid_by)
    declare_line_bench(session.store, session.at)


def _refuse_unweighed(session: Session, goal: RunGoal, start: CellSheet) -> None:
    """A wish's number on a backend none of whose answers to the *start* say what it counts: every round would crown no
    one (`round_ending.py::chosen`), so none is paid for."""
    wish, connector = goal.wish, session.backend_client.connector
    if wish.more_right is None or connector.self_optimization or not any(map(start.scored, start)):
        return
    if goal.taken(start, start) is None:
        instead = " or counts time (`config.wish.counts=time`)" if wish.counts == "price" else ""
        said = f"weighs right answers against their {wish.counts}, and {connector.name} reported none on the start"
        said += ": no round could crown a prompt, so none was paid for. Start a campaign that leaves the number out"
        raise OperatorInputError(f"`config.wish.more_right` {said}{instead}.", code="campaign_config_invalid")


def origin_gate_passed(session: Session, round_num: int) -> bool:
    standing = session.store.campaigns.standing_rounds(session.hop, moment=None)
    return any(isinstance(d.inputs, OriginGatePass) for d in standing.at(round_num).decisions)


async def noise_floor(cycle: Cycle, result: Round) -> None:
    """Check-in's post-close pass: the origin re-scored fresh, never on an overridden gate."""
    replicates = cycle.config.origin_replicates
    if replicates is None or origin_gate_passed(cycle.session, result.round):
        return
    await measure_noise_floor(cycle.session, cycle.points.job(cycle.origin), replicates)


def edge_cells(session: Session, origin: OptSearchPoint) -> frozenset[str] | None:
    """The cells a fork's edge arm measured, where *origin* measures what it did: its round 0
    re-walks them, so C0 stands on the cells the operator forked. ``None`` re-draws the prefix."""
    # A non-locked param edit changes what the origin measures → re-draw.
    cycle = session.bound_resolution.cycle
    if cycle.spans and (steered := cycle.spans[-1].edit) and not overlay_is_locked_axis_only(steered):
        return None
    store = session.store.campaigns
    index = store.load(session.hop)
    if (
        index is None
        or (named := index.from_candidate) is None
        or (parent := index.parent_cycle_id) is None
        or index.forked_at_offset is None
    ):
        return None
    parent_hop = CycleHop(campaign_id=session.campaign_id, cycle_id=parent)
    parent_round = closed_round(
        session.store,
        parent_hop,
        named.round,
        session.evaluator,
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


_START_LAYER_LINEAGE: dict[StartLayer, str] = {
    "served": "the backend's served start",
    "dataset": f"the dataset's {ORIGIN_FILE}",
}


def resolve_origin_opt_search_point(
    home: Path,
    dataset: DatasetDefinition,
    *,
    start: LaidSpan | None,
    pipeline_params: PipelineParams,
    schema: PipelineSchema,
) -> OptSearchPoint:
    """*start*, the span of the line that last stated C0's prompts (`CycleConfig.origin`), named by its mint's kind:
    a fork's, which holds what its cut read, else its campaign's → each prompt node's served start under its
    ``origin.yaml`` → empty."""
    origin: OptSearchPoint | None = None
    if start is not None:
        # A step bearing no prompt reads none: a check-in seeds every active step alike.
        borne = {node.name for node in schema.prompt_nodes()}
        prompts = {n: p for n, p in start.origin_prompts.items() if n in borne}
        origin = OptSearchPoint(prompts=prompts).as_origin(
            changes_description="Operator-steered fork — edited searchpoint as origin"
            if start.cut is not None
            else "Fresh campaign minted from a chosen prior origin"
        )
    elif (starting := starting_prompts(dataset, schema.prompt_nodes())).prompts:
        laid = " over ".join(_START_LAYER_LINEAGE[layer] for layer in reversed(starting.laid_by))
        origin = OptSearchPoint(prompts=starting.prompts).as_origin(
            changes_description=f"Origin from {laid} ({', '.join(starting.prompts)})"
        )
    if origin is None:
        origin = OptSearchPoint().as_origin(changes_description="Origin (no starting prompt — param-only optimization)")
    return configured(home, origin.model_copy(update={"pipeline_params": pipeline_params}), schema)


def launch_origin(session: Session, dataset: list[Sample]) -> Concluded:
    """Round 0's head before its walk, unmeasured. Check-in's plan walks it after INIT closes
    (`checkin_plan`); a line whose round 0 closed replays it."""
    cycle = session.bound_resolution.cycle
    campaign_config = cycle.config
    resolved_origin = resolve_origin_opt_search_point(
        session.store.root.home,
        dataset=session.dataset,
        start=cycle.origin,
        pipeline_params=session.pipeline_params,
        schema=session.bound_resolution.chain,
    )
    sp = session.points.job(resolved_origin)
    # Never infer "no program" from an empty searchpoint: the L4 outer origin's is empty too.
    if not dataset and (pending := session.evaluator.pending):
        raise OperatorInputError(
            f"the evaluator reads {', '.join(sorted(pending))} over the origin's measured cells — this origin "
            "measures none. State those parts without `rows=origin`.",
            code="pipeline_config_invalid",
        )
    scoring_set = sample_dataset(dataset, campaign_config.sp_budget_origin) if dataset else []
    proposed = Proposed(
        role=MeasurementRole.ORIGIN, position=ORIGIN_POSITION, individual=resolved_origin, built_from=[]
    )
    unmeasured = measuring(
        proposed,
        sp,
        filed_entry(sp, session),
        walk=0,
        expected=len(scoring_set),
        sample_order=[s.id for s in scoring_set],
    )
    return conclude(unmeasured, None, round_num=0)
