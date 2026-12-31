import textwrap
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import assert_never

from promptpotter.application.views.render.primitives import (
    BOLD,
    BOX_WIDTH,
    GREEN,
    RED,
    RESET,
    YELLOW,
    _dbox_block,
    _node_line,
    _table,
    fmt_coverage,
    level_lines,
    part_column,
    render_pipeline_overlay,
)
from promptpotter.config.paths import short_form
from promptpotter.config.settings import ENV_FILE
from promptpotter.domain.bench import bench_said
from promptpotter.domain.command_kinds import NextAct
from promptpotter.domain.command_payloads import PAYLOAD_MODELS
from promptpotter.domain.cycle_result import CycleFinal
from promptpotter.domain.dashboard_rows import ServedRound
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.paired_reading import CoverageState, ReadPair, level_said
from promptpotter.domain.phases import STOP_REASON_INFO, PauseCause, StopOutcome, StopReason, stop_said
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.domain.records.run_phase import ErrorRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.results_health import health_reading, origin_said
from promptpotter.domain.round import Election, Round
from promptpotter.domain.round_ending import ROUND_ADVANCE_INFO, StallEffect
from promptpotter.domain.ruler import THETA_CAVEAT_INFO, AbilityReading, LevelSeries, UnreadAbility
from promptpotter.domain.run_standing import RoundClocks, closed_after_origin
from promptpotter.domain.said import Said, said_text
from promptpotter.domain.scoring import GradedParts
from promptpotter.domain.spend import HOST, key_said
from promptpotter.domain.spend_rows import MeteredSpend
from promptpotter.domain.stop import CycleResult
from promptpotter.shared.clock import duration_words
from promptpotter.shared.identity import TERMINAL_IDENTITY_ID


def _spelled(act: NextAct) -> str:
    """The terminal's spelling of *act*: its kind's verb and the positional or flag its payload declares for its field
    (`CommandPayload.cli_spelling`); kind-less, a config path's `--set`, else the field itself."""
    if act.reads:
        return f"else read `{act.reads}`"
    # A start-run's value is the literal its field takes; any other's describes one.
    value = f" {act.value}" if act.payload else f" <{act.value}>" if act.value else ""
    if not act.kind:
        if act.field.startswith("config."):
            return f"`--set {act.field}={act.value}`"
        return f"`{act.field}: {act.value}`" if act.value else f"`{act.field}`"
    model = PAYLOAD_MODELS[act.kind]
    spelled = model.cli_spelling(act.field) if act.field else ""
    if spelled and not spelled.startswith("-"):
        spelled = value.strip() or f"<{spelled}>"
    elif spelled:
        spelled += value
    return f"`{model.kind.cli_verb}{f' {spelled}' if spelled else ''}`"


def acts_line(acts: Sequence[NextAct]) -> list[str]:
    """The terminal's commands for the acts past a stop or a refusal."""
    spelled = list(dict.fromkeys(_spelled(act) for act in acts))
    return [f"cli:  {'; '.join(spelled)}"] if spelled else []


def own_words(text: str, tenant_id: str) -> str:
    """*text* as the terminal says it: where nobody signed in, the box's key is its one person's."""
    return text.replace(key_said(HOST), "your key") if tenant_id == TERMINAL_IDENTITY_ID else text


def refusal_text(refused: Refusal, tenant_id: str) -> str:
    """A refusal as the terminal says it: its message, its acts in the terminal's verbs, its notes."""
    message, unset = own_words(refused.message, tenant_id), refused.details.get("key")
    if refused.code == "no_api_key" and "own key" not in message and tenant_id == TERMINAL_IDENTITY_ID:
        message = f"Your {refused.details['provider']} key is not set: put {unset}=YOUR_KEY in {ENV_FILE}."
    return "\n\n".join([f"Error: {message}", *acts_line(refused.next_acts), *refused.notes])


