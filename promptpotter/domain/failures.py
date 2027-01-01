import enum
from collections.abc import Iterable
from typing import Any, Literal

from pydantic import Field, ValidationError

from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.spend import StepUsage, TokenAccount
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
    # An element a reply adds under a name its node takes none by, and a declared one it emptied of its text.
    ELEMENT_NAME_REFUSED = "element_name_refused"
    DECLARED_ELEMENT_EMPTIED = "declared_element_emptied"
    NOT_IN_AVAILABLE_MODELS = "not_in_available_models"
    NOT_IN_PARAM_ALLOWED_VALUES = "not_in_param_allowed_values"
    # Declared by the node, refused by the chosen model: the healing move is the model.
    NOT_ACCEPTED_BY_MODEL = "not_accepted_by_model"
    # Matches a prior `RuntimeFailure.observed` row.
    REPROPOSES_KNOWN_FAILING_CONFIG = "reproposes_known_failing_config"
    # Non-fatal: the phantom node's edit is stripped and the candidate still scores.
    HALLUCINATED_NODE = "hallucinated_node"
    DROPPED_MANDATORY_PLACEHOLDER = "dropped_mandatory_placeholder"
    UNKNOWN_PLACEHOLDER = "unknown_placeholder"
    # Few-shot demos, out of what the round offered.
    SHOT_NOT_IN_DEMO_POOL = "shot_not_in_demo_pool"
    SHOT_REPEATED = "shot_repeated"
    SHOTS_OVER_CAP = "shots_over_cap"
    OVER_CEILING = "over_ceiling"
    # A role tag or a fence tag an edit adds: the reply carries markup its prompt quoted.
    INJECTED_MARKUP = "injected_markup"
    # A recombination spec's main or donor names no measured individual, or its main no population member.
    RECOMBINATION_PARENT_UNKNOWN = "recombination_parent_unknown"
    # A recombination spec's donor gives none of the loci the two differ on, or more than `most_donated`.
    RECOMBINATION_TAKE_OUT_OF_RANGE = "recombination_take_out_of_range"
    # The generator's own reply.
    OPTIMIZER_PROMPT_PARSE_FAILURE = "optimizer_prompt_parse_failure"
    L1_PROVIDER_EMPTY_RESPONSE = "l1_provider_empty_response"
    # Invariant-detect: a collapse, counted by `collapse_counts`.
    NO_OP_VARIANT = "no_op_variant"
    DUPLICATE_VARIANT = "duplicate_variant"


# The collapses and the word for each, on every surface. In `domain/`: `Round` counts them
# and may not import their validator.
COLLAPSE_WORDS: dict[ValidationReason, str] = {
    ValidationReason.NO_OP_VARIANT: "no-op",
    ValidationReason.DUPLICATE_VARIANT: "duplicate",
}


class ValidationFailure(FrozenModel):
    """An L1 output that broke a parse-time invariant, scoring its candidate a synthetic zero."""

    # Rendered into L2's prompt as JSON (``model_dump``): a field renamed here rewrites that prompt.
    axis: str | None = Field(description="The failed path ``{node}.{param}``; null on a whole-candidate verdict.")
    value: str = Field(description="The offending value as rendered for the prompt, at most 300 characters.")
    allowed: list[str] = Field(
        default_factory=list, description="The accept-set checked against; empty on a mode-based failure."
    )
    reason: ValidationReason


def failure_text(failure: ValidationFailure) -> str:
    """What broke, then what is allowed there, whole; a line that cuts it loses its end first."""
    at = "" if failure.axis is None else f"{failure.axis}: "
    allowed = f", allowed: {', '.join(failure.allowed)}" if failure.allowed else ""
    return f"{at}{failure.reason}{allowed} (got {failure.value!r})"


def collapse_reason(failures: Iterable[ValidationFailure]) -> str | None:
    """One per proposal, or the collapse counts would sum past the population."""
    return next((vf.reason for vf in failures if vf.reason in COLLAPSE_WORDS), None)


def collapse_counts(populations: Iterable[Iterable[ValidationFailure]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for failures in populations:
        if reason := collapse_reason(failures):
            counts[reason] = counts.get(reason, 0) + 1
    return counts


class RunHealthStop(FrozenModel):
    """What the bench's run-health rules read of a walk they stopped, beside a score that stands."""

    source: Literal["degradation", "scoring_error_abort"] = Field(
        description="A rate of broken cells, or cells that kept raising."
    )
    dominant_warning: str = Field(
        description="``{node}:{code}`` of the most frequent warning; an abort's last error, which names no node."
    )
    degraded_count: int = Field(description="How many cells broke.")
    total_scored: int = Field(description="How many cells the walk had taken.")
    owner: NurseOwner = Field(
        description="Who heals it: ``L1`` retunes a node's config around a rate, and a break only a locked surface "
        "(schema, model) fixes is the ``OPERATOR``'s."
    )

    @property
    def degraded_rate(self) -> float:
        return self.degraded_count / self.total_scored

    @property
    def aborted(self) -> bool:
        return self.source == "scoring_error_abort"

    @property
    def node(self) -> str | None:
        return None if self.aborted else self.dominant_warning.split(":", 1)[0]


class RuntimeFailure(RunHealthStop):
    """A broken arm's reading, with what it ran."""

    observed: PipelineParams = Field(description="The failing node's call alone, or an abort's whole document.")
    first_seen_round: int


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


class ReplyParseError(RuntimeError):
    """Two round-trips, two accounts: ``first_*`` is the attempt that failed, the rest the repair."""

    def __init__(
        self,
        raw: str,
        error: ValidationError,
        *,
        spent: StepUsage,
        attempts: int = 2,
        reasoning_chars: int | None = None,
        first_finish_reason: str | None = None,
        first_content_chars: int | None = None,
        first: TokenAccount | None = None,
        retry_kind: str = "",
    ):
        super().__init__(
            f"The model's reply failed validation after {attempts} attempt(s): {error.error_count()} errors"
        )
        self.raw = raw
        self.error = error
        self.attempts = attempts
        # BILLED across every round-trip; its model and stop are the last one's.
        self.spent = spent
        self.usage = spent.used
        self.finish_reason = spent.finish_reason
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
        return self.first_finish_reason == self.finish_reason and first_empty == (self.raw_chars < MIN_CONTENT_CHARS)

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
            f"attempt1(finish={self.first_finish_reason} chars={self.first_content_chars} tokens={self.first}) "
            f"retry={self.retry_kind or 'none'} attempt2(finish={self.finish_reason} chars={self.raw_chars} "
            f"reasoning_chars={self.reasoning_chars}) "
            f"reproduced={self.reproduced if self.retry_kind == RETRY_CLEAN_REASK else 'n/a'} billed={self.usage} "
            f"model={self.spent.model}"
        )
