from collections.abc import Sequence
from dataclasses import dataclass
from textwrap import wrap
from typing import Any

from promptpotter.application.views.render.primitives import CYAN, DIM, GREEN, RESET, YELLOW, fmt_keyed_level
from promptpotter.domain.arm_reading import ArmSamples, walk_end
from promptpotter.domain.arms import ARM_END_INFO, Broken, Concluded, Cut, Refused, arm_elimination
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.connector import MeasuredUnit, unit_count
from promptpotter.domain.failures import failure_text
from promptpotter.domain.fitness_fold import ArmFold, FoldBasis
from promptpotter.domain.opt_search_point import OptSearchPoint, edits_text, loci_of, loci_text
from promptpotter.domain.scoring import GradedCell
from promptpotter.shared.composite import render_composite_oneliner

# What a line of an individual's box holds, so a stop's reason prints whole.
_REASON_WIDTH = 60


def fmt_pipeline_overlay(pp: dict[str, Any] | None) -> str:
    return "  ".join(f"{k}: {v}" for k, v in loci_text(loci_of(pp or {})).items())


def fmt_individual_header(label: str, total: int, individual: OptSearchPoint) -> str:
    """Its title, then what it edits: each whole, neither standing for the other."""
    title = " ".join(individual.lineage.changes_description.split())
    title = f"{CYAN}{title}{RESET}" if title else f"{DIM}no change described{RESET}"
    edits = edits_text(individual)
    return f"  {label}/{total}  {title}" + (f"  {DIM}(edits {edits}){RESET}" if edits else "")


@dataclass(frozen=True)
class IndividualSummary:
    tag: str
    body_line: str
    detail_lines: tuple[str, ...]


def _cell_terms(cell: GradedCell | None, basis: FoldBasis) -> str:
    """One cell's composite, then each other part a cell answers and each number its formula reads there."""
    if cell is None:
        return "not measured"
    held, facts = basis.fold([cell]).values(), basis.evaluator
    parts = (name for name, part in facts.parts.items() if part.rows_fold is None and name != facts.graded_parts.hit)
    names = dict.fromkeys((facts.graded_parts.composite, *parts, *sorted(facts.role("composite").reads)))
    return "  ".join(f"{name}={v:.4g}" for name in names if isinstance(v := held.get(name), float)) or "ungraded"


def gate_lines(
    label: str, arm: Sequence[tuple[int, GradedCell]], over: Sequence[tuple[int, GradedCell]], basis: FoldBasis
) -> list[str]:
    """The cells a gate read an arm on, each its own composite's terms above those of the arm it is read *over*: a mean
    over them hides the formula, f(mean) being no mean(f)."""
    against = {cell.key: cell for _, cell in over}
    lines: list[str] = []
    for slot, cell in arm:
        lines += [
            f"    {sample_tag(slot)}  {label:<6}  {_cell_terms(cell, basis)}",
            f"    {'':4}  {'parent':<6}  {_cell_terms(against.get(cell.key), basis)}",
        ]
    return lines


def individual_summary(
    report: Concluded, fold: ArmFold | None, caught: int, *, unit: MeasuredUnit
) -> IndividualSummary:
    """Takes no parent: an arm concludes before the election pairs it against one; *caught* is
    the cells its race caught it up on."""
    mutations = fmt_pipeline_overlay(report.overlay)
    mutations_chunk = f"{CYAN}{mutations}{RESET}  " if mutations else ""

    if report.invalid:
        out = [f"{YELLOW}⚠{RESET} {failure_text(vf)}" for vf in report.validation_failures]
        reasons = ", ".join(dict.fromkeys(vf.reason for vf in report.validation_failures))
        out.append(f"  ↳ never measured; refused before a cell ({reasons})")
        return IndividualSummary(tag=f"{YELLOW}INVALID{RESET}", body_line="", detail_lines=tuple(out))
    samples = ArmSamples.of(report, fold, caught)
    end = walk_end(report, samples)
    if fold is None:
        return IndividualSummary(
            tag="" if end is None else f"{YELLOW}{ARM_END_INFO[end].label}{RESET}",
            body_line=f"{mutations_chunk}{unit_count(0, unit)}",
            detail_lines=(),
        )

    tag = f"fitness {'—' if (band := fold.role('fitness')) is None else band.text}"

    cut = report.reason if isinstance(report, Cut) else None
    if end is not None and end != "locked_in":
        panel = "" if samples.count is None else f" {samples.count.value}"
        n_str = f"{unit_count(fold.walked, unit)} {YELLOW}⚠ {ARM_END_INFO[end].label}{panel}{RESET}"
    else:
        n_str = unit_count(fold.total, unit)
    if fold.cached:
        n_str += f" ({fold.cached}📖)"
    body_line = f"{mutations_chunk}{n_str}"

    detail_lines: list[str] = []
    if (elimination := arm_elimination(report)) is not None:
        ink, mark = (YELLOW, "✂") if cut is not None else (GREEN, "✓")
        said = wrap(f"{mark} {elimination.reason}", _REASON_WIDTH, subsequent_indent="  ")
        detail_lines += [f"{ink}{line}{RESET}" for line in said]
    elif isinstance(cut, Broken):
        degrad = cut.degradation
        tag = "fatal" if degrad["fatal"] else f"{degrad['degraded_rate']:.0%} degraded"
        detail_lines.append(
            f"{YELLOW}✂ broken ({degrad['source']}) q{degrad['degraded_count']}/{degrad['total_scored']}{RESET}  {tag} "
            f" ({degrad['dominant_warning']})"
        )
    elif isinstance(cut, Refused):
        detail_lines.append(f"{YELLOW}✂ refused: {cut.parameter}{RESET}")

    if (comp := fold.value("composite")) is not None:
        detail_lines.append(render_composite_oneliner(fold.graded_parts.composite, comp))
    if fields := {key: level.value for key, level in fold.keyed("fields").items()}:
        detail_lines.append(fmt_keyed_level("fields", fields))

    return IndividualSummary(tag=tag, body_line=body_line, detail_lines=tuple(detail_lines))
