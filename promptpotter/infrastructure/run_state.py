"""A cycle's run state, read off what is declared (its ledger's last `RunPhaseRecord`, its
launch's claim, the pause asked of it) and its holder: the job its claim names, producing on it once it STARTs."""

import time
from pathlib import Path

from promptpotter.domain.arms import draft_rows
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CYCLE_LIVENESS, DECLARED
from promptpotter.domain.phases import (
    LaunchStage,
    PauseCause,
    ProducerReading,
    ProducerState,
    RunPhase,
    RunState,
    StopReading,
)
from promptpotter.domain.records.run_phase import ArmsGate, Ended, Paused, RunPhaseRecord
from promptpotter.infrastructure.heartbeat import HEARTBEAT_INTERVAL_S
from promptpotter.infrastructure.holders import holder_of, read_box, unsaid_ending
from promptpotter.infrastructure.store.command_log import Controls, PauseAsk
from promptpotter.infrastructure.store.io import file_stat
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import read_line

# `RUN_FRESH_S` bounds ANY ledger append (a heartbeat is one); the other two, the last NON-heartbeat one.
RUN_FRESH_S = 30.0
RECENT_STEP_S = 9 * HEARTBEAT_INTERVAL_S
WEDGED_AFTER_S = 30 * HEARTBEAT_INTERVAL_S


def _beat_edge(cycle_dir: Path) -> float | None:
    """The instant its ledger's last append goes stale; ``None`` past it, or where none stands."""
    try:
        edge = file_stat(CycleLayout(cycle_dir).ledger).st_mtime + RUN_FRESH_S
    except OSError:
        return None
    return edge if time.time() < edge else None


def read_run_state(
    *,
    last: RunPhaseRecord | None,
    raised_in: str | None,
    claimed: LaunchStage | None,
    asked: PauseAsk | None,
    producing: bool,
    scoring: bool,
    graded: ProducerReading | None,
) -> RunState:
    """THE precedence ladder, over what is declared (the ledger's last `RunPhaseRecord`, the launch's claim, the pause
    asked) and whether its holder is *producing* on it, a *scoring* pass or a run. *graded* is a producer's clock grade
    (`_graded`): the clocks only grade attachment, so a quiet producer reads WEDGED, still attached; ``None`` where no
    producer holds the cycle."""
    declared = None if last is None else last.state.run_phase
    terminal = declared is RunPhase.TERMINAL
    # A pause is asked of a producer: with none holding the cycle, a RUNNING or GATE one is owed (SILENT).
    asked = asked if producing and (scoring or not terminal) else None
    if not producing and claimed is not None:
        return RunState(claimed, ProducerReading.of(ProducerState.CLAIMED))
    if not producing or graded is None:
        owed = declared in (RunPhase.RUNNING, RunPhase.GATE)
        producer = ProducerReading.of(ProducerState.SILENT if owed else ProducerState.ABSENT)
    elif declared is RunPhase.GATE:
        producer = ProducerReading.of(ProducerState.HELD)
    else:
        producer = graded
    # Before the lifecycle: a pass scores ended cycles too, and a pause asked of it is standing.
    if scoring:
        run = RunState(RunPhase.PAUSED if asked is not None else RunPhase.SCORING, producer)
    elif last is not None and isinstance(last.state, Ended):
        return RunState(RunPhase.TERMINAL, producer, stop=last.stop_reading(raised_in))
    elif asked is not None or declared is RunPhase.PAUSED:
        run = RunState(RunPhase.PAUSED, producer)
    elif producer.state is ProducerState.HELD and last is not None and isinstance(last.state, ArmsGate):
        drafts = draft_rows(last.state.drafts, last.state.ran_at)
        return RunState(RunPhase.GATE, producer, drafts=drafts, held_at=last.timestamp)
    else:
        return RunState(RunPhase.RUNNING if producer.attached else RunPhase.DETACHED, producer)
    if run.run_phase is not RunPhase.PAUSED:
        return run
    # A pass declares no stop: the pause it reads as is the one asked of it.
    if not scoring and last is not None and isinstance(last.state, Paused):
        return run._replace(stop=last.stop_reading(raised_in))
    if asked is None:
        return run
    return run._replace(
        stop=StopReading(stop_reason=None, cause=PauseCause.COMMAND, detail=asked.said, site=None, at=asked.at)
    )


def _graded(cycle_dir: Path) -> ProducerReading:
    """A held producer's clock grade: WEDGED past its beat or long silent with no call open."""
    progress = read_line(cycle_dir, CYCLE_LIVENESS)
    now = time.time()
    silent = None if progress.progressed_at is None else max(0.0, now - progress.progressed_at)
    open_for = None if progress.waiting_since is None else max(0.0, now - progress.waiting_since)
    if _beat_edge(cycle_dir) is None or (open_for is None and silent is not None and silent > WEDGED_AFTER_S):
        state = ProducerState.WEDGED
    elif silent is not None and silent <= RECENT_STEP_S:
        state = ProducerState.LIVE
    else:
        state = ProducerState.IDLE
    return ProducerReading.of(state, silent_for_s=silent, open_for_s=open_for)


def derive_run_state(
    cycle_dir: Path, hop: CycleHop, inbox: Controls, jobs_dir: Path, claimer: str | None, *, own_job: str | None = None
) -> RunState:
    """*claimer*: the job whose claim of the cycle the account's book filed last, its holder while in flight.
    *own_job*: the reader's, whose claim is no other launch's."""
    holder = holder_of(jobs_dir, hop, claimer)
    producing = holder is not None and holder.producing
    # The pause asked of the hold now on the cycle, as its loop takes it (`for_holds`): one asked of
    # a run whose job has moved on or ended stands for that run alone.
    hold = holder.job.job_id if producing and holder is not None else None
    claimed = None if producing or holder is None or holder.job.job_id == own_job else holder.stage
    # No producer on it: how its last claim ended unsaid by a run, as that job's release filed it.
    box = read_box(jobs_dir)
    job = None if claimer is None else box.jobs.get(claimer)
    filed = None if producing or job is None else unsaid_ending(jobs_dir, job, box)
    declared = read_line(cycle_dir, DECLARED)
    return read_run_state(
        last=declared.last,
        raised_in=declared.raised_in,
        claimed=claimed,
        asked=inbox.for_holds({hold}).pause,
        producing=producing,
        scoring=producing and holder is not None and holder.scoring,
        graded=_graded(cycle_dir) if producing else None,
    )._replace(refused_with=filed)


def producer_stamps(
    cycle_dir: Path, hop: CycleHop, jobs_dir: Path, claimer: str | None
) -> tuple[tuple[object, ...] | None, float | None]:
    """What moves `derive_run_state` beside its ledger: its holder, whose every move is a box log line (its death too,
    once swept: `reaper.py::sweep_deaths`), and the beat's edge, an instant no write marks."""
    holder = holder_of(jobs_dir, hop, claimer)
    held = None if holder is None else (holder.job.job_id, holder.stage, holder.producing)
    return held, _beat_edge(cycle_dir)
