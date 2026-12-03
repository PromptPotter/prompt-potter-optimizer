from __future__ import annotations

import enum
from collections.abc import Iterable
from typing import Any

from pydantic import Field, ValidationError

from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.spend import TokenAccount
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.hashing import stable_hash


class NurseOwner(enum.StrEnum):
    """Who heals a runtime failure."""

    # A member earns its place once a producer stamps it, which is why ``L3`` is absent.
    L1 = "l1"
    OPERATOR = "operator"


class ValidationReason(enum.StrEnum):
    """Why an L1 output was refused, the code that steers L2's healing direction."""

    # A node's param, set off the axis's resolved space or its declared shape.
    FORBIDDEN_AXIS = "forbidden_axis"
    UNKNOWN_PARAM = "unknown_param"
    TYPE_MISMATCH = "type_mismatch"
    NOT_IN_AVAILABLE_MODELS = "not_in_available_models"
    NOT_IN_PARAM_ALLOWED_VALUES = "not_in_param_allowed_values"
    # Declared by the node, refused by the chosen model: the healing move is the model.
    NOT_ACCEPTED_BY_MODEL = "not_accepted_by_model"
    # Matches a prior `RuntimeFailure.observed` row.
    REPROPOSES_KNOWN_FAILING_CONFIG = "reproposes_known_failing_config"
    # Non-fatal: the phantom node's edit is stripped and the candidate still scores.
    HALLUCINATED_NODE = "hallucinated_node"
    DROPPED_MANDATORY_PLACEHOLDER = "dropped_mandatory_placeholder"
    # Few-shot demos and pooled blocks, out of what the round offered.
    SHOT_NOT_IN_DEMO_POOL = "shot_not_in_demo_pool"
    SHOT_REPEATED = "shot_repeated"
    SHOTS_OVER_CAP = "shots_over_cap"
    NOT_IN_BLOCK_POOL = "not_in_block_pool"
    CITATION_NOT_IN_PANEL = "citation_not_in_panel"
    OVER_CEILING = "over_ceiling"
    # A role tag or a fence tag an edit adds: the reply carries markup its prompt quoted.
    INJECTED_MARKUP = "injected_markup"
    # An edit's anchor names no one span of its field's text: absent, or held twice.
    EDIT_ANCHOR_NOT_ONE_SPAN = "edit_anchor_not_one_span"
    # The generator's own reply.
    OPTIMIZER_PROMPT_PARSE_FAILURE = "optimizer_prompt_parse_failure"
    L1_PROVIDER_EMPTY_RESPONSE = "l1_provider_empty_response"
    # An L4 layout edit: on a node no layout is offered for, or one `resolve_layout_override` refuses.
    LAYOUT_NODE_NOT_L4_EDITABLE = "layout_node_not_l4_editable"
    L1_LAYOUT_UNPARSEABLE = "l1_layout_unparseable"
    L1_LAYOUT_MISSING_MANDATORY = "l1_layout_missing_mandatory"
    L1_LAYOUT_UNKNOWN_PLACEHOLDER = "l1_layout_unknown_placeholder"
    L1_LAYOUT_VOIDS_PREFIX = "l1_layout_voids_prefix"
    L1_LAYOUT_UNCHANGED_FROM_PRIOR = "l1_layout_unchanged_from_prior"
    # Invariant-detect: a collapse, counted by `collapse_counts`.
    NO_OP_VARIANT = "no_op_variant"
    DUPLICATE_VARIANT = "duplicate_variant"
    REPEAT_VARIANT = "repeat_variant"


# The collapses and the word for each, on every surface. In `domain/`: `Round` counts them
# and may not import their validator.
COLLAPSE_WORDS: dict[ValidationReason, str] = {
    ValidationReason.NO_OP_VARIANT: "no-op",
    ValidationReason.DUPLICATE_VARIANT: "duplicate",
    ValidationReason.REPEAT_VARIANT: "repeat",
}


