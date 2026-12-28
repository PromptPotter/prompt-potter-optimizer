"""A landing refuses what it cannot read, writes nothing when refused or dry, and drops only by name
(`promptpotter/application/maintenance/landing.py`)."""

import asyncio
import json
import sys
from pathlib import Path
from typing import NamedTuple

import pytest
from offline_world import Router
from world import World

from edges.factories import sent_call
from edges.security_world import _stamped
from promptpotter.application.datasets.startability import dataset_reading
from promptpotter.application.maintenance.landing import (
    apply_landing,
    holding_landing,
    land,
    last_landing,
    plan_landing,
)
from promptpotter.config.paths import jobs_dir
from promptpotter.domain.dataset_start import StartBlock
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.landed import landed_stamp
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments, write_own_definition
from promptpotter.infrastructure.store.io import append_jsonl, write_jsonl, write_text
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import PotterError
from promptpotter.shared.hashing import ADDRESS_HEX


@pytest.mark.usefixtures("optimizing_memory")
def test_older_code_refuses_to_land_a_root_newer_code_landed_and_drops_nothing(built_stores: Stores) -> None:
    projects_root = built_stores.projects_root
    apply_landing(built_stores.root, plan_landing(built_stores.root, reset=False))
    landed = last_landing(projects_root)
    assert landed is not None
    # Its stamp reshaped too (a field this code's model refuses): the version is still read.
    newer = {**landed.model_dump(mode="json"), "key": "other", "version": "999.0.0", "added": 1}
    write_text(landed_stamp(jobs_dir(projects_root)), json.dumps(newer))
    # A cache this code cannot read: a landing it ran would drop what the newer code wrote.
    fold = built_stores.archive.path(ArchiveFile.CELLS, "0" * ADDRESS_HEX)
    write_jsonl(fold, [{"config_key": "c", "sp": "s", "sig": [], "graded": []}])
    with pytest.raises(PotterError, match=r"v999\.0\.0 landed it"):
        apply_landing(built_stores.root, plan_landing(built_stores.root, reset=False))
    assert fold.exists(), "older code dropped a file the newer code landed"


class _Unread(NamedTuple):
    """A tree of run data no reader takes beside one minted campaign."""

    stores: Stores


@pytest.fixture
def unread(built_stores: Stores, offline: Router, tmp_path: Path) -> _Unread:
    campaigns = built_stores.campaigns
    # Minted first: a run lands the data root, which a stray file refuses.
    asyncio.run(World(built_stores, offline, tmp_path).minted())
    user = User(user_id="u", tenant_id="u", created_at="2026-01-01T00:00:00Z")
    UserStore(campaigns.workspace).save(user)
    events = CycleEventLog.workspace_path(campaigns.workspace)
    old = {"record_type": "account_event", "user_id": "u", "timestamp": "2026-01-02T00:00:00Z"}
    append_jsonl(events, old | {"event": "signed_in", "subject": "google", "device": "phone"})
    append_jsonl(events, old | {"event": "request_refused", "subject": "x", "device": None})
    return _Unread(built_stores)


# A landing key no release shipped.
_OTHER_KEY = "0" * 16


