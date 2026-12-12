"""What an inner campaign's end makes of the outer cell that asked it (`application/inner/spawn.py::inner_end`)."""

from promptpotter.application.inner.spawn import Again, inner_end
from promptpotter.domain.phases import StopReason
from promptpotter.shared.errors import ErrorCategory

# A refusing end refuses the cell in its category: the inner run spends the outer's key and ceiling.
REFUSED = {
    StopReason.BACKEND_UNREACHABLE: ErrorCategory.CONNECTION,
    StopReason.PROVIDER_CREDIT: ErrorCategory.PROVIDER_CREDIT,
    StopReason.PROVIDER_THROTTLED: ErrorCategory.PROVIDER_THROTTLED,
    StopReason.SPEND_BUDGET: ErrorCategory.SPEND_CEILING,
    StopReason.TOKEN_BUDGET: ErrorCategory.TOKEN_CEILING,
    StopReason.HOST_ALLOWANCE: ErrorCategory.HOST_ALLOWANCE,
    StopReason.WALL_CLOCK: ErrorCategory.WALL_CLOCK,
    StopReason.PRICE_LIST_UNREACHABLE: ErrorCategory.PRICE_LIST_UNREACHABLE,
    StopReason.NO_RATE: ErrorCategory.NO_RATE,
}


def test_a_backend_hole_is_asked_once_more_and_never_a_third_time() -> None:
    # A hole graded on the first ask would score the backend's 504 as the optimizer prompt's.
    assert isinstance(inner_end(StopReason.BACKEND_HOLE, 1), Again)
    assert inner_end(StopReason.BACKEND_HOLE, 2) is None


def test_a_refusing_end_refuses_its_cell_in_its_category_at_every_ask() -> None:
    # Scored instead, a cell whose provider refused credit would grade the outer arm on no evidence.
    for reason in [*StopReason, None]:
        if reason is StopReason.BACKEND_HOLE:
            continue
        for asks in (1, 2):
            assert inner_end(reason, asks) == REFUSED.get(reason), f"{reason} after {asks} asks"
