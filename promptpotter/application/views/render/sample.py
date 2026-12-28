from promptpotter.application.views.render.primitives import DIM, RESET, YELLOW, _step_tag
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.dashboard_rows import sample_status
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.l4.inner_facts import series_reason_head
from promptpotter.domain.l4.proxies import inner_facts_of, outer_proxies_of
from promptpotter.domain.paired_reading import level_text
from promptpotter.domain.results_health import is_deprecated
from promptpotter.domain.scoring import Grade, GradedCell, graded_answer


def _ellide(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def _append_annotation(line: str, indent: str, color: str, emoji: str, text: str) -> str:
    return line + f"\n{indent}{color}{emoji} {text}{RESET}"


def _one_line(text: str) -> str:
    return " ".join(text.split())


def _miss_tag(grade: Grade) -> str:
    gt_rank = grade.reading("ground_truth_rank")
    n_cand = grade.reading("n_candidates") or 0
    if gt_rank is not None:
        return f"MISS {gt_rank}/{n_cand}"
    return f"MISS --/{n_cand}" if n_cand else "MISS"


def fmt_query_result(
    position: int, cell: GradedCell, evaluator: Evaluator, *, prefix: str = "", display_tags: dict[str, str]
) -> str:
    facts, grade = cell.facts, cell.grade
    cached = facts.cached
    # One line is the CONTRACT: a multi-line answer splits the row of every one-line readout.
    pred = _ellide(_one_line(graded_answer(facts, grade) or ""), 30)
    gt = _ellide(facts.ground_truth.strip(), 30)
    q = _ellide(facts.query.replace("\n", " ").strip(), 15)
    pd = facts.pipeline
    step = _step_tag(facts.pipeline.terminal_node, display_tags)

    tt = facts.shown_s

    status = sample_status(cell, evaluator.graded_parts)
    if status == "ERR":
        tag: str = status
    elif is_deprecated(facts):
        tag = "DEPR"
    elif status == "MISS":
        tag = _miss_tag(grade)
    else:
        tag = status

    cache_marker = "\U0001f4d6" if cached else ""

    single_node = len(display_tags) == 1
    tok_col = ""
    if pd.step_tokens:
        groups = []
        for node_name, usage in pd.step_tokens.items():
            io_seg = "" if usage.used is None else f"io={usage.tokens.input}/{usage.tokens.output}"
            if io_seg and (badge := usage.tokens.prefix(replayed=cached).badge):
                io_seg += f" {badge}"
            if single_node:
                groups.append(io_seg)
            else:
                tag_name = display_tags.get(node_name, node_name[:4])
                groups.append(f"[{tag_name}] {io_seg}".rstrip())
        tok_col = " ".join(["", *filter(None, groups)])

    step = "" if (single_node and not cached) else f"{step}{cache_marker}"

    indent = prefix if prefix else ""

    time_col = f"{tt:5.1f}s" if tt is not None else "     "
    sid_col = sample_tag(position)
    step_block = f" {step}" if step else ""
    if status == "ERR":
        err = facts.error or "pipeline error"
        return f"{indent}{time_col} {sid_col} {tag}{step_block}{tok_col} {err[:40]!r} gt:{gt!r} q:{q!r}"

    # An L4 outer sample never reaches the HIT threshold and its ground truth is a placeholder.
    # The connector's report rides the ledger, so a live tape and its replay read one line.
    if (scored := outer_proxies_of(pd)) is not None and (inner := inner_facts_of(pd)) is not None:
        fitness, unit = evaluator.part("fitness"), evaluator.role("fitness").unit
        fit_col = f" fit {level_text(cell.value(fitness), unit)}" if cell.scored(fitness) else ""
        lift = inner.mean_round_delta
        delta_col = " θ Δ —" if lift is None else f" θ Δ {lift:+.3f} logits"
        held, se = scored.held_out_lift, scored.held_out_lift_se
        band = "" if se is None else f" ±{se * 100:.1f}"
        lift_col = "floored" if held is None else f"held-out lift {held * 100:+.1f}{band} pts"
        line = f"{indent}{time_col} {sid_col} {lift_col}{delta_col}{fit_col}{step_block}{tok_col} q:{q!r}"
        if inner.series_reason is None:
            return line
        return _append_annotation(
            line, " " * len(indent) or "      ", DIM, "Δ", f"withheld: {series_reason_head(inner.series_reason)}"
        )

    # A verifier-graded cell has no label: `predicted` is the `NO_RESULT` sentinel.
    if facts.verifier_graded:
        return f"{indent}{time_col} {sid_col} {tag}{step_block}{tok_col} q:{q!r}"

    line = f"{indent}{time_col} {sid_col} {tag}{step_block}{tok_col} -> {pred!r} gt:{gt!r} q:{q!r}"

    _ann_indent = " " * len(indent) if indent else "      "

    for w in pd.diagnostics.warnings:
        msg = w.message or w.code or w.step or "warning"
        line += f"\n{_ann_indent}{YELLOW}⚠ {w.step}: {msg}{RESET}"

    return line
