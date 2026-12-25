"""Every file under the data root, by the one row that names it: what a reset does to it and the shape a landing proves."""

import json
from collections.abc import Iterable
from io import BytesIO
from pathlib import Path, PurePath, PurePosixPath
from typing import Any, NamedTuple

from pydantic import TypeAdapter, ValidationError

from promptpotter.config.paths import (
    ACCOUNTS_LOCK,
    ADMISSION_LOCK,
    BLOCK_PACKS_DIR,
    BOX_LOG_FILE,
    DEPLOY_LOCK,
    EVALUATOR_REUSE_DIR,
    FOLD_CHECKPOINTS_DIR,
    INSTALL_CACHE_DIR,
    JOBS_DIR,
    LANDED_SCHEMA_FILE,
    MACHINE_DIR,
    MEASUREMENTS_DIR,
    OPTIMIZER_REUSE_DIR,
    PRODUCERS_DIR,
    READOUT_POINTER,
)
from promptpotter.config.prompt_blocks import PACK_FILE
from promptpotter.domain.archive_row import FILED_ROW, ArchiveConfig, ArchiveEntry
from promptpotter.domain.bank import Bank
from promptpotter.domain.bulletin import BulletinBoard
from promptpotter.domain.campaign import Group
from promptpotter.domain.checkin_draft import DraftFile
from promptpotter.domain.command_events import COMMAND_LOG_ADAPTER
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.free_tier_file import FREE_TIER_ADAPTER
from promptpotter.domain.pipeline_manifest import AUTHORED_MANIFEST, CHECKIN_MANIFEST
from promptpotter.domain.prompt_block import BlockPack
from promptpotter.domain.records.box import BOX_LINE
from promptpotter.domain.records.money import ChargeLine
from promptpotter.domain.ruler import RulerFold
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.identity.grants import Blocklist, GrantsFile, IdentityPaths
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
    DefinitionLayer,
    dataset_framing,
    definition_layer,
    origin_layer,
)
from promptpotter.infrastructure.store.draft_store import DRAFT_FILE
from promptpotter.infrastructure.store.file_kinds import (
    FOR_A_PERSON,
    HELD,
    LEDGER,
    Fate,
    FoldedLines,
    Kind,
    Leaf,
    Opaque,
    Parsed,
    Scope,
    Shape,
    compiled,
    layout_files,
    rows,
)
from promptpotter.infrastructure.store.io import (
    CAMPAIGNS_DIR,
    CYCLES_DIR,
    DRAFTS_DIR,
    STAMP_EPOCH_FILE,
    STAMP_FILE,
    WORKSPACE_STATE_DIR,
    complete_lines,
    iter_files,
    parse_yaml,
    prune_empty_dirs,
    read_bytes_optional,
    read_lines,
    rewrite_lines,
    unlink_robust,
)
from promptpotter.infrastructure.store.layout import (
    GROUPS_DIR,
    CampaignLayout,
    CycleLayout,
    campaign_cycles_dir,
    in_inner_tree,
)
from promptpotter.infrastructure.store.measurement_archive import (
    COLD_ROW,
    ArchiveFile,
    answer_of,
    decode_cold,
    index_row,
)
from promptpotter.infrastructure.store.read_model import charge_book_fold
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
from promptpotter.infrastructure.store.user_store import CONSENT_FILE, USER_FILE, ConsentLine, User
from promptpotter.infrastructure.store.visit_records import VISIT_RECORDS_DIR, VisitRecord, visit_record
from promptpotter.infrastructure.store.wallet_store import (
    API_KEYS_FILE,
    CHARGES_FILE,
    GRANT_FILE,
    CouponGrant,
    SealedKeys,
)
from promptpotter.shared.errors import validation_reason

_AUDIT = Opaque("an audit trail its writer appends and no reader parses")
_TREE = Opaque("a file of a tree another tool owns, read by that tool alone")
_PICKLED = Opaque("folds this process pickled, by their ledger's file_sig and code")

