"""The recursion's connector; the connector table loads it by name, so no backend package imports the application."""

import asyncio
import contextlib
from collections.abc import AsyncGenerator, AsyncIterator, Iterator, Sequence
from contextlib import asynccontextmanager
from dataclasses import replace
from functools import partial
from typing import Any, NamedTuple

from promptpotter.application.bench.line import bench_rows, line_passes, line_rounds, line_spans
from promptpotter.application.datasets.authored import ConfigLayers, OuterArm
from promptpotter.application.datasets.loaders import own_bank
from promptpotter.application.initialization.mint import (
    ConfigDriftError,
    CyclePlan,
    minting,
    refuse_unstartable,
    resolve_cycle_plan,
    resolve_resume,
    resumed_session,
)
from promptpotter.application.initialization.wiring import init_services, laid_session
from promptpotter.application.inner.tasks import (
    InnerTasks,
    ResolvedInnerPanel,
    enter_inner_cell,
    panel_cell,
    seat_layer,
    short_of_rows,
)
from promptpotter.application.inner.transcript import TranscriptUnread, inner_transcript
from promptpotter.application.jobs.launcher.admission import admitted_off_loop, campaign_refusal, request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.pipeline_resolve import drawn_partition
from promptpotter.application.preflight import refuse_unreachable
from promptpotter.application.run_phase_control import RunControl, run_control
from promptpotter.application.runner.entry import JobAct, run_job
from promptpotter.application.scoring.formula.compiler import knob_part_ids
from promptpotter.application.scoring.sample_measurement import CellLine
from promptpotter.application.session import InnerSpawnContext, Launch, Session
from promptpotter.connectors import CONNECTORS
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import BankPartition, BenchScore
from promptpotter.domain.campaign import Campaign, CampaignCycle, Optimize
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.connector import InProcessWorkload
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.l4.cells import InnerCells, Seat, cell_key
from promptpotter.domain.l4.proxies import (
    BENCH_ROWS_KEY,
    INNER_CAMPAIGN_KEY,
    INNER_CELL_BINDINGS,
    INNER_RESULT_KEY,
    InnerCellReport,
    compute_outer_proxies,
    inner_cell_facts,
    inner_cell_report,
    inner_facts_of,
    inner_step_tokens,
    outer_proxies_of,
)
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.opt_search_point import Author, NodePrompt, wrote
from promptpotter.domain.paired_reading import Estimate, MeasuredPass
from promptpotter.domain.phases import ERROR_CATEGORY_INFO, StopReason
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.records.lineage import CycleStart, SpawnedRecord
from promptpotter.domain.round import Round
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.scoring import PipelineData
from promptpotter.domain.search_point import split_rendered_prompt
from promptpotter.domain.spend import seat_place_outside
from promptpotter.domain.stop import CycleResult
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.spend_book import SendOutcome
from promptpotter.infrastructure.run_scope import held, run_scope, scope_context, scoped
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.cycle_log import append
from promptpotter.infrastructure.store.io import make_workspace
from promptpotter.infrastructure.store.layout import dataset_id_prefix
from promptpotter.infrastructure.store.measurement_archive import standing
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import (
    REFUSED_BY,
    CellFaultError,
    CellSendRefusedError,
    CellUnscoreableError,
    ErrorCategory,
    InputAuthor,
    OperatorInputError,
    OptimizerOutputError,
    cell_fault_said,
)
from promptpotter.shared.hashing import stable_hash

# An inner cycle's budget is ROUNDS, never a spend or token cap: those trip on token counts, which jitter.

# An end that refuses the cell in its category; any other is the cell's to score.
_REFUSALS: dict[StopReason | None, ErrorCategory] = {
    info.refuses: category for category, info in ERROR_CATEGORY_INFO.items() if info.refuses
}


Overrides = dict[str, dict[str, Any]]


def inner_campaign_id(dataset: str, cell: Seat, arm: OuterArm | None) -> str:
    """Content, never asker nor instrument: what the cell IS (`Seat.pin`) and the arm's edits, a node edited in
    nothing none (`arm_edit` lays each node's under its ``config``)."""
    nodes = {} if arm is None else arm.edit["optimization"]["nodes"]
    laid: Overrides = {node: dict(edit["config"]) for node, edit in nodes.items() if edit["config"]}
    return f"{dataset_id_prefix(dataset)}__{stable_hash([cell.pin(), laid], length=12)}"


