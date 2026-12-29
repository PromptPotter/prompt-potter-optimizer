"""What the host tells every account: the host posts a bulletin, each account reads and dismisses it."""

from pathlib import Path

from pydantic import Field

from promptpotter.domain.bulletin import Bulletin
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.identity import bulletin_board
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.identity.user_store import Account
from promptpotter.shared.errors import NotFoundError, OperatorInputError


class ServedBulletin(StrictModel):
    id: str
    posted_at: str
    text: str
    pops_up: bool = Field(description="Opens on its own until the account dismisses it.")
    dismissed: bool = Field(description="This account dismissed it.")


class AccountBulletins(StrictModel):
    bulletins: list[ServedBulletin] = Field(description="Newest first.")


def _board(account: Account) -> Path:
    return IdentityPaths(account.root.projects_root).bulletins


def account_bulletins(account: Account) -> AccountBulletins:
    board = bulletin_board.read_board(_board(account))
    dismissed = set(board.dismissed.get(str(account.identity.user_id), ()))
    return AccountBulletins(
        bulletins=[
            ServedBulletin(id=b.id, posted_at=b.posted_at, text=b.text, pops_up=b.pops_up, dismissed=b.id in dismissed)
            for b in reversed(board.bulletins)
        ]
    )


def _require_host(account: Account) -> None:
    if not account.identity.host:
        raise OperatorInputError(
            "Only whoever runs this box posts or withdraws a bulletin.", code="bulletin_posted_by_host"
        )


def post_bulletin(account: Account, *, text: str, pops_up: bool) -> Bulletin:
    _require_host(account)
    return bulletin_board.post(_board(account), text=text, pops_up=pops_up)


def withdraw_bulletin(account: Account, bulletin_id: str) -> None:
    _require_host(account)
    if not bulletin_board.withdraw(_board(account), bulletin_id=bulletin_id):
        raise NotFoundError(f"No bulletin {bulletin_id!r} was posted.", code="bulletin_unknown")


def dismiss_bulletin(account: Account, bulletin_id: str) -> None:
    account_id = str(account.identity.user_id)
    if not bulletin_board.dismiss(_board(account), account_id=account_id, bulletin_id=bulletin_id):
        raise NotFoundError(f"No bulletin {bulletin_id!r} was posted.", code="bulletin_unknown")
