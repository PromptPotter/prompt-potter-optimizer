"""Twins of constraints the wire schema declares: not every provider enforces structured output."""

import re
from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from difflib import SequenceMatcher
from itertools import pairwise
from typing import Any

from promptpotter.application.optimizer_contract import llm_nodes
from promptpotter.application.optimizers.fence import FENCE_CLOSE, FENCE_OPEN_PREFIX
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    L1_HELD_PROMPT_FIELDS,
    SCHEMA_DESCRIPTION_MAX_CHARS,
)
from promptpotter.application.optimizers.potter.dispatch.injections.panels import holds_run, word_tokens
from promptpotter.application.optimizers.potter.dispatch.injections.registry import STALL_EXPLORATION
from promptpotter.application.optimizers.potter.dispatch.layout import NODE_LAYOUTS, resolve_layout_override
from promptpotter.domain.arms import Proposal
from promptpotter.domain.candidate_diff import IDEA_MATCH_REJECT, candidate_idea, same_idea
from promptpotter.domain.failures import (
    COLLAPSE_WORDS,
    RuntimeFailure,
    ValidationFailure,
    ValidationReason,
    fatal_validation_failures,
)
from promptpotter.domain.opt_search_point import EvidenceGrounding, Locus, OptSearchPoint, candidate_delta
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.pipeline_params import WHO_ANSWERS_KEYS, PipelineParams
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.round import Round
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.validators import ValidatorOutcome
from promptpotter.shared.answer_text import truncate


def l1_prompt_fields_open(
    prompt_edit: Mapping[Locus, str], *, pipeline_schema: PipelineSchema
) -> list[ValidationFailure]:
    """Potter's own `L1_HELD_PROMPT_FIELDS` alone, each node's open fields its ``allowed``: an
    operator's hold and an undeclared field are the child door's (`carried_writes`)."""
    nodes = {n.name: n for n in pipeline_schema.prompt_nodes()}
    return [
        ValidationFailure(
            axis=locus.name,
            value=truncate(value, 300),
            allowed=node.open_prompt_fields,
            reason=ValidationReason.FORBIDDEN_AXIS,
        )
        for locus, value in prompt_edit.items()
        if locus.key in L1_HELD_PROMPT_FIELDS
        and (node := nodes.get(locus.node)) is not None
        and locus.key in node.prompt_fields
    ]


def l1_evidence_grounding(
    citation: str | None,
    row: int | None,
    *,
    citable: Sequence[str],
    rendered: Mapping[str, str],
    rows: Mapping[int, Mapping[str, str]],
) -> tuple[EvidenceGrounding | None, list[ValidationFailure]]:
    """Its panel the first of *citable* where each elided part is a run of ONE line's words, read in
    *row*'s own entry and the panel's headers (a rendered line no row's entry holds) where L1 names a
    row: a citation re-types a line and may elide. An empty one is ``STALL_EXPLORATION`` where
    *citable* offers it; a refusal names the nearest line and the first word it does not hold."""
    if citation is None:
        return None, []
    citation = citation.strip()
    parts = [words for part in re.split(r"[.]{3}|…", citation) if (words := word_tokens(part))]
    panels = [name for name in citable if name != STALL_EXPLORATION]
    if not parts and STALL_EXPLORATION in citable:
        return EvidenceGrounding(field=STALL_EXPLORATION, citation=citation, row=row), []

    def panel_lines(texts: Mapping[str, str]) -> list[tuple[str, str]]:
        return [(n, line) for n in panels if n in texts for line in texts[n].splitlines()]

    lines = panel_lines(rendered if row is None else rows.get(row, {}))
    if row is not None:
        entries = {word_tokens(line) for entry in rows.values() for _, line in panel_lines(entry)}
        lines += [(n, line) for n, line in panel_lines(rendered) if word_tokens(line) not in entries]
    tokens = [(n, word_tokens(line)) for n, line in lines]
    if parts and (
        found := next(
            (n for n in panels if all(any(holds_run(t, p) for m, t in tokens if m == n) for p in parts)), None
        )
    ):
        return EvidenceGrounding(field=found, citation=citation, row=row), []
    missed = next((p for p in parts if not any(holds_run(t, p) for _, t in tokens)), parts[0] if parts else ())
    shared = [_shared_words(missed, t) for _, t in tokens]
    near = max(range(len(lines)), key=shared.__getitem__) if any(shared) else None
    if near is None:
        where = "no line holds a word of it"
    elif differs := _first_unshared(missed, tokens[near][1]):
        where = f'the nearest line lacks "{differs}"'
    else:
        where = "no one line of one panel holds it in this order"
    return None, [
        ValidationFailure(
            axis="evidence_grounding",
            value=truncate(f"{' '.join(missed) or citation} — {where}", 300),
            allowed=[] if near is None else [truncate(lines[near][1].strip(), 300)],
            reason=ValidationReason.CITATION_NOT_IN_PANEL,
        )
    ]


def _shared_words(part: Sequence[str], line: Sequence[str]) -> int:
    return sum(block.size for block in SequenceMatcher(None, part, line, autojunk=False).get_matching_blocks())


def _first_unshared(part: Sequence[str], line: Sequence[str]) -> str:
    covered = {
        i
        for b in SequenceMatcher(None, part, line, autojunk=False).get_matching_blocks()
        for i in range(b.a, b.a + b.size)
    }
    return next((word for i, word in enumerate(part) if i not in covered), "")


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
    """The wire states each ceiling as prose: a host enforcing a ``maxLength`` cuts mid-sentence, unmarked."""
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


