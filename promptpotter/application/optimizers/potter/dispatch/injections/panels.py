from __future__ import annotations

import math
import re
import zlib
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise, zip_longest
from typing import NamedTuple

from promptpotter.application.intelligence.rasch import (
    expected_information,
    expected_score_gain,
)
from promptpotter.application.optimizers.fence import TrustedText, UntrustedText
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    ANSWER_LABEL_STEM,
    ANSWER_TALLY_ROWS,
    DEGENERATE_TRACE_CAP,
    GROUND_TRUTH_CAP,
    JUDGE_REASON_CAP,
    LOOP_NOVELTY,
    LOST_CELL_MIN,
    MEMORY_FIELD_CAP,
    MEMORY_ROUND_CAP,
    MEMORY_VALUE_CAP,
    MISS_GT_CAP,
    MISS_NOTE_CAP,
    MISS_PREDICTED_CAP,
    MISS_QUERY_CAP,
    MISS_ROWS_CAP,
    MISS_STEP_CAP,
    MISS_TIED_CAP,
    NEAR_MISS_RENDER_CAP,
    NODE_FAILURE_RENDER_CAP,
    SAMPLE_QUERY_CAP,
    SAMPLE_RENDER_CAP,
    TRANSCRIPT_PREDICTED_CAP,
    TRANSCRIPT_QUERY_CAP,
    WIDE_REBUT,
    InjectionKind,
    Item,
    signal,
)
from promptpotter.application.optimizers.potter.dispatch.facade import PotterView
from promptpotter.application.optimizers.potter.records import ExplorationBudget
from promptpotter.application.scoring.paired import FlippedCells, flipped_keys
from promptpotter.application.scoring.row_diagnostics import judge_readings
from promptpotter.domain.arms import Concluded, Cut, Measured, arm_end
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.candidate_diff import (
    IDEA_MATCH_MARK,
    candidate_idea,
    changed_words,
    loci_text,
    same_idea,
)
from promptpotter.domain.connector import unit_count, unit_plural
from promptpotter.domain.fitness_fold import level_band
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, candidate_delta
from promptpotter.domain.origin_panel import ROUND_ADVANCE_INFO, overlap_line, triggered_rates
from promptpotter.domain.paired_reading import (
    ArmKey,
    LiftSide,
    PairedReading,
    ReadingState,
    level_text,
)
from promptpotter.domain.results_health import evidence_starved_node, ran_to_output_ceiling
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import THETA_CAVEAT_INFO, AbilityReading, ThetaCaveat, detectable
from promptpotter.domain.scoring import (
    CellSheet,
    GradedCell,
    all_verifier_graded,
    constant_answer,
    enumerable_truth_labels,
    graded_answer,
    is_hit,
)
from promptpotter.domain.scoring_spec import CRITERION_BASE
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.spend import TokenAccount
from promptpotter.shared.answer_text import tail, truncate
from promptpotter.shared.composite import render_composite_fitness_block


@signal(
    "escalation_panel",
    kind=InjectionKind.DERIVED,
    char_cap=None,
    citable=True,
)
def _r_escalation_panel(b: PotterView) -> list[Item]:
    budget = b.exploration_budget
    guidance = {
        ExplorationBudget.TIGHT: "build on the parent, its method open to rewrite — "
        "an empty citation is rejected",
        ExplorationBudget.NORMAL: "stalling — an empty citation is permitted",
        ExplorationBudget.WIDE: "explore freely, an empty citation permitted — a PEAKED axis "
        f"may be mutated with an {WIDE_REBUT} rebut",
    }[ExplorationBudget(budget)]
    return [
        Item(
            TrustedText(
                f"ESCALATION: exploration_budget={budget} "
                f"(L1 stall: {b.l1_stall_depth} rounds) — {guidance}"
            )
        )
    ]


@signal(
    "evidence_health",
    kind=InjectionKind.DERIVED,
    char_cap=None,
    citable=True,
)
def _r_evidence_health(b: PotterView) -> list[Item]:
    rates = b.node_failure_rates
    if not rates:
        return []
    ranked = sorted(rates.items(), key=lambda kv: kv[1], reverse=True)
    unit = unit_plural(b.measured_unit)
    lines = [
        f"  {node}: failed on {rate:.0%} of {unit}"
        for node, rate in ranked[:NODE_FAILURE_RENDER_CAP]
    ]
    body = "PIPELINE NODE FAILURES (round-level):\n" + "\n".join(lines)
    if starved := evidence_starved_node(rates):
        worst_rate = rates[starved]
        body += (
            f"\nEVIDENCE STARVED — '{starved}' failed on {worst_rate:.0%} of {unit} this "
            "round. That is an upstream/backend fault (e.g. quota / rate-limit exhausted), NOT a "
            "prompt problem L1 can fix. Do not propose a param change to chase it: name the dead "
            "node in priority_fix and flag that this round's measurement is unreliable."
        )
    return [Item(TrustedText(body))]


