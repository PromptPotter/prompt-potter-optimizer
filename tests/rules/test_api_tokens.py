"""A token's row naming a scope no grant may carry never loads
(`promptpotter/infrastructure/identity/tokens.py`)."""

import pytest
from pydantic import ValidationError

from promptpotter.infrastructure.identity.tokens import ApiToken
from promptpotter.shared.identity import ACCOUNT_KEYS_CAP, ACCOUNT_TOKENS_CAP, CAMPAIGN_STEP_CAP


def test_a_tokens_row_naming_a_scope_no_grant_may_carry_never_loads() -> None:
    row = {"id": "t", "user_id": "u", "name": "n", "created_at": "2026-01-01"}
    for scopes in ([ACCOUNT_KEYS_CAP], [ACCOUNT_TOKENS_CAP], [""], [CAMPAIGN_STEP_CAP, "admin"]):
        with pytest.raises(ValidationError):
            ApiToken.model_validate({**row, "scopes": scopes})
    assert ApiToken.model_validate({**row, "scopes": [CAMPAIGN_STEP_CAP]}).scopes == {CAMPAIGN_STEP_CAP}
