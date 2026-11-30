"""Every file under the data root, by the one row that names it: what a reset does to it and the shape a landing proves."""

from __future__ import annotations

import functools
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from enum import Enum
from io import BytesIO
from pathlib import Path, PurePosixPath
from typing import Any, NamedTuple

from pydantic import TypeAdapter, ValidationError

from promptpotter.config.paths import (
    ACCOUNTS_LOCK,
    ADMISSION_LOCK,
    BLOCK_PACKS_DIR,
    ENDED_JOBS_DIR,
    INSTALL_CACHE_DIR,
    JOBS_DIR,
    JUDGE_REUSE_DIR,
    LANDING_FILE,
    LEDGER_FOLDS_DIR,
    LIVE_JOBS_INDEX,
    MACHINE_DIR,
    MEASUREMENTS_DIR,
    OPTIMIZER_REUSE_DIR,
    PRODUCERS_DIR,
    PROJECTS_DIR,
    QUEUED_JOBS_DIR,
    READOUT_POINTER,
    REFUSED_JOBS_DIR,
    UNSWEPT_DIR,
)
from promptpotter.config.prompt_blocks import PACK_FILE
from promptpotter.domain.archive_row import ArchiveConfig, ArchiveEntry, FiledAnswer
from promptpotter.domain.bank import Bank
from promptpotter.domain.bulletin import BulletinBoard
from promptpotter.domain.campaign import Campaign, Group
from promptpotter.domain.checkin_draft import DraftFile
from promptpotter.domain.command_events import COMMAND_LOG_ADAPTER, QUEUED_LAUNCH
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.export import PromptExport, parse_prompt_export
from promptpotter.domain.free_tier_file import FREE_TIER_ADAPTER
from promptpotter.domain.job import JOB_ADAPTER, LIVE_JOB_IDS, UNSWEPT_FAULTS
from promptpotter.domain.kinds import KindTable
from promptpotter.domain.money_fold import Money
from promptpotter.domain.pipeline_manifest import AUTHORED_MANIFEST, CHECKIN_MANIFEST
from promptpotter.domain.prompt_block import BlockPack
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.ruler import RulerFold
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.identity.grants import (
    Blocklist,
    GrantsFile,
    IdentityPaths,
)
from promptpotter.infrastructure.identity.oidc import ProviderConfigBundle, SessionData
from promptpotter.infrastructure.identity.tokens import TokensFile
from promptpotter.infrastructure.llm import capabilities as caps
from promptpotter.infrastructure.llm.base import LLMResponse
from promptpotter.infrastructure.llm.model_catalogue import CATALOGUE_FILE, CATALOGUE_SHAPE
from promptpotter.infrastructure.llm.pricing import ROUTE_ANSWER, ROUTE_ANSWERS_DIR, RatesFile
from promptpotter.infrastructure.outbound import NOTICES_FILE, FiledNotice, filed_notice
from promptpotter.infrastructure.store.archive_queries import SampleFoldRow
from promptpotter.infrastructure.store.command_log import COMMAND_LOG_FILE
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_FILE,
    FRAMING_FILE,
    MATERIALIZED_PANEL,
    MATERIALIZED_PANEL_FILE,
    ORIGIN_FILE,
    DatasetFraming,
    dataset_framing,
    definition_layer,
    origin_layer,
)
from promptpotter.infrastructure.store.draft_store import DRAFT_FILE
from promptpotter.infrastructure.store.io import (
    ARCHIVE_HOMES_DIR,
    CAMPAIGNS_DIR,
    DRAFTS_DIR,
    INNER_SANDBOXES_DIR,
    STAMP_EPOCH_FILE,
    STAMP_FILE,
    WORKSPACE_SHAPES,
    WORKSPACE_STATE_DIR,
    complete_lines,
    globbed,
    iter_files,
    parse_yaml,
    prune_empty_dirs,
    read_bytes_optional,
    read_lines,
    rewrite_lines,
    unlink_robust,
    write_lock_name,
)
from promptpotter.infrastructure.store.layout import (
    GROUPS_DIR,
    ROUND_GLOB,
    CampaignLayout,
    CycleLayout,
    SandboxOwner,
    campaign_cycles_dir,
    declared_files,
    sandbox_owner_path,
)
from promptpotter.infrastructure.store.measurement_archive import (
    ArchiveFile,
    MovedFields,
    answer_of,
    decode_cold,
    index_row,
)
from promptpotter.infrastructure.store.read_model import charge_book_fold, ledger_line
from promptpotter.infrastructure.store.ruler_store import RULER_FILE
from promptpotter.infrastructure.store.tenant_dataset_store import (
    BANKS_DIR,
    CUTS_FILE,
    LABELS_FILE,
    MATERIALIZED_DIR,
    TASK_CONTEXT_DIR,
    UPLOADS_DIR,
    BankCut,
    BankLabel,
    read_bank,
    read_task_context,
)
from promptpotter.infrastructure.store.user_store import (
    CONSENT_FILE,
    USER_FILE,
    ConsentLine,
    User,
)
from promptpotter.infrastructure.store.visit_records import (
    VISIT_RECORDS_DIR,
    VisitRecord,
    visit_record,
)
from promptpotter.infrastructure.store.wallet_store import (
    API_KEYS_FILE,
    CHARGES_FILE,
    GRANT_FILE,
    CouponGrant,
    SealedKeys,
)
from promptpotter.shared.errors import validation_reason
from promptpotter.shared.worded import Worded