@signal(
    "diagnostics",
    kind=InjectionKind.DERIVED,
    char_cap=None,
    citable=True,
)
def _r_diagnostics(b: PotterView) -> list[Item]:
    sections: list[Item] = []
    # The round number is `budget_state`'s, the L1 stall EVOLUTION's: each said once.
    if fires := [
        f"{tag} fired {layer.fires}x (stall {layer.stall_count})"
        for tag, layer in (("L2", b.ladder.l2), ("L3", b.ladder.l3))
        if layer.fires > 0
    ]:
        sections.append(Item(TrustedText("STATUS: " + " · ".join(fires))))

    d = b.diagnostics
    if d is None:
        return [*sections, *_evolution(b)]
    parts: list[str] = []

    miss_samples = (
        []
        if _no_labels(b)
        else [
            s
            for s in d.samples
            if not is_hit(s.fitness)
            and (s.rank is not None or s.gt_in_source is not None or s.gt_in_ranked is not None)
        ][:SAMPLE_RENDER_CAP]
    )
    if miss_samples:
        s_lines = [f"SAMPLE DIAGNOSTICS ({len(miss_samples)}/{len(d.samples)} misses shown):"]
        for s in miss_samples:
            rank_str = f"r={s.rank}" if s.rank is not None else "no rank"
            extras = []
            if s.gt_in_source is not None:
                extras.append(f"gt_in_source={s.gt_in_source}")
            if s.gt_in_ranked is not None:
                extras.append(f"gt_in_ranked={s.gt_in_ranked}")
            extra_str = f" | {', '.join(extras)}" if extras else ""
            s_lines.append(
                f"  MISS [{s.terminal_node}] {truncate(s.query, SAMPLE_QUERY_CAP)} → {s.predicted}"
                f" (GT: {truncate(s.ground_truth, GROUND_TRUTH_CAP)}, {rank_str}{extra_str})"
            )
        parts.append("\n".join(s_lines))

    if d.near_misses:
        nm_lines = [f"NEAR MISSES ({len(d.near_misses)} — GT in candidates but not r=1):"]
        for nm in d.near_misses[:NEAR_MISS_RENDER_CAP]:
            nm_lines.append(
                f"  [r={nm.rank}] {nm.query} → predicted: {nm.predicted} (GT: {nm.ground_truth})"
            )
        parts.append("\n".join(nm_lines))

    if parts:
        sections.extend(Item(UntrustedText(p)) for p in parts)

    if d.n_valid:
        rb = d.rank_buckets
        # A rank below 1, never "has a ranker?": `llm_only` maps its one output onto a width-1 list.
        discriminated = any(rb.get(k, 0) for k in ("2-5", "6-10", "11-20"))
        if discriminated:
            rank_line = (
                f"RANK DISTRIBUTION ({d.n_valid} queries): "
                f"r=1: {rb.get('1', 0)} | r=2-5: {rb.get('2-5', 0)} | "
                f"r=6-10: {rb.get('6-10', 0)} | r=11-20: {rb.get('11-20', 0)} | "
                f"not_found: {rb.get('not_found', 0)}"
            )
            if d.top_k_accuracy:
                rank_line += "\n  " + " | ".join(
                    f"top-{k}: {v:.0%}" for k, v in sorted(d.top_k_accuracy.items())
                )
            sections.append(Item(TrustedText(rank_line)))

    # Never a `terminal_node` tally: it counts the node each sample REACHED, a healthy round included.
    if d.error_rate is None or d.warning_rate is None:
        sections.append(Item(TrustedText("PIPELINE HEALTH: no cell ran")))
    elif d.error_rate > 0 or d.warning_rate > 0:
        sections.append(
            Item(
                TrustedText(
                    "PIPELINE HEALTH:\n"
                    f"  error_rate: {d.error_rate:.0%} | warning_rate: {d.warning_rate:.0%}"
                )
            )
        )

    if (yielded := b.l1_yield) is not None and yielded != 1.0:
        sections.append(Item(TrustedText(f"POPULATION: yield={yielded:.2f}")))

    return [*sections, *_evolution(b)]


_SIDE_VERDICT: dict[LiftSide, str] = {
    "above": "separated above",
    "below": "separated BELOW",
    "spans": "NOT separated",
}


def _evolution(b: PotterView) -> list[Item]:
    """On the origin panel's fixed rows, never a round's own fitness: its cells move every round."""
    rounds = [rr for rr in b.measured_rounds if rr.round > 0]
    if not rounds:
        return []
    labels = " · ".join(
        f"r{rr.round} {ROUND_ADVANCE_INFO[rr.origin_panel.reading.advance].label}"
        for rr in rounds[-5:]
    )
    lines = [
        f"EVOLUTION — L1 stall: {b.l1_stall_depth} rounds since the best-so-far line "
        f"last advanced on the origin panel.\n  {labels}"
    ]
    line, overlap = next(
        (
            (line, rr.origin_panel.reading)
            for rr in reversed(b.measured_rounds)
            if (line := overlap_line(rr.origin_panel.reading))
        ),
        ([], None),
    )
    if overlap is None:
        return [Item(TrustedText("\n".join(lines)))]
    n = len(overlap.positions)
    lines.append(
        f"  origin panel, {n} fixed rows: "
        + " → ".join(f"{m.arm.label} {level_text(m.rate, m.unit)}" for m in line)
    )
    if (lead := overlap.lead).state is ReadingState.READ:
        headline = lead.headline
        lines.append(
            f"  standing pick vs C0: lift {headline.estimate.band}, {_SIDE_VERDICT[headline.side]}"
        )
    if (previous_line := _vs_previous_pick(overlap.vs_previous_pick)) is not None:
        lines.append(previous_line)
    if triggered := triggered_rates(overlap):
        lines.append(
            "  read, never adopted: "
            + ", ".join(f"{m.arm.label} {level_text(m.rate, m.unit)}" for m in triggered)
        )
    return [Item(TrustedText("\n".join(lines)))]


