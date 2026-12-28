"""Reporting, not scoring; diagnostics print the 0-based POSITION off the 1-based ``find_rank``."""

from collections import Counter

from promptpotter.domain.paired_reading import Estimate, level_said
from promptpotter.domain.pipeline_schema import NodeRole, PipelineNode, PipelineSchema
from promptpotter.domain.scoring import (
    EvaluatorFacts,
    GradedCell,
    MeasuredCell,
    PipelineData,
    find_rank,
    is_verifier_graded,
)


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


type Diagnostics = dict[str, float | bool | int | str | None]


def extract_sample_diagnostics(facts: MeasuredCell, pipeline_schema: PipelineSchema) -> Diagnostics:
    pd, gt = facts.pipeline, facts.ground_truth
    diag: Diagnostics = {}
    if pd.carried_nothing:
        return diag
    role_counts = Counter(s.role for s in pipeline_schema.running_nodes)
    for step in pipeline_schema.running_nodes:
        prefix = f"{step.name}_" if role_counts[step.role] > 1 else ""
        diag |= {f"{prefix}{k}": v for k, v in _node_diagnostics(step, pd, gt).items()}
    return diag


def _node_diagnostics(node: PipelineNode, pd: PipelineData, gt: str) -> Diagnostics:
    if node.role is NodeRole.ENRICHER:
        held = [m for m in node.observation_mappings if pd.observations.get(m.pipeline_key) is not None]
        return {"n_enriched_fields": len(held)}
    if node.role is NodeRole.CACHE:
        return {"cache_hit": node.name in pd.step_timings}
    if node.role not in (NodeRole.CANDIDATE_SOURCE, NodeRole.RANKER):
        return {}
    candidates = node.ranking_in(pd.observations) or []
    pos = None if (rank := find_rank(candidates, gt)) is None else rank - 1
    if node.role is NodeRole.CANDIDATE_SOURCE:
        # ``gt_in_source`` is ABSENT rather than ``False`` where there is no label.
        found = None if is_verifier_graded(gt) else pos is not None
        return {"gt_in_source": found, "n_source_candidates": len(candidates), "gt_source_rank": pos}
    # An item without a score contributes none: a gap against an invented 0.0 is not a gap.
    scores = [
        float(c["relevance_score"])
        for c in candidates[:2]
        if isinstance(c, dict) and isinstance(c.get("relevance_score"), (int, float))
    ]
    # A width-1 ranking and a labelless cell both leave the fact ABSENT rather than False.
    ranked = len(candidates) >= 2 and not is_verifier_graded(gt)
    return {
        "gt_in_ranked": (pos is not None) if ranked else None,
        "n_final_ranking": len(candidates),
        "gt_rank": pos if ranked else None,
        "top_score_gap": scores[0] - scores[1] if len(scores) == 2 else None,
    }
