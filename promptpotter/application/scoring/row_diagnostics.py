"""Reporting, not scoring; diagnostics print the 0-based POSITION off the 1-based ``find_rank``."""

from __future__ import annotations

from collections import Counter

from promptpotter.domain.pipeline_schema import NodeRole, PipelineNode, PipelineSchema
from promptpotter.domain.scoring import (
    GradedCell,
    MeasuredCell,
    PipelineData,
    find_rank,
    is_verifier_graded,
)


def judge_readings(facts: MeasuredCell) -> list[tuple[str, str, str]]:
    return [
        (term, reading.label or "NOT GRADED", reading.why)
        for term, reading in facts.pipeline.judge_readings.items()
        if reading.why
    ]


def cell_feedback(cell: GradedCell) -> str:
    facts, grade = cell.facts, cell.grade
    if facts.errored:
        return f"The run failed ({facts.error_category}): {facts.error}"
    if grade.unscored is not None:
        return f"Not graded: {grade.unscored}"
    if grade.fitness is None or grade.objective is None:
        raise KeyError(f"cell_feedback: the cell of sample {facts.sample_key} carries no grade")
    lines = [f"Score: {grade.objective:.3f}"]
    if grade.fitness != grade.objective:
        lines.append(f"Correctness: {grade.fitness:.3f}")
    if not facts.verifier_graded:
        lines.append(f"Expected answer: {facts.ground_truth}")
    lines += [f"Judge ({term}): {label} — {why}" for term, label, why in judge_readings(facts)]
    return "\n".join(lines)


type Diagnostics = dict[str, float | bool | int | str | None]


def extract_sample_diagnostics(facts: MeasuredCell, pipeline_schema: PipelineSchema) -> Diagnostics:
    pd, gt = facts.pipeline, facts.ground_truth
    diag: Diagnostics = {}
    if pd == PipelineData():
        return diag
    role_counts = Counter(s.role for s in pipeline_schema.running_nodes)
    for step in pipeline_schema.running_nodes:
        prefix = f"{step.name}_" if role_counts[step.role] > 1 else ""
        diag |= {f"{prefix}{k}": v for k, v in _node_diagnostics(step, pd, gt).items()}
    return diag


def _node_diagnostics(node: PipelineNode, pd: PipelineData, gt: str) -> Diagnostics:
    if node.role is NodeRole.ENRICHER:
        held = [
            m for m in node.observation_mappings if pd.observations.get(m.pipeline_key) is not None
        ]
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
        return {
            "gt_in_source": found,
            "n_source_candidates": len(candidates),
            "gt_source_rank": pos,
        }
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
