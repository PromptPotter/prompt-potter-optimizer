"""A read's wire inputs and their binding: one model per `domain/command_kinds.py::ReadKind` row,
named by the row, whose `answer` turns what a door sent into its application callable's call.

Every door reads through it: a route builds the model from its path and query, a host from a tool
call's arguments (`host_surface.py`), so a parse or a resolution lives here once.
"""

import asyncio
import functools
import hashlib
import inspect
import re
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar, Literal, Self, get_args, get_origin
from urllib.parse import parse_qsl, quote, unquote, urlencode

from pydantic import BaseModel, Field, model_validator
from pydantic_core import to_json

from promptpotter.application import account, cycle_files
from promptpotter.application.account_activity import (
    ActivityGroupBy,
    ActivityResponse,
    ActivityWindow,
    account_activity,
)
from promptpotter.application.backend_listing import (
    BackendHealthResponse,
    BackendResponse,
    backend_health,
    list_backends,
)
from promptpotter.application.bulletins import AccountBulletins, account_bulletins
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import CommandReading, launched_jobs, owned_command, read_command
from promptpotter.application.commands.launching import fork_preview, start_preview
from promptpotter.application.cycle_addressing import ActiveSessionResponse, followed_cycle, resolve_subject
from promptpotter.application.cycle_files import FileContentResponse, FileScope, FilesResponse
from promptpotter.application.cycle_reads import (
    SERVING_PROCESS,
    CycleFrame,
    FamilyRay,
    FeedFrame,
    FeedVersion,
    RoundView,
    StampedEnvelope,
    StampedFeedFrame,
    ViewedCycle,
    cycle_event_frames,
    export_cycle,
    feed_frames,
    feed_versions,
    open_family_ray,
    round_audit,
    served_round,
    view_cycle,
)
from promptpotter.application.datasets.draft_build import DraftReopenResponse, reopen_draft
from promptpotter.application.datasets.startability import offered_dataset
from promptpotter.application.evidence.head_to_head import campaign_answer
from promptpotter.application.evidence.read import Evidence, evidence_logs, located, select_evidence
from promptpotter.application.exhibit import exhibit_stores, read_stores
from promptpotter.application.head_to_head_price import HeadToHeadPrice, StartPreview, dataset_price
from promptpotter.application.hierarchy_listing import (
    ACCOUNT_SUBJECT,
    MACHINE_SUBJECT,
    FoldedLogs,
    account_version,
    entry_logs,
    list_hierarchy,
    machine_version,
    producer_of,
    spend_logs,
    store_logs,
    store_subject,
    store_version,
)
from promptpotter.application.hierarchy_subtree import hierarchy_subtree, subtree_moment
from promptpotter.application.jobs.launcher.admission import account_wallet
from promptpotter.application.jobs.machine_status import MachineStatusResponse, machine_status
from promptpotter.application.jobs.quota import QuotaStatus, quota_status
from promptpotter.application.library import LibraryResponse, library
from promptpotter.application.maintenance.archive_maintenance import (
    ArchiveDatasets,
    ArchiveInventory,
    archive_datasets,
    inventory_measurement_archive,
)
from promptpotter.application.maintenance.storage_report import (
    LeafBytes,
    WorkspaceStorageResponse,
    campaign_storage,
    workspace_storage,
)
from promptpotter.application.origin_listing import (
    DatasetIndexResponse,
    OriginListResponse,
    list_datasets,
    list_origins,
)
from promptpotter.application.pipeline_responses import (
    CampaignPipelineResponse,
    ConfigMapResponse,
    DatasetPipelineResponse,
    ForkPreviewResponse,
    OptimizerRoster,
    campaign_config_map,
    optimizer_roster,
    pipeline_subject,
    resolve_pipeline_at,
    resolve_pipeline_for_dataset,
)
from promptpotter.application.read_workers import off_loop
from promptpotter.application.served_dashboard import ServedDashboard, WarmingDashboard, served_dashboard
from promptpotter.application.views.measurement_log import CellsScope, cells_scope, measurement_log, open_cell
from promptpotter.application.views.render.export import ExportFiles
from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.domain.campaign import ArmName
from promptpotter.domain.cell_rows import Cell, CellsResponse
from promptpotter.domain.command_kinds import ReadKind, filable
from promptpotter.domain.command_payloads import (
    ArmRequest,
    CampaignAddressed,
    CycleAddressed,
    DraftAddressed,
    ForkCyclePayload,
    MintCampaignPayload,
    StartCheckinPayload,
)
from promptpotter.domain.cycle_paths import CyclePath, Subject, decode_cycle_path, parse_lens, parse_sample_ids
from promptpotter.domain.dataset_name import DatasetName
from promptpotter.domain.hierarchy import (
    DEFAULT_STEP_LIMIT,
    MAX_STEP_LIMIT,
    HierarchyEntry,
    HierarchyResponse,
    HierarchySteps,
)
from promptpotter.domain.money_admit import ALLOWANCE_STATE_INFO
from promptpotter.domain.money_text import LifetimeSpend, budget_text
from promptpotter.domain.read_inputs import (
    ArchiveInventoryInput,
    BulletinsInput,
    CommandInput,
    CycleDashboardInput,
    CycleExportInput,
    DatasetCellsInput,
    EvidenceInput,
    HeadToHeadPriceInput,
    HierarchyInput,
    MachineStatusInput,
    ReadInput,
    TrailInput,
)
from promptpotter.domain.round_audit import RoundAudit
from promptpotter.domain.said import Said
from promptpotter.domain.spend import Budget, KeySource, MoneyAxis
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.llm.registry import providers
from promptpotter.infrastructure.llm.wallet import paying_key
from promptpotter.infrastructure.store.account_spend import account_bill
from promptpotter.infrastructure.store.lineage_queries import iter_family_cycles
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import NotFoundError, OperatorInputError
from promptpotter.shared.named_rows import require_own_docstring

# A route's slot: a field by its wire name, one segment or (`:path`) the rest.
_SLOT = re.compile(r"\{(\w+)(:path)?\}")

# Filled as each model declares the row it answers: the ONE row → params table.
PARAMS_FOR_READ: dict[ReadKind, type[ReadParams]] = {}

