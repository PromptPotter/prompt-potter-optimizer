from __future__ import annotations

from dataclasses import dataclass

from promptpotter.domain.cycle_paths import CyclePath
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.identity import IdentityContext


@dataclass(frozen=True)
class Account:
    """Who asks, the home Host opened for them, the sandbox they stand in, and the one campaign
    it reads where it follows another tenant's (``None``: the tenant's own); holds no store."""

    asker: IdentityContext
    root: Root
    inside: CyclePath
    reaches: str | None


def open_account(
    asker: IdentityContext, root: Root, inside: CyclePath = (), reaches: str | None = None
) -> Account:
    """THE constructor of an `Account`."""
    return Account(asker, root, inside, reaches)
