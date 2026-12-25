"""Every byte lands in exactly one leaf; a cross-cutting subset is a note, never a summed figure."""

import functools
import json
from pathlib import Path
from typing import Any

from pydantic import Field

from promptpotter.config.paths import SHARED_CACHE_DIRS
from promptpotter.domain.campaign import LifecycleStatus
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.data_root import campaign_row
from promptpotter.infrastructure.store.file_kinds import LEAF_INFO, Leaf
from promptpotter.infrastructure.store.io import CAMPAIGNS_DIR, checkpoints_of, iter_files, read_json_tolerant
from promptpotter.infrastructure.store.layout import ArchiveHomeOwner, inner_parts, inner_trees
from promptpotter.infrastructure.store.stores import Stores

_SAMPLE_ROWS = list[dict[str, Any]]

# Read off the round file's own model, so a row field declared there is counted here.
_CONNECTOR_ROUND_KEYS = tuple(
    name for name, field in Round.model_fields.items() if field.annotation in (_SAMPLE_ROWS, dict[str, _SAMPLE_ROWS])
)


def _leaf_of(path: Path, campaign_dir: Path) -> Leaf:
    """A file no campaign row names is unclassified."""
    row = campaign_row(path.relative_to(campaign_dir))
    return Leaf.UNCLASSIFIED if row is None else row.leaf


@functools.lru_cache(maxsize=2048)
def _connector_bytes_of(_path: str, _mtime_ns: int, _size: int) -> int:
    """Keyed on ``(path, mtime, size)`` so a rewritten round is re-read, never served stale."""
    doc = read_json_tolerant(Path(_path))
    if not isinstance(doc, dict):
        return 0
    return sum(len(json.dumps(doc[k])) for k in _CONNECTOR_ROUND_KEYS if k in doc)


class LeafShare(StrictModel):
    """One leaf's bytes in a campaign tree."""

    leaf: Leaf
    bytes: int


class LeafBytes(StrictModel):
    """One campaign tree on disk, every byte in exactly one leaf; `file_kinds.py::LEAF_INFO` words them."""

    total: int = Field(description="The campaign dir and its part of each inner tree it owns: the sum of `leaves`.")
    loop: int = Field(description="What the loop wrote: the leaves `LEAF_INFO` marks `loop`.")
    leaves: list[LeafShare] = Field(description="Every leaf once, in `Leaf` order, an empty one at 0.")


def _campaign_split(root: Path, parts: list[Path]) -> LeafBytes:
    """A campaign dir and its part of each inner tree it owns, leaf by leaf: a file of an inner campaign by that
    campaign's rows, a part's other file (its `.workspace/`) unclassified."""
    acc = dict.fromkeys(Leaf, 0)
    # Walked per read, uncached: a directory's mtime stands still while a file below it grows.
    for base in (root, *parts) if root.is_dir() else parts:
        for path, st in iter_files(base):
            rel = path.relative_to(base).parts
            if base == root or (len(rel) > 2 and rel[0] == CAMPAIGNS_DIR):
                leaf = _leaf_of(path, root if base == root else base / CAMPAIGNS_DIR / rel[1])
            else:
                leaf = Leaf.UNCLASSIFIED
            if leaf is Leaf.STATE:
                conn = min(_connector_bytes_of(str(path), st.st_mtime_ns, st.st_size), st.st_size)
                acc[Leaf.CONNECTOR] += conn
                acc[Leaf.STATE] += st.st_size - conn
            else:
                acc[leaf] += st.st_size
    return LeafBytes(
        total=sum(acc.values()),
        loop=sum(n for leaf, n in acc.items() if LEAF_INFO[leaf].loop),
        leaves=[LeafShare(leaf=leaf, bytes=acc[leaf]) for leaf in Leaf],
    )


def _dir_size(root: Path, *, skip: frozenset[str] = frozenset()) -> int:
    return sum(st.st_size for _, st in iter_files(root, skip=skip))


def _owned_parts(stores: Stores) -> dict[str, list[Path]]:
    """The account's part of each inner tree, by the ROOT campaign of its owner path: what that campaign's delete
    frees (`campaign_store.py::CampaignStore.delete_campaign`)."""
    by_root: dict[str, list[Path]] = {}
    for part, owner in inner_parts(stores.shared_root, stores.base_dir.name):
        by_root.setdefault(owner[0].campaign_id, []).append(part)
    return by_root