_IDENTITY = IdentityPaths(Path(PROJECTS_DIR))
_BLOCK_PACK = f"{BLOCK_PACKS_DIR}/*/{PACK_FILE}"
_INSTALL, _SURVIVOR, _CACHE, _MACHINE, _RUN = Scope.INSTALL, Fate.SURVIVOR, Fate.CACHE, Fate.MACHINE, Fate.RUN
_LANDED_STAMP = Opaque("the landing's own stamp: one this build cannot read lands the root again")

# An install's shadows of a shipped manifest: their shape here, and their reader's proof in the
# landing (`maintenance/landing.py`), which reads them as the API's boot does.
OPTIMIZER_SHADOW = Kind("optimizer manifest", _INSTALL, "optimizers/*/pipeline.yaml", _SURVIVOR, AUTHORED_MANIFEST)
CHECKIN_SHADOW = Kind("check-in manifest", _INSTALL, "checkin/pipeline.yaml", _SURVIVOR, CHECKIN_MANIFEST)

INSTALL_KINDS: tuple[Kind, ...] = (
    *rows(
        _INSTALL,
        ("sign-in providers", _IDENTITY.provider_config.as_posix(), _SURVIVOR, TypeAdapter(ProviderConfigBundle)),
        ("blocklist", _IDENTITY.blocklist.as_posix(), _SURVIVOR, TypeAdapter(Blocklist)),
        ("blocklist audit", _IDENTITY.blocklist_audit.as_posix(), _SURVIVOR, _AUDIT),
        ("grants", _IDENTITY.grants.as_posix(), _SURVIVOR, TypeAdapter(GrantsFile)),
        ("grants audit", _IDENTITY.grants_audit.as_posix(), _SURVIVOR, _AUDIT),
        # Who an account is: its API tokens survive as its keys do.
        ("api tokens", _IDENTITY.tokens.as_posix(), _SURVIVOR, TypeAdapter(TokensFile)),
        # What the host told every account, and what each dismissed: a wipe it warns of must not take it.
        ("bulletins", _IDENTITY.bulletins.as_posix(), _SURVIVOR, TypeAdapter(BulletinBoard)),
        ("session", (_IDENTITY.sessions_dir / "*.json").as_posix(), _CACHE, TypeAdapter(SessionData)),
        # The app's perimeter log, 90 days deep: no account is in it, so a reset takes it.
        ("app visits", f"{VISIT_RECORDS_DIR}/*.jsonl", _RUN, Parsed(visit_record, VisitRecord)),
        # Every operator notice and its outcome (`outbound.py::notify_operator`): run data, a reset takes it.
        ("operator notices", NOTICES_FILE, _RUN, Parsed(filed_notice, FiledNotice)),
        ("install block pack", _BLOCK_PACK, _SURVIVOR, TypeAdapter(BlockPack)),
        ("environment", ".env", _SURVIVOR, Opaque("dotenv lines the settings read")),
        ("free tier", "free_tier.yaml", _SURVIVOR, FREE_TIER_ADAPTER),
    ),
    OPTIMIZER_SHADOW,
    CHECKIN_SHADOW,
    *rows(
        _INSTALL,
        ("model catalogue", CATALOGUE_FILE, _SURVIVOR, CATALOGUE_SHAPE),
        ("model rates", "rates.json", _CACHE, TypeAdapter(RatesFile)),
        ("model capabilities", caps.CAPABILITIES_CACHE, _CACHE, caps.CACHE_SHAPE),
        ("route ceilings", f"{ROUTE_ANSWERS_DIR}/*.json", _CACHE, ROUTE_ANSWER),
        # `HF_HOME`, set by `deploy-linux/install-service.sh`: the only path its unit may write.
        ("dataset fetch cache", f"{INSTALL_CACHE_DIR}/huggingface/**", _CACHE, _TREE),
        ("fold checkpoint", f"{FOLD_CHECKPOINTS_DIR}/**/*.pickle", _CACHE, _PICKLED),
        # Every launch's history and each step's last pass (`records/box.py`), their shapes the runs' own. No account and
        # no money rests on it (a hold whose job it lacks is released, `holders.py::hold_released`), so a reset takes it,
        # today's launch counts with it.
        ("box log", f"{JOBS_DIR}/{BOX_LOG_FILE}", _RUN, BOX_LINE),
        ("landed schema", f"{JOBS_DIR}/{LANDED_SCHEMA_FILE}", _MACHINE, _LANDED_STAMP),
        ("admission lock", f"{JOBS_DIR}/{ADMISSION_LOCK}", _MACHINE, HELD),
        ("deploy lock", f"{JOBS_DIR}/{DEPLOY_LOCK}", _MACHINE, HELD),
        ("producer lock", f"{JOBS_DIR}/{PRODUCERS_DIR}/*.lock", _MACHINE, HELD),
        ("machine claim", f"{JOBS_DIR}/{PRODUCERS_DIR}/*.machine", _MACHINE, HELD),
        ("machine slot", f"{JOBS_DIR}/{MACHINE_DIR}/*/*.lock", _MACHINE, HELD),
        ("account opening lock", f"{PROJECTS_DIR}/{ACCOUNTS_LOCK}", _MACHINE, HELD),
        ("readout pointer", READOUT_POINTER, _RUN, FOR_A_PERSON),
    ),
)


