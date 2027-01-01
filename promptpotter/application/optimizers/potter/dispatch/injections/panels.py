import math
import os
import re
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
    ANSWER_FIELDS_SHOWN,
    ANSWER_LABEL_STEM,
    ANSWER_TALLY_ROWS,
    DEGENERATE_TRACE_CAP,
    JUDGE_REASON_CAP,
    LOOP_NOVELTY,
    LOST_CELL_MIN,
    MEMORY_ROUND_CAP,
    MISS_NOTE_CAP,
    MISS_PANEL_CHARS,
    MISS_STEP_CAP,
    MOVE_ASK,
    MOVE_CAP,
    NODE_FAILURE_RENDER_CAP,
    OLDER_MECHANISM_CAP,
    PARENT_ROWS_CHARS,
    QUESTION_MAX,
    QUESTIONS_CHARS,
    ROW_TEXT_CAP,
    ROW_TEXT_MIN,
    SETTINGS_ASK,
    SHARED_OPENING_MARK,
    SHOTS_ASK,
    TRANSCRIPT_RUN_MAX,
    TRANSCRIPT_TEXT_MAX,
    TRANSCRIPTS_CHARS,
    Item,
    WriterAsks,
    elements_ask,
    rotated_by_round,
    trusted,
    writer_words,
)
from promptpotter.application.optimizers.potter.dispatch.facade import PotterView, view_fact
from promptpotter.application.optimizers.potter.dispatch.library import Shown, shows
from promptpotter.application.optimizers.potter.dispatch.param_offers import param_offers
from promptpotter.application.optimizers.potter.knobs import ElectionKnobs, L1CritiqueKnobs, TranscriptKnobs, crown_said
from promptpotter.application.optimizers.potter.records import ExplorationBudget, L2Memory
from promptpotter.application.scoring.formula.matchers import spelled_fields
from promptpotter.application.scoring.paired import FlippedCells, flipped_keys
from promptpotter.application.scoring.row_diagnostics import grader_readings, truth_ranks
from promptpotter.domain.arms import Concluded, Cut, Measured
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.change import changes, moved_text
from promptpotter.domain.connector import unit_count, unit_plural
from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.l4.proxies import inner_facts_of
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import LiftSide, PairedReading, ReadingState, ReadPair, level_said
from promptpotter.domain.results_health import evidence_starved_node, ran_to_output_ceiling
from promptpotter.domain.round import Round, walked_labels
from promptpotter.domain.round_ending import ROUND_ADVANCE_INFO, RoundEnding
from promptpotter.domain.ruler import THETA_CAVEAT_INFO, AbilityReading, ThetaCaveat, UnreadAbility, detectable
from promptpotter.domain.scoring import CellSheet, GradedCell, all_verifier_graded, constant_answer, graded_answer
from promptpotter.domain.units import level_text
from promptpotter.shared.answer_text import tail, truncate


def _r_escalation_panel(b: PotterView) -> list[Item]:
    budget = b.exploration_budget
    guidance = {
        ExplorationBudget.TIGHT: "build on the parent, its method open to rewrite",
        ExplorationBudget.NORMAL: "stalling — change what no try has changed",
        ExplorationBudget.WIDE: "explore freely, a categorically different method included",
    }[ExplorationBudget(budget)]
    stall = f"ESCALATION: exploration_budget={budget} (L1 stall: {b.l1_stall_depth} rounds)"
    # How far to go has one voice: L2's while its note stands, the stall's otherwise.
    note = b.ctx.slice(L2Memory).standing_note(b.lineage.rounds)
    return trusted(
        f"{stall}\nL2 ON THE EDITS TRIED, act on it and go as far as it says: {note}"
        if note
        else f"{stall} — {guidance}"
    )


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


def _one_block(text: str) -> str:
    """Blank lines collapsed: one parts two blocks, so quoted content must never mint one."""
    return re.sub(r"\n\s*\n+", "\n", text.strip())


@view_fact
def _shared_opening(b: PotterView) -> str:
    """The lines every query shown opens with, where an excerpt would spend its cap on them."""
    queries = {_one_block(q) for q in (*(r.facts.query for r in b.parent_rows), *(s.query for s in b.target.shown))}
    opening = "\n".join(os.path.commonprefix([q.split("\n") for q in queries])) if len(queries) > 1 else ""
    return opening if len(opening) > len(SHARED_OPENING_MARK) else ""


def _opening_said(b: PotterView, rows: Iterable[str], cap: int = ROW_TEXT_CAP) -> list[Item]:
    if not any(SHARED_OPENING_MARK in row for row in rows):
        return []
    said = _edges_at_line(_shared_opening(b), cap)
    return [Item(UntrustedText(f"EVERY QUERY OPENS THE SAME, where {SHARED_OPENING_MARK} stands:\n{said}"))]


