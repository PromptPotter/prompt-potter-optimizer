from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence
from typing import Any

from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.origin_panel import LineRate, OverlapReading, overlap_line, triggered_rates
from promptpotter.domain.paired_reading import (
    Coverage,
    level_text,
    lift_text,
)
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.said import Said, pins
from promptpotter.shared.terminal_text import strip_terminal


def said_text(row: Said) -> str:
    """A served row as one terminal line: every part it carries, worded as served."""
    text = row.label if row.value is None else f"{row.label} {row.value}"
    text = text if row.sub is None else f"{text} ({row.sub})"
    return text if row.detail is None else f"{text} — {row.detail}"


def said_line(row: Said) -> str:
    """A served row as one indented readout line, loud where its tone pins."""
    return f"  {YELLOW if pins(row.tone) else DIM}{said_text(row)}{RESET}"


def fmt_coverage(coverage: Coverage) -> str:
    """Dropped cells by cause: an ungraded one is the formula's to fix, an errored one the backend's."""
    dropped = ", ".join(
        f"{n} {cause}"
        for n, cause in (
            (coverage.excluded_unscored, "ungraded"),
            (coverage.excluded_faulted, "errored"),
        )
        if n
    )
    return f"{coverage.scored} shared" + (f" ({dropped} dropped)" if dropped else "")


def overlap_series(overlap: OverlapReading) -> str:
    line = overlap_line(overlap)
    if not line:
        return ""
    triggered = triggered_rates(overlap)

    def rate(m: LineRate) -> str:
        return f"{m.arm.label} {level_text(m.rate, m.unit)} (n={m.n})"

    lead = overlap.lead
    readings = (*overlap.earlier, lead, *(t.reading for t in overlap.triggered))
    bought = sum(
        member.bought
        for member in (lead.a, *(reading.b for reading in readings))
        if member is not None
    )
    paid = f", +{bought} measured" if bought else ""
    arms = "  →  ".join(map(rate, line))
    side = f"  ·  triggered: {', '.join(map(rate, triggered))}" if triggered else ""
    return f"origin panel of {len(overlap.positions)}{paid}: {arms}{side}"


def fmt_field_accuracy(shares: dict[str, float]) -> str:
    return "fields: " + " · ".join(f"{name} {share:.0%}" for name, share in shares.items())


def fmt_pvalue(p: float | None) -> str:
    if p is None:
        return "—"
    if p < 0.001:
        return "p<0.001 ***"
    if p < 0.01:
        return f"p={p:.3f} **"
    if p < 0.05:
        return f"p={p:.2f} *"
    return f"p={p:.2f} (ns)"


def _visible_len(text: str) -> int:
    return len(strip_terminal(text))


def _truncate_visible(text: str, max_visible: int) -> str:
    if max_visible <= 0:
        return ""
    out: list[str] = []
    visible = 0
    saw_ansi = False
    i = 0
    n = len(text)
    while i < n and visible < max_visible:
        if text[i] == "\033" and i + 1 < n and text[i + 1] == "[":
            j = text.find("m", i + 2)
            if j != -1:
                out.append(text[i : j + 1])
                saw_ansi = True
                i = j + 1
                continue
        out.append(text[i])
        visible += 1
        i += 1
    if saw_ansi:
        out.append("\033[0m")
    return "".join(out)


RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"

BOX_WIDTH = 70
NODE_FRAME_WIDTH = 74
_W = BOX_WIDTH
_NW = NODE_FRAME_WIDTH


def _h_rule_labeled(
    lc: str,
    rc: str,
    label: str = "",
    label_right: str = "",
    *,
    width: int = _W,
    fill: str = "─",
) -> str:
    inner = width - 4
    left = f" {label} " if label else ""
    right = f" {label_right} " if label_right else ""
    pad = inner - _visible_len(left) - _visible_len(right)
    return f"{lc}{fill}{left}{fill * max(pad, 1)}{right}{fill}{rc}"


def _h_rule(lc: str, rc: str, *, width: int = _W, fill: str = "─") -> str:
    return f"{lc}{fill * (width - 2)}{rc}"


def _h_text(lw: str, rw: str, text: str, *, width: int = _W) -> str:
    inner = width - 4
    vis = _visible_len(text)
    if vis > inner:
        text = _truncate_visible(text, inner - 1) + "…"
        vis = inner
    pad = inner - vis
    return f"{lw}  {text}{' ' * pad}{rw}"


def _box_top(label: str = "", label_right: str = "", *, width: int = _W) -> str:
    return _h_rule_labeled("┌", "┐", label, label_right, width=width)


def _box_bottom(width: int = _W) -> str:
    return _h_rule("└", "┘", width=width)


def _box_bottom_info(text: str, width: int = _W) -> str:
    return _h_rule_labeled("└", "┘", text, width=width)


def _box_line(text: str, width: int = _W) -> str:
    return _h_text("│", "│", text, width=width)


def _table(columns: Sequence[tuple[str, str]], rows: Iterable[Sequence[object]]) -> list[str]:
    """A header and its rows, each cell laid out by its column's format spec."""

    def line(cells: Sequence[object]) -> str:
        return "".join(format(c, spec) for c, (_, spec) in zip(cells, columns, strict=True))

    return [line([head for head, _ in columns]), *map(line, rows)]