def stop_next_lines(stop_reason: StopReason, found: str = "") -> list[str]:
    """The step past a stop, its run's own (*found*) before its reason's, and the terminal's commands for it."""
    info = STOP_REASON_INFO[stop_reason]
    return [*([f"next: {step}"] if (step := found or info.next_step) else []), *acts_line(info.next_acts)]


def stop_lines(
    stop_reason: StopReason,
    *,
    detail: str,
    found: str,
    cause: PauseCause | None = None,
    bench: Said | None = None,
    error: ErrorRecord | None = None,
) -> list[str]:
    """A stop at every surface that names one: its outcome, ``stop_said``, ``stop_next_lines``, then what the stop's
    line does not say: the bench's status and the error's kind."""
    said = stop_said(stop_reason, cause=cause, detail=detail)
    outcome = STOP_REASON_INFO[stop_reason].outcome
    lines = [f"{outcome.value.upper()} · {said}", *stop_next_lines(stop_reason, found)]
    if bench is not None:
        lines.append(f"Bench        {said_text(bench)}")
    if error is not None:
        lines += [f"Error        {error.kind}", *([error.detail] if error.detail else [])]
    return lines


def render_progress_table(rounds: Sequence[Round], series: LevelSeries, parts: GradedParts) -> str:
    if not rounds:
        return ""
    # Trend reads ABILITY, never fitness: under `per_round_resubset` consecutive fitnesses sit different exams.
    prev: AbilityReading | None = None
    rows = []
    for rr in rounds:
        read, level, fold = series.levels[rr.round], series.level(rr.round), rr.fold
        step = None if level is None or prev is None else level.lift_over(prev)
        prev = prev if level is None else level
        rows.append(
            [
                f"  {rr.round}",
                "—" if fold is None or (fitness := fold.role("fitness")) is None else fitness.point,
                0 if fold is None else fold.total,
                "—" if fold is None or (composite := fold.role("composite")) is None else composite.point,
                "---" if read is None else "unrated" if isinstance(read, UnreadAbility) else f"{read.theta:+.3f}",
                "-" if step is None else f"{step.value:+.3f}",
            ]
        )
    spec = [("Round", "<7"), part_column(parts.fitness, 10), ("n", ">6"), part_column(parts.composite, 11)]
    spec += [("Ability θ", ">11"), ("Trend", ">10")]
    return "\n".join(_node_line(line) for line in [*_table(spec, rows), ""])


def round_verdict_basis(round_result: Round) -> list[str]:
    lines: list[str] = []
    # The pair the round was decided on: its test separates a resolved round from one that
    # resolved nothing, which read the same point.
    election = round_result.election
    if isinstance(pair := election.deciding_pair, ReadPair):
        stop = pair.coverage.state is CoverageState.SELECTED_BY_STOP
        lift = pair.headline
        verdict = lift.verdict if lift.separated else f"{YELLOW}{lift.verdict}{RESET}"
        lines.append(
            f"decided on {fmt_coverage(pair.coverage)}, lift {lift.estimate.text}"
            + (", stopped before covering the adopted's cells" if stop else "")
            + f"  |  {verdict}"
        )
    return lines