def _query_excerpt(b: PotterView, cell: GradedCell, cap: int) -> str:
    """The query's own part, its shared opening left to `_opening_said`."""
    text, shared = _one_block(cell.facts.query), _shared_opening(b)
    if not shared or len(text) <= cap or not text.startswith(shared):
        return _edges_at_line(text, cap)
    return f"{SHARED_OPENING_MARK}\n{_edges_at_line(text.removeprefix(shared), cap)}"


def _edges_at_line(text: str, cap: int, head_frac: float = 0.55) -> str:
    """Head+tail: a query's options and a trace's quotable wrong step sit at the end, which a head-keep drops."""
    text = _one_block(text)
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


class _TranscriptPlan(NamedTuple):
    shown: list[GradedCell]
    losses: dict[str, _Loss]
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
    return _TranscriptPlan(pool[:shown], dict(lost), by)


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
    read = b.lineage.line_reads() if window else {}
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


@view_fact
def _transcripts(b: PotterView) -> list[tuple[GradedCell, Item]]:
    """The plan's rows, as many as `TRANSCRIPTS_CHARS` holds."""
    if (plan := _transcript_plan(b)) is None:
        return []
    chars = b.ctx.knobs(TranscriptKnobs).transcript_chars
    whole = (TRANSCRIPT_TEXT_MAX, TRANSCRIPT_RUN_MAX, TRANSCRIPT_TEXT_MAX)
    cuts = whole if chars == UNBOUNDED else (ROW_TEXT_CAP, chars, JUDGE_REASON_CAP)
    return _held(TRANSCRIPTS_CHARS, ((r, _transcript(b, r, plan, *cuts)) for r in plan.shown))


def _transcript(b: PotterView, r: GradedCell, plan: _TranscriptPlan, text: int, run: int, reason: int) -> Item:
    parts = [f"[{sample_tag(b.ruler.position_of[r.key])}] QUERY:\n{_query_excerpt(b, r, text)}"]
    if (loss := plan.losses.get(r.key)) is not None:
        parts.append(f"{loss.hit} HIT THIS — {loss.lost} of {loss.tried} edits missed it; this is {loss.by}'s run.")
    if (by := plan.earlier.get(r.key)) is not None:
        parts.append(f"AN EARLIER CANDIDATE'S RUN — {by}'s, not {_parent_name(b)}'s.")
    if (said := _run_said(b, r)) is not None:
        parts.append(f"{said.heading}:\n{_trace_excerpt(said.text, run)}")
    parts.append(" | ".join(_outcome(b, r, text, reason)))
    return Item(UntrustedText("\n".join(parts)), row=b.ruler.position_of[r.key], whole=True)


def _r_sample_transcripts(b: PotterView) -> list[Item]:
    if not (shown := _transcripts(b)):
        return []
    header = (
        f"SAMPLE TRANSCRIPTS ({unit_plural(b.target.measured_unit)} {_parent_name(b)} still misses, and those marked as "
        "missed by an edit or an earlier candidate — each trace is a run that missed its row. Quote the broken "
        "reasoning step, not just the label):"
    )
    return [*trusted(header), *_opening_said(b, (item.text for _, item in shown)), *(item for _, item in shown)]


# How a reply missed, off the one reading its grade took (`answer_text.py::AnswerForm`).
_READ_AS = {"fell_back": " (OUT OF FORM: a fallback read)", "no_label": " (OUT OF FORM: it commits no label)"}


def _run_said(b: PotterView, cell: GradedCell) -> Transcript | None:
    """The cell's transcript; a bare answer is no working, and its row shows it as what was scored."""
    said, span = b.target.transcript(cell), cell.grade.reading("span")
    bare = said is not None and span is not None and said.text.split() == span.split()
    return None if bare else said


def _answer_read(cell: GradedCell, cap: int) -> str:
    """What was scored, else the reply's end."""
    if (span := cell.grade.reading("span")) is None:
        return tail(cell.facts.predicted, cap) or "nothing"
    return (truncate(span, cap) or "(no answer span)") + _READ_AS.get(cell.grade.reading("answer_form"), "")


def clustered_sample_ids(b: PotterView) -> list[int]:
    """The rows a critique cluster may span, each marked ``[#id]`` by a panel of the node: the misses shown, the cells
    edits keep losing and the rows whose transcript is shown."""
    shown = {*b.panels}
    rows: list[GradedCell] = []
    if "parent_rows" in shown and _no_labels(b):
        shown |= {"failing_samples", "sample_transcripts"}
    elif "parent_rows" in shown:
        rows += [r for r, _ in _row_lines(b) if not b.parent_rows.hit(r)]
    if "failing_samples" in shown:
        rows += [r for r, _ in _shown_misses(b)]
    if "sample_transcripts" in shown:
        rows += [r for r, _ in _transcripts(b)]
    lost = _repeatedly_lost(b) if "mutation_memory" in shown else ()
    keys = dict.fromkeys((*(r.key for r in rows), *(key for key, _ in lost)))
    return [b.ruler.position_of[key] for key in keys]


