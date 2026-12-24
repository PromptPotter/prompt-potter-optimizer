"""A launch's run: a job's one entry (`run_job`), its line of cycles (`_run_line`) and each cycle's close."""

import asyncio
import contextlib
import time
from collections.abc import Callable, Iterator
from contextlib import AbstractAsyncContextManager, contextmanager
from dataclasses import replace

from promptpotter.application.bench.cycle import Cycle
from promptpotter.application.bench.fork import cut_run_fork, fork_remainder, rebased_detail
from promptpotter.application.bench.line import (
    LaunchWord,
    bank_campaign_result,
    bench_selection,
    declare_line_bench,
    line_round_budget,
    line_rounds,
    line_spans,
    own_level,
    read_curve,
)
from promptpotter.application.initialization.open_cycle import (
    EnteredCycle,
    close_init,
    completing,
    drain_cycle,
    enter_cycle,
    onto_fork,
    open_launch,
    open_line_cycle,
)
from promptpotter.application.initialization.scoring_scope import session_scope
from promptpotter.application.jobs.launcher.admission import declare_round_allowance
from promptpotter.application.jobs.launcher.opening import Opening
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
from promptpotter.domain.job import Job
from promptpotter.domain.optimizer_state import StateSlice
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import STOP_REASON_INFO, StopOutcome, StopReason
from promptpotter.domain.records.lineage import CycleFinalRecord, CycleStart
from promptpotter.domain.run_handles import LaunchClock
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.run_standing import round_clocks
from promptpotter.domain.spend import MeterAmount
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
    cycle: Cycle | None, session: Session, end: RunEnd, *, entered: EnteredCycle, stops: str | None
) -> CycleResult:
    """THE close of a cycle, where every end of it converges: what it banks, then its stop, then
    the drain of what it *entered*. *cycle* is ``None`` where its loop never opened; *stops* is the job whose run
    ends here, by its id, since a cut that raised may have moved it off the cycle; ``None``: the line continues onto
    a fork, whose close banks the launch's clock."""
    finished_at = utcnow_iso()
    selected = session.bound_resolution.optimizer
    store = session.store.campaigns
    # Drained on every exit, a raise while banking included: the artifacts name what landed.
    try:
        evaluator = session.evaluator_setup.evaluator
        bench = declare_line_bench(session.store, session.at, launch=LaunchWord(ending=end.reason))
        picked = None if cycle is None else cycle.selection
        picked_sp = None if cycle is None else cycle.adopted_point
        spent = round_budget = 0
        curve: BenchCurve | None = None
        if cycle is not None:
            spans = line_spans(session.store, evaluator, session.hop)
            spent = len(line_rounds(spans))
            round_budget = line_round_budget(spans, session.run_budget().rounds)
            curve = read_curve(session.store, cycle.bench_passes, evaluator, spans, budget=round_budget)
        clock = held(run_scope().launch_clock, LaunchClock)
        final = CycleFinal(
            result_fitness=None if picked is None or picked.fold is None else picked.fold.value("fitness"),
            result_unit=evaluator.role("fitness").unit,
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
            evaluator_id=evaluator.id,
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
        if stops is not None:
            # Before either declaration: a reader seeing the run stopped finds its clock banked.
            bank_campaign_result(session, clock=clock, finished_at=finished_at, optimizer_phases=selected.phases)
        if STOP_REASON_INFO[end.reason].outcome is not StopOutcome.PAUSED:
            # A pause leaves the cycle ACTIVE: the PAUSED it declares stays the last declaration read.
            store.append(session.hop, CycleFinalRecord(final=final))
        if stops is not None:
            # A rebase's cut filed its stop in the step that moved its job off it (`bench/fork.py::cut_run_fork`).
            # Its hold closes at its job's exit, past the drain (`opening.py::Opening`).
            holds = None if cycle is None else cycle.resume_holds()
            declare_run_stop(session, end, job_id=stops, resume_holds=holds)
        return result
    finally:
        drain_cycle(session, entered)


def declare_run_stop(session: Session, end: RunEnd, *, job_id: str, resume_holds: MeterAmount | None = None) -> None:
    """THE door of a run's stop, declared where the run ENDS, never at the checkpoint that raised
    it: its end as `run_stop.py::run_end` read it. A rebase's is filed by its cut, in the step that
    lands its job on the fork (`bench/fork.py::cut_run_fork`)."""
    record = run_stop_record(session, end, job_id=job_id, resume_holds=resume_holds)
    session.store.campaigns.declare_stop(session.hop, record, error=end.error)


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
    origin: Concluded, *, session: Session, entered: EnteredCycle, mode: RunMode
) -> tuple[Cycle, EnteredCycle]:
    """The line's cycle, INIT open for `close_init`, and what it entered: a fork run init took is a cycle of its own."""
    cycle, fork = await open_line_cycle(origin, session=session, mode=mode)
    if fork is not None:
        # On the parent's own ledger, its stop filed by the cut, before its readout names the fork.
        end = RunEnd(StopReason.REBASED, detail=rebased_detail(session.store, session.hop, fork))
        close_cycle(None, session, end, entered=entered, stops=None)
        cycle.session, entered = await onto_fork(session, entered, fork)
    return cycle, entered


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
    picked = hung.election.selected if hung is not None else None
    fork = cut_run_fork(
        session,
        cut,
        rebase_req.ask,
        named=None if picked is None else RoundArm(round=cut - 1, arm=picked),
        # No `origin_prompts`: a rebase replays its origin from the parent's round.
        start=CycleStart(config_overrides=overrides),
    )
    branch = hung or store.standing_rounds(fork, moment=None).rounds[cut - 1]
    store.append(fork, branch.restated(branch.optimizer_state.model_copy(update={"slices": learned})))
    return fork


