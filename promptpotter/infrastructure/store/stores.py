from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from promptpotter.config import paths
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.config.settings import settings
from promptpotter.domain.cycle_paths import (
    CycleHop,
    CyclePath,
    WorkspaceDir,
    validate_path_component,
)
from promptpotter.infrastructure.llm.reuse_cache import LLMReuseCache
from promptpotter.infrastructure.store.account import Account, open_account
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.command_log import CommandLog
from promptpotter.infrastructure.store.draft_store import DraftStore
from promptpotter.infrastructure.store.io import WORKSPACE_STATE_DIR, refuse_off_workspace, stamp_of
from promptpotter.infrastructure.store.layout import (
    ArchiveHome,
    archive_home,
    campaign_root_dir_for,
    campaigns_root_dir_for,
    drafts_root_dir_for,
    inner_sandbox_dir,
    tenant_workspace,
)
from promptpotter.infrastructure.store.measurement_archive import MeasurementArchive
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.ruler_store import RulerStore
from promptpotter.infrastructure.store.tenant_dataset_store import TenantDatasetStore
from promptpotter.infrastructure.store.user_store import UserStore
from promptpotter.infrastructure.store.wallet_store import (
    ChargeBook,
    GrantStore,
    TenantApiKeyStore,
)
from promptpotter.shared.errors import BadRequestError, NotFoundError
from promptpotter.shared.identity import IdentityContext, TenantId, default_identity


@dataclass(frozen=True)
class Stores:
    base_dir: WorkspaceDir
    account: Account
    # The home this store was built at; ``projects_root`` is its own, or a sandbox's under it.
    root: Root
    projects_root: Path
    install_datasets_root: Path
    # Resolved after the install, never listed; ``None`` where this deployment holds none.
    research_datasets_root: Path | None
    identity: IdentityContext
    archive_home: ArchiveHome
    tenant_datasets: TenantDatasetStore
    ruler: RulerStore
    campaigns: CampaignStore
    drafts: DraftStore
    archive: MeasurementArchive
    optimizer_reuse: LLMReuseCache
    judge_reuse: LLMReuseCache
    users: UserStore
    grant: GrantStore
    api_keys: TenantApiKeyStore
    charges: ChargeBook
    # The account's, shared by every sandbox under it: what was asked, of every subject.
    commands: CommandLog

    @property
    def shared_root(self) -> Path:
        return self.root.projects_root

    @property
    def tenant_id(self) -> TenantId:
        return self.identity.tenant_id

    @property
    def account_dir(self) -> WorkspaceDir:
        """The account's own tree, a sandbox's owner's: its ruler, datasets, charges and filings."""
        return tenant_workspace(self.shared_root, self.tenant_id)

    @property
    def account_state_dir(self) -> Path:
        return self.account_dir / WORKSPACE_STATE_DIR

    @property
    def account_drafts_dir(self) -> Path:
        return drafts_root_dir_for(self.account_dir)

    @property
    def holds_account(self) -> bool:
        """Whether this store holds its account, never only the one campaign it reaches."""
        return self.account.reaches is None

    def stamps(self, campaign_ids: Iterable[str] | None = None) -> tuple[object, ...]:
        """What this store's writers stamped: its campaigns and ledgers (*campaign_ids*' alone where
        named), and the account's ruler, datasets and charges and the archive home it reads
        (`io.py::stamp`); never a walk. A store reaching one campaign stamps it and the archive
        home alone."""
        if (reaches := self.account.reaches) is not None and not self.account.inside:
            campaign_ids = (reaches,)
        campaigns = (
            [campaigns_root_dir_for(self.base_dir)]
            if campaign_ids is None
            else [campaign_root_dir_for(self.base_dir, c) for c in sorted(set(campaign_ids))]
        )
        own = (self.base_dir, self.account_dir) if self.holds_account else ()
        roots = dict.fromkeys((*campaigns, *own, self.archive_home.root))
        return tuple(stamp_of(root) for root in roots)

    @property
    def block_packs(self) -> PackShelf:
        """A shelf per read, parsed once: a write landing after it never meets a stale parse.
        Rooted at the account beside the caches: a sandbox isolates campaign STATE, and a block
        pack an L4 cell reads is not state."""
        return PackShelf(
            install=self.root.block_packs,
            account=tenant_workspace(self.shared_root, self.tenant_id) / paths.BLOCK_PACKS_DIR,
        )

    @property
    def jobs_dir(self) -> Path:
        return self.root.jobs_dir


