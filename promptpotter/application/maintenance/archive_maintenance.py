import pathlib
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from functools import partial

from promptpotter.application.jobs.reaper import tenants
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import jobs_dir
from promptpotter.domain.cycle_state import WALKED_ANSWERS
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.archive_queries import CampaignWalks
from promptpotter.infrastructure.store.layout import inner_parts
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import ConflictError, NotFoundError, OperatorInputError
from promptpotter.shared.identity import default_identity


def archive_writers(root: pathlib.Path) -> list[str]:
    """Each job in flight on the machine, which can still append to the shared archive (`holders.py::in_flight`):
    a cycle's hold is its job's claim, so the box log names every writer, each by its kind (`Job.what`)."""
    return [f"{job.what} ({job.job_id})" for job in JobRegistry.attach(jobs_dir(root)).list_holding_spend()]


def _scope(stores: Stores, label: str) -> str:
    digest = stores.tenant_datasets.hash_of(label)
    if digest is None:
        raise NotFoundError(f"no dataset is labelled {label!r}, so it scopes no measurement")
    return digest


def _refuse_unowned_home(stores: Stores) -> None:
    if stores.archive_home.owner == "install" and not stores.identity.host:
        raise OperatorInputError(
            "This archive is the install's, shared by every account: only whoever runs this box "
            "counts it or deletes from it.",
            code="archive_home_owned_by_install",
        )


def _refuse_writers(stores: Stores) -> None:
    if writers := archive_writers(stores.shared_root):
        raise ConflictError(
            f"{len(writers)} cycle(s) can still append to the shared archive ({'; '.join(writers)}), so nothing was "
            "read or written — a rewrite could lose a row one is landing. Pause and try again.",
            code="archive_writers",
        )


_AGE_BANDS: tuple[tuple[str, float], ...] = (("0-7d", 7.0), ("7-30d", 30.0), ("30-90d", 90.0), ("90d+", float("inf")))
_UNDATED_BAND = "undated"


def _age_band(created_at: str, *, now: datetime) -> str:
    try:
        age_days = (now - datetime.fromisoformat(created_at)).total_seconds() / 86400.0
    except TypeError, ValueError:
        return _UNDATED_BAND
    return next(band for band, upper in _AGE_BANDS if age_days < upper)


class InventoryRow(StrictModel):
    """One cut of the archive — a dataset, a pass role, or an age band."""

    key: str
    configurations: int
    answers: int
    bytes: int


@dataclass(slots=True)
class _Tally:
    configurations: set[str] = field(default_factory=set)
    answers: int = 0
    bytes: int = 0

    def add(self, configuration: str, size: int) -> None:
        self.configurations.add(configuration)
        self.answers += 1
        self.bytes += size

    def row(self, key: str) -> InventoryRow:
        return InventoryRow(key=key, configurations=len(self.configurations), answers=self.answers, bytes=self.bytes)


class ArchiveInventory(StrictModel):
    """What the archive HOLDS, cut three ways."""

    by_dataset: list[InventoryRow]
    by_role: list[InventoryRow]
    by_age: list[InventoryRow]
    total: InventoryRow
    orphan_index_rows: int = 0
    """Index rows no answer stands behind.

    Such a row can be neither replayed nor read, so it is a claim rather than a measurement.
    `reindex --apply` is what clears them."""
    archive_writers: int = 0
    """Cycles that can still append. REPORTED, never a refusal: this pass writes nothing, and the
    numbers are wanted most while a campaign is still filling the store."""


class ArchiveDatasets(StrictModel):
    """The labels a deletion may name: each the account's, with an answer in its archive."""

    labels: list[str]


def archive_datasets(stores: Stores) -> ArchiveDatasets:
    held = {entry.dataset_hash for entry in stores.archive.list_all()}
    labels = stores.tenant_datasets.labels().items()
    return ArchiveDatasets(labels=sorted(label for label, digest in labels if digest in held))


def _by_bytes(tallies: Mapping[str, _Tally]) -> list[InventoryRow]:
    rows = [tally.row(key) for key, tally in tallies.items()]
    rows.sort(key=lambda r: r.bytes, reverse=True)
    return rows


def _in_band_order(tallies: Mapping[str, _Tally]) -> list[InventoryRow]:
    order = [band for band, _ in _AGE_BANDS] + [_UNDATED_BAND]
    return [tallies[band].row(band) for band in order if band in tallies]


def _label(named: Mapping[str, list[str]], dataset_hash: str) -> str:
    return " · ".join(named.get(dataset_hash, [dataset_hash]))