# How HTTP frames a row's answer: its JSON, under an ETag of what it `folds`, or of the body, decided
# after the work, where something besides the logs it folds moves it too (`hashed`: the network, a clock
# window, the environment); or the download its `ExportFiles` holds.
type Framing = Literal["answer", "hashed", "file"]


# What a row folds, and its build over what naming them located, run only where they moved; an async
# answer's returns its coroutine.
type Folds[M = object] = tuple[FoldedLogs, Callable[[], M]]

# What a read of the caller's own folds, whatever it asks.
type Logs = Callable[[Caller], FoldedLogs]


def _account(caller: Caller) -> FoldedLogs:
    return account_version(caller.stores)


def _store(caller: Caller) -> FoldedLogs:
    return store_version(caller.stores)


def _entries(caller: Caller) -> FoldedLogs:
    return entry_logs(caller.stores)


def _machine(caller: Caller) -> FoldedLogs:
    return machine_version(caller.jobs)


def _install(caller: Caller) -> FoldedLogs:  # noqa: ARG001 -- a deploy or a restart moves it, no write
    return FoldedLogs(())


def _followed(caller: Caller) -> FoldedLogs:
    """The caller's entries, and the exhibit it is shown where it holds none."""
    exhibit = exhibit_stores(caller.stores)
    return FoldedLogs.of((_entries(caller), *(() if exhibit is None else (store_version(exhibit),))))


@dataclass(frozen=True, slots=True)
class ReadEnvelope:
    """A read's one envelope: its *body* as JSON, ``None`` for "unchanged" against the validator the
    caller held, the *validator* a caller holds, and the feed subjects it *stood* on, at their versions."""

    body: bytes | None
    validator: str
    stood: dict[str, FeedVersion]


def _json(answer: object) -> bytes:
    return to_json(answer, by_alias=True, inf_nan_mode="null")


def _weak(hashed: bytes) -> str:
    return f'W/"{hashlib.sha256(hashed).hexdigest()[:32]}"'


def _holds(held: str | None, validator: str) -> bool:
    """Weak comparison, so a proxy having stripped ``W/`` still holds it; ``*`` holds any."""
    wanted = validator.removeprefix("W/")
    return any(tag == "*" or tag.removeprefix("W/") == wanted for tag in map(str.strip, (held or "").split(",")))


class ReadParams(StrictModel):
    """What a read takes off the wire; its `answer(caller)` is the row's answer, sync or async.

    A row's model is the ONE row of every per-read fact, declared beside its fields: its docstring
    (a terminal read's input's, `ReadInput`) is the read's one description, a host tool's, the
    route's and its verb's alike; `route` is where
    `api/routers/reads.py` mounts it (a GET's fields not in the route ride the query, a POST's its
    body), `framing` how HTTP frames its answer, `frame` the one frame a stream documents and
    `folds` the logs whose writes move its answer (`enveloped`), `logs` where its inputs change none
    of them; `render` names its terminal text
    (`module:function` under `promptpotter`, each keyword-only parameter a flag of its verb),
    `relayed` has the host's admin bot relay its verb, and `host` whether a host calls it
    (`host_surface.py::HOST_TOOLS`, `embedded_run.py::answer_read`), as `Press.host` says of a
    command; False keeps it to its route. (`IdentityContext.host`, the box's declared account, is
    another fact under the word.)
    """

    read: ClassVar[ReadKind]
    route: ClassVar[str]
    method: ClassVar[Literal["GET", "POST"]]
    framing: ClassVar[Framing]
    logs: ClassVar[Logs | None]
    frame: ClassVar[type[BaseModel] | None]
    render: ClassVar[str | None]
    relayed: ClassVar[bool]
    host: ClassVar[bool]

    def __init_subclass__(
        cls,
        read: ReadKind | None = None,
        route: str = "",
        method: Literal["GET", "POST"] = "GET",
        framing: Framing = "answer",
        logs: Logs | None = None,
        frame: type[BaseModel] | None = None,
        render: str | None = None,
        relayed: bool = False,
        host: bool = True,
        **kwargs: Any,
    ) -> None:
        super().__init_subclass__(**kwargs)
        if read is None:
            return
        # A terminal read's is its input's, laid on the row itself, where every door reads it.
        cls.__doc__ = cls.__doc__ or next((b.__doc__ for b in cls.__mro__ if ReadInput in b.__bases__), None)
        require_own_docstring(cls, read)
        if read in PARAMS_FOR_READ:
            raise TypeError(f"{read} already answers through {PARAMS_FOR_READ[read].__name__}")
        if not route.startswith("/"):
            raise TypeError(f"{cls.__name__} declares no route for {read}")
        if frame is None and framing != "file" and logs is None and cls.folds is ReadParams.folds:
            raise TypeError(f"{cls.__name__} declares no logs it folds")
        cls.read, cls.route, cls.method, cls.logs = read, route, method, logs
        cls.framing, cls.frame, cls.render, cls.relayed, cls.host = framing, frame, render, relayed, host
        PARAMS_FOR_READ[read] = cls

    @classmethod
    def route_slots(cls) -> frozenset[str]:
        """The fields the route's path fills, by wire name; every other rides the query, or a POST's body."""
        return frozenset(slot[1] for slot in _SLOT.finditer(cls.route))

    @property
    def read_address(self) -> str:
        """The read as one string, `read_at`'s inverse and spelled as the browser's `reads.ts::readUrl` prints it: the
        route, each slot percent-encoded whole, then what is not its default as a query sorted by name, a list repeated."""
        if self.method != "GET":
            raise TypeError(f"{self.read} is asked by its body, so it has no address")
        said = self.model_dump(mode="json", by_alias=True, exclude_defaults=True)
        route = _SLOT.sub(lambda slot: quote(str(said.pop(slot[1])), safe="!*'()"), self.route)
        texts = {name: str(value).lower() if isinstance(value, bool) else value for name, value in said.items()}
        # A URL's query leaves `*` and encodes `~`; Python's the reverse.
        query = urlencode(sorted(texts.items()), doseq=True, safe="*").replace("~", "%7E")
        return f"{route}?{query}" if query else route

    def answer(self, caller: Caller) -> object:
        """Overridden by each row's model; the override's return is the read's answer model."""
        raise NotImplementedError(type(self).__name__)

    def folds(self, caller: Caller) -> Folds:
        """The logs whose writes move the row's answer, and beside them each fact no write marks: one left out goes
        stale, in the browser as under its validator."""
        if (logs := type(self).logs) is None:
            raise NotImplementedError(type(self).__name__)
        return logs(caller), lambda: self.answer(caller)

    async def enveloped(self, caller: Caller, held: str | None) -> ReadEnvelope:
        """The row's answer against the validator *held*: "unchanged" before the build where its
        logs answer it, after it where only the body's hash does (`hashed`)."""
        stood, folded, build = await off_loop(self._stood, caller)
        if self.framing == "hashed":
            body = await off_loop(_json, await _built(build))
            validator = _weak(body)
            return ReadEnvelope(None if _holds(held, validator) else body, validator, stood)
        # A grant or a token's scope moves no log, yet every offer the body serves: the caller's kinds are stamped.
        reader = caller.stores.identity
        stamped = (SERVING_PROCESS, str(reader.user_id), filable(reader), self, *folded.version)
        validator = _weak("\x1f".join(map(repr, stamped)).encode())
        kept = _holds(held, validator)
        return ReadEnvelope(None if kept else await off_loop(_json, await _built(build)), validator, stood)

    def _stood(self, caller: Caller) -> tuple[dict[str, FeedVersion], *Folds]:
        """The feed's versions are read BEFORE the row folds: a write between the two is then behind its frame,
        never stamped as read. A subject no feed read has found is behind its first frame."""
        versions = feed_versions(caller.stores, caller.jobs)
        folded, build = self.folds(caller)
        unfound = FeedVersion(process=SERVING_PROCESS, n=0)
        return {subject: versions.get(subject, unfound) for subject in folded.subjects}, folded, build

    async def answered(self, caller: Caller) -> object:
        """`answer`, awaited by every door alike: a sync answer reads the disk, so it runs off the
        event loop (`off_loop`)."""
        return await _built(functools.partial(self.answer, caller))


