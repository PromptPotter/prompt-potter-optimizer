"""A torn write under an authored tree is run data, never a survivor
(`promptpotter/infrastructure/data_root.py`)."""

from pathlib import PurePosixPath

from promptpotter.config.paths import MEASUREMENTS_DIR, OPTIMIZER_REUSE_DIR, PROJECTS_DIR
from promptpotter.infrastructure.data_root import classify
from promptpotter.infrastructure.store.file_kinds import Fate
from promptpotter.infrastructure.store.io import ARCHIVE_LOCKS_FILE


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