class _InnerCell(NamedTuple):
    """Resolved in the OUTER task, which alone carries the role and the asking run's control."""

    ctx: InnerSpawnContext
    # The asking cycle's inner tree: the cell's campaign lies and bills there.
    tree: Stores
    # The runs around the cell, outermost first, ending at the asking cycle: a pause on any of them stops it.
    around: tuple[Subject, ...]
    # The commands the asking run's passes act for: a `cancel` of one stops the cell.
    acting: tuple[str, ...]
    cell: Seat
    dataset: str
    # The arm, judged as its author's at the door; ``None`` edits nothing.
    arm: OuterArm | None
    campaign_id: str
    # The outer pass whose cell it is: its arm's author is the arm's.
    host: MeasuredPass


def _spawn_of(workload: InProcessWorkload) -> InnerSpawnContext:
    ctx: InnerSpawnContext | None = workload.spawn
    if ctx is None:
        raise RuntimeError("promptpotter connector: this run has no cycle to spawn an inner campaign under")
    return ctx


def _seat_campaign(cells: InnerCells, seat: Seat, arm: OuterArm | None, root: Root, cut: BankPartition) -> str:
    """The campaign *arm* runs on *seat*, asked by its mint (`_arm_refusals`) and by each cell (`_resolve_inner_cell`):
    each edit a lever its row declares, on its menu, and the whole a selection its optimizer takes, asking no more rows
    than the seat's *cut* holds; a refusal its author's, the seat's own campaign's the operator's."""
    own = cells.held(seat).campaign
    inner = select_optimizer(own.optimization, root)
    if arm is not None:
        laid = {node: edit["config"] for node, edit in arm.edit["optimization"]["nodes"].items()}
        inner.refuse_off_lever(laid, author=arm.author)
        armed = own.overlaid(Layer("outer_arm", arm.edit))
        selected = select_optimizer(armed.optimization, root, author=arm.author)
        if (short := short_of_rows(armed, selected, cut)) is not None:
            said = f"the arm on {cells.dataset(seat)!r} {short}"
            raise REFUSED_BY[arm.author](said, code="optimizer_overlay", details={"refused": said})
    return inner_campaign_id(cells.dataset(seat), seat, arm)


def _resolve_inner_cell(workload: InProcessWorkload, sample: Sample, payload: dict[str, Any]) -> _InnerCell:
    """THE door of a seat, once per send, in the outer cell's scoring task: its arm judged and its campaign resolved
    as the arm's author's, then laid on the cell's line for its beat."""
    ctx = _spawn_of(workload)
    cells = _cells(ctx)
    seat = panel_cell(sample, cells.cells).cell
    if (host := run_scope().measured) is None:
        raise RuntimeError(f"promptpotter connector: seat {seat.id!r} is asked outside a measured pass")
    if (line := run_scope().cell_line) is None:
        raise RuntimeError(f"promptpotter connector: seat {seat.id!r} is asked outside a cell's send")
    arm = arm_edit(cells.own(seat, payload.get("optimizer_prompt_overrides") or {}), host.arm.author)
    dataset = cells.dataset(seat)
    control = run_control()
    if not (around := control.around_spawn):
        raise RuntimeError("promptpotter connector: no armed run's cycle asks this cell")
    tree = inner_tree(ctx.stores, around[-1].path[-1:])
    try:
        campaign_id = _seat_campaign(cells, seat, arm, ctx.stores.root, ctx.cuts[seat.id])
    except OptimizerOutputError as refused:
        # Its mint asked the same: only a banked arm meets this, resumed once its seat's manifest moved under it.
        assert arm is not None, "an unarmed seat's refusal is the operator's"
        laid = [f"{n}.{key}" for n, edit in arm.edit["optimization"]["nodes"].items() for key in edit["config"]]
        outcome = SendOutcome(
            sent=False,
            may_have_billed=False,
            failure=ErrorCategory.PARAMETER_REFUSED,
            detail=cell_fault_said(refused.code, {**refused.details, "seat": seat.id}),
            refused_parameter=", ".join(laid),
        )
        raise FailedSendError(outcome) from refused
    # Laid before the first write, so a seat its disk refuses is known to have sent nothing.
    held(line, CellLine).lay(tree.campaigns, campaign_id)
    make_workspace(tree.base_dir)
    return _InnerCell(ctx, tree, around, control.acting, seat, dataset, arm, campaign_id, host)


