import asyncio
import enum
import logging
import re
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Any, ClassVar, Literal, NamedTuple, get_args

from pydantic import BaseModel, ConfigDict, GetPydanticSchema, ValidationError
from pydantic_core import core_schema

#: The Account view's tabs, by key: a refusal whose remedy lives in one carries its key, and the
#: layer serving the view words it (`domain/account_words.py::ACCOUNT_TAB_INFO`).
type AccountTab = Literal["profile", "usage", "keys", "activity", "preferences", "storage", "about"]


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
    KEY_REJECTED = "KEY_REJECTED"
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
    # The program under test could not read the model's reply: the configuration's miss, on this cell alone.
    REPLY_UNPARSED = "REPLY_UNPARSED"
    # The row and its prompt are longer than the model reads: a miss on this row, whatever its neighbours did.
    INPUT_TOO_LONG = "INPUT_TOO_LONG"
    # A bound WE declared: re-measuring ends at the same place, so a repair leaves it alone.
    HALTED = "HALTED"
    UNSCOREABLE = "UNSCOREABLE"
    UNKNOWN = "UNKNOWN"


class CellUnscoreableError(RuntimeError):
    """``spent``: what the cell's steps spent before it ended, which its row files. A cell that is one send closes on
    it: ``{}`` = nothing, or already ledgered; ``None`` = unknown, holds the bound."""

    category: ErrorCategory = ErrorCategory.UNSCOREABLE

    def __init__(self, message: str, *, spent: Mapping[str, Mapping[str, object]] | None = None) -> None:
        super().__init__(message)
        self.spent = spent


class CellHaltedError(CellUnscoreableError):
    category = ErrorCategory.HALTED


class CellInfrastructureError(CellUnscoreableError):
    category = ErrorCategory.CONNECTION


class CellThrottledError(CellUnscoreableError):
    category = ErrorCategory.PROVIDER_THROTTLED


class CellSendRefusedError(CellInfrastructureError):
    def __init__(
        self, message: str, *, category: ErrorCategory, spent: Mapping[str, Mapping[str, object]] | None = None
    ) -> None:
        super().__init__(message, spent=spent)
        self.category = category


def cell_failure(
    message: str, category: ErrorCategory, *, spent: Mapping[str, Mapping[str, object]] | None = None
) -> CellUnscoreableError:
    if category is ErrorCategory.PROVIDER_THROTTLED:
        return CellThrottledError(message, spent=spent)
    if category is ErrorCategory.CONNECTION:
        return CellInfrastructureError(message, spent=spent)
    if category is ErrorCategory.HALTED:
        return CellHaltedError(message, spent=spent)
    return CellSendRefusedError(message, category=category, spent=spent)


type CellFault = Literal["inner_stopped", "producer_elsewhere", "successor_unindexed"]


def cell_fault_said(kind: ServedCode | RetiredCode | CellFault, facts: Mapping[str, object]) -> str:
    """A cell's fault as the code that refused it, or its own kind, and its facts: the one wording a failed
    cell banks, so no reader of it is handed the sentence an operator was served."""
    return f"{kind}: " + ", ".join(f"{name}={value}" for name, value in facts.items())


class CellFaultError(CellUnscoreableError):
    def __init__(self, kind: ServedCode | RetiredCode | CellFault, facts: Mapping[str, object]) -> None:
        super().__init__(cell_fault_said(kind, facts), spent={})
        self.kind, self.facts = kind, facts


# OpenRouter's (402 / 403), Anthropic's (400), OpenAI's 429 by its code (Gemini's limits say quota).
_PROVIDER_CREDIT_REFUSAL = re.compile(
    r"requires more credits|[Ii]nsufficient credits|Key limit exceeded|credit balance is too low|insufficient_quota"
)


def is_provider_credit_refusal(detail: str) -> bool:
    return _PROVIDER_CREDIT_REFUSAL.search(detail) is not None


def is_host_outage(detail: str) -> bool:
    """A host with nothing up to serve the model on, which LiteLLM says with a 400: no word on the request."""
    return "no healthy deployments" in detail


#: The JSON scalar an act's field takes, as its payload model types it.
type ActValue = str | int | float | bool


