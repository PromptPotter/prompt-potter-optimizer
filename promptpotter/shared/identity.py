from __future__ import annotations

import logging
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Literal, NamedTuple, NewType

from promptpotter.shared.errors import NotFoundError

logger = logging.getLogger(__name__)

TenantId = NewType("TenantId", str)
UserId = NewType("UserId", str)
SafeName = NewType("SafeName", str)

_SAFE_NAME_RE = re.compile(r"[a-zA-Z0-9_\-]+")
_MAX_SAFE_NAME_LEN = 64


def safe_name(raw: str) -> SafeName:
    if not raw or not _SAFE_NAME_RE.fullmatch(raw) or len(raw) > _MAX_SAFE_NAME_LEN:
        raise ValueError(
            f"Invalid identity slug: {raw!r}. "
            f"Must match [a-zA-Z0-9_-]+ with length <= {_MAX_SAFE_NAME_LEN}."
        )
    return SafeName(raw)


CAMPAIGN_STEP_CAP = "campaign.step"
CAMPAIGN_RUN_CAP = "campaign.run"
CAMPAIGN_CREATE_CAP = "campaign.create"
CAMPAIGN_BUDGET_CAP = "campaign.budget"
CAMPAIGN_LIFECYCLE_CAP = "campaign.lifecycle"
CAMPAIGN_BABYSIT_CAP = "campaign.babysit"
CAMPAIGN_LOOKAHEAD_CAP = "campaign.lookahead"

CAMPAIGN_CAP_BY_NAME: dict[str, str] = {
    "step": CAMPAIGN_STEP_CAP,
    "run": CAMPAIGN_RUN_CAP,
    "create": CAMPAIGN_CREATE_CAP,
    "budget": CAMPAIGN_BUDGET_CAP,
    "lifecycle": CAMPAIGN_LIFECYCLE_CAP,
    "babysit": CAMPAIGN_BABYSIT_CAP,
    # Its own rung: it spends the BOX's shared provider rate bucket, not a campaign budget.
    "lookahead": CAMPAIGN_LOOKAHEAD_CAP,
}

# What a grant may carry: every rung `grant-delegation` names.
DELEGABLE_CAPABILITIES = frozenset(CAMPAIGN_CAP_BY_NAME.values())
# The account's own provider keys: its owner's alone, never delegated (bl4.B6).
ACCOUNT_KEYS_CAP = "account.keys"
# The account's API tokens: minted, listed and revoked by its owner alone, so no token mints one.
ACCOUNT_TOKENS_CAP = "account.tokens"
# The account's own act (its preferences, its consent to the Terms): its owner's alone, so neither a
# delegate, a bearer nor a blocked account presses it.
ACCOUNT_SELF_CAP = "account.self"
OWNER_COMMAND_CAPABILITIES = DELEGABLE_CAPABILITIES | {
    ACCOUNT_KEYS_CAP,
    ACCOUNT_TOKENS_CAP,
    ACCOUNT_SELF_CAP,
}
_NAME_OF_CAPABILITY = {cap: name for name, cap in CAMPAIGN_CAP_BY_NAME.items()}


def capability_names(capabilities: Iterable[str]) -> list[str]:
    """The `grant-delegation` names of *capabilities*, sorted: the inverse of `capabilities_from_names`."""
    return sorted(_NAME_OF_CAPABILITY[cap] for cap in capabilities)


def capabilities_from_names(names: Iterable[str]) -> frozenset[str]:
    caps: set[str] = set()
    for raw in names:
        name = raw.strip().lower()
        if not name:
            continue
        if name not in CAMPAIGN_CAP_BY_NAME:
            raise ValueError(
                f"unknown capability {name!r}; choose from {sorted(CAMPAIGN_CAP_BY_NAME)}"
            )
        caps.add(CAMPAIGN_CAP_BY_NAME[name])
    return frozenset(caps)


# Also the tenant dir the terminal writes (`projects/default/`) until a browser claim renames it.
TERMINAL_IDENTITY_ID = "default"

# A blocked account is authenticated with an EMPTY capability set; only the dispatcher's gate acts.
AccessState = Literal["active", "blocked"]


CarrierKind = Literal["cookie", "bearer"]


class Carrier(NamedTuple):
    """What a request presented, held by its `Caller` alone, so no identity, spec or record carries
    it. Its *key* is the cookie's session id or the bearer's text."""

    kind: CarrierKind
    key: str

    def __repr__(self) -> str:
        return f"Carrier({self.kind})"


@dataclass(frozen=True)
class IdentityContext:
    user_id: UserId
    tenant_id: TenantId
    email: str | None = None
    provider: str | None = None
    access_state: AccessState = "active"
    claims: Mapping[str, object] = field(default_factory=dict)
    capabilities: frozenset[str] = field(default_factory=frozenset)
    # Stamped where the identity is built, never re-derived from `user_id`: a delegate acting
    # for the host carries the host's `user_id` and is not the host.
    host: bool = False
    # The door it came by, never its credential; ``None`` at the terminal and where auth is off.
    carried_by: CarrierKind | None = None
    # The API token a bearer came by (its id, never its text): what its acts are filed under.
    token_id: str | None = None


def default_identity(tenant_id: str = TERMINAL_IDENTITY_ID) -> IdentityContext:
    """The tenant directory is the owner, so the terminal acts as the account it names."""
    return IdentityContext(
        user_id=UserId(safe_name(tenant_id)),
        tenant_id=TenantId(safe_name(tenant_id)),
        capabilities=OWNER_COMMAND_CAPABILITIES,
        # The terminal is the box's own.
        host=True,
    )


def has_capability(identity: IdentityContext, capability: str) -> bool:
    return capability in identity.capabilities


def require_capability(identity: IdentityContext, capability: str, *, subject: str) -> None:
    """Raises 404, never 403: the existence-hiding posture (decisions.md § 0005)."""
    if has_capability(identity, capability):
        return
    logger.warning(
        "%s denied for principal %s (missing %s)",
        subject,
        acting_principal(identity).id,
        capability,
    )
    raise NotFoundError("Not found", code="not_found")


def display_name(email: str | None) -> str | None:
    if not email or "@" not in email:
        return None
    local = email.split("@", 1)[0]
    return local.replace(".", " ").replace("_", " ").title() or None


@dataclass(frozen=True)
class Principal:
    """Who issued an act: the id an audit joins on, and the name a surface shows for it."""

    id: str
    display: str


#: The engine acting on its own: a resume's repair, a divergence fork.
SYSTEM_PRINCIPAL = Principal("system", "system")


def acting_principal(identity: IdentityContext) -> Principal:
    """A delegate acts as ITSELF in its delegator's account, so it is never shown as the owner."""
    claimed = identity.claims.get("principal")
    if isinstance(claimed, str) and claimed and claimed != identity.user_id:
        return Principal(claimed, claimed)
    return Principal(identity.user_id, display_name(identity.email) or identity.user_id)


@dataclass(frozen=True)
class Asker:
    """Who asked an act kept past its request (a queued launch's): its principal, a delegate's own
    account, and the door and token it came by, never what it was let do, which its account answers
    again at the act (`identity/accounts.py::identity_of_asker`)."""

    principal: str
    carried_by: CarrierKind | None
    token_id: str | None

    @classmethod
    def of(cls, identity: IdentityContext) -> Asker:
        return cls(acting_principal(identity).id, identity.carried_by, identity.token_id)