def render_round_stats(round_result: RoundClosedRecord, basis: FoldBasis) -> str:
    fold = round_result.fold
    # The arm it ended on, else the scoreboard's first panel row, never a private argmax that can star another.
    panel = (row.reading for row in round_result.ranked() if row.reading.arm.key in round_result.proposed)
    read = (r.own for r in (round_result.headline, *panel) if r is not None)
    own = next((own for own in read if own is not None and own.n), None)
    fitness = "no graded cell" if own is None else level_said(own.graded_parts.fitness, own.fitness)
    suffix = f"  ({fold.deprecated} deprecated)" if fold is not None and fold.total and fold.deprecated else ""
    # A round that proposed nothing measured its origin alone.
    evaluated = f"  |  evaluated: {round_result.candidates_scored} candidates" if round_result.proposed else ""
    lines = [_node_line(f"{fitness}{suffix}{evaluated}")]

    h = round_result.health
    if (reading := health_reading(round_result.round, h)) is not None:
        if h.grade == "critical":
            lines.append(_node_line(f"{BOLD}{RED}⛔ CRITICAL — {reading.advice}{RESET}"))
        elif h.grade == "degraded":
            lines.append(_node_line(f"{YELLOW}⚠ DEGRADED — {reading.advice}{RESET}"))
    start = None if round_result.start is None else origin_said(round_result.start, h)
    if start is not None and start.tone == "danger":
        lines.append(_node_line(f"{BOLD}{RED}⛔ CRITICAL — {start.detail}{RESET}"))
    elif start is not None and start.tone == "warn":
        lines.append(_node_line(f"{YELLOW}⚠ {start.label} — {start.detail}{RESET}"))

    # No per-node tally: `terminal_node` is the deepest node each sample REACHED, constant on a healthy round.
    if fold is not None and fold.degraded and fold.walked:
        lines.append(_node_line(f"Degradation: {fold.degraded / fold.walked:.0%}"))
    if fold is not None:
        lines += map(_node_line, level_lines(fold, basis))
    return "\n".join(lines)


def render_advance_status(election: Election, stall: int) -> str:
    info = ROUND_ADVANCE_INFO[election.advance]
    if election.stall is StallEffect.RESETS:
        return _node_line(f"{GREEN}✓ {info.label}, auto-continuing...{RESET}")
    rounds = "round" if stall == 1 else "rounds"
    return _node_line(f"{YELLOW}⚠ {info.label} — {stall} {rounds} since one separated{RESET}")


def render_round_block(served: ServedRound) -> list[str]:
    """The round's text off the round as the dashboard serves it: where an evaluator parts the series, the
    optimizer's stats and notes, and its promotion's hold, or the caveat that withholds it."""
    facts = served.optimizer_facts
    lines = [] if served.regraded is None else [f"{YELLOW}⚠ {served.regraded}{RESET}"]
    lines += [f"{f.label}: {f.text}" for f in facts if f.kind == "stat"]
    lines += [f"{f.label}: {line}" for f in facts if f.kind == "note" for line in f.text.splitlines()]
    if (hold := hold_line(served)) is not None:
        lines.append(hold)
    return [_node_line(line) for line in lines]


def hold_line(served: ServedRound) -> str | None:
    """The promotion's hold as served: its lift, else the caveat that withholds it; ``None`` where neither stands."""
    if served.hold_up is not None:
        return f"held up: the promotion holds {served.hold_up.text} over the adopted pick"
    if (caveat := served.hold_withheld) is not None:
        return f"θ hold withheld: {THETA_CAVEAT_INFO[caveat].label} [{caveat.value}]"
    return None


def render_holds(rounds: Sequence[ServedRound]) -> list[str]:
    """Each promotion's hold on the stopping close's scale, where its own close read it earlier."""
    return [f"  r{r.round} {hold}" for r in rounds if (hold := hold_line(r)) is not None]