# Tags alone: a path or an env-var name is an honest skill body's, never an injection's mark.
_MARKUP = re.compile(
    rf"</?\s*(?:system|assistant|user)\b[^>]*>|{re.escape(FENCE_CLOSE)}|{re.escape(FENCE_OPEN_PREFIX)}", re.IGNORECASE
)


def l1_text_free_of_markup(prompt_edit: Mapping[Locus, str], parent: Mapping[Locus, Any]) -> list[ValidationFailure]:
    """The tags an edit ADDS to its field: one the parent's field already held is the dataset's own."""
    failures: list[ValidationFailure] = []
    for locus, text in prompt_edit.items():
        held = Counter(m.lower() for m in _MARKUP.findall(str(parent.get(locus, ""))))
        if added := Counter(m.lower() for m in _MARKUP.findall(text)) - held:
            failures.append(
                ValidationFailure(
                    axis=locus.name,
                    value=truncate(", ".join(sorted(added)), 300),
                    reason=ValidationReason.INJECTED_MARKUP,
                )
            )
    return failures


def l1_inner_layout_applies(overlay: Mapping[str, Any]) -> list[ValidationFailure]:
    """Convicted on the PROPOSAL: the apply site sits inside the inner task, below every failure channel."""
    failures: list[ValidationFailure] = []
    for node_name, node_params in overlay.items():
        spec = NODE_LAYOUTS.get(node_name)
        if spec is None or not isinstance(node_params, dict) or "layout" not in node_params:
            continue
        axis, edit = f"{node_name}.layout", node_params["layout"]
        offered = {n for n in NODE_LAYOUTS if "layout" in llm_nodes()[n].outer_levers}
        if node_name not in offered:
            # Convicted rather than raised: it is a proposal like any other.
            failures.append(
                ValidationFailure(
                    axis=axis,
                    value=str(edit)[:80],
                    allowed=sorted(offered),
                    reason=ValidationReason.LAYOUT_NODE_NOT_L4_EDITABLE,
                )
            )
            continue
        for outcome in resolve_layout_override(node_name, edit)[1]:
            named = [str(v) for vs in outcome.evidence.values() if isinstance(vs, list) for v in vs]
            failures.append(
                ValidationFailure(
                    axis=axis,
                    value=", ".join(sorted(named)),
                    allowed=sorted(spec.possible),
                    reason=ValidationReason(outcome.validator_id),
                )
            )
    return failures


def lost_ideas(prior_rounds: Sequence[Round]) -> list[tuple[int, frozenset[str]]]:
    """Measured losses only, each read against the round BEFORE its own: ONE bar, the arm's lift
    over its reference wholly below, for a finished arm and a cut one alike."""
    out: list[tuple[int, frozenset[str]]] = []
    for parent_round, rr in pairwise(prior_rounds):
        if (head := parent_round.head) is None:
            continue
        for key, arm in rr.proposed.items():
            fold, reading = rr.folds.get(key), rr.vs_reference(key)
            if not (fold and fold.total and reading and reading.state is ReadingState.READ):
                continue
            if reading.headline.side != "below":
                continue
            if fp := candidate_idea(arm.individual, head.individual):
                out.append((rr.round, fp))
    return out


def _collapse(reason: ValidationReason, value: str, allowed: list[str]) -> ValidationFailure:
    """A whole-candidate verdict: booked under `variant`, the one axis no param path names."""
    return ValidationFailure(axis=None, value=value, allowed=allowed, reason=reason)


def detect_invariants(
    proposals: list[Proposal], parent: OptSearchPoint, prior_rounds: Sequence[Round] = ()
) -> list[Proposal]:
    """Each proposal with its invariant failures re-derived: any it carried in are dropped first."""
    failures = [[vf for vf in cp.validation_failures if vf.reason not in COLLAPSE_WORDS] for cp in proposals]
    seen: dict[tuple[Any, ...], int] = {}
    tried = lost_ideas(prior_rounds)
    # Collected, not applied inline: rejecting depends on how many SURVIVE the other two gates.
    repeats: list[tuple[int, int]] = []
    n_live = 0
    for i, cp in enumerate(proposals):
        # Refused for its own reason, it is no collapse: a missed anchor is not also a no-op.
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
        n_live += 1
        # The words ADDED to the parent, never field names or whole values (see `candidate_idea`).
        fp = candidate_idea(cp.individual, parent)
        echo = next((rnd for rnd, prev in tried if same_idea(fp, prev, threshold=IDEA_MATCH_REJECT)), None)
        if echo is not None:
            repeats.append((i, echo))

    # A repeat may cost the round a candidate, never the whole round.
    if len(repeats) < n_live:
        for i, echo in repeats:
            failures[i].append(
                _collapse(
                    ValidationReason.REPEAT_VARIANT,
                    f"re-proposes the idea measured and lost in round {echo}",
                    ["an idea this cycle has not already lost with"],
                )
            )
    return [cp.model_copy(update={"validation_failures": vfs}) for cp, vfs in zip(proposals, failures, strict=True)]


PLAN_LENGTH_FLOOR_CHARS = 60


# Soft signals; the HARD layout validators live in `dispatch/layout.py`.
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