def cell_envelope_s(_workload: InProcessWorkload, _sample: Sample, _pipeline_params: PipelineParams) -> None:
    """No clock of its own: its inner run's rounds, spend, cells and calls bound it."""


def _continue_inner_campaign(session: Launch, campaign: Campaign) -> CyclePlan:
    store = session.store.campaigns
    # A rebase retires the root under `superseded_by`; the banked trajectory is its successor's.
    hop = store.live_cycle(campaign.root_hop)
    run = session.store.campaigns.run_state(hop)
    if store.load(hop) is None:
        raise CellFaultError("successor_unindexed", {"campaign": campaign.campaign_id, "successor": hop.cycle_id})
    if not run.resumable:
        # Another producer owns it, and two runs writing one cycle is not a measurement.
        facts = {"campaign": campaign.campaign_id, "cycle": hop.cycle_id, "run_phase": run.run_phase}
        raise CellFaultError("producer_elsewhere", facts)
    bound = session.bound(CampaignCycle(campaign, hop.cycle_id))
    try:
        return resolve_resume(bound, campaign)
    except ConfigDriftError as refused:
        raise CellFaultError(refused.code, refused.details) from refused


def _cells(ctx: InnerSpawnContext) -> InnerCells:
    assert ctx.cells is not None, "run init refuses an outer dataset that holds no panel"
    return ctx.cells


def arm_edit(overrides: Overrides, author: InputAuthor) -> OuterArm | None:
    """An arm's edit, each node's on that node alone, laid last over the cell's own overlay (`outer_arm`), as
    *author* wrote it; ``None`` where it edits nothing."""
    nodes = {node: {"config": edit} for node, edit in overrides.items()}
    return OuterArm({"optimization": {"nodes": nodes}}, author) if nodes else None


def _laid_seat(
    session: Launch, cells: InnerCells, cell: Seat, arm: OuterArm | None
) -> tuple[Launch, CampaignConfig, CycleStart | None]:
    """*cell*'s instrument with the arm's edits laid last, as its author's: what its seat runs, and its key reads. A
    seat's own start is its campaign's, by the run that wrote it."""
    solver = session.pipeline_read.declared_schema().prompt_nodes()
    if strays := {*(cell.read or ())} - {row.id for row in session.bank.samples}:
        said = f"seat {cell.id!r}: its `read:` names {sorted(strays)[:5]}, no rows of {cells.dataset(cell)!r}"
        raise OperatorInputError(said, code="pipeline_config_invalid")
    for name, fields in (cell.start or {}).items():
        if (node := next((n for n in solver if n.name == name), None)) is None:
            said = f"seat {cell.id!r}: its `start:` names node {name!r}, none of {[n.name for n in solver]}"
            raise OperatorInputError(said, code="pipeline_config_invalid")
        node.taking(fields, by=f"the `start:` of seat {cell.id!r}", author=InputAuthor.OPERATOR)
    start = None
    if cell.start is not None:
        by = Author(kind="campaign", name=cell.came_from or cell.id, label=cell.came_from or "an earlier run")
        prompts = {node: NodePrompt(fields=fields) for node, fields in cell.start.items()}
        start = CycleStart(origin_prompts=prompts, written=wrote(by, {}, prompts))
    seated = cells.held(cell).campaign.overlaid(seat_layer(cell, solver))
    # The instrument stands in for the cell dataset's block: the outer campaign set every knob.
    edit = seated.model_dump(mode="json", exclude_unset=True)
    return *laid_session(replace(session, seat=cell), ConfigLayers((), edit, arm)), start


# Of full marks: under it a lift is the test's noise.
LEAST_ROOM = 0.2


def without_room(seat: Seat, start: Estimate | None) -> str | None:
    """Why *seat*, *start*ing where it does on its held-out rows, shows no optimizer's lift."""
    if start is None or start.value <= 1.0 - LEAST_ROOM:
        return None
    return (
        f"seat {seat.id!r} starts at {start.value:.0%} on its held-out rows, and a seat needs {LEAST_ROOM:.0%} of room "
        "above its start: take it out, or give it another `inner_model:` or `start:`"
    )


