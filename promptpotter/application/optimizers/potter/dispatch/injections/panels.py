import math
import re
import sys
import zlib
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import zip_longest
from typing import NamedTuple

from promptpotter.application.intelligence.rasch import expected_information, expected_score_gain
from promptpotter.application.optimizer_contract import Transcript
from promptpotter.application.optimizers.fence import UntrustedText
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    ANSWER_LABEL_STEM,
    ANSWER_TALLY_ROWS,
    CLASS_ROWS_CAP,
    DEGENERATE_TRACE_CAP,
    GROUND_TRUTH_CAP,
    JUDGE_REASON_CAP,
    LOOP_NOVELTY,
    LOST_CELL_MIN,
    MEMORY_ROUND_CAP,
    MISS_GT_CAP,
    MISS_NOTE_CAP,
    MISS_PANEL_CHARS,
    MISS_PREDICTED_CAP,
    MISS_STEP_CAP,
    NEAR_MISS_RENDER_CAP,
    NODE_FAILURE_RENDER_CAP,
    SAMPLE_QUERY_CAP,
    SAMPLE_RENDER_CAP,
    TRANSCRIPT_PREDICTED_CAP,
    TRANSCRIPT_QUERY_CAP,
    WIDE_REBUT,
    InjectionKind,
    Item,
    rotated_by_round,
    signal,
    trusted,
)
from promptpotter.application.optimizers.potter.dispatch.facade import PotterView, view_fact
from promptpotter.application.optimizers.potter.knobs import ElectionKnobs, TranscriptKnobs, crown_said
from promptpotter.application.optimizers.potter.records import ExplorationBudget
from promptpotter.application.scoring.paired import FlippedCells, flipped_keys
from promptpotter.application.scoring.row_diagnostics import grader_readings
from promptpotter.domain.arms import Concluded, Cut, Measured
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.connector import unit_count, unit_plural
from promptpotter.domain.failures import fatal_validation_failures
from promptpotter.domain.fitness_fold import level_band
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.paired_reading import ArmKey, LiftSide, PairedReading, ReadingState, ReadPair
from promptpotter.domain.results_health import evidence_starved_node, ran_to_output_ceiling
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import ROUND_ADVANCE_INFO, RoundEnding
from promptpotter.domain.ruler import THETA_CAVEAT_INFO, AbilityReading, ThetaCaveat, UnreadAbility, detectable
from promptpotter.domain.scoring import CellSheet, GradedCell, all_verifier_graded, constant_answer, graded_answer
from promptpotter.domain.spend import TokenAccount
from promptpotter.shared.answer_text import tail, truncate
from promptpotter.shared.composite import render_composite_block