def _parent_name(b: PotterView) -> str:
    label = walked_labels(b.lineage.rounds).get(b.lineage.parent.id)
    return "the parent" if label is None else f"the parent {label}"


def _misses(b: PotterView) -> list[GradedCell]:
    """An errored sample is not a miss: the measurement never happened, so no mutation wins it back."""
    return [r for r in b.parent_rows if not b.parent_rows.hit(r) and not r.facts.errored]


def _no_labels(b: PotterView) -> bool:
    return all_verifier_graded(r.facts.ground_truth for r in b.parent_rows)


def _errored(b: PotterView) -> list[GradedCell]:
    return [r for r in b.parent_rows if r.facts.errored]


def _tally(counts: Counter[str], total: int, *, rows: int | None = None) -> str:
    ordered = counts.most_common(rows) if rows is not None else counts.most_common()
    parts = [f"{truncate(lbl, ANSWER_LABEL_STEM)} {n} ({100 * n / total:.0f}%)" for lbl, n in ordered]
    if len(counts) > len(ordered):
        parts.append(f"(+{len(counts) - len(ordered)} other answers)")
    return " | ".join(parts)


def _r_answer_distribution(b: PotterView) -> list[Item]:
    rows = b.parent_rows
    # Mean fitness, never a `fitness >= 1.0` count, which reads 0.00 on every graded fitness part.
    if not b.closed_set or (scored := role_level("fitness", rows)) is None:
        return []
    said, n = Counter(a for c in rows if (a := graded_answer(c.facts, c.grade)) is not None), len(rows)
    truth = Counter(c.facts.ground_truth for c in rows)
    top_label, constant = constant_answer(truth)
    tally = (
        f"  it answers : {_tally(said, n, rows=ANSWER_TALLY_ROWS) if said else '(nothing parsed)'}\n"
        f"  the truth  : {_tally(truth, n)}\n"
        f'  Answering "{top_label}" to EVERY {b.target.measured_unit} would score {rows.part("fitness")} '
        f"{level_text(constant, scored.unit)}. It scores {scored.point}."
    )
    return [
        *trusted(f"ANSWER DISTRIBUTION (over the parent's {unit_count(n, b.target.measured_unit)}):"),
        Item(UntrustedText(tally)),
    ]


def _keys_lost(b: PotterView, cell: GradedCell) -> dict[str, dict[str, str]]:
    """Of each keyed part `fitness` reads whole, the keys the cell read below its top, the level said where it is no
    bottom either; a part with no derived top says none."""
    evaluator = b.parent_rows.evaluator
    return {
        name: {k: "" if v == part.lo else f" {v:g}" for k, v in held.items() if part.hi is not None and v < part.hi}
        for name, part in evaluator.parts.items()
        if part.reads <= evaluator.role("fitness").reads
        and isinstance(held := cell.grade.parts.get(name), dict)
        and held
    }


def _keys_missed(b: PotterView, cell: GradedCell) -> list[str]:
    out: list[str] = []
    for name, lost in (keyed := _keys_lost(b, cell)).items():
        if lost:
            said = ", ".join(truncate(k, ANSWER_LABEL_STEM) + v for k, v in [*lost.items()][:ANSWER_TALLY_ROWS])
            more = f" (+{len(lost) - ANSWER_TALLY_ROWS} more)" if len(lost) > ANSWER_TALLY_ROWS else ""
            out.append(f"{f'{name} ' if len(keyed) > 1 else ''}missed: {said}{more}")
    return out


@view_fact
def _lost_fields(b: PotterView) -> list[str]:
    """The keys the misses lost, most often first."""
    lost = Counter(k for r in _misses(b) for keys in _keys_lost(b, r).values() for k in keys)
    return [k for k, _ in lost.most_common(ANSWER_FIELDS_SHOWN)]


def _fields_said(b: PotterView, text: str, cap: int) -> str:
    """Of an object *text*, the fields the misses lost, *cap* characters shared; empty where they lost none."""
    fields = _lost_fields(b)
    each = cap // max(1, len(fields))
    return ", ".join(f"{k}={truncate(v, each)}" for k, v in spelled_fields(text, fields).items())


def _answered(b: PotterView, r: GradedCell, cap: int) -> str:
    return f"answered: {_fields_said(b, r.facts.predicted, cap) or _answer_read(r, cap)}"


