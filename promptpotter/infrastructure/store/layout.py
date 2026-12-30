from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path, PurePath
from typing import Literal

from pydantic import TypeAdapter

from promptpotter.domain.campaign import Campaign
from promptpotter.domain.cycle_paths import (
    HOP_SEP,
    ID_COMPONENT_RE,
    INNER_TREES_DIR,
    CycleHop,
    CyclePath,
    WorkspaceDir,
    validate_path_component,
)
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.export import PromptExport, parse_prompt_export
from promptpotter.infrastructure.store.file_kinds import LEDGER, LayoutFile, Leaf, Opaque, Parsed, layout_files
from promptpotter.infrastructure.store.io import (
    ARCHIVE_HOMES_DIR,
    CAMPAIGNS_DIR,
    CYCLES_DIR,
    DRAFTS_DIR,
    LEDGER_FILE,
    READOUT_FILE,
)
from promptpotter.shared.identity import IdentityContext


def dataset_id_prefix(name: str) -> str:
    """The name wherever ONE path segment holds it — a campaign id, a tenant file or folder named for a
    dataset. Joined on ``.``, which no name may hold, so two names never share a prefix."""
    return validate_dataset_name(name).replace("/", ".")


def dataset_of_campaign_id(campaign_id: str) -> str:
    """The dataset a campaign id names: its `dataset_id_prefix`, then ``__`` and its own suffix."""
    return campaign_id.rpartition("__")[0].replace(".", "/")


def tenant_workspace(projects_root: Path, tenant_id: str) -> WorkspaceDir:
    return WorkspaceDir(projects_root / validate_path_component(tenant_id))


ArchiveHomeOwner = Literal["tenant", "install"]


@dataclass(frozen=True)
class ArchiveHome:
    id: str
    root: Path
    owner: ArchiveHomeOwner


def archive_home(identity: IdentityContext, shared_archive: str, *, shared_root: Path) -> ArchiveHome:
    if not shared_archive:
        tenant = identity.tenant_id
        return ArchiveHome(tenant, tenant_workspace(shared_root, tenant), "tenant")
    named = validate_path_component(shared_archive)
    return ArchiveHome(named, shared_root.parent / ARCHIVE_HOMES_DIR / named, "install")


def campaigns_root_dir_for(tenant_root: WorkspaceDir) -> Path:
    return tenant_root / CAMPAIGNS_DIR


def campaign_root_dir_for(tenant_root: WorkspaceDir, campaign_id: str) -> Path:
    return campaigns_root_dir_for(tenant_root) / validate_path_component(campaign_id)


def drafts_root_dir_for(tenant_root: WorkspaceDir) -> Path:
    return tenant_root / DRAFTS_DIR


def draft_dir_for(tenant_root: WorkspaceDir, draft_id: str) -> Path:
    return drafts_root_dir_for(tenant_root) / validate_path_component(draft_id)


def draft_claim_path(tenant_root: WorkspaceDir, draft_id: str) -> Path:
    """Beside the draft dir, never in it: a discard removes the dir while holding the claim."""
    return drafts_root_dir_for(tenant_root) / f".{validate_path_component(draft_id)}.claim"


def draft_dirs(tenant_root: WorkspaceDir) -> list[Path]:
    """Every ledger billed before a campaign holds it; a claim file beside them is none."""
    root = drafts_root_dir_for(tenant_root)
    return sorted(p for p in root.iterdir() if p.is_dir()) if root.is_dir() else []


def campaign_cycles_dir(campaign_root: Path) -> Path:
    return campaign_root / CYCLES_DIR


def campaign_cycle_dirs(campaign_root: Path) -> list[Path]:
    return sorted(p for p in campaign_cycles_dir(campaign_root).glob("*") if p.is_dir())


def cycle_ledgers(campaign_root: Path) -> list[Path]:
    return [
        ledger
        for cycle_dir in campaign_cycle_dirs(campaign_root)
        if (ledger := CycleLayout(cycle_dir).ledger).is_file()
    ]


def cycle_dir_for(tenant_root: WorkspaceDir, hop: CycleHop) -> Path:
    campaign_root = campaign_root_dir_for(tenant_root, hop.campaign_id)
    return campaign_cycles_dir(campaign_root) / validate_path_component(hop.cycle_id)


def inner_trees_dir(projects_root: Path) -> Path:
    """The flat registry of every inner tree, beside the account trees: takes the HOME's projects root (an inner
    tree's own ``projects_root`` is one of its entries)."""
    return projects_root.parent / INNER_TREES_DIR


def in_inner_tree(path: PurePath) -> bool:
    return INNER_TREES_DIR in path.parts


# An inner tree is named by the path of the cycle that owns it, ids paired on the cycle-path grammar's one
# Windows-legal separator: `.inner/<campaign>~<cycle>[~<campaign>~<cycle>…]/<tenant>/`. One segment, so it is a
# workspace (`io.py::WORKSPACE_SHAPES`); no id holds the separator, so the name reads back as its owner and no file
# names it. The full path, since an inner campaign's ids are content-addressed and repeat under two owners.
def inner_tree_dir(projects_root: Path, owner: CyclePath) -> Path:
    ids = (validate_path_component(i) for hop in owner for i in (hop.campaign_id, hop.cycle_id))
    return inner_trees_dir(projects_root) / HOP_SEP.join(ids)