def _vs_previous_pick(reading: PairedReading | None) -> str | None:
    if reading is None or reading.state is not ReadingState.READ:
        return None
    if (lift := reading.on_whole_set) is None:
        return None
    pick, previous = reading.b.address.arm, reading.a.address.arm
    if pick is None or previous is None:
        return None
    flips = lift.flips
    moved = (
        f"lift {lift.estimate.band}"
        if not lift.measurand.binary
        else f"of {flips.gained + flips.lost + flips.unchanged} rows, wins {flips.gained} the "
        f"previous pick missed and misses {flips.lost} it won"
    )
    return (
        f"  {pick.label} vs the pick it displaced, {previous.label}: {moved}, "
        f"{_SIDE_VERDICT[lift.side]}"
    )


def _critique_is_all_prompt_field(b: PotterView) -> bool:
    critique = b.critique
    sa = (critique.get("suggested_axes") if critique else None) or []
    if not sa:
        return False
    prompt_axes = {Locus(n.name, f).name for n in b.prompt_nodes for f in n.prompt_fields}
    return all(a in prompt_axes for a in sa)


@signal(
    "axis_memory",
    kind=InjectionKind.DERIVED,
    char_cap=None,
    citable=True,
)
def _r_axis_memory(b: PotterView) -> list[Item]:
    if b.axes is None:
        return []
    semantic = _critique_is_all_prompt_field(b)
    digest = b.axes.digest(only="prompt" if semantic else None)
    if not digest:
        return []
    header = "AXIS MEMORY (loci ranked over this run's measured arms; failures from the archive):"
    if semantic:
        header = (
            "AXIS MEMORY (loci ranked over this run's measured arms — "
            "CRITIQUE IS SEMANTIC: config-axis rankings hidden, target a prompt-field axis):"
        )
    lines = [header]
    for key, val in digest.items():
        if semantic and key == "top_values":
            continue
        label = key.replace("_", " ")
        lines.append(f"  {label}: {val}")
    return [Item(TrustedText("\n".join(lines) if len(lines) > 1 else ""))]


def _query_stem(cell: GradedCell, n: int = 70) -> str:
    q = cell.facts.query.replace("\n", " ").strip()
    return truncate(q, n)


def _head_at_line(text: str, cap: int) -> str:
    """Collapses blank lines: the façade truncates on them, so quoted content must never mint one."""
    text = re.sub(r"\n\s*\n+", "\n", text.strip())
    if len(text) <= cap:
        return text
    head = text[:cap]
    nl = head.rfind("\n")
    if nl > 0:
        head = head[:nl]
    return head + "\n[…truncated]"


