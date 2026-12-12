"""A write moves the version of the subject at its place (`promptpotter/infrastructure/store/io.py`)."""

import os
import sys
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root

from promptpotter.config.paths import short_form
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.root import Root


def test_a_write_moves_the_version_of_the_subject_at_its_place_never_one_named_like_it() -> None:
    # A dataset named `jobs` or `projects` is its workspace's: a stamp of its own serves stale reads.
    home = fact_root().home
    ws, inner_dir = home / "projects" / "t1", home / ".inner" / "key" / "t1"
    for written, subject in (
        (ws / "datasets" / "jobs" / "definition.yaml", ws),
        (ws / "datasets" / "projects" / "t2" / "definition.yaml", ws),
        (ws / ".workspace" / "events.jsonl", ws / ".workspace"),
        (ws / "drafts" / "d1" / "ledger.jsonl", ws / "drafts"),
        (home / ".archives" / "shared" / "measurements" / "a.json", home / ".archives" / "shared"),
        (inner_dir / "campaigns" / "c1" / "manifest.json", inner_dir / "campaigns" / "c1"),
        (home / "jobs" / "j1.json", home / "jobs"),
    ):
        store_io.make_dirs(written.parent)
        held = store_io.stamp_of(subject)
        store_io.write_bytes(written, b"{}")
        assert store_io.stamp_of(subject) != held, f"a write at {written} left {subject} standing"
        stray = [d for d in written.parents if subject in d.parents if (d / store_io.STAMP_FILE).exists()]
        assert not stray, f"a write at {written} stamped {stray}, under its subject {subject}"
        if subject.parent.name == "campaigns":
            assert (subject.parent / store_io.STAMP_FILE).is_file(), "its store's roll-up stood"


def test_a_stamp_compacts_and_its_version_never_repeats() -> None:
    # A repeated version serves a reader the data it held; an unbounded stamp fills the disk.
    jobs = fact_root().home / "jobs"
    store_io.make_dirs(jobs)
    seen, writes = {store_io.stamp_of(jobs)}, 3 * store_io._STAMP_COMPACTS_AT + 5
    for _ in range(writes):
        store_io.stamp(jobs / "j1.json")
        seen.add(store_io.stamp_of(jobs))
    assert len(seen) == writes + 1, "a version repeated across a compaction"
    held = sum((jobs / name).stat().st_size for name in (store_io.STAMP_FILE, store_io.STAMP_EPOCH_FILE))
    assert held < store_io._STAMP_COMPACTS_AT + 16, f"{writes} writes left a {held}-byte stamp"


def test_a_subject_remade_under_a_held_stamp_moves_its_version(monkeypatch: pytest.MonkeyPatch) -> None:
    # A stamp written to its deleted predecessor serves a reader the remade subject's stale data.
    jobs, opened = fact_root().home / "jobs", []
    store_io.make_dirs(jobs)
    with monkeypatch.context() as spy:
        real = store_io._open_stamp

        def counted(*args: Any, **kwargs: Any) -> int:
            opened.append(args)
            return real(*args, **kwargs)

        spy.setattr(store_io, "_open_stamp", counted)
        for _ in range(5):
            store_io.stamp(jobs / "j1.json")
        assert len(opened) <= 1, f"5 writes opened their subject's stamp {len(opened)} times"
        store_io.rmtree_robust(jobs)
        store_io.make_dirs(jobs)
        held = store_io.stamp_of(jobs)
        store_io.stamp(jobs / "j1.json")
    assert store_io.stamp_of(jobs) != held, "a remade subject's write left its version standing"


@pytest.mark.skipif(sys.platform == "win32", reason="Windows moves no dir under a held handle")
def test_a_subject_another_process_moved_from_under_a_held_stamp_stamps_its_remade_root() -> None:
    # The move takes the held handle along: a write to the remade root would stamp the moved one.
    jobs = fact_root().home / "jobs"
    store_io.make_dirs(jobs)
    store_io.stamp(jobs / "j1.json")
    os.rename(jobs, jobs.with_name("jobs-moved"))  # Through no door of this process.
    store_io.make_dirs(jobs)
    store_io.stamp(jobs / "j1.json")
    assert store_io.stamp_of(jobs) is not None, "the remade root's write stamped the moved one"


def test_an_inner_tree_emptied_by_a_reset_goes_with_its_stamp() -> None:
    # A reset drops an inner tree's data and prunes it; the stamp is no data, so it never holds it up.
    inner_dir = fact_root().home / ".inner" / "key" / "tenant"
    ledger = inner_dir / "campaigns" / "c1" / "ledger.jsonl"
    store_io.make_dirs(ledger.parent)
    ledger.write_text("{}", encoding="utf-8")
    store_io.unlink_robust(ledger)
    assert (inner_dir / "campaigns" / store_io.STAMP_FILE).is_file(), "the drop moved no stamp"
    store_io.prune_empty_dirs(inner_dir)
    store_io.remove_bare_dir(inner_dir)
    assert not inner_dir.exists(), "an emptied inner tree stood on its stamp"


def test_a_write_is_placed_in_the_home_that_opened_it_and_one_before_any_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A placer reading the environment stamps a home the writer was never handed, or none at all.
    outer = fact_root().home
    inner = Root.at(outer / "nested").home
    store_io.write_text(inner / "jobs" / "j.json", "{}")
    assert (inner / "jobs" / store_io.STAMP_FILE).is_file(), "the deeper home placed nothing"
    monkeypatch.setattr(store_io, "_HOMES", set())
    with pytest.raises(RuntimeError, match="before this process opened its data root"):
        store_io.write_text(outer / "jobs" / "j.json", "{}")
    assert not (outer / "jobs" / "j.json").exists(), "an unplaced write landed"


def test_a_path_is_placed_in_the_deepest_home_above_it() -> None:
    # A write placed in an outer home stamps the wrong subject, so a reader of the inner serves stale data.
    outer = fact_root().home
    inner = Root.at(outer / "nested").home
    for path, placed in (
        (inner / "jobs" / "j.json", (inner, "jobs/j.json")),
        (outer / "jobs" / "j.json", (outer, "jobs/j.json")),
        (inner, (outer, "nested")),
        (outer, None),
        (outer.parent / "beside" / "j.json", None),
        (inner / ".." / "jobs" / "j.json", (outer, "jobs/j.json")),
    ):
        got = store_io.homed(path)
        seen = None if got is None else (Path(short_form(got[0])), got[1])
        want = None if placed is None else (Path(short_form(placed[0])), placed[1])
        assert seen == want, f"{path} was placed {got}, not {placed}"
