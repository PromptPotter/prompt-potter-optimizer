"""Derived reads and projections (`promptpotter/infrastructure/store/read_model.py::derived`): keyed by a file's signature, and
one stale-file warning where a projection cannot write."""

import os
import pickle
import shutil
import sys
import threading
from collections import OrderedDict
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from typing import IO, Any

import pytest
from factories import ledger_records
from world import Shared, World

from edges.factories import laid_ledger
from promptpotter.config.paths import FOLD_CHECKPOINTS_DIR
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CycleState, LedgerClock
from promptpotter.domain.records.rounds import RoundClosedRecord, RoundWarningRecord
from promptpotter.infrastructure.store import io, read_model
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projection, derived, file_sig, folded, ledger_log
from promptpotter.infrastructure.store.stores import Stores


def test_a_derived_read_is_keyed_by_its_files_signature(tmp_path: Path) -> None:
    # An absent file's `None` is a signature like any other: its compute's absent answer, then the
    # written file's.
    probe = tmp_path / "derived_probe.json"

    def sized() -> int:
        return len(probe.read_bytes()) if probe.exists() else 0

    assert derived(("probe", probe), sig=file_sig(probe), compute=sized) == 0, "an absent file answered no value"
    probe.write_bytes(b"abc")
    assert derived(("probe", probe), sig=file_sig(probe), compute=sized) == 3, "a written file kept its absent answer"


def _swept(ledger: Path) -> LedgerIndex:
    """A process's reads of *ledger*, then its sweep: what files a ledger nobody appends to (`file_checkpoints`), each
    fold a read joined."""
    with pytest.MonkeyPatch.context() as process:
        process.setattr(LedgerIndex, "_registry", OrderedDict())
        (index := LedgerIndex.of(ledger)).view(CycleState)
        index.view(LedgerClock)
        read_model.file_checkpoints()
    return index


def test_a_restart_after_an_append_folds_only_its_tail_and_a_rewritten_ledger_whole(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id="kept__000001", cycle_id="c0"))
    ledger = built_stores.campaigns.ledger(hop)
    line = RoundWarningRecord(kind="layer_parse_failure", message="x").model_dump_json().encode() + b"\n"
    with ledger.open("ab") as fh:
        fh.write(line * read_model.CHECKPOINT_EVERY_LINES)
    _swept(ledger)
    fed: list[int] = []
    real = read_model._Feeder.line

    def counted(self: Any, at: int, raw: bytes) -> None:
        fed.append(at)
        real(self, at, raw)

    monkeypatch.setattr(read_model._Feeder, "line", counted)

    def cold() -> tuple[float, ...]:
        fed.clear()
        return LedgerIndex(ledger).view(LedgerClock)

    with ledger.open("ab") as fh:
        fh.write(line)
    whole = folded(ledger, LedgerClock, start=None, until=None).value()
    assert cold() == whole and len(fed) == 1, "a restart after one append refolded more than its tail"
    copy = ledger.with_name("copy")
    shutil.copyfile(ledger, copy)
    os.replace(copy, ledger)
    assert cold() == whole and len(fed) == 1, "a ledger copied under a new inode, every byte kept, refolded whole"
    ledger.write_bytes(ledger.read_bytes()[: -2 * len(line)] + line.replace(b'"x"', b'"y"') + line)
    assert cold() == whole and len(fed) == len(whole), "a ledger whose line at the mark changed resumed a checkpoint"


def test_a_ledger_keeps_one_checkpoint_across_code_moves_and_its_delete_takes_it(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id="kept__000002", cycle_id="c0"))
    ledger = built_stores.campaigns.ledger(hop)
    line = RoundWarningRecord(kind="layer_parse_failure", message="x").model_dump_json().encode() + b"\n"
    placed = io.homed(ledger)
    assert placed is not None
    kept = placed[0] / FOLD_CHECKPOINTS_DIR
    for code in ("one", "another"):
        with ledger.open("ab") as fh:
            fh.write(line * read_model.CHECKPOINT_EVERY_LINES)
        monkeypatch.setattr(read_model, "_CODE", code)
        _swept(ledger)
    assert [p.name for p in kept.rglob("*.pickle") if ".CycleState." in p.name] == [
        "cycle_events.jsonl.CycleState.pickle"
    ], "a code move left a second checkpoint"
    built_stores.campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    assert not list(kept.rglob("*.pickle")), "a deleted campaign's ledger kept its checkpoint"