def _banked_start(plan: CyclePlan) -> Estimate | None:
    """The start's level on its held-out rows where the archive holds every one, which no press measures."""
    session, keys = plan.session, {row.key for row in plan.partition.bench}
    params = plan.origin_point.pipeline_params.keyed_by(session.cell_identity)
    # By what it states, since a mint pins the host a plan leaves open.
    sends = {
        node: call.model_dump(exclude_none=True) for node, call in session.bound_resolution.chain.node_configs(params)
    }
    filed = session.store.archive.measurements_for_config(sends, banks={session.bank.dataset_hash}, newest=1)
    held = standing(answer for answer in filed if answer.cell.sample_key in keys)
    if held.keys() != keys or session.evaluator.pending:
        return None
    return role_level("fitness", session.evaluator.sheet(answer.cell for answer in held.values()), banded=False)


def _keyed_plan(session: Launch, config: CampaignConfig, start: CycleStart | None) -> CyclePlan:
    """A seat's plan as keyed: under `Optimize` whether its outer optimizes or compares, so the two run one cell."""
    plan = resolve_cycle_plan(session, config, Optimize(), start)
    refuse_unstartable(plan, owed=None)
    return plan


async def seat_plans(stores: Stores, panel: ResolvedInnerPanel) -> AsyncGenerator[tuple[Seat, CyclePlan]]:
    """Each seat's plan with no arm laid, on its dataset's one open session: closed with the walk (`aclosing`)."""
    cells, definitions = panel.resolved(stores)
    for name in sorted(cells.by_dataset):
        bank = own_bank(stores, definitions[name])
        async with init_services(definitions[name], stores=stores, bank=bank) as session:
            for seat in (s for s in cells.cells if cells.dataset(s) == name):
                yield seat, _keyed_plan(*_laid_seat(session, cells, seat, None))


async def panel_rows(stores: Stores, panel: ResolvedInnerPanel) -> list[dict[str, Any]]:
    """THE build of an outer's bank: each seat keyed (`cell_key`) by the origin `_keyed_plan` plans, either purpose's;
    a refusal any seat owes refuses before the outer mints."""
    keys: dict[str, str] = {}
    refused: list[str] = []
    async with contextlib.aclosing(seat_plans(stores, panel)) as plans:
        async for seat, plan in plans:
            laid, ran = plan.cycle.config, plan.session.bound_resolution
            sends = [*ran.called_places, *ran.cell_places(ran.params)]
            panel.inner_places.update(dict.fromkeys((seat_place_outside(at), on) for at, on in sends))
            panel.cuts[seat.id] = plan.partition
            if (short := short_of_rows(laid, plan.session.optimizer, plan.partition)) is not None:
                refused.append(f"seat {seat.id!r} on {panel.inner_panel.dataset_for(seat)!r} {short}")
            if (full := without_room(seat, _banked_start(plan))) is not None:
                refused.append(full)
            rounds = laid.optimization.budget.rounds
            assert rounds is not None, "a panel lays its seats' rounds (`resolve_cells`)"
            keys[seat.id] = cell_key(plan.cycle_id, rounds, plan.treatment.digest, knob_part_ids(laid))
    if refused:
        raise OperatorInputError("; ".join(refused), code="pipeline_config_invalid")
    return panel.samples(keys)