_DATASETS = "datasets"
# Under an account; what belongs to none stands beside the data root, under its name and this (`landing.py::_aside`).
SET_ASIDE_DIR = ".unnamed"
_WS = Scope.WORKSPACE
# The account's charge book, a survivor (a billed number is never erased unasked), its coupon's fate (a `Granted` line
# is the face `grant.json` keeps): a landing refunds on it what a torn mint it deletes billed (`landing.py::_refunds`).
CHARGES = Kind("charges", Scope.ACCOUNT, CHARGES_FILE, _SURVIVOR, FoldedLines(charge_book_fold, ChargeLine))
_DEFINITION = Parsed(definition_layer, DefinitionLayer | None)
_FRAMING = Parsed(dataset_framing, DatasetFraming)
# An account dataset's starting prompts: their reader's proof in the landing reads them as Start does, beside their
# definition and evaluator (`maintenance/landing.py`).
_ORIGIN = Parsed(origin_layer, dict[str, dict[str, str]] | None)
DATASET_ORIGIN = Kind("dataset origin", Scope.ACCOUNT, f"{_DATASETS}/**/{ORIGIN_FILE}", _SURVIVOR, _ORIGIN)
# An account's own definition, the set one swap lays (`dataset_access.py::_DEFINITION_SET`), under the account
# alone: no inner tree holds one (`stores.py::build_stores`). One that does not load refuses no landing: it is kept as
# it is, and blocks its own dataset alone (`startability.py::dataset_reading`).
DEFINITION_SET = (
    Kind("dataset definition", Scope.ACCOUNT, f"{_DATASETS}/**/{DEFINITION_FILE}", _SURVIVOR, _DEFINITION),
    Kind("dataset framing", Scope.ACCOUNT, f"{_DATASETS}/**/{FRAMING_FILE}", _SURVIVOR, _FRAMING),
    DATASET_ORIGIN,
)
_TASK_CONTEXT = Parsed(read_task_context, TaskDecomposition)

ACCOUNT_KINDS: tuple[Kind, ...] = (
    *rows(
        Scope.ACCOUNT,
        ("user", USER_FILE, _SURVIVOR, TypeAdapter(User)),
        # A terms acceptance is its line alone (`UserStore.accepted_terms`).
        ("consent trail", CONSENT_FILE, _SURVIVOR, TypeAdapter(ConsentLine)),
        ("grant", GRANT_FILE, _SURVIVOR, TypeAdapter(CouponGrant)),
        ("api keys", API_KEYS_FILE, _SURVIVOR, TypeAdapter(SealedKeys)),
        ("set aside", f"{SET_ASIDE_DIR}/**", _SURVIVOR, Opaque("what no row named as a reset landed")),
    ),
    CHARGES,
    *rows(
        Scope.ACCOUNT,
        ("bank", f"{BANKS_DIR}/*.json", Fate.CACHE, Parsed(read_bank, Bank)),
        # An upload definition's `source:` reads it, so it is kept with the definition it feeds.
        ("upload", f"{UPLOADS_DIR}/**", _SURVIVOR, Opaque("an uploaded file's bytes")),
    ),
    *DEFINITION_SET,
    # The rest of that directory, the data its definition reads: the account's alone, and kept with it. A file two rows
    # name takes the first one's shape.
    *rows(
        Scope.ACCOUNT, ("dataset file", f"{_DATASETS}/**", _SURVIVOR, Opaque("a dataset's own file, its connector's"))
    ),
    *rows(
        _WS,
        ("task context", f"{TASK_CONTEXT_DIR}/*.yaml", _RUN, _TASK_CONTEXT),
        ("task context claim", f"{TASK_CONTEXT_DIR}/.*.claim", _RUN, HELD),
        ("bank labels", f"{BANKS_DIR}/{LABELS_FILE}", _RUN, TypeAdapter(BankLabel)),
        ("account block pack", _BLOCK_PACK, _RUN, TypeAdapter(BlockPack)),
    ),
)