def test_a_checkpoint_write_racing_its_subjects_delete_leaves_no_checkpoint(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    line = RoundWarningRecord(kind="layer_parse_failure", message="x").model_dump_json().encode() + b"\n"
    for n, gone in enumerate(("campaign", "ledger")):
        built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id=f"raced__00000{n}", cycle_id="c0"))
        ledger = built_stores.campaigns.ledger(hop)
        with ledger.open("ab") as fh:
            fh.write(line * read_model.CHECKPOINT_EVERY_LINES)

        with monkeypatch.context() as racing:
            # The delete lands between the fold's pickle and its write.
            racing.setattr(read_model, "held_bytes", _deleted_first(built_stores, hop, gone))
            _swept(ledger)
        kept = io.checkpoints_of(ledger.parent)
        assert kept is not None and not list(kept.parent.rglob("*.pickle")), f"a {gone} delete left a checkpoint"


def test_a_subjects_delete_leaves_nothing_under_its_checkpoints_mirror(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    line = RoundWarningRecord(kind="layer_parse_failure", message="x").model_dump_json().encode() + b"\n"
    # A second writer holding the checkpoint's lock through the unlink: Windows refuses to delete a held lock file.
    cases = [("ledger", False), ("campaign", False), *([("ledger", True)] if sys.platform != "win32" else [])]
    for n, (gone, held) in enumerate(cases):
        built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id=f"swept__00000{n}", cycle_id="c0"))
        ledger = built_stores.campaigns.ledger(hop)
        with ledger.open("ab") as fh:
            fh.write(line * read_model.CHECKPOINT_EVERY_LINES)
        _swept(ledger)
        with ledger.open("ab") as fh:
            fh.write(line * read_model.CHECKPOINT_EVERY_LINES)
        mirror = io.checkpoints_of(ledger.parents[0 if gone == "ledger" else 3])
        with monkeypatch.context() as racing:
            if held:
                racing.setattr(read_model, "held_bytes", _deleted_first(built_stores, hop, gone, held=True))
            _swept(ledger)
        if not held:
            _delete(built_stores, hop, gone)
        assert mirror is not None and not mirror.exists(), f"a {gone} delete left {mirror} standing"


def _delete(stores: Stores, hop: CycleHop, gone: str) -> None:
    if gone == "campaign":
        stores.campaigns.delete_campaign(hop.campaign_id, keep_results=False)
    else:
        io.unlink_robust(stores.campaigns.ledger(hop))


def _deleted_first(
    stores: Stores, hop: CycleHop, gone: str, *, held: bool = False
) -> Callable[[Path], AbstractContextManager[IO[bytes]]]:
    @contextmanager
    def opened(path: Path) -> Iterator[IO[bytes]]:
        if not held:
            _delete(stores, hop, gone)
        with io.held_bytes(path) as fh:
            if held:
                _delete(stores, hop, gone)
            yield fh

    return opened


def test_a_checkpoint_filed_after_the_source_moved_on_disk_carries_the_code_the_process_runs(
    built_stores: Stores,
) -> None:
    built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id="kept__000003", cycle_id="c0"))
    ledger = built_stores.campaigns.ledger(hop)
    line = RoundWarningRecord(kind="layer_parse_failure", message="x").model_dump_json().encode() + b"\n"
    with ledger.open("ab") as fh:
        fh.write(line * read_model.CHECKPOINT_EVERY_LINES)
    ran = read_model._CODE
    moved = Path(read_model.__file__).parents[2] / "domain" / f"_moved_{os.getpid()}.py"
    moved.write_text("MOVED = True\n")
    try:
        assert read_model._code_key() != ran, "the probe moved no hashed source"
        _swept(ledger)
    finally:
        moved.unlink()
    filed = io.checkpoints_of(ledger.parent)
    assert filed is not None
    raw = (filed / f"{ledger.name}.CycleState.pickle").read_bytes()
    trailer = pickle.loads(raw[-8 - int.from_bytes(raw[-8:], "little") : -8])
    assert trailer[1] == ran, "a checkpoint was filed under the disk's code, not the code its folds ran"


