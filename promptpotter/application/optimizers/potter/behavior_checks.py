"""Dataset-INDEPENDENT checks, so the metric anchors optimizer-prompt iteration across datasets."""

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, cast

from promptpotter.application.optimizer_contract import CheckResult
from promptpotter.application.optimizers.potter.dispatch.facade import injection_table
from promptpotter.application.optimizers.potter.dispatch.injections.layer_state import (
    EMPTY_PROMPT_FIELD_MARK,
    HELD_PROMPT_FIELD_MARK,
)
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    CLUSTER_ROWS_MIN,
    L1_REPLY_KIND,
    L2_REPLY_KIND,
    L1GenerateOutput,
    L1Variant,
    L2ContextReply,
    control_alone,
)
from promptpotter.domain.opt_search_point import EvidenceGrounding, Locus
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate
from promptpotter.domain.pipeline_params import PARAM_SCOPE_KEYS
from promptpotter.domain.records.llm_calls import FiledReply
from promptpotter.domain.round_audit import RoundAudit


@dataclass(frozen=True)
class ValidatorContext:
    # The rows `audit.nodes` files `L1Generate`'s and `L2Context`'s calls under, each read at its newest
    # (`RoundAudit.newest`: a re-ask after a resume is the call the round's arms came from); ``None`` where no row runs L2.
    l1_row: str
    l2_row: str | None
    prior_rounds: list[RoundAudit] = field(default_factory=list)
    context_object: list[str] = field(default_factory=list)
    # The row sets of the critique this round's generator read; empty where it read none.
    clusters: tuple[frozenset[int], ...] = ()
    # Per reply item (`variants.<i>`), its arm's grounding: ``None`` where no panel holds the quote. An item
    # no arm names is absent, its grounding unknown.
    groundings: Mapping[str, EvidenceGrounding | None] = field(default_factory=dict)


# Whether the layer's output passed (``None``: it was asked nothing), and why; the registry key it is filed under names the check.
type CheckFn[S] = Callable[[S, RoundAudit, ValidatorContext], tuple[bool | None, str]]


def judged[S](
    registry: Mapping[str, CheckFn[S]], output: S, audit: RoundAudit, ctx: ValidatorContext
) -> list[CheckResult]:
    return [CheckResult(name, *check(output, audit, ctx)) for name, check in registry.items()]


def _l1_variants(audit: RoundAudit, row: str) -> list[L1Variant]:
    """The variants the row's call filed under potter's L1 kind; none where it filed no such reply."""
    block = audit.newest(row)
    reply = None if block is None else block.output.reply
    if reply is None or reply.kind != L1_REPLY_KIND:
        return []
    return cast(L1GenerateOutput, reply.said).variants


def _shown_l1_prompt(audit: RoundAudit, row: str) -> str:
    block = audit.newest(row)
    fields = {} if block is None else block.input.template_fields
    return " ".join(str(v) for v in fields.values() if isinstance(v, str))


# The mark `panels.py::clustered_sample_ids` rosters: a row a cluster, and so a variant, may name.
_ROW_MARK_RE = re.compile(r"\[#(\d+)\]")

# Alphabetic-start, 3+ chars: it seeds substring matches, not set overlap.
_PHRASE_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z_\-]{2,}")


def _variant_prose_written(variant: L1Variant) -> dict[str, str]:
    """Prose rides two carriers by campaign kind: reading one answers inverted on the other. A
    delete writes its locus too, its text empty."""
    written: dict[str, str] = {}
    for edit in variant.edits:
        written[edit.at] = "\n".join(t for t in (written.get(edit.at), edit.text) if t)
    for n, cfg in variant.pipeline_overlay.items():
        for p, v in cfg.items():
            if p in OptimizerPromptTemplate.model_fields and v:
                written[Locus(n, p).name] = str(v)
    return written


def _variant_text_blob(variant: L1Variant) -> str:
    parts = [variant.mechanism]
    parts.extend(_variant_prose_written(variant).values())
    return "\n".join(parts).lower()


def _key_phrases(text: str, *, min_len: int = 4, max_phrases: int = 6) -> list[str]:
    seen: list[str] = []
    for token in _PHRASE_TOKEN_RE.findall(text or ""):
        lowered = token.lower()
        if len(lowered) < min_len or lowered in seen:
            continue
        seen.append(lowered)
        if len(seen) >= max_phrases:
            break
    return seen


Variants = list[L1Variant]