async def _built(build: Callable[[], object]) -> object:
    answer = await off_loop(build)
    return await answer if inspect.isawaitable(answer) else answer


class _CycleRead(CycleAddressed, ReadParams):
    def stores(self, caller: Caller) -> Stores:
        return _addressed(caller, self.address)

    def viewed(self, caller: Caller) -> ViewedCycle:
        return view_cycle(self.stores(caller), self.path)

    def folds(self, caller: Caller) -> Folds:
        return _leaf_logs(self.viewed(caller)), lambda: self.answer(caller)


def _leaf_logs(cycle: ViewedCycle) -> FoldedLogs:
    """The viewed cycle's campaign in the leaf store: it covers the derived phase's edges."""
    return entry_logs(cycle.stores, [cycle.hop.campaign_id])


class _LeafServed(_CycleRead):
    """A read served off its viewed cycle."""

    def served(self, cycle: ViewedCycle) -> BaseModel | None:
        raise NotImplementedError(type(self).__name__)

    def folds(self, caller: Caller) -> Folds:
        cycle = self.viewed(caller)
        return _leaf_logs(cycle), lambda: self.served(cycle)


def _addressed(caller: Caller, address: str) -> Stores:
    """The stores a hierarchy address's subjects are read from, by its root campaign."""
    return read_stores(caller.stores, Subject.parse_address(address).root_campaign_id)


class MeParams(ReadParams, read=ReadKind.ME, route="/auth/me", framing="hashed", logs=_account):
    """The caller's identity envelope; ``available_providers`` is the configured ones minus the
    connected one."""

    def answer(self, caller: Caller) -> account.MeResponse:
        stores = caller.stores
        return account.me(stores, account.account_read(stores), configured=caller.providers)


class BulletinsParams(
    BulletinsInput,
    ReadParams,
    read=ReadKind.BULLETINS,
    route="/auth/bulletins",
    framing="hashed",
    logs=_account,
    render="application.views.render.answers:bulletins",
    relayed=True,
):
    def answer(self, caller: Caller) -> AccountBulletins:
        return account_bulletins(caller.stores)


class UserSettingsParams(
    ReadParams, read=ReadKind.USER_SETTINGS, route="/auth/user-settings", framing="hashed", logs=_account
):
    """The current user's preferences."""

    def answer(self, caller: Caller) -> account.UserSettings:
        return account.user_settings(caller.stores)


class ApiTokensParams(
    ReadParams, read=ReadKind.API_TOKENS, route="/auth/api-tokens", framing="hashed", logs=_account, host=False
):
    """The account's API tokens, oldest first, the revoked beside the live, each by its id, name,
    scopes and dates, never its text; and the scopes a new one may carry. Its owner's alone
    (`account.tokens`), read in its browser: no host calls it."""

    def answer(self, caller: Caller) -> account.AccountTokens:
        return account.listed_tokens(caller.stores)


class QuotaStatusParams(
    ReadParams, read=ReadKind.QUOTA_STATUS, route="/auth/quota-status", framing="hashed", logs=_store
):
    """The caller's live quota: usage is unclamped, and the ceilings are the resolved ones, never
    the raw nullable overrides."""

    def answer(self, caller: Caller) -> QuotaStatus:
        return quota_status(stores=caller.stores, job_registry=caller.jobs)


class ProviderRoute(StrictModel):
    """Who pays this account's sends on one provider."""

    provider: str
    payer: KeySource | None = Field(description="Whose key pays a send on it; null where none does: refused.")
    key: account.AccountKey | None = Field(description="The account's own key for it, if it holds one.")


class CouponStatus(StrictModel):
    """The host's allowance for this account, and who pays a send on each provider."""

    headline: Said = Field(description="The allowance in one line: its state, what is drawn, who pays past it.")
    used_share: float | None = Field(
        description="Drawn over face on the nearest-drawn unit, at most 1; null: unbounded"
    )
    host_key_spend: LifetimeSpend = Field(description="What the box's keys paid for this account.")
    own_key_spend: LifetimeSpend = Field(description="What this account's own keys paid.")
    routes: list[ProviderRoute] = Field(description="Every provider a node may name.")