class CampaignRow(NamedTuple):
    """A file under a campaign or draft directory, its glob from there."""

    name: str
    glob: str
    leaf: Leaf
    shape: Shape
    # What `delete --keep-results` keeps.
    keepsake: bool = False


_DRAFT_SHAPE: Shape = TypeAdapter(DraftFile)


def _layout_rows(where: str, layout: type, at: str = "") -> tuple[CampaignRow, ...]:
    return tuple(
        CampaignRow(f"{where} {name.replace('_', ' ')}", f"{at}{f.glob}", f.leaf, f.shape, f.keepsake)
        for name, f in layout_files(layout).items()
    )


CAMPAIGN_ROWS = (*_layout_rows("campaign", CampaignLayout), *_layout_rows("cycle", CycleLayout, f"{CYCLES_DIR}/*/"))


def campaign_row(rel: PurePath) -> CampaignRow | None:
    """``rel`` is from a campaign directory."""
    return next((r for r in CAMPAIGN_ROWS if compiled((r.glob,)).match(rel.as_posix())), None)


def strip_to_keepsake(campaign_dir: Path) -> None:
    """A keepsake delete's strip, called by its owner after `CampaignStore.delete_campaign`: each
    cycle file no `CampaignRow.keepsake` row keeps goes."""
    cycles_dir = campaign_cycles_dir(campaign_dir)
    if not cycles_dir.is_dir():
        return
    for cdir in [c for c in cycles_dir.iterdir() if c.is_dir()]:
        rows = [(f, campaign_row(f.relative_to(campaign_dir))) for f, _ in iter_files(cdir)]
        for path in [f for f, row in rows if row is None or not row.keepsake]:
            unlink_robust(path)
        prune_empty_dirs(cdir)


def _run_rows(owner: str, rows: tuple[CampaignRow, ...]) -> tuple[Kind, ...]:
    return tuple(Kind(r.name, Scope.WORKSPACE, f"{owner}/{r.glob}", Fate.RUN, r.shape) for r in rows)


_DRAFT, _STATE, _PANEL = f"{DRAFTS_DIR}/*", WORKSPACE_STATE_DIR, MATERIALIZED_PANEL
_CAMPAIGN_KINDS = _run_rows("campaigns/*", CAMPAIGN_ROWS)
_DRAFT_KINDS = _run_rows(_DRAFT, _layout_rows("draft", CycleLayout))

WORKSPACE_KINDS: tuple[Kind, ...] = (
    *_CAMPAIGN_KINDS,
    *_DRAFT_KINDS,
    *rows(
        _WS,
        ("draft", f"{_DRAFT}/{DRAFT_FILE}", _RUN, _DRAFT_SHAPE),
        # Retired by the hold a reset takes on it, with the draft it claims.
        ("draft claim", f"{DRAFTS_DIR}/.*.claim", _RUN, HELD),
        ("workspace ledger", f"{_STATE}/events.jsonl", _RUN, LEDGER),
        # What was asked, of every subject: a loop's inbox and the trail read it, no survivor fact.
        ("command log", f"{_STATE}/{COMMAND_LOG_FILE}", _RUN, COMMAND_LOG_ADAPTER),
        ("group", f"{GROUPS_DIR}/*.json", _RUN, TypeAdapter(Group)),
        ("ruler", RULER_FILE, _RUN, TypeAdapter(RulerFold)),
        ("materialized panel", f"{MATERIALIZED_DIR}/*/{MATERIALIZED_PANEL_FILE}", _RUN, _PANEL),
        ("materialized dataset", f"{MATERIALIZED_DIR}/**", _RUN, _TREE),
        ("bank cuts", f"{BANKS_DIR}/{CUTS_FILE}", _RUN, TypeAdapter(BankCut)),
    ),
)

