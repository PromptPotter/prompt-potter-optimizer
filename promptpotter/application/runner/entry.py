"""A launch's run: a held launch's one entry (`run_held`), its line of cycles (`run_optimization`) and each
cycle's close."""

import asyncio
import contextlib
from collections.abc import Awaitable, Callable, Iterator
from contextlib import contextmanager
from dataclasses import replace

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.bench.fork import cut_run_fork, fork_remainder, rebased_detail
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
from promptpotter.application.initialization.open_cycle import (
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
from promptpotter.application.jobs.launcher.admission import declare_round_allowance
from promptpotter.application.jobs.launcher.opening import release_run
from promptpotter.application.run_stop import RUN_ENDS, RUN_STOPS, run_end
from promptpotter.application.runner.loop import run_round_loop
from promptpotter.application.runner.round import flush_pending_decisions
from promptpotter.application.session import Session
from promptpotter.config.paths import READOUT_POINTER
from promptpotter.domain.arms import Concluded
from promptpotter.domain.bench import BenchCurve
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_result import CycleFinal
from promptpotter.domain.cycle_state import CYCLE_TIMELINES, LEDGER_SPEND, RESUMED_FROM_ROUND, wall_clock_of
from promptpotter.domain.fork import ConfigOverrides, RebaseRequest
from promptpotter.domain.job import LaunchMove
from promptpotter.domain.optimizer_state import StateSlice
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import SELF_PAUSE_CAUSE, STOP_REASON_INFO, StopOutcome, StopReason, stop_reason_outcome
from promptpotter.domain.records.lineage import CycleFinalRecord, CycleStart
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import MONEY_AXES, Budget, HeldBudget
from promptpotter.domain.spend_rollup import StopSpend
from promptpotter.domain.stop import CycleResult, RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook, require_spend_book, spend_counts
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
    meter, budget = ceiling_meter(session.purpose), limits.budget
    # Its job's claim of the cycle at its share, which its book reads live; none lands before admission's.
    job = session.span.held
    held = None if job is None else session.store.campaigns.claim(session.hop, job.job_id)
    store = session.store
    cycle, campaign = spend_counts(store.campaigns, store.charges, session.hop, meter)
    spend = StopSpend(
        spent=session.store.campaigns.spend(session.hop, LEDGER_SPEND).spend,
        meter=meter,
        cycle=cycle,
        campaign=campaign,
        cap=Budget(usd=budget.usd, tokens=budget.tokens),
        share=Budget() if held is None else held.bound.only(MONEY_AXES),
    )
    cause, detail = end.cause, end.detail
    if end.reason in (StopReason.SPEND_BUDGET, StopReason.TOKEN_BUDGET) and not detail:
        detail = spend.counted_words()
    if stop_reason_outcome(end.reason) is StopOutcome.PAUSED:
        asked = session.span.control.take_pause()
        if asked is None:
            cause = SELF_PAUSE_CAUSE.get(end.reason, cause)
        else:
            cause, detail = asked
    stop = RunPhaseRecord.stop(end.reason, cause=cause, detail=detail, spend=spend)
    session.store.campaigns.declare_stop(session.hop, stop, error=end.error)


def close_cycle(cycle: Cycle | None, session: Session, end: RunEnd, *, rebasing: bool) -> CycleResult:
    """THE close of a cycle, where every end of it converges: what it banks, then its stop, then
    the drain. *cycle* is ``None`` where its loop never opened; *rebasing*: the line continues onto
    a fork, whose close banks the launch's clock."""
    finished_at = utcnow_iso()
    selected = session.bound_resolution.optimizer
    store = session.store.campaigns
    # Drained on every exit, a raise while banking included: the artifacts name what landed.
    try:
        scorer = session.scoring.scorer
        bench = declare_line_bench(session, launch=LaunchWord(ending=end.reason))
        picked = None if cycle is None else cycle.selection
        picked_sp = None if cycle is None else cycle.selected_sp
        spent = round_budget = 0
        curve: BenchCurve | None = None
        if cycle is not None:
            spans = line_spans(session.store, scorer, session.hop)
            spent = sum(len(span.own) for span in spans)
            round_budget = line_round_budget(spans, session.span.run_budget().rounds)
            curve = read_curve(session.store, cycle.bench_passes, scorer, spans, budget=round_budget)
        clock = session.span.launch_clock()
        final = CycleFinal(
            result_fitness=None if picked is None or picked.fold is None else picked.fold.fitness,
            fitness_unit=scorer.fitness_unit,
            result_round=0 if picked is None else picked.round,
            origin=None if cycle is None else own_level(cycle.rounds[0].results),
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
            resumed_from_round=store.read(session.hop, RESUMED_FROM_ROUND),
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
            spend=store.spend(session.hop, LEDGER_SPEND).spend,
        )
        if not rebasing:
            # Before either declaration: a reader seeing the run stopped finds its clock banked.
            bank_campaign_result(session, clock=clock, finished_at=finished_at, optimizer_phases=selected.phases)
            # The line's end releases its job's hold: a reader seeing the stop finds it closed.
            if (held := session.span.held) is not None:
                release_run(session.store, held.job_id)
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


async def open_line(origin: Concluded, framing: TaskDecomposition, *, session: Session, mode: RunMode) -> Cycle:
    """The line's cycle, INIT closed: a fork run init took is a cycle of its own."""
    cycle, fork = await open_line_cycle(origin, framing, session=session, mode=mode)
    if fork is not None:
        # On the parent's own ledger, as a rebase's close ends it, before its readout names the fork.
        end = RunEnd(StopReason.REBASED, detail=rebased_detail(session.store, session.hop, fork))
        close_cycle(None, session, end, rebasing=True)
        cycle.session = await onto_fork(session, fork)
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


def _cut_rebase_fork(session: Session, rebase_req: RebaseRequest, learned: dict[str, StateSlice]) -> CycleHop:
    """``config_overrides`` land on the fork's start, which its resolution lays (`onto_fork`). The fork's cap is what
    its line has left; its working state is what the optimizer *learned* on the line up to the fire that asked for the
    fork, since the cut rewinds the line, never that. A re-election is the round it hangs from, so the line continues
    from the arm a layer named. Untaken: `onto_fork` takes it."""
    parent = session.hop
    store = session.store.campaigns
    cut = rebase_req.fork_from_round
    overrides = (
        fork_remainder(session.store, parent).past_cut(cut).under(rebase_req.config_overrides or ConfigOverrides())
    )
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
    branch = hung or store.standing_rounds(fork, moment=None).rounds[cut - 1]
    store.append(fork, branch.restated(branch.optimizer_state.model_copy(update={"slices": learned})))
    return fork


async def _run_line(
    origin: Concluded, framing: TaskDecomposition, *, session: Session, mode: RunMode, step_rounds: int | None
) -> tuple[Session, CycleResult]:
    """Each cycle of the line to its close, onto the fork a rebase cut until one ends it. Answers
    the session the line ENDED on: run init may have forked it."""
    while True:
        cycle: Cycle | None = None
        book: SpendBook | None = None
        try:
            cycle = await open_line(origin, framing, session=session, mode=mode)
            session = cycle.session
            declare_round_allowance(
                session.store,
                session.hop,
                resumed_from_round=session.store.campaigns.read(session.hop, RESUMED_FROM_ROUND),
                step_rounds=step_rounds,
            )
            book = require_spend_book("the bench's set-aside")
            end = await run_round_loop(cycle)
        except RUN_ENDS as exc:
            end = run_end(exc)
        if cycle is not None:
            # The scoring lock replaced the session its cycle carries: the close reads that one.
            session = cycle.session

        onto: CycleHop | None = None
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
                    asyncio.to_thread(_cut_rebase_fork, session, end.fork, cycle.slices.held())
                )
                onto, end = (forked, replace(end, detail=rebased_detail(session.store, session.hop, forked), owed=owed))
        except RUN_ENDS as exc:
            # A pause leaves the pass owed, which the resume takes again; anything else that ends it
            # is the stop the cycle closes on, never an escape past `close_cycle`.
            end = run_end(exc)
        cycle_result = close_cycle(cycle, session, end, rebasing=onto is not None and end.owed is None)
        if book is not None:
            # Past the stop record, which names what is left of it: no later run's book holds it.
            book.release_aside()
        # A cancelled line ends on the stop naming its fork, which a resume runs.
        if onto is None or end.owed is not None:
            return session, cycle_result
        # The operator's `--from` rewound the line's first cycle; a fork stands on its rebase's cut.
        mode = mode.model_copy(update={"from_round": None})
        session = await onto_fork(session, onto)


