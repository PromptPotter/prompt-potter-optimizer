from __future__ import annotations

import asyncio
import enum
import logging
import re
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from typing import Any, ClassVar, Literal

from pydantic import BaseModel, ConfigDict, ValidationError

from promptpotter.shared.account_tabs import AccountTab

logger = logging.getLogger(__name__)


class ErrorCategory(enum.StrEnum):
    CLIENT = "CLIENT"
    # A 4xx naming a request parameter: the arm that sent its value is REFUSED, never broken.
    PARAMETER_REFUSED = "PARAMETER_REFUSED"
    SERVER = "SERVER"
    CONNECTION = "CONNECTION"
    # Refusals no retry clears: a hole, like CONNECTION, since every later cell meets the same one.
    PROVIDER_CREDIT = "PROVIDER_CREDIT"
    PROVIDER_THROTTLED = "PROVIDER_THROTTLED"
    SPEND_CEILING = "SPEND_CEILING"
    TOKEN_CEILING = "TOKEN_CEILING"
    # Not SPEND_CEILING: the campaign's ceiling is the operator's; this is the host's coupon.
    HOST_ALLOWANCE = "HOST_ALLOWANCE"
    WALL_CLOCK = "WALL_CLOCK"
    # Never sent, so not CONNECTION: the backend the cell would have reached is untouched.
    PRICE_LIST_UNREACHABLE = "PRICE_LIST_UNREACHABLE"
    # Not SPEND_CEILING: no amount of room admits a send no rate bounds.
    NO_RATE = "NO_RATE"
    PIPELINE = "PIPELINE"
    # A bound WE declared: re-measuring ends at the same place, so a repair leaves it alone.
    HALTED = "HALTED"
    UNSCOREABLE = "UNSCOREABLE"
    UNKNOWN = "UNKNOWN"


class CellUnscoreableError(RuntimeError):
    """``spent``: ``{}`` = already ledgered or never sent; ``None`` = unknown, holds the bound."""

    category: ErrorCategory = ErrorCategory.UNSCOREABLE

    def __init__(self, message: str, *, spent: Mapping[str, Mapping[str, object]] | None) -> None:
        super().__init__(message)
        self.spent = spent


class CellHaltedError(CellUnscoreableError):
    category = ErrorCategory.HALTED


class CellInfrastructureError(CellUnscoreableError):
    category = ErrorCategory.CONNECTION


class CellThrottledError(CellUnscoreableError):
    """``BackendClient.run_query`` catches it and re-sends the cell under ``Backpressure``."""

    category = ErrorCategory.PROVIDER_THROTTLED


class CellSendRefusedError(CellInfrastructureError):
    def __init__(
        self,
        message: str,
        *,
        category: ErrorCategory,
        spent: Mapping[str, Mapping[str, object]] | None,
    ) -> None:
        super().__init__(message, spent=spent)
        self.category = category


def cell_failure(
    message: str, category: ErrorCategory, *, spent: Mapping[str, Mapping[str, object]] | None
) -> CellUnscoreableError:
    if category is ErrorCategory.PROVIDER_THROTTLED:
        return CellThrottledError(message, spent=spent)
    if category is ErrorCategory.CONNECTION:
        return CellInfrastructureError(message, spent=spent)
    return CellSendRefusedError(message, category=category, spent=spent)


# OpenRouter's (402 / 403), Anthropic's (400), OpenAI's 429 by its code (Gemini's limits say quota).
_PROVIDER_CREDIT_REFUSAL = re.compile(
    r"requires more credits|[Ii]nsufficient credits|Key limit exceeded|credit balance is too low"
    r"|insufficient_quota"
)


def is_provider_credit_refusal(detail: str) -> bool:
    return _PROVIDER_CREDIT_REFUSAL.search(detail) is not None


#: The JSON scalar an act's field takes, as its payload model types it.
type ActValue = str | int | float | bool