def _node_top(label: str, label_right: str = "", width: int = _NW) -> str:
    return _h_rule_labeled("├", "┤", label, label_right, width=width)


def _node_bottom(width: int = _NW) -> str:
    return _h_rule("├", "┤", width=width)


def _node_line(text: str) -> str:
    return f"│  {text}"


def _node_block(label: str, *lines: str, label_right: str = "") -> str:
    parts = [_node_top(label, label_right)]
    parts.extend(_node_line(line) for line in lines)
    parts.append(_node_bottom())
    return "\n".join(parts)


def _dbox_block(title: str, *lines: str) -> str:
    def line(text: str) -> str:
        return _h_text("║", "║", text, width=_W)

    parts = [_h_rule("╔", "╗", width=_W, fill="═"), line(title)]
    parts.append(_h_rule("╠", "╣", width=_W, fill="═"))
    parts.extend(line(t) for t in lines)
    parts.append(_h_rule("╚", "╝", width=_W, fill="═"))
    return "\n".join(parts)


def _round_rule(label: str, label_right: str = "", width: int = _NW) -> str:
    rule = "━" * width
    inner = f"  {label}"
    if label_right:
        pad = width - len(inner) - len(label_right) - 2
        inner = f"{inner}{' ' * max(pad, 2)}{label_right}"
    return f"{rule}\n{inner}\n{rule}"


def _scoreboard(ranked: Sequence[ArmReading]) -> str:
    """In the round's own rank; Δ is blank where a row has no matched floor."""
    if not ranked:
        return ""
    rows = []
    for i, s in enumerate(ranked, 1):
        fitness = None if s.own is None else s.own.fitness
        composite = None if s.own is None else s.own.composite
        lift = s.vs_reference.on_whole_set if s.vs_reference else None
        count = s.samples.count
        rows.append(
            [
                i,
                s.arm.label[:8],
                s.samples.scored or 0 if count is None else count.value,
                "—" if fitness is None else fitness.point,
                (None if fitness is None else fitness.band) or "—",
                level_text(None if composite is None else composite.value, "score"),
                "---" if lift is None else lift_text(lift.estimate.value, lift.measurand.unit),
                f"  {YELLOW}({s.end}){RESET}"
                if s.state == "cut"
                else f"  {GREEN}{BOLD}*{RESET}"
                if s.election.selected
                else "",
            ]
        )
    w, spec = 96, [("#", "<4"), ("Label", "<8"), ("Cells", ">7"), ("Fitness", ">11")]
    spec += [("95% CI", ">19"), ("Composite", ">12"), ("Delta", ">15"), ("", "")]
    lines = [f"  {_box_line(line, width=w)}" for line in _table(spec, rows)]
    return "\n".join([f"  {_box_top('SCOREBOARD', width=w)}", *lines, f"  {_box_bottom(width=w)}"])


# `ai` marks a node that OWNS a model (`is_llm`); an optimizer node owns none.
_KIND_TAGS: dict[NodeKind, str] = {
    NodeKind.RETRIEVER: "retr",
    NodeKind.TOOL: "tool",
    NodeKind.CACHE: "cach",
}


def display_tags(schema: PipelineSchema) -> dict[str, str]:
    base_tags: list[tuple[str, str]] = [
        # An UNDECLARED node has no kind to read a tag off, so it falls to its own initials.
        (
            n.name,
            "ai" if n.is_llm else (_KIND_TAGS.get(n.kind) if n.kind else None) or n.name[:4],
        )
        for n in schema.running_nodes
    ]
    tag_counts = Counter(tag for _, tag in base_tags)
    tag_seq: dict[str, int] = {}
    result: dict[str, str] = {}
    for name, tag in base_tags:
        if tag_counts[tag] > 1:
            tag_seq[tag] = tag_seq.get(tag, 0) + 1
            result[name] = f"{tag}_{tag_seq[tag]}"
        else:
            result[name] = tag
    return result


def _step_tag(step_name: str | None, tags: dict[str, str]) -> str:
    if step_name is None:
        return ""
    return f"[{tags.get(step_name, step_name[:4])}]"


def render_pipeline_overlay(
    pipeline_params: PipelineParams | None,
    pipeline_schema: PipelineSchema | None = None,
) -> str:
    """A node absent from the schema shows every pair, not only its ``param_keys``."""
    if not pipeline_params:
        return ""

    node_entries: list[tuple[str, dict[str, Any]]] = []
    for key, val in pipeline_params.laid_nodes.items():
        tunable: dict[str, Any] = {}
        if pipeline_schema:
            node = pipeline_schema.get_node(key)
            if node:
                tunable = {k: v for k, v in val.items() if k in node.param_keys}
        if not tunable:
            tunable = val
        if tunable:
            node_entries.append((key, tunable))

    if not node_entries:
        return ""

    rule = "─" * 60
    parts = [
        "  Copy-paste pipeline_overlay:",
        f"  {rule}",
        '  "pipeline_overlay": {',
    ]
    for node_name, params in node_entries:
        parts.append(f'      "{node_name}": {{')
        for param, val in params.items():
            parts.append(f'          "{param}": {val!r},')
        parts.append("      },")
    parts.append("  }")
    parts.append(f"  {rule}")
    return "\n".join(parts)
