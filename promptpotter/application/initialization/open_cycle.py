"""Run init in order: `enter_cycle`, `open_launch`, `open_line_cycle`, `close_init`; a fork re-arms
the launch's book on its own cycle (`onto_fork`)."""

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, replace

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.bench.fork import stand_held_budget
from promptpotter.application.bench.resume import resume_with_divergence_check
from promptpotter.application.initialization.wiring import bind_resolution, declare_run_wiring
from promptpotter.application.intelligence.earned_blocks import CampaignSurvey
from promptpotter.application.intelligence.indexes.sample import SampleIndex
from promptpotter.application.jobs.launcher.opening import open_spend_book, supersede_parent
from promptpotter.application.origin import launch_origin
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.preflight import run_preflight_checks
from promptpotter.application.run_phase_control import FlightGauge, RunBoundary, close_dead_bench, run_control
from promptpotter.application.scoring.sample_measurement import cell_bound, measured_cell_price
from promptpotter.application.scoring.turns import NEXT_CELL
from promptpotter.application.session import Session, cycle_projections, retarget_inner_spawn
from promptpotter.domain.arms import Concluded
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign import CampaignCycle, ceiling_meter
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_state import RESUMED_FROM_ROUND, RUN_LIMITS
from promptpotter.domain.l4.inner_origin import inner_origin_of
from promptpotter.domain.phase_acts import CellFormula, InitClosed, InitOpened
from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.records.run_phase import ArmsGate, PhaseRecord, Running, RunPhaseRecord
from promptpotter.domain.run_handles import LaunchClock
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.backend import CELL
from promptpotter.infrastructure.ledger import CycleEventLog, append_record
from promptpotter.infrastructure.llm.pricing import refresh_rates
from promptpotter.infrastructure.llm.spend_book import SpendBook, bound_book, filed
from promptpotter.infrastructure.llm.telemetry import billing_ledger
from promptpotter.infrastructure.projections.live_dashboard import DashboardCheckout
from promptpotter.infrastructure.run_scope import held, rescope, run_scope
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projecting, Projection
from promptpotter.infrastructure.store.session_pointer import save_active_pointer


async def open_launch(session: Session) -> tuple[Concluded, TaskDecomposition]:
    """Round 0's head before its walk, and its framing; it wires its job's grant (`Session.run_budget`)."""
    # Read first, for its refusal: its proof and judges refuse before any spend, and every stop the
    # launch can meet from here closes with it (`entry.py::close_cycle`).
    session.scoring  # noqa: B018
    # Before this launch takes a cell: a re-read of a cell the campaign priced prices nothing.
    campaigns = session.store.campaigns
    rescope(priced=campaigns.campaign_root_dir(session.campaign_id))
    await asyncio.to_thread(refresh_rates)
    # Admission already layered seed and standing: the run reads this, its config what it declared.
    granted = session.run_grant()
    # Declared before origin scoring; the record is the readout, the arming below the enforcement.
    declare_run_wiring(session, granted.admitted)
    stand_held_budget(session.store, session.hop, granted)

    # After the declaration, and before the origin pass, which spends.
    arm_run_controls(session)

    if (book := bound_book()) is not None and (cell := await cell_bound(session, session.pipeline_params)) is not None:
        # After the scorer, which the stop this raises is finalized with.
        book.refuse_unpriced(
            cell, filed(CELL).kind, NEXT_CELL, session.backend_client.cells_paid_by(session.pipeline_params)
        )
    # The launch's one session open, before round 0's door sends a cell.
    await session.backend_client.init_session(session.bank.samples, session.answer_terms)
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
    book.ledger = billing_ledger("the run's book")
    # A nested run (an L4 inner cell) arms in its spawner's book, which admits it too.
    if (spawner := scope.spawner) is not None:
        book.enclosing = held(spawner.book, SpendBook)
        book.root_round, book.root_pass = spawner.root_round, spawner.root_pass
    # Its cycle's, held by its job, under the runs enclosing it and the commands it acts for.
    cycle, hold = session.store.campaigns.subject(session.hop), granted.job_id
    control = replace(run_control(), commands=session.store.commands, cycle=cycle, hold=hold)
    # On the loop alone (off it, a rescope dies with its thread's copy); the rate-limit wait polls the pause.
    rescope(book=book, pause=control, flight=FlightGauge())