class PlainAct(BaseModel):
    """What an error carries past it: an act no kind presses, a declared *field* set to *value* or
    a file it *reads*; `domain/command_kinds.py::NextAct` is the act, naming the kind a door
    presses by its row, and `domain/refusal.py::Refusal` serves every error's as that."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    field: str = ""
    value: ActValue = ""
    reads: str = ""


#: THE served codes, each by the status every door serves it with: a code is one row here, raised
#: (`PotterError.http_status`) or served bare (`domain/refusal.py::Refusal`), and a code outside it
#: refuses at its raise. A row holds no acts, which each refusal computes for itself.
_SERVED_BY_STATUS = {
    400: "ambiguous_id bad_request command_door_refused command_id_invalid idempotency_key_missing "
    "idempotency_key_too_long",
    401: "credentials_doubled host_bearer_refused sign_in_required token_malformed token_revoked "
    "token_unknown unauthenticated",
    403: "accounts_full read_only",
    404: "api_key_not_held block_pack_not_found bulletin_unknown command_kind_unknown "
    "command_target_not_found draft_not_found not_found optimizer_unknown provider_not_configured "
    "provider_unknown snippet_not_found token_not_found",
    405: "method_not_allowed",
    409: "account_running archive_writers arm_halt_refused arm_off_bench_set arm_taken "
    "bank_unreadable banked_searchpoint_moved block_pack_collision block_pack_invalid "
    "block_pack_repeats block_snippet_held campaign_ceiling_held campaign_ceiling_unshared "
    "campaign_exists campaign_not_active campaign_roster_unreadable command_cancelled "
    "command_id_reused command_log_unreadable command_rejected command_voided config_drift "
    "connector_moved cycle_busy cycle_minted_otherwise definition_unread diagnostic_refused "
    "draft_held export_unreadable file_unreadable graded head_to_head_busy held_elsewhere "
    "host_undeletable idempotency_key_acting idempotency_key_reused in_flight inner job_unreadable "
    "ledger_unreadable machine_busy manifest_unreadable no_holdout no_manifest no_selection "
    "origin_unscored pass_stopped producer_live quota_exceeded resolver_not_owed resume_diverged "
    "roster_unpinned ruler_unreadable run_declined run_detached run_ending run_held run_queued "
    "run_starting run_stopping selecting slug_collision spawner_ended task_uncancellable "
    "terms_version_stale tokens_full version_conflict",
    413: "too_large",
    422: "administered_by_host api_key_malformed archive_home_owned_by_install arm_bench_unsplit "
    "arm_unpriced budget_unbounded budget_unenforceable budget_unpriced bulletin_posted_by_host "
    "campaign_config_invalid cell_unpriced concurrency_above_machine concurrency_set_by_host "
    "coupling_refused dataset_not_found dataset_panel_invalid dataset_unstartable extra_missing "
    "fold_unexpressible host_allowance_exhausted host_unsigned ingest_failed "
    "inner_cycle_unaddressed model_below_reasoning_floor model_unlisted model_unpriced no_api_key "
    "not_on_free_tier optimizer_overlay optimizer_roster_open optimizer_unfit_pipeline "
    "origin_incomplete pass_too_large payload_invalid pipeline_config_invalid "
    "reasoning_effort_refused reclaim_names_no_dataset resume_declared search_split_below_round "
    "search_split_holds_no_round snippet_unchanged source_incomplete spend_cap_below_round "
    "token_scope_unheld token_scope_unknown unknown_provider wire_key_unknown",
    429: "launch_contended rate_limited",
    500: "context_overflow data_root_exposed internal_error optimizer_prompt_invalid "
    "request_too_large sealed_keys_unopened stored_config_invalid",
    503: "admission_gate_stuck backend_unreachable data_root_unlanded identity_not_initialised "
    "landing resolver_failed send_refused service_unavailable",
}
SERVED_STATUS: Mapping[str, int] = {
    code: status for status, codes in _SERVED_BY_STATUS.items() for code in codes.split()
}


def served_status(code: str) -> int:
    if (status := SERVED_STATUS.get(code)) is None:
        raise ValueError(f"{code!r} is served nowhere: declare its status in `SERVED_STATUS`")
    return status


class PotterError(Exception):
    """Its status is its code's row (`SERVED_STATUS`), whichever class raises it."""

    http_status: int
    code: str = "internal_error"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
        next_acts: tuple[PlainAct, ...] = (),
    ) -> None:
        super().__init__(message)
        if code is not None:
            self.code = code
        self.details: dict[str, Any] = details or {}
        self.next_acts = next_acts
        self.http_status = served_status(self.code)

    @property
    def message(self) -> str:
        return str(self)


