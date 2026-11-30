from __future__ import annotations

from dataclasses import dataclass

from promptpotter.domain.cycle_paths import CyclePath
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.identity import IdentityContext


@dataclass(frozen=True)
class Account:
    """Who asks, the home Host opened for them, the sandbox they stand in; holds no store."""

    asker: IdentityContext
    root: Root
    inside: CyclePath


def open_account(asker: IdentityContext, root: Root, inside: CyclePath = ()) -> Account:
    """THE constructor of an `Account`."""
    return Account(asker, root, inside)
