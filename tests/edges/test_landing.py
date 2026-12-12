"""A landing refuses what it cannot read, writes nothing when refused or dry, and drops only by name
(`promptpotter/application/maintenance/landing.py`)."""

import asyncio
import json
import sys
import threading
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import bill_of, cycle_result, filed
from offline_world import Router
from world import World

from edges.factories import archive_row, booked, laid_ledger, sent_call
from edges.security_world import _V091_KEY, _stamped
from promptpotter.application.datasets.startability import dataset_reading
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance import landing as landing_module
from promptpotter.application.maintenance.landing import (
    apply_landing,
    holding_landing,
    land,
    last_landing,
    plan_landing,
)
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import PRODUCERS_DIR, jobs_dir
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.dataset_start import StartBlock
from promptpotter.domain.job import CampaignLaunch, LaunchMove, ScoringPass
from promptpotter.domain.l4.proxies import OuterSampleProxies, inner_cell_facts, inner_cell_report
from promptpotter.domain.records.money import Hold
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import NOTHING_PAID, Budget
from promptpotter.infrastructure import producer_lock
from promptpotter.infrastructure.data_root import LANDING_PROOF_DIR
from promptpotter.infrastructure.landed import landed_stamp, landing_key
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.account_spend import account_bill, campaign_spend
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments, write_own_definition
from promptpotter.infrastructure.store.io import append_jsonl, write_jsonl, write_text
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import NotFoundError, PotterError
from promptpotter.shared.hashing import ADDRESS_HEX
from promptpotter.shared.measurement_context import MeasurementRole


@pytest.mark.usefixtures("optimizing_memory")
def test_a_landing_drops_each_archived_answer_its_one_reader_refuses_by_name_and_keeps_the_rest(
    built_stores: Stores,
) -> None:
    facts = inner_cell_facts(cycle_result([0.4], 0.3, []))
    report = inner_cell_report(facts, OuterSampleProxies(floored=0, held_out_lift=0.05, held_out_lift_se=0.02))
    cell = archive_row("seat", pipeline_data={"cell_report": report})
    [(_key, ref, _cached)] = filed(built_stores.archive, [cell], output_keys={"n": ("answer",)})
    cells = built_stores.archive.cell_path(ref.rpartition(".")[0])
    now = json.loads(cells.read_text(encoding="utf-8"))

    def generation(name: str, **report: Any) -> dict[str, Any]:
        pipeline = {**now["pipeline_data"], "cell_report": {**now["pipeline_data"]["cell_report"]}}
        for key, value in report.items():
            if value is None:
                del pipeline["cell_report"][key]
            else:
                pipeline["cell_report"][key] = value
        return {**now, "answer": f"{ref}{name}", "pipeline_data": pipeline}

    worded = {"stop_reason": "completed", "floor_reason": None, "origin_headroom": 0.1}
    retired = {
        # Each `cell_report.inner` generation this build no longer files, and the field it names.
        "stop_reason": generation("-worded", inner={**now["pipeline_data"]["cell_report"]["inner"], **worded}),
        "run": generation(
            "-addressed", inner={**now["pipeline_data"]["cell_report"]["inner"], "run": {"cycle_id": "c"}}
        ),
        "floored": generation("-unfloored", floored=None),
        "lift_se": generation("-undeclared", lift_se=0.1),
        "source": {**now, "answer": f"{ref}-sourced", "source": "panel"},
        "output_keys": {k: v for k, v in now.items() if k != "output_keys"},
    }
    with cells.open("a", encoding="utf-8") as f:
        f.writelines(json.dumps(row) + "\n" for row in retired.values())
    planned = plan_landing(built_stores.root, reset=False)
    [drops] = planned.rows
    assert drops.path == cells and drops.why.total() == len(retired), (
        f"a landing kept an answer its reader refuses, or dropped one it takes: {drops}"
    )
    for name in retired:
        assert sum(n for why, n in drops.why.items() if name in why) == 1, (
            f"a dropped answer's why does not name {name!r}: {drops.why}"
        )
    applied = apply_landing(built_stores.root, planned)
    assert applied.rows == planned.rows and not applied.caches, "a landing dropped the file whole"
    assert [json.loads(line) for line in cells.read_text().splitlines()] == [now], (
        "a landing dropped an answer this build files, or kept one it refuses"
    )
    assert all(name in applied.tally for name in retired), f"a drop went untallied: {applied.tally}"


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
    fold = built_stores.archive.path(ArchiveFile.SAMPLE_FOLD, "0" * ADDRESS_HEX)
    write_jsonl(fold, [{"config_key": "c", "sp": "s", "sig": [], "graded": []}])
    with pytest.raises(PotterError, match=r"v999\.0\.0 landed it"):
        apply_landing(built_stores.root, plan_landing(built_stores.root, reset=False))
    assert fold.exists(), "older code dropped a file the newer code landed"