def campaign_storage(stores: Stores, campaign_id: str) -> LeafBytes:
    """Raises ``NotFoundError`` on a campaign the caller does not own, as on a missing one."""
    stores.campaigns.kept_campaign(campaign_id)
    return _campaign_split(stores.campaigns.campaign_root_dir(campaign_id), _owned_parts(stores).get(campaign_id, []))


class WorkspaceStorageEntry(StrictModel):
    campaign_id: str
    dataset_name: str
    lifecycle_status: LifecycleStatus
    on_disk: LeafBytes


class UnownedInnerTree(StrictModel):
    """An inner tree whose name spells no owner path (`layout.py::inner_tree_owner`): kept, and no account's."""

    key: str = Field(description="The inner tree's directory name")
    bytes: int


class WorkspaceStorageResponse(StrictModel):
    total_bytes: int = Field(
        description="What this account holds on disk — campaigns (each with the inner trees it owns) + saved working "
        "copies + other, + the archive home when the account owns it"
    )
    archive_home_id: str = Field(
        description="The archive home this account files into and replays from: its own tenant "
        "id, or the install's shared archive"
    )
    archive_home_owner: ArchiveHomeOwner = Field(
        description="`tenant`: the account's own home, counted in `total_bytes`; `install`: one "
        "every account on the install shares, counted in no account's total"
    )
    archive_home_bytes: int = Field(
        description="The home's cross-campaign reuse caches ("
        + ", ".join(f"{d}/" for d in SHARED_CACHE_DIRS)
        + ") — survive delete; under an install-owned home, every account's"
    )
    working_copy_bytes: int = Field(
        description="A cache of the account's logs and its inner trees', which can be deleted and is rebuilt from them"
    )
    other_bytes: int = Field(
        description="Everything else under the tenant: sessions, workspace ledger, dataset/backend stores, and its "
        "part of an inner tree whose root campaign it does not list"
    )
    campaigns: list[WorkspaceStorageEntry] = Field(description="Fattest-first per-campaign totals (active + archived)")
    unowned_inner_trees: list[UnownedInnerTree] | None = Field(
        description="Inner trees whose name spells no owner, counted in no account's "
        "total: the host's report lists them; null on any other account's, which cannot see them"
    )


def workspace_storage(stores: Stores) -> WorkspaceStorageResponse:
    by_root = _owned_parts(stores)
    trees = (stores.base_dir, *(part for parts in by_root.values() for part in parts))
    copies = sum(_dir_size(kept) for tree in trees if (kept := checkpoints_of(tree)) is not None)
    entries = [
        WorkspaceStorageEntry(
            campaign_id=campaign.campaign_id,
            dataset_name=campaign.dataset_name,
            lifecycle_status=campaign.lifecycle_status,
            on_disk=_campaign_split(
                stores.campaigns.campaign_root_dir(campaign.campaign_id), by_root.pop(campaign.campaign_id, [])
            ),
        )
        for campaign in stores.campaigns.walk_campaigns(lifecycle="all").readable
    ]
    entries.sort(key=lambda e: e.on_disk.total, reverse=True)
    campaigns_total = sum(e.on_disk.total for e in entries)
    home = stores.archive_home
    home_bytes = sum(_dir_size(home.root / name) for name in SHARED_CACHE_DIRS)
    # Both halves read the ONE declaration: a tenant's own home is its workspace, so a cache in the
    # sum but not the skip set counts twice.
    other = _dir_size(stores.base_dir, skip=frozenset({CAMPAIGNS_DIR, *SHARED_CACHE_DIRS}))
    # An orphan part (its root campaign unlisted, the sweep not yet past it): `jobs/reaper.py::reclaim_orphan_inner_trees`.
    other += sum(_dir_size(part) for parts in by_root.values() for part in parts)
    owned = home_bytes if home.owner == "tenant" else 0
    return WorkspaceStorageResponse(
        total_bytes=campaigns_total + owned + copies + other,
        archive_home_id=home.id,
        archive_home_owner=home.owner,
        archive_home_bytes=home_bytes,
        working_copy_bytes=copies,
        other_bytes=other,
        campaigns=entries,
        unowned_inner_trees=(
            [
                UnownedInnerTree(key=tree.name, bytes=_dir_size(tree))
                for tree, owner in inner_trees(stores.shared_root)
                if owner is None
            ]
            if stores.identity.host
            else None
        ),
    )