def _outcome(b: PotterView, r: GradedCell, cap: int, reason: int = JUDGE_REASON_CAP) -> list[str]:
    """What decides a row beside its question, an answer and its truth *cap* characters each, which the fields of an
    object share; a verifier's row has no true answer, and its reply's length is measured, a whole run's aside."""
    facts, missed = r.facts, not b.parent_rows.hit(r)
    if facts.verifier_graded:
        pd, reply = facts.pipeline, facts.predicted.strip()
        spent = [f"{len(pd.turns)} turns"] if pd.turns else []
        spent += [] if pd.used is None else [f"{pd.used.total / 1000:.0f}k tokens"]
        measured = reply and inner_facts_of(pd) is None
        length = f"{len(reply)} characters, {len(reply.split())} words" if measured else ""
        account = [length, truncate(pd.outcome_note or "", MISS_NOTE_CAP), ", ".join(spent)]
        out = [f"score {r.grade.parts.get(b.parent_rows.part('fitness'))}", *_keys_missed(b, r), *filter(None, account)]
    else:
        out = [_answered(b, r, cap)] if missed else []
        true = _fields_said(b, facts.ground_truth, cap) or truncate(facts.ground_truth, cap)
        out += [f"true: {true}", *_keys_missed(b, r)]
        out += truth_ranks(facts, b.pipeline_schema) if missed else []
    if missed and (readings := grader_readings(r)):
        name, label, why = readings[0]
        out.append(f"JUDGE ({name}): {label} — {truncate(why, reason)}")
    if missed and ran_to_output_ceiling(facts):
        out.append("RAN TO THE OUTPUT CEILING: the reply hit its token limit before it finished")
    return out


@view_fact
def _ordered_misses(b: PotterView) -> list[tuple[float | None, GradedCell]]:
    """Easiest first on the cycle's ruler; a miss the ruler does not carry trails, unordered."""
    ruler = b.ruler.delta_ruler
    scored = [(None if ruler is None else ruler.delta.get(r.key), r) for r in _misses(b)]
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
    return not _no_labels(b) and not b.closed_set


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
    """As many as the panel holds, each at its longest; where the ruler has an order the rows keep it, tied and
    uncarried ones after."""
    ordered = _ordered_misses(b)
    tied = _tied_deltas(ordered)
    if not (rows := _clustered_misses(b)):
        extent = _extent_can_miss(b)
        near = [(d, r) for d, r in ordered if extent and _span_near_miss(r)]
        near_keys = {r.key for _, r in near}
        rest = [(d, r) for d, r in ordered if r.key not in near_keys]
        rows = [*near, *sorted(rest, key=lambda dr: (dr[0] is None, dr[0] in tied))]
    said = [(r, _miss_row(b, r, delta, tied)) for delta, r in rows]
    return _shared_room(said, _kept_texts(b))[0] if _no_labels(b) else _held(MISS_PANEL_CHARS, said)


@view_fact
def _kept_texts(b: PotterView) -> list[tuple[GradedCell, Item]]:
    """The parent's replies a checker counted right, each with its text."""
    at = b.ruler.position_of
    kept = (r for r in b.parent_rows if b.parent_rows.hit(r) and r.facts.predicted.strip())
    return [
        (r, Item(UntrustedText(f"  [{sample_tag(at[r.key])}] {_row_line(b, r)}{_text_said(r)}"), row=at[r.key]))
        for r in kept
    ]


def _text_said(r: GradedCell) -> str:
    return f"\n    it wrote: {_edges_at_line(r.facts.predicted, TRANSCRIPT_TEXT_MAX)}"