def _routes(stores: Stores) -> list[ProviderRoute]:
    keys = stores.api_keys.load()
    return [
        ProviderRoute(
            provider=provider,
            payer=None if (paying := paying_key(keys, provider)) is None else paying.paid_by,
            key=None
            if (held := keys.get(provider)) is None
            else account.AccountKey(provider=provider, last4=held.last4, added_at=held.added_at),
        )
        for provider in sorted(providers())
    ]


def _drawn_of_face(drawn: Budget, face: Budget, binding: MoneyAxis) -> str:
    on = Budget.model_validate({binding: getattr(face, binding)})
    return f"{budget_text(drawn, on=on)} of {budget_text(on)}"


def coupon_status(stores: Stores) -> CouponStatus:
    paid = account_bill(stores.charges)
    wallet = account_wallet(stores)
    drawn, face = wallet.coupon.drawn, wallet.coupon.face
    shares: dict[MoneyAxis, float] = {
        axis: min(1.0, getattr(drawn, axis) / bound) if bound > 0 else 1.0
        for axis in get_args(MoneyAxis)
        if (bound := getattr(face, axis)) is not None
    }
    binding = max(shares, key=shares.__getitem__, default=None)
    routes = _routes(stores)
    words = ALLOWANCE_STATE_INFO[wallet.state]
    own = [route.provider for route in routes if route.payer == "user"]
    return CouponStatus(
        headline=Said(
            key=f"allowance:{wallet.state}",
            tone=words.tone,
            label=words.label,
            value=words.left_word if binding is None else _drawn_of_face(drawn, face, binding),
            sub=f"your own key pays {', '.join(own)}" if own else None,
            detail=words.lede,
        ),
        used_share=None if binding is None else shares[binding],
        host_key_spend=LifetimeSpend.of(paid.host),
        own_key_spend=LifetimeSpend.of(paid.user),
        routes=routes,
    )


class CouponParams(ReadParams, read=ReadKind.COUPON, route="/auth/coupon", framing="hashed", logs=_store):
    """The host's allowance for the caller on the box's keys: its face, what is left, and the keys
    the caller sends on past it. What is left is derived from the ledgers, never a counter."""

    def answer(self, caller: Caller) -> CouponStatus:
        return coupon_status(caller.stores)


class ActivityParams(ReadParams, read=ReadKind.ACTIVITY, route="/auth/activity", framing="hashed", logs=_entries):
    """Time-bucketed spend, requests and tokens over the window, each billed call at the price it
    was stamped with."""

    window: ActivityWindow = "1d"
    group_by: ActivityGroupBy = Field(
        default="model",
        description="`model` (the exact model string) or `api_key` (the provider that billed the "
        "call, and whether the host's key or the caller's own sent it).",
    )

    def answer(self, caller: Caller) -> ActivityResponse:
        return account_activity(caller.stores, window=self.window, group_by=self.group_by)


class TrailParams(
    TrailInput,
    ReadParams,
    read=ReadKind.TRAIL,
    route="/auth/trail",
    framing="hashed",
    logs=_account,
    render="application.views.render.answers:trail",
    relayed=True,
):
    def answer(self, caller: Caller) -> account.AccountTrail:
        stores, email = caller.stores, self.email.strip()
        if not email:
            return account.tenant_trail(stores)
        if not stores.identity.host:
            raise OperatorInputError("Only whoever runs this box reads a trail by email.", code="administered_by_host")
        return account.trail_by_email(stores.root, email)


class ActiveSessionParams(
    ReadParams, read=ReadKind.ACTIVE_SESSION, route="/sessions/active", framing="hashed", logs=_followed
):
    """The run to follow, by one rule for every follower; nothing to follow is a null `hop` and
    the line saying why, never a not-found."""

    def answer(self, caller: Caller) -> ActiveSessionResponse:
        return followed_cycle(caller.stores)


class MachineStatusParams(
    MachineStatusInput,
    ReadParams,
    read=ReadKind.MACHINE_STATUS,
    route="/machine-status",
    framing="hashed",
    logs=_machine,
    render="application.views.render.answers:machine_status",
):
    def answer(self, caller: Caller) -> MachineStatusResponse:
        return machine_status(caller.jobs, identity=caller.stores.identity)


class CommandParams(
    CommandInput,
    ReadParams,
    read=ReadKind.COMMAND,
    route="/commands/{command_id}",
    render="application.views.render.answers:command",
):
    def folds(self, caller: Caller) -> Folds:
        """Its command's log, the box log its jobs move on and each launched cycle's ledger; and, unmarked, a filer's
        death (its status), each job's and the liveness of what holds each cycle."""
        stores, jobs = caller.stores, caller.jobs
        owned = owned_command(stores, self.command_id)
        launched = launched_jobs(jobs, owned) or []
        hops = [job.hop for job in launched if job.hop is not None]
        return FoldedLogs(
            (ACCOUNT_SUBJECT, MACHINE_SUBJECT, *((store_subject(stores),) if hops else ())),
            files=(stores.commands.path, jobs.jobs_dir / BOX_LOG_FILE, *map(stores.campaigns.ledger, hops)),
            unmarked=(owned.status, *map(jobs.in_flight, launched), *(producer_of(stores, hop) for hop in hops)),
        ), lambda: self.answer(caller)

    def answer(self, caller: Caller) -> CommandReading:
        return read_command(caller.stores, caller.jobs, self.command_id)


class OptimizersParams(ReadParams, read=ReadKind.OPTIMIZERS, route="/optimizers", framing="hashed", logs=_install):
    """The optimizers this install can run, one per registered manifest: what
    ``optimization.optimizer`` accepts."""

    def answer(self, caller: Caller) -> OptimizerRoster:
        return optimizer_roster(caller.stores.root)


class LibraryParams(ReadParams, read=ReadKind.LIBRARY, route="/library", framing="hashed", logs=_account):
    """Every snippet the caller's library holds, the install's packs beside its own, for a target
    or an optimizer prompt alike."""

    def answer(self, caller: Caller) -> LibraryResponse:
        return library(caller.stores.block_packs)


