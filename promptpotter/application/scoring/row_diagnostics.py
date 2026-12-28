"""Reporting, not scoring."""

from promptpotter.domain.paired_reading import Estimate, level_said
from promptpotter.domain.pipeline_schema import NodeRole, PipelineSchema
from promptpotter.domain.scoring import EvaluatorFacts, GradedCell, MeasuredCell, find_rank


def grader_readings(cell: GradedCell) -> list[tuple[str, str, str]]:
    """Each grader's part, the one whose reading names its model (J21): its label, or its value where its text reads the
    reply by no label, and by whom, or why it is absent."""
    out: list[tuple[str, str, str]] = []
    for part, reading in cell.grade.readings.items():
        if (model := reading.get("model")) is None:
            continue
        if (value := cell.grade.parts.get(part)) is not None:
            said = str(reading.get("label", value if isinstance(value, dict) else f"{value:.3f}"))
            out.append((part, said, f"graded {said} by {model}"))
        elif why := cell.grade.unscored.get(part):
            out.append((part, "NOT GRADED", why))
    return out


def cell_feedback(cell: GradedCell, evaluator: EvaluatorFacts) -> str:
    """The `composite` role's part, then the `fitness` role's where they differ."""
    facts, grade, parts = cell.facts, cell.grade, evaluator.graded_parts
    if facts.errored:
        return f"The run failed ({facts.error_category}): {facts.error}"
    if not cell.scored(parts.fitness):
        # A grader's own absence is its `Judge` line's, never a role's reason (J14).
        roles = {name: why for name, why in grade.unscored.items() if "model" not in grade.readings.get(name, {})}
        said = "; ".join(f"{name}: {why}" for name, why in roles.items()) or "no part read yet"
        return f"Not graded: {said}"
    told = [parts.composite] if cell.scored(parts.composite) else []
    if not told or cell.value(parts.composite) != cell.value(parts.fitness):
        told.append(parts.fitness)
    lines = [level_said(p, Estimate.unbanded(cell.value(p), n=None, unit=evaluator.parts[p].unit)) for p in told]
    if not facts.verifier_graded:
        lines.append(f"Expected answer: {facts.ground_truth}")
    lines += [f"Judge ({part}): {label} — {why}" for part, label, why in grader_readings(cell)]
    return "\n".join(lines)


def truth_ranks(facts: MeasuredCell, schema: PipelineSchema) -> list[str]:
    """A ranker's one answer is no ranking."""
    out: list[str] = []
    for node in schema.running_nodes:
        found = node.ranking_in(facts.pipeline.observations)
        if found is None or node.role not in (NodeRole.CANDIDATE_SOURCE, NodeRole.RANKER):
            continue
        if node.role is NodeRole.CANDIDATE_SOURCE or len(found) > 1:
            rank = find_rank(found, facts.ground_truth)
            out.append(f"{node.name}: truth {'not found' if rank is None else f'at {rank}'} of {len(found)}")
    return out