@asynccontextmanager
async def _open_seat(cell: _InnerCell, store: Stores, spawner: Spawner) -> AsyncIterator[tuple[str, JobAct]]:
    """The seat's job, asked at the one door (`request_jobs`), and the act its run does on it (`run_job`): admitted
    on its spawner's book and held on its cycle, the session it runs on its own: its layers are its spawn context's,
    never its job's; a fresh seat mints as keyed (`_keyed_plan`) under either purpose, a resumed one as it minted."""
    ctx = cell.ctx
    # The campaign that exists decides, never an id its origin content derives: a drifted origin
    # reaches the drift refusal rather than a fresh root.
    campaign = store.campaigns.load_campaign(cell.campaign_id)
    if campaign is not None and (refused := campaign_refusal(store, campaign)) is not None:
        # The operator archived it or moved its definition, and they alone lift it: their refusal, the run's stop.
        raise OperatorInputError(str(refused), details={"code": refused.code, **refused.details}) from refused
    dataset = ctx.definitions[cell.dataset]
    async with init_services(dataset, stores=store, bank=own_bank(store, dataset)) as session:
        # The arm its door judged, laid as the same author: neither layer here moves what the selection reads.
        laid = _laid_seat(session, _cells(ctx), cell.cell, cell.arm)
        if campaign is None:
            plan, at = _keyed_plan(*laid), None
            # Read since the panel was built: an arm buys no run on it.
            if (full := without_room(cell.cell, _banked_start(plan))) is not None:
                raise CellUnscoreableError(full, spent={})
        else:
            resumed = _continue_inner_campaign(laid[0], campaign)
            assert isinstance(resumed.session, Session), "a resume plans on its bound cycle"
            plan, at = resumed, resumed.session.at
        # A spawner's run sends nothing of its own: each send is admitted by its book AND the ROOT's.
        declared = plan.cycle.config.optimization.budget
        if at is not None:
            declared = declared.over(store.campaigns.read_standing_budget(at.hop).budget)
        ask = LaunchAsk(at, None if at is None else at.campaign, declared, (), spawner=spawner)
        connector = dataset.owner if at is None else CONNECTORS.get(at.campaign.connector)
        jobs, holder = JobRegistry.attach(store.jobs_dir), CampaignLaunch(dataset.name, slot="spawner")
        await refuse_unreachable(store, dataset, connector, dataset.endpoint)
        seated = [] if at is None else [resumed_session(plan)]

        @contextlib.contextmanager
        def making() -> Iterator[Sequence[LaunchAsk]]:
            with minting([plan], campaign_id=cell.campaign_id) as (seat,):
                # The spawn is the mint's fact; who asks each seat is its launch's wiring line's.
                append(store, seat.hop, SpawnedRecord(spawned_by=spawner.seated_by))
                seated.append(seat)
                yield (ask._replace(at=seat.at, campaign=seat.campaign),)

        made = making() if at is None else None
        (asked,) = await admitted_off_loop(
            lambda: request_jobs(stores=store, job_registry=jobs, holder=holder, asks=(ask,), making=made)
        )
        yield asked.job_id, lambda _: contextlib.nullcontext(seated[0])


def _held_out_rows(session: Session, bench: BenchScore) -> dict[str, list[float | None]] | None:
    """By `Sample.key`, the origin's grade and that of the prompt the run ended on; ``None`` where either read nothing."""
    passes = line_passes(session.store, session.campaign)
    if passes is None or bench.origin is None or bench.selected is None:
        return None
    on = drawn_partition(session.store.campaigns, session.hop)
    read = partial(bench_rows, session.store, session.hop, on, passes, evaluator=session.evaluator)
    sides = [r.sheet.column("fitness") for b in (bench.origin, bench.selected) if (r := read(b.arm.key))]
    return {row: [side.get(row) for side in sides] for row in passes.origin.sample_keys}


async def _run_inner_campaign(
    cell: _InnerCell, task: str
) -> tuple[CycleResult, list[Round], dict[str, list[float | None]] | None]:
    """Runs in a FRESH task, so every ContextVar bound below is this cell's alone; the rounds its
    LINE spent (`bench/line.py::line_rounds`), a rebase's discarded ones included, and its `_held_out_rows`."""
    store = cell.tree
    # Over the seat too: its init reads what this cell remembers.
    memory, spawner = enter_inner_cell(store.campaigns, cell.campaign_id, cell.host, task)
    # Its own control and gauge over the spawner's this task copied: its pause hears every run enclosing it.
    control = RunControl(commands=store.commands, enclosing=cell.around, acting=cell.acting)
    with scoped(memory=memory, spawner=spawner, pause=control, flight=None):
        async with _open_seat(cell, store, spawner) as (job_id, act):
            # The seat's run ends inside: its exit is its END.
            ended, result = await run_job(job_id, store, act)
            spans = line_spans(ended.store, ended.evaluator, ended.hop)
            return result, line_rounds(spans), _held_out_rows(ended, result.bench)