@dataclass(frozen=True)
class EnteredCycle:
    """The cycle a run entered (`enter_cycle`): its ledger's projections, the line's readout a fork's continues."""

    projecting: Projecting
    readout: Projection

    def release(self) -> None:
        """On every exit, the run's and the fork handoff's: its projections close undrained."""
        self.projecting.close(drain=False)


def enter_cycle(
    session: Session, *, sink: Callable[[str], None] | None = None, parent: Projection | None = None
) -> EnteredCycle:
    """THE run boundary on *session*'s cycle (a fork's parent let go at the cut's LAND), its readout
    saying to *sink* or continuing *parent*'s."""
    store = session.store
    # Its job's claim holds the cycle: a second launch was refused at its ask (`refuse_taken_cycle`).
    hold = RunBoundary(store, session.hop)
    projecting = LedgerIndex.of(store.campaigns.ledger(session.hop)).projecting()
    try:
        if store.campaigns.read(session.hop, RUN_LIMITS) is None:
            raise RuntimeError(f"enter_cycle: the ledger of {session.hop} declares no run wiring")
        # Each joins at the line the index stands at; the dashboard is first written at a close.
        projecting.add(DashboardCheckout(CycleDir(store.campaigns.cycle_dir(session.hop))))
        line_readout, made_each = cycle_projections()
        projecting.add(readout := line_readout(session, sink, parent))
        for made in made_each:
            projecting.add(made(session))
        prior = store.campaigns.last(session.hop, RunPhaseRecord)
        # Any declaration after a `terminal` one retires that ending (`cycle_state.py::CycleFacts`).
        store.campaigns.append(session.hop, RunPhaseRecord(state=Running()))
        # A launch is a run boundary, sparing what was asked of its own hold, a QUEUED claim's
        # included; the run a gate held resumes, what it was asked standing.
        if prior is None or not isinstance(prior.state, ArmsGate):
            store.campaigns.void_inbox(session.hop, sparing=hold.control.hold)
        # The latest launch is the latest run held: a mint, a fork or a resume, from every door.
        save_active_pointer(store.base_dir, session.hop)
        close_dead_bench(store, session.hop)
    except BaseException:
        projecting.close(drain=False)
        raise
    return EnteredCycle(projecting, readout)


def drain_cycle(session: Session, entered: EnteredCycle) -> None:
    """Drains only: the release is the run's `finally` and the fork handoff's."""
    entered.projecting.close()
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


def _rebased(session: Session, parent: EnteredCycle) -> EnteredCycle:
    # The fork's take, its share included (`bench/fork.py::cut_run_fork`), landed before it supersedes its parent.
    supersede_parent(session.store, session.hop)
    return enter_cycle(session, parent=parent.readout)


async def onto_fork(session: Session, parent: EnteredCycle, fork: CycleHop) -> tuple[Session, EnteredCycle]:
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
        # A rebase's own caps over the parent's run, wired as its projections open.
        if (start := session.bound_resolution.cycle.own_start) is not None:
            budget = budget.over(start.config_overrides.budget)
        declare_run_wiring(session, budget)
        # The line's every emit lands on the cycle it moved onto, under the launch's one scope.
        rescope(ledger=CycleEventLog.open(CycleDir(session.store.campaigns.cycle_dir(session.hop))))
        arm_run_controls(session)
    except BaseException:  # the line still holds *parent*; the fork it never took goes here
        entered.release()
        raise
    # Its job moved off it at the cut, which filed its stop (`bench/fork.py::cut_run_fork`).
    parent.release()
    if owed is not None and (line := asyncio.current_task()) is not None:
        line.cancel(*owed.args)
    return session, entered


def _init_cycle(session: Session) -> None:
    """A present-but-BROKEN cycle propagates: swallowing it re-spends the campaign from scratch."""
    # Restated on every launch: the backend may have moved its axes since.
    session.record_resolved_run()
    session.store.campaigns.write_optimized_surface(
        session.hop,
        session.bound_resolution.chain.value_tree(
            prompt_delivery=session.backend_client.connector.prompt_delivery(session.pipeline_params)
        ),
    )