def build_stores(
    identity: IdentityContext,
    *,
    root: Root,
    projects_root: Path | None = None,
    install_datasets_root: Path | None = None,
    research_datasets_root: Path | None | Literal["checkout"] = "checkout",
    inside: CyclePath = (),
    reaches: str | None = None,
) -> Stores:
    """At *root*'s projects, or a sandbox's *projects_root* under it; a workspace io places no
    write in is refused (`io.py::refuse_off_workspace`). A fresh build asks the checkout's research
    root (``checkout``); a carried one, ``None`` too, is kept."""
    projects_root = root.projects_root if projects_root is None else projects_root
    refuse_off_workspace(tenant_dir := tenant_workspace(projects_root, identity.tenant_id))
    shared = root.projects_root
    home = archive_home(identity, settings.SHARED_ARCHIVE, shared_root=shared)
    owner_dir = tenant_workspace(shared, identity.tenant_id)
    commands = CommandLog(owner_dir, root.jobs_dir)
    # The account's, never a sandbox's: an L4 inner run spends from the wallet of its owner.
    charges = ChargeBook(owner_dir)
    return Stores(
        base_dir=tenant_dir,
        account=open_account(identity, root, inside, reaches),
        root=root,
        projects_root=projects_root,
        install_datasets_root=install_datasets_root or paths.install_datasets_root(),
        research_datasets_root=(
            paths.research_datasets_root()
            if research_datasets_root == "checkout"
            else research_datasets_root
        ),
        identity=identity,
        archive_home=home,
        # Rooted at the account beside the caches: a sandbox isolates campaign STATE, and a
        # dataset or the ruler an L4 cell reads is not state.
        tenant_datasets=TenantDatasetStore(owner_dir),
        ruler=RulerStore(owner_dir),
        campaigns=CampaignStore(tenant_dir, root.jobs_dir, commands, charges, inside, reaches),
        drafts=DraftStore(tenant_dir),
        archive=MeasurementArchive.at(home.root),
        optimizer_reuse=LLMReuseCache(home.root, paths.OPTIMIZER_REUSE_DIR),
        judge_reuse=LLMReuseCache(home.root, paths.JUDGE_REUSE_DIR),
        users=UserStore(tenant_dir),
        grant=GrantStore(owner_dir),
        api_keys=TenantApiKeyStore(owner_dir),
        charges=charges,
        commands=commands,
    )


def tenant_stores(projects_root: Path, workspace: WorkspaceDir) -> Stores:
    """A tenant dir's Stores, as the CLI's `--tenant` builds them: no `user.json` asked."""
    return build_stores(default_identity(tenant_id=workspace.name), root=Root(projects_root.parent))


def sandbox_store(stores: Stores, outer: CycleHop) -> Stores:
    """THE build of *outer*'s L4 sandbox under *stores*: anchored on ``shared_root``, invariant
    across depth. Only campaign STATE is sandboxed; the caches stay on the real tenant tree."""
    return build_stores(
        stores.identity,
        root=stores.root,
        projects_root=inner_sandbox_dir(stores.shared_root, str(stores.tenant_id), outer),
        install_datasets_root=stores.install_datasets_root,
        research_datasets_root=stores.research_datasets_root,
        inside=(*stores.campaigns.inside, outer),
        reaches=stores.account.reaches,
    )


def inner_sandbox_store(stores: Stores, outer: CycleHop) -> Stores | None:
    """A reader's: the key is flat, so the outer hop must be a cycle of *stores*, else a chain
    splices in any sandbox; ``None`` where none was written."""
    if not stores.campaigns.cycle_dir(outer).is_dir():
        return None
    sandbox_root = inner_sandbox_dir(stores.shared_root, str(stores.tenant_id), outer)
    if not (sandbox_root / stores.tenant_id).is_dir():
        return None
    return sandbox_store(stores, outer)


def descend_store(stores: Stores, hops: CyclePath) -> Stores:
    cur = stores
    for hop in hops:
        try:
            validate_path_component(hop.campaign_id)
            validate_path_component(hop.cycle_id)
        except ValueError as exc:
            raise BadRequestError(str(exc)) from exc
        nxt = inner_sandbox_store(cur, hop)
        if nxt is None:
            raise NotFoundError(f"No inner sandbox for cycle '{hop.cycle_id}'")
        cur = nxt
    return cur


def resolve_cycle_path(stores: Stores, path: CyclePath) -> tuple[Stores, CycleHop]:
    if not path:
        raise BadRequestError("empty cycle path")
    leaf = path[-1]
    try:
        validate_path_component(leaf.campaign_id)
        validate_path_component(leaf.cycle_id)
    except ValueError as exc:
        raise BadRequestError(str(exc)) from exc
    return descend_store(stores, path[:-1]), leaf