class Fate(Enum):
    # Who an account is, what the install is configured with, what launched today, who the host is,
    # or what it told the accounts: kept, and one that does not load refuses a landing until a
    # migration rewrites it.
    SURVIVOR = "SURVIVOR"
    # Kept while it loads, and dropped by a landing once it does not, which says so: what is
    # content-keyed and paid for, or a sign-in its person makes again. A line file drops by the
    # row (`Kind.drops_rows`), counted by why.
    CACHE = "CACHE"
    # Dropped by a reset. One a landing cannot prove (it does not load, or its fold refuses) goes
    # with its run unit (`run_unit`), which the landing says; one a live run reaches refuses it.
    RUN = "RUN"
    # A lock or marker the box's processes hold: kept, never parsed.
    MACHINE = "MACHINE"


class Scope(Enum):
    prefixes: tuple[str, ...]

    INSTALL = ("",)
    ACCOUNT = (f"{PROJECTS_DIR}/*",)
    WORKSPACE = WORKSPACE_SHAPES
    ARCHIVE_HOME = (f"{PROJECTS_DIR}/*", f"{ARCHIVE_HOMES_DIR}/*")

    def __init__(self, *prefixes: str) -> None:
        self.prefixes = prefixes


class Opaque(NamedTuple):
    """A row a landing proves by presence alone, and why no shape loads its bytes."""

    why: str


class Parsed(NamedTuple):
    """A row a landing proves by its reader's parse; ``model`` is what the reader parses into (a
    type, or the `KindTable` whose kinds it parses by), and its shape is what the row hashes."""

    read: Callable[[bytes], object]
    model: object


class FoldedLines(NamedTuple):
    """A row a landing proves by its reader's fold over the whole file, never each line's parse:
    lines that each parse can still fold wrong."""

    fold: Callable[[bytes], object]
    model: object


type Shape = TypeAdapter[Any] | Parsed | Opaque | FoldedLines

_HELD = Opaque("a lock or marker its process holds, never parsed")
_AUDIT = Opaque("an audit trail its writer appends and no reader parses")
_TREE = Opaque("a file of a tree another tool owns, read by that tool alone")
_FOR_A_PERSON = Opaque("written for a person to read, never read back")
_PICKLED = Opaque("folds this process pickled, by their ledger's file_sig and code")


_compiled = functools.cache(globbed)


class Kind(NamedTuple):
    name: str
    scope: Scope
    glob: str
    fate: Fate
    shape: Shape

    @property
    def patterns(self) -> tuple[str, ...]:
        return tuple(f"{p}/{self.glob}" if p else self.glob for p in self.scope.prefixes)

    @property
    def lock_patterns(self) -> tuple[str, ...]:
        """`io.py`'s write lock beside each file the row names; a subtree's rows name their own."""
        return tuple(
            f"{head}/{write_lock_name(tail)}" if head else write_lock_name(tail)
            for head, _, tail in (p.rpartition("/") for p in self.patterns)
            if tail != "**"
        )

    @property
    def durable(self) -> bool:
        """Its write fsyncs file and directory (`io.py::complete_durable`): who an account is
        and what the install is set with, which a power loss must not empty; run data stays fast,
        and a charge line is durable by its record (`ChargeBook.append`)."""
        return self.fate is Fate.SURVIVOR

    @property
    def per_line(self) -> bool:
        return self.glob.endswith(".jsonl") and not isinstance(self.shape, FoldedLines)

    @property
    def drops_rows(self) -> bool:
        """A line cache a landing proves row by row: a row that does not load drops, the rest kept."""
        return self.fate is Fate.CACHE and self.per_line and not isinstance(self.shape, Opaque)

    @property
    def authored(self) -> bool:
        """YAML, decoded before its model checks it."""
        return self.glob.endswith(".yaml")

    def matches(self, rel: PurePosixPath) -> bool:
        return _compiled(self.patterns).match(rel.as_posix()) is not None

    def locks(self, rel: PurePosixPath) -> bool:
        patterns = self.lock_patterns
        return bool(patterns) and _compiled(patterns).match(rel.as_posix()) is not None