def test_a_cold_open_held_mid_load_blocks_no_other_ledgers_append(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    slow, other = (laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / name) for name in ("slow", "other"))
    LedgerIndex.of(other.path).view(LedgerClock)
    loading, appended, waited = threading.Event(), threading.Event(), list[bool]()
    made = LedgerIndex.__init__

    def held(self: LedgerIndex, path: Path) -> None:
        if path == slow.path:
            loading.set()
            waited.append(appended.wait(5))
        made(self, path)

    monkeypatch.setattr(LedgerIndex, "__init__", held)
    opener = threading.Thread(target=LedgerIndex.of, args=(slow.path,))
    opener.start()
    loading.wait()
    ledger_log(other.path).append(RoundWarningRecord(kind="layer_parse_failure", message="past"))
    appended.set()
    opener.join()
    assert waited == [True], "another ledger's append waited on a cold open's load"


def test_a_cut_folds_on_from_the_nearest_cut_kept_below_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ledger = laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / "cut")
    for n in range(6):
        ledger.append(RoundWarningRecord(kind="layer_parse_failure", message=str(n)))
    index = LedgerIndex(ledger.path)
    index.view(LedgerClock, 2)
    fed: list[int] = []
    real = read_model._Feeder.line

    def counted(self: Any, at: int, raw: bytes) -> None:
        fed.append(at)
        real(self, at, raw)

    monkeypatch.setattr(read_model._Feeder, "line", counted)
    cut = index.view(LedgerClock, 5)
    assert fed == [2, 3, 4], "a cut refolded the lines a kept cut below it had folded"
    assert cut == folded(ledger.path, LedgerClock, start=None, until=5).value(), "a cut folded on read another value"


def test_a_cold_cut_folds_on_from_the_round_close_its_checkpoint_keeps(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    ledger = stores.campaigns.ledger(hop)
    # Refolded whole, so its checkpoint keeps a cut at every round close.
    io.drop_checkpoints(ledger)
    _swept(ledger)
    closes = [at for at, record in enumerate(ledger_records(ledger)) if isinstance(record, RoundClosedRecord)]
    until = closes[-1] + 2
    fed: list[int] = []
    real = read_model._Feeder.line

    def counted(self: Any, at: int, raw: bytes) -> None:
        fed.append(at)
        real(self, at, raw)

    with monkeypatch.context() as spied:
        spied.setattr(read_model._Feeder, "line", counted)
        cut = LedgerIndex(ledger).view(CycleState, until, read=lambda state: state.told)
    assert fed == [until - 1], "a cold cut refolded the lines below the round close its checkpoint keeps"
    whole = folded(ledger, CycleState, start=None, until=until).told
    assert cut == whole, "a cut resumed from a kept close read another state"


def test_a_checkpoints_writer_holds_what_its_head_names_and_an_old_cut_still_answers_from_its_frame(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores, (hop, _) = world.adopt(line).stores, line.made
    ledger = stores.campaigns.ledger(hop)
    index = LedgerIndex.of(ledger)
    index.view(CycleState)
    held: list[int] = []
    for n in range(4):
        ledger_log(ledger).append(
            *(
                RoundWarningRecord(kind="layer_parse_failure", message=f"{n}.{k}")
                for k in range(read_model.CHECKPOINT_EVERY_LINES)
            )
        )
        frames, state = index._frames[CycleState], index._feeder.folds[CycleState]
        values = set(frames._values)
        head = (state, None, index._mark._replace(inode=None), index._lines, index._start(CycleState))
        held.append(len(values - frames.pickled(head).names))
    # The filed head's own mark, made at its filing, is the one value it names that the state does not.
    assert held == [1] * 4, f"a writer held values its folds dropped, after each head replacement: {held}"
    closes = [at for at, record in enumerate(ledger_records(ledger)) if isinstance(record, RoundClosedRecord)]
    fed: list[int] = []
    real = read_model._Feeder.line

    def counted(self: Any, at: int, raw: bytes) -> None:
        fed.append(at)
        real(self, at, raw)

    with monkeypatch.context() as spied:
        spied.setattr(read_model._Feeder, "line", counted)
        cut = index.view(CycleState, closes[0] + 2, read=lambda state: state.told)
    assert fed == [closes[0] + 1], "a cut at an old close refolded the lines below it after its head was replaced"
    assert cut == folded(ledger, CycleState, start=None, until=closes[0] + 2).told, "an old cut read another state"


def test_a_tail_takes_its_own_process_appends_without_reopening_the_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ledger = laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / "own")
    ledger.append(RoundWarningRecord(kind="layer_parse_failure", message="first"))
    index = LedgerIndex.of(ledger.path)
    index.view(LedgerClock)
    opened: list[Path] = []

    def counted(path: Path, mark: io.FileMark) -> io.Tail:
        opened.append(path)
        return io.read_tail(path, mark)

    monkeypatch.setattr(read_model, "read_tail", counted)
    for n in range(3):
        ledger_log(ledger.path).append(RoundWarningRecord(kind="layer_parse_failure", message=str(n)))
    assert len(index.view(LedgerClock)) == 4 and not opened, "a tail re-read its own process's appends off the file"


def test_a_tail_that_met_its_file_absent_takes_a_whole_batch_without_opening_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ledger = laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / "absent")
    index = LedgerIndex.of(ledger.path)
    assert not ledger.path.exists() and index.view(LedgerClock) == ()
    opened: list[Path] = []

    def counted(path: Path, mark: io.FileMark) -> io.Tail:
        opened.append(path)
        return io.read_tail(path, mark)

    monkeypatch.setattr(read_model, "read_tail", counted)
    ledger_log(ledger.path).append(*(RoundWarningRecord(kind="layer_parse_failure", message=str(n)) for n in range(3)))
    assert len(index.view(LedgerClock)) == 3 and not opened, "a tail first read absent re-opened its own batch"