async def _run_line(
    origin: Concluded, *, session: Session, entered: EnteredCycle, mode: RunMode, job_id: str
) -> tuple[Session, CycleResult]:
    """Each cycle of *job_id*'s line to its close, onto the fork a rebase cut until one ends it, the last it
    *entered* released on every exit. Answers the session the line ENDED on: run init may fork it."""
    onto: CycleHop | None = None
    try:
        while True:
            cycle: Cycle | None = None
            book: SpendBook | None = None
            try:
                cycle, entered = await open_line(origin, session=session, entered=entered, mode=mode)
                close_init(cycle)
                session = cycle.session
                if onto is None:
                    # The launch's own cycle: a rebase's cut stood what is left of it on its fork.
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
                # A `rows=origin` binding replaced the session its cycle carries: the close reads that one.
                session = cycle.session

            onto = None
            # What a cut raised past its LAND: its job stands on a fork nothing entered.
            strayed: BaseException | None = None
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
                            session, cycle.rounds, banked=cycle.bench_passes, trigger=cycle.config.bench_trigger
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
                if session.store.campaigns.holder(session.hop) is None:
                    strayed = exc
            stops = job_id if onto is None or end.owed is not None else None
            cycle_result = close_cycle(cycle, session, end, entered=entered, stops=stops)
            if book is not None:
                # Past the stop record, which names what is left of it: no later run's book holds it.
                book.release_aside()
            if strayed is not None:
                raise strayed  # past the parent's stop: the job's exit declares the fork's (`JobRegistry.stops`)
            # A cancelled line ends on the stop naming its fork, which a resume runs.
            if onto is None or stops is not None:
                return session, cycle_result
            # The operator's `--from` rewound the line's first cycle; a fork stands on its rebase's cut.
            mode = mode.model_copy(update={"from_round": None})
            session, entered = await onto_fork(session, entered, onto)
    finally:
        entered.release()


