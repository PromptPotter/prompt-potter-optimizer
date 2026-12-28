"""The operator-admin read (decisions.md § 0004), never an inbound API route; a ``Stores`` is one tenant's, hence the root."""

from typing import NamedTuple

from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.money_admit import Coupon
from promptpotter.domain.money_text import budget_text, sends_text, unpriced_parts_text, usd_text
from promptpotter.domain.spend import NO_BILLS, Bills, Budget, usd_sum
from promptpotter.infrastructure.identity.accounts import is_host_account
from promptpotter.infrastructure.llm.wallet import coupon_terms
from promptpotter.infrastructure.store.account_spend import account_bill
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.layout import cycle_ledgers
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.infrastructure.store.user_store import Torn, User, read_accounts
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.errors import FileUnreadableError
from promptpotter.shared.identity import default_identity


class AccountUsage(NamedTuple):
    user_id: str
    email: str | None
    # On any key, and on the account's own.
    spent: Bills
    own: Bills
    face: Budget
    # What the host's key drew past its face: the OPERATOR's number, `/auth/coupon` never serves it.
    over: Budget
    campaigns: int
    cycles: int
    # Set means the row could not be summed and every other field is a placeholder.
    unreadable: str = ""

    @property
    def line(self) -> str:
        who = self.email or self.user_id
        if self.unreadable:
            return f"{who}: unreadable — {self.unreadable}"
        spent, own, over = self.spent, self.own, self.over
        said = [
            f"{who}: {sends_text(spent)} / {spent.tokens:,} tokens",
            f"{self.campaigns} campaigns / {self.cycles} cycles",
            "host, unmetered" if self.face.usd is None else None,
            unpriced_parts_text(spent.unread_parts) if spent.floor else None,
            f"{usd_text(own.usd)} on its own keys" if own.tokens else None,
            f"⚠ {budget_text(over)} past its coupon" if over.usd_amount or over.token_amount else None,
        ]
        return " · ".join(filter(None, said))


class InstallSpend(NamedTuple):
    """Every account on the install, the heaviest first, and what they total (an unreadable one adds nothing)."""

    accounts: list[AccountUsage]

    @property
    def lines(self) -> list[str]:
        """The totals, then each account."""
        rows = self.accounts
        if not rows:
            return ["No accounts on this install."]
        total, torn = Bills.sum(r.spent for r in rows), sum(1 for r in rows if r.unreadable)
        head = f"{len(rows)} account{'' if len(rows) == 1 else 's'}, {sends_text(total)} / {total.tokens:,} tokens"
        return [f"{head} (excludes {torn} unreadable)" if torn else head, *(r.line for r in rows)]


def read_install_spend(root: Root) -> InstallSpend:
    rows: list[AccountUsage] = []
    for account in read_accounts(root.projects_root):
        if isinstance(account.user, Torn):
            rows.append(_unreadable_row(account.workspace, account.user.why))
            continue
        try:
            campaigns = build_stores(default_identity(account.workspace.name), root=root).campaigns
            rows.append(_account_row(account.user, campaigns))
        except (OSError, FileUnreadableError) as exc:
            # A ledger that will not scan is the same row as a `user.json` that will not load.
            rows.append(_unreadable_row(account.workspace, f"{type(exc).__name__}: {exc}"))
    rows.sort(key=lambda r: (r.spent.usd, r.spent.tokens), reverse=True)
    return InstallSpend(rows)


def _unreadable_row(tenant_dir: WorkspaceDir, why: str) -> AccountUsage:
    # The dir name is the account id.
    return AccountUsage(
        user_id=tenant_dir.name,
        email=None,
        spent=NO_BILLS,
        own=NO_BILLS,
        face=Budget(),
        over=Budget(),
        campaigns=0,
        cycles=0,
        unreadable=why,
    )


def _account_row(user: User, campaigns: CampaignStore) -> AccountUsage:
    tenant_dir = campaigns.workspace
    book = ChargeBook(tenant_dir)
    host, own = (paid := account_bill(book))["host"], paid["user"]
    face = Coupon.of(book.money(), coupon_terms(host=is_host_account(user.user_id, user.email))).face
    return AccountUsage(
        user_id=user.user_id,
        email=user.email,
        spent=host.plus(own),
        own=own,
        face=face,
        over=Budget.amount(
            0.0 if face.usd is None else max(0.0, usd_sum(host.usd, -face.usd)),
            0 if face.tokens is None else max(0, host.tokens - face.tokens),
        ),
        campaigns=len(campaigns.iter_campaign_dirs()),
        cycles=sum(len(cycle_ledgers(at)) for at in campaigns.iter_campaign_dirs()),
    )