class BackendsParams(ReadParams, read=ReadKind.BACKENDS, route="/backends", framing="hashed", logs=_install):
    """Every registered connector, at the endpoint the operator configured for it."""

    def answer(self, caller: Caller) -> list[BackendResponse]:  # noqa: ARG002 -- install-wide
        return list_backends()


class BackendHealthParams(
    ReadParams, read=ReadKind.BACKEND_HEALTH, route="/backends/{backend_id}/health", framing="hashed", logs=_machine
):
    """Whether a launch against this backend would be admitted, by the reading admission itself
    takes.

    A down backend is an answer, never an error; only an unregistered ``backend_id`` is not found.
    """

    backend_id: str = Field(min_length=1, max_length=128)

    async def answer(self, caller: Caller) -> BackendHealthResponse:  # noqa: ARG002 -- install-wide
        return await backend_health(self.backend_id)


class HierarchyParams(
    HierarchyInput,
    ReadParams,
    read=ReadKind.HIERARCHY,
    route="/hierarchy",
    render="application.views.render.answers:cycles",
):
    @property
    def inside(self) -> CyclePath:
        return () if self.address is None else Subject.parse_address(self.address).path

    def stores(self, caller: Caller) -> Stores:
        # The address's root, never the leaf filter: `campaign` is read inside it.
        inside = self.inside
        return read_stores(caller.stores, inside[0].campaign_id if inside else self.campaign)

    def folds(self, caller: Caller) -> Folds:
        return entry_logs(inner_tree(self.stores(caller), self.inside)), lambda: self.answer(caller)

    def answer(self, caller: Caller) -> HierarchyResponse:
        stores, inside = self.stores(caller), self.inside
        named = None if self.campaign is None else Subject(self.campaign, inside=inside)
        return list_hierarchy(
            stores,
            inside=inside,
            dataset=self.dataset,
            lifecycle=self.lifecycle,
            campaign_id=None if named is None else resolve_subject(stores, named).campaign_id,
            attached_only=self.attached,
            depth=self.depth,
        )


class HierarchyStepsParams(ReadParams, read=ReadKind.HIERARCHY_STEPS, route="/hierarchy/{address:path}/@"):
    """The cycle's chronology: its steps, its forks' and its inner runs', merged by time.

    The replay read: the SSE tail always seeks to EOF, so history has no other home. Windowed
    newest-first, delivered oldest-first; ``before`` is the opaque ``cursor_prev`` of a prior
    window (absent = the head window, malformed = refused). Consecutive windows page back without
    overlap or hole; any window revalidates with ``If-None-Match``.
    """

    address: str = Field(min_length=1, description="A cycle's hierarchy address")
    limit: int = Field(default=DEFAULT_STEP_LIMIT, ge=1, le=MAX_STEP_LIMIT)
    before: str | None = Field(default=None, description="A prior window's `cursor_prev`")

    def opened(self, caller: Caller) -> FamilyRay:
        return open_family_ray(
            _addressed(caller, self.address),
            Subject.parse_address(self.address).path,
            limit=self.limit,
            before=self.before,
        )

    def folds(self, caller: Caller) -> Folds:
        steps = self.opened(caller)
        return steps.folds, steps.window

    def answer(self, caller: Caller) -> HierarchySteps:
        return self.opened(caller).window()


class HierarchySubtreeParams(ReadParams, read=ReadKind.HIERARCHY_SUBTREE, route="/hierarchy/{address:path}"):
    """The entry at ``address`` with every level under it: cycles, rounds, candidates, and each
    inner campaign's outline; an inner campaign is read whole at its own address.

    ``at`` is a line of the ledger of ``at_cycle``: a cycle minted later is not in the subtree,
    and run-state stays live. ``lens`` re-grades rows with one part of the evaluator laid anew
    (``evaluator:<name>=<expression>``), or with early abort off (``abort:all_off``); ``samples`` masks to those sample ids. With neither, the subtree is the
    raw read. Not found where no entry stands at ``address``.

    A nested address answers about its own campaign: a lens compiles against it and what is under it, a fault
    in a sibling or past an enclosing campaign's lines spares it, and an unreadable nested manifest is unreadable.
    """

    address: str = Field(min_length=1, description="The entry's hierarchy address")
    lens: str | None = Field(
        default=None, max_length=4096, description="`evaluator:<name>=<expression>` or `abort:<variant>`"
    )
    samples: str | None = Field(default=None, description="A comma-separated sample-id mask")
    at: int | None = Field(default=None, ge=0, description="A line of `at_cycle`'s own ledger")
    at_cycle: str | None = Field(default=None, description="A whole cycle path, root hop included; absent, the root's")

    def stores(self, caller: Caller) -> Stores:
        return _addressed(caller, self.address)

    def folds(self, caller: Caller) -> Folds:
        """The stores the body reads for its address, a scoring pass on one among its live jobs
        (`hierarchy_listing.py::store_version`): its own campaign's family, which it builds, and each campaign
        enclosing it, down whose lines it is placed (`hierarchy_subtree.py::_Build.holding`); a sibling's is none."""
        stores = self.stores(caller)
        subject = Subject.parse_address(self.address)
        own = inner_tree(stores, subject.inside).campaigns.campaign(subject.campaign_id).root_hop
        read = [
            *(
                (inner_tree(stores, subject.inside[:depth]), hop.campaign_id)
                for depth, hop in enumerate(subject.inside)
            ),
            *((c.store, c.path[-1].campaign_id) for c in iter_family_cycles(stores, (*subject.inside, own))),
        ]
        campaigns: dict[Path, tuple[Stores, set[str]]] = {}
        for store, campaign_id in read:
            campaigns.setdefault(store.base_dir, (store, set()))[1].add(campaign_id)
        return FoldedLogs.of(entry_logs(*held) for held in campaigns.values()), lambda: self.answer(caller)

    def answer(self, caller: Caller) -> HierarchyEntry:
        stores = self.stores(caller)
        return hierarchy_subtree(
            stores,
            self.address,
            parse_lens(self.lens, allow_abort=True) if self.lens else None,
            parse_sample_ids(self.samples),
            moment=subtree_moment(stores, self.address, self.at, decode_cycle_path(self.at_cycle)),
        )


