"""Run init in order: `enter_cycle`, `open_launch`, `open_line_cycle`, `close_init`; a fork re-arms
the launch's book on its own cycle (`onto_fork`)."""

import asyncio
from collections.abc import Awaitable, Callable

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.bench.resume import resume_with_divergence_check
from promptpotter.application.initialization.wiring import bind_resolution, declare_run_wiring
from promptpotter.application.jobs.launcher.opening import open_spend_book, supersede_parent
from promptpotter.application.origin import launch_origin
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.preflight import run_preflight_checks
from promptpotter.application.run_phase_control import FlightGauge, RunBoundary, close_dead_bench
from promptpotter.application.scoring.sample_measurement import cell_bound
from promptpotter.application.scoring.turns import NEXT_CELL
from promptpotter.application.session import Session
from promptpotter.config.paths import short_form
from promptpotter.domain.arms import Concluded
from promptpotter.domain.campaign import CampaignCycle, Compare, ceiling_meter
from promptpotter.domain.campaign_config import RunGoal
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.money_text import budget_text
from promptpotter.domain.phase_acts import CellFormula, InitClosed, InitOpened, fold_fitness
from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.records.run_phase import PhaseRecord, Running, RunPhaseRecord
from promptpotter.domain.run_handles import LaunchClock
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import CYCLE_AXES
from promptpotter.infrastructure.ledger import CycleEventLog, append_record, bound_ledger
from promptpotter.infrastructure.llm.pricing import refresh_rates
from promptpotter.infrastructure.llm.spend_book import SendAsk, SpendBook, bound_book, filed
from promptpotter.infrastructure.projections.trace_sender import viewer_projections
from promptpotter.infrastructure.run_scope import held, rescope, run_scope
from promptpotter.infrastructure.store.cycle_log import append, following
from promptpotter.infrastructure.store.read_model import Projecting


async def open_launch(session: Session) -> Concluded:
    """Round 0's head before its walk; it wires its job's grant (`Session.run_budget`)."""
    # Before this launch takes a cell: a re-read of a cell the campaign priced prices nothing.
    campaigns = session.store.campaigns
    rescope(priced=campaigns.campaign_root_dir(session.campaign_id))
    await asyncio.to_thread(refresh_rates, session.store.root.home)
    # Admission already layered seed and standing: the run reads this, its config what it declared.
    granted = session.run_grant()
    # Declared before origin scoring; the record is the readout, the arming below the enforcement.
    declare_run_wiring(session, granted.admitted)

    # After the declaration, and before the origin pass, which spends.
    arm_run_controls(session)

    if (book := bound_book()) is not None and (cell := await cell_bound(session, session.pipeline_params)) is not None:
        # After the evaluator, which the stop this raises is finalized with.
        ask = filed(SendAsk(NEXT_CELL, cell, session.cells_paid_by(session.pipeline_params)))
        book.refuse_unpriced(ask)
    # The launch's one session open, before round 0's door sends a cell.
    await session.backend_client.init_session(session.bank.asked, session.answer_terms)
    return launch_origin(session, list(session.drawn.search))


def arm_run_controls(session: Session) -> None:
    """Always armed, caps or none, before origin scoring spends; a fork arms its own cycle dir."""
    granted, scope = session.run_grant(), run_scope()
    book = open_spend_book(
        granted.model_copy(update={"admitted": session.run_budget()}),
        stores=session.store,
        hop=session.hop,
        meters=ceiling_meter(session.purpose),
        opened=held(scope.launch_clock, LaunchClock).monotonic,
        live=True,
    )
    book.ledger = bound_ledger("the run's book")
    # A nested run (an L4 inner cell) arms in its spawner's book, which admits it too.
    if (spawner := scope.spawner) is not None:
        book.enclosing = held(spawner.book, SpendBook)
        book.root_round, book.root_pass = spawner.root_round, spawner.root_pass
    # Its cycle's, held by its job, armed at the one door over the runs around it and the commands it acts for.
    control = RunBoundary(session.store, session.hop).control
    # On the loop alone (off it, a rescope dies with its thread's copy); the rate-limit wait polls the pause.
    rescope(book=book, pause=control, flight=FlightGauge())


