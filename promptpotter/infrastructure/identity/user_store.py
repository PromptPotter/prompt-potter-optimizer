import uuid
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import Field

from promptpotter.config.paths import DELETED_DIR
from promptpotter.domain.arrangement import Arrangement
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.identity.visit_device import Device
from promptpotter.infrastructure.store.doc import Doc
from promptpotter.infrastructure.store.io import make_dirs, move_tree, remove_bare_dir
from promptpotter.infrastructure.store.lines import Log, model_line, read_rows
from promptpotter.infrastructure.store.root import Root, inner_parts
from promptpotter.shared.errors import FileUnreadableError, NotFoundError
from promptpotter.shared.identity import IdentityContext

USER_FILE = "user.json"
CONSENT_FILE = "consent.jsonl"

ConsentEvent = Literal["account_created", "signed_in", "terms_accepted"]
# What an account opens with; the host's own is the machine's ceiling, read live (`capacity.py::run_limit`).
OPENING_RUN_LIMIT = 2


class ConsentLine(FrozenModel):
    """An act the account's standing rests on; ``user_id`` is the acting principal, a delegate's own
    id in its delegator's tenant. A terms acceptance's ``at`` is SERVER-stamped, never
    client-supplied: its legal weight rests on that clock."""

    event: ConsentEvent
    user_id: str
    # The provider of a sign-in, the version a terms acceptance accepted.
    subject: str = ""
    # What a sign-in or an opening came from; unset where no request carried one.
    device: Device | None = None
    at: str


class User(FrozenModel):
    user_id: str
    tenant_id: str
    email: str | None = None
    max_concurrent_cycles: int = Field(default=OPENING_RUN_LIMIT, ge=1)
    max_campaigns_per_day: int = Field(default=1000, ge=1)
    demo_mode_enabled: bool = Field(
        default=True,
        description="Follow the host's exhibit, read-only, while nothing of the account's runs "
        "(`application/exhibit.py`). On by default; the account toggles it in its preferences.",
    )
    arrangement: Arrangement | None = Field(
        default=None, description="Where the boxes of a campaign's page stand; null until the account moves one."
    )
    keys: dict[str, str] = Field(
        default_factory=dict, description="Per provider, the key a new campaign starts on (`CampaignConfig.keys`)."
    )
    created_at: str


class UserStore(Doc[User]):
    """An opening's `save` is made under the accounts lock (`account.py::arriving`); every later edit is `update`'s."""

    def __init__(self, base_dir: Path) -> None:
        super().__init__(base_dir / USER_FILE, User)
        self._consent = Log[ConsentLine](base_dir / CONSENT_FILE, model_line)

    def update(self, change: Callable[[User], User]) -> None:
        with self.editing() as user:
            if user is None:
                raise NotFoundError(f"no account in {self.path.parent}")
            self.save(change(user))

    def record(self, line: ConsentLine) -> None:
        self._consent.append(line)

    def consent_trail(self) -> list[ConsentLine]:
        return read_rows(self._consent.path, ConsentLine.model_validate_json)

    def accepted_terms(self, principal_id: str) -> str | None:
        """The terms version *principal_id* last accepted, a fold of the trail: appended, so no
        rewrite of the account loses an acceptance."""
        accepted = None
        for line in self.consent_trail():
            if line.event == "terms_accepted" and line.user_id == principal_id:
                accepted = line.subject
        return accepted


@dataclass(frozen=True)
class Account:
    """Who asks, the home Host opened for them, the account's own tree in it and its user record: no campaign, job or
    charge. `stores.py::Stores` is one, with what it has here."""

    identity: IdentityContext
    root: Root
    # Its ruler, datasets, charges and filings: under an inner tree, its owner's.
    account_dir: WorkspaceDir
    users: UserStore


def account_dirs(projects_root: Path) -> list[WorkspaceDir]:
    """A CROSS-tenant read, so it takes the projects root: a tenant-scoped `Stores` cannot name another tenant's dir."""
    if not projects_root.is_dir():
        return []
    return sorted(WorkspaceDir(child) for child in projects_root.iterdir() if (child / USER_FILE).is_file())


def count_accounts(projects_root: Path) -> int:
    return len(account_dirs(projects_root))


class Torn(NamedTuple):
    """A ``user.json`` that would not load."""

    why: str


class AccountDir(NamedTuple):
    workspace: WorkspaceDir
    user: User | Torn


def read_accounts(projects_root: Path) -> list[AccountDir]:
    """Every cross-tenant read of WHO starts here, so one file that will not load costs its own row and no other."""
    accounts: list[AccountDir] = []
    for tenant_dir in account_dirs(projects_root):
        try:
            user = UserStore(tenant_dir).load()
        except (OSError, FileUnreadableError) as exc:
            accounts.append(AccountDir(tenant_dir, Torn(f"{type(exc).__name__}: {exc}")))
            continue
        # Gone between the listing and the read: an account that is being deleted is not one.
        if user is not None:
            accounts.append(AccountDir(tenant_dir, user))
    return accounts


def remove_account(account_dir: Path) -> None:
    """The account's part of each inner tree gone, then *account_dir*, each in one rename to where no reader and no opening
    looks: their files are the sweep's (`reaper.py::sweep_deleted`)."""
    make_dirs(deleted := account_dir.parent / DELETED_DIR)
    for part, _ in inner_parts(account_dir.parent, account_dir.name):
        move_tree(part, deleted / uuid.uuid4().hex)
        remove_bare_dir(part.parent)
    move_tree(account_dir, deleted / uuid.uuid4().hex)
