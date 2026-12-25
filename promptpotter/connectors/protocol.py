from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Protocol

import httpx
from pydantic import BaseModel
from pydantic_settings import SettingsConfigDict

from promptpotter.domain.bank import Sample
from promptpotter.domain.cell_bindings import CellBinding
from promptpotter.domain.connector import (
    AuthScheme,
    CellEnvelopeSeconds,
    CellTranscript,
    ConnectorExecution,
    InProcessRun,
    InProcessWorkload,
    MeasuredUnit,
    PricedPair,
    ReplyReader,
    SentInputBytes,
    SentSpendBound,
    SessionProtocol,
    WireAdapter,
    bearer,
    data_envelope,
)
from promptpotter.domain.dataset_source import Recipe, Source
from promptpotter.domain.layer_fold import Rule, rules_of
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams, SentKeys
from promptpotter.domain.spend import TokenAccount
from promptpotter.domain.value_tree import Delivery
from promptpotter.infrastructure.llm.base import ProviderKey
from promptpotter.infrastructure.llm.pricing import priced_pair
from promptpotter.infrastructure.llm.send_failure import failed_send
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS
from promptpotter.infrastructure.llm.spend_book import Billed, CallLabel, admitted, answered, reservation_left
from promptpotter.shared.errors import InputAuthor
from promptpotter.shared.extras import Extra
from promptpotter.shared.tls import tls_context

if TYPE_CHECKING:
    from promptpotter.infrastructure.store.stores import Stores


class NoopSession:
    __slots__ = ()

    async def open(
        self, _http: httpx.AsyncClient, _base_url: str, _samples: Sequence[Sample], _library: Sequence[str]
    ) -> None:
        return None

    async def recover(self, _http: httpx.AsyncClient, _base_url: str, _reply: httpx.Response) -> bool:
        return False

    def resend_refused(self, _reply: httpx.Response) -> str | None:
        return None


ExperimentResolver = Callable[["Stores", Mapping[str, Any]], BaseModel]

# `(http, base_url) -> the backend's self-reported revision`, `None` where it is silent.
VersionCheck = Callable[["httpx.AsyncClient", str], Awaitable[str | None]]


@dataclass(frozen=True, slots=True)
class PanelRecipe:
    """The definition's `source:` laid as a panel into the tenant tier (`lay(source, panel dir)`), what it reads
    beside that section, as data (`reads`): both stamp the panel (`loaders.py::build_panel`); and the keys it reads off
    that section, which its parse checks (`dataset_source.py::PANEL_RECIPES`)."""

    lay: Callable[[Source, Path], None]
    reads: Callable[[Source], object]
    recipe: Recipe


# `backend_url -> why the backend is down`, `None` where it is up; read through `Connector.unreachable`.
PreflightFn = Callable[[str], Awaitable[str | None]]

# Read as the client opens its connection, never at import; `None` sends no auth header.
AuthTokenFn = Callable[[], str | None]


class EndpointsBlock(Protocol):
    """A connector's env block (`config/settings.py::EnvBlock`) holding its name → URL map."""

    model_config: ClassVar[SettingsConfigDict]
    ENDPOINTS: dict[str, str]


@dataclass(frozen=True)
class Endpoint:
    """Where a ``remote_http`` backend listens, by name: the operator's config, never a request's
    word. A dataset names one as ``pipeline.endpoint``; a map of one answers a dataset naming none."""

    block: EndpointsBlock

    def read(self) -> Mapping[str, str]:
        return self.block.ENDPOINTS

    @property
    def setting(self) -> str:
        """The ``.env`` key the block reads its map from, which an unresolved name names."""
        return f"{self.block.model_config['env_prefix']}ENDPOINTS"


# `pipeline_params -> Delivery`, resolved from the params a run hashes.
PromptDelivery = Callable[["PipelineParams"], Delivery]


def cell_envelope_of(seconds: float) -> CellEnvelopeSeconds:
    """One envelope for every cell of a backend whose cells do not vary in length."""

    def envelope(_workload: InProcessWorkload, _sample: Sample, _pipeline_params: PipelineParams) -> float:
        return seconds

    return envelope


async def reached(url: str) -> str | None:
    """Reachability, not health: a transport error is the reason (`Connector.unreachable`), any status an answer."""
    async with httpx.AsyncClient(timeout=httpx.Timeout(5.0, connect=3.0), verify=tls_context()) as http:
        await http.get(url)
    return None