class ValidationFailure(FrozenModel):
    """An L1 output that broke a parse-time invariant, scoring its candidate a synthetic zero."""

    # Rendered into L2's prompt as JSON (``model_dump``): a field renamed here rewrites that prompt.
    axis: str | None = Field(
        description=(
            "The parameter path that failed, ``{node_name}.{param}`` "
            "(e.g. ``llm_only.model``), or ``l1_generate.output`` for a parse or shape failure "
            "of the generator's own output; null on a whole-candidate verdict (a no-op, "
            "duplicate or repeat mutation), which no one axis carries."
        ),
    )
    value: str = Field(
        description=(
            "The offending value as rendered for the prompt; truncated to "
            "≤300 chars for raw LLM output. Always a string — original "
            "type is encoded into the rendering when relevant."
        ),
    )
    allowed: list[str] = Field(
        description=(
            "The accept-set the validator checked against. Empty list "
            "when the failure is mode-based (parse error, forbidden axis) "
            "rather than membership-based."
        ),
    )
    reason: ValidationReason


def collapse_reason(failures: Iterable[ValidationFailure]) -> str | None:
    """One per proposal, or the collapse counts would sum past the population."""
    return next((vf.reason for vf in failures if vf.reason in COLLAPSE_WORDS), None)


def collapse_counts(populations: Iterable[Iterable[ValidationFailure]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for failures in populations:
        if reason := collapse_reason(failures):
            counts[reason] = counts.get(reason, 0) + 1
    return counts


class RuntimeFailure(FrozenModel):
    """One candidate's degradation evidence from its evaluation, beside a score that stands."""

    # Rendered into L2's prompt as JSON (``model_dump``): a field renamed here rewrites that prompt.
    source: str = Field(
        description=(
            "Failure family: ``degradation`` (mid-eval DegradationCheck "
            "fired on warning-rate) or ``scoring_error_abort`` (scoring "
            "raised mid-eval and the candidate was retired)."
        ),
    )
    dominant_warning: str = Field(
        description=(
            "``{node_name}:{warning_type}`` of the most frequent warning "
            "across the candidate's measurements; the prefix selects the "
            "node whose call ``observed`` captures."
        ),
    )
    node: str | None = Field(
        description=(
            "The node whose call ``observed`` captures: the ``dominant_warning`` prefix. "
            "``None`` on a ``scoring_error_abort``, which names an error, not a node, and "
            "captures the whole document."
        ),
    )
    degraded_rate: float = Field(
        description="Fraction of scored samples that emitted any pipeline warning.",
    )
    degraded_count: int = Field(description="Sample count with at least one warning.")
    total_scored: int = Field(description="Sample count actually measured for the candidate.")
    observed: PipelineParams = Field(
        description=(
            "Snapshot of the effective params: the failing node's call alone, or an abort's whole "
            "document — the (param, value) pairs the `l1_config_not_in_runtime_failures` "
            "validator scans on subsequent rounds to reject re-proposals."
        ),
    )
    first_seen_round: int = Field(
        default=0,
        description="Round number that first recorded this failure (dedup key component).",
    )
    changes_description: str = Field(
        default="",
        description="What the originating candidate changed; informational, not a join key.",
    )
    owner: NurseOwner = Field(
        default=NurseOwner.L1,
        description=(
            "Who heals this runtime failure. Defaults to ``L1`` (a rate-based "
            "degradation L1 retunes the node config around); a deterministic-for-"
            "config break whose only fix is a locked surface (schema/model) is "
            "stamped ``OPERATOR`` so it escalates instead of churning in-loop."
        ),
    )


_NON_FATAL_REASONS = frozenset({ValidationReason.HALLUCINATED_NODE})
assert not COLLAPSE_WORDS.keys() & _NON_FATAL_REASONS


def fatal_validation_failures(failures: Iterable[ValidationFailure]) -> list[ValidationFailure]:
    return [vf for vf in failures if vf.reason not in _NON_FATAL_REASONS]


def rf_dedup_key(rf: RuntimeFailure) -> tuple[str, str, str]:
    """Canonical, so intra-cycle dedup and cross-cycle sibling-failure inheritance match."""
    return (rf.source, rf.dominant_warning, stable_hash(rf.observed.dump()))


MIN_CONTENT_CHARS = 20

RETRY_CLEAN_REASK = "clean_reask"
RETRY_SCHEMA_REPAIR = "schema_repair"


class OptimizerPromptParseError(RuntimeError):
    """Two round-trips, two accounts: ``first_*`` is the attempt that failed, the rest the repair."""

    def __init__(
        self,
        raw: str,
        error: ValidationError,
        *,
        attempts: int = 2,
        model: str | None = None,
        finish_reason: str | None = None,
        usage: TokenAccount | None = None,
        reasoning_chars: int = 0,
        first_finish_reason: str | None = None,
        first_content_chars: int | None = None,
        first: TokenAccount | None = None,
        retry_kind: str = "",
    ):
        super().__init__(
            f"Optimizer prompt response failed Pydantic validation after {attempts} attempt(s): "
            f"{error.error_count()} errors"
        )
        self.raw = raw
        self.error = error
        self.attempts = attempts
        self.model = model
        self.finish_reason = finish_reason
        # BILLED across every round-trip: `bench/llm_call.py` meters the burned spend off it.
        self.usage = usage
        self.reasoning_chars = reasoning_chars
        self.first_finish_reason = first_finish_reason
        self.first_content_chars = first_content_chars
        self.first = first
        self.retry_kind = retry_kind

    @property
    def raw_chars(self) -> int:
        return len(self.raw.strip())

    @property
    def failing_chars(self) -> int:
        return self.raw_chars if self.first_content_chars is None else self.first_content_chars

    @property
    def reproduced(self) -> bool:
        """Only meaningful after a clean re-ask."""
        first_empty = (self.first_content_chars or 0) < MIN_CONTENT_CHARS
        return self.first_finish_reason == self.finish_reason and first_empty == (
            self.raw_chars < MIN_CONTENT_CHARS
        )

    @property
    def is_empty(self) -> bool:
        """Downstream charges no candidate on this: ``finish_reason="length"`` is never degradation."""
        if self.first_finish_reason == "length":
            return False
        if self.retry_kind == RETRY_CLEAN_REASK and self.reproduced:
            return False
        return self.failing_chars < MIN_CONTENT_CHARS

    def warning_detail(self) -> dict[str, Any]:
        return {
            "retry_kind": self.retry_kind,
            "reproduced": self.reproduced if self.retry_kind == RETRY_CLEAN_REASK else None,
            "first_finish_reason": self.first_finish_reason,
            "first_content_chars": self.first_content_chars,
            "first_completion_tokens": None if self.first is None else self.first.output,
            "first_reasoning_tokens": None if self.first is None else self.first.reasoning,
            "finish_reason": self.finish_reason,
            "reasoning_chars": self.reasoning_chars,
            "raw_chars": self.raw_chars,
            "billed_reasoning_tokens": None if self.usage is None else self.usage.reasoning,
            "billed_completion_tokens": None if self.usage is None else self.usage.output,
        }

    def diagnosis(self) -> str:
        return (
            f"attempt1(finish={self.first_finish_reason} chars={self.first_content_chars} "
            f"tokens={self.first}) "
            f"retry={self.retry_kind or 'none'} "
            f"attempt2(finish={self.finish_reason} chars={self.raw_chars} "
            f"reasoning_chars={self.reasoning_chars}) "
            f"reproduced={self.reproduced if self.retry_kind == RETRY_CLEAN_REASK else 'n/a'} "
            f"billed={self.usage} model={self.model}"
        )