class CycleDashboardParams(
    CycleDashboardInput,
    _LeafServed,
    read=ReadKind.CYCLE_DASHBOARD,
    route="/cycles/{address}/dashboard",
    render="application.views.render.answers:dashboard",
):
    def folds(self, caller: Caller) -> Folds:
        cycle = self.viewed(caller)
        spent = spend_logs(cycle.stores, [cycle.hop.campaign_id])
        return FoldedLogs.of((_leaf_logs(cycle), spent)), lambda: self.served(cycle)

    def served(self, cycle: ViewedCycle) -> ServedDashboard | WarmingDashboard:
        """Off a cycle already viewed, which a door reads its validator from first."""
        return served_dashboard(
            cycle.stores, cycle.hop, at=self.at, series=self.series, samples=parse_sample_ids(self.samples)
        )

    def answer(self, caller: Caller) -> ServedDashboard | WarmingDashboard:
        return self.served(self.viewed(caller))


class CycleRoundParams(_LeafServed, read=ReadKind.CYCLE_ROUND, route="/cycles/{address}/rounds/{round_num}"):
    """One round: a closed one's last close's arms and verdict, or the one no file holds yet.

    A fork answers for the rounds it inherited; any other round is not found.
    ``at`` is the dashboard read's: the round as it stood at that line of the cycle's own ledger.
    """

    round_num: int = Field(ge=0)
    at: int | None = Field(default=None, ge=0, description="A line of the leaf cycle's own ledger")

    def served(self, cycle: ViewedCycle) -> RoundView:
        round_ = served_round(cycle.stores, cycle.hop, self.round_num, moment=cycle.moment(self.at))
        if round_ is None:
            raise NotFoundError(
                f"Round {self.round_num} of '{cycle.hop.campaign_id}/{cycle.hop.cycle_id}' is not served"
            )
        return round_

    def answer(self, caller: Caller) -> RoundView:
        return self.served(self.viewed(caller))


class CycleRoundAuditParams(
    _LeafServed, read=ReadKind.CYCLE_ROUND_AUDIT, route="/cycles/{address}/rounds/{round_num}/audit"
):
    """The round's audit twin: the per-node LLM I/O, which the round beside it does not carry.

    A fork answers for the rounds it inherited; ``null`` where the ledger holds none: a round
    still open, or one that ran no optimizer call.
    """

    round_num: int = Field(ge=0)

    def served(self, cycle: ViewedCycle) -> RoundAudit | None:
        return round_audit(cycle, self.round_num)

    def answer(self, caller: Caller) -> RoundAudit | None:
        return self.served(self.viewed(caller))


class CycleExportParams(
    CycleExportInput,
    _CycleRead,
    read=ReadKind.CYCLE_EXPORT,
    route="/cycles/{address}/export",
    framing="file",
    render="application.views.render.answers:export_written",
):
    def answer(self, caller: Caller) -> ExportFiles:
        return export_cycle(self.stores(caller), self.path, self.tier)


class CycleEventsParams(
    _CycleRead, read=ReadKind.CYCLE_EVENTS, route="/cycles/{address}/events:subscribe", frame=StampedEnvelope
):
    """Subscribe to a cycle's live ledger over SSE.

    Not found only for an unknown cycle; a running, paused or finished one answers one
    ``stream_snapshot`` frame (``payload`` = the served dashboard, ``sequence`` = the head it
    read), then every later record as a bodiless frame (``kind`` = its record_type,
    ``sequence`` = its ledger offset), with a heartbeat comment every 15 s; every frame names
    its ``landing``. Resumed on a frame's ``since`` and ``landing``, it answers only the lines
    past it; on a cursor of another landing, a snapshot first. It ends at the first tick its
    caller's session or token no longer stands.
    """

    since: int | None = Field(default=None, ge=0, description="The `sequence` of the last frame the asker read.")
    landing: str | None = Field(default=None, description="The `landing` that frame named; asked with `since` alone.")

    @model_validator(mode="after")
    def _cursor_whole(self) -> Self:
        if (self.since is None) != (self.landing is None):
            raise ValueError("a cursor is `since` and `landing` together")
        return self

    def answer(self, caller: Caller) -> AsyncIterator[CycleFrame]:
        return cycle_event_frames(caller, self.viewed(caller), self.since, self.landing)


class FeedParams(ReadParams, read=ReadKind.FEED, route="/feed", frame=StampedFeedFrame):
    """What moved, over SSE: a ``FeedFrame`` hints a re-ask; each read's body is the truth."""

    def answer(self, caller: Caller) -> AsyncIterator[FeedFrame]:
        return feed_frames(caller)


class CycleFilesParams(_CycleRead, read=ReadKind.CYCLE_FILES, route="/cycles/{address}/files", framing="hashed"):
    """The recursive file tree of the cycle directory plus the campaign-level artifacts."""

    def answer(self, caller: Caller) -> FilesResponse:
        return cycle_files.list_cycle_files(self.stores(caller), self.path)


class CycleFileParams(_CycleRead, read=ReadKind.CYCLE_FILE, route="/cycles/{address}/file", framing="hashed"):
    """The contents of one file under the addressed cycle's scope or its campaign's."""

    scope: FileScope
    # `path` on the wire; `path` here is the cycle's own.
    file: str = Field(min_length=1, alias="path", description="Relative path under the chosen scope root")

    def answer(self, caller: Caller) -> FileContentResponse:
        return cycle_files.read_cycle_file(self.stores(caller), self.path, scope=self.scope, file=self.file)


