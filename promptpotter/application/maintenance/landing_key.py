"""The key a data root lands under (`landing.py::LandedStamp`): derived from the shapes it stores
(`scripts/build_specs.py::derived_landing_key`), so a code move that keeps every shape keeps the
key, and shipped beside this module, so no entry hashes a schema."""

from __future__ import annotations

from functools import cache
from pathlib import Path

from promptpotter.infrastructure.store.io import read_json

SHIPPED_KEY = Path(__file__).with_name("landing_key.json")


@cache
def landing_key() -> str:
    """This code's key, as its build shipped it."""
    return str(read_json(SHIPPED_KEY)["key"])
