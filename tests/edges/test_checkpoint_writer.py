"""Who files a fold's checkpoint (`promptpotter/infrastructure/store/read_model.py::file_checkpoints`): the process that
appends, at the append, and the sweep; never a read. Each fact reads the FILE, through a cold index or the home's list."""

import asyncio
from collections import OrderedDict
from typing import Any

import pytest
from factories import fact_root, ledger_records
from world import Shared

from edges.factories import laid_ledger
from promptpotter.application import health
from promptpotter.config.paths import FOLD_CHECKPOINTS_DIR
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import CycleState, LedgerClock
from promptpotter.domain.records.rounds import RoundClosedRecord, RoundWarningRecord
from promptpotter.infrastructure.holders import read_box
from promptpotter.infrastructure.store import io, read_model
from promptpotter.infrastructure.store.read_model import LedgerIndex, folded, ledger_log
from promptpotter.infrastructure.store.stores import Stores

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")

_LINE = RoundWarningRecord(kind="layer_parse_failure", message="x").model_dump_json().encode() + b"\n"


def _another_process(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(LedgerIndex, "_registry", OrderedDict())
    monkeypatch.setattr(read_model, "_LINE_TAILS", OrderedDict())
    monkeypatch.setattr(read_model, "_FED", {})


def _fed(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    fed: list[int] = []
    real = read_model._Feeder.line

    def counted(self: Any, at: int, raw: bytes) -> None:
        fed.append(at)
        real(self, at, raw)

    monkeypatch.setattr(read_model._Feeder, "line", counted)
    return fed


def _long_ledger(stores: Stores, campaign_id: str) -> Any:
    stores.campaigns.mint_cycle(hop := CycleHop(campaign_id=campaign_id, cycle_id="c0"))
    ledger = stores.campaigns.ledger(hop)
    with ledger.open("ab") as fh:
        fh.write(_LINE * read_model.CHECKPOINT_EVERY_LINES)
    return ledger


def test_a_process_that_only_reads_files_past_the_threshold_leaves_the_homes_files_as_they_were(
    built_stores: Stores,
) -> None:
    ledger = _long_ledger(built_stores, "read__000001")
    read_box(built_stores.root.jobs_dir)
    home = built_stores.root.home
    before = sorted((path, st.st_size) for path, st in io.iter_files(home))
    for cut in (None, 7):
        LedgerIndex.of(ledger).view(CycleState, cut)
    read_box(built_stores.root.jobs_dir)
    assert sorted((path, st.st_size) for path, st in io.iter_files(home)) == before, "a read wrote under the home"


def test_a_run_that_ends_on_a_round_close_leaves_a_cut_at_that_close_for_another_process(
    built_stores: Stores, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    with line.reading() as ran:
        records = ledger_records(ran.campaigns.ledger(line.made[0]))
    last = max(at for at, record in enumerate(records) if isinstance(record, RoundClosedRecord))
    ledger = laid_ledger(built_stores.campaigns.cycle_dir(CycleHop(campaign_id="ends__000001", cycle_id="c0")))
    ledger_log(ledger.path).append(records[0])
    LedgerIndex.of(ledger.path).view(CycleState)
    # The append alone, no read after it: the close is the last thing its process does.
    ledger_log(ledger.path).append(*records[1 : last + 1])
    whole = folded(ledger.path, CycleState, start=None, until=None).told
    _another_process(monkeypatch)
    fed = _fed(monkeypatch)
    cold = LedgerIndex.of(ledger.path).view(CycleState, last + 1, read=lambda state: state.told)
    assert not fed, f"the cut at a run's last close was never filed: another process folded {len(fed)} lines to it"
    assert cold == whole, "the filed cut read another state"


def test_a_ledger_no_process_appends_to_is_filed_by_the_sweep_of_the_process_that_read_it(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    ledger = _long_ledger(built_stores, "swept__000001")
    with monkeypatch.context() as other_code:
        other_code.setattr(read_model, "_CODE", "another code's")
        LedgerIndex(ledger).view(CycleState)
        read_model.LedgerIndex.of(ledger).view(CycleState)
        read_model.file_checkpoints()
    _another_process(monkeypatch)
    whole = LedgerIndex.of(ledger).view(LedgerClock)
    read_model.file_checkpoints()
    _another_process(monkeypatch)
    fed = _fed(monkeypatch)
    assert LedgerIndex.of(ledger).view(LedgerClock) == whole and not fed, (
        f"a swept read left no checkpoint of this code: the next process folded {len(fed)} lines"
    )


def test_a_home_whose_checkpoints_take_no_write_reads_broken_and_its_appends_still_land(built_stores: Stores) -> None:
    kept = built_stores.root.home / FOLD_CHECKPOINTS_DIR
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(b"")  # a file where the directory goes: no platform writes under it
    ledger = _long_ledger(built_stores, "broken__00001")
    index = LedgerIndex.of(ledger)
    index.view(CycleState)
    record = RoundWarningRecord(kind="layer_parse_failure", message="past")
    index.land(ledger_log(ledger).append(record), (record,))
    assert len(index.view(LedgerClock)) == len(ledger.read_bytes().splitlines()), "an append did not land"
    assert health.FOLD_CHECKPOINTS in health.verdict(fact_root()).unverified, "a probe never read stood held"
    asyncio.run(health.check(fact_root()))
    stands = health.verdict(fact_root())
    assert stands.state == "broken" and health.FOLD_CHECKPOINTS in stands.broken, (
        "a home that takes no checkpoint reported it nowhere"
    )
