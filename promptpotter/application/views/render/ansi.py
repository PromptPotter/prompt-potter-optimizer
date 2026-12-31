from collections.abc import Iterator, Mapping, Sequence
from itertools import chain, groupby
from typing import assert_never

from promptpotter.application.views.render.primitives import (
    BOLD,
    CYAN,
    DIM,
    GREEN,
    RED,
    RESET,
    YELLOW,
    _node_block,
    _node_line,
    _node_top,
    _round_rule,
    _scoreboard,
    composite_lines,
    said_line,
)
from promptpotter.domain.arms import ArmState
from promptpotter.domain.bench import BENCH_HEADLINE
from promptpotter.domain.change import Change, ChangedFrom, Who, changed_from
from promptpotter.domain.failures import COLLAPSE_WORDS, collapse_counts, collapse_reason
from promptpotter.domain.paired_reading import READING_STATE_INFO, level_said
from promptpotter.domain.phase_acts import (
    ROWS_RAN_LABELS,
    CellFormula,
    CountFact,
    FitnessFact,
    InitClosed,
    InitOpened,
    MeasureOpened,
    PassOpened,
    ProposeClosed,
    ProposeOpened,
    SettingsFact,
    StepClosed,
    StepFact,
    StepOpened,
    TextFact,
    fold_fitness,
)
from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.records.passes import PassGradedRecord
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import THETA_CAVEAT_INFO, AbilityReading, UnreadAbility
from promptpotter.domain.scoring import GradedParts
from promptpotter.domain.spend import LineKey, Spend
from promptpotter.domain.spend_rows import MeteredSpend, SpendRow, StopSpend
from promptpotter.domain.units import level_text
from promptpotter.domain.verification import NoiseBand, VerifyReading
from promptpotter.shared.answer_text import truncate


def _render_init_enter(v: InitOpened) -> str:
    if not v.warnings:
        return ""
    out = [""]
    for w in v.warnings:
        out.append(f"{YELLOW}⚠ {BOLD}{w.title}{RESET}")
        out.append(f"    {YELLOW}{w.detail}{RESET}")
    return "\n".join(out)


def _render_init_exit(v: InitClosed) -> str:
    fitness = "—" if v.origin_fitness is None else _fact_text(v.origin_fitness)
    out = [
        f"  {GREEN}✓{RESET} Initialized  origin fitness={fitness}  "
        f"cycle={v.cycle_id}  samples={v.samples}  bench={v.bench_samples} held out"
    ]
    suffix = f"  (task_context={v.framing_keys} keys)" if v.framing_keys else ""
    if v.cached_rounds > 0:
        out.append(f"    Resuming round {v.resumed_from_round} ({v.cached_rounds} prior rounds cached){suffix}")
    else:
        tail = f"  — starting at round {v.resumed_from_round}{suffix}"
        out.append(f"    Starting fresh (no prior rounds for this cycle){tail}")
    return "\n".join(out)


def render_round_start(v: ProposeOpened, round_num: int | None, parent: Round, schema: PipelineSchema) -> str:
    """*parent* is the round the parent last ended (``parent_round``): its head and its level."""
    round_label = f"ROUND {round_num}" if v.budget_rounds is None else f"ROUND {round_num}/{v.budget_rounds}"
    # The header renders before candidates exist: it describes the parent.
    head = parent.head.individual
    preview = "\n\n".join(head.render(node) for node in schema.prompt_nodes()).strip()
    return "\n".join(
        [
            "",
            _round_rule(round_label),
            "",
            _node_block(
                "GENERATE",
                *_fact_lines(
                    {
                        "Parent fitness": fold_fitness(parent.fold),
                        "Parent prompt": TextFact(value=preview or "(empty)"),
                        "Candidates": None if v.arms is None else CountFact(value=v.arms),
                        **v.facts,
                        "Model": TextFact(value=v.model or "(default)"),
                    },
                    cut=True,
                ),
            ),
        ]
    )


def render_population(
    v: ProposeClosed,
    round_num: int | None,
    *,
    proposer: str,
    held: Mapping[str, ArmState],
    arms: Sequence[ArmState],
    who: Who,
) -> str:
    """Each proposal (an arm of *arms*, the round's announced, slotted this round) and what it changed of its parent."""
    src = "loaded from disk" if v.replayed else "from LLM"
    arms = [arm for arm in arms if arm.position is not None and arm.position.round == round_num]
    out = [f"  {GREEN}✓{RESET} {len(arms)} candidates generated ({src})", ""]
    collapses = collapse_counts(arm.validation_failures for arm in arms)
    if bits := [f"{collapses[r]} {w}" for r, w in COLLAPSE_WORDS.items() if collapses.get(r)]:
        n_valid = len(arms) - sum(collapses.values())
        said = f"{proposer} produced {' / '.join(bits)} variant(s) — synthetic-zeroed (no API cost)."
        out.append(
            _node_line(f"{YELLOW}⚠ {said} yield={n_valid / len(arms):.0%} ({n_valid}/{len(arms)} valid).{RESET}")
        )
    for arm in arms:
        for state in changed_from(arm, held, who)[:1]:
            nothing = ": nothing" if state.changes == [] else ""
            out.append(_node_line(f"{BOLD}{arm.label}{RESET} changed from {state.said}{nothing}"))
            out.extend(map(_node_line, change_lines([state])))
    return "\n".join(out)


