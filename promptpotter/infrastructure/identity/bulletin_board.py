"""The host's bulletins and each account's dismissals (`IdentityPaths.bulletins`), a survivor:
every write is an edit of its `Doc`."""

import secrets
from pathlib import Path

from promptpotter.domain.bulletin import Bulletin, BulletinBoard
from promptpotter.infrastructure.store.doc import Doc
from promptpotter.shared.clock import utcnow_iso

_EMPTY = BulletinBoard(bulletins=(), dismissed={})


def read_board(path: Path) -> BulletinBoard:
    """Absent is an empty board; a file that does not validate raises."""
    return Doc(path, BulletinBoard).load() or _EMPTY


def post(path: Path, *, text: str, pops_up: bool) -> Bulletin:
    bulletin = Bulletin(id=secrets.token_hex(6), posted_at=utcnow_iso(), text=text, pops_up=pops_up)
    doc = Doc(path, BulletinBoard)
    with doc.editing() as held:
        board = held or _EMPTY
        doc.save(BulletinBoard(bulletins=(*board.bulletins, bulletin), dismissed=board.dismissed))
    return bulletin


def withdraw(path: Path, *, bulletin_id: str) -> bool:
    """Whether *bulletin_id* named a bulletin. Its dismissals go with it."""
    doc = Doc(path, BulletinBoard)
    with doc.editing() as held:
        board = held or _EMPTY
        kept = tuple(b for b in board.bulletins if b.id != bulletin_id)
        if len(kept) == len(board.bulletins):
            return False
        dismissed = {
            account: rest
            for account, held_ids in board.dismissed.items()
            if (rest := tuple(i for i in held_ids if i != bulletin_id))
        }
        doc.save(BulletinBoard(bulletins=kept, dismissed=dismissed))
    return True


def rekey(path: Path, *, old_id: str, new_id: str | None) -> None:
    """An account's dismissals follow its id (`accounts.py::claim_default`), or go with the
    account (``None``, `account_holdings.py::delete_account`)."""
    doc = Doc(path, BulletinBoard)
    with doc.editing() as held:
        board = held or _EMPTY
        if old_id in board.dismissed:
            dismissed = dict(board.dismissed)
            moved = dismissed.pop(old_id)
            if new_id is not None:
                dismissed[new_id] = moved
            doc.save(BulletinBoard(bulletins=board.bulletins, dismissed=dismissed))


def dismiss(path: Path, *, account_id: str, bulletin_id: str) -> bool:
    """Whether *bulletin_id* names a bulletin; dismissing one twice writes once."""
    doc = Doc(path, BulletinBoard)
    with doc.editing() as held:
        board = held or _EMPTY
        if all(b.id != bulletin_id for b in board.bulletins):
            return False
        dismissed_ids = board.dismissed.get(account_id, ())
        if bulletin_id not in dismissed_ids:
            dismissed = {**board.dismissed, account_id: (*dismissed_ids, bulletin_id)}
            doc.save(BulletinBoard(bulletins=board.bulletins, dismissed=dismissed))
    return True
