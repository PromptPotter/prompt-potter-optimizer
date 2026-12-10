"""A followed cycle names a cycle or says why none
(`promptpotter/application/cycle_addressing.py`)."""

import pytest
from pydantic import ValidationError

from promptpotter.application.cycle_addressing import ActiveSessionResponse


def test_a_followed_cycle_names_a_cycle_or_says_why_none() -> None:
    with pytest.raises(ValidationError):
        ActiveSessionResponse(hop=None, said=None)