def _campaigns_on_origin(session: Session, survey: CampaignSurvey) -> list[str]:
    own = next((c for c in survey.campaigns if c.campaign_id == session.campaign_id), None)
    if own is None:
        return []
    # One origin graded under another identity is another measurement, never the identical one.
    return sorted(
        other.campaign_id
        for other in survey.campaigns
        if other.campaign_id != own.campaign_id
        and other.root_content_hash == own.root_content_hash
        and (drawn := survey.drawn(other.root_hop)) is not None
        and drawn.cell_identity == session.cell_identity
    )


def _banked_instruments(session: Session, survey: CampaignSurvey) -> list[str]:
    banked: list[str] = []
    for campaign in survey.campaigns:
        if campaign.dataset_name != session.measured_dataset:
            continue
        if (drawn := survey.drawn(campaign.root_hop)) is not None:
            banked.append(drawn.instrument_id)
    return banked


async def _enter_init(
    dataset: list[Sample], session: Session, framing: TaskDecomposition, survey: CampaignSurvey
) -> None:
    bound = await cell_bound(session, session.pipeline_params)
    measured = measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)
    # An L4 cell's instrument names its inner origin; another's is its bank alone.
    inner = inner_origin_of(session.pipeline_params.keyed_by(session.cell_identity))
    instrument = None if inner is None else session.instrument_id
    warnings = run_preflight_checks(
        session,
        dataset,
        framing=framing,
        cell_usd=None if bound is None else bound.usd,
        measured_cell_usd=None if measured is None else measured.usd,
        origin_campaigns=_campaigns_on_origin(session, survey),
        instrument=instrument,
        banked_instruments=[] if instrument is None else _banked_instruments(session, survey),
        unread=survey.faulted,
    )
    append_record(
        PhaseRecord(
            phase=CampaignPhase.INIT,
            step="enter",
            act=InitOpened(warnings=warnings, formula=CellFormula.of(session.scoring.scorer)),
        )
    )


async def open_line_cycle(
    origin: Concluded, framing: TaskDecomposition, *, session: Session, mode: RunMode
) -> tuple[Cycle, CycleHop | None]:
    """Beside the cycle, the fork a divergence cut, untaken; INIT stays open for `close_init`."""
    _init_cycle(session)
    # The one cross-campaign read of this cycle: preflight's and every round's earned blocks.
    survey = CampaignSurvey(session.store.campaigns)
    await _enter_init(list(session.drawn.search), session, framing, survey)
    # A round the ledger closed, the origin's included, is replayed, never closed again; a rewind
    # keeps the round it rewinds to, so it always replays and is written once the replay proceeds.
    last_closed = session.store.campaigns.standing_rounds(session.hop, moment=None).last_closed
    cycle = Cycle.start(origin, framing=framing, session=session, survey=survey)
    cut = await resume_with_divergence_check(cycle, mode) if last_closed is not None else None
    return cycle, cut


def close_init(cycle: Cycle) -> None:
    """On the scope's ledger, which a fork rescoped: INIT exits on the cycle the loop runs."""
    session = cycle.session
    cycle.sample_index = SampleIndex.ensure_for(
        session.store, scorer=session.scoring.scorer, bank=session.bank, sample_ids=session.drawn.admitted_ids
    )
    partition = session.drawn
    # A RUNNING cycle's readout reads its formula off this bracket (`scorer_cell_formula`).
    append_record(
        PhaseRecord(
            phase=CampaignPhase.INIT,
            step="exit",
            act=InitClosed(
                origin_fitness=None if (fold := cycle.rounds[0].fold) is None else fold.fitness,
                cycle_id=session.cycle_id,
                samples=len(partition.search),
                bench_samples=len(partition.bench),
                resumed_from_round=session.store.campaigns.read(session.hop, RESUMED_FROM_ROUND),
                # Round 0 is built fresh by `Cycle.start`, so only later rounds count as cached.
                cached_rounds=sum(1 for rr in cycle.rounds if rr.round > 0),
                framing_keys=len(cycle.framing),
                formula=CellFormula.of(session.scoring.scorer),
            ),
        )
    )
    # The cycle id is FINAL only here; the spawn context was published before a fork could move it.
    retarget_inner_spawn(session)