async def container_send[R](
    label: CallLabel,
    key: ProviderKey,
    model: str | None,
    provider: str,
    run: Callable[[], Awaitable[R]],
    tokens: Callable[[R], TokenAccount | None],
) -> tuple[R, TokenAccount | None]:
    """One send settled on what the container reports it spent: its every attempt is the container's."""
    with admitted(label, reservation_left(), model=model, provider=provider, paid_by=key.paid_by) as admission:
        try:
            ran = await run()
        except Exception as exc:
            admission.close(failed_send(exc))
            raise
        usage = tokens(ran)
        admission.close(answered(None if usage is None else Billed(usage, None, model=model, provider=provider)))
    return ran, usage


@dataclass(frozen=True)
class UploadDefaults:
    chain: tuple[str, ...]
    """A fresh upload's ``pipelines.default``."""

    available_models: tuple[str, ...]
    """The MENU, never what a node permits; a model needing a ``max_tokens`` floor needs a registry profile."""


# The experiment-file key; its value is a scope out of `Connector.package_cache_scopes`.
PACKAGE_CACHE_KEY = "package_cache"


@dataclass(frozen=True)
class Connector:
    name: str
    """Lowercase; matches ``dataset.yaml::pipeline.connector``."""

    wire_adapter: WireAdapter

    cell_envelope_s: CellEnvelopeSeconds
    """Bounds the SUM of one cell's awaits; reaching it is ``ErrorCategory.HALTED``, never a zero.
    ``None``: the cell has no clock of its own, and only the launch's wall clock bounds it."""

    sent_spend_bound: SentSpendBound | None
    """The bound THIS process sends the backend; ``None`` reads the served node's ``spend_bound``."""

    cells_priced: bool
    """A cell's dollars are bounded before it is sent; ``False`` refuses a dollar ceiling at the mint."""

    sent_keys: Callable[[str], SentKeys]
    """Per node, the provider's call keys its cells carry and the providers they carry each to. A key it does not
    state is pinned by nobody, refused where laid (`Resolution.refuse_unrunnable`) and offered on no screen; a
    ``max_price`` it states is enforced there, so no host priced above it answers and the cell is held at no more,
    but for a surcharge listed beside the price."""

    sent_input_bytes: SentInputBytes = lambda _node, _call, _sample: None
    """Laid on the cell as its node's ``input_bytes``, the cap past which its backend refuses a send unsent, so the
    cell is held at its own size; ``None``: the backend writes some of that text, so its served cap alone bounds it."""

    cell_path: str = "/matches"
    """Appended to ``base_url()`` for a ``remote_http`` cell's POST; ``""`` posts to the endpoint itself."""

    read_reply: ReplyReader = data_envelope
    """A cell reply's JSON object, read into the ``/matches`` ``data`` shape."""

    credential_refusals: Mapping[int, str] = field(default_factory=dict)
    """A status, beside 401, the backend refuses its credential with -> what was refused, in words: a hole that stops
    the run (``ErrorCategory.KEY_REJECTED``), never the arm's fault."""

    round_trip_is_latency: bool = False
    """The backend reports no timings: an answered POST is clocked here as its ``terminal_node``'s."""

    session_factory: Callable[[], SessionProtocol] = NoopSession
    """Called per ``BackendClient``: a session holds per-client state."""

    self_optimization: bool = False
    """The recursion: a campaign on it is an L4 outer loop."""

    extract_experiment: Callable[[Stores, Any], Awaitable[list[dict[str, Any]]]] | None = None
    """Set = the dataset's ``panel`` OWNS its rows, else the row ladder's: THE build of its bank,
    awaited at run init (`wiring.py::session_bank`), which a read outside a run never repeats.
    Rows in panel order: ``source_pin`` enters ``Sample.key``; a ``None`` ground truth IS the shape.
    Every experiment hook is handed the ``experiment_model`` instance."""

    experiment_model: type[BaseModel] | None = None
    """What a panel parses to; an owned panel needs one. A pinned panel is its whole dump."""

    declared_panel_model: type[BaseModel] | None = None
    """What a dataset's ``panel`` layers fold by, where ``resolve_experiment`` reads the declared
    panel into another ``experiment_model``; unset, the panel is declared as it parses."""

    @property
    def panel_rule(self) -> Rule:
        model = self.declared_panel_model or self.experiment_model
        assert model is not None, "a panel is read only where one is owned"
        return rules_of(model)

    resolve_experiment: ExperimentResolver | None = None
    """Applied by ``authored.py::dataset_experiment`` to every read of the panel, in place
    of ``experiment_model``'s parse."""

    panel_recipes: Mapping[str, PanelRecipe] = field(default_factory=dict)
    """Its own `source:` recipes by name, which build its panel (`loaders.py::build_panel`)."""

    pin_roster: Callable[[str, str], Path] | None = None
    """``(dataset, version) -> file``: the one fetch of a published panel's roster that
    ``resolve_experiment`` then reads, never dialling out (the ``pin-roster`` verb)."""

    execution: ConnectorExecution = "remote_http"
    """``BackendClient.run_query`` dispatches on this, never on ``name``."""

    max_cells_in_flight: int = 2
    """Cells and their catch-up calls together; ``1`` opts out. Never how long an arming lasts."""

    cells_hold_the_machine: bool = False
    """A cell holds a container, so ``max_cells_in_flight`` bounds the MACHINE: one pool across runs."""

    compose_overlay: Path | None = None
    """Taking a machine slot sweeps what a killed run left under it; ``None``: labelled containers."""

    package_cache_scopes: frozenset[str] = frozenset()
    """Run init refuses a dataset declaring any other scope, so the empty default refuses the key."""

    holds_own_sends: bool = False
    """Each paid send is admitted, billed and keyed where it is made; ``False``: the cell is ONE
    send, on the box's keys (`wallet.py::cells_paid_by`)."""

    model_names_provider: bool = False
    """Model strings are litellm's ``provider/model``, priced as ``pricing.py::priced_pair`` splits."""

    cancel_stops_billing: bool = False
    """``False``: a sent cell is waited for until it lands, since the provider bills it whether or not anyone
    waits; only a cancel of the phase itself, or a cut of `land` (`turns.py::_ScoringPhase.discard`), cancels it."""

    cell_transcript: CellTranscript | None = None
    """A cell that runs a whole campaign: what that run said, read where the cycle that bought its answer
    ran it, for the optimizer reading the cell."""

    cell_attempts: int = SEND_ATTEMPTS
    """Sends in all, the first included: only the backend knows what a resend costs."""

    measured_unit: MeasuredUnit = "sample"
    """Declared, never sniffed off a row."""

    panel_entry: Callable[[InProcessWorkload, Sample], object] | None = None
    """THE lookup of a row's cell in the panel its launch opened with, raising `CellUnscoreableError` where it holds
    none, which refuses a resume before any send (`mint.py::resolve_resume`); ``None``: a row carries its whole cell."""

    two_valued_observations: Callable[[BaseModel | None], frozenset[str]] = lambda _experiment: frozenset()
    """Per experiment, the observation keys only 0 or 1 ever answer; filed on the draw
    (`PartitionRecord.two_valued_observations`). Unobserved is graded, never two-valued."""

    prompt_delivery: PromptDelivery = lambda _pipeline_params: "request"
    """Per run, off the params it hashes; ``artifact_body`` may never ARRIVE and owes an observation."""

    prompt_body_max_lines: int | None = None
    """The most lines a prompt body it ships as a file may hold; ``None``: it bounds no body."""

    arm_refusals: Callable[[Stores, Any, PipelineParams, InputAuthor], Mapping[tuple[str, str], str]] | None = None
    """What its backend would refuse of an arm, prompts and config alike as its cells send them, off the panel's
    experiment, judged as the arm's author's, by ``(node, key)`` in its words, answered free before a cell; ``None``:
    it refuses nothing before a cell."""

    required_observation_keys: tuple[str, ...] = ()
    """Keys the backend ALWAYS emits: run init raises unless the schema maps each. One that names any grades a cell
    with no label by them, its verifier's verdict; one that names none leaves such a cell to the evaluator."""

    cell_bindings: tuple[CellBinding, ...] = ()
    """The names its cells bind beside the core's, each the answer key of its name, which lands on
    ``PipelineData.cell_report``. Served on the pipeline answer, so only its campaigns offer them."""

    @property
    def cell_report_keys(self) -> frozenset[str]:
        return frozenset(row.name for row in self.cell_bindings)

    cell_report_model: type[BaseModel] | None = None
    """The report its rows are held to, where a stored row's reader holds them to one: the landing key
    hashes it (`scripts/build_specs.py::landing_key_table`), so a reshape of it lands as one step."""

    answer_key: str | None = None
    """The ``data`` key holding the answer TEXT; ``None``: ``predicted`` is the terminal ranker's."""

    in_process_run: InProcessRun | None = None

    expected_revision: str | None = None

    version_check: VersionCheck | None = None

    extra: Extra | None = None
    """What a cell imports beyond core; absent, launch refuses and the listing blocks before a read."""

    preflight: PreflightFn | None = None
    """``None`` opts out: an in-process backend has nothing to probe."""

    endpoint: Endpoint | None = None

    auth_token: AuthTokenFn | None = None

    auth_scheme: Callable[[], AuthScheme] = bearer
    """Read beside ``auth_token``, so the header is operator config too."""

    completion_check: Callable[[], None] | None = None
    """Run where the table completes, so a raise stops the server at boot and a run at init."""

    pipeline_declaration: Callable[[Stores, Any], dict[str, Any]] | None = None
    """The backend's graph off the panel's experiment, read in place of ``GET /pipeline``;
    ``dataset.yaml::pipeline`` overlays it."""

    identity_config: Callable[[Stores, Any, str], dict[str, dict[str, Any]]] | None = None
    """Identity-only, never on the wire: what a panel is measured WITH, never which cells it holds;
    handed the dataset's endpoint address (``base_url``)."""

    uploads: UploadDefaults | None = None
    """Set = a check-in may name it: it runs an uploaded table's rows, and nothing beside them."""

    node_templates: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    """Per node name, laid under every definition naming this connector that declares that node."""

    @property
    def serves_uploads(self) -> bool:
        return self.uploads is not None

    @property
    def owns_panel(self) -> bool:
        return self.extract_experiment is not None

    def experiment(self, stores: Stores, declared: Mapping[str, Any]) -> BaseModel:
        if self.resolve_experiment is not None:
            return self.resolve_experiment(stores, declared)
        return self.pinned(declared)

    def pinned(self, doc: Mapping[str, Any]) -> BaseModel:
        """A panel a cycle pinned, read back."""
        assert self.experiment_model is not None, "a panel is read only where one is owned"
        return self.experiment_model.model_validate(doc)

    def priced_as(self, cfg: NodeCall, home: Path, /) -> PricedPair:
        return priced_pair(home, cfg.model, cfg.provider, names_provider=self.model_names_provider)

    @property
    def serves_pipeline(self) -> bool:
        return self.execution == "remote_http" and self.pipeline_declaration is None

    def endpoints(self) -> dict[str, str]:
        """Each named address the operator holds; empty where none is, or the backend has no wire."""
        held = {} if self.endpoint is None else self.endpoint.read()
        return {name: url.rstrip("/") for name, url in held.items() if url}

    def probed_endpoints(self) -> list[str | None]:
        """What a probe of the whole backend asks: each named endpoint, else the unnamed one."""
        named: list[str | None] = [*self.endpoints()]
        return named or [None]

    def base_url(self, endpoint: str | None) -> str:
        """*endpoint*'s address, as a dataset names it; ``""`` where it resolves to none."""
        held = self.endpoints()
        if endpoint is None:
            return next(iter(held.values())) if len(held) == 1 else ""
        return held.get(endpoint, "")

    def unconfigured(self, endpoint: str | None) -> str | None:
        """Why a ``remote_http`` backend has no address for *endpoint*; ``None`` where it holds one or has no wire."""
        if self.endpoint is None or self.base_url(endpoint):
            return None
        setting, held = self.endpoint.setting, sorted(self.endpoints())
        if not held:
            return f"{setting} is unset: name the {self.name} backend in .env."
        if endpoint is None:
            return f"{setting} holds {held}: the dataset names one as `pipeline.endpoint`."
        return f"{setting} holds no endpoint {endpoint!r}, only {held}."

    def credential_header(self) -> dict[str, str]:
        """The header the operator's credential rides in on every request; empty where config holds none."""
        token = self.auth_token() if self.auth_token is not None else None
        if not token:
            return {}
        scheme = self.auth_scheme()
        return {scheme.header: f"{scheme.prefix}{token}"}

    async def unreachable(self, endpoint: str | None) -> str | None:
        """Why the backend cannot be reached now at *endpoint*; ``None`` where it answers or probes
        nothing. A failed probe's transport error is the reason, so no ``preflight`` catches its own."""
        if (unset := self.unconfigured(endpoint)) is not None:
            return unset
        if self.preflight is None:
            return None
        base_url = self.base_url(endpoint)
        try:
            return await self.preflight(base_url)
        except httpx.TransportError as exc:
            return f"{type(exc).__name__} at {base_url}: {str(exc).strip() or 'no answer'}"