async def run_inner_cycle(
    workload: InProcessWorkload, sample: Sample, payload: dict[str, Any], _pairs: object = None
) -> dict[str, Any]:
    """One cell: an inner hop in the asker's inner tree, read by one law. Asked once: each row of it was already asked
    as often as its own ask allows (`send_pacing.py::SendBudget`), and a hole left is a resume's to fill."""
    cell = _resolve_inner_cell(workload, sample, payload)
    # Awaited DIRECTLY, never under `asyncio.shield`/`wait`, which orphan it to keep billing.
    # The context binds no OUTER candidate or call, or inner optimizer calls bill under the outer cell's; the outer
    # cell's line stays, on which the seat's wait for its backend is said (`backend.py::first_answer`).
    inner_task = asyncio.create_task(
        _run_inner_campaign(cell, sample.query), context=scope_context(measured=None, call_id=None)
    )
    try:
        result, rounds, held_out = await inner_task
    except asyncio.CancelledError:
        if not inner_task.done():
            inner_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await inner_task
        raise
    if result.end.reason is StopReason.PAUSED:
        raise asyncio.CancelledError("cut by the pause of a run around it")
    # Its reason alone: the words its stop filed are its own run state's to serve.
    said = cell_fault_said("inner_stopped", {"campaign": cell.campaign_id, "reason": result.end.reason})
    if result.end.reason is StopReason.INPUT_REFUSED:
        # The operator's refusal inside the seat: no cell answers for it, so the run that asked stops.
        raise OperatorInputError(f"{said}: {result.end.detail}", details={"campaign": cell.campaign_id})
    step_tokens = {node: usage.wire() for node, usage in inner_step_tokens(result).items()}
    if (refused := _REFUSALS.get(result.end.reason)) is not None:
        # The inner run spends the outer's key and ceiling, so the refusal halts the walk for every later cell.
        raise CellSendRefusedError(said, category=refused, spent=step_tokens)
    # Its first run is what reads a start no archive holds.
    start = None if result.bench.origin is None else result.bench.origin.fitness
    if (full := without_room(cell.cell, start)) is not None:
        raise CellUnscoreableError(full, spent=step_tokens)
    try:
        scored = compute_outer_proxies(result, rounds)
    except CellUnscoreableError as unscored:
        # Every other no-evidence shape, which `measure_sample` resolves: its row says what the run spent all the same.
        raise CellUnscoreableError(f"{unscored}; {said}", spent=step_tokens) from unscored
    held = "floored" if scored.held_out_lift is None else f"ended on a held-out lift of {scored.held_out_lift.text}"

    data: dict[str, Any] = {
        # A summary line, not an answer to be matched: this cell carries no label, so add no hit/miss reader.
        INNER_RESULT_KEY: [f"inner:{sample.query} {held}"],
        **inner_cell_report(inner_cell_facts(result), scored),
        **({} if held_out is None else {BENCH_ROWS_KEY: held_out}),
        INNER_CAMPAIGN_KEY: cell.campaign_id,
        # An inner campaign consumes its optimizer's ENTIRE outer config, so the stamp is its terminal.
        "terminal_node": _cells(cell.ctx).terminal(cell.cell),
        "step_tokens": step_tokens,
    }
    return {"data": data}


def _inner_cells(stores: Stores, experiment: ResolvedInnerPanel | None) -> InnerCells:
    if experiment is None:
        raise OperatorInputError(
            "an outer dataset's graph and identity derive from its panel, which this box does not hold.",
            code="pipeline_config_invalid",
        )
    return experiment.resolved(stores)[0]


def _identity_config(
    stores: Stores, experiment: ResolvedInnerPanel | None, _base_url: str
) -> dict[str, dict[str, Any]]:
    """What reads every cell's number alike; what measures ONE cell is in its pin (`cell_key`)."""
    cells = _inner_cells(stores, experiment)
    return {cells.chain[0]: {"inner_origin": cells.estimator}}


def _laid_overrides(pipeline_params: PipelineParams) -> Overrides:
    """Each inner node's prompt arrives as its field map (`NodePromptInfo.field_wise`), laid flat beside its config."""
    overrides: Overrides = {}
    for node, cfg in pipeline_params.laid_nodes.items():
        prompt, config = split_rendered_prompt(cfg)
        assert prompt is None or isinstance(prompt, dict), "the recursion serves field-wise nodes"
        if laid := {**config, **(prompt or {})}:
            overrides[node] = laid
    return overrides


