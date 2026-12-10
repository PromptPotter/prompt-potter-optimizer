"""A launch's run: a job's one entry (`run_job`), its line of cycles (`run_optimization`) and each cycle's close."""

import asyncio
import contextlib
import time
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
    EnteredCycle,
    close_init,
    drain_cycle,
    enter_cycle,
    onto_fork,
    open_launch,
    open_line_cycle,
)
from promptpotter.application.initialization.scoring_scope import session_scope
from promptpotter.application.jobs.launcher.admission import declare_round_allowance
from promptpotter.application.jobs.launcher.opening import Opening, release_run
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.run_stop import RUN_ENDS, RUN_STOPS, run_end
from promptpotter.application.runner.loop import run_round_loop
from promptpotter.application.runner.round import flush_pending_decisions
from promptpotter.application.session import Session, run_stop_record
from promptpotter.config.paths import READOUT_POINTER
from promptpotter.domain.arms import Concluded
from promptpotter.domain.bench import BenchCurve
from promptpotter.domain.command_payloads import ForkCyclePayload, StartRunPayload
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.cycle_result import CycleFinal
from promptpotter.domain.cycle_state import CYCLE_TIMELINES, LEDGER_SPEND, RESUMED_FROM_ROUND, wall_clock_of
from promptpotter.domain.fork import ConfigOverrides, RebaseRequest
from promptpotter.domain.job import Job, LaunchMove
from promptpotter.domain.optimizer_state import StateSlice
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import STOP_REASON_INFO, StopOutcome, StopReason
from promptpotter.domain.records.lineage import CycleFinalRecord, CycleStart
from promptpotter.domain.run_handles import LaunchClock
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.stop import CycleResult, RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.spend_book import SpendBook, require_spend_book
from promptpotter.infrastructure.run_scope import held, run_scope, scoped
from promptpotter.infrastructure.store.io import write_text
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import NotFoundError


def close_cycle(
    cycle: Cycle | None, session: Session, end: RunEnd, *, entered: EnteredCycle, rebasing: bool
) -> CycleResult:
    """THE close of a cycle, where every end of it converges: what it banks, then its stop, then
    the drain of what it *entered*. *cycle* is ``None`` where its loop never opened; *rebasing*: the
    line continues onto a fork, whose close banks the launch's clock."""
    finished_at = utcnow_iso()
    selected = session.bound_resolution.optimizer
    store = session.store.campaigns
    # Drained on every exit, a raise while banking included: the artifacts name what landed.
    try:
        scorer = session.scoring.scorer
        bench = declare_line_bench(session, launch=LaunchWord(ending=end.reason))
        picked = None if cycle is None else cycle.selection
        picked_sp = None if cycle is None else cycle.adopted_point
        spent = round_budget = 0
        curve: BenchCurve | None = None
        if cycle is not None:
            spans = line_spans(session.store, scorer, session.hop)
            spent = sum(len(span.own) for span in spans)
            round_budget = line_round_budget(spans, session.run_budget().rounds)
            curve = read_curve(session.store, cycle.bench_passes, scorer, spans, budget=round_budget)
        clock = held(run_scope().launch_clock, LaunchClock)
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
            lift_levels=None if standing is None else store.lift_levels(session.hop),
            spend=store.spend(session.hop, LEDGER_SPEND).spend,
        )
        if not rebasing:
            # Before either declaration: a reader seeing the run stopped finds its clock banked.
            bank_campaign_result(session, clock=clock, finished_at=finished_at, optimizer_phases=selected.phases)
        if STOP_REASON_INFO[end.reason].outcome is not StopOutcome.PAUSED:
            # A pause leaves the cycle ACTIVE: the PAUSED it declares stays the last declaration read.
            store.append(session.hop, CycleFinalRecord(final=final))
        if not rebasing:
            # A rebase's cut filed its stop in the step that moved its job off it (`bench/fork.py::cut_run_fork`).
            job_id = session.run_grant().job_id
            declare_run_stop(session, end, job_id=job_id)
            # Its stop voided what the run was asked while its job held the cycle; then the hold closes.
            release_run(session.store, job_id)
        return result
    finally:
        drain_cycle(session, entered)


def declare_run_stop(session: Session, end: RunEnd, *, job_id: str) -> None:
    """THE door of a run's stop, declared where the run ENDS, never at the checkpoint that raised
    it: its end as `run_stop.py::run_end` read it. A rebase's is filed by its cut, in the step that
    lands its job on the fork (`bench/fork.py::cut_run_fork`)."""
    session.store.campaigns.declare_stop(session.hop, run_stop_record(session, end, job_id=job_id), error=end.error)


@contextmanager
def launch_scope(session: Session, clock: LaunchClock) -> Iterator[None]:
    """The launch's one scope (`run_scope.py`), on the *clock* its START took: round 0, outside every round the loop
    enters; a cell's run nests its own inside the spawner's. Its control is its opener's (an L4 seat's), armed by
    `arm_run_controls`."""
    with (
        scoped(
            launch_clock=clock,
            pause=run_control(),
            round=0,
            ledger=CycleEventLog.open(CycleDir(session.store.campaigns.cycle_dir(session.hop))),
            account=session.store,
        ),
        session_scope(session),
    ):
        yield


