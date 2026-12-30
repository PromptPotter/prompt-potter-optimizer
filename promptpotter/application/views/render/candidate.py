from collections.abc import Sequence
from dataclasses import dataclass
from textwrap import wrap

from promptpotter.application.views.render.primitives import CYAN, DIM, GREEN, RESET, YELLOW, composite_lines
from promptpotter.domain.arm_reading import ArmSamples, walk_end
from promptpotter.domain.arms import ARM_END_INFO, Broken, Concluded, Cut, Measuring, Refused, arm_elimination
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.change import ChangedFrom, change_text
from promptpotter.domain.connector import MeasuredUnit, unit_count
from promptpotter.domain.failures import NurseOwner, failure_text
from promptpotter.domain.fitness_fold import ArmFold, FoldBasis
from promptpotter.domain.paired_reading import level_said
from promptpotter.domain.scoring import GradedCell

# What a line of an individual's box holds, so a stop's reason prints whole.
_REASON_WIDTH = 60


def fmt_individual_header(arm: Measuring, total: int, moved: list[ChangedFrom]) -> str:
    """Its title, then what it *moved* of its parent: each whole, neither standing for the other."""
    title = " ".join(arm.changes_description.split())
    title = f"{CYAN}{title}{RESET}" if title else f"{DIM}no change described{RESET}"
    return f"  {arm.label}/{total}  {title}" + (
        f"  {DIM}(edits {edits}){RESET}" if (edits := change_text(moved)) else ""
    )


@dataclass(frozen=True)
class IndividualSummary:
    tag: str
    body_line: str
    detail_lines: tuple[str, ...]


def _cell_reads(cell: GradedCell | None, basis: FoldBasis) -> str:
    """One cell's composite, then each other part a cell answers and each number its formula reads there."""
    if cell is None:
        return "not measured"
    fold, facts = basis.fold([cell]), basis.evaluator
    parts = (name for name in facts.parts if name != facts.graded_parts.hit)
    names = dict.fromkeys((facts.graded_parts.composite, *parts, *sorted(facts.role("composite").reads)))
    levels = ((name, level) for name in names if (level := fold.level(name)) is not None)
    return "  ".join(f"{name}={level.value:.4g}" for name, level in levels) or "ungraded"


def gate_lines(
    label: str, arm: Sequence[tuple[int, GradedCell]], over: Sequence[tuple[int, GradedCell]], basis: FoldBasis
) -> list[str]:
    """The cells a gate read an arm on, each its own composite's terms above those of the arm it is read *over*: a mean
    over them hides the formula, f(mean) being no mean(f)."""
    against = {cell.key: cell for _, cell in over}
    lines: list[str] = []
    for slot, cell in arm:
        lines += [
            f"    {sample_tag(slot)}  {label:<6}  {_cell_reads(cell, basis)}",
            f"    {'':4}  {'parent':<6}  {_cell_reads(against.get(cell.key), basis)}",
        ]
    return lines


def individual_summary(
    report: Concluded, fold: ArmFold | None, caught: int, basis: FoldBasis, *, unit: MeasuredUnit
) -> IndividualSummary:
    """Takes no parent: an arm concludes before the election pairs it against one; *caught* is
    the cells its race caught it up on."""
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
            body_line=unit_count(0, unit),
            detail_lines=(),
        )

    tag = f"{fold.graded_parts.fitness} {'—' if (band := fold.role('fitness')) is None else band.text}"

    cut = report.reason if isinstance(report, Cut) else None
    if end is not None and end != "locked_in":
        panel = "" if samples.count is None else f" {samples.count.value}"
        n_str = f"{unit_count(fold.walked, unit)} {YELLOW}⚠ {ARM_END_INFO[end].label}{panel}{RESET}"
    else:
        n_str = unit_count(fold.total, unit)
    if fold.cached:
        n_str += f" ({fold.cached}📖)"

    detail_lines: list[str] = []
    if (elimination := arm_elimination(report)) is not None:
        ink, mark = (YELLOW, "✂") if cut is not None else (GREEN, "✓")
        said = wrap(f"{mark} {elimination.reason}", _REASON_WIDTH, subsequent_indent="  ")
        detail_lines += [f"{ink}{line}{RESET}" for line in said]
    elif isinstance(cut, Broken):
        read = cut.failure
        fatal = read.owner is NurseOwner.OPERATOR and not read.aborted
        tag = "fatal" if fatal else f"{read.degraded_rate:.0%} degraded"
        detail_lines.append(
            f"{YELLOW}✂ broken ({read.source}) q{read.degraded_count}/{read.total_scored}{RESET}  {tag} "
            f" ({read.dominant_warning})"
        )
    elif isinstance(cut, Refused):
        detail_lines.append(f"{YELLOW}✂ refused: {cut.parameter}{RESET}")

    detail_lines += composite_lines(fold, None, None)
    detail_lines += [level_said(name, held) for name, held in basis.keyed(fold).items()]

    return IndividualSummary(tag=tag, body_line=n_str, detail_lines=tuple(detail_lines))