# The key of the record schema the data root last landed under (`maintenance/landing.py`).
LANDED_SCHEMA_FILE = ".landed-schema"

_IDENTITY = IdentityPaths(Path(PROJECTS_DIR))
_BLOCK_PACK = f"{BLOCK_PACKS_DIR}/*/{PACK_FILE}"
_INSTALL, _SURVIVOR = Scope.INSTALL, Fate.SURVIVOR

# An install's shadows of a shipped manifest: their shape here, and their reader's proof in the
# landing (`maintenance/landing.py`), which reads them as the API's boot does.
OPTIMIZER_SHADOW = Kind(
    "optimizer manifest", _INSTALL, "optimizers/*/pipeline.yaml", _SURVIVOR, AUTHORED_MANIFEST
)
CHECKIN_SHADOW = Kind(
    "check-in manifest", _INSTALL, "checkin/pipeline.yaml", _SURVIVOR, CHECKIN_MANIFEST
)

INSTALL_KINDS: tuple[Kind, ...] = (
    Kind(
        "sign-in providers",
        _INSTALL,
        _IDENTITY.provider_config.as_posix(),
        _SURVIVOR,
        TypeAdapter(ProviderConfigBundle),
    ),
    Kind("blocklist", _INSTALL, _IDENTITY.blocklist.as_posix(), _SURVIVOR, TypeAdapter(Blocklist)),
    Kind("blocklist audit", _INSTALL, _IDENTITY.blocklist_audit.as_posix(), _SURVIVOR, _AUDIT),
    Kind("grants", _INSTALL, _IDENTITY.grants.as_posix(), _SURVIVOR, TypeAdapter(GrantsFile)),
    Kind("grants audit", _INSTALL, _IDENTITY.grants_audit.as_posix(), _SURVIVOR, _AUDIT),
    # Who an account is: its API tokens survive as its keys do.
    Kind("api tokens", _INSTALL, _IDENTITY.tokens.as_posix(), _SURVIVOR, TypeAdapter(TokensFile)),
    # What the host told every account, and what each dismissed: a wipe it warns of must not take it.
    Kind(
        "bulletins", _INSTALL, _IDENTITY.bulletins.as_posix(), _SURVIVOR, TypeAdapter(BulletinBoard)
    ),
    Kind(
        "session",
        _INSTALL,
        (_IDENTITY.sessions_dir / "*.json").as_posix(),
        Fate.CACHE,
        TypeAdapter(SessionData),
    ),
    # The app's perimeter log, 90 days deep: no account is in it, so a reset takes it.
    Kind(
        "app visits",
        _INSTALL,
        f"{VISIT_RECORDS_DIR}/*.jsonl",
        Fate.RUN,
        Parsed(visit_record, VisitRecord),
    ),
    # Every operator notice and its outcome (`outbound.py::notify_operator`): run data, a reset takes it.
    Kind("operator notices", _INSTALL, NOTICES_FILE, Fate.RUN, Parsed(filed_notice, FiledNotice)),
    Kind("install block pack", _INSTALL, _BLOCK_PACK, _SURVIVOR, TypeAdapter(BlockPack)),
    Kind("environment", _INSTALL, ".env", _SURVIVOR, Opaque("dotenv lines the settings read")),
    Kind("free tier", _INSTALL, "free_tier.yaml", _SURVIVOR, FREE_TIER_ADAPTER),
    OPTIMIZER_SHADOW,
    CHECKIN_SHADOW,
    Kind("model catalogue", _INSTALL, CATALOGUE_FILE, _SURVIVOR, CATALOGUE_SHAPE),
    Kind("model rates", _INSTALL, "rates.json", Fate.CACHE, TypeAdapter(RatesFile)),
    Kind("model capabilities", _INSTALL, caps.CAPABILITIES_CACHE, Fate.CACHE, caps.CACHE_SHAPE),
    Kind("route ceilings", _INSTALL, f"{ROUTE_ANSWERS_DIR}/*.json", Fate.CACHE, ROUTE_ANSWER),
    # `HF_HOME`, set by `deploy-linux/install-service.sh`: the only path its unit may write.
    Kind("dataset fetch cache", _INSTALL, f"{INSTALL_CACHE_DIR}/huggingface/**", Fate.CACHE, _TREE),
    Kind("ledger fold snapshot", _INSTALL, f"{LEDGER_FOLDS_DIR}/*.pickle", Fate.CACHE, _PICKLED),
    # Today's launches are what the daily quota counts, so a reset keeps them.
    Kind("job", _INSTALL, f"{JOBS_DIR}/*.json", _SURVIVOR, JOB_ADAPTER),
    Kind("live-jobs index", _INSTALL, f"{JOBS_DIR}/{LIVE_JOBS_INDEX}", _SURVIVOR, LIVE_JOB_IDS),
    # A queued launch's ask: it survives a restart, which the queue outlives.
    Kind(
        "queued launch", _INSTALL, f"{JOBS_DIR}/{QUEUED_JOBS_DIR}/*.json", _SURVIVOR, QUEUED_LAUNCH
    ),
    Kind("ended job", _INSTALL, f"{JOBS_DIR}/{ENDED_JOBS_DIR}/*.json", Fate.RUN, JOB_ADAPTER),
    # Run data, never the job's: a survivor's model holds no served words.
    Kind(
        "launch refusal",
        _INSTALL,
        f"{JOBS_DIR}/{REFUSED_JOBS_DIR}/*.json",
        Fate.RUN,
        TypeAdapter(Refusal),
    ),
    Kind("landing", _INSTALL, f"{JOBS_DIR}/{LANDING_FILE}", Fate.MACHINE, _HELD),
    Kind(
        "landed schema",
        _INSTALL,
        f"{JOBS_DIR}/{LANDED_SCHEMA_FILE}",
        Fate.MACHINE,
        Opaque("the landing's own stamp: one this build cannot read lands the root again"),
    ),
    Kind("admission lock", _INSTALL, f"{JOBS_DIR}/{ADMISSION_LOCK}", Fate.MACHINE, _HELD),
    Kind("producer lock", _INSTALL, f"{JOBS_DIR}/{PRODUCERS_DIR}/*.lock", Fate.MACHINE, _HELD),
    Kind("machine claim", _INSTALL, f"{JOBS_DIR}/{PRODUCERS_DIR}/*.machine", Fate.MACHINE, _HELD),
    Kind("machine slot", _INSTALL, f"{JOBS_DIR}/{MACHINE_DIR}/*/*.lock", Fate.MACHINE, _HELD),
    Kind("unswept step", _INSTALL, f"{JOBS_DIR}/{UNSWEPT_DIR}/*.json", Fate.RUN, UNSWEPT_FAULTS),
    Kind("account opening lock", _INSTALL, f"{PROJECTS_DIR}/{ACCOUNTS_LOCK}", Fate.MACHINE, _HELD),
    Kind(
        "sandbox owner",
        _INSTALL,
        f"{INNER_SANDBOXES_DIR}/*/{sandbox_owner_path(Path()).name}",
        Fate.RUN,
        TypeAdapter(SandboxOwner),
    ),
    Kind("readout pointer", _INSTALL, READOUT_POINTER, Fate.RUN, _FOR_A_PERSON),
)


