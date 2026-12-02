from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from promptpotter.application.views.render.primitives import (
    CYAN,
    DIM,
    GREEN,
    RESET,
    YELLOW,
    fmt_field_accuracy,
)
from promptpotter.domain.arm_reading import ArmSamples
from promptpotter.domain.arms import Broken, Concluded, Cut, Refused, arm_elimination, arm_end
from promptpotter.domain.candidate_diff import loci_text
from promptpotter.domain.cell_fold import ScoreSummary
from promptpotter.domain.connector import MeasuredUnit, unit_count
from promptpotter.domain.opt_search_point import loci_of
from promptpotter.shared.answer_text import truncate
from promptpotter.shared.composite import render_composite_fitness_oneliner


def fmt_pipeline_overlay(pp: dict[str, Any] | None) -> str:
    return "  ".join(f"{k}: {v}" for k, v in loci_text(loci_of(pp or {})).items())


_HEADER_BODY_MAX = 120


def fmt_individual_header(
    label: str,
    total: int,
    changes_description: str,
    pipeline_overlay: dict[str, dict[str, Any]] | None,
) -> str:
    body = fmt_pipeline_overlay(pipeline_overlay)
    if not body and changes_description:
        body = truncate(changes_description.strip(), _HEADER_BODY_MAX)
    body = f"{DIM}no change described{RESET}" if not body else f"{CYAN}{body}{RESET}"
    return f"  {label}/{total}  {body}"


@dataclass(frozen=True)
class IndividualSummary:
    tag: str
    body_line: str
    detail_lines: tuple[str, ...]


def individual_summary(
    report: Concluded, fold: ScoreSummary | None, caught: int, *, unit: MeasuredUnit
) -> IndividualSummary:
    """Takes no parent: an arm concludes before the election pairs it against one; *caught* is
    the cells its race caught it up on."""
    mutations = fmt_pipeline_overlay(report.overlay)
    mutations_chunk = f"{CYAN}{mutations}{RESET}  " if mutations else ""

    if report.invalid:
        out: list[str] = []
        for vf in report.validation_failures:
            allowed_str = ", ".join(vf.allowed[:3]) + (
                f" (+{len(vf.allowed) - 3})" if len(vf.allowed) > 3 else ""
            )
            at = "" if vf.axis is None else f"{vf.axis} = "
            out.append(f"{YELLOW}⚠{RESET} {at}{vf.value!r}  ∉ [{allowed_str}]")
        reasons = ", ".join(dict.fromkeys(vf.reason for vf in report.validation_failures))
        out.append(f"  ↳ never measured; refused before a cell ({reasons})")
        return IndividualSummary(
            tag=f"{YELLOW}INVALID{RESET}",
            body_line="",
            detail_lines=tuple(out),
        )
    if fold is None:
        return IndividualSummary(
            tag=f"{YELLOW}{arm_end(report)}{RESET}",
            body_line=f"{mutations_chunk}{unit_count(0, unit)}",
            detail_lines=(),
        )

    tag = f"fitness {'—' if fold.fitness_band is None else fold.fitness_band.text}"

    cut = report.reason if isinstance(report, Cut) else None
    if cut is not None:
        count = ArmSamples.of(report, fold, caught).count
        panel = "" if count is None else f" {count.value}"
        n_str = f"{unit_count(fold.walked, unit)} {YELLOW}⚠ {cut.kind}{panel}{RESET}"
    else:
        n_str = unit_count(fold.total, unit)
    if fold.cached:
        n_str += f" ({fold.cached}📖)"
    body_line = f"{mutations_chunk}{n_str}"

    detail_lines: list[str] = []
    if (elimination := arm_elimination(report)) is not None:
        mark = f"{YELLOW}✂" if cut is not None else f"{GREEN}✓"
        detail_lines.append(f"{mark} {elimination.reason}{RESET}")
    elif isinstance(cut, Broken):
        degrad = cut.degradation
        tag = "fatal" if degrad["fatal"] else f"{degrad['degraded_rate']:.0%} degraded"
        detail_lines.append(
            f"{YELLOW}✂ broken ({degrad['source']}) "
            f"q{degrad['degraded_count']}/{degrad['total_scored']}{RESET}  "
            f"{tag}  ({degrad['dominant_warning']})"
        )
    elif isinstance(cut, Refused):
        detail_lines.append(f"{YELLOW}✂ refused: the endpoint refused {cut.parameter}{RESET}")

    if (comp := fold.composite_fitness) is not None:
        detail_lines.append(render_composite_fitness_oneliner(comp, reference=None))
    if fold.field_accuracy:
        detail_lines.append(fmt_field_accuracy(fold.field_accuracy))

    return IndividualSummary(
        tag=tag,
        body_line=body_line,
        detail_lines=tuple(detail_lines),
    )