class SendRefusedError(PotterError):
    """The run ENDS on the stop ``category`` maps to (``domain/phases.py::ERROR_CATEGORY_INFO``).

    ``tab`` is the Account tab its remedy lives in, as a KEY: each surface words it
    (`domain/account_words.py::refusal_words`), so no navigation wording rides the sentence."""

    code = "send_refused"
    tab: AccountTab | None = None

    def __init__(self, message: str, *, category: ErrorCategory) -> None:
        super().__init__(message, details={"category": category})
        self.category = category


class BadRequestError(PotterError):
    code = "bad_request"


class UnauthorizedError(PotterError):
    code = "unauthenticated"


class NotFoundError(PotterError):
    code = "not_found"


class DatasetAccessError(NotFoundError):
    """A 404, never a 403: the existence-leak posture. Where no research tier is in reach (a wheel),
    every not-found says so alike, since a research name is not found there by construction."""

    def __init__(self, name: str, *, research_tier: bool) -> None:
        said = f"Dataset '{name}' not found"
        if not research_tier:
            said += (
                ". This install has no research tier: research definitions (an L4 panel among "
                "them) live in a source checkout's research/datasets/, which a wheel does not carry"
            )
        super().__init__(said)
        self.name = name


class ConflictError(PotterError):
    code = "version_conflict"


class DiagnosticError(PotterError):
    code = "diagnostic_refused"


class TaskUncancellableError(ConflictError):
    """A task whose act no command cancels, refused before any of its jobs is touched."""

    code = "task_uncancellable"


class IdempotencyKeyReusedError(PotterError):
    """A key a ledger already holds for another act: a retry names the act it retries."""

    code = "idempotency_key_reused"


class MachineBusyError(PotterError):
    """The holder may be the caller's OWN run, so the message stays neutral."""

    code = "machine_busy"

    def __init__(
        self,
        *,
        holding: str,
        holder_user: str,
        started_at: str | None,
    ) -> None:
        super().__init__(
            "Every run slot on this machine is taken. Try again once one finishes.",
            details={
                "holding": holding,
                "holder_user": holder_user,
                "started_at": started_at,
            },
        )


class CycleBusyError(PotterError):
    code = "cycle_busy"

    def __init__(
        self,
        *,
        job_id: str,
        status: str,
        holder_user: str,
        campaign_id: str,
        cycle_id: str,
        started_at: str | None,
    ) -> None:
        super().__init__(
            f"Cycle {cycle_id} of {campaign_id} already has a {status} run (job {job_id}, "
            f"started {started_at or 'not yet'}). Pause or cancel it, or wait for it to finish.",
            details={
                "job_id": job_id,
                "status": status,
                "holder_user": holder_user,
                "campaign_id": campaign_id,
                "cycle_id": cycle_id,
                "started_at": started_at,
            },
        )


class QuotaExceededError(PotterError):
    """A user-scoped limit refused a request — 409, a state a retry does not change, as against
    ``PayloadInvalidError``'s 422 for a malformed or unowned request. Only a retryable refusal
    serves 429 (`RateLimitedError`). Both map to one HTTP response through the ``PotterError`` seam."""

    http_status = 409


#: The act past every retryable refusal: the same ask, once its served wait passes.
_RETRY = PlainAct(field="Retry-After", value="seconds to wait, then ask the same again")


