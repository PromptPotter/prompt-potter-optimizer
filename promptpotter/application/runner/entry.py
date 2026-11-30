"""A launch's run: a held launch run here or in its own process (`run_job`), its line of cycles
(`run_optimization`) and each cycle's close."""

from __future__ import annotations

import asyncio
import contextlib
import sys
from collections.abc import Awaitable, Callable, Iterator
from contextlib import AsyncExitStack, contextmanager
from dataclasses import replace

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.bench.fork import cut_run_fork, rebased_detail
from promptpotter.application.bench.line import (
    LaunchWord,
    bank_campaign_result,
    bench_selection,
    declare_line_bench,
    line_round_budget,
    line_spans,
    own_level,
    read_curve,
)
from promptpotter.application.datasets.startability import campaign_dataset
from promptpotter.application.initialization.mint import LaunchRequest
from promptpotter.application.initialization.open_cycle import (
    PreparedRun,
    close_init,
    drain_cycle,
    enter_cycle,
    onto_fork,
    open_launch,
    open_line_cycle,
    start_launch,
)
from promptpotter.application.initialization.scoring_scope import session_scope
from promptpotter.application.initialization.stages import HeldLaunch
from promptpotter.application.jobs.capacity import resolve_run_capacity
from promptpotter.application.jobs.holds import (
    declare_round_allowance,
    fork_remainder,
    release_run,
    spend_counts,
)
from promptpotter.application.jobs.launcher.admission import refuse_campaign
from promptpotter.application.jobs.launcher.held import JobSpec, stores_of
from promptpotter.application.jobs.launcher.opening import ForkCut, Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.jobs.spawning import tell_spawner
from promptpotter.application.optimizer_manifest import select_optimizer
from promptpotter.application.run_stop import RUN_ENDS, RUN_STOPS, run_end
from promptpotter.application.runner.loop import run_round_loop
from promptpotter.application.runner.round import flush_pending_decisions
from promptpotter.application.session import Session
from promptpotter.config.logging import setup_logging
from promptpotter.config.paths import READOUT_POINTER, user_data_root
from promptpotter.domain.bench import BenchCurve
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.campaign_config import CampaignConfig, start_layer
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.cycle_result import CycleFinal
from promptpotter.domain.cycle_state import CYCLE_TIMELINES, LEDGER_SPEND, wall_clock_of
from promptpotter.domain.fork import ConfigOverrides, RebaseRequest
from promptpotter.domain.job import LaunchMove
from promptpotter.domain.optimizer_state import StateSlice
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import (
    SELF_PAUSE_CAUSE,
    STOP_REASON_INFO,
    StopOutcome,
    StopReason,
    stop_reason_outcome,
)
from promptpotter.domain.records.lineage import CycleFinalRecord, CycleStart
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.spend import MONEY_AXES, Budget, HeldBudget
from promptpotter.domain.spend_rollup import StopSpend
from promptpotter.domain.stop import CycleResult, RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook, require_spend_book
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.io import write_text
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.shared.clock import utcnow_iso


def declare_run_stop(session: Session, end: RunEnd) -> None:
    """THE door of a run's stop, declared where the run ENDS, never at the checkpoint that raised
    it: its end as `run_stop.py::run_end` read it. A pause a ledger asked names its own cause and
    words; else a self-pause's row (`SELF_PAUSE_CAUSE`), else the end's."""
    limits = session.store.campaigns.run_limits(session.at)
    assert limits is not None, "a run stops on the wiring it declared"
    budget = limits.budget
    meter = ceiling_meter(session.purpose)
    # The cycle's claim at its share, which its book reads live; none lands before admission's.
    held = session.store.campaigns.holds(session.hop).claim
    cycle, campaign = spend_counts(session.store, session.hop, meter)
    spend = StopSpend(
        spent=session.store.campaigns.read(session.hop, LEDGER_SPEND).spend,
        meter=meter,
        cycle=cycle,
        campaign=campaign,
        cap=Budget(usd=budget.usd, tokens=budget.tokens),
        share=Budget() if held is None else held.bound.only(MONEY_AXES),
    )
    cause, detail = end.cause, end.detail
    if stop_reason_outcome(end.reason) is StopOutcome.PAUSED:
        asked = session.span.control.take_pause()
        if asked is None:
            cause = SELF_PAUSE_CAUSE.get(end.reason, cause)
        else:
            cause, detail = asked
    stop = RunPhaseRecord.stop(end.reason, cause=cause, detail=detail, spend=spend)
    session.store.campaigns.declare_stop(session.hop, stop, error=end.error)


