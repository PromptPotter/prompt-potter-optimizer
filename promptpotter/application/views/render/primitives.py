import json
from collections import Counter
from collections.abc import Iterable, Sequence
from enum import Enum
from typing import Any, cast, get_args, get_origin

from pydantic import BaseModel

from promptpotter.domain.arm_reading import ArmReading, level_said
from promptpotter.domain.fitness_fold import ArmFold
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.origin_panel import LineRate, OverlapReading, overlap_line, triggered_rates
from promptpotter.domain.paired_reading import (
    READING_STATE_INFO,
    Coverage,
    Estimate,
    PairedReading,
    level_text,
    lift_text,
)
from promptpotter.domain.phase_acts import CellFormula
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import NodeKind, PipelineSchema
from promptpotter.domain.said import Said, pins, said_text
from promptpotter.domain.scoring import EvaluatorFacts, GradedParts, SeriesFold
from promptpotter.shared.terminal_text import strip_terminal


def said_line(row: Said) -> str:
    """A served row as one indented readout line, loud where its tone pins."""
    return f"  {YELLOW if pins(row.tone) else DIM}{said_text(row)}{RESET}"


def fmt_coverage(coverage: Coverage) -> str:
    """Dropped cells by cause: an ungraded one is the formula's to fix, an errored one the backend's."""
    dropped = ", ".join(
        f"{n} {cause}"
        for n, cause in ((coverage.excluded_unscored, "ungraded"), (coverage.excluded_faulted, "errored"))
        if n
    )
    return f"{coverage.scored} shared" + (f" ({dropped} dropped)" if dropped else "")


def overlap_series(overlap: OverlapReading) -> str:
    line = overlap_line(overlap)
    if not line:
        return f"origin panel of {len(overlap.positions)}: {READING_STATE_INFO[overlap.lead.state].label}"
    triggered = triggered_rates(overlap)

    def rate(m: LineRate) -> str:
        return f"{m.arm.label} {level_text(m.rate, m.unit)} (n={m.n})"

    lead = overlap.lead
    readings = (*overlap.earlier, lead, *(t.reading for t in overlap.triggered))
    bought = sum(member.bought for member in (lead.a, *(reading.b for reading in readings)) if member is not None)
    paid = f", +{bought} measured" if bought else ""
    arms = "  →  ".join(map(rate, line))
    side = f"  ·  triggered: {', '.join(map(rate, triggered))}" if triggered else ""
    return f"origin panel of {len(overlap.positions)}{paid}: {arms}{side}"


def composite_lines(fold: ArmFold | None, formula: CellFormula | None, over: PairedReading | None) -> list[str]:
    """The `composite` role part's level, *over* its reference's where a pair reads one, and the text reading it."""
    if fold is None or (own := fold.role("composite")) is None:
        return []
    line = f"{fold.graded_parts.composite} = {own.point}"
    if over is not None and (reference := over.reference_level("composite")) is not None:
        moved = lift_text(own.value - reference, own.unit)
        line += f"   reference={level_text(reference, own.unit)}  Δ{moved}"
    return [line, *([] if formula is None else [f"formula:  {formula.formula}"])]


def level_lines(fold: ArmFold, facts: EvaluatorFacts) -> list[str]:
    """Every level of *fold* no role's part holds, its numbers on one line and a map-valued part on its own; the mean
    of a binding the `composite` role's part reads is that binding's level, said once."""
    said = set(facts.graded_parts.model_dump().values())
    means = [SeriesFold(row="average", of=name) for name in fold.criterion_reads]
    said |= {name for name, part in facts.parts.items() if part.rows_fold in means}
    numbers = [level_said(n, held) for n, held in fold.levels.items() if isinstance(held, Estimate) and n not in said]
    return [*(["  ".join(numbers)] if numbers else []), *(level_said(n, held) for n, held in fold.keyed.items())]


_UNKNOWN = "unknown"
_INDENT = "  "
_WIDE = 100
_TITLES = ("label", "key", "subject", "name")


def _scalar(name: str, value: object) -> str:
    if value is None:
        return _UNKNOWN
    if isinstance(value, Said):
        return said_text(value)
    if isinstance(value, Estimate):
        n = _UNKNOWN if value.n is None else value.n
        se = _UNKNOWN if value.se is None else f"{value.se:.4g}"
        return f"{value.text} (n={n}, se={se})"
    if isinstance(value, Enum):
        return str(value.value)
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return usd_text(value) if name.endswith("_usd") or "spend" in name else f"{value:.4g}"
    return str(value)


def _leaf(value: object) -> bool:
    return not isinstance(value, BaseModel | list | tuple | dict) or isinstance(value, Said | Estimate)


def _title(model: BaseModel) -> str:
    named = next((v for k in _TITLES if isinstance(v := getattr(model, k, None), str)), None)
    first = next((v for _, v in _fields(model) if isinstance(v, str) and v), None)
    return _key(named or first or type(model).__name__)


def _key(key: object) -> str:
    """A cell's key is its query: one line, clipped; `--json` serves it whole."""
    text = " ".join(str(key).split())
    return text if len(text) <= _WIDE // 2 else f"{text[: _WIDE // 2 - 1]}…"