class RateLimitedError(QuotaExceededError):
    """A refusal a retry after ``retry_after_s`` passes: it repeats as fast as it is asked, so the
    trail banks none of it (`main.py::_bank_refusal`). It alone serves 429, with `Retry-After`."""

    http_status = 429

    def __init__(self, message: str, *, retry_after_s: float, code: str = "rate_limited") -> None:
        super().__init__(code=code, message=message, next_acts=(_RETRY,))
        self.retry_after_s = retry_after_s
        self.details = {"retry_after_s": round(retry_after_s, 3)}


class NoApiKeyError(SendRefusedError):
    """Refused before the wire, so nothing is billed: neither the account nor the box holds a key."""

    code = "no_api_key"

    def __init__(self, *, provider: str, key: str) -> None:
        message = (
            f"No {provider} key is held by this account or this box. Add "
            f"your own {provider} key to this account, or the box's operator sets {key} and "
            "restarts the app."
        )
        super().__init__(message, category=ErrorCategory.CLIENT)
        self.tab = "keys"
        self.details = {"provider": provider, "key": key, "reason": LaunchRefusalReason.NO_KEY}


class LaunchRefusalReason(enum.StrEnum):
    """Why a launch is refused whole: `NO_KEY` is `NoApiKeyError`'s, `UNPRICED`
    `BudgetUnenforceableError`'s, the rest `HostAllowanceExhaustedError`'s."""

    USED_UP = "used_up"
    HELD = "held"
    OVER_DECLARED = "over_declared"
    NO_KEY = "no_key"
    UNPRICED = "unpriced"


class BudgetUnenforceableError(SendRefusedError):
    """Refused at the mint, so nothing is sent: a dollar ceiling binds a backend whose connector
    bounds no cell's dollars (`Connector.cells_priced`). *binds* names that ceiling, and only the
    run's own is one the run can drop."""

    code = "budget_unenforceable"

    def __init__(self, *, backend: str, binds: Literal["run", "allowance"]) -> None:
        remedy = (
            "Drop the dollar cap and bound the run in tokens (`budget: {usd: unbounded, tokens: N}`), "
            "or run it on a backend that prices its cells."
            if binds == "run"
            else "Run it on a backend that prices its cells, or ask the host to run it: the "
            "host's own runs draw no allowance."
        )
        ceiling = "the run's dollar ceiling" if binds == "run" else "the host's allowance"
        super().__init__(
            f"No rate bounds what a {backend} cell may cost, so {ceiling} cannot be enforced on "
            f"it and nothing was sent. {remedy}",
            category=ErrorCategory.NO_RATE,
        )
        self.details = {
            "backend": backend,
            "reason": LaunchRefusalReason.UNPRICED,
            "binds": binds,
        }


class HostAllowanceExhaustedError(SendRefusedError):
    """The host's coupon refuses a send that draws it: at admission, or at a send in flight, where
    it ends the run ``host_allowance``."""

    code = "host_allowance_exhausted"

    def __init__(self, facts: str, *, reason: LaunchRefusalReason, provider: str | None) -> None:
        # THE remedies, said here once: every writer of *facts* states only what binds. *provider*
        # is the one whose own key would pay instead; `None` where no key of the account's would.
        remedy = (
            "ask the host to raise this account's allowance."
            if provider is None
            else f"add your own {provider} key to this account to send on your own money."
        )
        said = (
            f"Lower the run's ceiling, or {remedy}"
            if reason is LaunchRefusalReason.OVER_DECLARED
            else f"{remedy[0].upper()}{remedy[1:]}"
        )
        super().__init__(f"{facts} {said}", category=ErrorCategory.HOST_ALLOWANCE)
        self.reason = reason
        self.tab = None if provider is None else "keys"
        self.details = {"reason": reason, "provider": provider}


class ContentTooLargeError(PotterError):
    code = "too_large"


class InputAuthor(enum.StrEnum):
    """Whose value a `PayloadInvalidError` refused, so its stop is theirs (`phases.py::REFUSAL_STOPS`):
    the operator's request or config, an optimizer's individual, a backend's or registry's answer."""

    OPERATOR = "operator"
    OPTIMIZER = "optimizer"
    BACKEND = "backend"


