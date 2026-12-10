"""A refusal is a served row: its status and category are the row's (`promptpotter/domain/refusal.py`)."""

import pytest
from pydantic import ValidationError

from promptpotter.domain.refusal import Refusal
from promptpotter.shared.errors import (
    SERVED_STATUS,
    BadRequestError,
    BudgetUnenforceableError,
    ConflictError,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    NoApiKeyError,
    OperatorInputError,
    PotterError,
)


def test_a_code_is_served_with_its_rows_status_whichever_class_raises_it() -> None:
    for code, status in SERVED_STATUS.items():
        for raised in (BadRequestError, ConflictError, OperatorInputError):
            served = raised("m", code=code).http_status
            assert served == status, f"{raised.__name__} served {code} as {served}"
    with pytest.raises(ValueError, match="served nowhere"):
        PotterError("m", code="no_row_declares_it")
    with pytest.raises(ValidationError, match="served nowhere"):
        Refusal(code="no_row_declares_it", message="m", details={})


def test_a_send_refusal_serves_its_category_whichever_subclass_raises_it() -> None:
    for refused in (
        NoApiKeyError(provider="openrouter", key="OPENROUTER_API_KEY"),
        BudgetUnenforceableError(backend="harbor", binds="run"),
        HostAllowanceExhaustedError("The allowance is spent.", reason=LaunchRefusalReason.USED_UP, provider=None),
    ):
        served = Refusal.of(refused).details
        assert served.get("category") == refused.category, f"{type(refused).__name__} served {served}"