_DATASETS = "datasets"
_RUN, _WS = Fate.RUN, Scope.WORKSPACE
# The account's charge book: a landing refunds on it what a run it drops billed.
CHARGES = Kind("charges", Scope.ACCOUNT, CHARGES_FILE, _RUN, FoldedLines(charge_book_fold, Money))

ACCOUNT_KINDS: tuple[Kind, ...] = (
    Kind("user", Scope.ACCOUNT, USER_FILE, _SURVIVOR, TypeAdapter(User)),
    # A terms acceptance is its line alone (`UserStore.accepted_terms`).
    Kind("consent trail", Scope.ACCOUNT, CONSENT_FILE, _SURVIVOR, TypeAdapter(ConsentLine)),
    Kind("grant", Scope.ACCOUNT, GRANT_FILE, _RUN, TypeAdapter(CouponGrant)),
    Kind("api keys", Scope.ACCOUNT, API_KEYS_FILE, _SURVIVOR, TypeAdapter(SealedKeys)),
    CHARGES,
    Kind("bank", Scope.ACCOUNT, f"{BANKS_DIR}/*.json", Fate.CACHE, Parsed(read_bank, Bank)),
    # An upload definition's `source:` reads it.
    Kind("upload", Scope.ACCOUNT, f"{UPLOADS_DIR}/**", _RUN, Opaque("an uploaded file's bytes")),
    # A file two rows name takes the first one's shape.
    Kind(
        "dataset definition",
        Scope.WORKSPACE,
        f"{_DATASETS}/**/{DEFINITION_FILE}",
        _RUN,
        Parsed(definition_layer, dict[str, Any] | None),
    ),
    Kind(
        "dataset framing",
        Scope.WORKSPACE,
        f"{_DATASETS}/**/{FRAMING_FILE}",
        _RUN,
        Parsed(dataset_framing, DatasetFraming),
    ),
    Kind(
        "dataset origin",
        Scope.WORKSPACE,
        f"{_DATASETS}/**/{ORIGIN_FILE}",
        _RUN,
        Parsed(origin_layer, dict[str, dict[str, Any]] | None),
    ),
    Kind(
        "dataset file",
        Scope.WORKSPACE,
        f"{_DATASETS}/**",
        _RUN,
        Opaque("a dataset's own file, its connector's"),
    ),
    Kind(
        "task context",
        Scope.WORKSPACE,
        f"{TASK_CONTEXT_DIR}/*.yaml",
        _RUN,
        Parsed(read_task_context, TaskDecomposition),
    ),
    Kind(
        "bank labels", Scope.WORKSPACE, f"{BANKS_DIR}/{LABELS_FILE}", _RUN, TypeAdapter(BankLabel)
    ),
    Kind("account block pack", Scope.WORKSPACE, _BLOCK_PACK, _RUN, TypeAdapter(BlockPack)),
)


