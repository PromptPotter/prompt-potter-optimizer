"""What a reply's panels state and its form cannot hold it to."""

from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from typing import Any

from promptpotter.application.optimizers.potter.dispatch.bundle import MARKUP, SCHEMA_DESCRIPTION_MAX_CHARS
from promptpotter.domain.arms import Proposal
from promptpotter.domain.failures import (
    COLLAPSE_WORDS,
    RuntimeFailure,
    ValidationFailure,
    ValidationReason,
    fatal_validation_failures,
)
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, candidate_delta
from promptpotter.domain.pipeline_params import WHO_ANSWERS_KEYS, PipelineParams
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.validators import ValidatorOutcome
from promptpotter.shared.answer_text import truncate


def l1_shots_in_demo_pool(
    shots_by_node: Mapping[str, Sequence[int]], *, demo_ids: Collection[int], k_max: int
) -> list[ValidationFailure]:
    """An id outside the demo pool is a SCORED row pasted into the prompt as a worked answer; a node bearing no prompt is the bench's admission."""
    failures: list[ValidationFailure] = []
    for node, shots in shots_by_node.items():
        axis = Locus(node, SHOTS_KEY).name
        failures += [
            ValidationFailure(axis=axis, value=str(i), reason=ValidationReason.SHOT_NOT_IN_DEMO_POOL)
            for i in shots
            if i not in demo_ids
        ]
        if len(set(shots)) != len(shots):
            failures.append(ValidationFailure(axis=axis, value=str(list(shots)), reason=ValidationReason.SHOT_REPEATED))
        if len(shots) > k_max:
            failures.append(
                ValidationFailure(
                    axis=axis, value=str(len(shots)), allowed=[str(k_max)], reason=ValidationReason.SHOTS_OVER_CAP
                )
            )
    return failures


def l1_config_not_in_runtime_failures(
    overlay: Mapping[str, Any], *, runtime_failures: Sequence[RuntimeFailure], pipeline_params: PipelineParams
) -> list[ValidationFailure]:
    """A failure convicts a ``(responder, param, value)``: one endpoint's 400 says nothing of the next model's."""
    out_failures: list[ValidationFailure] = []
    for node_name, node_params in overlay.items():
        if not isinstance(node_params, dict):
            continue
        effective = {**pipeline_params.node(node_name).laid_keys(), **node_params}
        for param, value in node_params.items():
            for rf in runtime_failures:
                if rf.node is None:  # an abort convicts no node's value
                    continue
                obs_cfg = rf.observed.node(rf.node).laid_keys()
                if not all(obs_cfg.get(k) == effective.get(k) for k in WHO_ANSWERS_KEYS if k in obs_cfg):
                    continue
                if param in obs_cfg and obs_cfg[param] == value:
                    out_failures.append(
                        ValidationFailure(
                            axis=f"{node_name}.{param}",
                            value=str(value),
                            reason=ValidationReason.REPROPOSES_KNOWN_FAILING_CONFIG,
                        )
                    )
                    break
    return out_failures


def l1_prose_within_ceiling(overlay: Mapping[str, Any], *, schema: PipelineSchema) -> list[ValidationFailure]:
    """The ceiling the catalogue states for a schema description."""
    failures: list[ValidationFailure] = []
    for node_name, node_params in overlay.items():
        node = schema.get_node(node_name)
        if node is None or not isinstance(node_params, dict):
            continue
        for param, value in node_params.items():
            if param in node.description_keys and isinstance(value, str) and len(value) > SCHEMA_DESCRIPTION_MAX_CHARS:
                failures.append(
                    ValidationFailure(
                        axis=f"{node_name}.{param}",
                        value=f"{len(value)} chars",
                        allowed=[str(SCHEMA_DESCRIPTION_MAX_CHARS)],
                        reason=ValidationReason.OVER_CEILING,
                    )
                )
    return failures


def l1_text_free_of_markup(prompt_edit: Mapping[Locus, str], parent: Mapping[Locus, Any]) -> list[ValidationFailure]:
    """The tags an edit ADDS to its field: one the parent's field already held is the dataset's own."""
    failures: list[ValidationFailure] = []
    for locus, text in prompt_edit.items():
        held = Counter(m.lower() for m in MARKUP.findall(str(parent.get(locus, ""))))
        if added := Counter(m.lower() for m in MARKUP.findall(text)) - held:
            failures.append(
                ValidationFailure(
                    axis=locus.name,
                    value=truncate(", ".join(sorted(added)), 300),
                    reason=ValidationReason.INJECTED_MARKUP,
                )
            )
    return failures


def _collapse(reason: ValidationReason, value: str, allowed: list[str]) -> ValidationFailure:
    """A whole-candidate verdict: booked under `variant`, the one axis no param path names."""
    return ValidationFailure(axis=None, value=value, allowed=allowed, reason=reason)


def detect_invariants(proposals: list[Proposal], parent: OptSearchPoint) -> list[Proposal]:
    """Each proposal with its invariant failures re-derived: any it carried in are dropped first."""
    failures = [[vf for vf in cp.validation_failures if vf.reason not in COLLAPSE_WORDS] for cp in proposals]
    seen: dict[tuple[Any, ...], int] = {}
    for i, cp in enumerate(proposals):
        # Refused for its own reason, it is no collapse: a reply out of its tags is not also a no-op.
        if fatal_validation_failures(failures[i]):
            continue
        delta = candidate_delta(cp.individual, parent)
        if not delta:
            failures[i].append(_collapse(ValidationReason.NO_OP_VARIANT, "(no mutation)", ["non-empty mutation"]))
            continue
        sig = delta.signature()
        if sig in seen:
            failures[i].append(
                _collapse(ValidationReason.DUPLICATE_VARIANT, f"duplicate of C{seen[sig] + 1}", ["unique mutation"])
            )
            continue
        seen[sig] = i
    return [cp.model_copy(update={"validation_failures": vfs}) for cp, vfs in zip(proposals, failures, strict=True)]


PLAN_LENGTH_FLOOR_CHARS = 60


def l3_plan_breaches(plan: str, *, prior_plan: str) -> list[ValidatorOutcome]:
    text, prev = plan.strip(), prior_plan.strip()
    breaches: list[ValidatorOutcome] = []
    if len(text) < PLAN_LENGTH_FLOOR_CHARS:
        breaches.append(
            ValidatorOutcome(
                validator_id="l3_plan_length_floor", evidence={"length": len(text), "floor": PLAN_LENGTH_FLOOR_CHARS}
            )
        )
    if text and prev and text == prev:
        breaches.append(ValidatorOutcome(validator_id="l3_plan_verbatim_repeat", evidence={"plan": plan}))
    return breaches