class EvidenceParams(
    EvidenceInput,
    ReadParams,
    read=ReadKind.EVIDENCE,
    route="/evidence",
    render="application.views.render.answers:evidence",
):
    def folds(self, caller: Caller) -> Folds[Evidence]:
        stores = caller.stores
        subjects = [resolve_subject(stores, Subject.parse(raw)) for raw in self.subject]
        # The grading subject's campaign is read too: its evaluator decides what the rest read under.
        graded_by = resolve_subject(stores, Subject.parse(self.graded_by)) if self.graded_by else None
        held = located(stores, subjects if graded_by is None else [*subjects, graded_by])

        def build() -> Evidence:
            read = select_evidence(
                stores,
                subjects=subjects,
                dataset=self.dataset,
                grid=self.grid,
                include_ranking=self.ranking,
                include_winner_chain=self.winner_chain,
                include_config=self.config,
                metric=self.metric,
                graded_by=graded_by,
                held=held,
            )
            if read.head_to_head is not None and (against := read.head_to_head.guard.campaign) is not None:
                # On a read's own thread, whose loop its commands' prices are asked on.
                read.head_to_head.answer = asyncio.run(campaign_answer(stores, against))
            return read

        return evidence_logs(stores, held, self.dataset), build

    def answer(self, caller: Caller) -> Evidence:
        return self.folds(caller)[1]()


class HeadToHeadPriceParams(
    HeadToHeadPriceInput,
    ReadParams,
    read=ReadKind.HEAD_TO_HEAD_PRICE,
    route="/head-to-head/price",
    framing="hashed",
    logs=_entries,
    method="POST",
    render="application.views.render.answers:head_to_head_price",
):
    async def answer(self, caller: Caller) -> HeadToHeadPrice:
        dataset = offered_dataset(caller.stores, self.plan.dataset_name)
        return await dataset_price(caller.stores, self.plan, dataset)


class DraftParams(
    DraftAddressed, ReadParams, read=ReadKind.DRAFT, route="/drafts/{draft_id}", framing="hashed", logs=_account
):
    """Re-open a check-in: its draft and its last resolver turn. Not found once started or
    discarded."""

    async def answer(self, caller: Caller) -> DraftReopenResponse:
        return await reopen_draft(caller.stores, self.draft_id)


class StartPreviewParams(
    StartCheckinPayload,
    ReadParams,
    read=ReadKind.DRAFT_START_PREVIEW,
    route="/drafts/{draft_id}/start-preview",
    framing="hashed",
    logs=_account,
    method="POST",
):
    """The `start-checkin` press of this ask and what it costs: the launch's own fields, and the arms it starts as
    one head-to-head in place of one campaign, priced on the source its Start opens. Refused where the Start's read
    refuses.

    A read despite the POST: no LLM call is made and nothing is started.
    """

    arms: list[ArmRequest] = Field(
        default_factory=list, max_length=16, description="Empty: one campaign. Each arm runs the launch's bound."
    )
    head_to_head_id: ArmName | None = Field(default=None, description="The head-to-head the arms join; with an arm.")

    @model_validator(mode="after")
    def _arms_join_one_head_to_head(self) -> StartPreviewParams:
        if self.head_to_head is not None:
            raise ValueError("ask the arms as `arms` and `head_to_head_id`: the press is served")
        if bool(self.arms) != (self.head_to_head_id is not None):
            raise ValueError("arms join a head-to-head: name `head_to_head_id` with an arm, and only then")
        return self

    async def answer(self, caller: Caller) -> StartPreview:
        asked = StartCheckinPayload(**{name: getattr(self, name) for name in StartCheckinPayload.model_fields})
        return await start_preview(caller.stores, asked, self.arms, self.head_to_head_id)


class MintPreviewParams(
    MintCampaignPayload,
    ReadParams,
    read=ReadKind.START_PREVIEW,
    route="/start-preview",
    framing="hashed",
    logs=_entries,
    method="POST",
):
    """The `mint-campaign` press of this ask: every refusal its start owes, and the most it may cost.

    A read despite the POST: no LLM call is made and nothing is minted.
    """

    async def answer(self, caller: Caller) -> StartPreview:
        asked = MintCampaignPayload(**{name: getattr(self, name) for name in MintCampaignPayload.model_fields})
        return await start_preview(caller.stores, asked)


class CampaignPipelineParams(
    CampaignAddressed,
    ReadParams,
    read=ReadKind.CAMPAIGN_PIPELINE,
    route="/campaigns/{campaign_id}/pipeline",
    framing="hashed",
    logs=_account,
):
    """What this campaign runs, the one server-owned answer; ownership-gated, not found on a
    cross-tenant read but the exhibit's (`exhibit.py::read_stores`)."""

    campaign_id: str = Field(min_length=1, description="The campaign's address, at any depth")
    at: str = Field(
        default="", description="Searchpoint subject (`Subject.parse` grammar); defaults to the campaign root"
    )

    def answer(self, caller: Caller) -> CampaignPipelineResponse:
        root = pipeline_subject(self.at, self.campaign_id).root_campaign_id
        return resolve_pipeline_at(read_stores(caller.stores, root), self.campaign_id, self.at)


class ForkPreviewParams(
    ForkCyclePayload,
    ReadParams,
    read=ReadKind.CYCLE_FORK_PREVIEW,
    route="/cycles/{address}/fork-preview",
    framing="hashed",
    logs=_entries,
    method="POST",
):
    """The `fork-cycle` press of this ask, with what the fork would meet: its steer's verdict on the
    babysit path and its launch's refusal, asked without forking. The ask is the press's own field
    set, its `start` as the editor holds it, whole.

    A read despite the POST: nothing is written, and no capability is needed to ask.
    """

    def answer(self, caller: Caller) -> ForkPreviewResponse:
        cycle = view_cycle(_addressed(caller, self.address), self.path)
        asked = ForkCyclePayload(**{name: getattr(self, name) for name in ForkCyclePayload.model_fields})
        return fork_preview(cycle.stores, cycle.hop, asked)


class ConfigMapParams(
    CampaignAddressed,
    ReadParams,
    read=ReadKind.CONFIG_MAP,
    route="/campaigns/{campaign_id}/config-map",
    framing="hashed",
    logs=_account,
):
    """One campaign's knob coupling and provenance map: what moves which estimand, what
    overwrites what, which knobs collide.

    Read over the config its root runs under; not found on a cross-user read.
    """

    def answer(self, caller: Caller) -> ConfigMapResponse:
        return campaign_config_map(caller.stores, self.campaign_id)


class CampaignStorageParams(
    CampaignAddressed,
    ReadParams,
    read=ReadKind.CAMPAIGN_STORAGE,
    route="/campaigns/{campaign_id}/storage",
    framing="hashed",
    logs=_store,
):
    """On-disk size of the campaign tree, split into its MECE leaves. Not found on a
    cross-user read."""

    def answer(self, caller: Caller) -> LeafBytes:
        return campaign_storage(caller.stores, self.campaign_id)


