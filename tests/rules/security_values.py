"""Values the security rules and edges both read."""

from collections.abc import Callable

from promptpotter.infrastructure.identity import sealing
from promptpotter.shared.errors import FileUnreadableError


def _seal_refuses(read: Callable[[], object]) -> bool:
    try:
        read()
    except FileUnreadableError, sealing.SealError:
        return True
    return False