@pytest.mark.usefixtures("optimizing_memory")
def test_a_root_another_key_wrote_is_refused_on_run_data_that_does_not_load_and_a_dry_run_writes_nothing(
    unread: _Unread, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = unread.stores.root
    # Each row: its door (an entry's landing, or a verb's argv), the key its root was landed at (None: never), its exit
    # and what it says. The deploy asks a dry reset with its old API still serving the root (`deploy-linux/update.sh`).
    rows = (
        ("an entry's landing", None, _OTHER_KEY, 3, "land-data --reset"),
        ("a dry landing", ("land-data", "--dry-run"), _OTHER_KEY, 3, "land-data --reset"),
        ("a dry reset", ("land-data", "--reset", "--dry-run"), _OTHER_KEY, 0, "would land"),
        ("a dry reset over a root never landed", ("land-data", "--reset", "--dry-run"), None, 0, "would land"),
    )
    with holding_landing(root.projects_root):  # a verb takes the landing hold: its lock file is no write of the root's
        pass
    for name, argv, key, exit_code, says in rows:
        landed_stamp(jobs_dir(root.projects_root)).unlink(missing_ok=True)
        if key is not None:
            _stamped(root, key)
        before = {path: path.read_bytes() for path, _st in store_io.iter_files(root.home)}
        if argv is None:
            refused = land(root, reset=False, writes=True)
            exited, said = 3 if refused.refused else 0, refused.refusal or ""
        else:
            exited, said = _verb(monkeypatch, unread.stores, *argv), capsys.readouterr().out
        assert exited == exit_code and says in said, f"{name}: exited {exited}: {said}"
        after = {path: path.read_bytes() for path, _st in store_io.iter_files(root.home)}
        assert after == before, f"{name}: it wrote the root"


def _verb(monkeypatch: pytest.MonkeyPatch, stores: Stores, *argv: str) -> int:
    with monkeypatch.context() as cli:
        cli.setenv("PROMPTPOTTER_HOME", str(stores.projects_root.parent))
        cli.setattr(sys, "argv", ["promptpotter", *argv])
        try:
            cli_main.main()
        except SystemExit as exited:
            return int(exited.code or 0)
    return 0


@pytest.mark.usefixtures("optimizing_memory")
def test_a_wipe_keeps_the_accounts_charges_coupon_and_own_dataset_byte_for_byte(
    built_stores: Stores,
    offline: Router,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    stores, book = built_stores, built_stores.charges
    book.grant(Budget(usd=5.0), afresh=True)
    upload = stores.tenant_datasets.keep_upload(b"query,truth\nq,t\n", "csv")
    source = {"recipe": "table", "upload": upload.name, "query": "query", "truth": "truth"}
    authored = DefinitionDocuments(
        "kept", source, {"connector": "termnorm"}, {}, "Sort the row.", TaskDecomposition(), {}
    )
    own = write_own_definition(stores.dataset_roots, authored)
    # A data file of its connector's, which no row of the definition set names.
    write_text(own / "rows.csv", "query,truth\nq,t\n")
    survivors = [book.path, stores.grant.path, upload, *sorted(own.iterdir())]
    asyncio.run(World(stores, offline, tmp_path).minted())
    planned = land(stores.root, reset=True, writes=False)
    assert planned.reset is not None and planned.reset.drops, "vacuous: the dry run plans no wipe"
    assert not {drop.path for drop in planned.reset.drops} & set(survivors), "a dry run plans a survivor's wipe"
    argv = ("land-data", "--reset")
    # Each row: the other key its root is stamped with, or the key it stands on.
    for other_key in (_OTHER_KEY, None):
        hop = asyncio.run(World(stores, offline, tmp_path).minted())
        sent_call(book, CycleLayout(stores.campaigns.cycle_dir(hop)).ledger, 0.25)
        if other_key is not None:
            _stamped(stores.root, other_key)
        bill, before = account_bill(book), {path: path.read_bytes() for path in survivors}
        exited, said = _verb(monkeypatch, stores, *argv), capsys.readouterr().out
        assert exited == 0, f"over key {other_key}: {said}"
        assert {path: path.read_bytes() for path in survivors} == before, f"over key {other_key}: it wiped a survivor"
        assert not stores.campaigns.campaign_root_dir(hop.campaign_id).exists(), f"over key {other_key}: its run"
        spent = campaign_spend(stores.campaigns.workspace, book, hop.campaign_id)
        assert account_bill(book) == bill and spent, f"over key {other_key}: it moved a billed number"
    fresh = asyncio.run(World(stores, offline, tmp_path).minted())
    assert not campaign_spend(stores.campaigns.workspace, book, fresh.campaign_id), "a new run bills old"
    coupon, granted = stores.grant.load(), book.money().granted
    assert coupon is not None and granted is not None and granted.face == coupon.face, "the coupon's two faces split"
    # Its upload is kept with it, so its rows still read; one removed by hand blocks it, named by its kept file.
    assert dataset_reading(stores, "kept").n_held == 1
    upload.unlink()
    gone = dataset_reading(stores, "kept")
    assert gone.block is StartBlock.UNREADABLE and upload.name in str(gone.refused), gone