class Leaf(Enum):
    """Where a campaign file's bytes count in the storage report."""

    CONNECTOR = "connector"
    # A round checkout less its per-sample rows, which count as `CONNECTOR`.
    STATE = "state"
    TRACE = "trace"
    HISTORY = "history"
    REPORTS = "reports"
    UNCLASSIFIED = "unclassified"


class LeafInfo(NamedTuple):
    label: str
    description: str
    # In the loop's subtotal: what the loop itself wrote, beside the data it read and the backend's.
    loop: bool


LEAF_INFO: Worded[Leaf, LeafInfo] = Worded(
    {
        Leaf.CONNECTOR: LeafInfo(
            "Connector", "What the backend produced: node-I/O cache and per-sample arrays.", False
        ),
        Leaf.STATE: LeafInfo("State", "Round checkouts, less their per-sample rows.", True),
        Leaf.TRACE: LeafInfo("Trace", "Loop telemetry: locks, a detached launch's log.", True),
        Leaf.HISTORY: LeafInfo("History", "The loop's event spine: its ledger.", True),
        Leaf.REPORTS: LeafInfo(
            "Reports", "Readable output: manifest, reports, hard samples.", True
        ),
        Leaf.UNCLASSIFIED: LeafInfo(
            "Unclassified",
            "A file no data-root row names: no leaf claims it, and land-data refuses it.",
            False,
        ),
    }
)
assert LEAF_INFO.keys() == set(Leaf)


class CampaignRow(NamedTuple):
    """A file under a campaign or draft directory, its glob from there."""

    name: str
    glob: str
    leaf: Leaf
    shape: Shape
    # What `delete --keep-results` keeps.
    keepsake: bool = False


_CAMPAIGN_SHAPE: Shape = TypeAdapter(Campaign)
_DRAFT_SHAPE: Shape = TypeAdapter(DraftFile)
# What a run IS: one of these that does not load takes its campaign or draft with it.
_LEDGER = Parsed(ledger_line, RECORDS)
_RUN_RECORDS = (_LEDGER, _CAMPAIGN_SHAPE, _DRAFT_SHAPE)


def _export(raw: bytes) -> object:
    return parse_prompt_export(raw.decode())


def _declared_rows(where: str, at: Path, layout: CycleLayout | CampaignLayout) -> list[CampaignRow]:
    probe = CycleLayout(Path())
    shapes: dict[str, Shape] = {
        CampaignLayout(Path()).manifest.name: _CAMPAIGN_SHAPE,
        probe.export.name: Parsed(_export, PromptExport),
    }
    return [
        CampaignRow(
            f"{where} {p.name}",
            p.as_posix(),
            Leaf.REPORTS,
            shapes.get(p.name, _FOR_A_PERSON),
            keepsake=True,
        )
        for p in declared_files(layout, at)
    ]


def _cycle_rows(where: str, cycle: Path) -> tuple[CampaignRow, ...]:
    """Every file a cycle directory holds, a campaign's or a check-in draft's."""
    layout = CycleLayout(cycle)
    return (
        *_declared_rows(where, cycle, layout),
        CampaignRow(
            f"{where} round", f"{layout.rounds.as_posix()}/{ROUND_GLOB}", Leaf.STATE, _FOR_A_PERSON
        ),
        CampaignRow(f"{where} ledger", layout.ledger.as_posix(), Leaf.HISTORY, _LEDGER),
        CampaignRow(f"{where} producer lock", layout.producer_lock.as_posix(), Leaf.TRACE, _HELD),
        CampaignRow(f"{where} pass lock", layout.pass_lock.as_posix(), Leaf.TRACE, _HELD),
        CampaignRow(f"{where} job log", layout.job_log.as_posix(), Leaf.TRACE, _FOR_A_PERSON),
    )


def _layout_paths(layout: CycleLayout | CampaignLayout) -> set[str]:
    return {
        path.as_posix()
        for name, attr in vars(type(layout)).items()
        if isinstance(attr, property) and isinstance(path := getattr(layout, name), Path)
    }


CAMPAIGN_ROWS: tuple[CampaignRow, ...] = (
    *_declared_rows("campaign", Path(), CampaignLayout(Path())),
    *_cycle_rows("cycle", Path("cycles/*")),
)

