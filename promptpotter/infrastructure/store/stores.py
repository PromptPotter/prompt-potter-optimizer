from dataclasses import dataclass
from pathlib import Path

from promptpotter.config import paths
from promptpotter.domain.change import Who
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, WorkspaceDir, validate_path_component
from promptpotter.domain.opt_search_point import Author
from promptpotter.infrastructure.identity.user_store import Account, UserStore
from promptpotter.infrastructure.llm.reuse_cache import LLMReuseCache
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.command_log import CommandLog
from promptpotter.infrastructure.store.draft_store import DraftStore
from promptpotter.infrastructure.store.io import refuse_off_workspace
from promptpotter.infrastructure.store.measurement_archive import MeasurementArchive
from promptpotter.infrastructure.store.root import DatasetRoots, Root, inner_tree_dir, tenant_workspace
from promptpotter.infrastructure.store.ruler_store import RulerStore
from promptpotter.infrastructure.store.tenant_dataset_store import TenantDatasetStore
from promptpotter.infrastructure.store.wallet_store import ChargeBook, GrantStore, TenantApiKeyStore
from promptpotter.shared.errors import BadRequestError, NotFoundError
from promptpotter.shared.identity import IdentityContext, Principal, acting_principal


@dataclass(frozen=True)
class Stores(Account):
    # Of the home's projects, or of an inner tree's under it (``projects_root``).
    base_dir: WorkspaceDir
    projects_root: Path
    tenant_datasets: TenantDatasetStore
    ruler: RulerStore
    campaigns: CampaignStore
    drafts: DraftStore
    archive: MeasurementArchive
    optimizer_reuse: LLMReuseCache
    evaluator_reuse: LLMReuseCache
    grant: GrantStore
    api_keys: TenantApiKeyStore
    charges: ChargeBook
    # The account's, shared by every inner tree under it: what was asked, of every subject.
    commands: CommandLog

    @property
    def shared_root(self) -> Path:
        return self.root.projects_root

    @property
    def dataset_roots(self) -> DatasetRoots:
        own = self.tenant_datasets.committed_datasets_root()
        return DatasetRoots(own, self.root.install_datasets_root, self.root.research_datasets_root)

    @property
    def jobs_dir(self) -> Path:
        return self.root.jobs_dir


def build_stores(
    identity: IdentityContext,
    *,
    root: Root,
    projects_root: Path | None = None,
    inside: CyclePath = (),
    reaches: str | None = None,
) -> Stores:
    """At *root*'s projects, or an inner tree's *projects_root* under it; a workspace io places no
    write in is refused (`io.py::refuse_off_workspace`)."""
    projects_root = root.projects_root if projects_root is None else projects_root
    refuse_off_workspace(tenant_dir := tenant_workspace(projects_root, identity.tenant_id))
    owner_dir = tenant_workspace(root.projects_root, identity.tenant_id)
    commands = CommandLog(owner_dir, root.jobs_dir)
    # The account's, never an inner tree's: an L4 inner run spends from the wallet of its owner.
    charges = ChargeBook(owner_dir)
    archive = MeasurementArchive(owner_dir)
    return Stores(
        identity=identity,
        root=root,
        account_dir=owner_dir,
        users=UserStore(owner_dir),
        base_dir=tenant_dir,
        projects_root=projects_root,
        # Rooted at the account beside the caches: an inner tree isolates campaign STATE, and a
        # dataset or the ruler an L4 cell reads is not state.
        tenant_datasets=TenantDatasetStore(owner_dir),
        ruler=RulerStore(owner_dir),
        campaigns=CampaignStore(tenant_dir, root.jobs_dir, commands, charges, inside, reaches, identity.host),
        # An inner run writes no draft: they are the account's.
        drafts=DraftStore(owner_dir),
        archive=archive,
        optimizer_reuse=LLMReuseCache(owner_dir, paths.OPTIMIZER_REUSE_DIR, archive.claims()),
        evaluator_reuse=LLMReuseCache(owner_dir, paths.EVALUATOR_REUSE_DIR, archive.claims()),
        grant=GrantStore(owner_dir),
        api_keys=TenantApiKeyStore(owner_dir),
        charges=charges,
        commands=commands,
    )


def pressed(stores: Stores, press: str | None, *, named: bool = True) -> tuple[Principal | None, str | None]:
    """Who filed the command *press* and by which door. A name stays inside the account: a file handed out asks for
    none, and an exhibit's reader is told none."""
    filed = None if press is None else stores.commands.book().filing(press)
    if filed is None:
        return None, None
    return filed.issued_by if named and stores.campaigns.reaches is None else None, f"through {filed.through}"


def press_words(stores: Stores, *, named: bool = True) -> Who:
    """`pressed` as a changed line says it to the reader of *stores*, "you" to the account that pressed alone."""
    reader = acting_principal(stores.identity).id

    def said(by: Author) -> str:
        who, through = pressed(stores, by.name, named=named)
        name = "a person" if who is None else "you" if who.id == reader else who.display
        if by.label is not None:
            # A file's name may be a person's own words: it stays inside the account too.
            through = f"handed in as {'a file' if who is None else by.label}"
        return name if through is None else f"{name}, {through}"

    return said


def _checked(hop: CycleHop) -> CycleHop:
    try:
        validate_path_component(hop.campaign_id)
        validate_path_component(hop.cycle_id)
    except ValueError as exc:
        raise BadRequestError(str(exc)) from exc
    return hop


def inner_tree(stores: Stores, hops: CyclePath) -> Stores:
    """THE walk from an owner down *hops* to the inner tree the last one owns (`root.py::inner_tree_dir`, named by
    its owner's path), each hop a cycle of the tree above it, so no address reaches a tree its account does not
    hold (a follower's reaches one campaign). A `Stores`, since every reader
    reads the tree through the bag. Built whether or not a run wrote it: an unwritten tree reads empty. Only
    campaign STATE moves; the caches, drafts and users stay on the account's tree."""
    for hop in hops:
        if not stores.campaigns.cycle_dir(_checked(hop)).is_dir():
            raise NotFoundError(f"No cycle '{hop.cycle_id}' of campaign '{hop.campaign_id}' holds an inner tree")
        stores = build_stores(
            stores.identity,
            root=stores.root,
            projects_root=inner_tree_dir(stores.shared_root, (*stores.campaigns.inside, hop)),
            inside=(*stores.campaigns.inside, hop),
            reaches=stores.campaigns.reaches,
        )
    return stores


def resolve_cycle_path(stores: Stores, path: CyclePath) -> tuple[Stores, CycleHop]:
    if not path:
        raise BadRequestError("empty cycle path")
    leaf = _checked(path[-1])
    return inner_tree(stores, path[:-1]), leaf
