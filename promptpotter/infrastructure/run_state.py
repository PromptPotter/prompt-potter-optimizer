"""A cycle's run state, read off what is declared (its ledger's last `RunPhaseRecord`, its
launch's claim, the pause asked of it) and its two locks' liveness."""

from __future__ import annotations

import time
from pathlib import Path

from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_state import CYCLE_HOLDS, CYCLE_LIVENESS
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
from promptpotter.domain.refusal import Refusal
from promptpotter.infrastructure.heartbeat import HEARTBEAT_INTERVAL_S
from promptpotter.infrastructure.holders import holder_of, refused_path
from promptpotter.infrastructure.producer_lock import cycle_held, pass_held
from promptpotter.infrastructure.store.command_log import Controls, PauseAsk
from promptpotter.infrastructure.store.io import file_stat
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import read_file, read_line

# `RUN_FRESH_S` bounds ANY ledger append (a heartbeat is one); the other two, the last NON-heartbeat one.
RUN_FRESH_S = 30.0
RECENT_STEP_S = 9 * HEARTBEAT_INTERVAL_S
WEDGED_AFTER_S = 30 * HEARTBEAT_INTERVAL_S


def _beat_stale_after(cycle_dir: Path) -> float | None:
    try:
        beat = file_stat(CycleLayout(cycle_dir).ledger).st_mtime
    except OSError:
        return None
    return beat + RUN_FRESH_S


def _beating(cycle_dir: Path) -> bool:
    edge = _beat_stale_after(cycle_dir)
    return edge is not None and time.time() < edge


def read_run_state(
    *,
    last: RunPhaseRecord | None,
    claimed: LaunchStage | None,
    asked: PauseAsk | None,
    cycle_held: bool,
    pass_held: bool,
    graded: ProducerReading | None,
) -> RunState:
    """THE precedence ladder, over what is declared (the ledger's last `RunPhaseRecord`, the
    launch's claim, the pause asked) and the two locks' liveness alone. *graded* is a held
    producer's clock grade (`_graded`): the clocks only grade attachment, so a quiet producer
    reads WEDGED, still attached; ``None`` where no producer holds the cycle."""
    declared = None if last is None else last.state.run_phase
    terminal = declared is RunPhase.TERMINAL
    scoring = cycle_held and pass_held
    # A pause is asked of a producer: with none holding the cycle, a RUNNING one is owed (SILENT).
    asked = asked if cycle_held and (scoring or not terminal) else None
    if not cycle_held and claimed is not None:
        return RunState(claimed, ProducerReading.of(ProducerState.CLAIMED))
    if not cycle_held or graded is None:
        owed = declared is RunPhase.RUNNING
        producer = ProducerReading.of(ProducerState.SILENT if owed else ProducerState.ABSENT)
    elif declared is RunPhase.GATE:
        producer = ProducerReading.of(ProducerState.HELD)
    else:
        producer = graded
    # Before the lifecycle: a pass scores ended cycles too, and a pause asked of it is standing.
    if scoring:
        run = RunState(RunPhase.PAUSED if asked is not None else RunPhase.SCORING, producer)
    elif last is not None and isinstance(last.state, Ended):
        return RunState(RunPhase.TERMINAL, producer, stop=last.stop_reading)
    elif asked is not None or declared is RunPhase.PAUSED:
        run = RunState(RunPhase.PAUSED, producer)
    elif (
        producer.state is ProducerState.HELD
        and last is not None
        and isinstance(last.state, ArmsGate)
    ):
        return RunState(
            RunPhase.GATE, producer, drafts=len(last.state.drafts), held_at=last.timestamp
        )
    else:
        return RunState(RunPhase.RUNNING if producer.attached else RunPhase.DETACHED, producer)
    if run.run_phase is not RunPhase.PAUSED:
        return run
    # A pass declares no stop: the pause it reads as is the one asked of it.
    if not scoring and last is not None and isinstance(last.state, Paused):
        return run._replace(stop=last.stop_reading)
    if asked is None:
        return run
    return run._replace(
        stop=StopReading(
            stop_reason=None,
            cause=PauseCause.COMMAND,
            detail=f"pause by {asked.issued_by.display}",
            at=asked.at,
        )
    )


def _graded(cycle_dir: Path) -> ProducerReading:
    """A held producer's clock grade: WEDGED past its beat or long silent with no call open."""
    progress = read_line(cycle_dir, CYCLE_LIVENESS)
    now = time.time()
    silent = None if progress.progressed_at is None else max(0.0, now - progress.progressed_at)
    open_for = None if progress.waiting_since is None else max(0.0, now - progress.waiting_since)
    if not _beating(cycle_dir) or (
        open_for is None and silent is not None and silent > WEDGED_AFTER_S
    ):
        state = ProducerState.WEDGED
    elif silent is not None and silent <= RECENT_STEP_S:
        state = ProducerState.LIVE
    else:
        state = ProducerState.IDLE
    return ProducerReading.of(state, silent_for_s=silent, open_for_s=open_for)


def _claimed(cycle_dir: Path, jobs_dir: Path, own_job: str | None = None) -> LaunchStage | None:
    holder = holder_of(jobs_dir, cycle_dir)
    if holder is None or (holder.job is not None and holder.job.job_id == own_job):
        return None
    return holder.stage


def derive_run_state(
    cycle_dir: Path,
    inbox: Controls,
    jobs_dir: Path,
    *,
    own_hold: bool = False,
    own_job: str | None = None,
) -> RunState:
    """*own_hold*: the reader holds the producer lock itself, so the hold is no producer's and a
    run declared RUNNING with no live claim reads SILENT. *own_job*: the reader's, whose claim is
    no other launch's."""
    held = not own_hold and cycle_held(cycle_dir)
    # The pause asked of the hold now on the cycle, as its loop takes it (`for_hold`): one asked of
    # a run whose lock is released and whose job has not ended yet stands for that run alone.
    holder = holder_of(jobs_dir, cycle_dir) if held else None
    hold = None if holder is None or holder.job is None else holder.job.job_id
    # No producer on it: how its last claim ended unsaid by a run, as that job's release filed it.
    last_holder = None if held else read_line(cycle_dir, CYCLE_HOLDS).holder
    path = None if last_holder is None else refused_path(jobs_dir, last_holder.hold_id)
    filed = None if path is None else read_file(path, Refusal.model_validate_json)
    return read_run_state(
        last=read_line(cycle_dir, last(RunPhaseRecord, CYCLE)),
        claimed=None if held else _claimed(cycle_dir, jobs_dir, own_job),
        asked=inbox.for_hold(hold).pause,
        cycle_held=held,
        pass_held=held and pass_held(cycle_dir),
        graded=_graded(cycle_dir) if held else None,
    )._replace(refused_with=filed)


def producer_stamps(cycle_dir: Path, jobs_dir: Path) -> tuple[object, ...]:
    """What moves `derive_run_state` that no write stamps: both locks' liveness (a producer's death
    unlinks nothing), the beat's edge (a pass that dies writes nothing) and its claim, which ends
    with its job's producer."""
    return (
        cycle_held(cycle_dir),
        pass_held(cycle_dir),
        _beating(cycle_dir),
        _claimed(cycle_dir, jobs_dir),
    )