class PlainAct(BaseModel):
    """An act no kind presses (`domain/command_kinds.py::NextAct` is one that does)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    field: str = ""
    value: ActValue = ""
    reads: str = ""


#: THE served codes, each spelled once, in the group named for the status every door serves it with,
#: raised or bare (`domain/refusal.py::Refusal`): a raise naming a code no group holds fails `mypy`.
# fmt: off
type Served400 = Literal["ambiguous_id", "bad_request", "command_door_refused", "command_id_invalid",
    "idempotency_key_missing", "idempotency_key_too_long"]
type Served401 = Literal["account_gone", "credentials_doubled", "host_bearer_refused", "sign_in_required", "sign_in_unset",
    "token_malformed", "token_revoked", "token_unknown", "unauthenticated"]
type Served403 = Literal["accounts_full", "read_only"]
type Served404 = Literal["api_key_not_held", "bulletin_unknown", "command_kind_unknown",
    "command_target_not_found", "draft_not_found", "not_found", "optimizer_unknown",
    "token_not_found"]
type Served405 = Literal["method_not_allowed"]
type Served406 = Literal["not_acceptable"]
type Served409 = Literal["account_running", "answers_stood_on", "archive_writers", "arm_halt_refused",
    "bank_unreadable", "banked_searchpoint_moved", "box_log_unreadable", "campaign_ceiling_held", "campaign_exists",
    "campaign_name_taken", "campaign_not_active", "campaign_roster_unreadable", "command_cancelled", "command_id_reused",
    "command_log_unreadable", "command_rejected", "command_voided", "config_drift", "connector_moved", "cycle_busy",
    "cycle_minted_otherwise", "dataset_remeasured", "definition_unread", "diagnostic_refused", "draft_held", "export_unreadable",
    "file_unreadable", "graded", "held_elsewhere", "host_undeletable", "idempotency_key_acting",
    "idempotency_key_reused", "in_flight", "inner", "ledger_unreadable", "log_criteria_differ", "machine_busy",
    "manifest_unreadable", "no_holdout", "no_selection", "older_release", "origin_unscored", "pass_stopped", "payers_moved", "queue_expired", "quota_exceeded",
    "resolver_not_owed", "resume_diverged", "root_label_taken", "root_off_bench_set", "roster_unpinned", "ruler_unreadable", "run_declined",
    "run_ending", "run_held", "run_queued", "run_starting", "run_stopping", "selecting", "slug_collision",
    "spawner_ended", "task_uncancellable", "terms_version_stale", "tokens_full", "version_conflict"]
type Served413 = Literal["too_large"]
type Served415 = Literal["unsupported_media_type"]
type Served422 = Literal["administered_by_host", "api_key_malformed",
    "budget_unbounded", "budget_unenforceable", "budget_unpriced",
    "bulletin_posted_by_host", "campaign_config_invalid", "cell_unpriced","dataset_not_found", "dataset_panel_invalid", "dataset_unstartable",
    "extra_missing", "fold_unexpressible", "framing_over_budget", "gold_outside_contract", "host_allowance_exhausted", "host_unlisted", "host_unsigned", "ingest_failed",
    "inner_cycle_unaddressed", "model_unlisted", "model_unpriced", "no_api_key",
    "not_on_free_tier", "optimizer_overlay", "optimizer_roster_open", "optimizer_unfit_pipeline", "origin_incomplete",
    "pass_too_large", "payload_invalid", "pipeline_config_invalid", 
    "resume_declared", "roots_hold_out_none", "search_split_below_round",
    "source_incomplete", "token_scope_unheld", "token_scope_unknown",
    "unknown_provider", "wire_key_unknown"]
type Served429 = Literal["rate_limited"]
type Served500 = Literal["context_overflow", "data_root_exposed", "internal_error", "optimizer_prompt_invalid",
    "request_too_large", "sealed_keys_unopened", "stored_config_invalid"]
type Served503 = Literal["admission_gate_stuck", "backend_unreachable", "data_root_unlanded",
    "identity_not_initialised", "landing", "resolver_failed", "send_refused", "service_unavailable"]
type ServedCode = (Served400 | Served401 | Served403 | Served404 | Served405 | Served406 | Served409 | Served413 |
    Served415 | Served422 | Served429 | Served500 | Served503)
#: A code this build raises no more, kept under the status it was served with: a home that filed it
#: reads, and a kept refusal is served again as it was. Retiring a code MOVES its literal here from
#: its served group; none is ever deleted.
type Retired409 = Literal["campaign_busy", "job_unreadable", "producer_live", "queue_withdrawn", "repair_refused", "run_detached"]
type Retired422 = Literal["arms_unbound", "concurrency_above_machine", "concurrency_set_by_host", "mint_undeclared",
    "search_split_holds_no_round"]
type Retired429 = Literal["launch_contended"]
type RetiredCode = Retired409 | Retired422 | Retired429
# fmt: on
#: A FILED code (`domain/refusal.py::Refusal.code`): typed where it is built, and on disk the string
#: its door served then, checked against no table, so no code added, retired or forgotten moves the
#: landing key or refuses a file.
FiledCode = Annotated[ServedCode | RetiredCode, GetPydanticSchema(lambda _source, _handler: core_schema.str_schema())]
_ROWS: Mapping[str, tuple[ServedCode | RetiredCode, int]] = {
    code: (code, int(row.__name__[-3:]))
    for group in (ServedCode, RetiredCode)
    for row in get_args(group.__value__)
    for code in get_args(row.__value__)
}
#: Every code a home may hold, by the status it is served with.
FILED_STATUS: Mapping[str, int] = dict(_ROWS.values())


def served_row(asked: str | int) -> tuple[ServedCode | RetiredCode, int]:
    """THE answer where a refusal is served, total: a filed code and its status, or a status the
    framework raised and its class's own code. One the table does not hold is this server's own
    fault, logged by what was asked, never a status or a code guessed for it."""
    row = _ROWS.get(asked) if isinstance(asked, str) else _STATUS_ROWS.get(asked)
    if row is None:
        logger.error("%r is in no group of the served table: served as this server's own fault", asked)
        return _ROWS["internal_error"]
    return row


class PotterError[C: ServedCode = ServedCode](Exception):
    """Constructed nowhere: a refusal is raised by its status's class, the ones below, or a subclass
    of one, so `except ConflictError` reads every 409 but a refusal kept whole
    (`domain/refusal.py::RefusalError`, every run verb's), served at its code's status under no
    class of that status. A class's own code is its class attribute."""

    code: ServedCode | RetiredCode
    # What a cell it ended is filed under; UNKNOWN where its class names no cause of a cell's.
    category: ErrorCategory = ErrorCategory.UNKNOWN

    def __init__(
        self,
        message: str,
        *,
        code: C | None = None,
        details: dict[str, Any] | None = None,
        next_acts: tuple[PlainAct, ...] = (),
    ) -> None:
        assert type(self) is not PotterError, "raise the refusal's status's class"
        super().__init__(message)
        if code is not None:
            self.code = code
        self.details: dict[str, Any] = details or {}
        self.next_acts = next_acts

    @property
    def http_status(self) -> int:
        return FILED_STATUS[self.code]

    @property
    def message(self) -> str:
        return str(self)


class BadRequestError(PotterError[Served400]):
    code: Served400 = "bad_request"


class UnauthorizedError(PotterError[Served401]):
    code: Served401 = "unauthenticated"


class ForbiddenError(PotterError[Served403]):
    code: Served403 = "read_only"


class NotFoundError(PotterError[Served404]):
    code: Served404 = "not_found"


class ConflictError(PotterError[Served409]):
    code: Served409 = "version_conflict"


class OlderReleaseError(ConflictError):
    """A run a landing set aside, one it could not read whole (`landing.py::plan_landing`)."""

    code: Served409 = "older_release"

    def __init__(self, campaign_id: str, folder: Path | None) -> None:
        at = "" if folder is None else f" Its folder is {folder}."
        super().__init__(f"{campaign_id} was made with an older release, and this one does not read it.{at}")


class TooLargeError(PotterError[Served413]):
    code: Served413 = "too_large"


class UnprocessableError(PotterError[Served422]):
    """A refused value is `PayloadInvalidError`'s, whose author's type is raised; a 422 no value
    caused is a subclass of this one naming its code."""

    code: Served422 = "payload_invalid"


#: The act past every retryable refusal: the same ask, once its served wait passes.
_RETRY = PlainAct(field="Retry-After", value="seconds to wait, then ask the same again")


class RateLimitedError(PotterError[Served429]):
    """It repeats as fast as it is asked, so the trail banks none of it (`main.py::_bank_refusal`)."""

    code: Served429 = "rate_limited"

    def __init__(self, message: str, *, retry_after_s: float, code: Served429 | None = None) -> None:
        details = {"retry_after_s": round(retry_after_s, 3)}
        super().__init__(message, code=code, details=details, next_acts=(_RETRY,))
        self.retry_after_s = retry_after_s


class ServerFaultError(PotterError[Served500]):
    code: Served500 = "internal_error"


class UnavailableError(PotterError[Served503]):
    code: Served503 = "service_unavailable"


#: The code a door serves for a status raised bare by the framework (`served_row`): its class's own, and
#: the one code of a status only the framework raises.
_STATUS_ROWS: Mapping[int, tuple[ServedCode | RetiredCode, int]] = {
    _ROWS[code][1]: _ROWS[code]
    for code in (
        BadRequestError.code,
        UnauthorizedError.code,
        ForbiddenError.code,
        NotFoundError.code,
        "method_not_allowed",
        "not_acceptable",
        ConflictError.code,
        TooLargeError.code,
        "unsupported_media_type",
        UnprocessableError.code,
        RateLimitedError.code,
        ServerFaultError.code,
        UnavailableError.code,
    )
}
assert _STATUS_ROWS.keys() == {status for _code, status in _ROWS.values()}, "a status group has no code"


class SendRefusedError(PotterError[Served422 | Served503]):
    """The run ENDS on the stop ``category`` maps to (``domain/phases.py::ERROR_CATEGORY_INFO``).

    ``tab`` is the Account tab its remedy lives in, as a KEY: each surface words it
    (`domain/account_words.py::refusal_words`), so no navigation wording rides the sentence."""

    code: Served422 | Served503 = "send_refused"
    tab: AccountTab | None = None

    def __init__(self, message: str, *, category: ErrorCategory, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, details={"category": category, **(details or {})})
        self.category = category


class DatasetAccessError(NotFoundError):
    """A 404, never a 403: the existence-leak posture."""

    def __init__(self, name: str, *, research_tier: bool) -> None:
        said = f"Dataset '{name}' not found"
        if not research_tier:
            said += ". This install has no research tier: research definitions (an L4 panel among them) live in a "
            said += "source checkout's research/datasets/, which a wheel does not carry"
        super().__init__(said)
        self.name = name


class DiagnosticError(ConflictError):
    code = "diagnostic_refused"


class CycleBusyError(ConflictError):
    code = "cycle_busy"

    def __init__(
        self,
        *,
        job_id: str | None,
        status: str,
        holder_user: str | None,
        campaign_id: str,
        cycle_id: str,
        started_at: str | None,
    ) -> None:
        super().__init__(
            f"Cycle {cycle_id} of {campaign_id} already has a {status} run (job {job_id or 'unknown'}, "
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


class NoApiKeyError(SendRefusedError):
    """Refused before the wire, so nothing is billed: no key pays it (`wallet.py::paying_key`)."""

    code = "no_api_key"

    def __init__(self, *, provider: str, key: str, named: str | None, env_file: Path | None) -> None:
        own, box = f"your own {provider} key", f"the box's operator may set {key} and restart the app"
        if env_file is not None:
            box = f"put {key}=YOUR_KEY in the .env that holds your keys ({env_file}), then restart"
        if env_file is not None and (named is None or named.endswith("/host")):
            said = f"Your {provider} key is not set. Add it to this account, or {box}"
        elif named is None:
            said = f"No key is named to pay a send on {provider}. Add {own} to this account, or {box}"
        elif named.endswith("/host"):
            said = f"This campaign pays on the box's {provider} key, and it holds none. Add {own} to this account, or {box}"
        else:
            said = f"This campaign pays on own key {named}, which this account does not hold. Save it again, or add another"
        super().__init__(
            f"{said}: a setup picks one under Paid by, a started run's Resume offers it (in a terminal, "
            f"`resume --keys {provider}=NAME`).",
            category=ErrorCategory.KEY_REJECTED,
            details={"provider": provider, "key": key, "reason": LaunchRefusalReason.NO_KEY},
        )
        self.tab = "keys"


class LaunchRefusalReason(enum.StrEnum):
    """Why a launch is refused whole: `NO_KEY` is `NoApiKeyError`'s, `UNPRICED`
    `BudgetUnenforceableError`'s, the rest `HostAllowanceExhaustedError`'s."""

    USED_UP = "used_up"
    HELD = "held"
    OVER_DECLARED = "over_declared"
    NO_KEY = "no_key"
    UNPRICED = "unpriced"


class BudgetUnenforceableError(SendRefusedError):
    """Refused at the mint, so nothing is sent: a dollar ceiling binds a backend whose connector bounds no cell's
    dollars (`Connector.cells_priced`). *binds* names that ceiling, and only the run's own is one the run can drop."""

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
            details={"backend": backend, "reason": LaunchRefusalReason.UNPRICED, "binds": binds},
        )


class HostAllowanceExhaustedError(SendRefusedError):
    """The host's coupon refuses a send that draws it: at admission, or at a send in flight, where
    it ends the run ``host_allowance``."""

    code = "host_allowance_exhausted"

    def __init__(self, facts: str, *, reason: LaunchRefusalReason, provider: str | None) -> None:
        # THE remedies, said here once: every writer of *facts* states only what binds. *provider*
        # is the one whose own key would pay instead; `None` where no key of the account's would.
        remedy = (
            f"add your own {provider} key to this account to send on your own money."
            if provider is not None
            else "ask again once one of them ends."
            if reason is LaunchRefusalReason.HELD
            else "ask the host to raise this account's allowance."
        )
        said = (
            f"Lower the run's ceiling, or {remedy}"
            if reason is LaunchRefusalReason.OVER_DECLARED
            else f"{remedy[0].upper()}{remedy[1:]}"
        )
        super().__init__(
            f"{facts} {said}", category=ErrorCategory.HOST_ALLOWANCE, details={"reason": reason, "provider": provider}
        )
        self.reason = reason
        self.tab = None if provider is None else "keys"


class InputAuthor(enum.StrEnum):
    """Whose value a `PayloadInvalidError` refused, so its stop is theirs (`phases.py::REFUSAL_STOPS`):
    the operator's request or config, an optimizer's individual, a backend's or registry's answer."""

    OPERATOR = "operator"
    OPTIMIZER = "optimizer"
    BACKEND = "backend"


class PayloadInvalidError(UnprocessableError):
    """A refused value; only its author's type is raised (`REFUSED_BY`), so no raise omits it."""

    author: ClassVar[InputAuthor]

    def __init__(
        self,
        message: str,
        *,
        code: Served422 | None = None,
        details: dict[str, Any] | None = None,
        next_acts: tuple[PlainAct, ...] = (),
    ) -> None:
        assert type(self) is not PayloadInvalidError, "raise the refusal's author's type"
        super().__init__(message, code=code, details=details, next_acts=next_acts)

    @classmethod
    def refusing(
        cls, errors: Iterable[Mapping[str, Any]], *, model: type[BaseModel] | None = None, under: tuple[str, ...] = ()
    ) -> PayloadInvalidError:
        """*model* names the form a union field expects, one entry for all its branches; *under*
        locates a model validated inside a larger payload."""
        found = _located(errors, under, {} if model is None else model.model_json_schema())
        return cls(_said(found, shown=len(found)), details={"errors": found})

    @classmethod
    def validating[M: BaseModel](cls, model: type[M], fields: object, *, under: tuple[str, ...] = ()) -> M:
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
    code = "slug_collision"

    def __init__(self, slug: str, suggested: str) -> None:
        super().__init__(
            f"A dataset named '{slug}' already exists. Suggested slug: {suggested}.",
            details={"slug": slug, "suggested_slug": suggested},
        )


def _located(
    errors: Iterable[Mapping[str, Any]], under: tuple[str, ...], schema: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """Each failing field by its path and rule, never its value (a refused field may be a secret);
    a validator's own sentence where one raised; a union's branches as one entry, its form; a value
    of the wrong type, what the field holds (its description's first sentence)."""
    found: list[dict[str, Any]] = []
    defs = schema.get("$defs", {})
    for error in errors:
        depth, field = _field(schema, error["loc"], defs)
        union = depth < len(error["loc"]) and "anyOf" in field
        loc = [*under, *(str(part) for part in error["loc"][: depth if union else None])]
        said = error["ctx"]["error"] if error["type"] == "value_error" else error["msg"]
        if error["type"] == "string_pattern_mismatch":
            said = f"not of the form it takes{_FORMS.get(error['ctx']['pattern'], '')}"
        if error["type"].endswith("_type") and (holds := field.get("description")):
            said = f"{said}: {holds.split('. ')[0].rstrip('.')}."
        if not union or all(entry["loc"] != loc for entry in found):
            found.append({"loc": loc, "msg": _form(field, defs) if union else str(said)})
    return found


def _resolved(node: Mapping[str, Any], defs: Mapping[str, Any]) -> Mapping[str, Any]:
    return defs[node["$ref"].rsplit("/", 1)[-1]] if "$ref" in node else node


def _field(schema: Mapping[str, Any], loc: Iterable[object], defs: Mapping[str, Any]) -> tuple[int, Mapping[str, Any]]:
    """How much of *loc* names fields, map keys and list places, and the deepest one's schema; past it, a union's
    branch tag, which a value that is merely nullable has none of."""
    node, depth = _resolved(schema, defs), 0
    for part in loc:
        forms = [_resolved(branch, defs) for branch in node.get("anyOf", [node]) if branch.get("type") != "null"]
        named = [form["properties"][part] for form in forms if part in form.get("properties", {})]
        if not named and len(forms) == 1:
            held = forms[0].get("items" if isinstance(part, int) else "additionalProperties")
            named = [held] if isinstance(held, Mapping) else []
        if not named:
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
# The patterns a person types a value against; a spelled-out rule is no answer to one.
_FORMS = {r"^[A-Za-z0-9_-]+$": ": letters, digits, - and _ alone", r"\S": ": it is blank"}
_FORMS[r"^[a-z][a-z0-9_-]*$"] = ": a small letter, then small letters, digits, - and _"
_BOUNDS = (("minimum", "≥"), ("exclusiveMinimum", ">"), ("maximum", "≤"), ("exclusiveMaximum", "<"))


def _said(found: list[dict[str, Any]], *, shown: int) -> str:
    said = "; ".join(f"{'.'.join(e['loc'])}: {e['msg']}" if e["loc"] else e["msg"] for e in found[:shown])
    return said + (f"; and {len(found) - shown} more" if len(found) > shown else "")


def validation_reason(exc: ValidationError, *, shown: int) -> str:
    return _said(_located(exc.errors(include_input=False, include_url=False), (), {}), shown=shown)


# The one remedy for a file this build cannot read that a reader cannot repair: the landing's, a
# terminal verb alone (`gate.py`'s refusal-words scans the remedy's sentence).
_LANDED = (
    "Landing the data root names each file this build cannot read, and translates none.",
    (PlainAct(field="land-data"),),
)


class _FileRow(NamedTuple):
    code: Served409 | Served500
    remedy: str
    acts: tuple[PlainAct, ...] = ()


class FileKind(enum.Enum):
    def __init__(self, code: Served409 | Served500, remedy: str, acts: tuple[PlainAct, ...] = ()) -> None:
        self.code = code
        self.remedy = remedy
        self.acts = acts

    STORE = _FileRow("file_unreadable", "No reader repairs it.")
    BANK = _FileRow(
        "bank_unreadable",
        "No reader repairs it: delete it, and a dataset with a source re-fetches it on its next start.",
    )
    EXPORT = _FileRow("export_unreadable", "An export is disposable: re-run the cycle to export it.")
    MANIFEST = _FileRow("manifest_unreadable", *_LANDED)
    BOX_LOG = _FileRow("box_log_unreadable", *_LANDED)
    # A line this build cannot read refuses every reader of its kind.
    LEDGER = _FileRow("ledger_unreadable", *_LANDED)
    # The account's: a line it cannot take refuses every command filed and every one read.
    COMMAND_LOG = _FileRow("command_log_unreadable", *_LANDED)
    # The tenant's δ ruler: a line it cannot take refuses every ruler read.
    RULER = _FileRow("ruler_unreadable", *_LANDED)
    # 500, not 422: the request was fine and the caller cannot fix a file the server persisted.
    STORED_CONFIG = _FileRow("stored_config_invalid", "Fix the file. An upgrade's edits: CHANGELOG.md, `Breaking`.")
    # What rests under the box key (`wallet_store.py::_held_or_first_key`): no edit opens a seal.
    SEALED_KEYS = _FileRow(
        "sealed_keys_unopened",
        "Restore the box key (`BOX_KEY_FILE`), or delete what rests under it: the account's api_keys.json, its keys "
        "then re-added, or identity/spent_coupons.json, each deleted account's free allowance then full again.",
    )
    # An optimizer prompt's manifest, the install's or the operator's copy shadowing it.
    OPTIMIZER_PROMPT = _FileRow(
        "optimizer_prompt_invalid", "Fix its template: it fills only the slots its node declares."
    )


def unknown_slots_said(name: str, unknown: set[str]) -> str:
    """How a template filling a slot its node does not declare is refused, at every reader."""
    return f"template {name!r} references unknown slot(s) {sorted(unknown)}"


class FileUnreadableError(PotterError[Served409 | Served500]):
    """Never a `ValueError`: a survey reads this type by name and lists its one subject unreadable."""

    def __init__(self, kind: FileKind, *, path: str, reason: str) -> None:
        self.kind, self.code = kind, kind.code
        super().__init__(
            f"{path} is unreadable by this build ({reason}). {kind.remedy}",
            details={"path": path, "reason": reason},
            next_acts=kind.acts,
        )


class UngeneratedRequestError(ServerFaultError):
    """A request longer than the provider takes, refused before any generation: terminal, never resent, never billed."""

    category = ErrorCategory.INPUT_TOO_LONG
    # As `CellUnscoreableError.spent`.
    spent: ClassVar[Mapping[str, Mapping[str, object]]] = {}


class RequestTooLargeError(UngeneratedRequestError):
    code = "request_too_large"

    def __init__(self, *, provider_name: str, limit: int, requested: int) -> None:
        self.provider_name = provider_name
        self.limit = limit
        self.requested = requested
        super().__init__(
            f"{provider_name}: one request of {requested} tokens is past this tier's {limit} a minute, so no retry "
            "helps. Point the node's `provider` at a tier that takes it, or shorten its prompt.",
            details={"provider": provider_name},
        )


class ContextOverflowError(UngeneratedRequestError):
    code = "context_overflow"

    def __init__(self, *, provider_name: str, said: str) -> None:
        self.provider_name = provider_name
        super().__init__(
            f"{provider_name}: the prompt exceeds the model's context window: {said}",
            details={"provider": provider_name},
        )


class ResumeDivergenceError(ConflictError):
    """The run's DIVERGED stop, whose acts name the fork past it."""

    code = "resume_diverged"

    def __init__(
        self, *, round_num: int, kind: str, recorded_outcome: Any, current_outcome: Any, diagnostics: dict[str, Any]
    ) -> None:
        lines = [f"Resume divergence at round {round_num}, decision {kind!r}:", f"  recorded: {recorded_outcome}"]
        lines += [f"  current:  {current_outcome}", *(f"  {k}: {v}" for k, v in diagnostics.items())]
        super().__init__("\n".join(lines), details={"round": round_num, "decision": kind})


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
    except KeyboardInterrupt, asyncio.CancelledError, SendRefusedError:
        raise
    except Exception as exc:  # noqa: BLE001 -- the caller handles any fault by saying it
        logger.warning("%s: %s", msg, fault_said(exc)[0])