# A row is a path its writer takes from the layout, so a row no writer can reach fails here: a
# glob spelled beside the layout is the row a deleted writer leaves behind.
_WRITTEN = _layout_paths(CampaignLayout(Path())) | _layout_paths(CycleLayout(Path("cycles/*")))
assert all(
    any(row.glob == path or row.glob.startswith(f"{path}/") for path in _WRITTEN)
    for row in CAMPAIGN_ROWS
), "a campaign row names a path no layout declares, so nothing writes it"


def campaign_row(rel: PurePosixPath) -> CampaignRow | None:
    """``rel`` is from a campaign directory."""
    return next((r for r in CAMPAIGN_ROWS if _compiled((r.glob,)).match(rel.as_posix())), None)


def strip_to_keepsake(campaign_dir: Path) -> None:
    """A keepsake delete's strip, called by its owner after `CampaignStore.delete_campaign`: each
    cycle file no `CampaignRow.keepsake` row keeps goes."""
    cycles_dir = campaign_cycles_dir(campaign_dir)
    if not cycles_dir.is_dir():
        return
    for cdir in [c for c in cycles_dir.iterdir() if c.is_dir()]:
        rows = [
            (f, campaign_row(PurePosixPath(f.relative_to(campaign_dir).as_posix())))
            for f, _ in iter_files(cdir)
        ]
        for path in [f for f, row in rows if row is None or not row.keepsake]:
            unlink_robust(path)
        prune_empty_dirs(cdir)


def _run_rows(owner: str, rows: tuple[CampaignRow, ...]) -> tuple[Kind, ...]:
    return tuple(
        Kind(r.name, Scope.WORKSPACE, f"{owner}/{r.glob}", Fate.RUN, r.shape) for r in rows
    )


_DRAFT = f"{DRAFTS_DIR}/*"
_CAMPAIGN_KINDS = _run_rows("campaigns/*", CAMPAIGN_ROWS)
_DRAFT_KINDS = _run_rows(_DRAFT, _cycle_rows("draft", Path()))

WORKSPACE_KINDS: tuple[Kind, ...] = (
    *_CAMPAIGN_KINDS,
    *_DRAFT_KINDS,
    Kind("draft", _WS, f"{_DRAFT}/{DRAFT_FILE}", Fate.RUN, _DRAFT_SHAPE),
    # Retired by the hold `reset` takes on it, with the draft it claims.
    Kind("draft claim", _WS, f"{DRAFTS_DIR}/.*.claim", Fate.RUN, _HELD),
    Kind(
        "active session",
        _WS,
        f"{WORKSPACE_STATE_DIR}/active_session.json",
        Fate.RUN,
        TypeAdapter(CycleHop),
    ),
    Kind("workspace ledger", _WS, f"{WORKSPACE_STATE_DIR}/events.jsonl", Fate.RUN, _LEDGER),
    # What was asked, of every subject: a loop's inbox and the trail read it, no survivor fact.
    Kind(
        "command log",
        _WS,
        f"{WORKSPACE_STATE_DIR}/{COMMAND_LOG_FILE}",
        Fate.RUN,
        COMMAND_LOG_ADAPTER,
    ),
    Kind("group", _WS, f"{GROUPS_DIR}/*.json", Fate.RUN, TypeAdapter(Group)),
    Kind("ruler", _WS, RULER_FILE, Fate.RUN, TypeAdapter(RulerFold)),
    Kind(
        "materialized panel",
        _WS,
        f"{MATERIALIZED_DIR}/*/{MATERIALIZED_PANEL_FILE}",
        Fate.RUN,
        MATERIALIZED_PANEL,
    ),
    Kind("materialized dataset", _WS, f"{MATERIALIZED_DIR}/**", Fate.RUN, _TREE),
    Kind("bank cuts", _WS, f"{BANKS_DIR}/{CUTS_FILE}", Fate.RUN, TypeAdapter(BankCut)),
)

# `io.py` names every atomic write's temporary `.<random>.tmp`, beside the file it replaces, and
# holds an OS lock on it until the write lands (Windows: until its close): first in `KINDS`, so a
# crashed write under a survivor's tree is never read as the survivor.
ATOMIC_WRITE = Kind(
    "atomic write", _INSTALL, "**/.*.tmp", Fate.RUN, Opaque("a write a crash cut short")
)

# What a wipe guards a file by: a live writer holds an OS lock on it (a producer, a write in flight).
LIVE_LOCKS = frozenset(
    kind for kind in (*_CAMPAIGN_KINDS, *_DRAFT_KINDS) if kind.name.endswith(" producer lock")
) | {ATOMIC_WRITE}