async def run_optimization(session: Session, *, mode: RunMode, budget: HeldBudget) -> tuple[Session, CycleResult]:
    """*session*'s cycle MUST be entered (`enter_cycle`): its ledger is the run scope's, bound
    here before origin.

    Answers the session the run ENDED on: a fork run init or a rebase took is a cycle of its own.
    """
    try:
        with launch_scope(session):
            try:
                origin, framing = await open_launch(session, budget=budget)
            except (*RUN_STOPS, KeyboardInterrupt, asyncio.CancelledError) as stop:
                # Prep sits outside the line's try: unclosed, it leaves a dead run `running`.
                ended = close_cycle(None, session, run_end(stop), rebasing=False)
            else:
                session, ended = await _run_line(
                    origin, framing, session=session, mode=mode, step_rounds=budget.step_rounds
                )
            if ended.end.owed is not None:
                # The caught instance, not a fresh class — it carries the reason its raise site named.
                raise ended.end.owed
            return session, ended
    finally:
        # Whatever path exits, a fork included: the span left the opened cycle when the line moved.
        session.span.release()


async def run_held(held: HeldLaunch, *, readout_sink: Callable[[str], None] | None) -> tuple[Session, CycleResult]:
    """THE run of a held launch at every door, a job's own process and an inner seat's too: START, the run, its END,
    the END being its opening's exit, which *held*'s stack holds. Where a person watches (*readout_sink*) the readout
    pointer names its cycle first. Answers the session the run ENDED on (`run_optimization`). Its START and its hold
    wait on gates, off the loop."""
    session, opening = held.opened(), held.opening
    if readout_sink is not None:
        readout = CycleLayout(session.store.campaigns.cycle_dir(session.hop).absolute()).readout
        # The PATH, never a copy: parallel runs each own their cycle's readout, and one copy interleaves.
        with contextlib.suppress(OSError):
            write_text(session.store.root.home / READOUT_POINTER, f"{readout}\n")
    async with held.closing:
        # Unstamped until its cycle is entered: nothing of this launch reached the cycle before, whose
        # own producer may still be running it.
        opening.owns(None)
        await asyncio.to_thread(opening.job_registry.move, opening.job_id, LaunchMove.START)
        session.span.readout_sink = readout_sink
        await asyncio.to_thread(enter_cycle, session)
        # Anything raised from here fired OUTSIDE the runner's try, an interrupt aside: it stamps.
        opening.running_on(session.hop)
        return await run_optimization(session, mode=held.request.mode, budget=opening.granted)
