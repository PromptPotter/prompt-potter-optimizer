"""A cycle's run state, read off what is declared (its ledger's last `RunPhaseRecord`, its
launch's claim, the pause asked of it) and its holder: the job its claim names, producing on it once it STARTs."""

import time
from pathlib import Path

from promptpotter.domain.change import change_text
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import DECLARED, CycleState
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.phases import (
    LaunchStage,
    PauseCause,
    ProducerReading,
    ProducerState,
    RunPhase,
    RunState,
    StopReading,
)
from promptpotter.domain.records.run_phase import ArmsGate, Ended, Paused, Running, RunPhaseRecord
from promptpotter.infrastructure.heartbeat import HEARTBEAT_INTERVAL_S
from promptpotter.infrastructure.holders import holder_of, read_box, unsaid_ending
from promptpotter.infrastructure.store.command_log import Controls, PauseAsk
from promptpotter.infrastructure.store.io import file_stat
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import read_line, read_state

# Bounds ANY ledger append: a call, a cell or a hold open beats, so a producer past it is getting nowhere.
RUN_FRESH_S = 30.0
RECENT_STEP_S = 9 * HEARTBEAT_INTERVAL_S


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
    since: str | None,
    graded: ProducerReading | None,
) -> RunState:
    """THE precedence ladder, over what is declared (the ledger's last `RunPhaseRecord`, the launch's claim, the pause
    asked) and whether its holder is *producing* on it, a *scoring* pass or a run, STARTed at
    *since*. *graded* is a producer's clock grade (`_graded`): the clocks only grade attachment, so a quiet producer reads WEDGED, still attached; ``None`` where no
    producer holds the cycle."""
    declared = None if last is None else last.state
    stop = None if last is None else last.stop_reading(raised_in)
    if not producing and claimed is not None:
        return RunState(claimed, ProducerReading.of(ProducerState.CLAIMED))
    if not producing or graded is None:
        owed = isinstance(declared, Running | ArmsGate)
        producer = ProducerReading.of(ProducerState.SILENT if owed else ProducerState.ABSENT)
    else:
        producer = ProducerReading.of(ProducerState.HELD) if isinstance(declared, ArmsGate) else graded
    # A pass scores ended cycles too, and declares no stop.
    if isinstance(declared, Ended) and not scoring:
        return RunState(RunPhase.TERMINAL, producer, stop=stop)
    if not producing:
        # A pause is asked of a producer: with none, a running or holding cycle died where it stood.
        gone = RunPhase.MINTED if declared is None else RunPhase.DETACHED
        return RunState(RunPhase.PAUSED if isinstance(declared, Paused) else gone, producer, stop=stop)
    # A pause declared before its START is the last run's: resumed, it has yet to declare itself.
    paused = last is not None and isinstance(declared, Paused) and (since is None or last.timestamp >= since)
    if asked is not None:
        if scoring or not paused:
            stop = StopReading(stop_reason=None, cause=PauseCause.COMMAND, detail=asked.said, site=None, at=asked.at)
        return RunState(RunPhase.PAUSING, producer, stop=stop)
    if scoring:
        return RunState(RunPhase.SCORING, producer)
    if last is not None and isinstance(declared, ArmsGate):
        return RunState(RunPhase.GATE, producer, held_at=last.timestamp)
    if isinstance(declared, Paused) and not paused:
        return RunState(RunPhase.STARTING, ProducerReading.of(ProducerState.CLAIMED))
    return RunState(RunPhase.PAUSING if paused else RunPhase.RUNNING, producer, stop=stop)


def _graded(cycle_dir: Path) -> ProducerReading:
    """A held producer's clock grade: WEDGED past its beat."""
    since, now = read_state(cycle_dir, CycleState.waiting_since), time.time()
    state = ProducerState.WEDGED if _beat_edge(cycle_dir) is None else ProducerState.LIVE
    return ProducerReading.of(state, open_for_s=None if since is None else max(0.0, now - since))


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
    # No producer on it: how its last launch ended before it started, as that job's release filed it. A pass is no launch,
    # a run that started and died was refused nothing, and neither was one withdrawn.
    job = None if claimer is None else read_box(jobs_dir).jobs.get(claimer)
    unstarted = job is not None and isinstance(job.holder, CampaignLaunch) and job.started_at is None
    filed = None if producing or job is None or not unstarted or job.withdrawn else unsaid_ending(jobs_dir, job)
    declared = read_line(cycle_dir, DECLARED)
    state = read_run_state(
        last=declared.last,
        raised_in=declared.raised_in,
        claimed=claimed,
        asked=inbox.for_holds({hold}).pause,
        producing=producing,
        scoring=producing and holder is not None and holder.scoring,
        since=None if holder is None else holder.job.started_at,
        graded=_graded(cycle_dir) if producing else None,
    )
    held = read_state(cycle_dir, CycleState.arms_held) if state.run_phase is RunPhase.GATE else None
    offered = () if held is None else held.drafts
    drafts = tuple(d.said.model_copy(update={"sub": change_text(d.changed_from)}) for d in offered)
    return state._replace(refused_with=filed, drafts=drafts)


def producer_stamps(
    cycle_dir: Path, hop: CycleHop, jobs_dir: Path, claimer: str | None
) -> tuple[tuple[object, ...] | None, float | None]:
    """What moves `derive_run_state` beside its ledger: its holder, whose every move is a box log line (its death too,
    once swept: `reaper.py::sweep_deaths`), and the beat's edge, an instant no write marks."""
    holder = holder_of(jobs_dir, hop, claimer)
    held = None if holder is None else (holder.job.job_id, holder.stage, holder.producing)
    return held, _beat_edge(cycle_dir)