def _check_context_object_honored(variants: Variants, _audit: RoundAudit, ctx: ValidatorContext) -> tuple[bool, str]:
    items = [c for c in ctx.context_object if c.strip()]
    if not items:
        return True, "no context_object items to honour"
    item_seeds = [_key_phrases(item) for item in items]
    misses: list[str] = []
    for i, v in enumerate(variants):
        blob = _variant_text_blob(v)
        if not any(any(seed in blob for seed in seeds) for seeds in item_seeds if seeds):
            misses.append(f"C{i + 1}")
    if misses:
        return False, f"{len(misses)}/{len(variants)} variants ignored context_object: {misses[:3]}"
    return True, f"{len(variants)}/{len(variants)} variants reference ≥1 context_object item"


def _check_param_scope_discipline(variants: Variants, audit: RoundAudit, ctx: ValidatorContext) -> tuple[bool, str]:
    stale_field = _stale_prompt_field(ctx, _shown_prompt_loci(audit, ctx.l1_row))
    if stale_field is None:
        return True, "unlocked: no stale prompt field"
    offenders = [f"C{i + 1}" for i, v in enumerate(variants) if _touches_param_scope(v.pipeline_overlay)]
    if offenders:
        return False, (
            f"{len(offenders)} variant(s) touched param scope (prompt field {stale_field!r} "
            f"unchanged for ≥2 rounds): {offenders[:3]}"
        )
    return True, "no variant touched temperature/max_tokens/reasoning_effort"


def _check_evidence_grounding_present(
    variants: Variants, _audit: RoundAudit, ctx: ValidatorContext
) -> tuple[bool, str]:
    """Where the quote was found is its arm's fact (`validators.py::l1_evidence_grounding`), scored here alone."""
    uncitable = {name for name, panel in injection_table().items() if not panel.citable}
    offenders: list[tuple[str, str]] = []
    for i, v in enumerate(variants):
        label = f"C{i + 1}"
        if v.evidence_grounding is None:
            offenders.append((label, "missing"))
            continue
        if (item := f"variants.{i}") in ctx.groundings:
            if (found := ctx.groundings[item]) is None:
                offenders.append((label, "in_no_panel"))
                continue
            if found.field in uncitable:
                offenders.append((label, f"uncitable={found.field}"))
                continue

    if offenders:
        sample = ", ".join(f"{label}({reason})" for label, reason in offenders[:3])
        return False, f"{len(offenders)}/{len(variants)} variants lack valid evidence: {sample}"
    return True, f"0/{len(variants)} variants cite nothing, or outside the citable panels"


def _check_not_only_param_variants(variants: Variants, audit: RoundAudit, ctx: ValidatorContext) -> tuple[bool, str]:
    shown = _shown_prompt_loci(audit, ctx.l1_row)
    if shown and all(mark == HELD_PROMPT_FIELD_MARK for mark in shown.values()):
        return True, "every prompt field is held"
    if any(_variant_prose_written(v) for v in variants):
        return True, "≥1 variant mutates a prompt-field axis"
    return False, f"all {len(variants)} variants mutate only non-prompt-field params"


def _check_mechanism_english(variants: Variants, _audit: RoundAudit, _ctx: ValidatorContext) -> tuple[bool, str]:
    offenders: list[str] = []
    for i, v in enumerate(variants):
        letters = [c for c in v.mechanism if c.isalpha()]
        if letters and sum(1 for c in letters if not c.isascii()) * 2 > len(letters):
            offenders.append(f"C{i + 1}")
    if offenders:
        return False, (f"{len(offenders)}/{len(variants)} mechanisms are majority non-ASCII: {offenders[:3]}")
    return True, f"{len(variants)}/{len(variants)} mechanisms readable"


def _check_targets_a_cluster(variants: Variants, audit: RoundAudit, ctx: ValidatorContext) -> tuple[bool | None, str]:
    """The seam for ``targets_rows``: the wire's ``minItems`` binds nothing, and an id is checkable where a label is not."""
    marked = {int(m) for m in _ROW_MARK_RE.findall(_shown_l1_prompt(audit, ctx.l1_row))}
    offenders: list[tuple[str, str]] = []
    for i, v in enumerate(variants):
        rows = set(v.targets_rows)
        cited = None if v.evidence_grounding is None else v.evidence_grounding.row
        if len(rows) < CLUSTER_ROWS_MIN:
            offenders.append((f"C{i + 1}", f"{len(rows)}_rows"))
        elif not rows <= marked:
            offenders.append((f"C{i + 1}", f"unmarked={sorted(rows - marked)[:3]}"))
        elif ctx.clusters and not any(rows <= cluster for cluster in ctx.clusters):
            offenders.append((f"C{i + 1}", "spans_clusters"))
        elif isinstance(cited, int) and cited not in rows:
            offenders.append((f"C{i + 1}", f"grounding_row={cited}_untargeted"))
    if offenders:
        sample = ", ".join(f"{label}({reason})" for label, reason in offenders[:3])
        return False, f"{len(offenders)}/{len(variants)} variants target no cluster: {sample}"
    if not ctx.clusters:
        return None, "no cluster offered"
    return True, (f"{len(variants)}/{len(variants)} variants target ≥{CLUSTER_ROWS_MIN} rows of one cluster")