def launch_header(session: Session) -> list[str]:
    """What a launch runs on, said once at its readout's head at every door: an ``in_process``
    connector is never dialled, so no URL is claimed for it."""
    connector, steps = session.backend_client.connector, list(session.pipeline_params.steps or [])
    wire = "no wire" if connector.execution == "in_process" else session.backend_client.base_url
    chain, goal = session.bound_resolution.chain, RunGoal.of(session.bound_resolution.cycle.config)
    prompts, params = {n.name: n.open_prompt_fields for n in chain.prompt_nodes()}, chain.node_param_keys()
    moves = {n.name: [*prompts.get(n.name, ()), *sorted(params.get(n.name, ()))] for n in chain.declared_nodes}
    nodes = f"{len(steps)} node{'s' if len(steps) != 1 else ''}" + (f" ({', '.join(steps)})" if steps else "")
    campaign, labels = session.campaign_id, session.bank.closed_labels
    more = f" | … {len(labels) - 12} more" if labels and len(labels) > 12 else ""
    answers = f"one of {len(labels)} fixed: {' | '.join(labels[:12])}{more}" if labels else None
    if labels is None and session.bank.repeats_answers:
        truths = len(session.bank.distinct_truths)
        answers = f"open; its rows hold {truths} distinct (`fixed_answers: true` in its dataset.yaml lists them)"
    granted = session.run_grant()  # its wiring is declared past this
    rounds = "" if granted.admitted.rounds is None else f", {granted.admitted.rounds} round(s)"
    return [
        f"  backend   {connector.name} ({connector.execution}) · {wire}",
        f"  dataset   {session.dataset_said} ({len(session.bank.asked)} queries)",
        *([] if answers is None else [f"  answers   {answers}"]),
        *([] if connector.self_optimization else [f"  goal      {goal.said}"]),
        f"  limit     {budget_text(granted.ceiling)} for the campaign{rounds} (`set-limits` moves it)",
        f"  pipeline  {nodes}",
        f"  may move  {' · '.join(f'{node}: {", ".join(keys)}' for node, keys in moves.items() if keys) or 'nothing'}",
        f"  campaign  {campaign} · {short_form(session.store.campaigns.campaign_root_dir(campaign))}",
    ]


def enter_cycle(
    session: Session, *, sink: Callable[[str], None] | None = None, parent: Projecting | None = None
) -> Projecting:
    """THE run boundary on *session*'s cycle (a fork's parent let go at the cut's LAND): the hold of its files and
    its viewers, its readout saying to *sink* or going on from *parent*'s. The run closes it undrained on every exit."""
    store = session.store
    # Its job's claim holds the cycle: a second launch was refused at its ask (`refuse_taken_cycle`).
    hold = RunBoundary(store, session.hop)
    projecting = following(store, session.hop)
    try:
        if store.campaigns.state(session.hop, CycleState.limits) is None:
            raise RuntimeError(f"enter_cycle: the ledger of {session.hop} declares no run wiring")
        for viewer in viewer_projections():
            projecting.add(viewer(store, store.campaigns.cycle_dir(session.hop)))
        header = launch_header(session) if parent is None else []
        for kind, projection in projecting.held.items():
            projection.opened(header, sink, None if parent is None else parent.held.get(kind))
        # Any declaration after a `terminal` one retires that ending (`cycle_state.py::CycleFacts`).
        append(store, session.hop, RunPhaseRecord(state=Running()))
        # A launch is a run boundary, sparing what was asked of its own hold, a QUEUED claim's included:
        # a resumed gate is a new gate, and asks again.
        store.campaigns.settle_inbox(session.hop, sparing=hold.control.hold)
        close_dead_bench(store, session.hop)
    except BaseException:
        projecting.close(drain=False)
        raise
    return projecting


def drain_cycle(session: Session, entered: Projecting) -> None:
    entered.close()
    book = bound_book()
    if book is not None and book.ledger is not None and book.ledger.path == session.store.campaigns.ledger(session.hop):
        rescope(book=book.enclosing)


async def completing[T](work: Awaitable[T]) -> tuple[T, asyncio.CancelledError | None]:
    """*work* run to its end whatever cancels its awaiter: its answer, and the cancel still owed
    to its asker."""
    task = asyncio.ensure_future(work)
    owed: asyncio.CancelledError | None = None
    while True:
        try:
            return await asyncio.shield(task), owed
        except asyncio.CancelledError as exc:
            if task.cancelled():
                raise
            owed = owed or exc


def _rebased(session: Session, parent: Projecting) -> Projecting:
    # The fork's take, its purse included (`bench/fork.py::cut_run_fork`), landed before it supersedes its parent.
    supersede_parent(session.store, session.hop)
    return enter_cycle(session, parent=parent)


