"""Derived reads and projections (`promptpotter/infrastructure/store/read_model.py::derived`): keyed by a file's signature, and
one stale-file warning where a projection cannot write."""

import os
import pickle
import shutil
import threading
from collections.abc import Callable
from contextlib import AbstractContextManager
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

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")


def test_a_derived_read_is_keyed_by_its_files_signature(tmp_path: Path) -> None:
    # An absent file's `None` is a signature like any other: its compute's absent answer, then the
    # written file's.
    probe = tmp_path / "derived_probe.json"

    def sized() -> int:
        return len(probe.read_bytes()) if probe.exists() else 0

    assert derived(("probe", probe), sig=file_sig(probe), compute=sized) == 0, "an absent file answered no value"
    probe.write_bytes(b"abc")
    assert derived(("probe", probe), sig=file_sig(probe), compute=sized) == 3, "a written file kept its absent answer"


def test_a_restart_after_an_append_folds_only_its_tail_and_a_rewritten_ledger_whole(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    built_stores.campaigns.mint_cycle(hop := CycleHop(campaign_id="kept__000001", cycle_id="c0"))
    ledger = built_stores.campaigns.ledger(hop)
    line = RoundWarningRecord(kind="layer_parse_failure", message="x").model_dump_json().encode() + b"\n"
    with ledger.open("ab") as fh:
        fh.write(line * read_model.CHECKPOINT_EVERY_LINES)
    LedgerIndex(ledger).view(CycleState)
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
    assert cold() == whole and len(fed) == len(whole), "a ledger rewritten under a new inode resumed a checkpoint"
    ledger.write_bytes(ledger.read_bytes()[: -len(line)] + line.replace(b'"x"', b'"y"'))
    assert cold() == whole and len(fed) == len(whole), "a ledger whose last line changed resumed a checkpoint"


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
        LedgerIndex(ledger).view(CycleState)
    assert [p.name for p in kept.rglob("*.pickle")] == ["cycle_events.jsonl.ledger.pickle"], (
        "a code move left a second checkpoint"
    )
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

        index = LedgerIndex(ledger)
        with monkeypatch.context() as racing:
            # The delete lands between the fold's pickle and its write.
            racing.setattr(read_model, "held_bytes", _deleted_first(built_stores, hop, gone))
            index.view(CycleState)
        kept = io.checkpoints_of(ledger.parent)
        assert kept is not None and not list(kept.parent.rglob("*.pickle")), f"a {gone} delete left a checkpoint"


def _deleted_first(stores: Stores, hop: CycleHop, gone: str) -> Callable[[Path], AbstractContextManager[IO[bytes]]]:
    def opened(path: Path) -> AbstractContextManager[IO[bytes]]:
        if gone == "campaign":
            stores.campaigns.delete_campaign(hop.campaign_id, keep_results=False)
        else:
            io.unlink_robust(stores.campaigns.ledger(hop))
        return io.held_bytes(path)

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
        LedgerIndex(ledger).view(CycleState)
    finally:
        moved.unlink()
    filed = io.checkpoints_of(ledger.parent)
    assert filed is not None
    raw = (filed / f"{ledger.name}.ledger.pickle").read_bytes()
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
    LedgerIndex(ledger).view(CycleState)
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


def test_a_tail_that_met_its_file_absent_takes_the_first_append_without_opening_it(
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
    for n in range(2):
        ledger_log(ledger.path).append(RoundWarningRecord(kind="layer_parse_failure", message=str(n)))
    assert len(index.view(LedgerClock)) == 2 and not opened, "a tail first read absent re-opened its own appends"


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