_ARCHIVE_SHAPES: dict[ArchiveFile, Shape] = {
    ArchiveFile.INDEX: Parsed(index_row, tuple[str, ArchiveEntry]),
    ArchiveFile.CONFIG: TypeAdapter(ArchiveConfig),
    ArchiveFile.CELLS: Parsed(answer_of, FiledAnswer),
    ArchiveFile.COLD: Parsed(decode_cold, list[MovedFields]),
    ArchiveFile.CLAIMS: _HELD,
    ArchiveFile.SAMPLE_FOLD: TypeAdapter(SampleFoldRow),
}
assert set(_ARCHIVE_SHAPES) == set(ArchiveFile), "an archive file no row names"


def _archive_glob(file: ArchiveFile) -> str:
    name = file.file_name("") if not file.keyed else f"*{file.suffix}"
    return "/".join(part for part in (MEASUREMENTS_DIR, file.folder, name) if part)


ARCHIVE_KINDS: tuple[Kind, ...] = (
    *(
        Kind(
            f"archive {file.name.lower()}",
            Scope.ARCHIVE_HOME,
            _archive_glob(file),
            Fate.CACHE,
            shape,
        )
        for file, shape in _ARCHIVE_SHAPES.items()
    ),
    *(
        Kind(
            namespace,
            Scope.ARCHIVE_HOME,
            f"{namespace}/*.json",
            Fate.CACHE,
            TypeAdapter(LLMResponse),
        )
        for namespace in (OPTIMIZER_REUSE_DIR, JUDGE_REUSE_DIR)
    ),
)


def _retired(_raw: bytes) -> object:
    raise ValueError("no row names it: run data a retired writer left")


_RETIRED = Parsed(_retired, None)


KINDS: tuple[Kind, ...] = (
    ATOMIC_WRITE,
    # A subject's version (`io.py::stamp`): its length moves with every write under it.
    Kind("subject stamp", _INSTALL, f"**/{STAMP_FILE}", Fate.MACHINE, Opaque("one byte a write")),
    Kind("stamp epoch", _INSTALL, f"**/{STAMP_EPOCH_FILE}", Fate.MACHINE, Opaque("2 a compaction")),
    *INSTALL_KINDS,
    *ACCOUNT_KINDS,
    *WORKSPACE_KINDS,
    *ARCHIVE_KINDS,
)

# Asked after every row and its write lock: a file under a campaign or a draft that nothing above
# names is run data a retired writer left, which no reader takes, so a landing drops it.
RETIRED_KINDS: tuple[Kind, ...] = (
    Kind("retired run file", _WS, "campaigns/*/**", Fate.RUN, _RETIRED),
    Kind("retired draft file", _WS, f"{_DRAFT}/**", Fate.RUN, _RETIRED),
    Kind("retired diagnostic", _WS, "diagnostics/*.json", Fate.RUN, _RETIRED),
    # A head-to-head's record and its write lock: a group's, under `GROUPS_DIR`, now.
    Kind("retired head-to-head", _WS, "head_to_heads/*", Fate.RUN, _RETIRED),
    # A workspace's model snapshot and override: the install's catalogue and cache hold a model now.
    Kind("retired model capabilities", _WS, ".cache/model_capabilities.json", Fate.RUN, _RETIRED),
    Kind("retired model capability override", _WS, "model_capabilities.yaml", Fate.RUN, _RETIRED),
    # A landing key filed per code revision: the package ships it (`landing_key.py::SHIPPED_KEY`).
    Kind(
        "retired landing key", _INSTALL, f"{INSTALL_CACHE_DIR}/landing-keys/*", Fate.RUN, _RETIRED
    ),
    # A cell claim's row or its own lock: its holder files the answer, under `ArchiveFile.CLAIMS`.
    Kind(
        "retired cell claim row",
        Scope.ARCHIVE_HOME,
        f"{MEASUREMENTS_DIR}/claims/*",
        Fate.RUN,
        _RETIRED,
    ),
)


def run_owner(rel: PurePosixPath) -> PurePosixPath | None:
    """The campaign or draft directory a file under a workspace lies in, an inner sandbox's too."""
    owner = 3 if rel.parts[0] == INNER_SANDBOXES_DIR else 2
    if len(rel.parts) <= owner + 2 or rel.parts[owner] not in (CAMPAIGNS_DIR, DRAFTS_DIR):
        return None
    return PurePosixPath(*rel.parts[: owner + 2])


def run_unit(rel: PurePosixPath, kind: Kind) -> PurePosixPath:
    """What a run file that does not load takes with it: a campaign's or a draft's record its
    campaign or draft whole, so no husk is left that no reader can open; any other file itself."""
    if kind.shape not in _RUN_RECORDS or kind.scope is not Scope.WORKSPACE:
        return rel
    return run_owner(rel) or rel


def _named_first(kind: Kind, pattern: str) -> bool:
    rel = PurePosixPath(pattern.replace("**", "d/e").replace("*", "x"))
    rows = [k for k in KINDS if k.matches(rel)]
    return rows[0] is kind and all(k.fate is kind.fate for k in rows)


