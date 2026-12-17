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
from promptpotter.infrastructure.store.io import append_jsonl, write_json, write_jsonl, write_text
from promptpotter.infrastructure.store.layout import CycleLayout, tenant_workspace
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import NotFoundError, PotterError
from promptpotter.shared.hashing import ADDRESS_HEX
from promptpotter.shared.measurement_context import MeasurementRole


@pytest.mark.usefixtures("optimizing_memory")
def test_a_landing_drops_a_cache_this_build_cannot_read_unasked_and_a_file_no_row_names_refuses_it(
    built_stores: Stores,
) -> None:
    campaigns, data_root = built_stores.campaigns, built_stores.projects_root.parent
    user = User(user_id="u", tenant_id="u", created_at="2026-01-01T00:00:00Z")
    UserStore(campaigns.workspace).save(user)
    fold = built_stores.archive.path(ArchiveFile.SAMPLE_FOLD, "0" * ADDRESS_HEX)
    write_jsonl(fold, [{"config_key": "c", "sp": "s", "sig": [], "graded": []}])
    stray = data_root / "stray.json"
    write_json(stray, {})
    found = plan_landing(built_stores.root, reset=False)
    assert list(found.unknown) == [stray] and found.refused, "a file no row names was landed"
    assert [one.path for one in found.rows] == [fold], "a cache this build cannot read was kept"
    stray.unlink()
    cache_only = plan_landing(built_stores.root, reset=False)
    assert not cache_only.refused, "a cache that does not load refused a landing"
    apply_landing(built_stores.root, cache_only)
    assert not fold.exists(), "a landing kept a cache this build cannot read"
    stamp = last_landing(built_stores.projects_root)
    dropped = cache_only.said
    assert [str(fold) in line for line in dropped] == [True], f"a cache dropped unsaid: {dropped}"
    assert stamp is not None and stamp.said == dropped, "the stamp lost what the landing dropped"
    assert stamp.key == landing_key(), "the stamp names no shipped key"
    assert UserStore(campaigns.workspace).load() == user, "a landing dropped a survivor"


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