def _query_excerpt(cell: GradedCell) -> str:
    """The head, where a context-carrying query states its question, and below the cut the ONE line naming the gold answer."""
    text = re.sub(r"\n\s*\n+", "\n", cell.facts.query.strip())
    head = _head_at_line(text, TRANSCRIPT_QUERY_CAP)
    truth = cell.facts.ground_truth.strip()
    if head == text or not truth:
        return head
    names = re.compile(rf"(?<!\w){re.escape(truth)}(?!\w)", re.IGNORECASE)
    gold = [line for line in text.split("\n") if line not in head and names.search(line)]
    if len(gold) != 1:
        return head
    line = _head_at_line(gold[0], TRANSCRIPT_QUERY_CAP // 2)
    head = _head_at_line(text, TRANSCRIPT_QUERY_CAP - len(line))
    return f"{head}\nBELOW THE CUT, THE ONE LINE NAMING THE GOLD ANSWER:\n{line}"


def _edges_at_line(text: str, cap: int, head_frac: float = 0.55) -> str:
    """Head+tail: a trace's quotable wrong step is usually its conclusion, which a head-keep drops."""
    text = re.sub(r"\n\s*\n+", "\n", text.strip())
    if len(text) <= cap:
        return text
    head = text[: int(cap * head_frac)]
    nl = head.rfind("\n")
    if nl > 0:
        head = head[:nl]
    tail = text[len(text) - (cap - len(head)) :]
    nl = tail.find("\n")
    if 0 <= nl < len(tail) - 1:
        tail = tail[nl + 1 :]
    return f"{head}\n[…middle elided]\n{tail}"


class _TranscriptPlan(NamedTuple):
    shown: list[GradedCell]
    losses: dict[str, _Loss]
    misses: int
    lost: int


def _transcript_plan(b: PotterView) -> _TranscriptPlan | None:
    lost = _repeatedly_lost(_edits(b))
    lost_keys = {key for key, _ in lost}
    rows = [r for r in _misses(b) if r.key not in lost_keys]
    if not rows and not lost:
        return None
    knob = b.transcript_knobs.transcripts
    shown = None if knob == UNBOUNDED else knob
    # Ties rotate by round: the pool's order froze at round 0, so a fixed one serves one head forever.
    latest = b.latest_sample_keys
    fresh = [r for r in rows if r.key in latest]
    stale = [r for r in rows if r.key not in latest]
    if fresh:
        off = (b.round_num * (shown or len(fresh))) % len(fresh)
        fresh = fresh[off:] + fresh[:off]
    # Lowest-scoring first, an unscored one last; a stable sort keeps the rotation among ties.
    worst = sorted(fresh + stale, key=lambda r: (r.grade.fitness is None, r.grade.fitness))
    losing = [loss.run for _, loss in lost if loss.run is not None]
    pool = [r for pair in zip_longest(worst, losing) for r in pair if r is not None]
    return _TranscriptPlan(pool[:shown], dict(lost), len(rows), len(lost))


def _looping(trace: str) -> bool:
    if len(trace) <= DEGENERATE_TRACE_CAP:
        return False
    half = len(trace) // 2
    added = len(zlib.compress(trace.encode())) - len(zlib.compress(trace[:half].encode()))
    return added / (len(trace) - half) < LOOP_NOVELTY


def _trace_excerpt(trace: str, cap: int | Unbounded) -> str:
    if _looping(trace):
        return "[looping — head and tail only]\n" + _edges_at_line(trace, DEGENERATE_TRACE_CAP)
    return trace if cap == UNBOUNDED else _edges_at_line(trace, cap)


@signal(
    "sample_transcripts",
    kind=InjectionKind.MEASUREMENT,
    char_cap=None,
    citable=True,
)
def _r_sample_transcripts(b: PotterView) -> list[Item]:
    if (plan := _transcript_plan(b)) is None:
        return []
    unit = unit_plural(b.measured_unit)
    pools = [
        text
        for n, text in (
            (plan.lost, f"{plan.lost} {unit} the parent's run hit that edits keep missing"),
            (plan.misses, f"{plan.misses} {unit} the parent still misses"),
        )
        if n
    ]
    header = (
        f"SAMPLE TRANSCRIPTS ({', and '.join(pools)} — each trace is the LAST run to miss that "
        "row, so read it as a live failure mode rather than this round's score. Quote the broken "
        "reasoning step, not just the label):"
    )
    sections = [Item(TrustedText(header))]
    for r in plan.shown:
        parts = [f"[{sample_tag(b.position_of[r.key])}] QUERY:\n{_query_excerpt(r)}"]
        if (loss := plan.losses.get(r.key)) is not None:
            parts.append(
                f"THE PARENT'S RUN HIT THIS — {loss.lost} of {loss.tried} edits missed it; "
                f"this is {loss.by}'s run."
            )
        if (said := b.transcript(r)) is not None:
            excerpt = _trace_excerpt(said.text, b.transcript_knobs.transcript_chars)
            parts.append(f"{said.heading}:\n{excerpt}")
        if r.facts.verifier_graded:
            parts.append(f"VERIFIER SCORE: {r.grade.fitness}")
        else:
            scored, reply = _answer_read(r, TRANSCRIPT_PREDICTED_CAP)
            lines = [] if scored is None else [f"SCORED: {scored}"]
            lines.append(f"GROUND TRUTH: {truncate(r.facts.ground_truth, GROUND_TRUTH_CAP)}")
            if reply is not None:
                lines.append(f"REPLY ENDS: {reply}")
            parts.append("\n".join(lines))
        if ran_to_output_ceiling(r.facts):
            parts.append(
                "RAN TO THE OUTPUT CEILING — the reply hit its token limit before it finished."
            )
        if verdict := _judge_verdict(r):
            parts.append(verdict)
        sections.append(Item(UntrustedText("\n".join(parts)), row=b.position_of[r.key], whole=True))
    return sections


def _answer_read(cell: GradedCell, cap: int) -> tuple[str | None, str | None]:
    span, reply = cell.grade.span, tail(cell.facts.predicted, cap)
    if span is None:
        return None, reply
    fell_back = cell.grade.answer_form == "fell_back"
    scored = (truncate(span, cap) or "(no answer span)") + (
        " (OUT OF FORM: a fallback read)" if fell_back else ""
    )
    return scored, None if reply == " ".join(span.split()) else reply


def _judge_verdict(cell: GradedCell) -> str:
    readings = judge_readings(cell.facts)
    if not readings:
        return ""
    name, label, why = readings[0]
    return f"JUDGE ({name}): {label} — {truncate(why, JUDGE_REASON_CAP)}"


def clustered_sample_ids(b: PotterView) -> list[int]:
    """The rows a critique cluster may span, and the only ones a panel marks ``[#id]``: the misses shown and the cells edits keep losing."""
    return [
        b.position_of[key]
        for key in (
            *(r.key for _, r in _shown_misses(b)),
            *(key for key, _ in _repeatedly_lost(_edits(b))),
        )
    ]


def _misses(b: PotterView) -> list[GradedCell]:
    """An errored sample is not a miss: the measurement never happened, so no mutation wins it back."""
    return [r for r in b.parent_rows if not r.hit and not r.facts.errored]


def _no_labels(b: PotterView) -> bool:
    return all_verifier_graded(r.facts.ground_truth for r in b.parent_rows)


def _errored(b: PotterView) -> list[GradedCell]:
    return [r for r in b.parent_rows if r.facts.errored]


def _predicted_counts(cells: Sequence[GradedCell]) -> Counter[str]:
    said = (graded_answer(c.facts, c.grade) for c in cells)
    return Counter(answer for answer in said if answer is not None)


def _tally(counts: Counter[str], total: int, *, rows: int | None = None) -> str:
    ordered = counts.most_common(rows) if rows is not None else counts.most_common()
    parts = [
        f"{truncate(lbl, ANSWER_LABEL_STEM)} {n} ({100 * n / total:.0f}%)" for lbl, n in ordered
    ]
    if len(counts) > len(ordered):
        parts.append(f"(+{len(counts) - len(ordered)} other answers)")
    return " | ".join(parts)


@signal(
    "answer_distribution",
    kind=InjectionKind.MEASUREMENT,
    char_cap=None,
    citable=True,
)
def _r_answer_distribution(b: PotterView) -> list[Item]:
    labelled = b.parent_rows.where(lambda c: bool(c.facts.ground_truth))
    rows = list(labelled)
    # `None`: no repeated label to be constant about (free text, or identity-keyed answers).
    truth = enumerable_truth_labels(rows)
    if truth is None:
        return []
    said = _predicted_counts(rows)
    n = len(rows)

    top_label, constant = constant_answer(truth)
    # Mean fitness, never a `fitness >= 1.0` count, which reads 0.00 on every graded scorer.
    scored = level_band(labelled, "fitness")
    if scored is None:
        return [Item(TrustedText(""))]

    tally = (
        f"  you answer : "
        f"{_tally(said, n, rows=ANSWER_TALLY_ROWS) if said else '(nothing parsed)'}"
        + chr(10)
        + f"  the truth  : {_tally(truth, n)}"
    )
    return [
        Item(
            TrustedText(
                f"ANSWER DISTRIBUTION (over the parent's {unit_count(n, b.measured_unit)}):"
            )
        ),
        Item(UntrustedText(tally)),
        Item(
            TrustedText(
                f'  Answering "{top_label}" to EVERY {b.measured_unit} would score {constant:.2f}. '
                f"You score {scored.value:.2f}."
            )
        ),
    ]


def _miss_difficulty(b: PotterView, cell: GradedCell) -> float | None:
    ruler = b.ruler
    if ruler is None:
        return None
    return ruler.delta.get(cell.key)


def _verifier_outcome(cell: GradedCell) -> str:
    pd = cell.facts.pipeline
    parts = [f"score {cell.grade.fitness}"]
    if note := pd.outcome_note:
        parts.append(truncate(note, MISS_NOTE_CAP))
    spent = [f"{len(turns)} turns"] if (turns := pd.turns) else []
    if (account := TokenAccount.from_step_tokens(pd.step_tokens)) is not None:
        spent.append(f"{account.total / 1000:.0f}k tokens")
    if spent:
        parts.append(", ".join(spent))
    return "".join(f" | {p}" for p in parts)


def _ordered_misses(b: PotterView) -> list[tuple[float | None, GradedCell]]:
    """Easiest first on the cycle's ruler; a miss the ruler does not carry trails, unordered."""
    scored = [(_miss_difficulty(b, r), r) for r in _misses(b)]
    graded = sorted(((d, r) for d, r in scored if d is not None), key=lambda dr: dr[0])
    return [*graded, *((None, r) for d, r in scored if d is None)]


def _cluster_rows(b: PotterView) -> frozenset[int]:
    critique = b.critique or {}
    return frozenset(i for c in critique.get("failure_highlights") or [] for i in c["sample_ids"])


def word_tokens(text: str) -> tuple[str, ...]:
    return tuple(re.findall(r"\w+", text.lower()))


def holds_run(outer: tuple[str, ...], inner: tuple[str, ...]) -> bool:
    """*inner* is a contiguous run of *outer*'s words: whole tokens, in order."""
    n = len(inner)
    return any(outer[i : i + n] == inner for i in range(len(outer) - n + 1))


def _extent_can_miss(b: PotterView) -> bool:
    """A label answer has no extent to overlap."""
    return not _no_labels(b) and not enumerable_truth_labels(b.parent_rows.cells)


def _span_near_miss(cell: GradedCell) -> bool:
    """The answer and the truth share a contiguous word span: the reasoning landed, the extent did not."""
    said, true = word_tokens(cell.grade.span or ""), word_tokens(cell.facts.ground_truth)
    if not said or not true:
        return False
    return holds_run(said, true) if len(said) >= len(true) else holds_run(true, said)


def _tied_deltas(ordered: Sequence[tuple[float | None, GradedCell]]) -> frozenset[float]:
    """A continuous fit produces no ties, so a δ shared by several cells is the ruler's prior."""
    return frozenset(d for d, n in Counter(d for d, _ in ordered if d is not None).items() if n > 1)


def _shown_misses(b: PotterView) -> list[tuple[float | None, GradedCell]]:
    """Tied and uncarried rows are capped: with no order among them, more repeat the claim."""
    ordered = _ordered_misses(b)
    if clustered := _cluster_rows(b):
        return [(d, r) for d, r in ordered if b.position_of[r.key] in clustered]
    extent = _extent_can_miss(b)
    near = [(d, r) for d, r in ordered if extent and _span_near_miss(r)]
    near_keys = {r.key for _, r in near}
    tied = _tied_deltas(ordered)
    rest = [(d, r) for d, r in ordered if r.key not in near_keys]
    read = [(d, r) for d, r in rest if d is not None and d not in tied]
    pinned = [(d, r) for d, r in rest if d is not None and d in tied][:MISS_TIED_CAP]
    uncarried = [(d, r) for d, r in rest if d is None]
    if b.ruler is not None:
        uncarried = uncarried[:MISS_TIED_CAP]
    return [*near, *read, *pinned, *uncarried][:MISS_ROWS_CAP]


def _miss_outcome(r: GradedCell) -> str:
    scored, reply = _answer_read(r, MISS_PREDICTED_CAP)
    return (
        ("" if scored is None else f" | scored: {scored}")
        + f" | true: {truncate(r.facts.ground_truth, MISS_GT_CAP)}"
        + ("" if reply is None else f" | reply ends: {reply}")
    )


def _miss_row(
    b: PotterView,
    r: GradedCell,
    delta: float | None,
    tied: frozenset[float],
    *,
    verifier: bool,
) -> Item:
    at = b.position_of[r.key]
    row = (
        f"  [{sample_tag(at)}] "
        + ("δ=?" if delta is None else ("δ=tied" if delta in tied else f"δ={delta:+.2f}"))
        + f" | {_query_stem(r, MISS_QUERY_CAP)}"
        + (_verifier_outcome(r) if verifier else _miss_outcome(r))
        + (" | RAN TO THE OUTPUT CEILING" if ran_to_output_ceiling(r.facts) else "")
    )
    if (said := b.transcript(r)) is None:
        return Item(UntrustedText(row), row=at)
    # A row whose transcript is PLACED is not stepped twice; one the budget dropped keeps its step.
    stepped = f"{row} | last step: {tail(said.text, MISS_STEP_CAP)}"
    return Item(UntrustedText(stepped), row=at, short=UntrustedText(row))


@signal(
    "failing_samples",
    kind=InjectionKind.MEASUREMENT,
    char_cap=None,
    citable=True,
)
def _r_failing_samples(b: PotterView) -> list[Item]:
    verifier = _no_labels(b)
    rows = _misses(b)
    errored = _errored(b)
    if not rows:
        if not errored:
            return []
        return [
            Item(
                TrustedText(
                    f"NOT MEASURED — {len(errored)}/{len(b.parent_rows)} "
                    f"{unit_plural(b.measured_unit)} errored before "
                    "producing an answer. The measurement never happened: there is no miss here to win "
                    "back and no prompt edit that reaches it. Do not propose a mutation to chase this "
                    "round — treat its score as ABSENT, not as a failure."
                )
            )
        ]
    ordered = _ordered_misses(b)
    tied = _tied_deltas(ordered)
    shown = _shown_misses(b)
    clustered = bool(_cluster_rows(b))
    extent = not clustered and _extent_can_miss(b)
    near = sum(1 for _, r in shown if extent and _span_near_miss(r))
    # One row per miss, never a tally by label: a cluster is a MECHANISM, and only the stem and
    # the last step can show one.
    rows_out = [_miss_row(b, r, delta, tied, verifier=verifier) for delta, r in shown]
    held = (
        ""
        if len(shown) == len(rows)
        else f", the {len(shown)} the critique clustered shown"
        if clustered
        else f", {len(shown)} shown"
    )
    order = [f"first the {near} whose answer overlaps the truth's span"] if near else []
    if any(d is not None for d, _ in ordered):
        order.append("easiest first on the cycle's fixed δ")
        if tied:
            order.append("δ=tied rows share the ruler's prior, no order")
    else:
        order.append("the difficulty ruler is still cold, so unordered")
    header = (
        f"FAILING SAMPLES ({len(rows)} the parent still misses{held} — its own latest outcome "
        f"per {b.measured_unit}; {'; '.join(order)}):"
    )
    out = [Item(TrustedText(header))]
    if formless := sum(1 for r in rows if r.grade.answer_form in ("fell_back", "none")):
        out.append(
            Item(
                TrustedText(
                    f"{formless} of the {len(rows)} are replies OUT OF FORM: scoring found no answer "
                    "where the reply form puts it, so it read a fallback or nothing. A format failure, "
                    "not a reasoning one."
                )
            )
        )
    if ceiling := sum(1 for r in rows if ran_to_output_ceiling(r.facts)):
        out.append(
            Item(
                TrustedText(
                    f"{ceiling} of the {len(rows)} RAN TO THE OUTPUT CEILING: each reply hit its token "
                    "limit before it finished, so what was scored is wherever it stopped."
                )
            )
        )
    out.extend(rows_out)
    if errored:
        out.append(
            Item(
                TrustedText(
                    f"({unit_count(len(errored), b.measured_unit)} further errored before answering "
                    "— not misses, and "
                    "not reachable by a prompt edit; the measurement never happened there.)"
                )
            )
        )
    return out


def _candidate_mutation(
    cand: Concluded, parent: OptSearchPoint, position_of: Mapping[str, int]
) -> list[tuple[str, str]]:
    delta = candidate_delta(cand.individual, parent)
    pairs = list(loci_text(delta.params).items())
    pairs += [
        (locus.name, changed_words(parent.prompt(locus.node).fields.get(locus.key, ""), value))
        for locus, value in sorted(delta.prompt.items())
    ]
    # In the DEMO POOL panel's ids, the only shot vocabulary L1 is shown.
    pairs += [
        (
            Locus(node, SHOTS_KEY).name,
            ", ".join(sample_tag(position_of[k]) for k in shots) or "none",
        )
        for node, shots in sorted(delta.shots.items())
    ]
    return pairs[:MEMORY_FIELD_CAP]


@dataclass(frozen=True)
class _Edit:
    """Diffed against the round BEFORE its own: its own round's ``prompts`` is the winner's."""

    round: Round
    key: ArmKey
    candidate: Concluded
    changed: list[tuple[str, str]]
    idea: frozenset[str]

    @property
    def reading(self) -> PairedReading | None:
        return self.round.vs_reference(self.key)

    @property
    def verdict(self) -> bool:
        """A lift off the noise on the parent's whole set: what an idea is judged on."""
        whole = None if self.reading is None else self.reading.on_whole_set
        return whole is not None and whole.separated

    def flipped(self) -> FlippedCells[str]:
        reference = self.round.reference_rows(self.key)
        return flipped_keys(
            {cell.key: cell for cell in reference}, {cell.key: cell for cell in self.cells()}
        )

    def cells(self) -> CellSheet:
        """A concluded arm need not have measured rows: a refused one has none."""
        return self.round.rows(self.key)


def _edits(b: PotterView) -> list[_Edit]:
    """Windowed on rounds that EDITED: C0 and a no-op variant carry a candidate that changed nothing."""
    by_round: list[list[_Edit]] = []
    for parent_round, rr in pairwise(b.measured_rounds):
        if (head := parent_round.head) is None:
            continue
        parent = head.individual
        edits = [
            _Edit(
                rr,
                key,
                cand,
                changed,
                candidate_idea(cand.individual, parent),
            )
            for key, cand in rr.proposed.items()
            if isinstance(cand, Cut | Measured)
            and (changed := _candidate_mutation(cand, parent, b.position_of))
        ]
        if edits:
            by_round.append(edits)
    return [edit for edits in by_round[-MEMORY_ROUND_CAP:] for edit in edits]


@dataclass
class _Loss:
    tried: int = 0
    lost: int = 0
    run: GradedCell | None = None
    by: str = ""


def _repeatedly_lost(edits: list[_Edit]) -> list[tuple[str, _Loss]]:
    cells: dict[str, _Loss] = {}
    for edit in edits:
        delta = edit.flipped()
        for key in (*delta.kept, *delta.lost):
            cells.setdefault(key, _Loss()).tried += 1
        for key in delta.lost:
            cell = cells[key]
            cell.lost += 1
            cell.run = next(r for r in edit.cells() if r.key == key)
            cell.by = edit.candidate.label
    return sorted(
        ((key, c) for key, c in cells.items() if c.lost >= LOST_CELL_MIN),
        key=lambda item: (-item[1].lost, item[0]),
    )


def _theta_fit_on_formula(b: PotterView) -> bool:
    return b.composite_formula != CRITERION_BASE


@signal(
    "mutation_memory",
    kind=InjectionKind.DERIVED,
    char_cap=None,
    citable=True,
)
def _r_mutation_memory(b: PotterView) -> list[Item]:
    # This cycle alone under either purpose; an arm's own search is what is compared.
    edits = _edits(b)
    # First match wins: ↺ names the EARLIEST round, true whatever rows the composition affords.
    lines: list[str] = []
    seen: list[tuple[int, frozenset[str]]] = []
    charged = _theta_fit_on_formula(b)
    for edit in edits:
        echoes = [r for r, prev in seen if same_idea(edit.idea, prev, threshold=IDEA_MATCH_MARK)]
        seen.append((edit.round.round, edit.idea))
        whole = None if edit.reading is None else edit.reading.on_whole_set
        if edit.verdict:
            row = _edit_row(edit, b.position_of, charged=charged)
        elif whole is not None:
            # Inside the noise says nothing of the idea, so no cell it gained or lost is shown.
            row = f"{edit.candidate.label} inside the noise · {_mutation_text(edit)}"
        elif arm_end(edit.candidate) == "eliminated":
            row = f"{edit.candidate.label} eliminated short of its set · {_mutation_text(edit)}"
        elif isinstance(edit.candidate, Measured):
            row = f"{edit.candidate.label} unread against its parent · {_mutation_text(edit)}"
        else:
            continue
        mark = f"  ↺ same idea as r{echoes[0]} (x{len(echoes) + 1})" if echoes else ""
        lines.append(f"  r{edit.round.round} {row}{mark}")
    lines.reverse()
    items = (
        [
            Item(
                TrustedText(
                    "ALREADY TRIED (this cycle, newest round first — every measured edit: one that "
                    "separated from its parent with its score and the parent's cells it gained and "
                    "lost, one inside the noise, eliminated or unread as that alone; one that "
                    "lost here does not improve by "
                    "being proposed again; ↺ marks an idea already tried in an earlier round, in "
                    "whatever field it was written into):"
                )
            ),
            *(Item(UntrustedText(ln)) for ln in lines),
        ]
        if lines
        else []
    )
    if lost := _repeatedly_lost(edits):
        cells = " · ".join(
            f"{sample_tag(b.position_of[key])} in {c.lost} of {c.tried}" for key, c in lost
        )
        items.append(
            Item(TrustedText(f"CELLS THE PARENT'S RUN HIT THAT EDITS KEEP MISSING: {cells} edits"))
        )
    return items


def _mutation_text(edit: _Edit) -> str:
    return "; ".join(
        f"{field}: {truncate(value, MEMORY_VALUE_CAP)}" for field, value in edit.changed
    )


def _edit_row(edit: _Edit, position_of: Mapping[str, int], *, charged: bool) -> str:
    cand = edit.candidate
    mutation = _mutation_text(edit)
    fold = edit.round.folds.get(edit.key)
    # A verdict's reading covers the parent's whole set, so its two levels share their cells.
    reading = edit.reading
    parent = reading.reference_level("fitness") if reading else None
    if fold is not None and fold.fitness is not None and parent is not None:
        unit = fold.fitness_unit
        scored = f"{level_text(fold.fitness, unit)} vs parent {level_text(parent, unit)}"
    else:
        scored = "scored in full"
    composite = reading.reference_level("objective") if reading and charged else None
    if fold is not None and fold.composite_fitness is not None and composite is not None:
        scored += f", composite {fold.composite_fitness:.3f} vs {composite:.3f}"
    delta = edit.flipped()
    cells = "".join(
        f" · {verb} {', '.join(sample_tag(position_of[key]) for key in keys)}"
        for verb, keys in (("gained", delta.gained), ("lost", delta.lost))
        if keys
    )
    return f"{cand.label} {scored} · {mutation}{cells}"


@signal("measurand", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_measurand(b: PotterView) -> list[Item]:
    fitness = b.composite_fitness
    if fitness is None:
        return []
    theta = ""
    if (a := b.parent_ability) is not None:
        theta = (
            f"; the parent's θ {a.theta:+.3f} ±{a.se:.3f} ({a.scale(named=False)} — each "
            f"{b.measured_unit}'s latest cell of the parent itself)"
        )
    if not _theta_fit_on_formula(b):
        # The cell formula IS the grade, so a fitness block would restate the θ line's input.
        return [
            Item(
                TrustedText(
                    f"ELECTION — a round is won {b.crowning_rule}{theta}. Round fitness {fitness:.3f}."
                )
            )
        ]
    body = render_composite_fitness_block(fitness, b.evaluators, b.composite_formula)
    on = (
        "a verdict being the cell's correctness alone: the formula below reaches θ, never the crown"
    )
    lines = [
        f"ELECTION — a round is won {b.crowning_rule}, {on}{theta}.",
        "REPORTED FITNESS — the headline number and the degradation scale:",
        *(f"  {ln}" for ln in body),
    ]
    return [Item(TrustedText("\n".join(lines)))]


def detectable_rows(b: PotterView) -> int | None:
    """How many more of the round's rows than the parent an edit must win to separate from it at
    the selector's admission and 80% power; ``None`` with no parent θ, no informative row or no
    admission."""
    a = b.parent_ability
    keys = b.latest_sample_keys
    admission = b.admission
    ruler = None if b.ruler is None else b.ruler.entries()
    info = 0.0 if a is None else expected_information(a.theta, keys, ruler)
    if a is None or info <= 0.0 or admission is None:
        return None
    # Each side answers the round's rows once: the contrast carries both arms' error.
    move = detectable(math.sqrt(2.0 / info), admission)
    return max(1, round(expected_score_gain(a.theta, move, keys, ruler)))


@signal("detectable_move", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_detectable_move(b: PotterView) -> list[Item]:
    if (rows := detectable_rows(b)) is None:
        return []
    n = len(b.latest_sample_keys)
    return [
        Item(
            TrustedText(
                f"DETECTABLE MOVE — an edit must win ≈{rows} more of this round's {n} "
                f"{unit_plural(b.measured_unit)} than the parent to separate from it "
                f"(P > {b.admission:.0%}, 80% power); "
                "smaller is noise, so prefer one large-effect edit to several small ones."
            )
        )
    ]


def _caveat_measure(a: AbilityReading, units: str) -> str:
    """The number behind a caveat, where it has one; its words are `THETA_CAVEAT_INFO`'s."""
    match a.caveat:
        case ThetaCaveat.FLAT_RULER | ThetaCaveat.COLLAPSED_BAND if (
            a.round_span is not None and a.ruler_span is not None
        ):
            return (
                f" This round's {units} span {a.round_span:.2f} logits"
                f" on a ruler spanning {a.ruler_span:.2f}."
            )
        case ThetaCaveat.UNMEASURED_DELTA:
            return f" {a.unlinked} of this round's {units} carry no difficulty."
        case ThetaCaveat.PRIOR_PINNED if a.pinned_share is not None:
            return f" {a.pinned_share:.0%} of this round's {units} got the default."
        case _:
            return ""


@signal("confounds", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_confounds(b: PotterView) -> list[Item]:
    rows: list[str] = []
    if (a := b.parent_ability) is not None and a.caveat is not None:
        info = THETA_CAVEAT_INFO[a.caveat]
        measure = _caveat_measure(a, unit_plural(b.measured_unit))
        rows.append(f"{info.label} — {info.detail}{measure}")
    if b.prev_sample_keys and not (b.latest_sample_keys & b.prev_sample_keys):
        rows.append(
            f"SUBSET MOVED WHOLE — this round shares no {b.measured_unit} with the one before it, "
            "so the two rounds' raw rates are two different exams."
        )
    if not rows:
        return []
    return [
        Item(
            TrustedText(
                "LIVE CAVEATS — states where the numbers above are not what they look like:\n"
                + "\n".join(f"  {r}" for r in rows)
            )
        )
    ]


@signal("budget_state", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_budget_state(b: PotterView) -> list[Item]:
    parts = [f"ROUND {b.round_num}" + (f" of {b.budget_rounds}" if b.budget_rounds else "")]
    if b.spend_budget_usd:
        used = "?" if b.spend_used_usd is None else usd_text(b.spend_used_usd)
        parts.append(f"spend {used} of {usd_text(b.spend_budget_usd)}")
    return [Item(TrustedText(" · ".join(parts)))]