def close_cycle(
    cycle: Cycle | None,
    session: Session,
    end: RunEnd,
    *,
    config: CampaignConfig,
    rebasing: bool,
) -> CycleResult:
    """THE close of a cycle, where every end of it converges: what it banks, then its stop, then
    the drain. *cycle* is ``None`` where its loop never opened; *rebasing*: the line continues onto
    a fork, whose close banks the launch's clock."""
    finished_at = utcnow_iso()
    selected = select_optimizer(config.optimization)
    store = session.store.campaigns
    # Drained on every exit, a raise while banking included: the artifacts name what landed.
    try:
        scorer = session.state.scoring.scorer
        bench = declare_line_bench(session, config, launch=LaunchWord(ending=end.reason))
        picked = None if cycle is None else cycle.selection
        picked_sp = None if cycle is None else cycle.selected_sp
        spent = round_budget = 0
        curve: BenchCurve | None = None
        if cycle is not None:
            spans = line_spans(session.store, scorer, session.hop)
            spent = sum(len(span.own) for span in spans)
            round_budget = line_round_budget(spans, cycle.config.optimization.budget.rounds)
            curve = read_curve(
                session.store, cycle.bench_passes, scorer, spans, budget=round_budget
            )
        clock = session.span.launch_clock()
        final = CycleFinal(
            result_fitness=None if picked is None or picked.fold is None else picked.fold.fitness,
            fitness_unit=scorer.fitness_unit,
            result_round=0 if picked is None else picked.round,
            origin=None
            if cycle is None
            else own_level(cycle.rounds[0].results, scorer.fitness_unit),
            round_budget=round_budget,
            result_prompt_fields=picked_sp.prompt_fields if picked_sp else {},
            result_pipeline_params=picked_sp.pipeline_params if picked_sp else None,
            wall_clock=wall_clock_of(
                store.read(session.hop, CYCLE_TIMELINES),
                started_at=clock.started_at,
                finished_at=finished_at,
                optimizer_phases=selected.phases,
            ),
            prompt_hashes=selected.prompt_hashes(),
            scorer_id=scorer.id,
            cycle_id=session.cycle_id,
            resumed_from_round=session.state.resumed_from_round,
            curve=curve,
        )
        standing = None if cycle is None else store.standing_rounds(session.hop, moment=None)
        result = CycleResult(
            end=end,
            final=final,
            n_rounds_after_origin=spent,
            # Round 0 is the reference the result is differenced against, never a search result.
            clocks=round_clocks([] if cycle is None else [r for r in cycle.rounds if r.round > 0]),
            bench=bench,
            level_series=None if standing is None else standing.level_series,
            spend=store.read(session.hop, LEDGER_SPEND).spend,
        )
        if not rebasing:
            # Before either declaration: a reader seeing the run stopped finds its clock banked.
            bank_campaign_result(
                session, clock=clock, finished_at=finished_at, optimizer_phases=selected.phases
            )
            # The line's end releases its job's hold: a reader seeing the stop finds it closed.
            if (claim := store.holds(session.hop).claim) is not None:
                release_run(session.store, claim.hold_id)
        if STOP_REASON_INFO[end.reason].outcome is not StopOutcome.PAUSED:
            # A pause leaves the cycle ACTIVE: the PAUSED it declares stays the last declaration read.
            store.append(session.hop, CycleFinalRecord(final=final))
        declare_run_stop(session, end)
        return result
    finally:
        drain_cycle(session)


@contextmanager
def launch_scope(session: Session) -> Iterator[None]:
    """The launch's one scope (`run_scope.py`): round 0, outside every round the loop enters; a
    cell's run nests its own inside the spawner's."""
    start_launch(session)
    with (
        scoped(
            round=0,
            ledger=CycleEventLog.open(CycleDir(session.store.campaigns.cycle_dir(session.hop))),
            account=session.store,
        ),
        session_scope(session),
    ):
        yield


async def open_line(prep: PreparedRun, *, session: Session, mode: RunMode) -> Cycle:
    """The line's cycle, INIT closed: a fork run init took is a cycle of its own."""
    cycle, cut = await open_line_cycle(prep, session=session, mode=mode)
    if cut is not None:
        # On the parent's own ledger, as a rebase's close ends it, before its readout names the fork.
        end = RunEnd(StopReason.REBASED, detail=rebased_detail(session.store, cut))
        close_cycle(None, session, end, config=prep.campaign_config, rebasing=True)
        cycle.session = await onto_fork(session, cut, prep=prep)
    close_init(cycle)
    return cycle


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


