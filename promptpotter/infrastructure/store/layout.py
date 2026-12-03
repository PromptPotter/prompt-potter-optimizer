from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from promptpotter.domain.cycle_paths import (
    CycleHop,
    PathComponent,
    WorkspaceDir,
    validate_path_component,
)
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.io import (
    ARCHIVE_HOMES_DIR,
    CAMPAIGNS_DIR,
    CYCLES_DIR,
    DRAFTS_DIR,
    INNER_SANDBOXES_DIR,
    read_bytes_optional,
)
from promptpotter.shared.hashing import stable_hash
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


def archive_home(
    identity: IdentityContext, shared_archive: str, *, shared_root: Path
) -> ArchiveHome:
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


GROUPS_DIR = "groups"


def group_path(tenant_root: WorkspaceDir, group_id: str) -> Path:
    return tenant_root / GROUPS_DIR / f"{validate_path_component(group_id)}.json"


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


def inner_sandboxes_dir(workspace_projects_root: Path) -> Path:
    """Takes the REAL workspace root: a sandboxed store's own ``projects_root`` IS ``.inner/<key>``."""
    return workspace_projects_root.parent / INNER_SANDBOXES_DIR


def in_inner_sandbox(path: Path) -> bool:
    return INNER_SANDBOXES_DIR in path.parts


def inner_sandbox_key(tenant_id: str, hop: CycleHop) -> str:
    """The FULL owner triple: ``cycle_id`` is content-addressed on the origin, so campaigns share it."""
    for part in (tenant_id, hop.campaign_id, hop.cycle_id):
        validate_path_component(part)
    # This hash IS the directory name: any change to the blob orphans every sandbox on disk.
    return "inner_" + stable_hash([tenant_id, hop.campaign_id, hop.cycle_id])


def inner_sandbox_dir(workspace_projects_root: Path, tenant_id: str, hop: CycleHop) -> Path:
    return inner_sandboxes_dir(workspace_projects_root) / inner_sandbox_key(tenant_id, hop)


def inner_cycle_ledgers(ledger: Path) -> list[Path]:
    """Each ledger of the L4 inner cycles the cycle holding *ledger* spawned, read off its sandbox
    (`inner_sandbox_key`); none for a ledger of no campaign cycle, or of one inside a sandbox (L4
    is one level deep)."""
    cycle_dir = CycleLayout.of_ledger(ledger).cycle_dir
    parents = cycle_dir.parents
    if len(parents) < 4 or (parents[0].name, parents[2].name) != (CYCLES_DIR, CAMPAIGNS_DIR):
        return []
    workspace = parents[3]
    if in_inner_sandbox(workspace):
        return []
    hop = CycleHop(campaign_id=parents[1].name, cycle_id=cycle_dir.name)
    inner = WorkspaceDir(inner_sandbox_dir(workspace.parent, workspace.name, hop) / workspace.name)
    campaigns = campaigns_root_dir_for(inner)
    if not campaigns.is_dir():
        return []
    return [path for root in sorted(campaigns.iterdir()) for path in cycle_ledgers(root)]


def sandbox_owner_path(sandbox_dir: Path) -> Path:
    return sandbox_dir / "owner.json"


class SandboxOwner(FrozenModel):
    tenant_id: PathComponent
    campaign_id: PathComponent
    cycle_id: PathComponent

    @property
    def hop(self) -> CycleHop:
        return CycleHop(campaign_id=self.campaign_id, cycle_id=self.cycle_id)


@dataclass(frozen=True)
class UnreadableSandboxOwner:
    """An owner file that does not parse: it names no account, so every caller KEEPS the sandbox
    and only the host's storage report lists it (`storage_report.py::workspace_storage`)."""

    sandbox: Path
    why: str


# ``None`` = no owner file: nothing names the owner of this hash-named dir, and a caller KEEPS it.
type SandboxOwnerRow = SandboxOwner | UnreadableSandboxOwner | None


def sandbox_owner_row(sandbox_dir: Path) -> SandboxOwnerRow:
    raw = read_bytes_optional(sandbox_owner_path(sandbox_dir))
    if raw is None:
        return None
    try:
        return SandboxOwner.model_validate_json(raw)
    except ValueError as exc:
        return UnreadableSandboxOwner(sandbox_dir, str(exc))


def sandbox_owner_rows(sandboxes_dir: Path) -> Iterator[tuple[Path, SandboxOwnerRow]]:
    """THE walk of the inner sandboxes under *sandboxes_dir*: each directory, sorted, and its row."""
    for sandbox in sorted(sandboxes_dir.iterdir()) if sandboxes_dir.is_dir() else ():
        if sandbox.is_dir():
            yield sandbox, sandbox_owner_row(sandbox)


def read_sandbox_owner(sandbox_dir: Path) -> SandboxOwner | None:
    """The reaper's: ``None`` where no readable owner is named, a sandbox it KEEPS."""
    row = sandbox_owner_row(sandbox_dir)
    return row if isinstance(row, SandboxOwner) else None


def round_basename(round_num: int) -> str:
    return f"round_{round_num:04d}.json"


ROUND_GLOB = "round_*.json"


def round_number(path: Path) -> int | None:
    stem = path.stem
    if path.suffix != ".json" or not stem.startswith("round_"):
        return None
    suffix = stem.removeprefix("round_")
    return int(suffix) if suffix.isdigit() else None


@dataclass(frozen=True, slots=True)
class CycleLayout:
    cycle_dir: Path

    @property
    def manifest(self) -> Path:
        return self.cycle_dir / "index.json"

    @property
    def dashboard(self) -> Path:
        return self.cycle_dir / "dashboard.json"

    @property
    def export(self) -> Path:
        return self.cycle_dir / "export.json"

    @property
    def optimized_surface(self) -> Path:
        return self.cycle_dir / "optimized.txt"

    @property
    def readout(self) -> Path:
        return self.cycle_dir / "readout.log"

    @property
    def rounds(self) -> Path:
        return self.cycle_dir / "rounds"

    def round_file(self, round_num: int) -> Path:
        return self.rounds / round_basename(round_num)

    @property
    def runtime(self) -> Path:
        return self.cycle_dir / ".runtime"

    @property
    def ledger(self) -> Path:
        return self.runtime / "ledger.jsonl"

    @classmethod
    def of_ledger(cls, ledger: Path) -> CycleLayout:
        return cls(ledger.parent.parent)

    @property
    def producer_lock(self) -> Path:
        """Never unlinked: every launch reuses the path."""
        return self.runtime / "producer.lock"

    @property
    def pass_lock(self) -> Path:
        """Held beside the producer lock while a paid pass, not a loop, holds the cycle."""
        return self.runtime / "pass.lock"

    @property
    def job_log(self) -> Path:
        """A detached launch's stderr; every launch of the cycle appends to it."""
        return self.runtime / "job.log"


@dataclass(frozen=True, slots=True)
class CampaignLayout:
    campaign_dir: Path

    @property
    def manifest(self) -> Path:
        return self.campaign_dir / "campaign.json"

    def files(self) -> list[Path]:
        return declared_files(self, self.campaign_dir)


def declared_files(layout: CycleLayout | CampaignLayout, root: Path) -> list[Path]:
    """Derived: a hand-copied list skips the next file declared, and ``delete --keep-results`` deletes it."""
    return [
        p
        for name, attr in vars(type(layout)).items()
        if isinstance(attr, property)
        and isinstance(p := getattr(layout, name), Path)
        and p.parent == root
        and p.suffix
    ]