def test_an_entry_finding_a_landing_in_flight_says_so_and_waits_it_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "data" / "projects"
    taken, waiting, release = threading.Event(), threading.Event(), threading.Event()
    take = store_io.take_lock

    def spy(path: Path, *, wait_s: float) -> Any:
        if wait_s:
            waiting.set()
        return take(path, wait_s=wait_s)

    def landing_in_flight() -> None:
        with holding_landing(root):
            taken.set()
            release.wait()

    monkeypatch.setattr(landing_module, "take_lock", spy)
    first = threading.Thread(target=landing_in_flight)
    first.start()
    taken.wait()
    entered: list[bool] = []

    def entry() -> None:
        with holding_landing(root):
            entered.append(True)

    second = threading.Thread(target=entry)
    second.start()
    # Bounded only so a hold that refuses instead of waiting fails here, never hangs the suite.
    held_off = waiting.wait(timeout=60)
    release.set()
    first.join()
    second.join()
    assert held_off and entered == [True], "an entry beside a landing in flight never took the hold after it"
    assert capsys.readouterr().err, "an entry waited on a landing in flight unsaid"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_landing_refuses_a_charge_book_whose_settle_another_writer_split(built_stores: Stores) -> None:
    def hold(hold_id: str) -> Hold:
        return Hold(
            hold_id=hold_id, on="account", parent=None, key_source="host", bound=Budget(usd=1.0),
            resource=None, node=None, ledger=None,
        )  # fmt: skip

    book = ChargeBook(built_stores.campaigns.workspace)
    booked(book, hold("whole"), bill_of("whole", 0.1), bill_of("whole", 0.1, part=1))
    assert not plan_landing(built_stores.root, reset=False).refused, "a whole settle refused"
    # Written before one fact landed in one append: another writer's hold between a settle's parts.
    split = (hold("split"), bill_of("split", 0.1), hold("other"), bill_of("split", 0.1, part=1))
    for line in split:
        booked(book, line)
    found = plan_landing(built_stores.root, reset=False)
    assert found.refused and [one.path for one in found.unloadable] == [book.path], "a book that does not fold landed"
    with pytest.raises(PotterError):
        apply_landing(built_stores.root, found)
    # A billed number is never erased unasked: a reset refuses it too, and offers no wipe.
    split_bytes = book.path.read_bytes()
    wiped = land(built_stores.root, reset=True, writes=True)
    assert wiped.refused is not None and book.path in wiped.refused.paths, wiped.said
    assert "--reset" not in (wiped.refusal or "") and book.path.read_bytes() == split_bytes, wiped.refusal


