from enum import StrEnum

from promptpotter.config.settings import settings
from promptpotter.infrastructure.identity.accounts import is_host_account
from promptpotter.infrastructure.identity.user_store import OPENING_RUN_LIMIT, User
from promptpotter.shared.worded import Worded


def run_limit(user_id: str, user: User | None) -> int:
    """The launches one account runs at once, a launch past them waiting in line: the host's the machine's ceiling,
    read live and never stored; another's its row's (*user*), one not opened yet what it opens with."""
    if is_host_account(user_id, None if user is None else user.email):
        return settings.MACHINE_RUN_CAPACITY
    return OPENING_RUN_LIMIT if user is None else user.max_concurrent_cycles


class SlotBound(StrEnum):
    """What holds a launch below the slots it is offered, as `SLOT_BOUND_WORDS` words it."""

    MACHINE = "machine"


# `{name}` stands for the served model's field of that name.
SLOT_BOUND_WORDS: Worded[SlotBound, str] = Worded(
    {
        SlotBound.MACHINE: "This account's limit of {max_concurrent_cycles} is above the machine's "
        "{ceiling}, so the machine is what binds."
    }
)
assert SLOT_BOUND_WORDS.keys() == set(SlotBound)