# `io.py` names every atomic write's temporary `.<random>.tmp`, beside the file it replaces, and
# holds an OS lock on it until the write lands (Windows: until its close): first in `KINDS`, so a
# crashed write under a survivor's tree is never read as the survivor.
ATOMIC_WRITE = Kind("atomic write", _INSTALL, "**/.*.tmp", Fate.RUN, Opaque("a write a crash cut short"))

# What a wipe guards a file by: a live writer holds an OS lock on it (a write in flight); a run's hold
# is its job's claim (`reset.py::holder_in_reach`), never a file under its cycle.
LIVE_LOCKS = frozenset({ATOMIC_WRITE})

_ARCHIVE_SHAPES: dict[ArchiveFile, Shape] = {
    ArchiveFile.INDEX: Parsed(index_row, tuple[str, ArchiveEntry]),
    ArchiveFile.CONFIG: TypeAdapter(ArchiveConfig),
    # A row a wire record writes is declared by its wire keys, never its dataclass's fields.
    ArchiveFile.CELLS: Parsed(answer_of, FILED_ROW),
    ArchiveFile.COLD: Parsed(decode_cold, list[COLD_ROW]),  # type: ignore[valid-type]
    ArchiveFile.LOCKS: HELD,
    ArchiveFile.SAMPLE_FOLD: TypeAdapter(SampleFoldRow),
}
assert set(_ARCHIVE_SHAPES) == set(ArchiveFile), "an archive file no row names"
_REUSED = TypeAdapter(LLMResponse)


def archive_glob(file: ArchiveFile) -> str:
    name = file.file_name("") if not file.keyed else f"*{file.suffix}"
    return "/".join(part for part in (MEASUREMENTS_DIR, file.folder, name) if part)


ARCHIVE_KINDS: tuple[Kind, ...] = rows(
    Scope.ARCHIVE_HOME,
    *((f"archive {f.name.lower()}", archive_glob(f), Fate.CACHE, shape) for f, shape in _ARCHIVE_SHAPES.items()),
    *((ns, f"{ns}/*.json", Fate.CACHE, _REUSED) for ns in (OPTIMIZER_REUSE_DIR, EVALUATOR_REUSE_DIR)),
)

# The caches a person paid for: an answer, a reply, and the configuration no answer reads without. The rest is derived
# or fetched again, free.
_FREE = {archive_glob(f) for f in (ArchiveFile.INDEX, ArchiveFile.LOCKS, ArchiveFile.SAMPLE_FOLD)}
PAID_CACHES = frozenset(kind for kind in ARCHIVE_KINDS if kind.glob not in _FREE)


KINDS: tuple[Kind, ...] = (
    ATOMIC_WRITE,
    # A subject's version (`io.py::stamp`): its length moves with every write under it.
    *rows(
        _INSTALL,
        ("subject stamp", f"**/{STAMP_FILE}", Fate.MACHINE, Opaque("one byte a write")),
        ("stamp epoch", f"**/{STAMP_EPOCH_FILE}", Fate.MACHINE, Opaque("2 a compaction")),
    ),
    *INSTALL_KINDS,
    *ACCOUNT_KINDS,
    *WORKSPACE_KINDS,
    *ARCHIVE_KINDS,
)


def run_owner(rel: PurePath) -> PurePath | None:
    """The campaign or draft directory a file under a workspace lies in, an inner tree's too."""
    owner = 3 if in_inner_tree(rel) else 2
    if len(rel.parts) <= owner + 2 or rel.parts[owner] not in (CAMPAIGNS_DIR, DRAFTS_DIR):
        return None
    return PurePath(*rel.parts[: owner + 2])


def beside_survivors(rel: PurePath) -> bool:
    """Whether a file no row names lies where a survivor does, at an account's top or in the box's identity directory: it
    may be one under a name an older release gave it, an account's bills among them, so no reset moves it."""
    return rel.parent == PurePath(_IDENTITY.grants.parent) or (len(rel.parts) == 3 and rel.parts[0] == PROJECTS_DIR)


