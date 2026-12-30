"""The host's exhibit: the one campaign an account reads outside its own tenant.

`EXHIBIT_CAMPAIGN` names it in the host's account; a signed-in, unblocked account with "Try & learn"
on (`User.demo_mode_enabled`) reads its subjects off the host's stores, built with no capability, so
nothing acts on it and no read offers an act (`command_kinds.py::filable`). A command keeps the
caller's stores, where the exhibit is not found.
"""

from dataclasses import replace
from pathlib import Path

from promptpotter.application.account import account_or_opening
from promptpotter.config.settings import settings
from promptpotter.infrastructure.identity.accounts import host_user_id
from promptpotter.infrastructure.identity.user_store import USER_FILE
from promptpotter.infrastructure.store.io import STAMP_FILE
from promptpotter.infrastructure.store.layout import campaign_root_dir_for
from promptpotter.infrastructure.store.root import tenant_workspace
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.identity import default_identity


def exhibit_stores(stores: Stores) -> Stores | None:
    """The host's stores, read-only, where this caller follows the exhibit; ``None`` where none is named or active, the
    host has no account yet, the caller is the host or blocked, or its switch is off."""
    host = host_user_id(stores.projects_root) if settings.EXHIBIT_CAMPAIGN else None
    if (
        host is None
        or host == stores.identity.tenant_id
        or stores.campaigns.inside
        or stores.identity.access_state == "blocked"
        or not account_or_opening(stores).demo_mode_enabled
    ):
        return None
    reader = replace(default_identity(tenant_id=host), capabilities=frozenset(), host=False)
    host_stores = build_stores(
        reader, root=stores.root, projects_root=stores.projects_root, reaches=settings.EXHIBIT_CAMPAIGN
    )
    exhibit = host_stores.campaigns.load_campaign(settings.EXHIBIT_CAMPAIGN)
    return host_stores if exhibit is not None and exhibit.active else None


def exhibit_marks(stores: Stores) -> tuple[Path, ...]:
    """Every file whose write may turn the exhibit on or off for this caller (`exhibit_stores`): its own account's, and
    the named campaign's stamp. A host whose first sign-in opens its account while the caller waits names no file yet:
    it is heard at the next wake."""
    host = host_user_id(stores.projects_root) if settings.EXHIBIT_CAMPAIGN else None
    if host is None or host == stores.identity.tenant_id or stores.campaigns.inside:
        return ()
    exhibit = campaign_root_dir_for(tenant_workspace(stores.projects_root, host), settings.EXHIBIT_CAMPAIGN)
    return stores.account_dir / USER_FILE, exhibit / STAMP_FILE


def read_stores(stores: Stores, root_campaign_id: str | None) -> Stores:
    """The stores a read answers from, decided by its address's root campaign
    (`Subject.root_campaign_id`), never a leaf or a filter: the exhibit's where the root is the
    exhibit and the caller follows it (`exhibit_stores`), else the caller's own."""
    if root_campaign_id is None or root_campaign_id != settings.EXHIBIT_CAMPAIGN:
        return stores
    return exhibit_stores(stores) or stores