async def onto_fork(session: Session, parent: Projecting, fork: CycleHop) -> tuple[Session, Projecting]:
    """THE in-process move onto a fork, a rebase's and a divergence's: *parent* let go once it stands. The take and
    the entry run to their end whatever cancels them (a cancel stops no thread, and one surfacing mid-move would leave
    the fork RUNNING with no region to declare its stop); the cancel is then asked of the line again, so it surfaces
    in the region that declares it, on the fork."""
    budget = session.run_budget()
    # The fork resolves what its own chain lays, its start's overrides included.
    at = CampaignCycle(session.campaign, fork.cycle_id)
    session = bind_resolution(session.bound(at), cycle_config(session.store, at))
    entered, owed = await completing(asyncio.to_thread(_rebased, session, parent))
    try:
        # The fork's own rounds and clock over the parent's run, wired as its projections open.
        own = session.bound_resolution.cycle.config.optimization.budget.only(CYCLE_AXES)
        declare_run_wiring(session, budget.over(own))
        # The line's every emit lands on the cycle it moved onto, under the launch's one scope.
        rescope(ledger=CycleEventLog.open(CycleDir(session.store.campaigns.cycle_dir(session.hop))))
        arm_run_controls(session)
    except BaseException:  # the line still holds *parent*; the fork it never took goes here
        entered.close(drain=False)
        raise
    # Its job moved off it at the cut, which filed its stop (`bench/fork.py::cut_run_fork`).
    parent.close(drain=False)
    if owed is not None and (line := asyncio.current_task()) is not None:
        line.cancel(*owed.args)
    return session, entered


def _init_cycle(session: Session) -> None:
    """A present-but-BROKEN cycle propagates: swallowing it re-spends the campaign from scratch."""
    # Restated on every launch: the backend may have moved its axes since.
    session.record_resolved_run()
    session.file_bound_origin()


def _campaigns_on_origin(session: Session) -> list[str]:
    """By manifest alone, no log of another campaign opened. An L4 seat's siblings and a comparison's roots share
    their origin by design, and a fork's origin may be its own."""
    own, campaigns = session.campaign, session.store.campaigns
    if campaigns.inner or isinstance(session.purpose, Compare) or session.hop != own.root_hop:
        return []
    return sorted(
        other.campaign_id
        for other in campaigns.list_campaigns(lifecycle="all")
        if other.campaign_id != own.campaign_id
        and (other.root_content_hash, other.connector) == (own.root_content_hash, own.connector)
    )


def _enter_init(origin: Concluded, session: Session) -> None:
    params, others = session.points.job(origin.individual).pipeline_params, _campaigns_on_origin(session)
    warnings = run_preflight_checks(session, session.drawn.search, params, origin_campaigns=others)
    append_record(
        PhaseRecord(
            phase=CampaignPhase.INIT,
            step="enter",
            act=InitOpened(warnings=warnings, formula=CellFormula.of(session.evaluator)),
        )
    )


async def open_line_cycle(origin: Concluded, *, session: Session, mode: RunMode) -> tuple[Cycle, CycleHop | None]:
    """Beside the cycle, the fork a divergence cut, untaken; INIT stays open for `close_init`."""
    _init_cycle(session)
    _enter_init(origin, session)
    # A round the ledger closed, the origin's included, is replayed, never closed again; a rewind
    # keeps the round it rewinds to, so it always replays and is written once the replay proceeds.
    last_closed = session.store.campaigns.standing_rounds(session.hop, moment=None).last_closed
    cycle = Cycle.start(origin, session=session)
    cut = await resume_with_divergence_check(cycle, mode) if last_closed is not None else None
    return cycle, cut


def close_init(cycle: Cycle) -> None:
    """On the scope's ledger, which a fork rescoped: INIT exits on the cycle the loop runs."""
    session = cycle.session
    partition = session.drawn
    # A RUNNING cycle's readout reads its formula off this bracket (`composite_formula`).
    append_record(
        PhaseRecord(
            phase=CampaignPhase.INIT,
            step="exit",
            act=InitClosed(
                origin_fitness=fold_fitness(cycle.rounds[0].fold),
                cycle_id=session.cycle_id,
                samples=len(partition.search),
                bench_samples=len(partition.bench),
                resumed_from_round=session.store.campaigns.state(session.hop, CycleState.resumed_from_round),
                # Round 0 is built fresh by `Cycle.start`, so only later rounds count as cached.
                cached_rounds=sum(1 for rr in cycle.rounds if rr.round > 0),
                framing_keys=len(session.framing),
                formula=CellFormula.of(session.evaluator),
            ),
        )
    )
