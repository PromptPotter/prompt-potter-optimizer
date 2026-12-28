import asyncio
import contextlib
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator, Mapping, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

import httpx

from promptpotter.config.paths import MACHINE_DIR
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import (
    BackendUnreachableError,
    CellConnector,
    InProcessRun,
    InProcessWorkload,
    PricedPair,
    ReplyReader,
    data_envelope,
)
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import NodeSpendBound, PipelineNode
from promptpotter.domain.records.provider import BackendWarningRecord
from promptpotter.domain.run_handles import PressWait
from promptpotter.domain.spend import KeySource
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm import send_pacing
from promptpotter.infrastructure.llm.base import KEEPALIVE_OPTIONS
from promptpotter.infrastructure.llm.send_failure import FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import (
    Backpressure,
    SendBudget,
    Wake,
    drawn_budget,
    give_back_wait,
    loop_now,
)
from promptpotter.infrastructure.llm.spend_book import (
    UNREAD_SEND,
    Admission,
    CallLabel,
    HeldOut,
    ReportedSpend,
    SendBound,
    SendOutcome,
    admitted,
    replied,
    reserved,
    room,
)
from promptpotter.infrastructure.llm.wallet import cells_paid_by
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.io import HeldLock, await_lock, handed_unless
from promptpotter.shared.errors import (
    BackendAnswerError,
    CellThrottledError,
    CellUnscoreableError,
    ErrorCategory,
    cell_failure,
)
from promptpotter.shared.tls import tls_context

_OUTAGE_POLL_S = 5.0
# How long a cell, or a seat's start, waits for a backend that stopped answering; a cell's own clock may end it sooner.
_OUTAGE_WAIT_S = 600.0
_HTTP_TIMEOUT_S = 30.0
# Under uvicorn's 5 s `timeout_keep_alive`: at httpx's own 5 s a pooled socket the server is closing
# is reused, and the send breaks with `ReadError` 0-1 s after it went out.
_KEEPALIVE_EXPIRY_S = 2.0

# reply data -> (what it billed, `None` = reports nothing; caller's read).
type CellBilling[S] = Callable[[dict[str, Any]], tuple[ReportedSpend | None, S]]
# The 4xx a backend answers a model that generated nothing gradeable with: answered, so billed.
_ANSWERED_STATUSES = frozenset({422})
CELL = CallLabel("backend_cell", "backend")


logger = logging.getLogger(__name__)


async def _reachable_within(connector: CellConnector, endpoint: str | None, down_since: float) -> bool:
    pause = run_scope().pause
    while loop_now() - down_since < _OUTAGE_WAIT_S:
        if pause is not None and pause.pause_requested():
            raise asyncio.CancelledError("backend outage wait aborted")
        started = loop_now()
        await asyncio.sleep(_OUTAGE_POLL_S)
        answered = await connector.unreachable(endpoint) is None
        give_back_wait(loop_now() - started)
        if answered:
            return True
    return False


async def _pressed[T](
    connector: CellConnector, endpoint: str | None, ask: Callable[[], Awaitable[T]], press: PressWait
) -> T:
    started = loop_now()
    try:
        async with asyncio.timeout(press.left_s):
            return await ask()
    except TimeoutError:
        raise BackendUnreachableError(connector.name, connector.base_url(endpoint)) from None
    finally:
        press.left_s -= loop_now() - started