def inner_tree_owner(tree_dir: Path) -> CyclePath | None:
    """The owner path *tree_dir*'s name spells; ``None`` for a name that spells none, a tree every caller KEEPS."""
    ids = tree_dir.name.split(HOP_SEP)
    if len(ids) % 2 or not all(ID_COMPONENT_RE.fullmatch(i) for i in ids):
        return None
    return tuple(CycleHop(campaign_id=c, cycle_id=y) for c, y in zip(ids[::2], ids[1::2], strict=True))


def inner_trees(projects_root: Path) -> Iterator[tuple[Path, CyclePath | None]]:
    """THE walk of the registry: each inner tree's directory, sorted, and the owner path it names."""
    registry = inner_trees_dir(projects_root)
    for tree in sorted(registry.iterdir()) if registry.is_dir() else ():
        if tree.is_dir():
            yield tree, inner_tree_owner(tree)


def inner_parts(projects_root: Path, tenant_id: str) -> Iterator[tuple[Path, CyclePath]]:
    """The tenant's part of each inner tree (`.inner/<owner>/<tenant>`) and the owner path it names; a tree whose name
    spells no owner is no tenant's."""
    for tree, owner in inner_trees(projects_root):
        if owner is not None and (part := tree / tenant_id).is_dir():
            yield part, owner


def inner_cycle_ledgers(ledger: Path) -> list[Path]:
    """Each ledger of the L4 inner cycles the cycle holding *ledger* spawned, read off its inner tree; none for a
    ledger of no campaign cycle, or of one inside an inner tree (L4 is one level deep)."""
    cycle_dir = CycleLayout.of_ledger(ledger).cycle_dir
    parents = cycle_dir.parents
    if len(parents) < 4 or (parents[0].name, parents[2].name) != (CYCLES_DIR, CAMPAIGNS_DIR):
        return []
    workspace = parents[3]
    if in_inner_tree(workspace):
        return []
    hop = CycleHop(campaign_id=parents[1].name, cycle_id=cycle_dir.name)
    inner = WorkspaceDir(inner_tree_dir(workspace.parent, (hop,)) / workspace.name)
    campaigns = campaigns_root_dir_for(inner)
    if not campaigns.is_dir():
        return []
    return [path for root in sorted(campaigns.iterdir()) for path in cycle_ledgers(root)]


# A run or an open check-in a landing did not read whole (`landing.py::plan_landing`): its directory, by its id, with
# its part of each inner tree it spawned inside, so it is one directory to weigh and to delete.
OLDER_RUNS_DIR = "older_runs"


ROUND_GLOB = "round_*.json"


def round_number(path: Path) -> int | None:
    stem = path.stem
    if path.suffix != ".json" or not stem.startswith("round_"):
        return None
    suffix = stem.removeprefix("round_")
    return int(suffix) if suffix.isdigit() else None


@dataclass(frozen=True, slots=True)
class CycleLayout:
    """Every file a cycle directory holds, a campaign's or a check-in draft's."""

    cycle_dir: Path

    manifest = LayoutFile("index.json", Leaf.REPORTS, keepsake=True)
    dashboard = LayoutFile("dashboard.json", Leaf.REPORTS, keepsake=True)
    export = LayoutFile(
        "export.json", Leaf.REPORTS, Parsed(lambda raw: parse_prompt_export(raw.decode()), PromptExport), keepsake=True
    )
    optimized_surface = LayoutFile("optimized.txt", Leaf.REPORTS, keepsake=True)
    readout = LayoutFile(READOUT_FILE, Leaf.REPORTS, keepsake=True)
    rounds = LayoutFile("rounds", Leaf.STATE, under=ROUND_GLOB)
    ledger = LayoutFile(LEDGER_FILE, Leaf.HISTORY, LEDGER)
    # A detached launch's stderr; every launch of the cycle appends to it.
    job_log = LayoutFile(".runtime/job.log", Leaf.TRACE)
    sent_traces = LayoutFile(
        ".runtime/sent-traces", Leaf.TRACE, Opaque("how far a trace viewer holds the ledger"), under="*.json"
    )

    def round_file(self, round_num: int) -> Path:
        return self.rounds / f"round_{round_num:04d}.json"

    @classmethod
    def of_ledger(cls, ledger: Path) -> CycleLayout:
        return cls(ledger.parent.parent)


@dataclass(frozen=True, slots=True)
class CampaignLayout:
    campaign_dir: Path

    manifest = LayoutFile("campaign.json", Leaf.REPORTS, TypeAdapter(Campaign), keepsake=True)

    def files(self) -> list[Path]:
        return [self.campaign_dir / f.rel for f in layout_files(CampaignLayout).values()]