_CHANGE_INK = {"same": ("", " "), "gone": (RED, "-"), "new": (YELLOW, "+")}
# The most lines of a changed run printed; the page opens the rest.
_CHANGE_RUN = 8


def change_lines(states: Sequence[ChangedFrom]) -> Iterator[str]:
    """Against the first of *states* alone: a candidate's parent."""
    for state in states[:1]:
        yield from chain.from_iterable(map(_change_lines, state.changes or ()))
        yield from [f"  {DIM}{state.written.said}{RESET}"] if state.written else ()


def _change_lines(change: Change) -> Iterator[str]:
    yield f"  {CYAN}{change.at}{RESET}"
    for sign, run in groupby(change.lines, key=lambda line: line.sign):
        (ink, mark), texts = _CHANGE_INK[sign], [f"{x.text}{RESET}   {DIM}{x.by.said}" if x.by else x.text for x in run]
        if sign == "same" and len(texts) > 2:
            yield f"    {DIM}  … {len(texts)} lines unchanged{RESET}"
            continue
        yield from (f"    {ink}{mark} {text}{RESET}" for text in texts[:_CHANGE_RUN])
        if len(texts) > _CHANGE_RUN:
            yield f"    {DIM}{mark} … {len(texts) - _CHANGE_RUN} more{RESET}"


def _render_measure_enter(phase: str, v: MeasureOpened) -> str:
    chosen = "" if v.rows == "random" else f", rows {ROWS_RAN_LABELS[v.rows]}"
    # A round that proposed nothing still walks its reference.
    alone = "the origin" if phase == CampaignPhase.ORIGIN else "no candidate, the parent alone,"
    walked = f"{v.candidates} candidate{'' if v.candidates == 1 else 's'}" if v.candidates else alone
    return "\n" + _node_top("MEASURE", f"{walked} on {v.cells} cells{chosen}")


def render_round_verdict(
    v: Round,
    basis: Sequence[str],
    level: AbilityReading | UnreadAbility | None,
    *,
    parts: GradedParts,
    composite_text: CellFormula | None,
) -> str:
    """Never re-chosen by a point estimate here, which could name another arm than the one kept."""
    # Less the proposals an invariant collapsed: they burned no call.
    arms = [
        row.reading for row in v.ranked() if collapse_reason(v.arms[row.reading.arm.key].validation_failures) is None
    ]
    out: list[str] = [""]
    if board := _scoreboard(arms, parts):
        out.append(board)

    fold = v.fold
    selected = next((s.vs_reference for s in arms if s.election.selected), None)
    said = {f"{s.arm.label}: {s.why}": s.election.selected for s in arms if s.why is not None}
    out.extend(f"  {f'{GREEN}{BOLD}✓' if won else '·'} {line}{RESET if won else ''}" for line, won in said.items())
    # Every number above still renders under a SILENT caveat: this line is the terminal's only notice.
    if level is not None and (caveat := level.caveat) is not None:
        out.append(f"  {YELLOW}⚠ θ caveat: {THETA_CAVEAT_INFO[caveat].label}{RESET} {DIM}[{caveat.value}]{RESET}")
    out.extend(f"  {line}" for line in basis)

    out.extend(f"  {line}" for line in composite_lines(fold, composite_text, selected))
    return "\n".join(out)


def _fact_text(fact: StepFact) -> str:
    match fact:
        case CountFact():
            return str(fact.value)
        case FitnessFact():
            return fact.value.point
        case TextFact():
            return fact.value.replace("\n", " ") or "(none given)"
        case SettingsFact():
            return ", ".join(f"{k}={v:g}" if isinstance(v, float) else f"{k}={v}" for k, v in fact.value.items())
        case _:
            assert_never(fact)


def _fact_lines(facts: Mapping[str, StepFact | None], *, cut: bool) -> list[str]:
    """Each said fact on its own line, *cut* where an enter box holds it; an unmeasured one is not said."""
    said = {name: _fact_text(fact) for name, fact in facts.items() if fact is not None}
    width = max(map(len, said), default=0)
    return [f"{k:<{width}}  {truncate(text, 60, '...') if cut else text}" for k, text in said.items()]