async def first_answer[T](connector: CellConnector, endpoint: str | None, ask: Callable[[], Awaitable[T]]) -> T:
    """*ask*, a run's question to its backend before its first cell: a launch's fails at once, a press's
    past its one wait (`RunScope.press`); a seat's waits an outage out as a cell does, warned on the ledger of the run
    that asked for it and said meanwhile on the line of the cell it is asked for (`RunScope.cell_line`)."""
    down_since: float | None = None
    while True:
        try:
            return (
                await ask() if (press := run_scope().press) is None else await _pressed(connector, endpoint, ask, press)
            )
        except BackendUnreachableError as down:
            if run_scope().spawner is None or connector.unconfigured(endpoint) is not None:
                raise
            if down_since is None:
                down_since = loop_now()
                warned = BackendWarningRecord(
                    kind="transport_error", attempt=1, max_attempts=1, wait_s=_OUTAGE_WAIT_S, detail=str(down)
                )
                append_record(warned)
            if (line := run_scope().cell_line) is not None:
                line.waits = str(down)
            try:
                if not await _reachable_within(connector, endpoint, down_since):
                    raise
            finally:
                if line is not None:
                    line.waits = None


def _reply_data(resp: httpx.Response, read: ReplyReader) -> dict[str, Any] | None:
    try:
        body = resp.json()
    except ValueError:
        return None
    if not isinstance(body, dict):
        return None
    return read(body)


def stopwatch() -> Callable[[], float]:
    """A cell's seconds so far: the one read of the wall a cell's `step_timings` and `total_time` come from."""
    started = time.monotonic()
    return lambda: time.monotonic() - started


def _clock(data: dict[str, Any], spent_s: float) -> None:
    data["total_time"] = spent_s
    data["step_timings"] = {data["terminal_node"]: spent_s}


@dataclass
class UnreadSends:
    """A cell's sends that left and closed with their bill unread, the one that answered aside."""

    count: int = 0

    def closed(self, admission: Admission) -> None:
        self.count += admission.booked.unread_sends


@dataclass
class CellSends:
    """One cell's resends, each warned on its ledger: a run the API server hosts has no console."""

    query: str
    budget: SendBudget
    unread: UnreadSends = field(default_factory=UnreadSends)
    recovered: bool = False
    # Its backend closed it unanswered and refuses a resend: asked once more, as a judge's lost reply is.
    asked_again: bool = False
    down_since: float | None = None

    def warn(self, kind: str, *, wait_s: float, resending: bool = False, **extra: Any) -> None:
        append_record(
            BackendWarningRecord(
                kind=kind,
                attempt=self.budget.attempt - resending,
                max_attempts=self.budget.attempts,
                wait_s=float(wait_s),
                query=self.query,
                **extra,
            )
        )

    def wait_after(self, outcome: SendOutcome, cause: str) -> float | None:
        if not outcome.resendable:
            return None
        return self.budget.resend_wait(f"backend cell {self.query!r}", cause)


@dataclass(frozen=True)
class _Answered[S]:
    """A send whose answer stands: no resend follows it."""

    outcome: SendOutcome
    data: dict[str, Any] | None
    spent: S


@dataclass(frozen=True)
class _Resend:
    """A send to make again once `wait_s` has passed (0: at once)."""

    wait_s: float


@dataclass(frozen=True)
class _Unreachable:
    """A send that never reached the backend: what the transport raised, and the outcome it closed at."""

    error: httpx.TransportError
    outcome: SendOutcome


class MachineSlots:
    def __init__(self, jobs_dir: Path, name: str, capacity: int) -> None:
        self._root = jobs_dir / MACHINE_DIR / name
        self._capacity = capacity

    async def _wait(self, *names: str) -> HeldLock:
        """The first of *names* the kernel hands over as its holder lets go or dies, or a pause."""
        started, pause = loop_now(), run_scope().pause
        handed = await_lock(*(self._root / f"{name}.lock" for name in names))
        held = await (handed if pause is None else handed_unless(handed, pause.pause_requested, *pause.rung_by))
        give_back_wait(loop_now() - started)
        if held is None:
            raise asyncio.CancelledError("machine-slot wait aborted")
        return held

    @asynccontextmanager
    async def hold(self) -> AsyncIterator[None]:
        # One turn at a time: without it a run armed to the pool's depth holds every slot all round.
        turn = await self._wait("turn")
        try:
            slot = await self._wait(*map(str, range(self._capacity)))
        finally:
            turn.release()
        try:
            yield
        finally:
            slot.release()