class PayloadInvalidError(PotterError):
    """A refused value; only its author's type is raised (`REFUSED_BY`), so no raise omits it."""

    code = "payload_invalid"
    author: ClassVar[InputAuthor]

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
        next_acts: tuple[PlainAct, ...] = (),
    ) -> None:
        assert type(self) is not PayloadInvalidError, "raise the refusal's author's type"
        super().__init__(message, code=code, details=details, next_acts=next_acts)

    @classmethod
    def refusing(
        cls,
        errors: Iterable[Mapping[str, Any]],
        *,
        model: type[BaseModel] | None = None,
        under: tuple[str, ...] = (),
    ) -> PayloadInvalidError:
        """*model* names the form a union field expects, one entry for all its branches; *under*
        locates a model validated inside a larger payload."""
        found = _located(errors, under, {} if model is None else model.model_json_schema())
        return cls(_said(found, shown=len(found)), details={"errors": found})

    @classmethod
    def validating[M: BaseModel](
        cls, model: type[M], fields: object, *, under: tuple[str, ...] = ()
    ) -> M:
        """A payload a terminal or a host built, refused in the words the REST body's 422 carries."""
        try:
            return model.model_validate(fields)
        except ValidationError as exc:
            raise cls.refusing(exc.errors(), model=model, under=under) from exc


class OperatorInputError(PayloadInvalidError):
    author = InputAuthor.OPERATOR


class OptimizerOutputError(PayloadInvalidError):
    author = InputAuthor.OPTIMIZER


class BackendAnswerError(PayloadInvalidError):
    author = InputAuthor.BACKEND


REFUSED_BY = {t.author: t for t in (OperatorInputError, OptimizerOutputError, BackendAnswerError)}
assert REFUSED_BY.keys() == set(InputAuthor)


class SlugTakenError(ConflictError):
    """A new definition's name a tier already holds, refused before anything is kept."""

    def __init__(self, slug: str, suggested: str) -> None:
        super().__init__(
            f"A dataset named '{slug}' already exists. Suggested slug: {suggested}.",
            code="slug_collision",
            details={"slug": slug, "suggested_slug": suggested},
        )
        self.slug = slug
        self.suggested = suggested