def job_run_mode(stores: Stores, job: Job) -> RunMode:
    """How *job*'s run walks its line, as the command it acts for filed it; plainly where it acts for none (an L4
    seat) or its kind asks no mode."""
    if (command := job.command) is None:
        return RunMode()
    if (record := stores.commands.book().filing(command.command_id)) is None:
        raise NotFoundError(f"the command {command.command_id} job {job.job_id} acts for is gone")
    return record.payload.mode if isinstance(record.payload, StartRunPayload | ForkCyclePayload) else RunMode()


def _start(
    session: Session, opening: Opening, sink: Callable[[str], None] | None
) -> tuple[LaunchClock, RunMode, EnteredCycle]:
    """START, then the cycle's entry, in one step: the launch's clock IS its job's START line, its monotonic read
    beside it; its mode read first, where a raise is still a refusal."""
    mode = job_run_mode(session.store, opening.job_registry.known(opening.job_id))
    clock = LaunchClock(started_at=opening.start(), monotonic=time.monotonic())
    return clock, mode, enter_cycle(session, sink=sink)


# A job's act past its ask, in the process that runs it: everything from its money admission to its cycle, held and
# opened (`commands/launching.py::job_act` for the command it acts, an L4 seat its own). Handed in: the acts sit above.
type JobAct = Callable[[Opening], AbstractAsyncContextManager[Session]]


async def run_job(
    job_id: str, stores: Stores, act: JobAct, *, readout_sink: Callable[[str], None] | None = None
) -> tuple[Session, CycleResult]:
    """THE run of a job at every door, a job's own process and an inner seat's too, from its id alone: its exit from
    the first line, its *act* (admitted, held on its cycle, the cycle opened), START, the run, its END. Until its
    START a raise is the job's refusal, on its END line, and its cycle keeps the stop it had; past it the refusal its
    line stopped on is filed there too, beside its cycle's stop (`RunEnd.refused`). Where a person watches
    (*readout_sink*) the readout pointer names its cycle first. Answers the session the run ENDED on: a fork run init
    or a rebase took is a cycle of its own. Its START and its hold wait on gates, off the loop."""
    # Its job's claim holds the cycle: a raise stamps it (its release, `JobRegistry.release`), an interrupt from its
    # START (`Opening.start`) on declared by its runner; its exit closes its hold, then ENDs it.
    async with await asyncio.to_thread(Opening.of, stores, job_id) as opening, act(opening) as session:
        if readout_sink is not None:
            readout = CycleLayout(session.store.campaigns.cycle_dir(session.hop).absolute()).readout
            # The PATH, never a copy: parallel runs each own their cycle's readout, and one copy interleaves.
            with contextlib.suppress(OSError):
                write_text(session.store.root.home / READOUT_POINTER, f"{readout}\n")
        # Run to its end whatever cancels it: a cancel stops no thread, and one surfacing here would leave a START
        # line, or a RUNNING cycle, that neither this exit nor the region below declares. The cancel is its first stop.
        (clock, mode, entered), owed = await completing(asyncio.to_thread(_start, session, opening, readout_sink))
        try:
            # The entered cycle's ledger is the run scope's, bound before origin.
            with launch_scope(session, clock):
                try:
                    if owed is not None:
                        raise owed
                    origin = await open_launch(session)
                except (*RUN_STOPS, KeyboardInterrupt, asyncio.CancelledError) as stop:
                    # Prep sits outside the line's try: unclosed, it leaves a dead run `running`.
                    ended = close_cycle(None, session, run_end(stop), entered=entered, stops=job_id)
                else:
                    session, ended = await _run_line(origin, session=session, entered=entered, mode=mode, job_id=job_id)
                # The refusal its line closed into the cycle's stop: its job's END line's, never re-raised.
                opening.refused = ended.end.refused
                if ended.end.owed is not None:
                    # The caught instance, not a fresh class — it carries the reason its raise site named.
                    raise ended.end.owed
                return session, ended
        finally:
            # Whatever path exits; the line released each cycle it moved onto (a second close is none).
            entered.release()