def test_a_landing_that_deletes_a_torn_mint_gives_its_coupon_back_what_it_billed_there(built_stores: Stores) -> None:
    campaigns, book = built_stores.campaigns, built_stores.charges
    hop = CycleHop(campaign_id="c__aaaaaa", cycle_id="x")
    ledger = laid_ledger(campaigns.cycle_dir(hop))
    # A call's hold on the torn campaign's ledger (no manifest: a mint cut short), one off it.
    for hold_id, cost, on in (("in", 0.25, book.held_on(ledger.path)), ("off", 0.5, None)):
        hold = Hold(
            hold_id=hold_id, on="account", parent=None, key_source="host", bound=Budget(usd=1.0),
            resource="optimizer", node="l1_generate", ledger=on,
        )  # fmt: skip
        booked(book, hold, bill_of(hold_id, cost))
    ledger.path.parent.mkdir(parents=True, exist_ok=True)
    ledger.path.write_text('{"record_type": "retired_kind"}\n', encoding="utf-8")
    before = account_bill(book).host.used_usd
    planned = plan_landing(built_stores.root, reset=False)
    unit = campaigns.campaign_root_dir(hop.campaign_id)
    assert [one.unit for one in planned.refunds] == [unit] and planned.torn, planned.said
    _stamped(built_stores.root, STEPS[-1].leaves)  # a step pending: the dry run proves on a clone
    proof = land(built_stores.root, reset=False, writes=False)
    assert proof.on_clone and proof.torn and not any(LANDING_PROOF_DIR in line for line in proof.said), proof.said
    applied = apply_landing(built_stores.root, planned)
    assert account_bill(book).host.used_usd == pytest.approx(before - 0.25), (
        "a landing that deleted a torn mint kept its bills on the account's coupon"
    )
    assert f"refunded {book.account_dir.name} $0.2500" in applied.tally, applied.tally
    again = apply_landing(built_stores.root, plan_landing(built_stores.root, reset=False))
    assert not again.refunds, "a landing refunded a campaign twice"


def test_a_landing_refuses_a_root_no_step_leaves_and_one_a_live_process_holds_writing_nothing(
    built_stores: Stores,
) -> None:
    root = built_stores.root
    producer = jobs_dir(root.projects_root) / PRODUCERS_DIR / "1-deadbeef.lock"
    for key, held, why in (("0000000000000000", False, "a step cannot translate it"), (_V091_KEY, True, "may yet")):
        _stamped(root, key)
        if held:
            producer.parent.mkdir(parents=True, exist_ok=True)
            assert producer_lock.take(producer)
        refusal = land(root, reset=False, writes=True).refusal
        assert refusal is not None and why in refusal, refusal
        stamp = last_landing(root.projects_root)
        assert stamp is not None and stamp.key == key, "a refused walk stamped the root"
    producer_lock.release(producer)


class _Unread(NamedTuple):
    """A tree of run data no reader takes beside one minted campaign: the account's events."""

    stores: Stores
    kept_hop: Any
    events: Path


@pytest.fixture
def unread(built_stores: Stores, offline: Router, tmp_path: Path) -> _Unread:
    campaigns = built_stores.campaigns
    # Minted first: a run lands the data root, which a stray file refuses.
    kept_hop = asyncio.run(World(built_stores, offline, tmp_path).minted())
    user = User(user_id="u", tenant_id="u", created_at="2026-01-01T00:00:00Z")
    UserStore(campaigns.workspace).save(user)
    events = CycleEventLog.workspace_path(campaigns.workspace)
    old = {"record_type": "account_event", "user_id": "u", "timestamp": "2026-01-02T00:00:00Z"}
    append_jsonl(events, old | {"event": "signed_in", "subject": "google", "device": "phone"})
    append_jsonl(events, old | {"event": "request_refused", "subject": "x", "device": None})
    return _Unread(built_stores, kept_hop, events)


