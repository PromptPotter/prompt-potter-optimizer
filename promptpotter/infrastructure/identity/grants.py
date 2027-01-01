"""The operator's identity files: where they live, the delegation grants and the blocklist.

Grants are sealed: the tenant's own API cannot write them, so a delegate can never self-escalate. The blocklist is the
operator's revoke, a courtesy control and no security boundary: a blocked person signs up again from another address."""

import logging
from dataclasses import dataclass
from pathlib import Path

from pydantic import field_serializer

from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.doc import Doc
from promptpotter.infrastructure.store.io import append_jsonl
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import FileUnreadableError
from promptpotter.shared.identity import DELEGABLE_CAPABILITIES

IDENTITY_DIR = "identity"


@dataclass(frozen=True)
class IdentityPaths:
    """The identity zone of the install *projects_root* belongs to, beside it as its jobs dir is."""

    projects_root: Path

    @property
    def root(self) -> Path:
        return self.projects_root.parent / IDENTITY_DIR

    @property
    def provider_config(self) -> Path:
        return self.root / "oidc.json"

    @property
    def blocklist(self) -> Path:
        return self.root / "blocklist.json"

    @property
    def blocklist_audit(self) -> Path:
        return self.root / "blocklist_audit.jsonl"

    @property
    def sessions_dir(self) -> Path:
        return self.root / "sessions"

    @property
    def grants(self) -> Path:
        return self.root / "grants.json"

    @property
    def grants_audit(self) -> Path:
        return self.root / "grants_audit.jsonl"

    @property
    def tokens(self) -> Path:
        return self.root / "tokens.json"

    @property
    def bulletins(self) -> Path:
        return self.root / "bulletins.json"

    @property
    def spent_coupons(self) -> Path:
        return self.root / "spent_coupons.json"


logger = logging.getLogger(__name__)


class PrincipalGrant(FrozenModel):
    """An empty ``delegated_by`` is a DENIED grant: own tenant, no command caps, never an owner."""

    delegated_by: str
    capabilities: frozenset[str]
    note: str

    @property
    def is_denied(self) -> bool:
        return not self.delegated_by

    @field_serializer("capabilities")
    def serialize_capabilities(self, capabilities: frozenset[str]) -> list[str]:
        return sorted(capabilities)


class GrantsFile(FrozenModel):
    grants: dict[str, PrincipalGrant]


def list_grants(path: Path) -> dict[str, PrincipalGrant]:
    """Absent is no grants; a file that does not validate, an empty one included, raises."""
    held = Doc(path, GrantsFile).load()
    return {} if held is None else held.grants


def read_grant(path: Path, sub_principal_user_id: str) -> PrincipalGrant | None:
    """A file that does not load refuses the identity asked for: read as none, a DENIED grant's
    sub-principal would stand as an ordinary account holding the whole owner set."""
    return list_grants(path).get(sub_principal_user_id)


def resolve_effective_capabilities(grant: PrincipalGrant, delegator_capabilities: frozenset[str]) -> frozenset[str]:
    """INTERSECTED with the delegator's own resolved set and with what a grant may carry: a
    hand-edited over-grant is clamped, not trusted, and a delegate never holds the account's keys."""
    return grant.capabilities & delegator_capabilities & DELEGABLE_CAPABILITIES


def _append_audit(audit_path: Path, **row: str | int) -> None:
    """One audit line of a grant or a block edit, stamped; written before its effect."""
    append_jsonl(audit_path, {"ts": utcnow_iso(), **row})


def grant_principal(
    paths: IdentityPaths,
    sub_principal_user_id: str,
    *,
    delegated_by_user_id: str,
    capabilities: frozenset[str],
    actor: str,
) -> None:
    """Refuses a sub-principal AS delegator and a delegator as a sub-principal, the read-time ceiling walking one level
    only, and an account as its own delegate, which would hand it its delegator's tenant as a grant (bl4.B8)."""
    if sub_principal_user_id == delegated_by_user_id:
        raise ValueError(f"cannot delegate {delegated_by_user_id!r} to itself")
    # One edit of the file (bl2.B10). The audit line lands first, so a crash leaves an intent on
    # record, never an unrecorded effect.
    doc = Doc(paths.grants, GrantsFile)
    with doc.editing() as held:
        grants = {} if held is None else held.grants
        if delegated_by_user_id in grants or any(
            standing.delegated_by == sub_principal_user_id for standing in grants.values()
        ):
            raise ValueError(
                f"cannot delegate {sub_principal_user_id!r} from {delegated_by_user_id!r}: one "
                "of them already stands on the other side of a grant (one-level delegation only)"
            )
        _append_audit(
            paths.grants_audit,
            action="grant",
            sub_principal=sub_principal_user_id,
            actor=actor,
            detail=f"by={delegated_by_user_id} caps={sorted(capabilities)}",
        )
        grant = PrincipalGrant(delegated_by=delegated_by_user_id, capabilities=capabilities, note=f"via {actor}")
        doc.save(GrantsFile(grants={**grants, sub_principal_user_id: grant}))


def revoke_principal(paths: IdentityPaths, sub_principal_user_id: str, *, actor: str) -> bool:
    doc = Doc(paths.grants, GrantsFile)
    with doc.editing() as held:
        grants = {} if held is None else held.grants
        removed = sub_principal_user_id in grants
        _append_audit(
            paths.grants_audit,
            action="revoke",
            sub_principal=sub_principal_user_id,
            actor=actor,
            detail="removed" if removed else "absent",
        )
        if removed:
            doc.save(GrantsFile(grants={k: v for k, v in grants.items() if k != sub_principal_user_id}))
    return removed


class Blocklist(FrozenModel):
    emails: list[str]


def _norm_email(email: str) -> str:
    return email.strip().lower()


def _blocked(held: Blocklist | None) -> list[str]:
    """Absent is nobody."""
    return [] if held is None else sorted({_norm_email(e) for e in held.emails if e.strip()})


def check_blocklist(path: Path, email: str | None) -> bool:
    """Invalid, an empty file included, blocks EVERYONE: absent and invalid are opposite security
    answers, and invalid is never the wider."""
    try:
        blocked = list_blocked(path)
    except FileUnreadableError:
        logger.warning("blocklist.json does not validate; treating as block-all")
        return True
    # No email claim: admitted, since entitlement is the default and the host coupon still bounds it.
    return email is not None and _norm_email(email) in blocked


def list_blocked(path: Path) -> list[str]:
    return _blocked(Doc(path, Blocklist).load())


def set_blocked(paths: IdentityPaths, email: str, *, blocked: bool, actor: str) -> None:
    """One edit of the file. The audit line lands first, so a crash leaves an intent on record, never an unrecorded
    effect."""
    if not (normalized := _norm_email(email)):
        raise ValueError("email must be non-empty")
    doc = Doc(paths.blocklist, Blocklist)
    with doc.editing() as held:
        before = _blocked(held)
        after = sorted({*before, normalized}) if blocked else [e for e in before if e != normalized]
        _append_audit(
            paths.blocklist_audit,
            action="block" if blocked else "unblock",
            email=normalized,
            actor=actor,
            before_count=len(before),
            after_count=len(after),
        )
        if after != before:
            doc.save(Blocklist(emails=after))