def _shared_room(
    missed: list[tuple[GradedCell, Item]], right: list[tuple[GradedCell, Item]]
) -> tuple[list[tuple[GradedCell, Item]], list[tuple[GradedCell, Item]]]:
    """Both sides in `PARENT_ROWS_CHARS`, each owed half of it and given what the other leaves."""
    most = [sum(len(item.text) for _, item in side) for side in (missed, right)]
    for_missed, for_right = (PARENT_ROWS_CHARS - min(other, PARENT_ROWS_CHARS // 2) for other in reversed(most))
    return _held(for_missed, missed), _held(for_right, right)


def _held[T](chars: int, rows: Iterable[tuple[T, Item]]) -> list[tuple[T, Item]]:
    """The first of *rows* that *chars* hold, each whole."""
    shown: list[tuple[T, Item]] = []
    for r, item in rows:
        if (chars := chars - len(item.text)) < 0:
            break
        shown.append((r, item))
    return shown


def _row_line(b: PotterView, r: GradedCell, cap: int = ROW_TEXT_CAP) -> str:
    return " | ".join([" ".join(_query_excerpt(b, r, cap).split()), *_outcome(b, r, cap)])


@view_fact
def _row_lines(b: PotterView) -> list[tuple[GradedCell, Item]]:
    """Misses first, each question and answer cut to what the rows leave it of `PARENT_ROWS_CHARS`; at `ROW_TEXT_MIN`
    the missed and the right rows share the room."""
    at, cap = b.ruler.position_of, ROW_TEXT_CAP
    sides = (_misses(b), [r for r in b.parent_rows if b.parent_rows.hit(r)])
    while True:
        missed, right = (
            [
                (r, Item(UntrustedText(f"  [{sample_tag(at[r.key])}] {_row_line(b, r, cap)}"), row=at[r.key]))
                for r in side
            ]
            for side in sides
        )
        if sum(len(item.text) for _, item in (*missed, *right)) <= PARENT_ROWS_CHARS or cap == ROW_TEXT_MIN:
            break
        cap = max(ROW_TEXT_MIN, cap * 4 // 5)
    for_missed, for_right = _shared_room(missed, right)
    return [*for_missed, *for_right]


@view_fact
def _question_lines(b: PotterView) -> list[tuple[str, Item]]:
    """Every row the writer may read whole, by key: the parent's misses, those set aside for it, then every other the
    line raced; as many as `QUESTIONS_CHARS` holds."""
    at, shared, missed = b.ruler.position_of, _shared_opening(b), {r.key: r for r in _misses(b)}
    raced = (cell for rr in b.lineage.rounds for sheet in rr.held_rows.cells.values() for cell in sheet)
    asked = {
        **{key: (at[key], r.facts.query, r.facts.ground_truth) for key, r in missed.items()},
        **{s.key: (s.id, s.query, s.ground_truth or "") for s in b.target.shown},
    }
    for cell in raced:
        asked.setdefault(cell.key, (at[cell.key], cell.facts.query, cell.facts.ground_truth))

    def line(key: str, position: int, query: str, truth: str) -> str:
        text = _one_block(query)
        own = f"{SHARED_OPENING_MARK} {text.removeprefix(shared)}" if shared and text.startswith(shared) else text
        said = f"[{sample_tag(position)}] {' '.join(truncate(own, QUESTION_MAX).split())} => {' '.join(truth.split())}"
        if (r := missed.get(key)) is None:
            return said
        wrong = [_answered(b, r, ROW_TEXT_CAP), *_keys_missed(b, r), *truth_ranks(r.facts, b.pipeline_schema)]
        return f"{said} | the current prompt {' | '.join(' '.join(w.split()) for w in wrong)}"

    return _held(QUESTIONS_CHARS, ((key, Item(UntrustedText(line(key, *row)))) for key, row in asked.items()))


def _r_training_questions(b: PotterView) -> list[Item]:
    """One line a row: a rule is read off all of them, so none is a sample of the rest."""
    if _no_labels(b) or not (lines := _question_lines(b)):
        return []
    texts = [item.text for _, item in lines]
    header = (
        f"TRAINING QUESTIONS ({len(texts)}, one a line: question => right answer, and what the current prompt answered "
        "where it was wrong; where it says nothing the prompt was right or never asked):"
    )
    said = [*trusted(header), *_opening_said(b, texts, QUESTION_MAX), Item(UntrustedText("\n".join(texts)))]
    return [*said, *_errored_note(b)]


def _r_parent_rows(b: PotterView) -> list[Item]:
    """The parent's answers beside the true ones, over the rows it misses and the rows it gets right: a rule read off
    the first is tested on both. A verifier's rows hold no true answer, so their misses are read by their runs."""
    if _no_labels(b):
        return [*_r_sample_transcripts(b), *_r_failing_samples(b)]
    hit = b.parent_rows.hit
    missed, right = ([item for r, item in _row_lines(b) if hit(r) is won] for won in (False, True))

    def counted(shown: list[Item], of: int) -> str:
        return f"{of}" if len(shown) == of else f"{of}, {len(shown)} shown"

    return [
        *_opening_said(b, (item.text for item in (*missed, *right))),
        *trusted(f"EVERY ROW {_parent_name(b).upper()} MISSES ({counted(missed, len(_misses(b)))}):"),
        *missed,
        *trusted(
            f"EVERY ROW IT GETS RIGHT ({counted(right, sum(map(hit, b.parent_rows)))}; no cluster lists one, but a "
            "cluster's claim must hold on them too):"
        ),
        *right,
        *_errored_note(b),
    ]


_NOTES_ASK = """

notes: write it FIRST, before any cluster, as long as the rows need, up to about 900 words. Group the rows shown by their true
answer. For each group find what its inputs share that the rows of the other groups lack: a word, a kind of thing, a place, an amount,
a count, a time, a date, or two of them together. Write each as `condition -> answer`, with the number that separates the rows where it
is a number, and test it on every row shown: name each row that contradicts it by its [#id], then narrow it, split it or give it an
exception. The clusters, and the change, are then written from the conditions that stood."""


def critique_working(b: PotterView) -> tuple[int, dict[str, str]]:
    """The most characters of `notes` the critique is asked for, and the two slots of its template that ask: empty at 0,
    as for rows a verifier graded, which hold no true answer to group by."""
    chars = 0 if _no_labels(b) else b.ctx.knobs(L1CritiqueKnobs).notes_chars
    asks = {
        "critique_notes": _NOTES_ASK,
        "critique_notes_key": '"notes": "<your working, condition by condition>",\n  ',
    }
    return chars, {slot: ask if chars else "" for slot, ask in asks.items()}


def writer_asks(b: PotterView) -> WriterAsks:
    checked, runs = _no_labels(b), any(inner_facts_of(r.facts.pipeline) is not None for r in b.parent_rows)
    origin, questions = b.lineage.origin, 0 if checked else len(_question_lines(b))
    start = "taken over" if any(edit.by_run for edit in origin.lineage.variations) else "first"
    standing = start if b.lineage.parent.id == origin.id else "later"
    words = writer_words(runs=runs, checked=checked, standing=standing, questions=questions)
    if (turn := b.written_node) is None:
        return WriterAsks(words.situation, words.find, write="", settings=MOVE_ASK)
    sets = shows(b.panels, Shown.PARAMS) and bool(param_offers(b.pipeline_schema))
    shots = shows(b.panels, Shown.SHOTS) and b.offers_shots
    settings = (SETTINGS_ASK if sets or shots else "") + (SHOTS_ASK if shots else "")
    fields, most = b.lineage.parent.prompt(turn.name).fields, b.generate.length_budget
    # Two thirds of `length_budget` is asked, since a text runs past what it is asked and one past the budget is
    # refused unmeasured, either way: so the rewrite of a longer text has a least length too.
    opened = b.open_elements(turn)
    now, asked = sum(len(fields.get(f, "")) for f in opened), most * 2 // 3
    length = f"At most {max(asked, now)} characters in all."
    if now > most:
        length = f"Between {now - asked} and {now + asked} characters in all."
    write = elements_ask(
        words,
        standing=standing,
        opened=opened,
        added=[f for f in opened if f not in turn.prompt_fields],
        adds=turn.adds_elements,
        length=length,
    )
    return WriterAsks(words.situation, words.find, write, settings)


def _miss_row(b: PotterView, r: GradedCell, delta: float | None, tied: frozenset[float]) -> Item:
    at, said = b.ruler.position_of[r.key], _run_said(b, r)
    head = f"  [{sample_tag(at)}] " + ("δ=?" if delta is None else ("δ=tied" if delta in tied else f"δ={delta:+.2f}"))
    step = "" if said is None else f" | last step: {tail(said.text, MISS_STEP_CAP)}"
    if r.facts.verifier_graded and r.facts.predicted.strip():
        step = _text_said(r)
    # A row whose transcript the call shows says nothing twice.
    return Item(
        UntrustedText(f"{head} | {_row_line(b, r)}{step}"),
        row=at,
        short=UntrustedText(f"{head} | its query and run: SAMPLE TRANSCRIPTS"),
    )


def _r_failing_samples(b: PotterView) -> list[Item]:
    """Beside the training questions, which say each miss, a checker's rows alone: with each reply its score, the
    checks it missed and its measured length, the replies counted right after them."""
    if not (checked := _no_labels(b)) and "training_questions" in b.panels:
        return []
    right = _shared_room(_shown_misses(b), _kept_texts(b))[1] if checked else []
    kept = [*trusted("TEXTS COUNTED RIGHT, to hold the others against:"), *(i for _, i in right)] if right else []
    rows = _misses(b)
    errored = _errored(b)
    if not rows:
        if kept or not errored:
            return [*kept, *(_errored_note(b) if kept else ())]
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
    out += _opening_said(b, (_query_excerpt(b, r, ROW_TEXT_CAP) for r in rows))
    # One row per miss, never a tally by label: a cluster is a MECHANISM, and only a row whole can show one.
    return [*out, *(item for _, item in shown), *kept, *_errored_note(b)]


def _errored_note(b: PotterView) -> list[Item]:
    if not (errored := _errored(b)):
        return []
    return trusted(
        f"({unit_count(len(errored), b.target.measured_unit)} further errored before answering — not misses, and "
        "not reachable by a prompt edit; the measurement never happened there.)"
    )


@dataclass(frozen=True)
class _Edit:
    round: Round
    key: ArmKey
    candidate: Concluded
    made_from: str
    # Each locus it holds otherwise than its parent, as `node.key`, a setting with both its values.
    moved: str
    # Its round is one of `PotterView.dropped`.
    dropped: bool

    @property
    def mechanism(self) -> str:
        """L1's `<change>` line, filed as the child's `changes_description`; an arm no L1 wrote has none."""
        return self.candidate.changes_description or "no change stated"

    @property
    def name(self) -> str:
        named = f"{self.candidate.label}{' (off the line)' if self.dropped else ''}"
        return f"{named} from {self.made_from}" if self.made_from else named

    @property
    def against(self) -> str:
        """The arm its round read it against: the adopted pick, which its maker need not be."""
        member = None if self.reading is None else self.reading.a
        return "the adopted" if member is None else member.label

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


def _moved(cand: Concluded, held: Mapping[str, OptSearchPoint]) -> str:
    if not (parents := cand.individual.lineage.parent_ids) or (parent := held.get(parents[0])) is None:
        return ""
    return ", ".join(truncate(moved_text(c), MOVE_CAP) for c in changes(cand.individual, parent))


@view_fact
def tried_edits(b: PotterView) -> list[_Edit]:
    """Windowed on rounds that EDITED, those a rebase dropped where they were run, before the line's own past its cut: an
    arm refused before a cell tested no idea, and its refusal is `l1_failures`' to tell."""
    rounds, dropped = b.lineage.rounds, b.dropped
    cut = min((rr.round for rr in dropped), default=0)
    ran = [
        *((rr, False) for rr in rounds if rr.round < cut),
        *((rr, True) for rr in dropped),
        *((rr, False) for rr in rounds if rr.round >= cut),
    ]
    named = {False: walked_labels(rounds), True: walked_labels([*rounds, *dropped])}
    held = {arm.individual.id: arm.individual for rr in (*rounds, *dropped) for arm in rr.arms.values()}
    by_round = [
        [
            _Edit(rr, key, cand, _made_from(cand, named[off]), _moved(cand, held), off)
            for key, cand in rr.proposed.items()
            if isinstance(cand, Cut | Measured)
            and not cand.invalid
            and cand.individual.id not in cand.individual.lineage.parent_ids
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


@view_fact
def _repeatedly_lost(b: PotterView) -> list[tuple[str, _Loss]]:
    """The cells edits lost against the arm their round read them against, which a line that moved uncrowned has left:
    one the parent misses is a miss, never a hit to keep."""
    missed = {r.key for r in _misses(b)}
    cells: dict[str, _Loss] = {}
    for edit in (e for e in tried_edits(b) if not e.dropped):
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


def _r_mutation_memory(b: PotterView) -> list[Item]:
    # This cycle alone under either purpose; an arm's own search is what is compared.
    items: list[Item] = []
    if lost := _repeatedly_lost(b):
        by_hit: dict[str, list[str]] = {}
        for key, c in lost:
            by_hit.setdefault(c.hit, []).append(f"{sample_tag(b.ruler.position_of[key])} in {c.lost} of {c.tried}")
        cells = "; ".join(f"{hit} hit {' · '.join(rows)}" for hit, rows in by_hit.items())
        items += trusted(f"CELLS EDITS KEEP MISSING: {cells} edits")
    if edits := tried_edits(b)[::-1]:
        fork = "; an arm off the line ran on a branch a fork left, and its reading stands" if b.dropped else ""
        items += trusted(
            f"ALREADY TRIED (the last {MEMORY_ROUND_CAP} rounds that ran one, newest first — each edit by the arm it was made from, what its "
            "round's election did with it, its score against the arm that round read it against, what it "
            f"moved and the change its writer states, the arm that led with the cells it gained and lost{fork}):"
        )
    for edit in edits:
        older = edit.round is not edits[0].round
        mechanism = truncate(edit.mechanism, OLDER_MECHANISM_CAP) if older else edit.mechanism
        mechanism = f"moved {edit.moved} · {mechanism}" if edit.moved else mechanism
        items.append(Item(UntrustedText(f"  r{edit.round.round} {edit.name} {_edit_outcome(b, edit, mechanism)}")))
    return items


def _edit_outcome(b: PotterView, edit: _Edit, mechanism: str) -> str:
    cand, pair = edit.candidate, edit.reading
    if isinstance(cand, Cut) and not edit.led:
        # The cells a stop kept are the ones that stopped it, so no score is said of them.
        return f"{cand.kind} short of its set · {mechanism}"
    if not isinstance(pair, ReadPair):
        return f"{edit.verdict}, unread against {edit.against} · {mechanism}"
    lift = pair.headline
    ran = unit_count(pair.coverage.scored, b.target.measured_unit)
    scored = f"{lift.against(edit.against)} on {ran} both ran, {lift.flips.gained} won, {lift.flips.lost} lost"
    scored += edit.round.election.tie(edit.key, edit.round.arms)
    delta = edit.flipped() if edit.led else FlippedCells[str]([], [], [])
    position_of = b.ruler.position_of
    told = [("gained", [position_of[key] for key in delta.gained]), ("lost", [position_of[key] for key in delta.lost])]
    cells = "".join(f" · {verb} {', '.join(map(sample_tag, rows))}" for verb, rows in told if rows)
    return f"{edit.verdict}: {scored} · {mechanism}{cells}"


def _r_measurand(b: PotterView) -> list[Item]:
    if (fold := b.latest.fold) is None or (level := fold.role("fitness")) is None:
        return []
    crowning = crown_said(b.ctx.knobs(ElectionKnobs).crown)
    theta = ""
    if isinstance(a := b.parent_ability, AbilityReading):
        theta = (
            f"; the parent's θ {a.theta:+.3f} ±{a.se:.3f} ({a.scale(named=False)} — each "
            f"{b.target.measured_unit}'s latest cell of the parent itself)"
        )
    words = {"latency": "in time", "cost": "in price"}
    kept = " and ".join(words[channel] for channel in b.bounds.goal.limits)
    crowning += f", counting right answers{f' {kept}' if kept else ''}, {b.bounds.goal.next_said}"
    said = level_said(fold.graded_parts.fitness, level)
    return trusted(f"ELECTION — a round is won {crowning}{theta}. Round {said}.")


def detectable_rows(b: PotterView) -> int | None:
    """How many more of the next round's rows than the parent an edit must win to separate from it at
    the selector's admission and 80% power, the next draw taken as hard as the last; ``None`` with no parent θ
    (`confounds` says why), no informative row or no admission."""
    a = read if isinstance(read := b.parent_ability, AbilityReading) else None
    keys = b.latest_sample_keys
    admission = b.bounds.admission
    ruler = None if b.ruler.delta_ruler is None else b.ruler.delta_ruler.entries()
    info = 0.0 if a is None else expected_information(a.theta, keys, ruler)
    if a is None or info <= 0.0 or admission is None:
        return None
    drawn = b.bounds.round_cells / len(keys)
    # Each side answers the round's rows once: the contrast carries both arms' error.
    move = detectable(math.sqrt(2.0 / (info * drawn)), admission)
    return max(1, round(expected_score_gain(a.theta, move, keys, ruler) * drawn))


def _r_detectable_move(b: PotterView) -> list[Item]:
    if (rows := detectable_rows(b)) is None:
        return []
    return trusted(
        f"DETECTABLE MOVE — an edit must win ≈{rows} more of the next round's "
        f"{unit_count(b.bounds.round_cells, b.target.measured_unit)} than the parent to separate from it "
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
            return f" The parent's {units} span {a.round_span:.2f} logits on a ruler spanning {a.ruler_span:.2f}."
        case ThetaCaveat.UNMEASURED_DELTA:
            return f" {a.unlinked} of the parent's {units} carry no difficulty."
        case ThetaCaveat.PRIOR_PINNED if a.pinned_share is not None:
            return f" {a.pinned_share:.0%} of the parent's {units} got the default."
        case _:
            return ""


def _r_confounds(b: PotterView) -> list[Item]:
    rows: list[str] = []
    if (a := b.parent_ability) is not None and a.caveat is not None:
        info = THETA_CAVEAT_INFO[a.caveat]
        measure = _caveat_measure(a, unit_plural(b.target.measured_unit))
        rows.append(f"{info.label} — {info.detail}{measure}")
    if b.prev_sample_keys and not (b.latest_sample_keys & b.prev_sample_keys):
        rows.append(
            f"SUBSET MOVED WHOLE — the last round shares no {b.target.measured_unit} with the one before it, "
            "so the two rounds' raw rates are two different exams."
        )
    if not rows:
        return []
    return trusted(
        "LIVE CAVEATS — states where the numbers above are not what they look like:\n"
        + "\n".join(f"  {r}" for r in rows)
    )


def _r_budget_state(b: PotterView) -> list[Item]:
    rounds, cap = b.bounds.budget_rounds(), b.bounds.spend_cap_usd()
    parts = [f"ROUND {b.round_num}" + (f" of {rounds}" if rounds else "")]
    if cap:
        parts.append(f"{usd_text(b.bounds.spend_used_usd())} of {usd_text(cap)} spent or set aside for the final check")
    return trusted(" · ".join(parts))