def test_a_batch_append_reads_none_of_its_lines_back(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ledger = laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / "batch")
    ledger.append(RoundWarningRecord(kind="layer_parse_failure", message="first"))
    index = LedgerIndex.of(ledger.path)
    index.view(LedgerClock)
    opened: list[object] = []

    def counted(*args: Any, **kwargs: Any) -> Any:
        opened.append(args[0])
        return open(*args, **kwargs)

    monkeypatch.setattr(read_model, "read_tail", counted)
    monkeypatch.setattr(read_model, "open", counted, raising=False)
    batch = [RoundWarningRecord(kind="layer_parse_failure", message=str(n)) for n in range(3)]
    assert ledger.append(*batch) == 3, "a batch's last record landed at another offset"
    assert len(index.view(LedgerClock)) == 4 and not opened, "a batch append read its own lines back off the file"


def test_a_projection_that_cannot_write_is_one_stale_file_warning(tmp_path: Path) -> None:
    # Never a raise into the appends whose lines landed, and nothing it raised is held for a later
    # append.
    class _Unwritable(Projection):
        derives = "unwritable.json"

        def _handle_round_warning(self, record: RoundWarningRecord) -> None:  # noqa: ARG002 -- routed by its annotation
            raise OSError("disk full")

    faulty = laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / "faulty")
    with LedgerIndex.of(faulty.path).projecting() as held:
        held.add(_Unwritable())
        offsets = [faulty.append(RoundWarningRecord(kind="layer_parse_failure", message=str(n))) for n in range(2)]
    kinds = [record.kind for record in ledger_records(faulty) if isinstance(record, RoundWarningRecord)]
    assert offsets == [0, 2] and kinds.count("derived_file_stale") == 1 and len(kinds) == 3, (
        "a projection's write fault unwound a landed append, or went unreported, or stormed"
    )


def test_a_write_lock_held_past_its_timeout_is_no_stale_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # A lock another holder keeps is load, never a file that could not land: it surfaces as itself.
    derived_file = tmp_path / "locked.json"

    class _Locked(Projection):
        derives = derived_file.name

        def _handle_round_warning(self, record: RoundWarningRecord) -> None:  # noqa: ARG002 -- routed by its annotation
            with io.write_lock(derived_file):
                derived_file.write_text("{}", encoding="utf-8")

    monkeypatch.setattr(io, "LOCK_TIMEOUT", 0.05)
    ledger = laid_ledger(tmp_path / "campaigns" / "c" / "cycles" / "locked")
    taken, release, held = threading.Event(), threading.Event(), threading.Thread
    holder = held(target=lambda: _hold(derived_file, taken, release))
    holder.start()
    taken.wait()
    try:
        with LedgerIndex.of(ledger.path).projecting() as projecting:
            projecting.add(_Locked())
            with pytest.raises(TimeoutError):
                ledger.append(RoundWarningRecord(kind="layer_parse_failure", message="held"))
    finally:
        release.set()
        holder.join()
    kinds = [record.kind for record in ledger_records(ledger) if isinstance(record, RoundWarningRecord)]
    assert kinds == ["layer_parse_failure"], "a write lock held past its timeout was filed as a stale derived file"


def _hold(path: Path, taken: threading.Event, release: threading.Event) -> None:
    with io.write_lock(path):
        taken.set()
        release.wait()
