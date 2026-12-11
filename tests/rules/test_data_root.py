"""A torn write under an authored tree is run data, never a survivor
(`promptpotter/infrastructure/data_root.py`)."""

from pathlib import Path, PurePosixPath

import pytest
from pydantic import TypeAdapter, ValidationError

from promptpotter.config.paths import MEASUREMENTS_DIR, OPTIMIZER_REUSE_DIR
from promptpotter.domain.cycle_paths import PROJECTS_DIR, WorkspaceDir
from promptpotter.domain.job import HomeWorkspace, under_home
from promptpotter.infrastructure.data_root import classify
from promptpotter.infrastructure.store.file_kinds import Fate
from promptpotter.infrastructure.store.io import ARCHIVE_LOCKS_FILE, WORKSPACE_SHAPES


def test_a_write_a_crash_cut_short_under_an_authored_tree_is_run_data_never_a_survivor() -> None:
    torn = PurePosixPath(PROJECTS_DIR, "u", "datasets", "d", ".x.tmp")
    found_torn = classify(torn)
    assert found_torn is not None and found_torn.kind.fate is Fate.RUN, "a torn write survived"


def test_an_archive_file_admits_no_lock_but_its_archives_keys_lock() -> None:
    # A stray per-file lock under the archive is a file no row names, so a landing refuses it by name.
    archive = PurePosixPath(PROJECTS_DIR, "u", MEASUREMENTS_DIR)
    for rel, admitted in (
        (archive / "cells" / ".a.jsonl.lock", False),
        (archive / ".index.jsonl.lock", False),
        (archive / ARCHIVE_LOCKS_FILE, True),
        (PurePosixPath(PROJECTS_DIR, "u", OPTIMIZER_REUSE_DIR, ".a.json.lock"), True),
    ):
        assert (classify(rel) is not None) is admitted, f"{rel} admitted: {not admitted}"


def test_a_box_lines_workspace_is_each_workspace_shape_the_root_holds_and_no_other() -> None:
    adapter = TypeAdapter(HomeWorkspace)
    for shape in WORKSPACE_SHAPES:
        filed = under_home(WorkspaceDir(Path("/home", *shape.replace("*", "t").split("/"))))
        assert PurePosixPath(filed).full_match(shape) and adapter.validate_python(filed) == filed, shape
    for stray in ("measurements/t", ".inner/t", "projects/a/b"):
        with pytest.raises(ValidationError):
            adapter.validate_python(stray)
