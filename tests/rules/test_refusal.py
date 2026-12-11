"""A refusal is a served row: its status and category are the row's (`promptpotter/domain/refusal.py`)."""

from promptpotter.domain.refusal import Refusal
from promptpotter.shared.errors import (
    BadRequestError,
    BudgetUnenforceableError,
    ConflictError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
    NotFoundError,
    OperatorInputError,
    ServerFaultError,
    UnauthorizedError,
    UnavailableError,
)


def test_a_status_class_takes_only_its_statuss_codes_and_a_code_serves_its_rows_status() -> None:
    # The type is the fact: each ignore is unused, so `mypy` fails, once its class takes another status's code.
    BadRequestError("m", code="host_bearer_refused")  # type: ignore[arg-type]
    UnauthorizedError("m", code="bad_request")  # type: ignore[arg-type]
    NotFoundError("m", code="read_only")  # type: ignore[arg-type]
    ConflictError("m", code="data_root_unlanded")  # type: ignore[arg-type]
    OperatorInputError("m", code="campaign_roster_unreadable")  # type: ignore[arg-type]
    UnavailableError("m", code="machine_busy")  # type: ignore[arg-type]  # a 409 raised bare passed here once
    ServerFaultError("m", code="too_large")  # type: ignore[arg-type]
    # Built, a code is typed; FILED, it is the string its door served then, read against no table.
    Refusal(code="no_row_declares_it", message="m", details={})  # type: ignore[arg-type]
    filed = Refusal.model_validate({"code": "zz_never_served", "message": "m", "details": {}})
    assert (
        str(filed.code) == "zz_never_served" and Refusal.model_json_schema()["properties"]["code"]["type"] == "string"
    )


def test_a_send_refusal_serves_its_category_whichever_subclass_raises_it() -> None:
    for refused in (
        NoApiKeyError(provider="openrouter", key="OPENROUTER_API_KEY"),
        BudgetUnenforceableError(backend="harbor", binds="run"),
        HostAllowanceExhaustedError("The allowance is spent.", reason=LaunchRefusalReason.USED_UP, provider=None),
    ):
        served = Refusal.of(refused).details
        assert served.get("category") == refused.category, f"{type(refused).__name__} served {served}"