class WorkspaceStorageParams(
    ReadParams, read=ReadKind.WORKSPACE_STORAGE, route="/workspace/storage", framing="hashed", logs=_store
):
    """On-disk size per campaign across the caller's workspace, fattest first, archived
    campaigns included.

    The shared caches and a residual ``other`` slice ride along, so the total is the tenant's real
    footprint.
    """

    def answer(self, caller: Caller) -> WorkspaceStorageResponse:
        return workspace_storage(caller.stores)


class ArchiveDatasetsParams(
    ReadParams,
    read=ReadKind.ARCHIVE_DATASETS,
    route="/workspace/archive/datasets",
    logs=lambda caller: store_logs(caller.stores),
):
    """The datasets the account's measurement archive holds answers of, by label: the only scopes
    a compaction pass or a reclaim can name."""

    # Its store's stamps hold the archive's cells and the account's dataset labels.
    def answer(self, caller: Caller) -> ArchiveDatasets:
        return archive_datasets(caller.stores)


class ArchiveInventoryParams(
    ArchiveInventoryInput,
    ReadParams,
    read=ReadKind.ARCHIVE_INVENTORY,
    route="/workspace/archive/inventory",
    framing="hashed",
    logs=_store,
    render="application.views.render.maintenance:inventory",
):
    def answer(self, caller: Caller) -> ArchiveInventory:
        return inventory_measurement_archive(caller.stores, dataset=self.dataset)


class DatasetsParams(ReadParams, read=ReadKind.DATASETS, route="/datasets", framing="hashed", logs=_account):
    """Every dataset this identity may read: its own tenant origins, then install content."""

    def answer(self, caller: Caller) -> DatasetIndexResponse:
        return DatasetIndexResponse(datasets=list_datasets(caller.stores))


class DatasetPipelineParams(
    ReadParams, read=ReadKind.DATASET_PIPELINE, route="/datasets/{name:path}/pipeline", framing="hashed", logs=_account
):
    """One dataset's declared pipeline, gated by the resolver every dataset read shares."""

    name: DatasetName = Field(min_length=1, description="The dataset name")

    async def answer(self, caller: Caller) -> DatasetPipelineResponse:
        return await resolve_pipeline_for_dataset(caller.stores, self.name)


class DatasetCellsParams(
    DatasetCellsInput,
    ReadParams,
    read=ReadKind.DATASET_CELLS,
    route="/datasets/{name:path}/cells",
    render="application.views.render.answers:measurement_log",
):
    def scoped(self, stores: Stores) -> CellsScope:
        return cells_scope(stores, self.name, scope=self.scope, at=self.at, address=self.address)

    def logged(self, cells: CellsScope) -> CellsResponse:
        """Resolved here, lazily: `folds` builds the scope on every poll, an unmoved one
        reads nothing more."""
        return measurement_log(
            cells,
            limit=self.limit,
            max_unmeasured=self.max_unmeasured,
            order=self.order,
            candidate_id=self.candidate_id,
            round=self.round,
            status=self.status,
        )

    def folds(self, caller: Caller) -> Folds:
        cells = self.scoped(caller.stores)
        return cells.folds, lambda: self.logged(cells)

    def answer(self, caller: Caller) -> CellsResponse:
        return self.logged(self.scoped(caller.stores))


class AnswerParams(ReadParams, read=ReadKind.ANSWER, route="/answers/{answer}", framing="hashed", logs=_store):
    """One answer opened: its row assembled into a trace, graded as it was filed."""

    # `answer` on the wire; `answer` is the read's own method.
    answer_id: str = Field(min_length=1, alias="answer", description="The answer's address in the log")

    def answer(self, caller: Caller) -> Cell:
        return open_cell(caller.stores, self.answer_id)


class OriginsParams(ReadParams, read=ReadKind.ORIGINS, route="/origins", framing="hashed", logs=_entries):
    """Every minted origin in the caller's tenant, newest first; a dataset no campaign ran is the
    ``datasets`` read's.

    Tenant-scoped, not owner-filtered.
    """

    def answer(self, caller: Caller) -> OriginListResponse:
        return list_origins(caller.stores)


# The last model is declared above, so a row answered by none fails right here.
if _unanswered := sorted(set(ReadKind) - PARAMS_FOR_READ.keys()):
    raise RuntimeError(f"read kinds answered by no params model: {_unanswered}")


def _at_route(model: type[ReadParams], path: str) -> dict[str, str] | None:
    """*path*'s slots under the row's route; ``None`` where it is another's. Matched still encoded, so a slot
    encoded whole is one segment whatever it holds."""
    pattern = _SLOT.sub(lambda slot: f"(?P<{slot[1]}>{'.+' if slot[2] else '[^/]+'})", model.route)
    found = re.fullmatch(pattern, path)
    return None if found is None else {name: unquote(text) for name, text in found.groupdict().items()}


def read_at(address: str) -> ReadParams:
    """The read an address asks (`ReadParams.read_address`): the first row, in `ReadKind` order as the routes mount,
    whose route takes its path, its fields read as text and refused as every door refuses them."""
    path, _, query = address.partition("?")
    for model in (PARAMS_FOR_READ[read] for read in ReadKind):
        if model.method != "GET" or (slots := _at_route(model, path)) is None:
            continue
        lists = {
            field.alias or name for name, field in model.model_fields.items() if get_origin(field.annotation) is list
        }
        asked: dict[str, list[str]] = {}
        for name, text in parse_qsl(query, keep_blank_values=True):
            asked.setdefault(name, []).append(text)
        if doubled := sorted(asked.keys() & slots.keys() | {n for n, texts in asked.items() if len(texts) > 1} - lists):
            raise OperatorInputError(f"{path} takes one value of {', '.join(doubled)}")
        fields = {name: texts if name in lists else texts[0] for name, texts in asked.items()}
        return OperatorInputError.validating(model, {**slots, **fields})
    raise NotFoundError(f"No read is asked at {path!r}")
