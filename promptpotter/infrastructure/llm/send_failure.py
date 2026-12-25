"""``httpx`` is imported where a failure is READ, never with this module: callers load it unsent."""

import ssl
from collections.abc import Mapping
from typing import Any

from promptpotter.infrastructure.llm.spend_book import Booked, SendOutcome, replied
from promptpotter.shared.errors import ErrorCategory, SendRefusedError, UngeneratedRequestError

# What a cell's send ends it on, never a score: the program never saw the provider answer.
NOT_THE_PROMPT = frozenset(
    {
        ErrorCategory.PROVIDER_THROTTLED,
        ErrorCategory.PROVIDER_CREDIT,
        ErrorCategory.KEY_REJECTED,
        ErrorCategory.CONNECTION,
        ErrorCategory.SERVER,
    }
)


class FailedSendError(Exception):
    """A send closed failed; ``outcome`` is what its close decided, the category every reader takes."""

    # The cell's sends that closed unread, set once by its door (`BackendClient.run_query`); ``None``: none counted.
    unread_sends: int | None = None
    # What the cell's steps spent before it, as `CellUnscoreableError.spent`.
    spent: Mapping[str, Mapping[str, object]] | None = None
    # What the cell cost, as its reply's `data` says it, laid by the same door; ``None``: no reply said.
    paid: Mapping[str, Any] | None = None

    def __init__(self, outcome: SendOutcome, booked: Booked | None = None) -> None:
        said = outcome.detail[:500]
        super().__init__(said if outcome.status is None else f"HTTP {outcome.status}: {said}")
        self.outcome = outcome
        # What its attempts booked, as `openai_compat.py::OpenAICompatibleClient._admitted_send` closed each.
        self.booked = Booked() if booked is None else booked


def failed_send(exc: BaseException) -> SendOutcome:
    if isinstance(exc, FailedSendError):
        return exc.outcome
    if isinstance(exc, SendRefusedError):
        return SendOutcome(sent=False, may_have_billed=False, failure=exc.category, detail=str(exc))
    if isinstance(exc, UngeneratedRequestError):
        # It carries the provider's refusal as its cause.
        return SendOutcome(sent=True, may_have_billed=False, failure=ErrorCategory.CLIENT, detail=str(exc))
    if (carried := _failed_status(exc)) is not None:
        status, carrier = carried
        resp = getattr(carrier, "response", None)
        body = getattr(resp, "text", None)
        return replied(
            status,
            headers=getattr(resp, "headers", None),
            said=body if isinstance(body, str) else str(exc),
            reported=None,
        )
    left = not _never_sent(exc)
    broke = _connection_broke(exc)
    transport = not left or broke or _names_no_reply(exc)
    return SendOutcome(
        sent=left,
        may_have_billed=left,
        failure=ErrorCategory.CONNECTION if transport else ErrorCategory.UNKNOWN,
        resendable=not left or broke,
        detail=f"{type(exc).__name__}: {exc}",
    )


def _never_sent(exc: BaseException) -> bool:
    import httpx

    seen: BaseException | None = exc
    while seen is not None:
        if isinstance(seen, httpx.ConnectError | httpx.ConnectTimeout | httpx.PoolTimeout):
            return True
        seen = seen.__cause__ or seen.__context__
    return False


def _connection_broke(exc: BaseException) -> bool:
    """Never a timeout: there the provider may still be generating."""
    import httpx

    seen: BaseException | None = exc
    while seen is not None:
        if isinstance(seen, httpx.TimeoutException | TimeoutError):
            return False
        if isinstance(
            seen, httpx.ReadError | httpx.WriteError | httpx.RemoteProtocolError | ssl.SSLError | ConnectionError
        ):
            return True
        seen = seen.__cause__ or seen.__context__
    return False


_NO_REPLY_ERRORS = frozenset({"APIConnectionError", "LMTransportError"})


def _names_no_reply(exc: BaseException) -> bool:
    """Read by class name through the bases: no such client library is a dependency here."""
    import httpx

    return isinstance(exc, httpx.TransportError) or any(base.__name__ in _NO_REPLY_ERRORS for base in type(exc).__mro__)


def _failed_status(exc: BaseException) -> tuple[int, BaseException] | None:
    """A no-reply error carries none: litellm stamps a failed connection with a 500 nobody sent."""
    import httpx

    seen: BaseException | None = exc
    while seen is not None:
        if _names_no_reply(seen):
            return None
        for name in ("status_code", "status"):
            if isinstance(status := getattr(seen, name, None), int):
                return status, seen
        if isinstance(seen, httpx.HTTPStatusError):
            return seen.response.status_code, seen
        seen = seen.__cause__
    return None