class CellsOut(Protocol):
    def out(self) -> int: ...


class _Sending(set[CellsOut]):
    """The phases sending to one machine; `freed` rings as one lands calls or leaves."""

    def __init__(self) -> None:
        super().__init__()
        self.freed = Wake()


# Every scoring phase this process holds, by the machine it sends to: the ceiling is the machine's,
# so the inner runs an outer holds at once share one count of it.
_SENDING: dict[tuple[str, str], _Sending] = {}


class BackendClient[C: CellConnector]:
    def __init__(
        self, connector: C, *, endpoint: str | None, workload: InProcessWorkload, jobs_dir: Path, home: Path
    ) -> None:
        """*home* is the data root whose price lists and model cards bound the cells it sends."""
        if (unset := connector.unconfigured(endpoint)) is not None:
            raise BackendUnreachableError(connector.name, "", unset)
        self._connector = connector
        self._home = home
        self._endpoint = endpoint
        self.base_url = connector.base_url(endpoint)
        self._machine = (connector.name, self.base_url)
        self.workload = workload
        self.backpressure = Backpressure("cells")
        self._guard = connector.session_factory()
        self.http = httpx.AsyncClient(
            timeout=_HTTP_TIMEOUT_S,
            headers=connector.credential_header() or None,
            transport=httpx.AsyncHTTPTransport(
                verify=tls_context(),
                socket_options=KEEPALIVE_OPTIONS,
                limits=httpx.Limits(keepalive_expiry=_KEEPALIVE_EXPIRY_S),
            ),
        )
        self._machine_slots = (
            MachineSlots(jobs_dir, connector.name, connector.max_cells_in_flight)
            if connector.cells_hold_the_machine
            else None
        )
        # A machine-held cell is counted once, by the pool every process shares: arming counts this
        # client's phases alone and each cell waits on its slot (`MachineSlots.hold`).
        self._phases = _Sending() if self._machine_slots is not None else _SENDING.setdefault(self._machine, _Sending())
        # Rung where a phase's calls out drop; every phase held on this machine's room reads it.
        self.freed = self._phases.freed

    @property
    def connector(self) -> C:
        return self._connector

    @contextlib.contextmanager
    def sending(self, phase: CellsOut) -> Iterator[None]:
        """*phase*'s calls out count against ``max_cells_in_flight`` beside every other phase on
        this machine while it sends; a machine-held connector's, beside this client's alone."""
        self._phases.add(phase)
        try:
            yield
        finally:
            self._phases.discard(phase)
            self.freed.ring()

    def cells_out(self) -> int:
        return sum(phase.out() for phase in self._phases)

    def room(self, phase: CellsOut) -> int:
        """The cells *phase* may still send: the ceiling past every phase's calls out, less one for
        each other phase holding none while *phase* holds some, or the first to send starves it."""
        waiting = sum(1 for other in self._phases if other is not phase and not other.out())
        return self._connector.max_cells_in_flight - self.cells_out() - (waiting if phase.out() else 0)

    def node_spend_bound(self, node: PipelineNode, cfg: NodeCall) -> NodeSpendBound | None:
        if (sent := self._connector.sent_spend_bound) is not None:
            return sent(
                node.name, cfg, self._connector.priced_as(cfg, self._home), self._home, self.workload.experiment
            )
        return node.spend_bound

    def cells_paid_by(self, *params: PipelineParams) -> KeySource:
        """Who pays the cells *params* send (`wallet.py::cells_paid_by`), any keys read off the bound account."""
        return cells_paid_by(
            self._connector,
            (self._connector.priced_as(cfg, self._home)[1] for p in params for cfg in p.nodes.values()),
            stores=None,
        )

    async def aclose(self) -> None:
        await self.http.aclose()

    async def fetch_pipeline(self) -> dict[str, Any]:
        return await first_answer(self._connector, self._endpoint, self._declared_pipeline)

    async def _declared_pipeline(self) -> dict[str, Any]:
        """The declaration out of its ``data`` envelope. No answer or a 5xx (a tunnel up, its backend
        booting) is an outage; any other answer naming no ``nodes`` is the backend's refusal."""
        url = f"{self.base_url}/pipeline"
        try:
            resp = await self.http.get(url)
        except httpx.TransportError as exc:
            raise BackendUnreachableError(self._connector.name, self.base_url) from exc
        if resp.is_server_error:
            raise BackendUnreachableError(
                self._connector.name, self.base_url, f"GET {url} answered {resp.status_code}."
            )
        declared = _reply_data(resp, data_envelope) if resp.is_success else None
        if not declared or not isinstance(declared.get("nodes"), dict) or not declared["nodes"]:
            raise BackendAnswerError(
                f"GET {url} answered {resp.status_code} with no pipeline declaration: the "
                f"backend's schema is its reply's `data` object, naming its `nodes`.",
                code="pipeline_config_invalid",
                details={"url": url, "status": resp.status_code},
            )
        return declared

    async def init_session(self, samples: Sequence[Sample], library: Sequence[str]) -> None:
        async def opened() -> None:
            try:
                await self._guard.open(self.http, self.base_url, samples, library)
            except httpx.TransportError as exc:
                raise BackendUnreachableError(self._connector.name, self.base_url) from exc
            except httpx.HTTPStatusError as exc:
                if not exc.response.is_server_error:
                    raise
                raise BackendUnreachableError(self._connector.name, self.base_url, str(exc)) from exc

        await first_answer(self._connector, self._endpoint, opened)

    async def run_query[S](
        self,
        sample: Sample,
        pipeline_params: PipelineParams,
        *,
        bound: SendBound | None,
        pairs: Mapping[str, PricedPair],
        billed: CellBilling[S],
    ) -> tuple[dict[str, Any], S, int]:
        """The answer, its bill, and how many of the cell's sends closed unread before it, which a raise carries
        too. Never resends a request the backend may still be working: a read timeout is terminal."""
        payload = self._connector.wire_adapter(sample, pipeline_params)
        paid_by = self.cells_paid_by(pipeline_params)
        unread = UnreadSends()
        try:
            if self._connector.execution != "remote_http":
                data, spent = await self._in_process_until_admitted(
                    sample, payload, unread, bound=bound, pairs=pairs, billed=billed, paid_by=paid_by
                )
                return data, spent, unread.count
            if bound is None:
                raise RuntimeError("a remote cell is held whole, so it needs the bound its nodes serve")
            sends = CellSends(sample.query, drawn_budget(), unread)
            answer = await self._post_until_answered(payload, sends, bound=bound, billed=billed, paid_by=paid_by)
            if answer.outcome.failure is not None:
                failed = FailedSendError(answer.outcome)
                failed.paid = answer.data
                raise failed
        except (FailedSendError, CellUnscoreableError) as exc:
            exc.unread_sends = unread.count
            raise
        if answer.data is None:
            raise ValueError(f"backend answered HTTP {answer.outcome.status} with no answer to read")
        return answer.data, answer.spent, unread.count

    async def _in_process_until_admitted[S](
        self,
        sample: Sample,
        payload: dict[str, Any],
        unread: UnreadSends,
        *,
        bound: SendBound | None,
        pairs: Mapping[str, PricedPair],
        billed: CellBilling[S],
        paid_by: KeySource,
    ) -> tuple[dict[str, Any], S]:
        run = self._connector.in_process_run
        if run is None:
            raise RuntimeError(f"execution={self._connector.execution!r} but no in_process_run wired")
        # A `HeldOut` leaves as raised, its ticket and slot given back: its phase sends the row again.
        while True:
            # Backpressure before the slot: a cell held by a cooldown must hold no machine slot.
            machine = self._machine_slots.hold() if self._machine_slots is not None else contextlib.nullcontext()
            async with self.backpressure.send() as ticket, machine:
                try:
                    data, spent = await self._in_process_cell(
                        run, sample, payload, unread, bound=bound, pairs=pairs, billed=billed, paid_by=paid_by
                    )
                except CellThrottledError as exc:
                    self.backpressure.throttled(ticket, headers=None, body=str(exc))
                    continue
                self.backpressure.eased(ticket)
                return data, spent

    async def _post_until_answered[S](
        self, payload: dict[str, Any], sends: CellSends, *, bound: SendBound, billed: CellBilling[S], paid_by: KeySource
    ) -> _Answered[S]:
        # Its first send held out (`HeldOut`) is handed back to its phase; a resend has begun, and
        # its resend budget and outage clock ride this call, so it waits for the room at its door.
        answer = await self._post_once(payload, sends, bound=bound, billed=billed, paid_by=paid_by)
        waited = None
        while not isinstance(answer, _Answered):
            if isinstance(answer, _Unreachable):
                await self._wait_out_outage(answer, sends)
            elif answer.wait_s:
                await send_pacing.held_wait(answer.wait_s, "backend")
            waited = await room(CELL, bound, model=None, paid_by=paid_by, waited=waited)
            try:
                answer = await self._post_once(
                    payload, sends, bound=bound, billed=billed, paid_by=paid_by, waited=waited
                )
                waited = None
            except HeldOut:
                answer = _Resend(0.0)
        return answer

    async def _post_once[S](
        self,
        payload: dict[str, Any],
        sends: CellSends,
        *,
        bound: SendBound,
        billed: CellBilling[S],
        paid_by: KeySource,
        waited: str | None = None,
    ) -> _Answered[S] | _Resend | _Unreachable:
        """One send, its ticket and admission closed before it returns; one the door holds out
        raises `HeldOut`, its ticket given back."""
        client = self.http
        async with self.backpressure.send() as ticket:
            with admitted(CELL, bound, model=None, provider=None, paid_by=paid_by, waited=waited) as admission:
                lap = stopwatch()
                try:
                    # The cell's envelope and the run's wall clock end the wait, as a HALTED cut.
                    resp = await client.post(f"{self.base_url}{self._connector.cell_path}", json=payload, timeout=None)
                except httpx.TransportError as exc:
                    outcome = failed_send(exc)
                    admission.close(outcome)
                    sends.unread.closed(admission)
                    if not outcome.sent:
                        return _Unreachable(exc, outcome)
                    error_class = exc.__class__.__name__
                    wait = sends.wait_after(outcome, error_class)
                    sends.warn(
                        "transport_error",
                        wait_s=wait or 0.0,
                        resending=wait is not None,
                        error_class=error_class,
                        final=wait is None,
                    )
                    if wait is None:
                        raise FailedSendError(outcome) from exc
                    return _Resend(wait)
                sends.down_since = None
                outcome = replied(
                    resp.status_code, headers=resp.headers, said=resp.text, answered_on=_ANSWERED_STATUSES
                )
                if (refused := self._connector.credential_refusals.get(resp.status_code)) is not None:
                    outcome = outcome._replace(failure=ErrorCategory.KEY_REJECTED, detail=refused)
                data = _reply_data(resp, self._connector.read_reply)
                if self._connector.round_trip_is_latency and data and resp.is_success:
                    _clock(data, lap())
                reported, spent = billed(data or {})
                outcome = outcome._replace(reported=reported)
                admission.close(outcome)
                if not resp.is_success and resp.status_code not in _ANSWERED_STATUSES:
                    sends.unread.closed(admission)
                if outcome.failure is ErrorCategory.PROVIDER_THROTTLED:
                    self.backpressure.throttled(ticket, headers=outcome.headers, body=outcome.detail)
                    return _Resend(0.0)
                if outcome.failure is None:
                    self.backpressure.eased(ticket)
                if (wait := await self._resend_wait(client, resp, outcome, sends)) is None:
                    return _Answered(outcome, data, spent)
                return _Resend(wait)

    async def _resend_wait(
        self, client: httpx.AsyncClient, resp: httpx.Response, outcome: SendOutcome, sends: CellSends
    ) -> float | None:
        code = resp.status_code
        if outcome.resendable and (refused := self._guard.resend_refused(resp)) is not None:
            if sends.asked_again or not sends.budget.fits_as_long_again:
                # The backend's own hole, never a bound of ours: a resume re-measures it. Cut by our clock
                # (`HALTED`) it would be the prompt's miss for good, so a second ask has to fit.
                raise cell_failure(f"HTTP {code} {refused}", ErrorCategory.SERVER, spent={})
            sends.asked_again = True
            sends.warn("server_error", wait_s=0.0, status_code=code)
            return 0.0
        if (wait := sends.wait_after(outcome, f"HTTP {code}")) is not None:
            sends.warn("server_error", wait_s=wait, resending=True, status_code=code)
        elif code == 400 and not sends.recovered and await self._guard.recover(client, self.base_url, resp):
            sends.recovered = True
            wait = 0.0
        return wait

    async def _wait_out_outage(self, outage: _Unreachable, sends: CellSends) -> None:
        error_class = outage.error.__class__.__name__
        if sends.down_since is None:
            sends.down_since = loop_now()
            logger.warning(
                "Backend unreachable (%s); waiting up to %.0fs for it to answer", error_class, _OUTAGE_WAIT_S
            )
            sends.warn("transport_error", wait_s=_OUTAGE_WAIT_S, error_class=error_class)
        if not await _reachable_within(self._connector, self._endpoint, sends.down_since):
            sends.warn("transport_error", wait_s=0.0, error_class=error_class, final=True)
            raise FailedSendError(outage.outcome) from outage.error

    async def _in_process_cell[S](
        self,
        run: InProcessRun,
        sample: Sample,
        payload: dict[str, Any],
        unread: UnreadSends,
        *,
        bound: SendBound | None,
        pairs: Mapping[str, PricedPair],
        billed: CellBilling[S],
        paid_by: KeySource,
    ) -> tuple[dict[str, Any], S]:
        with contextlib.ExitStack() as hold:
            admission: Admission | None = None
            if bound is not None and self._connector.holds_own_sends:
                hold.enter_context(reserved(CELL, bound, paid_by=paid_by))
            elif bound is not None:
                admission = hold.enter_context(admitted(CELL, bound, model=None, provider=None, paid_by=paid_by))
            lap = stopwatch()
            try:
                result = await run(self.workload, sample, payload, pairs)
            except (CellUnscoreableError, FailedSendError) as exc:
                if exc.spent is not None:
                    # One clock for the whole cell, on its last step: a row's seconds are its steps' sum.
                    timings = dict.fromkeys(list(exc.spent)[-1:], lap())
                    exc.paid = {"step_tokens": dict(exc.spent), "step_timings": timings}
                if admission is not None:
                    # `paid is None`: nobody learned what it paid; it closes at unknown.
                    reported = UNREAD_SEND.reported if exc.paid is None else billed(dict(exc.paid))[0]
                    failure = exc.outcome.failure if isinstance(exc, FailedSendError) else exc.category
                    admission.close(SendOutcome(sent=True, may_have_billed=True, reported=reported, failure=failure))
                    unread.closed(admission)
                raise
            data: dict[str, Any] = result["data"]
            _clock(data, lap())
            reported, spent = billed(data)
            if admission is not None:
                admission.close(SendOutcome(sent=True, may_have_billed=True, reported=reported))
            return data, spent