CHECK_REGISTRY: dict[str, CheckFn[Variants]] = {
    "targets_a_cluster": _check_targets_a_cluster,
    "context_object_honored": _check_context_object_honored,
    "param_scope_discipline": _check_param_scope_discipline,
    "not_only_param_variants": _check_not_only_param_variants,
    "evidence_grounding_present": _check_evidence_grounding_present,
    "mechanism_english": _check_mechanism_english,
}


def run_all_checks(audit: RoundAudit, ctx: ValidatorContext) -> list[CheckResult]:
    """Empty on no variants: every check passes on none, and "nothing to check" is not a pass."""
    variants = _l1_variants(audit, ctx.l1_row)
    return judged(CHECK_REGISTRY, variants, audit, ctx) if variants else []


def _touches_param_scope(pipeline_overlay: dict[str, Any]) -> bool:
    for key, value in pipeline_overlay.items():
        if key in PARAM_SCOPE_KEYS:
            return True
        if isinstance(value, dict) and _touches_param_scope(value):
            return True
    return False


# One `[node.field]` section header per prose locus `rendered_prompt` showed, marked when held or empty.
_LOCUS_SECTION_RE = re.compile(
    rf"^\[([\w\-]+\.\w+)({re.escape(HELD_PROMPT_FIELD_MARK)}|{re.escape(EMPTY_PROMPT_FIELD_MARK)})?\]$", re.MULTILINE
)


def _shown_prompt_loci(audit: RoundAudit, row: str) -> dict[str, str | None]:
    """Read off the prompt the round rendered, in its order: locus → its mark. A marked field is not stale."""
    block = audit.newest(row)
    fields = {} if block is None else block.input.template_fields
    return {
        m.group(1): m.group(2)
        for text in fields.values()
        if isinstance(text, str)
        for m in _LOCUS_SECTION_RE.finditer(text)
    }


def _stale_prompt_field(ctx: ValidatorContext, shown: dict[str, str | None]) -> str | None:
    if len(ctx.prior_rounds) < 2:
        return None
    recent_two = ctx.prior_rounds[-2:]
    mutated: set[str] = set()
    for r in recent_two:
        for v in _l1_variants(r, ctx.l1_row):
            mutated.update(_variant_prose_written(v))
    return next((locus for locus, mark in shown.items() if mark is None and locus not in mutated), None)


L2_NOTE_FLOOR_CHARS = 40

# An edit's label or a row's id. A bare integer names neither: `\d` alone passes "round 2".
_EVIDENCE_RE = re.compile(r"#\d+|\bC\d+\.\d+")


def _l2_reply(audit: RoundAudit, row: str | None) -> FiledReply | None:
    """The reply the row's call filed under potter's L2 kind; none where L2 did not fire."""
    block = None if row is None else audit.newest(row)
    reply = None if block is None else block.output.reply
    return reply if reply is not None and reply.kind == L2_REPLY_KIND else None


def _note(reply: FiledReply) -> str:
    return cast(L2ContextReply, reply.said).note.strip()


def _check_note_substantive(reply: FiledReply, _audit: RoundAudit, _ctx: ValidatorContext) -> tuple[bool, str]:
    said = f"note {len(_note(reply))} chars"
    if len(_note(reply)) >= L2_NOTE_FLOOR_CHARS:
        return True, said
    return False, f"{said} < floor {L2_NOTE_FLOOR_CHARS}"


def _check_evidence_anchored(reply: FiledReply, _audit: RoundAudit, _ctx: ValidatorContext) -> tuple[bool, str]:
    if named := _EVIDENCE_RE.findall(_note(reply)):
        return True, f"note names {named[:3]}"
    return False, "note names no edit and no row"


L2_CHECK_REGISTRY: dict[str, CheckFn[FiledReply]] = {
    "l2_note_substantive": _check_note_substantive,
    "l2_evidence_anchored": _check_evidence_anchored,
}


def run_all_l2_checks(audit: RoundAudit, ctx: ValidatorContext) -> list[CheckResult]:
    """EMPTY where no steer was written, L2 not firing or answering a control alone: neither is a conformance failure."""
    reply = _l2_reply(audit, ctx.l2_row)
    return [] if reply is None or control_alone(reply.said) else judged(L2_CHECK_REGISTRY, reply, audit, ctx)