def _render_step_enter(phase: str, v: StepOpened) -> str:
    title = phase.replace("_", " ").upper()
    return "\n" + _node_block(title, *_fact_lines(v.facts, cut=True), f"{v.activity}...", label_right=v.node)


def _render_step_exit(phase: str, v: StepClosed) -> str:
    if not v.facts:
        return ""
    out = [f"  {GREEN}✓{RESET} {phase.replace('_', ' ')}", *(f"    {line}" for line in _fact_lines(v.facts, cut=False))]
    if v.audit is not None:
        out.append(
            f"  {CYAN}{v.audit} call{RESET} {DIM}→ GET …/rounds/N/audit"
            f"::nodes.{v.audit} (prompt · response · usage){RESET}"
        )
    return "\n".join(out)


def to_text(phase: str, act: InitOpened | InitClosed | MeasureOpened | PassOpened | StepOpened | StepClosed) -> str:
    """A propose act reads the round's arms besides (`render_round_start`, `render_population`)."""
    match act:
        case InitOpened():
            return _render_init_enter(act)
        case InitClosed():
            return _render_init_exit(act)
        case MeasureOpened():
            return _render_measure_enter(phase, act)
        case StepOpened():
            return _render_step_enter(phase, act)
        case StepClosed():
            return _render_step_exit(phase, act)
        case PassOpened():
            return _render_pass_enter(act)
        case _:
            assert_never(act)


def render_run_spend(v: StopSpend, spent: Spend[LineKey]) -> str:
    said = MeteredSpend.of(spent, v.meter).billed_beside_incurred
    return f"  {DIM}spend: {' · '.join((said, *v.meter_lines()))}{RESET}"


def render_spend_breakdown(spend: Spend[LineKey]) -> list[str]:
    """The cycle chain's spend per kind, per scoring pass, and per node with its prefix cache: the
    one text a host pin's verdict reads (realized cache share and $/M beside running uncached)."""

    def said(name: str, row: SpendRow) -> str:
        return f"    {name}: {row.said}"

    lines = ["  spend by kind:", *(said(kind, SpendRow.of(own)) for kind, own in spend.by_kind.items())]
    if by_role := {role: SpendRow.of(own) for role, own in spend.own.by(lambda key: key.role).items()}:
        by_pass = sorted(by_role.items(), key=lambda kv: -kv[1].incurred_usd)
        lines.append("  spend by scoring pass:")
        lines += [said("outside every pass" if role is None else role, row) for role, row in by_pass]
    for header, sends in (("node", spend.own), ("nested run's node", spend.where(lambda key: key.nested))):
        by_node = sorted(sends.by(lambda key: key.node).items(), key=lambda kv: -kv[1].sent.usd)
        rows = [(node, row) for node, own in by_node if (row := SpendRow.of(own)).tokens.input]
        if rows:
            lines.append(f"  spend by {header}:")
            lines += [
                f"{said(node, row)} · {row.tokens.input} input tokens · prefix cache {row.prefix.badge}"
                for node, row in rows
            ]
    return lines


def _render_pass_enter(v: PassOpened) -> str:
    if v.verification == "verify":
        return f"  {DIM}verify {v.arm.label}: {v.rows} unseen cells, {v.strategy}{RESET}"
    if v.verification == "noise_floor":
        return f"  {DIM}noise floor {v.arm.label}: {v.rows} fresh cells on its own rows{RESET}"
    subject = "the origin" if v.subject == "origin" else f"the R{v.arm.round} selection"
    return f"  {DIM}bench pass: {subject} on {v.rows} held-out rows{RESET}"


def render_pass_graded(v: PassGradedRecord) -> str:
    reading = v.reading
    if isinstance(reading, VerifyReading):
        return said_line(reading.said)
    if isinstance(reading, NoiseBand):
        recorded = reading.recorded.composite
        raw = ", ".join(level_text(level, reading.band.unit) for level in reading.raw)
        return (
            f"  {DIM}noise floor {v.verification.arm.label}: k={len(reading.raw)} "
            f"{reading.recorded.graded_parts.composite} {reading.band.text} on {len(v.verification.sample_keys)} rows (raw: {raw}); recorded on "
            f"the same rows {'—' if recorded is None else recorded.point}{RESET}"
        )
    if v.refusal is not None:
        return f"  {YELLOW}{v.verification.kind} {v.verification.arm.label}: not sent — {v.refusal}{RESET}"
    if reading is None:
        cut = v.verification.stop
        stop = "" if cut is None else f": {cut.said}"
        return f"  {YELLOW}{v.verification.kind}: no reading — {READING_STATE_INFO[v.state].label}{stop}{RESET}"
    said = level_said(reading.graded_parts.part(BENCH_HEADLINE), reading.level)
    return f"  {DIM}bench {reading.graded_text}: {said} on the held-out rows{RESET}"