def _cut_rebase_fork(
    prep: PreparedRun,
    session: Session,
    rebase_req: RebaseRequest,
    learned: dict[str, StateSlice],
) -> tuple[PreparedRun, ForkCut]:
    """``config_overrides`` re-snapshot BEFORE the mint, so start and in-process config agree. The
    fork's cap is what its line has left; its working state is what the optimizer *learned* on
    the line up to the fire that asked for the fork, since the cut rewinds the line, never that.
    A re-election is the round it hangs from, so the line continues from the arm a layer named.
    Untaken: `onto_fork` takes it."""
    parent = session.hop
    store = session.store.campaigns
    cut = rebase_req.fork_from_round
    overrides = (
        fork_remainder(session.store, parent)
        .past_cut(cut)
        .under(rebase_req.config_overrides or ConfigOverrides())
    )
    prep = replace(prep, campaign_config=prep.campaign_config.overlaid(start_layer(overrides)))
    hung = rebase_req.hangs_from
    picked = hung.election.selected if hung is not None and hung.election is not None else None
    fork = cut_run_fork(
        session,
        cut,
        trigger=rebase_req.trigger,
        reason=rebase_req.reason,
        issued_by=rebase_req.issued_by,
        named=None if picked is None else RoundArm(round=cut - 1, arm=picked),
        # No `origin_prompts`: a rebase replays its origin from the parent's round.
        start=CycleStart(config_overrides=overrides),
    )
    branch = hung or store.standing_rounds(fork.child, moment=None).rounds[cut - 1]
    store.append(
        fork.child,
        branch.restated(branch.optimizer_state.model_copy(update={"slices": learned})),
    )
    return prep, fork


async def _run_line(
    prep: PreparedRun,
    *,
    session: Session,
    mode: RunMode,
    step_rounds: int | None,
) -> tuple[Session, CycleResult]:
    """Each cycle of the line to its close, onto the fork a rebase cut until one ends it. Answers
    the session the line ENDED on: run init may have forked it."""
    while True:
        campaign_config = prep.campaign_config

        cycle: Cycle | None = None
        book: SpendBook | None = None
        try:
            cycle = await open_line(prep, session=session, mode=mode)
            session = cycle.session
            declare_round_allowance(
                session.store,
                session.hop,
                resumed_from_round=session.state.resumed_from_round,
                step_rounds=step_rounds,
            )
            book = require_spend_book("the bench's set-aside")
            end = await run_round_loop(cycle, cycle.config, session)
        except RUN_ENDS as exc:
            end = run_end(exc)

        onto: tuple[PreparedRun, ForkCut] | None = None
        try:
            if cycle is not None:
                # Before the result is built: a decision made after the last round has no next
                # `close_round`, and a rebase's fork lifts it.
                flush_pending_decisions(cycle)
            if (
                cycle is not None
                and book is not None
                and cycle.bench_passes is not None
                and STOP_REASON_INFO[end.reason].grades_selection
            ):
                book.release_aside()
                # Under the last round, as the `held-out` verb grades it (`commands/measuring.py::grade_line_bench`).
                with scoped(round=cycle.rounds[-1].round):
                    cycle.bench_passes = await bench_selection(
                        session,
                        cycle.rounds,
                        points=cycle.points,
                        banked=cycle.bench_passes,
                        trigger=cycle.config.bench_trigger,
                    )
            elif cycle is not None and end.fork is not None and end.owed is None:
                # Before the stop, which names the fork; off the loop: its reads wait on the line. A
                # cancel waits the cut out, so the stop names every child it minted.
                forked, owed = await completing(
                    asyncio.to_thread(
                        _cut_rebase_fork, prep, session, end.fork, cycle.slices.held()
                    )
                )
                onto, end = (
                    forked,
                    replace(end, detail=rebased_detail(session.store, forked[1]), owed=owed),
                )
        except RUN_ENDS as exc:
            # A pause leaves the pass owed, which the resume takes again; anything else that ends it
            # is the stop the cycle closes on, never an escape past `close_cycle`.
            end = run_end(exc)
        cycle_result = close_cycle(
            cycle,
            session,
            end,
            config=campaign_config,
            rebasing=onto is not None and end.owed is None,
        )
        if book is not None:
            # Past the stop record, which names what is left of it: no later run's book holds it.
            book.release_aside()
        # A cancelled line ends on the stop naming its fork, which a resume runs.
        if onto is None or end.owed is not None:
            return session, cycle_result
        # The operator's `--from` rewound the line's first cycle; a fork stands on its rebase's cut.
        mode = mode.model_copy(update={"from_round": None})
        prep, cut = onto
        session = await onto_fork(session, cut, prep=prep)


