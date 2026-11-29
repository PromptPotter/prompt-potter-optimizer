"""Never default the ``WorkspaceDir`` key: an inner cycle would retarget the OPERATOR's pointer."""

from __future__ import annotations

from pathlib import Path

from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir, validate_path_component
from promptpotter.infrastructure.store.io import (
    WORKSPACE_STATE_DIR,
    unlink_robust,
    write_bytes,
    write_lock,
)
from promptpotter.infrastructure.store.read_model import read_file


def active_pointer_path(workspace: WorkspaceDir) -> Path:
    return workspace / WORKSPACE_STATE_DIR / "active_session.json"


def save_active_pointer(workspace: WorkspaceDir, hop: CycleHop) -> None:
    with write_lock(active_pointer_path(workspace)):
        _point(workspace, hop)


def clear_active_pointer(workspace: WorkspaceDir) -> None:
    with write_lock(active_pointer_path(workspace)):
        _point(workspace, None)


def _point(workspace: WorkspaceDir, hop: CycleHop | None) -> None:
    path = active_pointer_path(workspace)
    if hop is None:
        unlink_robust(path)
        return
    validate_path_component(hop.campaign_id)
    validate_path_component(hop.cycle_id)
    write_bytes(path, hop.model_dump_json().encode("utf-8"))


def swap_pointer(workspace: WorkspaceDir, was: CycleHop | None, now: CycleHop | None) -> bool:
    """The pointer moved from *was* to *now* under its write lock, only where it still reads *was*:
    a launch's write since stands."""
    with write_lock(active_pointer_path(workspace)):
        if read_active_pointer(workspace) != was:
            return False
        _point(workspace, now)
    return True


def read_active_pointer(workspace: WorkspaceDir) -> CycleHop | None:
    return read_file(active_pointer_path(workspace), CycleHop.model_validate_json)


def active_pointer_exists(workspace: WorkspaceDir) -> bool:
    return active_pointer_path(workspace).exists()
