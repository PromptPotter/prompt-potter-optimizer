from enum import StrEnum

from promptpotter.config.settings import settings
from promptpotter.infrastructure.identity.accounts import is_host_account
from promptpotter.infrastructure.llm.send_pacing import throttle_stall_seconds
from promptpotter.infrastructure.store.user_store import OPENING_RUN_LIMIT, User
from promptpotter.shared.worded import Worded

# "One task waited a whole window". Not a setting: the operator's knob is MACHINE_RUN_CAPACITY.
_STALL_BUDGET_S = 60.0


def resolve_run_capacity(running: int) -> int:
    ceiling = settings.MACHINE_RUN_CAPACITY
    stalled = throttle_stall_seconds()
    if stalled <= _STALL_BUDGET_S:
        return ceiling
    # Never below one, or a stalled quiet box refuses its own last slot and admits nothing again.
    return max(1, min(ceiling, running))


def run_limit(user_id: str, user: User | None) -> int:
    """The launches one account runs at once, a launch past them waiting in line: the host's the machine's ceiling,
    read live and never stored; another's its row's (*user*), one not opened yet what it opens with."""
    if is_host_account(user_id, None if user is None else user.email):
        return settings.MACHINE_RUN_CAPACITY
    return OPENING_RUN_LIMIT if user is None else user.max_concurrent_cycles


class SlotBound(StrEnum):
    """What holds a launch below the slots it is offered, as `SLOT_BOUND_WORDS` words it."""

    THROTTLE = "throttle"
    MACHINE = "machine"


# `{name}` stands for the served model's field of that name.
SLOT_BOUND_WORDS: Worded[SlotBound, str] = Worded(
    {
        SlotBound.THROTTLE: "admitting {capacity} of {ceiling} while the provider throttle is saturated",
        SlotBound.MACHINE: "This account's limit of {max_concurrent_cycles} is above the machine's "
        "{ceiling}, so the machine is what binds.",
    }
)
assert SLOT_BOUND_WORDS.keys() == set(SlotBound)