@pytest.mark.usefixtures("optimizing_memory")
def test_a_dry_run_landing_at_a_root_older_code_landed_writes_nothing(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The deploy's no-write check (`deploy-linux/update.sh`): the old API still serves the root and
    # a roll-back puts the old code back on it, so the new code's dry run may not land it at entry,
    # nor walk the step it proves on a clone.
    projects_root = built_stores.projects_root
    apply_landing(built_stores.root, plan_landing(built_stores.root, reset=False))
    landed = last_landing(projects_root)
    assert landed is not None
    older = {**landed.model_dump(mode="json"), "key": STEPS[-1].leaves, "version": "0.0.1"}
    write_text(landed_stamp(jobs_dir(projects_root)), json.dumps(older))
    fold = built_stores.archive.path(ArchiveFile.SAMPLE_FOLD, "0" * ADDRESS_HEX)
    write_jsonl(fold, [{"config_key": "c", "sp": "s", "sig": [], "graded": []}])
    with monkeypatch.context() as cli:
        cli.setenv("PROMPTPOTTER_HOME", str(projects_root.parent))
        cli.setattr(sys, "argv", ["promptpotter", "land-data", "--dry-run"])
        cli_main.main()
    assert "would land" in capsys.readouterr().out, "vacuous: the dry run proved no step"
    after = last_landing(projects_root)
    assert after is not None and after.key == STEPS[-1].leaves, "a dry run landed the root or walked its step"
    assert fold.exists(), "a dry run dropped a cache this build cannot read"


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


@pytest.mark.usefixtures("optimizing_memory")
def test_a_step_pending_proof_reads_each_jobs_reach_on_its_clone_and_refuses_inside_it_writing_nothing(
    built_stores: Stores,
) -> None:
    # A job files its workspace under the home, so the clone its steps are proven on reads its reach: one queued in
    # another account's workspace lets the proof take this account's torn mint, one queued in this account's keeps it.
    root, campaigns = built_stores.root, built_stores.campaigns
    torn = laid_ledger(campaigns.cycle_dir(CycleHop(campaign_id="c__bbbbbb", cycle_id="y")))
    torn.append(sent_call(built_stores.charges, torn.path, 0.25))
    torn_dir = campaigns.campaign_root_dir("c__bbbbbb")
    machine = JobRegistry(built_stores.jobs_dir, capacity=lambda _live: 0)
    for workspace, reaches in ((tenant_workspace(root.projects_root, "bob"), False), (campaigns.workspace, True)):
        # Asked by the code that wrote the root, which admits nothing once the root reads as another key's.
        _stamped(root, landing_key())
        waiting = machine.request_slot(
            user_id="u", principal_id="u", workspace=workspace, holder=CampaignLaunch("ds1", slot="machine")
        )
        machine.file_ask(waiting.job_id)
        _stamped(root, STEPS[-1].leaves)
        assert [job.job_id for job in machine.list_queued()] == [waiting.job_id], "guard: the job waits queued"
        for writes in (False, True) if reaches else (False,):
            proof = land(root, reset=False, writes=writes)
            minting = [one.path for one in proof.unloadable if waiting.job_id in one.why]
            assert (proof.refused is not None, minting) == (reaches, [torn_dir] if reaches else []), proof.said
            assert reaches or [one.path for one in proof.torn] == [torn_dir], "a job out of reach kept a torn mint"
            stamp = last_landing(root.projects_root)
            assert stamp is not None and stamp.key == STEPS[-1].leaves, f"a proof stamped the root (writes={writes})"
        machine.release(waiting.job_id)
    assert torn_dir.is_dir(), "a dry run, or a refused landing, took the torn mint"
    # A root its steps walked, the proof's writes still owed (a crash between them), lands again at its next entry.
    landing_module.walk_steps(root, (STEPS[-1],))
    walked = last_landing(root.projects_root)
    assert walked is not None and walked.key is None, "a walked root read as landed before its proof's writes"
    landed = land(root, reset=False, writes=True)
    stamp = last_landing(root.projects_root)
    assert landed.refused is None and stamp is not None and stamp.key == landing_key(), landed.said


def test_a_landings_plan_refunding_a_long_charge_book_writes_nothing(built_stores: Stores) -> None:
    # A dry run is a plan (KERN): a book past CHECKPOINT_EVERY_LINES once pickled its fold at the read.
    campaigns, book = built_stores.campaigns, built_stores.charges
    hop = CycleHop(campaign_id="c__aaaaaa", cycle_id="x")
    ledger = laid_ledger(campaigns.cycle_dir(hop))
    on = {"in": book.held_on(ledger.path), **{f"o{n}": None for n in range(500)}}
    booked(
        book,
        *(
            Hold(hold_id=hold_id, on="account", parent=None, key_source="host",
                 bound=Budget(usd=1.0), resource="optimizer", node="l1_generate", ledger=at)
            for hold_id, at in on.items()
        ),
        bill_of("in", 0.25),
    )  # fmt: skip
    ledger.path.parent.mkdir(parents=True, exist_ok=True)
    ledger.path.write_text('{"record_type": "retired_kind"}\n', encoding="utf-8")
    home = built_stores.root.home
    before = sorted(path for path, _st in store_io.iter_files(home))
    planned = plan_landing(built_stores.root, reset=False)
    assert [one.unit for one in planned.refunds] == [campaigns.campaign_root_dir(hop.campaign_id)]
    assert sorted(path for path, _st in store_io.iter_files(home)) == before, (
        "a landing's plan wrote under the data root it planned"
    )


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
    stores = unread.stores
    stray = stores.projects_root.parent / "stray.json"
    write_json(stray, {})
    for reset in (False, True):
        refused = plan_landing(stores.root, reset=reset)
        assert refused.refused and list(refused.unknown) == [stray], "a file no row names landed"
        with pytest.raises(PotterError):
            apply_landing(stores.root, refused)
    assert refused.reset is not None
    assert unread.events.is_file(), "a refused landing dropped run data"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_landing_refuses_run_data_no_reader_takes_and_drops_none_of_it(unread: _Unread) -> None:
    root = unread.stores.root
    refused = plan_landing(root, reset=False)
    assert refused.refused and [one.path for one in refused.unloadable] == [unread.events], refused.said
    with pytest.raises(PotterError):
        apply_landing(root, refused)
    assert unread.events.is_file(), "a landing dropped run data unasked"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_landing_proves_its_steps_on_a_clone_so_a_refused_or_dry_one_writes_nothing(unread: _Unread) -> None:
    # A step pending, which drops a cycle's fork cut (a write, stamped where it lands); then the account's events,
    # which no step translates, refuse the proof.
    root = unread.stores.root
    _stamped(root, "4c5723430cdfc331")
    ledger = laid_ledger(unread.stores.campaigns.cycle_dir(unread.kept_hop)).path
    append_jsonl(ledger, {"record_type": "decision", "kind": "fork_cut"})
    before = {path: path.read_bytes() for path, _st in store_io.iter_files(root.home)}
    for writes in (False, True):
        proof = land(root, reset=False, writes=writes)
        named = [one.path for one in proof.unloadable]
        assert proof.refused and proof.on_clone and named == [unread.events], proof.said
        assert all(path.is_file() for path in proof.refused.paths), "a proof named a path that is gone"
        assert "1 decision line(s) dropped" in proof.migrated[0], proof.migrated
        after = {path: path.read_bytes() for path, _st in store_io.iter_files(root.home)}
        assert after == before, f"a landing its clone refused wrote the root (writes={writes})"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_proof_whose_clone_will_not_go_still_answers_its_refusal(
    unread: _Unread, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = unread.stores.root
    _stamped(root, "4c5723430cdfc331")
    remove = store_io.rmtree_robust

    def stuck(path: Path) -> None:
        if path.exists():
            raise PermissionError(13, "held", str(path))
        remove(path)

    with monkeypatch.context() as held:
        held.setattr(landing_module, "rmtree_robust", stuck)
        proof = land(root, reset=False, writes=False)
        # Its next entry says the clone it finds standing, as a refusal, never a raise.
        standing = land(root, reset=False, writes=False).refused
    assert proof.refused is not None and [one.path for one in proof.unloadable] == [unread.events], proof.said
    assert standing is not None and standing.paths == (root.home / LANDING_PROOF_DIR,), standing
    remove(root.home / LANDING_PROOF_DIR)


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows refuses to delete a read-only file")
@pytest.mark.usefixtures("optimizing_memory")
def test_a_dry_run_proof_leaves_a_read_only_files_mode_on_the_root(unread: _Unread) -> None:
    root = unread.stores.root
    _stamped(root, "4c5723430cdfc331")
    unread.events.chmod(0o444)
    mode = unread.events.stat().st_mode
    land(root, reset=False, writes=False)
    assert unread.events.stat().st_mode == mode, "a proof's clone moved a root file's mode"
    unread.events.chmod(0o644)


def _unstepped(unread: _Unread) -> Path:
    """A step pending over the root, and a cycle's ledger it cannot read (a line no JSON parser takes)."""
    _stamped(unread.stores.root, "4c5723430cdfc331")
    ledger = laid_ledger(unread.stores.campaigns.cycle_dir(unread.kept_hop)).path
    with ledger.open("a", encoding="utf-8") as torn:
        torn.write("{torn\n")
    return ledger


@pytest.mark.usefixtures("optimizing_memory")
def test_a_reset_landing_drops_run_data_no_step_can_read_and_names_it_where_it_lies(unread: _Unread) -> None:
    root, ledger = unread.stores.root, _unstepped(unread)
    refused = land(root, reset=False, writes=True)
    assert refused.refusal is not None and "a step cannot translate it" in refused.refusal, refused.said
    for writes in (False, True):
        landing = land(root, reset=True, writes=writes)
        assert landing.refused is None, landing.refusal
        assert landing.reset is not None and ledger in {drop.path for drop in landing.reset.drops}, landing.said
        assert ledger.exists() is not writes, f"the reset's drop (writes={writes})"
    stamp = last_landing(root.projects_root)
    assert stamp is not None and stamp.key == landing_key(), "a reset landing left its root unlanded"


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
    for argv in (("reset", "--yes"), ("reset", "--all-tenants", "--yes"), ("land-data", "--reset")):
        hop = asyncio.run(World(stores, offline, tmp_path).minted())
        sent_call(book, CycleLayout(stores.campaigns.cycle_dir(hop)).ledger, 0.25)
        bill, before = account_bill(book), {path: path.read_bytes() for path in survivors}
        assert _verb(monkeypatch, stores, *argv) == 0, capsys.readouterr()
        assert {path: path.read_bytes() for path in survivors} == before, f"{argv} wiped a survivor"
        assert not stores.campaigns.campaign_root_dir(hop.campaign_id).exists(), f"{argv} kept a run"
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


@pytest.mark.usefixtures("optimizing_memory")
def test_a_reset_dry_run_over_a_root_never_landed_plans_the_run_data_it_cannot_load(
    unread: _Unread, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stores = unread.stores
    assert last_landing(stores.projects_root) is None, "guard: a mint lands no root"
    exited = _verb(monkeypatch, stores, "reset", "--all-tenants", "--dry-run")
    said = capsys.readouterr()
    assert exited == 0 and "reset --dry-run" in said.out, said
    assert unread.events.is_file() and last_landing(stores.projects_root) is None, "a dry run wrote the root"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_reset_with_a_step_pending_refuses_naming_the_landing_that_resets_and_drops_nothing(
    built_stores: Stores,
    offline: Router,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    hop = asyncio.run(World(built_stores, offline, tmp_path).minted())
    _stamped(built_stores.root, "4c5723430cdfc331")
    home = built_stores.root.home
    before = {path: path.read_bytes() for path, _st in store_io.iter_files(home)}
    exited = _verb(monkeypatch, built_stores, "reset", "--all-tenants", "--yes")
    said = capsys.readouterr()
    assert exited == 3 and "land-data --reset" in said.out, said
    assert {path: path.read_bytes() for path, _st in store_io.iter_files(home)} == before, "a refused reset wrote"
    # Landed, it resets: its act waits on the admission gate off the loop.
    assert land(built_stores.root, reset=False, writes=True).refused is None
    assert _verb(monkeypatch, built_stores, "reset", "--all-tenants", "--yes") == 0, capsys.readouterr()
    assert not built_stores.campaigns.campaign_root_dir(hop.campaign_id).exists(), "a reset kept a campaign's run data"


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