def render_completion(
    result: CycleResult,
    spend: MeteredSpend,
    *,
    pipeline_schema: PipelineSchema | None = None,
    dataset_name: str | None = None,
    campaign_dir: Path,
) -> str:
    # The outcome, never the member: more than one stop reason is PAUSED.
    info = STOP_REASON_INFO[result.end.reason]
    match info.outcome:
        case StopOutcome.PAUSED:
            title = f"{YELLOW}{BOLD}PAUSED{RESET} — resumable"
        case StopOutcome.FAILED:
            title = f"{RED}{BOLD}{info.label.upper()}{RESET} — no result"
        case StopOutcome.HALTED:
            title = f"{YELLOW}{BOLD}HALTED{RESET} — {info.label}; best so far kept"
        case StopOutcome.SUCCESS:
            title = f"{GREEN}{BOLD}OPTIMIZATION COMPLETE{RESET}"
        case _:
            assert_never(info.outcome)

    # The rounds that stand on the line, never one a rewind replaced.
    standing = 0 if result.lift_levels is None else closed_after_origin(list(result.lift_levels.picks))
    headline = f"Rounds       {standing:<15d}"
    if result.final.result_fitness is not None:
        headline += f"Selected     fitness {result.final.result_fitness.point} (round {result.final.result_round})"
    # Repeated under a terminal's readout: a notebook cell has no readout, only this box.
    end, bench = result.end, bench_said(result.bench, campaign_dir.name)
    fields = [
        *stop_lines(end.reason, detail=end.detail, found=end.next_step, bench=bench, error=end.error),
        headline,
        f"Spend        {spend.billed_beside_incurred}",
    ]
    named = {"Dataset": dataset_name, "Campaign": campaign_dir.name, "Cycle ID": result.final.cycle_id}
    fields += [f"{word:<12} {name}" for word, name in named.items() if name]

    wrapped = [
        line for field in fields for line in textwrap.wrap(field, width=BOX_WIDTH - 4, subsequent_indent=" " * 13)
    ]
    out = ["", _dbox_block(title, *wrapped)]
    if overlay_block := render_pipeline_overlay(result.final.result_pipeline_params, pipeline_schema):
        out += ["", overlay_block]
    out += [
        "",
        f"Directory: {short_form(campaign_dir)}",
        "  campaign.json          — manifest",
        f"  cycles/{result.final.cycle_id or '?'}/  — session telemetry (dashboard.json) + rounds + readout.log",
    ]
    if result.final.result_fitness is not None and info.outcome is not StopOutcome.PAUSED:
        out.append(f"The best prompt: python -m promptpotter export --tier prompt {campaign_dir.name}")
    return "\n".join(out)


def _by_node(by_kind: Mapping[str, Mapping[str, float]]) -> list[str]:
    rows = [(s, f"`{n}` ({kind})") for kind, by_node in by_kind.items() for n, s in by_node.items()]
    return [f"{name} {duration_words(s)}" for s, name in sorted(rows, key=lambda row: -row[0])]


def render_cycle_final(final: CycleFinal, clocks: RoundClocks) -> list[str]:
    """An ended cycle's round clocks and its wall clock, the two denominators APART: from the
    ledger's first record, never a clean machine, so `init` is preflight, not setup."""
    clock = final.wall_clock

    def rounds(n: int | None) -> str:
        return "—" if n is None else f"{n} ({duration_words(clock.round_ended_s.get(str(n)))})"

    phases = sorted(clock.phase_s.items(), key=lambda kv: -kv[1])
    # `None` (no fresh cell measured) and 0.0 are opposite readings.
    unworked = "no fresh cell measured" if clock.unworked_s is None else duration_words(clock.unworked_s)
    lines = [
        f"rounds_to_separable {rounds(clocks.rounds_to_separable)} · rounds_to_improved (a new "
        f"best selected, no interval) {rounds(clocks.rounds_to_improved)}",
        " · ".join(
            [
                f"wall clock: elapsed {duration_words(clock.elapsed_s)}",
                *(f"{phase} {duration_words(s)}" for phase, s in phases),
                f"a gate {duration_words(clock.gate_s)}",
                f"unattributed {duration_words(clock.unattributed_s)}",
                f"cells not ALLOWED to spend {unworked}",
            ]
        ),
    ]
    if outside := _by_node(clock.unbracketed_call_s):
        lines.append(f"calls outside every phase: {' · '.join(outside)}")
    if worked := _by_node(clock.worked_s):
        # Summed CALL time, not a share of the clock: concurrent cells overshoot it.
        lines.append(f"call time per node, replays excluded: {' · '.join(worked)}")
    return [f"  {line}" for line in lines]