def inventory_measurement_archive(stores: Stores, *, dataset: str | None = None) -> ArchiveInventory:
    """Off the cell files: an evidence read hides what lies outside its task's memory fence."""
    _refuse_unowned_home(stores)
    archive = stores.archive
    digest = None if dataset is None else _scope(stores, dataset)
    named: dict[str, list[str]] = {}
    for label, held_hash in sorted(stores.tenant_datasets.labels().items()):
        named.setdefault(held_hash, []).append(label)
    now = datetime.now(UTC)
    by_dataset: dict[str, _Tally] = {}
    by_role: dict[str, _Tally] = {}
    by_age: dict[str, _Tally] = {}
    total = _Tally()
    held: set[tuple[str, str]] = set()

    for file_key in archive.keys(ArchiveFile.CELLS):
        for size, answer in archive.sized(file_key):
            if digest not in (None, answer.dataset_hash):
                continue
            configuration = answer.config_key
            held.add((configuration, answer.dataset_hash))
            for table, key in (
                (by_dataset, _label(named, answer.dataset_hash)),
                (by_role, answer.role.value),
                (by_age, _age_band(answer.created_at, now=now)),
            ):
                table.setdefault(key, _Tally()).add(configuration, size)
            total.add(configuration, size)

    orphans = sum(
        1 for entry in archive.list_all(dataset_hash=digest) if (entry.config_key, entry.dataset_hash) not in held
    )
    return ArchiveInventory(
        by_dataset=_by_bytes(by_dataset),
        by_role=_by_bytes(by_role),
        by_age=_in_band_order(by_age),
        total=total.row(dataset or "all"),
        orphan_index_rows=orphans,
        archive_writers=len(archive_writers(stores.shared_root)),
    )


class AnswersDeletion(StrictModel):
    """What deleting one dataset's answers took, or would take where not ``applied``."""

    files: int
    answers: int
    bytes: int
    applied: bool


def _standing_on(account: Stores, gone: set[str]) -> list[str]:
    """Its campaigns one of whose walks, or of whose inner runs', took an answer of *gone*, a replayed one too, and
    those whose records could not say."""
    campaigns = account.campaigns
    ids = set(campaigns.list_campaign_ids())
    inner = [owner for _, owner in inner_parts(campaigns.workspace.parent, campaigns.workspace.name)]
    held = set[str]()
    for tree in (campaigns, *(campaigns.in_inner_tree(owner) for owner in inner if owner[0].campaign_id in ids)):
        walk = tree.walk_campaigns(lifecycle="all")
        walks = [CampaignWalks(tree, campaign.campaign_id) for campaign in walk.foldable]
        took = {
            one.campaign_id
            for one in walks
            if gone & (walk.read(one.campaign_id, partial(one.read, WALKED_ANSWERS)) or frozenset())
        } | walk.unreadable.keys()
        held |= {tree.inside[0].campaign_id} if took and tree.inside else took
    return sorted(held)


def _refuse_stood_on(stores: Stores, gone: set[str]) -> None:
    """A campaign without the answers it walked can be neither resumed, graded nor exported, so none is left so."""
    accounts = [stores]
    if stores.archive_home.owner == "install":
        accounts = [build_stores(default_identity(home.name), root=stores.root) for home in tenants(stores.root)]
    held = [cid if one is stores else f"{one.tenant_id}/{cid}" for one in accounts for cid in _standing_on(one, gone)]
    if held:
        said = f"{len(held)} campaign(s) stand on these answers or cannot be read. Delete them first: "
        raise ConflictError(f"{said}{', '.join(held)}.", code="answers_stood_on")


def delete_dataset_answers(stores: Stores, *, dataset: str, apply: bool = False) -> AnswersDeletion:
    _refuse_unowned_home(stores)
    _refuse_writers(stores)
    archive, digest = stores.archive, _scope(stores, dataset)
    files = [
        found
        for file_key in archive.keys(ArchiveFile.CELLS)
        if (found := [(size, held.answer) for size, held in archive.sized(file_key) if held.dataset_hash == digest])
    ]
    gone = {answer: size for found in files for size, answer in found}
    if gone:
        _refuse_stood_on(stores, set(gone))
    if apply:
        archive.delete_measured(digest)
    return AnswersDeletion(files=len(files), answers=len(gone), bytes=sum(gone.values()), applied=apply)


def reindex_measurement_archive(stores: Stores, *, apply: bool = False) -> dict[str, int]:
    """Plans unless *apply*; refused, naming them, while a cycle can still append: its row would land in no index."""
    _refuse_writers(stores)
    return stores.archive.reindex(apply=apply)