def _absent_section(model: BaseModel, name: str) -> bool:
    """A null section (a model or a list) was not asked or does not apply; a null value is unknown."""
    field = type(model).model_fields.get(name)
    return field is not None and any(
        get_origin(a) in (list, dict) or (isinstance(a, type) and issubclass(a, BaseModel))
        for a in get_args(field.annotation)
    )


def _field_lines(name: str, value: object, depth: int) -> list[str]:
    pad = _INDENT * depth
    if _leaf(value):
        return [f"{pad}{name}: {_scalar(name, value)}"]
    if isinstance(value, BaseModel):
        return [f"{pad}{name}:", *_model_lines(value, depth + 1)]
    keyed = isinstance(value, dict)
    items: list[tuple[object, object]] = (
        list(value.items()) if isinstance(value, dict) else list(enumerate(cast(list[object], value)))
    )
    if not items:
        return [f"{pad}{name}: none"]
    if all(_leaf(v) for _, v in items):
        said = ", ".join(f"{k}={_scalar(name, v)}" if keyed else _scalar(name, v) for k, v in items)
        if not keyed or (len(said) <= _WIDE and "\n" not in said):
            return [f"{pad}{name}: {said}"]
    lines = [f"{pad}{name}:"]
    for k, v in items:
        title = _key(k) if keyed or not isinstance(v, BaseModel) else _title(v)
        lines += _field_lines(f"- {title}", v, depth + 1)
    return lines


def _fields(model: BaseModel) -> list[tuple[str, object]]:
    names = [*type(model).model_fields, *type(model).model_computed_fields]
    return [
        (name, value)
        for name in names
        if (value := getattr(model, name)) is not None or not _absent_section(model, name)
    ]


def _model_lines(model: BaseModel, depth: int) -> list[str]:
    return [line for name, value in _fields(model) for line in _field_lines(name, value, depth)]


def served_lines(model: BaseModel) -> list[str]:
    """Every field a read serves: a section per subject, a line per field."""
    lines: list[str] = []
    for name, value in _fields(model):
        if isinstance(value, list) and value and all(isinstance(v, BaseModel) for v in value):
            for item in value:
                lines += ["", f"[{name}] {_title(item)}", *_model_lines(item, 1)]
        elif isinstance(value, BaseModel) and not _leaf(value):
            lines += ["", f"[{name}]", *_model_lines(value, 1)]
        else:
            lines += _field_lines(name, value, 0)
    return lines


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
    lc: str, rc: str, label: str = "", label_right: str = "", *, width: int = _W, fill: str = "─"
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


def part_column(name: str, width: int) -> tuple[str, str]:
    """A level's column under its part's own name, widened for a longer one."""
    return name, f">{max(width, len(name) + 2)}"


def _scoreboard(ranked: Sequence[ArmReading], parts: GradedParts) -> str:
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
                "—" if composite is None else composite.point,
                "---" if lift is None else lift.estimate.point,
                f"  {YELLOW}({s.end}){RESET}"
                if s.state == "cut"
                else f"  {GREEN}{BOLD}*{RESET}"
                if s.election.selected
                else "",
            ]
        )
    w, spec = 96, [("#", "<4"), ("Label", "<8"), ("Cells", ">7"), part_column(parts.fitness, 11)]
    spec += [("95% CI", ">19"), part_column(parts.composite, 12), ("Delta", ">15"), ("", "")]
    lines = [f"  {_box_line(line, width=w)}" for line in _table(spec, rows)]
    return "\n".join([f"  {_box_top('SCOREBOARD', width=w)}", *lines, f"  {_box_bottom(width=w)}"])


# `ai` marks a node that OWNS a model (`is_llm`); an optimizer node owns none.
_KIND_TAGS: dict[NodeKind, str] = {NodeKind.RETRIEVER: "retr", NodeKind.TOOL: "tool", NodeKind.CACHE: "cach"}


def display_tags(schema: PipelineSchema) -> dict[str, str]:
    base_tags: list[tuple[str, str]] = [
        # An UNDECLARED node has no kind to read a tag off, so it falls to its own initials.
        (n.name, "ai" if n.is_llm else (_KIND_TAGS.get(n.kind) if n.kind else None) or n.name[:4])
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
    pipeline_params: PipelineParams | None, pipeline_schema: PipelineSchema | None = None
) -> str:
    """A node absent from the schema shows every pair, not only its ``param_keys``."""
    if not pipeline_params:
        return ""

    overlay: dict[str, dict[str, Any]] = {}
    for key, val in pipeline_params.laid_nodes.items():
        node = pipeline_schema.get_node(key) if pipeline_schema else None
        tunable = {k: v for k, v in val.items() if node and k in node.param_keys} or val
        if tunable:
            overlay[key] = tunable
    if not overlay:
        return ""
    rule = "─" * 60
    _, *body, _ = json.dumps({"pipeline_overlay": overlay}, indent=4, ensure_ascii=False).split("\n")
    return "\n".join(["  Copy-paste pipeline_overlay:", f"  {rule}", *body, f"  {rule}"])