@signal("escalation_panel", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_escalation_panel(b: PotterView) -> list[Item]:
    budget = b.exploration_budget
    guidance = {
        ExplorationBudget.TIGHT: "build on the parent, its method open to rewrite — an empty citation is rejected",
        ExplorationBudget.NORMAL: "stalling — an empty citation is permitted",
        ExplorationBudget.WIDE: "explore freely, an empty citation permitted — a PEAKED axis "
        f"may be mutated with an {WIDE_REBUT} rebut",
    }[ExplorationBudget(budget)]
    return trusted(f"ESCALATION: exploration_budget={budget} (L1 stall: {b.l1_stall_depth} rounds) — {guidance}")


@signal("evidence_health", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_evidence_health(b: PotterView) -> list[Item]:
    rates = b.latest.health.node_failure_rates
    if not rates:
        return []
    ranked = sorted(rates.items(), key=lambda kv: kv[1], reverse=True)
    unit = unit_plural(b.target.measured_unit)
    lines = [f"  {node}: failed on {rate:.0%} of {unit}" for node, rate in ranked[:NODE_FAILURE_RENDER_CAP]]
    body = "PIPELINE NODE FAILURES (round-level):\n" + "\n".join(lines)
    if starved := evidence_starved_node(rates):
        worst_rate = rates[starved]
        body += (
            f"\nEVIDENCE STARVED — '{starved}' failed on {worst_rate:.0%} of {unit} this "
            "round. That is an upstream/backend fault (e.g. quota / rate-limit exhausted), NOT a "
            "prompt problem L1 can fix. Do not propose a param change to chase it: name the dead "
            "node in priority_fix and flag that this round's measurement is unreliable."
        )
    return trusted(body)


@signal("diagnostics", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_diagnostics(b: PotterView) -> list[Item]:
    sections: list[Item] = []
    # The round number is `budget_state`'s, the L1 stall EVOLUTION's: each said once.
    if fires := [
        f"{tag} fired {layer.fires}x (stall {layer.stall_count})"
        for tag, layer in (("L2", b.ladder.l2), ("L3", b.ladder.l3))
        if layer.fires > 0
    ]:
        sections += trusted("STATUS: " + " · ".join(fires))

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
            if not s.hit and (s.rank is not None or s.gt_in_source is not None or s.gt_in_ranked is not None)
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
            nm_lines.append(f"  [r={nm.rank}] {nm.query} → predicted: {nm.predicted} (GT: {nm.ground_truth})")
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
                rank_line += "\n  " + " | ".join(f"top-{k}: {v:.0%}" for k, v in sorted(d.top_k_accuracy.items()))
            sections += trusted(rank_line)

    # Never a `terminal_node` tally: it counts the node each sample REACHED, a healthy round included.
    if d.error_rate is None or d.warning_rate is None:
        sections += trusted("PIPELINE HEALTH: no cell ran")
    elif d.error_rate > 0 or d.warning_rate > 0:
        sections += trusted(f"PIPELINE HEALTH:\n  error_rate: {d.error_rate:.0%} | warning_rate: {d.warning_rate:.0%}")

    if (yielded := b.l1_readout.l1_yield) is not None and yielded != 1.0:
        sections += trusted(f"POPULATION: yield={yielded:.2f}")

    return [*sections, *_evolution(b)]


_SIDE_VERDICT: dict[LiftSide, str] = {"above": "separated above", "below": "separated BELOW", "spans": "NOT separated"}


def _evolution(b: PotterView) -> list[Item]:
    """What each election decided: a crown over the adopted on its round's draw, rows no line member had read."""
    elected = [(rr.round, rr.election) for rr in b.lineage.rounds if rr.round > 0]
    if not elected:
        return []
    labels = " · ".join(f"r{rnd} {ROUND_ADVANCE_INFO[election.advance].label}" for rnd, election in elected[-5:])
    lines = [
        f"EVOLUTION — L1 stall: {b.l1_stall_depth} rounds since a pick last cleared the adopted on "
        f"rows the line had not read.\n  {labels}"
    ]
    crowned = [(rnd, election.crown) for rnd, election in elected if election.ending is RoundEnding.CROWNED]
    if crowned:
        rnd, crown = crowned[-1]
        read = (
            f"lift {crown.headline.estimate.band}, {_SIDE_VERDICT[crown.headline.side]}"
            if crown.state is ReadingState.READ
            else f"unread ({crown.state.value})"
        )
        lines.append(f"  r{rnd}'s crown vs the adopted, on its draw: {read}")
    return trusted("\n".join(lines))


def _critique_is_all_prompt_field(b: PotterView) -> bool:
    critique = b.critique
    sa = (critique.get("suggested_axes") if critique else None) or []
    if not sa:
        return False
    prompt_axes = {Locus(n.name, f).name for n in b.pipeline_schema.prompt_nodes() for f in n.prompt_fields}
    return all(a in prompt_axes for a in sa)


@signal("axis_memory", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_axis_memory(b: PotterView) -> list[Item]:
    if b.ruler.axes is None:
        return []
    semantic = _critique_is_all_prompt_field(b)
    digest = b.ruler.axes.digest(only="prompt" if semantic else None)
    if not digest:
        return []
    header = "AXIS MEMORY (loci ranked over this run's measured arms; failures from the archive):"
    if semantic:
        header = (
            "AXIS MEMORY (loci ranked over this run's measured arms — "
            "CRITIQUE IS SEMANTIC: config-axis rankings hidden, target a prompt-field axis):"
        )
    # A ranked value is a locus's text, a prompt field's among them: the digest is the run's, never a steer.
    lines = [
        f"  {key.replace('_', ' ')}: {val}" for key, val in digest.items() if not (semantic and key == "top_values")
    ]
    return [*trusted(header), Item(UntrustedText("\n".join(lines)))] if lines else []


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


def _query_excerpt(cell: GradedCell, cap: int) -> str:
    """The head, where a context-carrying query states its question, and below the cut the ONE line naming the gold answer."""
    text = re.sub(r"\n\s*\n+", "\n", cell.facts.query.strip())
    head = _head_at_line(text, cap)
    truth = cell.facts.ground_truth.strip()
    if head == text or not truth:
        return head
    names = re.compile(rf"(?<!\w){re.escape(truth)}(?!\w)", re.IGNORECASE)
    gold = [line for line in text.split("\n") if line not in head and names.search(line)]
    if len(gold) != 1:
        return head
    line = _head_at_line(gold[0], cap // 2)
    head = _head_at_line(text, cap - len(line))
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


def _limit(knob: int | Unbounded) -> int | None:
    """A transcript knob as a slice's end: ``None`` takes all."""
    return None if knob == UNBOUNDED else knob


class _RowCuts(NamedTuple):
    """The most characters of each text a transcript's row shows: the one reading of `transcript_chars`."""

    query: int
    run: int
    answer: int
    gold: int
    reason: int

    @classmethod
    def of(cls, knob: int | Unbounded) -> _RowCuts:
        if knob == UNBOUNDED:
            return cls(*[sys.maxsize] * len(cls._fields))
        return cls(TRANSCRIPT_QUERY_CAP, knob, TRANSCRIPT_PREDICTED_CAP, GROUND_TRUTH_CAP, JUDGE_REASON_CAP)


class _TranscriptPlan(NamedTuple):
    shown: list[GradedCell]
    losses: dict[str, _Loss]
    misses: int
    lost: int
    earlier: dict[str, str]


@view_fact
def _transcript_plan(b: PotterView) -> _TranscriptPlan | None:
    lost = _repeatedly_lost(b)
    lost_keys = {key for key, _ in lost}
    earlier = _earlier_misses(b)
    misses = _misses(b)
    by = {key: label for key, (label, _) in earlier.items() if key not in lost_keys}
    if not misses and not by and not lost:
        return None
    shown = _limit(b.ctx.knobs(TranscriptKnobs).transcripts)
    losing = [loss.run for _, loss in lost if loss.run is not None]
    # A place each in turn: merged by score, the earlier runs lost every place to the parent's own misses.
    theirs = [earlier[key][1] for key in by]
    mine_step, their_step = shown, shown
    if shown is not None and theirs:
        # Each pool turns by the places it holds, or a pool no longer than the panel would never turn.
        sharing = sum(map(bool, (misses, theirs, losing)))
        mine_step = math.ceil(shown / sharing)
        their_step = max(1, math.ceil((shown - bool(misses)) / sharing))
    pools = (_worst_first(b, misses, mine_step), _worst_first(b, theirs, their_step), losing)
    pool = [r for turn in zip_longest(*pools) for r in turn if r is not None]
    return _TranscriptPlan(pool[:shown], dict(lost), len(misses), len(lost), by)


def _worst_first(b: PotterView, rows: list[GradedCell], step: int | None) -> list[GradedCell]:
    """Lowest-scoring first, an unscored one last. Ties rotate by round: the pool's order froze at round 0, so a
    fixed one serves one head forever."""
    latest, fitness = b.latest_sample_keys, b.parent_rows.part("fitness")
    fresh = [r for r in rows if r.key in latest]
    turned = rotated_by_round(fresh, b.round_num, step or len(fresh)) + [r for r in rows if r.key not in latest]
    return sorted(turned, key=lambda r: (not r.scored(fitness), r.value(fitness) if r.scored(fitness) else 0.0))


def _earlier_misses(b: PotterView) -> dict[str, tuple[str, GradedCell]]:
    """Each row the line read (`Lineage.line_reads`) the parent does not miss, its newest miss by a candidate of the line's
    newest `transcript_rounds` rounds: the rows stay the line's, so no transcript buys one."""
    rounds = b.lineage.rounds
    window = rounds[::-1][: _limit(b.ctx.knobs(TranscriptKnobs).transcript_rounds)]
    read = b.lineage.line_reads if window else {}
    out: dict[str, tuple[str, GradedCell]] = {r.key: ("", r) for r in _misses(b)}
    for rr, (key, cand) in ((on, arm) for on in window for arm in on.proposed.items()):
        sheet = rr.rows(key)
        missed = (r for r in sheet if not sheet.hit(r) and not r.facts.errored)
        out |= {r.key: (cand.label, r) for r in missed if r.key in read.keys() - out}
    return {key: run for key, run in out.items() if run[0]}


def _looping(trace: str) -> bool:
    if len(trace) <= DEGENERATE_TRACE_CAP:
        return False
    half = len(trace) // 2
    added = len(zlib.compress(trace.encode())) - len(zlib.compress(trace[:half].encode()))
    return added / (len(trace) - half) < LOOP_NOVELTY


def _trace_excerpt(trace: str, cap: int) -> str:
    if _looping(trace):
        return "[looping — head and tail only]\n" + _edges_at_line(trace, DEGENERATE_TRACE_CAP)
    return _edges_at_line(trace, cap)


@signal("sample_transcripts", kind=InjectionKind.MEASUREMENT, char_cap=None, citable=True)
def _r_sample_transcripts(b: PotterView) -> list[Item]:
    if (plan := _transcript_plan(b)) is None:
        return []
    cuts = _RowCuts.of(b.ctx.knobs(TranscriptKnobs).transcript_chars)
    unit = unit_plural(b.target.measured_unit)
    pools = [
        text
        for n, text in (
            (plan.lost, f"{plan.lost} {unit} {_hit_by(plan.losses.values())} hit that edits keep missing"),
            (plan.misses, f"{plan.misses} {unit} {_parent_name(b)} still misses"),
            (len(plan.earlier), f"{len(plan.earlier)} read {unit} an earlier candidate missed"),
        )
        if n
    ]
    header = (
        f"SAMPLE TRANSCRIPTS ({', and '.join(pools)} — each trace is the LAST run to miss that "
        "row, so read it as a live failure mode rather than this round's score. Quote the broken "
        "reasoning step, not just the label):"
    )
    sections = trusted(header)
    for r in plan.shown:
        parts = [f"[{sample_tag(b.ruler.position_of[r.key])}] QUERY:\n{_query_excerpt(r, cuts.query)}"]
        if (loss := plan.losses.get(r.key)) is not None:
            parts.append(f"{loss.hit} HIT THIS — {loss.lost} of {loss.tried} edits missed it; this is {loss.by}'s run.")
        if (by := plan.earlier.get(r.key)) is not None:
            parts.append(f"AN EARLIER CANDIDATE'S RUN — {by}'s, not {_parent_name(b)}'s.")
        if (said := _run_said(b, r)) is not None:
            parts.append(f"{said.heading}:\n{_trace_excerpt(said.text, cuts.run)}")
        if r.facts.verifier_graded:
            parts.append(f"VERIFIER SCORE: {r.grade.parts.get(b.parent_rows.part('fitness'))}")
        else:
            scored, reply = _answer_read(r, cuts.answer, said)
            lines = [] if scored is None else [f"SCORED: {scored}"]
            lines.append(f"GROUND TRUTH: {truncate(r.facts.ground_truth, cuts.gold)}")
            if reply is not None:
                lines.append(f"REPLY ENDS: {reply}")
            parts.append("\n".join(lines))
        if ran_to_output_ceiling(r.facts):
            parts.append("RAN TO THE OUTPUT CEILING — the reply hit its token limit before it finished.")
        if verdict := _judge_verdict(r, cuts.reason):
            parts.append(verdict)
        sections.append(Item(UntrustedText("\n".join(parts)), row=b.ruler.position_of[r.key], whole=True))
    return sections


# How a reply missed, off the one reading its grade took (`answer_text.py::AnswerForm`).
_READ_AS = {"fell_back": " (OUT OF FORM: a fallback read)", "no_label": " (OUT OF FORM: it commits no label)"}


def _run_said(b: PotterView, cell: GradedCell) -> Transcript | None:
    """The cell's transcript; a bare answer is no working, and its row shows it as what was scored."""
    said, span = b.target.transcript(cell), cell.grade.reading("span")
    bare = said is not None and span is not None and said.text.split() == span.split()
    return None if bare else said


def _answer_read(cell: GradedCell, cap: int, said: Transcript | None) -> tuple[str | None, str | None]:
    """What was scored, and the reply's end where *said* is not that reply."""
    whole = said is not None and said.text == cell.facts.predicted
    span, reply = cell.grade.reading("span"), None if whole else tail(cell.facts.predicted, cap)
    if span is None:
        return None, reply
    scored = (truncate(span, cap) or "(no answer span)") + _READ_AS.get(cell.grade.reading("answer_form"), "")
    return scored, None if reply == " ".join(span.split()) else reply


def _judge_verdict(cell: GradedCell, cap: int) -> str:
    readings = grader_readings(cell)
    if not readings:
        return ""
    name, label, why = readings[0]
    return f"JUDGE ({name}): {label} — {truncate(why, cap)}"


def clustered_sample_ids(b: PotterView) -> list[int]:
    """The rows a critique cluster may span, and the only ones a panel marks ``[#id]``: the misses shown, the cells
    edits keep losing and the rows whose transcript is shown."""
    plan = _transcript_plan(b)
    rows = (*(r for r, _ in _shown_misses(b)), *(() if plan is None else plan.shown))
    keys = dict.fromkeys((*(r.key for r in rows), *(key for key, _ in _repeatedly_lost(b))))
    return [b.ruler.position_of[key] for key in keys]


@view_fact
def _labels(b: PotterView) -> dict[str, str]:
    """Each individual a round of the cycle walked, by the one label its newest walk gave it; a refused arm walked none."""
    return _walked_labels(b.lineage.rounds)


def _walked_labels(rounds: Sequence[Round]) -> dict[str, str]:
    arms = (arm for rr in rounds for arm in rr.arms.values())
    return {arm.individual.id: arm.position.label for arm in arms if arm.position is not None and not arm.invalid}


def _parent_name(b: PotterView) -> str:
    label = _labels(b).get(b.lineage.parent.id)
    return "the parent" if label is None else f"the parent {label}"


def _misses(b: PotterView) -> list[GradedCell]:
    """An errored sample is not a miss: the measurement never happened, so no mutation wins it back."""
    return [r for r in b.parent_rows if not b.parent_rows.hit(r) and not r.facts.errored]


def _no_labels(b: PotterView) -> bool:
    return all_verifier_graded(r.facts.ground_truth for r in b.parent_rows)


def _errored(b: PotterView) -> list[GradedCell]:
    return [r for r in b.parent_rows if r.facts.errored]


def _predicted_counts(cells: Sequence[GradedCell]) -> Counter[str]:
    said = (graded_answer(c.facts, c.grade) for c in cells)
    return Counter(answer for answer in said if answer is not None)


def _tally(counts: Counter[str], total: int, *, rows: int | None = None) -> str:
    ordered = counts.most_common(rows) if rows is not None else counts.most_common()
    parts = [f"{truncate(lbl, ANSWER_LABEL_STEM)} {n} ({100 * n / total:.0f}%)" for lbl, n in ordered]
    if len(counts) > len(ordered):
        parts.append(f"(+{len(counts) - len(ordered)} other answers)")
    return " | ".join(parts)


@signal("answer_distribution", kind=InjectionKind.MEASUREMENT, char_cap=None, citable=True)
def _r_answer_distribution(b: PotterView) -> list[Item]:
    rows = b.parent_rows
    # Mean fitness, never a `fitness >= 1.0` count, which reads 0.00 on every graded fitness part.
    if b.target.closed_labels is None or (scored := level_band(rows, "fitness")) is None:
        return []
    said, n = _predicted_counts(rows.cells), len(rows)
    top_label, constant = constant_answer(Counter(c.facts.ground_truth for c in rows))
    tally = (
        f"  you answer : {_tally(said, n, rows=ANSWER_TALLY_ROWS) if said else '(nothing parsed)'}\n"
        f'  Answering "{top_label}" to EVERY {b.target.measured_unit} would score {constant:.2f}. '
        f"You score {scored.value:.2f}."
    )
    return [
        *trusted(
            f"ANSWER DISTRIBUTION (over {_parent_name(b)}'s {unit_count(n, b.target.measured_unit)}; each true "
            "label, the most missed first: what it gets right is what an edit must not lose):"
        ),
        Item(UntrustedText("\n".join([*_class_lines(b), tally]))),
    ]


def _class_lines(b: PotterView) -> list[str]:
    by_class: dict[str, list[GradedCell]] = {}
    for cell in b.parent_rows:
        by_class.setdefault(cell.facts.ground_truth, []).append(cell)
    missed = {label: [c for c in cells if not b.parent_rows.hit(c)] for label, cells in by_class.items()}
    ordered = sorted(by_class, key=lambda label: (-len(missed[label]), label))
    lines = []
    for label in ordered[:CLASS_ROWS_CAP]:
        wrong = _predicted_counts(missed[label]).most_common(1)
        mostly = "".join(f", wrong mostly as {truncate(said, ANSWER_LABEL_STEM)} ({k})" for said, k in wrong)
        n = len(by_class[label])
        lines.append(f"  true {truncate(label, ANSWER_LABEL_STEM)}: {n - len(missed[label])} of {n} right{mostly}")
    if rest := ordered[CLASS_ROWS_CAP:]:
        n, wrong_n = sum(len(by_class[label]) for label in rest), sum(len(missed[label]) for label in rest)
        lines.append(f"  the {len(rest)} other labels: {n - wrong_n} of {n} right")
    return lines


def _miss_difficulty(b: PotterView, cell: GradedCell) -> float | None:
    return None if (ruler := b.ruler.delta_ruler) is None else ruler.delta.get(cell.key)


def _keys_missed(b: PotterView, cell: GradedCell) -> list[str]:
    """The keys the cell read below its top of each keyed part `fitness` reads whole, the level said where it is no
    bottom either; a part with no derived top says none."""
    parts = b.parent_rows.evaluator.parts
    graded = b.parent_rows.evaluator.role("fitness").reads
    read = {name: cell.grade.parts.get(name) for name, part in parts.items() if part.reads <= graded}
    keyed = {name: held for name, held in read.items() if isinstance(held, dict) and held}
    out: list[str] = []
    for name, held in keyed.items():
        lo, top = parts[name].lo, parts[name].hi
        if lost := [(key, "" if v == lo else f" {v:g}") for key, v in held.items() if top is not None and v < top]:
            said = ", ".join(truncate(key, ANSWER_LABEL_STEM) + level for key, level in lost[:ANSWER_TALLY_ROWS])
            more = f" (+{len(lost) - ANSWER_TALLY_ROWS} more)" if len(lost) > ANSWER_TALLY_ROWS else ""
            out.append(f"{f'{name} ' if len(keyed) > 1 else ''}missed: {said}{more}")
    return out


def _verifier_outcome(b: PotterView, cell: GradedCell) -> str:
    pd = cell.facts.pipeline
    parts = [f"score {cell.grade.parts.get(b.parent_rows.part('fitness'))}", *_keys_missed(b, cell)]
    if note := pd.outcome_note:
        parts.append(truncate(note, MISS_NOTE_CAP))
    spent = [f"{len(turns)} turns"] if (turns := pd.turns) else []
    if (account := TokenAccount.from_step_tokens(pd.step_tokens)) is not None:
        spent.append(f"{account.total / 1000:.0f}k tokens")
    if spent:
        parts.append(", ".join(spent))
    return "".join(f" | {p}" for p in parts)


@view_fact
def _ordered_misses(b: PotterView) -> list[tuple[float | None, GradedCell]]:
    """Easiest first on the cycle's ruler; a miss the ruler does not carry trails, unordered."""
    scored = [(_miss_difficulty(b, r), r) for r in _misses(b)]
    graded = sorted(((d, r) for d, r in scored if d is not None), key=lambda dr: dr[0])
    return [*graded, *((None, r) for d, r in scored if d is None)]


@view_fact
def _clustered_misses(b: PotterView) -> list[tuple[float | None, GradedCell]]:
    """The parent's misses the critique's clusters span, a row of each cluster in turn; none where they span only
    rows it does not miss."""
    clusters = (b.critique or {}).get("failure_highlights") or []
    at = {b.ruler.position_of[r.key]: (d, r) for d, r in _ordered_misses(b)}
    turns = zip_longest(*([held for i, held in at.items() if i in c["sample_ids"]] for c in clusters))
    return [held for turn in turns for held in turn if held is not None]


def word_tokens(text: str) -> tuple[str, ...]:
    return tuple(re.findall(r"\w+", text.lower()))


def holds_run(outer: tuple[str, ...], inner: tuple[str, ...]) -> bool:
    """*inner* is a contiguous run of *outer*'s words: whole tokens, in order."""
    n = len(inner)
    return any(outer[i : i + n] == inner for i in range(len(outer) - n + 1))


def _extent_can_miss(b: PotterView) -> bool:
    """A label answer has no extent to overlap."""
    return not _no_labels(b) and b.target.closed_labels is None


def _span_near_miss(cell: GradedCell) -> bool:
    """The answer and the truth share a contiguous word span: the reasoning landed, the extent did not."""
    said, true = word_tokens(cell.grade.reading("span") or ""), word_tokens(cell.facts.ground_truth)
    if not said or not true:
        return False
    return holds_run(said, true) if len(said) >= len(true) else holds_run(true, said)


def _tied_deltas(ordered: Sequence[tuple[float | None, GradedCell]]) -> frozenset[float]:
    """A continuous fit produces no ties, so a δ shared by several cells is the ruler's prior."""
    return frozenset(d for d, n in Counter(d for d, _ in ordered if d is not None).items() if n > 1)


@view_fact
def _shown_misses(b: PotterView) -> list[tuple[GradedCell, Item]]:
    """As many as `MISS_PANEL_CHARS` holds, each at its longest; where the ruler has an order the rows keep it, tied
    and uncarried ones after."""
    ordered = _ordered_misses(b)
    tied = _tied_deltas(ordered)
    if not (rows := _clustered_misses(b)):
        extent = _extent_can_miss(b)
        near = [(d, r) for d, r in ordered if extent and _span_near_miss(r)]
        near_keys = {r.key for _, r in near}
        rest = [(d, r) for d, r in ordered if r.key not in near_keys]
        rows = [*near, *sorted(rest, key=lambda dr: (dr[0] is None, dr[0] in tied))]
    shown: list[tuple[GradedCell, Item]] = []
    left, verifier = MISS_PANEL_CHARS, _no_labels(b)
    for delta, r in rows:
        item = _miss_row(b, r, delta, tied, verifier=verifier)
        if (left := left - len(item.text)) < 0:
            break
        shown.append((r, item))
    return shown


def _miss_outcome(b: PotterView, r: GradedCell, said: Transcript | None) -> str:
    scored, reply = _answer_read(r, MISS_PREDICTED_CAP, said)
    return (
        ("" if scored is None else f" | scored: {scored}")
        + f" | true: {truncate(r.facts.ground_truth, MISS_GT_CAP)}"
        + "".join(f" | {missed}" for missed in _keys_missed(b, r))
        + ("" if reply is None else f" | reply ends: {reply}")
    )


def _miss_row(b: PotterView, r: GradedCell, delta: float | None, tied: frozenset[float], *, verifier: bool) -> Item:
    at, said = b.ruler.position_of[r.key], _run_said(b, r)
    head = f"  [{sample_tag(at)}] " + ("δ=?" if delta is None else ("δ=tied" if delta in tied else f"δ={delta:+.2f}"))
    query = _edges_at_line(r.facts.query, TRANSCRIPT_QUERY_CAP).replace("\n", " ")
    outcome = (_verifier_outcome(b, r) if verifier else _miss_outcome(b, r, said)) + (
        " | RAN TO THE OUTPUT CEILING" if ran_to_output_ceiling(r.facts) else ""
    )
    step = "" if said is None else f" | last step: {tail(said.text, MISS_STEP_CAP)}"
    # A row whose transcript is PLACED is neither asked nor stepped twice; one the budget dropped keeps both.
    return Item(
        UntrustedText(f"{head} | {query}{outcome}{step}"),
        row=at,
        short=UntrustedText(f"{head} | its query and run: SAMPLE TRANSCRIPTS{outcome}"),
    )


@signal("failing_samples", kind=InjectionKind.MEASUREMENT, char_cap=None, citable=True)
def _r_failing_samples(b: PotterView) -> list[Item]:
    rows = _misses(b)
    errored = _errored(b)
    if not rows:
        if not errored:
            return []
        return trusted(
            f"NOT MEASURED — {len(errored)}/{len(b.parent_rows)} "
            f"{unit_plural(b.target.measured_unit)} errored before "
            "producing an answer. The measurement never happened: there is no miss here to win "
            "back and no prompt edit that reaches it. Do not propose a mutation to chase this "
            "round — treat its score as ABSENT, not as a failure."
        )
    ordered = _ordered_misses(b)
    tied = _tied_deltas(ordered)
    shown = _shown_misses(b)
    clustered = bool(_clustered_misses(b))
    extent = not clustered and _extent_can_miss(b)
    near = sum(1 for r, _ in shown if extent and _span_near_miss(r))
    held = (
        ""
        if len(shown) == len(rows)
        else f", {len(shown)} of the {len(_clustered_misses(b))} the critique clustered shown"
        if clustered
        else f", {len(shown)} shown"
    )
    order = [f"first the {near} whose answer overlaps the truth's span"] if near else []
    if clustered:
        order.append("a row of each cluster in turn")
    if any(d is not None for d, _ in ordered):
        order.append("easiest first on the cycle's fixed δ")
        if tied:
            order.append("δ=tied rows share the ruler's prior, no order")
    else:
        order.append("the difficulty ruler is still cold, so unordered")
    header = (
        f"FAILING SAMPLES ({len(rows)} {_parent_name(b)} still misses{held} — its own latest outcome "
        f"per {b.target.measured_unit}; {'; '.join(order)}):"
    )
    out = trusted(header)
    if formless := sum(r.grade.out_of_form for r in rows):
        out += trusted(
            f"{formless} of the {len(rows)} are replies OUT OF FORM: scoring found no answer "
            "where the reply form puts it, so it read a fallback, no label or nothing. A format failure, "
            "not a reasoning one."
        )
    if ceiling := sum(1 for r in rows if ran_to_output_ceiling(r.facts)):
        out += trusted(
            f"{ceiling} of the {len(rows)} RAN TO THE OUTPUT CEILING: each reply hit its token "
            "limit before it finished, so what was scored is wherever it stopped."
        )
    # One row per miss, never a tally by label: a cluster is a MECHANISM, and only a row whole can show one.
    out.extend(item for _, item in shown)
    if errored:
        out += trusted(
            f"({unit_count(len(errored), b.target.measured_unit)} further errored before answering "
            "— not misses, and "
            "not reachable by a prompt edit; the measurement never happened there.)"
        )
    return out


@dataclass(frozen=True)
class _Edit:
    round: Round
    key: ArmKey
    candidate: Concluded
    made_from: str
    # Its round is one of `Lineage.dropped`.
    dropped: bool

    @property
    def mechanism(self) -> str:
        """L1's `mechanism`, filed as the child's `changes_description`; an arm no L1 wrote has none."""
        return self.candidate.changes_description or "no mechanism stated"

    @property
    def name(self) -> str:
        named = f"{self.candidate.label}{' (off the line)' if self.dropped else ''}"
        return f"{named} from {self.made_from}" if self.made_from else named

    @property
    def against(self) -> str:
        """The arm its round read it against: the adopted pick, which its maker need not be."""
        member = None if self.reading is None else self.reading.a
        named = None if member is None else member.address.arm
        return "the adopted" if named is None else named.label

    @property
    def reading(self) -> PairedReading | None:
        return self.round.vs_reference(self.key)

    @property
    def verdict(self) -> str:
        """The election's own word on it, never a second test beside it."""
        election = self.round.election
        return _LED[election.ending] if self.led else "not elected"

    @property
    def led(self) -> bool:
        return self.round.election.leading == self.key

    def flipped(self) -> FlippedCells[str]:
        return flipped_keys(self.round.reference_rows(self.key), self.cells())

    def cells(self) -> CellSheet:
        """A concluded arm need not have measured rows: a refused one has none."""
        return self.round.rows(self.key)


#: What the election did with the arm it ended on.
_LED: dict[RoundEnding, str] = {
    RoundEnding.ADOPTED: "adopted",
    RoundEnding.CROWNED: "won its round",
    RoundEnding.MOVED: "led its round uncrowned, and the line moved onto it",
    RoundEnding.HELD: "led its round, not crowned",
    RoundEnding.REELECTED: "re-elected by a layer",
}


def _made_from(cand: Concluded, labels: Mapping[str, str]) -> str:
    return " + ".join(labels[i] for i in cand.individual.lineage.parent_ids if i in labels)


@view_fact
def _edits(b: PotterView) -> list[_Edit]:
    """Windowed on rounds that EDITED, those a rebase dropped where they were run, before the line's own past its cut: a
    refused arm counts whatever it changed, its refusal being what the generator is told."""
    rounds, dropped = b.lineage.rounds, b.lineage.dropped
    cut = min((rr.round for rr in dropped), default=0)
    ran = [
        *((rr, False) for rr in rounds if rr.round < cut),
        *((rr, True) for rr in dropped),
        *((rr, False) for rr in rounds if rr.round >= cut),
    ]
    named = {False: _labels(b), True: _labels(b) | _walked_labels(dropped)}
    by_round = [
        [
            _Edit(rr, key, cand, _made_from(cand, named[off]), off)
            for key, cand in rr.proposed.items()
            if isinstance(cand, Cut | Measured)
            and (cand.invalid or cand.individual.id not in cand.individual.lineage.parent_ids)
        ]
        for rr, off in ran
    ]
    return [edit for edits in [held for held in by_round if held][-MEMORY_ROUND_CAP:] for edit in edits]


@dataclass
class _Loss:
    tried: int = 0
    lost: int = 0
    run: GradedCell | None = None
    by: str = ""
    hit: str = ""


def _hit_by(losses: Iterable[_Loss]) -> str:
    return " or ".join(sorted({loss.hit for loss in losses}))


@view_fact
def _repeatedly_lost(b: PotterView) -> list[tuple[str, _Loss]]:
    """The cells edits lost against the arm their round read them against, which a line that moved uncrowned has left:
    one the parent misses is a miss, never a hit to keep."""
    missed = {r.key for r in _misses(b)}
    cells: dict[str, _Loss] = {}
    for edit in (e for e in _edits(b) if not e.dropped):
        delta = edit.flipped()
        for key in (*delta.kept, *delta.lost):
            cells.setdefault(key, _Loss()).tried += 1
        for key in delta.lost:
            cell = cells[key]
            cell.lost += 1
            cell.run = next(r for r in edit.cells() if r.key == key)
            cell.by, cell.hit = edit.candidate.label, edit.against
    return sorted(
        ((key, c) for key, c in cells.items() if c.lost >= LOST_CELL_MIN and key not in missed),
        key=lambda item: (-item[1].lost, item[0]),
    )


def _theta_fit_on_formula(b: PotterView) -> bool:
    return b.target.composite_text is not None


@signal("mutation_memory", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_mutation_memory(b: PotterView) -> list[Item]:
    # This cycle alone under either purpose; an arm's own search is what is compared.
    lines = [f"  r{edit.round.round} {edit.name} {_edit_outcome(b, edit)}" for edit in reversed(_edits(b))]
    fork = "an arm off the line ran on a branch a fork left, and its reading stands; " if b.lineage.dropped else ""
    items = (
        [
            *trusted(
                "ALREADY TRIED (this cycle, newest round first — every edit by the arm it was made from, what its "
                "round's election did with it, its score against the arm that round read it against, and the "
                "mechanism it tested, the arm that led with the cells it gained and lost; "
                f"{fork}one that lost on replies "
                "in form does not improve by being proposed again, and one whose replies left the form lost to "
                "the form, its idea unread):"
            ),
            *(Item(UntrustedText(ln)) for ln in lines),
        ]
        if lines
        else []
    )
    if lost := _repeatedly_lost(b):
        by_hit: dict[str, list[str]] = {}
        for key, c in lost:
            by_hit.setdefault(c.hit, []).append(f"{sample_tag(b.ruler.position_of[key])} in {c.lost} of {c.tried}")
        cells = "; ".join(f"{hit} hit {' · '.join(rows)}" for hit, rows in by_hit.items())
        items += trusted(f"CELLS EDITS KEEP MISSING: {cells} edits")
    return items


def _edit_outcome(b: PotterView, edit: _Edit) -> str:
    cand, pair = edit.candidate, edit.reading
    if cand.invalid:
        refusals = "; ".join(
            vf.reason.value if vf.axis is None else f"{vf.reason.value} at {vf.axis}"
            for vf in fatal_validation_failures(cand.validation_failures)
        )
        return f"refused before a cell ({refusals}) · {edit.mechanism}"
    if isinstance(cand, Cut) and not edit.led:
        # The cells a stop kept are the ones that stopped it, so no score is said of them.
        read = f"{cand.kind} short of its set, read on {_replies_read(b, edit)}"
        return f"{read}{_classes_moved(b, edit)} · {edit.mechanism}"
    if not isinstance(pair, ReadPair):
        return f"{edit.verdict}, read on {_replies_read(b, edit)}, unread against {edit.against} · {edit.mechanism}"
    lift = pair.headline
    ran = unit_count(pair.coverage.scored, b.target.measured_unit)
    scored = f"{lift.rate_b_text} vs {edit.against} {lift.rate_a_text} on {ran} both ran"
    scored += f", {lift.flips.gained} won, {lift.flips.lost} lost"
    if _theta_fit_on_formula(b) and (composite := pair.lift("composite")) is not None:
        scored += f", composite {composite.rate_b:.3f} vs {composite.rate_a:.3f}"
    delta = edit.flipped() if edit.led else FlippedCells[str]([], [], [])
    cells = "".join(
        f" · {verb} {', '.join(sample_tag(b.ruler.position_of[key]) for key in keys)}"
        for verb, keys in (("gained", delta.gained), ("lost", delta.lost))
        if keys
    )
    read = f"read on {_replies_read(b, edit)}"
    return f"{edit.verdict}: {scored} · {read}{_classes_moved(b, edit)} · {edit.mechanism}{cells}"


def _replies_read(b: PotterView, edit: _Edit) -> str:
    """Its own rows, and how many replies left the form; silent on the form where no matcher reads one."""
    cells = edit.cells()
    read = unit_count(len(cells), b.target.measured_unit)
    if all(c.grade.reading("answer_form") is None for c in cells):
        return read
    return f"{read}, {sum(c.grade.out_of_form for c in cells)} out of form"


def _classes_moved(b: PotterView, edit: _Edit) -> str:
    """The true labels whose rows it won and lost, the most moved first; empty over an open answer set."""
    if b.target.closed_labels is None:
        return ""
    truth, delta = {c.key: c.facts.ground_truth for c in edit.cells()}, edit.flipped()
    won, lost = (Counter(truth[key] for key in keys) for keys in (delta.gained, delta.lost))
    moved = [
        f"{truncate(label, ANSWER_LABEL_STEM)} +{won[label]} -{lost[label]}"
        for label, _ in (won + lost).most_common(ANSWER_TALLY_ROWS)
    ]
    return f" · by true label {', '.join(moved)}" if moved else ""


@signal("measurand", kind=InjectionKind.DERIVED, char_cap=None, citable=True)
def _r_measurand(b: PotterView) -> list[Item]:
    if (fold := b.latest.fold) is None or (fitness := fold.value("composite")) is None:
        return []
    crowning = crown_said(b.ctx.knobs(ElectionKnobs).crown)
    theta = ""
    if isinstance(a := b.parent_ability, AbilityReading):
        theta = (
            f"; the parent's θ {a.theta:+.3f} ±{a.se:.3f} ({a.scale(named=False)} — each "
            f"{b.target.measured_unit}'s latest cell of the parent itself)"
        )
    if (composite := b.target.composite_text) is None:
        # The cell formula IS the grade, so a fitness block would restate the θ line's input.
        return trusted(f"ELECTION — a round is won {crowning}{theta}. Round fitness {fitness:.3f}.")
    body = render_composite_block(fold.graded_parts.composite, composite, fold.values())
    on = "a verdict being the cell's correctness alone: the formula below reaches θ, never the crown"
    lines = [
        f"ELECTION — a round is won {crowning}, {on}{theta}.",
        "REPORTED FITNESS — the headline number and the degradation scale:",
        *(f"  {ln}" for ln in body),
    ]
    return trusted("\n".join(lines))


def detectable_rows(b: PotterView) -> int | None:
    """How many more of the round's rows than the parent an edit must win to separate from it at
    the selector's admission and 80% power; ``None`` with no parent θ (`confounds` says why), no informative row or
    no admission."""
    a = read if isinstance(read := b.parent_ability, AbilityReading) else None
    keys = b.latest_sample_keys
    admission = b.bounds.admission
    ruler = None if b.ruler.delta_ruler is None else b.ruler.delta_ruler.entries()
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
    return trusted(
        f"DETECTABLE MOVE — an edit must win ≈{rows} more of this round's {n} "
        f"{unit_plural(b.target.measured_unit)} than the parent to separate from it "
        f"(P > {b.bounds.admission:.0%}, 80% power); "
        "smaller is noise, so prefer one large-effect edit to several small ones."
    )


def _caveat_measure(a: AbilityReading | UnreadAbility, units: str) -> str:
    """The number behind a caveat, where it has one; its words are `THETA_CAVEAT_INFO`'s."""
    if isinstance(a, UnreadAbility):
        return f" None of the parent's {a.cells} scored {units} carries a difficulty rating yet."
    match a.caveat:
        case ThetaCaveat.FLAT_RULER | ThetaCaveat.COLLAPSED_BAND if (
            a.round_span is not None and a.ruler_span is not None
        ):
            return f" This round's {units} span {a.round_span:.2f} logits on a ruler spanning {a.ruler_span:.2f}."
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
        measure = _caveat_measure(a, unit_plural(b.target.measured_unit))
        rows.append(f"{info.label} — {info.detail}{measure}")
    if b.prev_sample_keys and not (b.latest_sample_keys & b.prev_sample_keys):
        rows.append(
            f"SUBSET MOVED WHOLE — this round shares no {b.target.measured_unit} with the one before it, "
            "so the two rounds' raw rates are two different exams."
        )
    if not rows:
        return []
    return trusted(
        "LIVE CAVEATS — states where the numbers above are not what they look like:\n"
        + "\n".join(f"  {r}" for r in rows)
    )


@signal("budget_state", kind=InjectionKind.DERIVED, char_cap=None, citable=False)
def _r_budget_state(b: PotterView) -> list[Item]:
    rounds, cap = b.bounds.budget_rounds, b.bounds.spend_cap_usd()
    parts = [f"ROUND {b.round_num}" + (f" of {rounds}" if rounds else "")]
    if cap:
        parts.append(f"spend {usd_text(b.bounds.spend_used_usd())} of {usd_text(cap)}")
    return trusted(" · ".join(parts))
