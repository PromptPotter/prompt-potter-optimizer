"""The key a data root lands under (`landing.py::LandedStamp`): derived from the shapes it stores,
so a code move that keeps every shape keeps the key. The root that derives it keeps it filed by the
package's bytes (`config/paths.py::LANDING_KEYS_DIR`, under `store/root.py::Root.home`), so an entry
on unchanged code hashes no schema."""

from __future__ import annotations

import hashlib
import sys
from functools import cache
from pathlib import Path

import pydantic

from promptpotter.config.paths import LANDING_KEYS_DIR
from promptpotter.infrastructure.data_root import KINDS, row_schema
from promptpotter.infrastructure.store.io import read_text_optional, write_text
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.hashing import stable_hash

_PACKAGE = Path(__file__).resolve().parents[2]


@cache
def derived_landing_key() -> str:
    """Every row's patterns, fate and shape, a ledger's every record kind's: a move in any is what a
    landing has to land, and a migration ships under the reshape it lands (decisions.md § 0011)."""
    return stable_hash({kind.name: row_schema(kind) for kind in KINDS}, length=16)


@cache
def _code_digest() -> str:
    """What the derived key is a function of: the package's bytes and its schema builder's version."""
    held = hashlib.sha256(f"{sys.version}|{pydantic.VERSION}".encode())
    for path in sorted(_PACKAGE.rglob("*.py")):
        held.update(path.relative_to(_PACKAGE).as_posix().encode())
        held.update(path.read_bytes())
    return held.hexdigest()[:32]


def landing_key(root: Root) -> str:
    """This code's key, filed under *root* once derived."""
    filed = root.home / LANDING_KEYS_DIR / _code_digest()
    if key := read_text_optional(filed).strip():
        return key
    write_text(filed, key := derived_landing_key())
    return key