async def run_optimization(
    session: Session,
    *,
    mode: RunMode,
    budget: HeldBudget,
) -> tuple[Session, CycleResult]:
    """*session*'s cycle MUST be entered (`enter_cycle`): its ledger is the run scope's, bound
    here before origin.

    Answers the session the run ENDED on: a fork run init or a rebase took is a cycle of its own.
    """
    campaign_config = session.bound_resolution.cycle.config
    try:
        with launch_scope(session):
            try:
                prep = await open_launch(session, budget=budget)
            except (*RUN_STOPS, KeyboardInterrupt, asyncio.CancelledError) as stop:
                # Prep sits outside the line's try: unclosed, it leaves a dead run `running`.
                ended = close_cycle(
                    None, session, run_end(stop), config=campaign_config, rebasing=False
                )
            else:
                session, ended = await _run_line(
                    prep, session=session, mode=mode, step_rounds=budget.step_rounds
                )
            if ended.end.owed is not None:
                # The caught instance, not a fresh class — it carries the reason its raise site named.
                raise ended.end.owed
            return session, ended
    finally:
        # Whatever path exits, a fork included: the span left the opened cycle when the line moved.
        session.span.release()


async def run_watched(
    held: HeldLaunch, *, readout_sink: Callable[[str], None] | None
) -> tuple[Session, CycleResult]:
    """A run a person watches (`Inline`): the readout pointer names its cycle first."""
    session = held.opened()
    readout = CycleLayout(session.store.campaigns.cycle_dir(session.hop).absolute()).readout
    # The PATH, never a copy: parallel runs each own their cycle's readout, and one copy interleaves.
    with contextlib.suppress(OSError):
        write_text(user_data_root() / READOUT_POINTER, f"{readout}\n")
    return await run_held(held, readout_sink=readout_sink)


async def run_held(
    held: HeldLaunch, *, readout_sink: Callable[[str], None] | None
) -> tuple[Session, CycleResult]:
    """A launch held here runs inside its opening's exit (*held*'s stack)."""
    async with held.closing:
        return await _run_opened(
            held.opening,
            held.opened(),
            mode=held.mode,
            budget=held.opening.granted,
            readout_sink=readout_sink,
        )


async def run_job(spec: JobSpec) -> StopOutcome | None:
    """A detached launch's run, in the process `held.py::spawn_job` started."""
    stores = stores_of(spec)
    job_registry = JobRegistry(spec.jobs_dir, capacity=resolve_run_capacity)
    # The job, its claim with it, now lives and dies with THIS process: a run killed before it
    # declares itself leaves the cycle free.
    if (adopted := await asyncio.to_thread(job_registry.adopt, spec.job_id)) is None:
        return None
    opening = Opening.of(stores, job_registry, adopted)
    tell_spawner()
    try:
        async with AsyncExitStack() as closing:
            closing.push_async_exit(opening)
            # Asked here alone, under the claim: the admitting process opened nothing of the cycle.
            # A refusal is the job's, never the cycle's stop: the cycle keeps the one it had.
            refuse_campaign(stores, (at := stores.campaigns.campaign_cycle(spec.hop)).campaign)
            request = LaunchRequest(campaign_dataset(stores, at.campaign), Budget(), at)
            (opened,) = await closing.enter_async_context(request.open([opening]))
            opening.owns(spec.hop)
            _, result = await _run_opened(opening, opened, mode=spec.mode, budget=spec.budget)
    except (KeyboardInterrupt, asyncio.CancelledError):
        return StopOutcome.PAUSED
    except Exception:  # noqa: BLE001 -- the opening's exit released the job with it
        return StopOutcome.FAILED
    return stop_reason_outcome(result.end.reason)


async def _run_opened(
    opening: Opening,
    session: Session,
    *,
    mode: RunMode,
    budget: HeldBudget,
    readout_sink: Callable[[str], None] | None = None,
) -> tuple[Session, CycleResult]:
    """THE run of a held launch at every door, an inner seat's too: START, the run, its END, the
    END being *opening*'s exit, which its door's stack holds. Answers the session the run ENDED on
    (`run_optimization`). Its START and its hold wait on gates, off the loop."""
    # Unstamped until its cycle is entered: nothing of this launch reached the cycle before, whose
    # own producer may still be running it.
    opening.owns(None)
    await asyncio.to_thread(opening.job_registry.move, opening.job_id, LaunchMove.START)
    session.span.readout_sink = readout_sink
    await asyncio.to_thread(enter_cycle, session)
    # Anything raised from here fired OUTSIDE the runner's try, an interrupt aside: it stamps.
    opening.running_on(session.hop)
    return await run_optimization(session, mode=mode, budget=budget)


if __name__ == "__main__":
    # The detached run's entry alone lands: the landing completes the inner door's registry, which
    # imports `run_held` from this module, so the module itself never imports the landing.
    from promptpotter.application.maintenance.landing import land_at_entry

    setup_logging()
    _spec = JobSpec.model_validate_json(sys.stdin.buffer.read())
    land_at_entry(every_treatment=False)
    if (_outcome := asyncio.run(run_job(_spec))) is not None and (_code := _outcome.exit_code):
        sys.exit(_code)