def promptpotter_wire_adapter(sample: Sample, pipeline_params: PipelineParams) -> dict[str, Any]:
    laid = _laid_overrides(pipeline_params)
    return {"query": sample.query} | ({"optimizer_prompt_overrides": laid} if laid else {})


def _ran_where(
    stores: Stores, buyer: CycleHop | None, campaign_id: str | None
) -> tuple[CampaignStore, CycleHop] | TranscriptUnread:
    """The inner run the buying cycle's cell ran, named by its row (*campaign_id*), in that cycle's own inner tree."""
    if campaign_id is None:
        return TranscriptUnread.UNNAMED
    if buyer is None:
        return TranscriptUnread.NO_BUYER
    campaigns = inner_tree(stores, (buyer,)).campaigns
    if (campaign := campaigns.load_campaign(campaign_id)) is None or campaign.lifecycle_status == "deleted":
        return TranscriptUnread.GONE
    return campaigns, campaign.root_hop


def _cell_transcript(workload: InProcessWorkload, buyer: CycleHop | None, pipeline: PipelineData) -> str | None:
    """The cell's inner campaign, read where the cycle that bought its answer ran it."""
    scored, inner = outer_proxies_of(pipeline), inner_facts_of(pipeline)
    if scored is None or inner is None:
        return None
    ran = _ran_where(_spawn_of(workload).stores, buyer, pipeline.cell_report.get(INNER_CAMPAIGN_KEY))
    return inner_transcript(ran, inner, floored=bool(scored.floored))


def _arm_refusals(
    stores: Stores, experiment: ResolvedInnerPanel | None, params: PipelineParams, author: InputAuthor
) -> dict[tuple[str, str], str]:
    """What each seat dataset refuses of the arm *params* sends it, asked as its cell asks (`_seat_campaign`), judged
    as *author*'s, sending nothing: the whole's refusal is each key's refused alone, else every laid key's."""
    cells = _inner_cells(stores, experiment)
    assert experiment is not None
    cuts = experiment.cuts
    seats = {(cells.dataset(seat), len(cuts[seat.id].training)): seat for seat in reversed(cells.cells)}
    refused: dict[tuple[str, str], str] = {}

    def refusal(seat: Seat, edit: Overrides) -> str | None:
        try:
            _seat_campaign(cells, seat, arm_edit(edit, author), stores.root, cuts[seat.id])
        except REFUSED_BY[author] as breach:
            return str(breach)
        return None

    for seat in seats.values():
        whole = cells.own(seat, _laid_overrides(params))
        if not whole or (why := refusal(seat, whole)) is None:
            continue
        laid = [(n, k) for n, keys in whole.items() for k in keys]
        alone = {(n, k): said for n, k in laid if (said := refusal(seat, {n: {k: whole[n][k]}})) is not None}
        refused |= alone or dict.fromkeys(laid, why)
    return refused


CONNECTOR = Connector(
    name="promptpotter",
    execution="in_process",
    wire_adapter=promptpotter_wire_adapter,
    extract_experiment=panel_rows,
    experiment_model=ResolvedInnerPanel,
    declared_panel_model=InnerTasks,
    in_process_run=run_inner_cycle,
    # A RESOURCE ceiling (peak RSS, one shared provider key), never a scientific one.
    max_cells_in_flight=4,
    holds_own_sends=True,
    cancel_stops_billing=True,
    cell_envelope_s=cell_envelope_s,
    # Every inner send is admitted and billed under the enclosing run's book.
    sent_spend_bound=None,
    cells_priced=True,
    cell_transcript=_cell_transcript,
    measured_unit="cell",
    panel_entry=lambda workload, row: panel_cell(row, workload.experiment.inner_panel.tasks),
    required_observation_keys=(INNER_RESULT_KEY,),
    cell_bindings=INNER_CELL_BINDINGS,
    cell_report_model=InnerCellReport,
    resolve_experiment=ResolvedInnerPanel.read,
    # The outer's graph IS the inner optimizer's, so it is served here, never copied into a file.
    pipeline_declaration=lambda stores, experiment: _inner_cells(stores, experiment).pipeline(),
    identity_config=_identity_config,
    arm_refusals=_arm_refusals,
    self_optimization=True,
)