def _located(
    errors: Iterable[Mapping[str, Any]], under: tuple[str, ...], schema: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """Each failing field by its path and rule, never its value (a refused field may be a secret);
    a validator's own sentence where one raised; a union's branches as one entry, its form."""
    found: list[dict[str, Any]] = []
    defs = schema.get("$defs", {})
    for error in errors:
        depth, field = _field(schema, error["loc"], defs)
        union = depth < len(error["loc"]) and "anyOf" in field
        loc = [*under, *(str(part) for part in error["loc"][: depth if union else None])]
        said = error["ctx"]["error"] if error["type"] == "value_error" else error["msg"]
        if not union or all(entry["loc"] != loc for entry in found):
            found.append({"loc": loc, "msg": _form(field, defs) if union else str(said)})
    return found


def _resolved(node: Mapping[str, Any], defs: Mapping[str, Any]) -> Mapping[str, Any]:
    return defs[node["$ref"].rsplit("/", 1)[-1]] if "$ref" in node else node


def _field(
    schema: Mapping[str, Any], loc: Iterable[object], defs: Mapping[str, Any]
) -> tuple[int, Mapping[str, Any]]:
    """How much of *loc* names fields, and the deepest one's schema; past it, a union's branch tag."""
    node, depth = _resolved(schema, defs), 0
    for part in loc:
        branches = [
            _resolved(branch, defs).get("properties", {}) for branch in node.get("anyOf", [node])
        ]
        if not (named := [fields[part] for fields in branches if part in fields]):
            break
        node, depth = _resolved(named[0], defs), depth + 1
    return depth, node


def _form(node: Mapping[str, Any], defs: Mapping[str, Any]) -> str:
    """The form *node* admits, in a reader's words: each branch of a union, a number's bounds."""
    node = _resolved(node, defs)
    if "anyOf" in node:
        return " or ".join(_form(branch, defs) for branch in node["anyOf"])
    if "const" in node or "enum" in node:
        return " or ".join(map(str, node.get("enum", [node.get("const")])))
    kind = node.get("type") or f"a {node.get('title', 'mapping')}"
    bounds = "".join(f" {sign} {node[k]}" for k, sign in _BOUNDS if k in node)
    return _NOUNS.get(kind, kind) + bounds


_NOUNS = {"integer": "a count", "number": "a number", "string": "a text"}
_BOUNDS = (("minimum", "≥"), ("exclusiveMinimum", ">"), ("maximum", "≤"), ("exclusiveMaximum", "<"))


def _said(found: list[dict[str, Any]], *, shown: int) -> str:
    said = "; ".join(
        f"{'.'.join(e['loc'])}: {e['msg']}" if e["loc"] else e["msg"] for e in found[:shown]
    )
    return said + (f"; and {len(found) - shown} more" if len(found) > shown else "")


def validation_reason(exc: ValidationError, *, shown: int) -> str:
    return _said(_located(exc.errors(include_input=False, include_url=False), (), {}), shown=shown)


class ServiceUnavailableError(PotterError):
    code = "service_unavailable"


# The one remedy for a file this build cannot read that a reader cannot repair: the landing's, a
# terminal verb alone (`gate.py`'s refusal-words scans the remedy's sentence).
_LANDED = (
    "Landing the data root drops run data this build cannot read, and refuses a survivor it "
    "cannot.",
    (PlainAct(field="land-data"),),
)


class FileKind(enum.Enum):
    """What a file the store refuses whole IS: its code, remedy and the acts past it, said
    here once."""

    def __init__(self, code: str, remedy: str, acts: tuple[PlainAct, ...] = ()) -> None:
        self.code = code
        self.remedy = remedy
        self.acts = acts

    STORE = ("file_unreadable", "No reader repairs it.")
    BANK = (
        "bank_unreadable",
        "No reader repairs it: delete it, and a dataset with a source re-fetches it on its next "
        "start.",
    )
    EXPORT = ("export_unreadable", "An export is disposable: re-run the cycle to export it.")
    # The landing drops the run it belongs to whole.
    MANIFEST = ("manifest_unreadable", *_LANDED)
    JOB = ("job_unreadable", *_LANDED)
    # A line this build cannot read refuses every reader of its kind.
    LEDGER = ("ledger_unreadable", *_LANDED)
    # The account's: a line it cannot take refuses every command filed and every one read.
    COMMAND_LOG = ("command_log_unreadable", *_LANDED)
    # The tenant's δ ruler: a line it cannot take refuses every ruler read.
    RULER = ("ruler_unreadable", *_LANDED)
    # 500, not 422: the request was fine and the caller cannot fix a file the server persisted.
    STORED_CONFIG = ("stored_config_invalid", "Fix the file.")
    # An account's sealed keys (`wallet_store.py::TenantApiKeyStore`): no edit opens a seal.
    SEALED_KEYS = (
        "sealed_keys_unopened",
        "Restore the box key (`BOX_KEY_FILE`), or delete the account's api_keys.json and re-add "
        "its keys.",
    )
    # An optimizer prompt's manifest, the install's or the operator's copy shadowing it.
    OPTIMIZER_PROMPT = (
        "optimizer_prompt_invalid",
        "Fix its template: it fills only the slots its node declares.",
    )


def unknown_slots_said(name: str, unknown: set[str]) -> str:
    """How a template filling a slot its node does not declare is refused, at every reader."""
    return f"template {name!r} references unknown slot(s) {sorted(unknown)}"


class FileUnreadableError(PotterError):
    """THE refusal of a file this build cannot read, carrying its path and its `FileKind`: no reader
    yields its bytes as a dict or reads past them. Never a `ValueError`: a survey reads this type
    by name and lists its one subject unreadable, and every other door answers it as itself."""

    def __init__(self, kind: FileKind, *, path: str, reason: str) -> None:
        self.kind = kind
        super().__init__(
            f"{path} is unreadable by this build ({reason}). {kind.remedy}",
            details={"path": path, "reason": reason},
            next_acts=kind.acts,
        )

    @property
    def code(self) -> str:  # type: ignore[override]  # derived from `kind`, its one holder
        return self.kind.code


class UngeneratedRequestError(PotterError):
    """A request refused before any generation: terminal, never resent, never billed."""


class RequestTooLargeError(UngeneratedRequestError):
    code = "request_too_large"

    def __init__(
        self,
        *,
        provider_name: str,
        limit: int,
        requested: int,
    ) -> None:
        self.provider_name = provider_name
        self.limit = limit
        self.requested = requested
        super().__init__(
            f"{provider_name}: single request exceeds tier TPM cap "
            f"(limit={limit}, requested={requested}). Retrying will not help — "
            f"the request alone is larger than the per-minute token allowance.\n"
            f"This is one optimizer (L1) call; n_variants is the per-round candidate "
            f"count (parallel calls), NOT a single-request lever — lowering it does "
            f"not shrink this request. Biggest lever first:\n"
            f"  - point the optimizer node `provider` in "
            f"`promptpotter/assets/optimizers/potter/pipeline.yaml` at a tier whose per-minute cap "
            f"exceeds {requested} tokens (e.g. OpenRouter, or a paid Groq tier) — "
            f"the free Groq on_demand tier caps at {limit}\n"
            f"  - or shorten the optimizer prompt (the dataset's task.md).",
            details={"provider": provider_name},
        )


class ContextOverflowError(UngeneratedRequestError):
    """The provider refused the prompt as past the model's window."""

    code = "context_overflow"

    def __init__(self, *, provider_name: str, said: str) -> None:
        self.provider_name = provider_name
        super().__init__(
            f"{provider_name}: the prompt exceeds the model's context window: {said}",
            details={"provider": provider_name},
        )


class ResumeDivergenceError(PotterError):
    """The run's DIVERGED stop, whose acts name the fork past it."""

    code = "resume_diverged"

    def __init__(
        self,
        *,
        round_num: int,
        kind: str,
        recorded_outcome: Any,
        current_outcome: Any,
        diagnostics: dict[str, Any] | None = None,
    ) -> None:
        self.round_num = round_num
        self.kind = kind
        self.recorded_outcome = recorded_outcome
        self.current_outcome = current_outcome
        self.diagnostics = diagnostics or {}
        super().__init__(self._format(), details={"round": round_num, "decision": kind})

    def _format(self) -> str:
        lines = [
            f"Resume divergence at round {self.round_num}, decision {self.kind!r}:",
            f"  recorded: {self.recorded_outcome}",
            f"  current:  {self.current_outcome}",
        ]
        for k, v in self.diagnostics.items():
            lines.append(f"  {k}: {v}")
        return "\n".join(lines)


class PromptCompositionError(Exception):
    """The run halts with ``RENDER_ERROR`` rather than sending a degraded prompt."""


class OptimizerTimeoutError(TimeoutError):
    """The run halts with ``OPTIMIZER_TIMEOUT``; any other timeout is a crash."""


def is_error_result(result: Mapping[str, Any]) -> bool:
    """``predicted == "ERROR"`` is a display token and ``error`` a message: neither detects."""
    return result.get("error_category") is not None


def fault_said(exc: BaseException) -> tuple[str, str | None]:
    """A fault as its sentence: its first non-blank line, else its class name, and the lines after it."""
    message, _, detail = (str(exc).strip() or type(exc).__name__).partition("\n")
    return message, detail or None


@contextmanager
def graceful(msg: str) -> Iterator[None]:
    """A handled fault is said once, as its sentence: a traceback is for a fault nobody handled."""
    try:
        yield
    except (KeyboardInterrupt, asyncio.CancelledError, SendRefusedError):
        raise
    except Exception as exc:  # noqa: BLE001 -- the caller handles any fault by saying it
        logger.warning("%s: %s", msg, fault_said(exc)[0])