assert all(_named_first(kind, p) for kind in KINDS for p in kind.patterns), (
    "a file two rows name takes the first one's fate, so a later row naming it is never read"
)


class Found(NamedTuple):
    kind: Kind
    # The row's write lock: its fate, and never parsed.
    lock: bool


class Staged(NamedTuple):
    """What a landing writes in a file's place, proven before anything is written."""

    path: Path
    data: bytes
    said: str


def read_as_staged(path: Path, staged: Mapping[Path, bytes]) -> bytes | None:
    """*path* as a landing's earlier migrations staged it, else as it stands: a migration reads
    through it, so two reshapes of one survivor compose."""
    return staged[path] if path in staged else read_bytes_optional(path)


def classify(rel: PurePosixPath) -> Found | None:
    """``rel`` is from the data root; ``None`` is a file no row names."""
    if named := next((k for k in KINDS if k.matches(rel)), None):
        return Found(named, lock=False)
    if locked := next((k for k in KINDS if k.locks(rel)), None):
        return Found(locked, lock=True)
    retired = next((k for k in RETIRED_KINDS if k.matches(rel)), None)
    return None if retired is None else Found(retired, lock=False)


def _check(shape: TypeAdapter[Any] | Parsed, kind: Kind, raw: bytes) -> None:
    if isinstance(shape, Parsed):
        shape.read(raw)
    elif kind.authored:
        shape.validate_python(parse_yaml(raw))
    else:
        shape.validate_json(raw)


def load(path: Path, found: Found, staged: bytes | None) -> None:
    """Raises what the file's own reader would; ``staged`` is what a landing writes in its place."""
    kind, shape = found.kind, found.kind.shape
    if found.lock or isinstance(shape, Opaque):
        return
    raw = read_bytes_optional(path) if staged is None else staged
    # Gone since the listing.
    if raw is None:
        return
    if isinstance(shape, FoldedLines):
        shape.fold(raw)
        return
    if not kind.per_line:
        _check(shape, kind, raw)
        return
    for line in complete_lines(BytesIO(raw)):
        if line.strip():
            _check(shape, kind, line)


# What a reader raises on a file it cannot take; a gzip cut short is an `EOFError`.
LOAD_ERRORS = (OSError, ValueError, TypeError, KeyError, EOFError)


def _why(exc: Exception) -> str:
    if isinstance(exc, ValidationError):
        return f"ValidationError: {validation_reason(exc, shown=3)}"
    return " ".join(f"{type(exc).__name__}: {exc}".split())


def unloadable_why(path: Path, found: Found, *, staged: bytes | None) -> str | None:
    """Names where and why, never the refused value: a survivor's may be a key."""
    try:
        load(path, found, staged)
    except (ValidationError, *LOAD_ERRORS) as exc:
        return _why(exc)
    return None


def _kept_rows(kind: Kind, lines: Iterable[str]) -> tuple[list[str], Counter[str]]:
    """Each line *kind*'s reader takes, and each it refuses counted by why."""
    shape = kind.shape
    assert isinstance(shape, TypeAdapter | Parsed), f"{kind.name} drops no rows: it parses none"
    kept: list[str] = []
    dropped: Counter[str] = Counter()
    for line in lines:
        try:
            if line.strip():
                _check(shape, kind, line.encode("utf-8"))
        except (ValidationError, *LOAD_ERRORS) as exc:
            dropped[_why(exc)] += 1
        else:
            kept.append(line)
    return kept, dropped


def unloadable_rows(path: Path, found: Found) -> Counter[str]:
    """A `Kind.drops_rows` file's rows its reader refuses, by why: what `drop_unloadable_rows` drops."""
    return _kept_rows(found.kind, read_lines(path))[1]


def drop_unloadable_rows(path: Path, kind: Kind) -> Counter[str]:
    """Asked again at the act, under the file's write lock, carrying what an append landed since."""

    def keep(lines: list[str]) -> tuple[list[str] | None, Counter[str]]:
        kept, dropped = _kept_rows(kind, lines)
        return (kept if dropped else None), dropped

    return rewrite_lines(path, keep)


def _schema(shape: Shape) -> object:
    if isinstance(shape, TypeAdapter):
        return shape.json_schema()
    if isinstance(shape, Opaque):
        return None
    if isinstance(model := shape.model, KindTable):
        return model.schemas()
    return TypeAdapter(model).json_schema()


def row_schema(kind: Kind) -> dict[str, Any]:
    return {"fate": kind.fate.value, "patterns": list(kind.patterns), "shape": _schema(kind.shape)}


def pinned_schemas() -> dict[str, Any]:
    """The shapes a release must keep loading, or rewrite on every box first."""
    return {
        kind.name: row_schema(kind) for kind in KINDS if kind.fate in (Fate.SURVIVOR, Fate.CACHE)
    }
