from collections import defaultdict
from typing import Any

from promptpotter.application.optimizer_contract import Parent
from promptpotter.application.optimizers.fence import UntrustedText
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    RUNTIME_FAILURE_RECENCY_WINDOW,
    VALIDATION_RENDER_CAP,
    Item,
    trusted,
)
from promptpotter.application.optimizers.potter.dispatch.facade import PotterView
from promptpotter.application.optimizers.potter.dispatch.param_offers import param_offers
from promptpotter.application.optimizers.potter.records import L3Memory
from promptpotter.domain.arms import arm_name
from promptpotter.domain.failures import NurseOwner, RuntimeFailure, ValidationFailure, ValidationReason
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.pipeline_params import WHO_ANSWERS_KEYS, NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import ParamKind

# A key of these kinds is a lever L1 turns by picking a value; a free-text key is a prompt edit.
_PLAIN_PARAM_KINDS: frozenset[ParamKind] = frozenset({"model", "enum", "number", "bool"})


def _rf_matches_current_config(rf: RuntimeFailure, pipeline_params: PipelineParams) -> bool:
    """A failure observed under a superseded provider/model is stale evidence that mis-steers L2."""
    if not rf.node:
        return True
    current = pipeline_params.nodes.get(rf.node)
    if current is None:
        return False
    observed = rf.observed.node(rf.node).laid_keys()
    return all(observed.get(k) == getattr(current, k) for k in WHO_ANSWERS_KEYS if k in observed)


def _refusal(label: str, vf: ValidationFailure) -> str:
    allowed = ", ".join(vf.allowed[:5])
    if vf.reason is ValidationReason.OVER_CEILING:
        return f"  {label} was refused unmeasured for its length: {vf.value} at {vf.axis}, at most {allowed} allowed"
    if vf.reason in (PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING):
        came = "came back out of its tags" if vf.value.strip() else "came back empty"
        return f"  {label} was refused unmeasured: its reply {came}, at {vf.axis}"
    axis = f"axis={vf.axis} " if vf.axis is not None else ""
    return f"  {axis}value={vf.value!r} reason={vf.reason}" + (f" allowed=[{allowed}]" if allowed else "")


def _validation_block(b: PotterView) -> str:
    """One round deep, because a failure is answered in the round after it was made."""
    if not b.lineage.rounds:
        return ""
    last = b.lineage.rounds[-1]
    lines = dict.fromkeys(
        _refusal(arm_name(key, arm, last.round).label, vf)
        for key, arm in last.arms.items()
        for vf in arm.validation_failures
    )
    if not lines:
        return ""
    shown = list(lines)[:VALIDATION_RENDER_CAP]
    sec = ["L1 VALIDATION FAILURES (what the last round refused, and why):", *shown]
    if len(lines) > len(shown):
        sec.append(f"  … {len(lines) - len(shown)} more suppressed.")
    return "\n".join(sec)


def _writable(b: PotterView) -> dict[str, set[str]]:
    """Per node, the plain keys this run offers (`param_offers`), as the catalogue names them."""
    return {
        node: {o.row.key for o in offers if o.row.kind in _PLAIN_PARAM_KINDS}
        for node, offers in param_offers(b.pipeline_schema).items()
    }


def _runtime_block(b: PotterView) -> str:
    """NEW entries skip the config match: they describe the failure being heard right now."""
    runtime_failures = b.target.runtime_failures()
    if not runtime_failures:
        return ""
    round_num = b.round_num
    cutoff = round_num - RUNTIME_FAILURE_RECENCY_WINDOW + 1
    new_rfs = [rf for rf in runtime_failures if rf.first_seen_round == round_num]
    acc_rfs = [
        rf
        for rf in runtime_failures
        if rf.first_seen_round != round_num
        and rf.first_seen_round >= cutoff
        and _rf_matches_current_config(rf, b.ctx.read(Parent).point.pipeline_params)
    ]
    dropped = sum(1 for rf in runtime_failures if rf.first_seen_round < cutoff)
    if not (new_rfs or acc_rfs or dropped):
        return ""
    writable = _writable(b)
    sec = ["RUNTIME FAILURES (owner=l1 → fix it; owner=operator → flagged, not in-loop fixable):"]
    if new_rfs:
        sec.append("  NEW:")
        sec.extend(_format_runtime_failure_group(new_rfs, writable))
    if acc_rfs:
        sec.append(f"  ACCUMULATED ({len(acc_rfs)} from earlier rounds):")
        sec.extend(_format_runtime_failure_group(acc_rfs, writable))
    if dropped:
        sec.append(f"  … {dropped} older suppressed (>{RUNTIME_FAILURE_RECENCY_WINDOW} rounds).")
    return "\n".join(sec)


