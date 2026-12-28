"""A landing refuses what it cannot read, writes nothing when refused or dry, and drops only by name
(`promptpotter/application/maintenance/landing.py`)."""

import asyncio
import json
import sys
from pathlib import Path

import pytest
from offline_world import Router
from world import World

from edges.factories import sent_call
from edges.security_world import _stamped
from promptpotter.application.datasets.startability import dataset_reading
from promptpotter.application.maintenance.landing import apply_landing, holding_landing, last_landing, plan_landing
from promptpotter.config.paths import jobs_dir
from promptpotter.domain.dataset_start import StartBlock
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.landed import landed_stamp
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments, write_own_definition
from promptpotter.infrastructure.store.io import append_jsonl, write_jsonl, write_text
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import PotterError
from promptpotter.shared.hashing import ADDRESS_HEX


@pytest.mark.usefixtures("optimizing_memory")
def test_older_code_refuses_to_land_a_root_newer_code_landed_and_drops_nothing(built_stores: Stores) -> None:
    projects_root = built_stores.projects_root
    apply_landing(built_stores.root, plan_landing(built_stores.root))
    landed = last_landing(projects_root)
    assert landed is not None
    # Its stamp reshaped too (a field this code's model refuses): the version is still read.
    newer = {**landed.model_dump(mode="json"), "key": "other", "version": "999.0.0", "added": 1}
    write_text(landed_stamp(jobs_dir(projects_root)), json.dumps(newer))
    # A cache this code cannot read: a landing it ran would drop what the newer code wrote.
    fold = built_stores.archive.path(ArchiveFile.CELLS, "0" * ADDRESS_HEX)
    write_jsonl(fold, [{"config_key": "c", "sp": "s", "sig": [], "graded": []}])
    with pytest.raises(PotterError, match=r"v999\.0\.0 landed it"):
        apply_landing(built_stores.root, plan_landing(built_stores.root))
    assert fold.exists(), "older code dropped a file the newer code landed"


# A landing key no release shipped.
_OTHER_KEY = "0" * 16


def _verb(monkeypatch: pytest.MonkeyPatch, stores: Stores, *argv: str) -> int:
    with monkeypatch.context() as cli:
        cli.setenv("PROMPTPOTTER_HOME", str(stores.projects_root.parent))
        cli.setattr(sys, "argv", ["promptpotter", *argv])
        try:
            cli_main.main()
        except SystemExit as exited:
            return int(exited.code or 0)
    return 0


def _held(root: Path) -> dict[Path, bytes]:
    return {path: path.read_bytes() for path, _st in store_io.iter_files(root) if path.name != store_io.STAMP_FILE}


@pytest.mark.usefixtures("optimizing_memory")
def test_an_old_run_is_set_aside_whole_and_listed_and_the_accounts_own_files_stand_byte_for_byte(
    built_stores: Stores,
    offline: Router,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    stores, book, home = built_stores, built_stores.charges, built_stores.root.home
    book.grant(Budget(usd=5.0), afresh=True)
    upload = stores.tenant_datasets.keep_upload(b"query,truth\nq,t\n", "csv")
    source = {"recipe": "table", "upload": upload.name, "query": "query", "truth": "truth"}
    authored = DefinitionDocuments(
        "kept", source, {"connector": "termnorm"}, {}, "Sort the row.", TaskDecomposition(), {}
    )
    own = write_own_definition(stores.dataset_roots, authored)
    # A data file of its connector's, which no row of the definition set names.
    write_text(own / "rows.csv", "query,truth\nq,t\n")
    world = World(stores, offline, tmp_path)
    stays, old = asyncio.run(world.minted()), asyncio.run(world.minted())
    sent_call(book, ledger := CycleLayout(stores.campaigns.cycle_dir(old)).ledger, 0.25)
    append_jsonl(ledger, {"record_type": "a_kind_this_code_dropped"})
    _stamped(stores.root, _OTHER_KEY)
    # A verb takes the landing hold: its lock file is no write of the root's.
    with holding_landing(stores.projects_root):
        pass
    run_dir = stores.campaigns.campaign_root_dir(old.campaign_id)
    bill, before = account_bill(book), _held(home)
    ran = {path.relative_to(run_dir): raw for path, raw in before.items() if path.is_relative_to(run_dir)}
    kept = {path: raw for path, raw in before.items() if path not in {run_dir / rel for rel in ran}}
    stamp = landed_stamp(jobs_dir(stores.projects_root))

    # A dry landing, one a survivor refuses, the landing, and the landing again.
    assert _verb(monkeypatch, stores, "land-data", "--dry-run") == 0 and _held(home) == before, capsys.readouterr().out
    write_text(stores.users.path, "torn")
    torn = _held(home)
    assert _verb(monkeypatch, stores, "land-data") == 3 and _held(home) == torn, capsys.readouterr().out
    stores.users.path.unlink()
    assert _verb(monkeypatch, stores, "land-data") == 0, capsys.readouterr().out
    after = _held(home)
    assert {path: after.get(path) for path in kept if path != stamp} == {p: kept[p] for p in kept if p != stamp}
    aside = {path: raw for path, raw in after.items() if path not in kept and old.campaign_id in path.parts}
    assert sorted(aside.values()) == sorted(ran.values()), "a file of the old run was dropped or rewritten"
    walk = stores.campaigns.walk_campaigns(lifecycle="all")
    listed = [entry.campaign_id for entry in walk.entries()]
    assert ([c.campaign_id for c in walk.readable], listed) == ([stays.campaign_id], [old.campaign_id])
    assert _verb(monkeypatch, stores, "land-data") == 0 and _held(home).keys() == after.keys(), "it moved more"

    # Its spend stays the account's, whether it is listed or deleted.
    assert _verb(monkeypatch, stores, "delete-campaign", old.campaign_id) == 0, capsys.readouterr().out
    assert not [path for path in aside if path.exists()], "a deleted old run left files"
    assert account_bill(book) == bill and campaign_spend(stores.campaigns.workspace, book, old.campaign_id)
    coupon, granted = stores.grant.load(), book.money().granted
    assert coupon is not None and granted is not None and granted.face == coupon.face, "the coupon's two faces split"
    # Its upload is kept with it, so its rows still read; one removed by hand blocks it, named by its kept file.
    assert dataset_reading(stores, "kept").n_held == 1
    upload.unlink()
    gone = dataset_reading(stores, "kept")
    assert gone.block is StartBlock.UNREADABLE and upload.name in str(gone.refused), gone