async def open_line(
    origin: Concluded, framing: TaskDecomposition, *, session: Session, entered: EnteredCycle, mode: RunMode
) -> tuple[Cycle, EnteredCycle]:
    """The line's cycle, INIT open for `close_init`, and what it entered: a fork run init took is a cycle of its own."""
    cycle, fork = await open_line_cycle(origin, framing, session=session, mode=mode)
    if fork is not None:
        # On the parent's own ledger, its stop filed by the cut, before its readout names the fork.
        end = RunEnd(StopReason.REBASED, detail=rebased_detail(session.store, session.hop, fork))
        close_cycle(None, session, end, entered=entered, rebasing=True)
        cycle.session, entered = await onto_fork(session, entered, fork)
    return cycle, entered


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
    origin: Concluded, framing: TaskDecomposition, *, session: Session, entered: EnteredCycle, mode: RunMode
) -> tuple[Session, CycleResult]:
    """Each cycle of the line to its close, onto the fork a rebase cut until one ends it, the last it
    *entered* released on every exit. Answers the session the line ENDED on: run init may fork it."""
    try:
        while True:
            cycle: Cycle | None = None
            book: SpendBook | None = None
            try:
                cycle, entered = await open_line(origin, framing, session=session, entered=entered, mode=mode)
                close_init(cycle)
                session = cycle.session
                declare_round_allowance(
                    session.store,
                    session.hop,
                    resumed_from_round=session.store.campaigns.read(session.hop, RESUMED_FROM_ROUND),
                    step_rounds=session.run_grant().step_rounds,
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
                    onto = forked
                    end = replace(end, detail=rebased_detail(session.store, session.hop, forked), owed=owed)
            except RUN_ENDS as exc:
                # A pause leaves the pass owed, which the resume takes again; anything else that ends it
                # is the stop the cycle closes on, never an escape past `close_cycle`.
                end = run_end(exc)
            cycle_result = close_cycle(
                cycle, session, end, entered=entered, rebasing=onto is not None and end.owed is None
            )
            if book is not None:
                # Past the stop record, which names what is left of it: no later run's book holds it.
                book.release_aside()
            # A cancelled line ends on the stop naming its fork, which a resume runs.
            if onto is None or end.owed is not None:
                return session, cycle_result
            # The operator's `--from` rewound the line's first cycle; a fork stands on its rebase's cut.
            mode = mode.model_copy(update={"from_round": None})
            session, entered = await onto_fork(session, entered, onto)
    finally:
        entered.release()


async def run_optimization(
    session: Session, *, mode: RunMode, entered: EnteredCycle, clock: LaunchClock
) -> tuple[Session, CycleResult]:
    """*session*'s cycle MUST be *entered* (`enter_cycle`): its ledger is the run scope's, bound
    here before origin, on the *clock* its START took.

    Answers the session the run ENDED on: a fork run init or a rebase took is a cycle of its own.
    """
    try:
        with launch_scope(session, clock):
            try:
                origin, framing = await open_launch(session)
            except (*RUN_STOPS, KeyboardInterrupt, asyncio.CancelledError) as stop:
                # Prep sits outside the line's try: unclosed, it leaves a dead run `running`.
                ended = close_cycle(None, session, run_end(stop), entered=entered, rebasing=False)
            else:
                session, ended = await _run_line(origin, framing, session=session, entered=entered, mode=mode)
            if ended.end.owed is not None:
                # The caught instance, not a fresh class — it carries the reason its raise site named.
                raise ended.end.owed
            return session, ended
    finally:
        # Whatever path exits; the line released each cycle it moved onto (a second close is none).
        entered.release()


def job_run_mode(stores: Stores, job: Job) -> RunMode:
    """How *job*'s run walks its line, as the command it acts for filed it; plainly where it acts for none (an L4
    seat) or its kind asks no mode."""
    if (command := job.command) is None:
        return RunMode()
    if (record := stores.commands.book().filing(command.command_id)) is None:
        raise NotFoundError(f"the command {command.command_id} job {job.job_id} acts for is gone")
    return record.payload.mode if isinstance(record.payload, StartRunPayload | ForkCyclePayload) else RunMode()


def _start(stores: Stores, opening: Opening) -> tuple[LaunchClock, RunMode]:
    """START: the launch's clock IS its job's START line, its monotonic read beside it."""
    mode = job_run_mode(stores, opening.job)
    if (job := opening.job_registry.move(opening.job_id, LaunchMove.START)) is None or job.started_at is None:
        raise RuntimeError(f"job {opening.job_id} is gone before its START")
    return LaunchClock(started_at=job.started_at, monotonic=time.monotonic()), mode


async def run_job(
    job_id: str, session: Session, *, readout_sink: Callable[[str], None] | None
) -> tuple[Session, CycleResult]:
    """THE run of a held job at every door, a job's own process and an inner seat's too, on the *session* its
    opener bound (`stages.py::job_cycle`, a seat its own): START, the run, its END, the END being its exit, held from
    here. Where a person watches (*readout_sink*) the readout pointer names its cycle first. Answers the session the
    run ENDED on (`run_optimization`). Its START and its hold wait on gates, off the loop."""
    # Unstamped until its cycle is entered: nothing of this launch reached the cycle before, whose own producer
    # may still be running it.
    async with await asyncio.to_thread(Opening.of, session.store, job_id) as opening:
        if readout_sink is not None:
            readout = CycleLayout(session.store.campaigns.cycle_dir(session.hop).absolute()).readout
            # The PATH, never a copy: parallel runs each own their cycle's readout, and one copy interleaves.
            with contextlib.suppress(OSError):
                write_text(session.store.root.home / READOUT_POINTER, f"{readout}\n")
        clock, mode = await asyncio.to_thread(_start, session.store, opening)
        entered = await asyncio.to_thread(enter_cycle, session, sink=readout_sink)
        # Anything raised from here fired OUTSIDE the runner's try, an interrupt aside: it stamps.
        opening.running_on(session.hop)
        return await run_optimization(session, mode=mode, entered=entered, clock=clock)
