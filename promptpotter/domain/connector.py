from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, Protocol, get_args

from promptpotter.domain.bank import Sample
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import NodeSpendBound
from promptpotter.domain.said import Tone
from promptpotter.domain.scoring import PipelineData
from promptpotter.shared.errors import PotterError
from promptpotter.shared.extras import MissingExtraError
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    import httpx


ConnectorExecution = Literal["remote_http", "in_process"]

MeasuredUnit = Literal["sample", "cell"]


def unit_plural(unit: MeasuredUnit) -> str:
    return f"{unit}s"


def unit_count(n: int, unit: MeasuredUnit) -> str:
    return f"{n} {unit if n == 1 else unit_plural(unit)}"


class BackendUnreachableError(PotterError):
    http_status = 503
    code = "backend_unreachable"

    def __init__(self, connector: str, backend_url: str, detail: str = "") -> None:
        # A connector that DIAGNOSED the fault leads with it; the URL names a port nothing serves for an in-process one.
        super().__init__(
            f"Backend '{connector}' is not ready: {detail}"
            if detail
            else f"Backend '{connector}' at {backend_url} is not reachable. "
            f"Start the backend and try again.",
            details={"connector": connector, "backend_url": backend_url},
        )


#: `missing_extra` is this install's defect, `unreachable` the backend's.
BackendReachability = Literal["live", "unreachable", "missing_extra"]


class BackendReachabilityInfo(NamedTuple):
    label: str
    tone: Tone


BACKEND_REACHABILITY_INFO: Worded[BackendReachability, BackendReachabilityInfo] = Worded(
    {
        "live": BackendReachabilityInfo("Backend reachable", "success"),
        "unreachable": BackendReachabilityInfo("Backend unreachable", "warn"),
        "missing_extra": BackendReachabilityInfo("Python extra not installed", "warn"),
    }
)
assert BACKEND_REACHABILITY_INFO.keys() == set(get_args(BackendReachability))


def backend_reachability(
    down: BackendUnreachableError | MissingExtraError | None,
) -> BackendReachability:
    """What the launch's own probe (`preflight.py::probe_backend`) read, as one status."""
    match down:
        case None:
            return "live"
        case MissingExtraError():
            return "missing_extra"
        case BackendUnreachableError():
            return "unreachable"


class WireAdapter(Protocol):
    def __call__(
        self,
        sample: Sample,
        pipeline_params: PipelineParams,
    ) -> dict[str, Any]: ...


# A reply's JSON object -> the `data` of a `/matches` body; `None`: it holds nothing to read.
ReplyReader = Callable[[dict[str, Any]], dict[str, Any] | None]


class AuthScheme(NamedTuple):
    """The header a backend's token rides in, sent as ``prefix + token``."""

    header: str
    prefix: str


def bearer() -> AuthScheme:
    return AuthScheme("Authorization", "Bearer ")


def data_envelope(body: dict[str, Any]) -> dict[str, Any]:
    data = body.get("data")
    return data if isinstance(data, dict) else {}


class SessionProtocol(Protocol):
    """Also how this backend's error replies READ, so ``BackendClient`` parses no backend's envelope."""

    async def open(
        self,
        http: httpx.AsyncClient,
        base_url: str,
        samples: Sequence[Sample],
        library: Sequence[str],
        /,
    ) -> None:
        """Once per launch, before a cell is sent: what the backend indexes it derives itself."""

    async def recover(
        self, http: httpx.AsyncClient, base_url: str, reply: httpx.Response, /
    ) -> bool: ...

    def resend_refused(self, reply: httpx.Response, /) -> str | None: ...


PricedPair = tuple[str | None, str | None]
"""The ``(model, provider)`` one node's sends are priced as (``CellConnector.priced_as``)."""


@dataclass(frozen=True)
class InProcessWorkload:
    # The connector's `experiment_model`, parsed once (`Connector.experiment`).
    experiment: Any
    # Where `experiment` was read: a local path a panel names resolves against it.
    experiment_dir: Path | None
    program: object | None
    # The session's L4 spawn, laid by its scope (`scoring_scope.py::session_scope`).
    spawn: Any = None
    # The jobs dir whose producer's machine claim its cells' containers carry (`docker_host.py::claim_machine`).
    jobs_dir: Path | None = None


PROBE_WORKLOAD = InProcessWorkload(experiment=None, experiment_dir=None, program=None)

# `(workload, sample, payload, the cell's pairs by node) -> {"data": {…}}`, a `/matches` body.
InProcessRun = Callable[
    [InProcessWorkload, Sample, dict[str, Any], Mapping[str, PricedPair]],
    Awaitable[dict[str, Any]],
]

# The NUMBER only; the bound it puts in force is `scoring/cell_envelope.py::CellEnvelope`.
CellEnvelopeSeconds = Callable[[InProcessWorkload, Sample, PipelineParams], float | None]
# The cycle one cell in flight runs, in the measuring cycle's own sandbox; `None`: not yet one.
CellHop = Callable[[InProcessWorkload, Sample, PipelineParams], CycleHop | None]
# `(workload, the cell and the params it was sent with, its pipeline) -> what the run it ran said`,
# read where it ran: `None` sent where no answer of this cycle's names them, `None` said where the
# cell ran no run of its own.
CellTranscript = Callable[
    [InProcessWorkload, tuple[Sample, PipelineParams] | None, PipelineData], str | None
]

# `(node name, node config, its priced pair, the run's experiment) -> what one run of that node can
# bill`; an LLM node's is `capabilities.py::sent_llm_bound`'s.
SentSpendBound = Callable[[str, NodeCall, PricedPair, Any], NodeSpendBound | None]


class CellConnector(Protocol):
    """What sends a connector's cells reads of it, below the connectors: the cell client
    (`infrastructure/backend.py::BackendClient`) and the payer rule (`wallet.py::cells_paid_by`).
    Each member is the `connectors/protocol.py::Connector` declaration of its name."""

    @property
    def name(self) -> str: ...
    @property
    def execution(self) -> ConnectorExecution: ...
    @property
    def wire_adapter(self) -> WireAdapter: ...
    @property
    def read_reply(self) -> ReplyReader: ...
    @property
    def cell_path(self) -> str: ...
    @property
    def round_trip_is_latency(self) -> bool: ...
    @property
    def session_factory(self) -> Callable[[], SessionProtocol]: ...
    @property
    def in_process_run(self) -> InProcessRun | None: ...
    @property
    def sent_spend_bound(self) -> SentSpendBound | None: ...
    @property
    def holds_own_sends(self) -> bool: ...
    @property
    def max_cells_in_flight(self) -> int: ...
    @property
    def cells_hold_the_machine(self) -> bool: ...
    def priced_as(self, cfg: NodeCall, /) -> PricedPair: ...
    def base_url(self, endpoint: str | None, /) -> str: ...
    def unconfigured(self, endpoint: str | None, /) -> str | None: ...
    def credential_header(self) -> dict[str, str]: ...
    async def unreachable(self, endpoint: str | None, /) -> str | None: ...