def _named_first(kind: Kind, pattern: str) -> bool:
    rows = [k for k in KINDS if k.matches(_SAMPLE[pattern])]
    wider = (k for k in rows[1:] if k.fate is not kind.fate)
    return rows[0] is kind and all(any(not kind.matches(_SAMPLE[p]) for p in k.patterns) for k in wider)


_SAMPLE = {p: PurePosixPath(p.replace("**", "d/e").replace("*", "x")) for kind in KINDS for p in kind.patterns}


assert all(_named_first(kind, p) for kind in KINDS for p in kind.patterns), (
    "a file two rows name takes the first one's fate: a later row of another fate is the wider pattern, else never read"
)


class Found(NamedTuple):
    kind: Kind
    # The row's write lock: its fate, and never parsed.
    lock: bool


def classify(rel: PurePath) -> Found | None:
    """``rel`` is from the data root; ``None`` is a file no row names."""
    if named := next((k for k in KINDS if k.matches(rel)), None):
        return Found(named, lock=False)
    if locked := next((k for k in KINDS if k.locks(rel)), None):
        return Found(locked, lock=True)
    return None


def _check(shape: TypeAdapter[Any] | Parsed, kind: Kind, raw: bytes) -> None:
    if isinstance(shape, Parsed):
        shape.read(raw)
    elif kind.authored:
        shape.validate_python(parse_yaml(raw))
    else:
        shape.validate_json(raw)


def load(path: Path, found: Found) -> None:
    """Raises what the file's own reader would."""
    kind, shape = found.kind, found.kind.shape
    if found.lock or isinstance(shape, Opaque):
        return
    raw = read_bytes_optional(path)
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


def unloadable_why(path: Path, found: Found) -> str | None:
    """Names where and why, never the refused value: a survivor's may be a key."""
    try:
        load(path, found)
    except (ValidationError, *LOAD_ERRORS) as exc:
        return _why(exc)
    return None


def _bills(value: object) -> list[float]:
    """Each cost *value* states, at whatever depth its shape filed it: a step's or a reply's `cost_usd`, or the `usd` of
    a reply's every send."""
    if isinstance(value, dict):
        if isinstance(stated := value.get("cost_usd"), int | float):
            return [stated]
        if isinstance(sends := value.get("sends"), list):
            return [usd for one in sends if isinstance(one, dict) and isinstance(usd := one.get("usd"), int | float)]
        return [usd for one in value.values() for usd in _bills(one)]
    return [usd for one in value for usd in _bills(one)] if isinstance(value, list) else []


def stated_bills(raw: str) -> list[float]:
    """The costs a dropped cache row states, read as bare JSON since no model of this build takes it; none where it says
    nothing."""
    try:
        return _bills(json.loads(raw))
    except ValueError:
        return []


class DroppedRow(NamedTuple):
    why: str
    line: str


def _kept_rows(kind: Kind, lines: Iterable[str]) -> tuple[list[str], list[DroppedRow]]:
    shape = kind.shape
    assert isinstance(shape, TypeAdapter | Parsed), f"{kind.name} drops no rows: it parses none"
    kept: list[str] = []
    dropped: list[DroppedRow] = []
    for line in lines:
        try:
            if line.strip():
                _check(shape, kind, line.encode("utf-8"))
        except (ValidationError, *LOAD_ERRORS) as exc:
            dropped.append(DroppedRow(_why(exc), line))
        else:
            kept.append(line)
    return kept, dropped


def unloadable_rows(path: Path, found: Found) -> list[DroppedRow]:
    """A `Kind.drops_rows` file's rows its reader refuses: what `drop_unloadable_rows` drops."""
    return _kept_rows(found.kind, read_lines(path))[1]


def drop_unloadable_rows(path: Path, kind: Kind) -> list[DroppedRow]:
    """Asked again at the act, under the file's write lock, carrying what an append landed since."""

    def keep(lines: list[str]) -> tuple[list[str] | None, list[DroppedRow]]:
        kept, dropped = _kept_rows(kind, lines)
        return (kept if dropped else None), dropped

    return rewrite_lines(path, keep)
