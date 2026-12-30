from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path, PurePath
from typing import NamedTuple

from promptpotter.config import paths
from promptpotter.domain.cycle_paths import (
    HOP_SEP,
    ID_COMPONENT_RE,
    INNER_TREES_DIR,
    PROJECTS_DIR,
    CycleHop,
    CyclePath,
    WorkspaceDir,
    validate_path_component,
)
from promptpotter.infrastructure.store import io


class DatasetRoots(NamedTuple):
    """Each dataset tier's directory, in reading order (`dataset_access.py::resolve_dataset`)."""

    own: Path
    install: Path
    research: Path | None


@dataclass(frozen=True)
class Root:
    """The home an install lives in, in its long form, the paths derived from it, and the install's dataset
    tiers: read from the environment once, at a process door (`from_env`), and handed down.
    ``research_datasets_root`` is ``None`` where this deployment holds none."""

    home: Path
    install_datasets_root: Path
    research_datasets_root: Path | None

    def __post_init__(self) -> None:
        # Opened in this process, so a write under it is placed in it (`io.py::open_home`).
        io.open_home(self.home)

    @classmethod
    def from_env(cls) -> Root:
        return cls(paths.home_from_env(), paths.install_datasets_root(), paths.research_datasets_root())

    @property
    def projects_root(self) -> Path:
        return self.home / PROJECTS_DIR

    @property
    def jobs_dir(self) -> Path:
        return self.home / paths.JOBS_DIR

    def shadow(self, relative: Path, shipped: Path) -> Path:
        """The install's own copy of a shipped FILE, where its operator edits it, else the shipped
        one; never its directory: the generated schema registry beside a manifest is ours."""
        override = self.home / relative
        return override if override.is_file() else shipped


def tenant_workspace(projects_root: Path, tenant_id: str) -> WorkspaceDir:
    return WorkspaceDir(projects_root / validate_path_component(tenant_id))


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