@pytest.mark.usefixtures("optimizing_memory")
def test_a_file_no_row_names_refuses_a_landing_asked_to_reset_or_not_and_it_writes_nothing(unread: _Unread) -> None:
    stores, events = unread.stores, unread.events
    stray = stores.projects_root.parent / "stray.json"
    fold = stores.archive.path(ArchiveFile.SAMPLE_FOLD, "0" * ADDRESS_HEX)
    users = UserStore(stores.campaigns.workspace)
    lay = {
        stray: "{}",
        events: events.read_text(encoding="utf-8"),
        fold: '{"config_key": "c", "sp": "s", "sig": [], "graded": []}\n',
    }
    # Each row: the files laid beside the minted campaign and its user, whether it resets, the files its plan
    # refuses (unnamed by any row, then no reader takes: neither, and it lands), and the caches this build cannot
    # read it drops unasked.
    rows: tuple[tuple[str, tuple[Path, ...], bool, list[Path], list[Path], list[Path]], ...] = (
        ("a stray file", (stray, events), False, [stray], [events], []),
        ("a stray file, reset", (stray, events), True, [stray], [], []),
        ("run data no reader takes", (events,), False, [], [events], []),
        ("a stray file beside a cache this build cannot read", (stray, fold), False, [stray], [], [fold]),
        ("a cache this build cannot read", (fold,), False, [], [], [fold]),
    )
    for name, laid, reset, unknown, unloadable, drops in rows:
        for path in lay:
            path.unlink(missing_ok=True)
        for path in laid:
            write_text(path, lay[path])
        user, plan = users.load(), plan_landing(stores.root, reset=reset)
        found = (list(plan.unknown), [one.path for one in plan.unloadable], [one.path for one in plan.rows])
        assert found == (unknown, unloadable, drops), f"{name}: planned {found}"
        assert bool(plan.refused) is bool(unknown or unloadable) and (plan.reset is not None) is reset, name
        if plan.refused:
            with pytest.raises(PotterError):
                apply_landing(stores.root, plan)
            assert all(path.is_file() for path in laid), f"{name}: a refused landing dropped a file"
            continue
        apply_landing(stores.root, plan)
        stamp = last_landing(stores.projects_root)
        assert not fold.exists() and [str(fold) in line for line in plan.said] == [True], f"{name}: {plan.said}"
        assert stamp is not None and stamp.said == plan.said, f"{name}: the stamp lost what the landing dropped"
        assert stamp.key == landing_key() and users.load() == user, f"{name}: no shipped key, or a survivor dropped"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_landing_proves_its_steps_on_a_clone_so_a_refused_or_dry_one_writes_nothing(
    unread: _Unread, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # A step pending, which drops a cycle's fork cut (a write, stamped where it lands); then the account's events,
    # which no step translates, refuse the proof.
    root, events = unread.stores.root, unread.events
    ledger = laid_ledger(unread.stores.campaigns.cycle_dir(unread.kept_hop)).path
    append_jsonl(ledger, {"record_type": "decision", "kind": "fork_cut"})
    stamp, unread_events = landed_stamp(jobs_dir(root.projects_root)), events.read_bytes()
    # Each row: its door (`land`'s writes, or a verb's argv), the key its root was landed at (None: never), whether
    # the account's events lie in it, and what the door says it proved. A verb's entry lands no root either: the
    # deploy's no-write check (`deploy-linux/update.sh`), whose old API still serves the root.
    rows = (
        ("a dry landing", False, "4c5723430cdfc331", True, "1 decision line(s) dropped"),
        ("a landing", True, "4c5723430cdfc331", True, "1 decision line(s) dropped"),
        ("land-data --dry-run at a root older code landed", ("land-data", "--dry-run"), "4c5723430cdfc331", False,
         "would land"),
        ("reset --dry-run over a root never landed", ("reset", "--all-tenants", "--dry-run"), None, True,
         "reset --dry-run"),
    )  # fmt: skip
    with holding_landing(root.projects_root):  # a verb takes the landing hold: its lock file is no write of the root's
        pass
    for name, door, key, with_events, says in rows:
        stamp.unlink(missing_ok=True)
        if key is not None:
            _stamped(root, key)
        events.unlink(missing_ok=True)
        if with_events:
            events.write_bytes(unread_events)
        before = {path: path.read_bytes() for path, _st in store_io.iter_files(root.home)}
        if isinstance(door, bool):
            proof = land(root, reset=False, writes=door)
            named = [one.path for one in proof.unloadable]
            assert proof.refused and proof.on_clone and named == [events], f"{name}: {proof.said}"
            assert all(path.is_file() for path in proof.refused.paths), f"{name}: a proof named a path that is gone"
            said = proof.migrated[0]
        else:
            exited, said = _verb(monkeypatch, unread.stores, *door), capsys.readouterr().out
            assert exited == 0, f"{name}: exited {exited}: {said}"
        assert says in said, f"{name}: vacuous, it said {said!r}"
        after = {path: path.read_bytes() for path, _st in store_io.iter_files(root.home)}
        assert after == before, f"{name}: a landing refused or dry wrote the root"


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
def test_a_wipe_at_each_door_keeps_the_accounts_charges_coupon_and_own_dataset_byte_for_byte(
    built_stores: Stores,
    offline: Router,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    stores, book = built_stores, built_stores.charges
    book.grant(Budget(usd=5.0), afresh=True, opened_at="2026-12-11T00:00:00Z")
    upload = stores.tenant_datasets.keep_upload(b"query,truth\nq,t\n", "csv")
    source = {"recipe": "table", "upload": upload.name, "query": "query", "truth": "truth"}
    authored = DefinitionDocuments(
        "kept", source, {"connector": "termnorm"}, {}, "Sort the row.", TaskDecomposition(), {}
    )
    own = write_own_definition(stores, authored)
    # A data file of its connector's, which no row of the definition set names.
    write_text(own / "rows.csv", "query,truth\nq,t\n")
    survivors = [book.path, stores.grant.path, upload, *sorted(own.iterdir())]
    asyncio.run(World(stores, offline, tmp_path).minted())
    planned = land(stores.root, reset=True, writes=False)
    assert planned.reset is not None and planned.reset.drops, "vacuous: the dry run plans no wipe"
    assert not {drop.path for drop in planned.reset.drops} & set(survivors), "a dry run plans a survivor's wipe"
    # Each row: its door, a step pending over the root (it refuses, naming the landing that resets: 3), and its exit.
    for argv, pending, exit_code in (
        (("reset", "--all-tenants", "--yes"), "4c5723430cdfc331", 3),
        (("reset", "--yes"), None, 0),
        (("reset", "--all-tenants", "--yes"), None, 0),
        (("land-data", "--reset"), None, 0),
    ):
        hop = asyncio.run(World(stores, offline, tmp_path).minted())
        sent_call(book, CycleLayout(stores.campaigns.cycle_dir(hop)).ledger, 0.25)
        if pending is not None:
            _stamped(stores.root, pending)
        home = {path: path.read_bytes() for path, _st in store_io.iter_files(stores.root.home)}
        bill, before = account_bill(book), {path: path.read_bytes() for path in survivors}
        exited, said = _verb(monkeypatch, stores, *argv), capsys.readouterr().out
        assert exited == exit_code and ("land-data --reset" in said or not exit_code), f"{argv}: {said}"
        assert {path: path.read_bytes() for path in survivors} == before, f"{argv} wiped a survivor"
        if exit_code:
            assert {path: path.read_bytes() for path, _st in store_io.iter_files(stores.root.home)} == home, argv
            landed_stamp(jobs_dir(stores.projects_root)).unlink()  # the step pending lifted: never landed again
        assert stores.campaigns.campaign_root_dir(hop.campaign_id).exists() is bool(exit_code), f"{argv}: its run"
        spent = campaign_spend(stores.campaigns.workspace, book, hop.campaign_id)
        assert account_bill(book) == bill and spent != NOTHING_PAID, f"{argv} moved a billed number"
    fresh = asyncio.run(World(stores, offline, tmp_path).minted())
    assert campaign_spend(stores.campaigns.workspace, book, fresh.campaign_id) == NOTHING_PAID, "a new run bills old"
    coupon, granted = stores.grant.load(), book.money().granted
    assert coupon is not None and granted is not None and granted.face == coupon.face, "the coupon's two faces split"
    # Its upload is kept with it, so its rows still read; one removed by hand blocks it, named by its kept file.
    assert dataset_reading(stores, "kept").n_held == 1
    upload.unlink()
    gone = dataset_reading(stores, "kept")
    assert gone.block is StartBlock.UNREADABLE and upload.name in str(gone.refused), gone


@pytest.mark.usefixtures("optimizing_memory", "offline")
def test_a_mint_torn_before_its_manifest_goes_as_a_delete_takes_a_campaign_its_spend_banked(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    # Listed by no verb, it holds what its draft billed; it never goes while the job minting it
    # names it.
    campaigns = built_stores.campaigns
    kept_hop = asyncio.run(World(built_stores, offline, tmp_path).minted())
    torn_hop = CycleHop(campaign_id="c__bbbbbb", cycle_id="y")
    torn = laid_ledger(campaigns.cycle_dir(torn_hop))
    torn.append(sent_call(built_stores.charges, torn.path, 0.25))
    torn_dir = campaigns.campaign_root_dir(torn_hop.campaign_id)
    assert campaigns.iter_campaign_dirs() == [campaigns.campaign_root_dir(kept_hop.campaign_id)]
    # A mint's job names its cycle before the mint writes any of it.
    holders = JobRegistry(built_stores.jobs_dir, capacity=lambda _live: 1)
    (holding,) = request_jobs(
        stores=built_stores, job_registry=holders, holder=CampaignLaunch("ds1", slot="machine"), hop=None
    ).jobs
    holders.move(holding.job_id, LaunchMove.ADMIT)
    holders.move(holding.job_id, LaunchMove.LAND, hop=torn_hop)
    minting = plan_landing(built_stores.root, reset=False)
    assert minting.refused and not minting.torn, "a landing took a mint a held run may finish"
    assert [one.path for one in minting.unloadable] == [torn_dir]
    holders.release(holding.job_id)
    spent = campaign_spend(campaigns.workspace, built_stores.charges, torn_hop.campaign_id)
    assert spent != NOTHING_PAID
    # A real mint torn before its manifest, whose manifest then lands as the mint writes it.
    late_hop = asyncio.run(World(built_stores, offline, tmp_path).minted())
    late_dir = campaigns.campaign_root_dir(late_hop.campaign_id)
    manifest = late_dir / "campaign.json"
    late = manifest.read_bytes()
    manifest.unlink()
    cleared = plan_landing(built_stores.root, reset=False)
    assert [one.path for one in cleared.torn] == [torn_dir, late_dir], "a torn mint was unlisted"
    # No run or pass takes a torn mint: every door reads its campaign first.
    with pytest.raises(NotFoundError):
        request_jobs(stores=built_stores, job_registry=holders, holder=ScoringPass(MeasurementRole.BENCH), hop=torn_hop)
    # A mint that wrote its manifest past the plan's scan is no torn one, whoever holds it now:
    # the act asks again, keeps it, says so, and the next entry lands again.
    manifest.write_bytes(late)
    applied = apply_landing(built_stores.root, cleared)
    unlanded = last_landing(built_stores.projects_root)
    assert late_dir.is_dir() and [one.path for one in applied.kept] == [late_dir], (
        f"a mint that wrote its manifest since the plan was deleted: {applied.said}"
    )
    assert unlanded is not None and unlanded.key is None and unlanded.said == applied.said
    assert (
        not torn_dir.exists()
        and campaign_spend(campaigns.workspace, built_stores.charges, torn_hop.campaign_id) == spent
    ), "a torn mint was kept, or its spend left the account's bill with it"