# Uncapped: truncating mid-list would invite L1 to re-propose a dropped config.
def _r_l1_failures(b: PotterView) -> list[Item]:
    # One item per block: the composition fences the run, so no selection splits the pair across a tag.
    return [Item(UntrustedText(blk)) for blk in (_validation_block(b), _runtime_block(b)) if blk]


def _guard_evidence(evidence: dict[str, Any]) -> str:
    """This panel is unfenced, so a text a model wrote says its size alone."""
    return "; ".join(
        f"{key}: {value}" if isinstance(value, bool | int | float) else f"{key}: ({len(str(value))} chars withheld)"
        for key, value in evidence.items()
    )


def _r_guard_breaches(b: PotterView) -> list[Item]:
    """Prompt evidence only: no escalation rule reads the stream (``escalation.py``)."""
    if not (outcomes := b.ctx.slice(L3Memory).guard_breaches):
        return []
    lines = [f"  • {o.validator_id} — {_guard_evidence(o.evidence)}" for o in outcomes]
    return trusted("\n".join(["L3 GUARD BREACHES (post-parse guards on L3's output caught thrashing):", *lines]))


def _format_runtime_failure_lines(rf: RuntimeFailure, keys: set[str]) -> list[str]:
    rate_pct = round(float(rf.degraded_rate) * 100)
    head = f"    [owner={rf.owner.value}] {rf.dominant_warning} — {rate_pct}% degraded on {rf.total_scored}"
    # The provider is the operator's lever, never L1's: shown only where the operator owns the fix.
    shown = keys | {"provider"} if rf.owner is NurseOwner.OPERATOR else keys
    observed = rf.observed.node(rf.node).laid_keys() if rf.node else {}
    cfg_parts = [f"{k}={v}" for k, v in observed.items() if k in shown]
    return [head, f"      cfg: {', '.join(cfg_parts)}"] if cfg_parts else [head]


def _format_runtime_failure_group(rfs: list[RuntimeFailure], writable: dict[str, set[str]]) -> list[str]:
    """N failures on one backend across a varying param axis are ONE discovery, collapsed to one line."""
    clusters: dict[tuple[str | None, str, str, str], list[RuntimeFailure]] = defaultdict(list)
    for rf in rfs:
        call = rf.observed.node(rf.node) if rf.node else NodeCall()
        key = (rf.node, rf.dominant_warning, call.provider or "", call.model or "")
        clusters[key].append(rf)

    out: list[str] = []
    for (node, warning, provider, model), group in clusters.items():
        first = group[0]
        # An abort names no node, so none of its captured config is a key L1 could have chosen.
        keys = writable.get(node, set()) if node is not None else set()
        if len(group) == 1:
            out.extend(_format_runtime_failure_lines(first, keys))
            continue
        on = f", model={model}" if model and "model" in keys else ""
        if provider and first.owner is NurseOwner.OPERATOR:
            on += f", provider={provider}"
        out.append(f"    [owner={first.owner.value}] x{len(group)} — dom={warning}{on}")
        varied: dict[str, set[str]] = defaultdict(set)
        for rf in group:
            for k, v in rf.observed.node(node).laid_keys().items() if node else ():
                if k in keys and k != "model":
                    varied[k].add(str(v))
        varied_parts: list[str] = []
        for k, vs in varied.items():
            if len(vs) == 1:
                varied_parts.append(f"{k}={next(iter(vs))}")
                continue
            try:
                sorted_vs = sorted(vs, key=float)
            except ValueError, TypeError:
                sorted_vs = sorted(vs)
            varied_parts.append(f"{k}∈{{{','.join(sorted_vs)}}}")
        if varied_parts:
            out.append(f"      varied: {', '.join(varied_parts)}")
    return out
