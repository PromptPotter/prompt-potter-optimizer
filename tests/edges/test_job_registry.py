"""What a launch did is its lines in the box log, and a line no fold takes is refused or named
(`promptpotter/application/jobs/registry.py`)."""

import contextlib
import json
import sys
import threading
from pathlib import Path
from typing import Any

import pytest

from edges.factories import box_workspace
from edges.security_world import _held_slot, _producer_died, _promoted, _who
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.config.settings import CODE_REVISION
from promptpotter.domain.job import CampaignLaunch, LaunchMove
from promptpotter.domain.records.box import JobAdopted
from promptpotter.infrastructure.holders import BoxLog, read_box
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import FileUnreadableError, PotterError
from promptpotter.shared.identity import IdentityContext, TenantId, UserId, acting_principal, default_identity

pytestmark = pytest.mark.usefixtures("served_home")


def test_machine_occupancy_reaches_a_stranger_as_a_count_alone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    registry, ada_hop, held = _held_slot(tmp_path)
    seen_by_eve = machine_status(registry, identity=_who("eve-id"))
    assert seen_by_eve.occupied == 1, "occupancy depended on who asked"
    served = seen_by_eve.model_dump_json()
    for named in ("ada-id", ada_hop.campaign_id, ada_hop.cycle_id, held.job_id):
        assert named not in served, "another account's slot was named to a stranger"
    host = IdentityContext(user_id=UserId("host"), tenant_id=TenantId("host"), host=True)
    for reader, why in ((_who("ada-id"), "an account lost its own slot"), (host, "the host lost it")):
        assert [s.job_id for s in machine_status(registry, identity=reader).running] == [held.job_id], why
    monkeypatch.setattr(settings_mod.settings, "MACHINE_STATUS_SCOPE", "all")
    assert machine_status(registry, identity=_who("eve-id")).running, "`all` still hid the slot"


def test_what_a_queued_launch_did_is_its_lines_in_the_box_log_in_order_and_no_file_of_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry, ada_hop, held = _held_slot(tmp_path)
    waiting = registry.request_slot(
        user_id="ada-id",
        principal_id="ada-id",
        workspace=box_workspace(tmp_path),
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    registry.file_ask(waiting.job_id)
    asks = _promoted(monkeypatch)
    registry.release(held.job_id)
    assert asks == [waiting.job_id], "vacuous: the queue's head was not promoted"
    registry.move(waiting.job_id, LaunchMove.ADMIT)
    registry.move(waiting.job_id, LaunchMove.LAND, hop=ada_hop)
    registry.move(waiting.job_id, LaunchMove.START)
    registry.release(waiting.job_id)
    lines = [json.loads(line) for line in (registry.jobs_dir / "box.jsonl").read_text(encoding="utf-8").splitlines()]
    told = [line["event"] for line in lines if line.get("job_id") == waiting.job_id]
    assert told == ["asked", "queued", "claimed", "admitted", "landed", "started", "ended"], told
    assert not list(registry.jobs_dir.rglob("*.json")), "a job kept a file of its own beside the box log"


def test_a_landing_closes_admission_once_no_live_job_runs_other_code_to_all_but_its_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    registry, ada_hop, held = _held_slot(tmp_path)
    waiting = registry.request_slot(
        user_id="ada-id",
        principal_id="ada-id",
        workspace=box_workspace(tmp_path),
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    elsewhere = "f" * 40

    def verdict() -> str:
        """The verb `deploy-linux/update.sh` runs first, as it reads it: its first word."""
        monkeypatch.setattr(sys, "argv", ["promptpotter", "close-admission", elsewhere])
        with contextlib.suppress(SystemExit):
            cli_main.main()
        return capsys.readouterr().out.split()[0]

    assert verdict() == "held", "a live run on other code did not hold the landing open"
    assert registry.landing() is None, "a refused landing closed admission anyway"
    registry.release(held.job_id)
    assert verdict() == "closed" and registry.landing() == elsewhere
    asks = _promoted(monkeypatch)
    registry.file_ask(waiting.job_id)
    registry.promote()
    assert not asks, "a landing let old code start a queued launch"
    with pytest.raises(PotterError, check=lambda e: e.code == "landing"):
        registry.create(
            user_id="ada-id",
            principal_id="ada-id",
            workspace=box_workspace(tmp_path),
            hop=ada_hop,
            holder=CampaignLaunch("ds1", slot="machine"),
        )
    registry.close_for_landing(CODE_REVISION)
    registry.promote()
    assert asks == [waiting.job_id], "the target refused its own launches"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_box_log_line_no_fold_takes_is_named_and_holds_a_slot_while_its_producer_holds(tmp_path: Path) -> None:
    registry = JobRegistry(tmp_path / "jobs", capacity=lambda _live: 2)
    kept = registry.create(
        user_id="u", principal_id="u", workspace=box_workspace(tmp_path),
        hop=None, holder=CampaignLaunch("ds1", slot="machine"),
    )  # fmt: skip
    # Each holds while the producer its line names does: one whose producer is gone holds no slot.
    with (tmp_path / "jobs" / BOX_LOG_FILE).open("ab") as log:
        log.write(json.dumps({"event": "asked", "job_id": "torn", "producer_id": kept.producer_id}).encode() + b"\n")
        log.write(b'{"event": "asked", "job_id": "gone", "producer_id": "1-dead"}\n')
    assert [job.job_id for job in registry.list_running()] == [kept.job_id], "a torn line hid a job"
    who = default_identity()
    dead = registry.create(
        user_id=str(who.user_id), principal_id=acting_principal(who).id, workspace=box_workspace(tmp_path),
        hop=None, holder=CampaignLaunch("ds2", slot="machine"),
    )  # fmt: skip
    _producer_died(registry, dead.job_id)
    served = machine_status(registry, identity=who)
    assert [named.split(":")[0] for named in served.unloadable] == [
        "box log line 2 (job torn)",
        "box log line 3 (job gone)",
    ], "a line the listing left out went unnamed"
    assert served.occupied == 2 and served.busy, "a line no fold takes held no slot, or held one past its producer"
    # Its producer died and nobody released it: when it ended is unknown, never its creation.
    assert [(gone.job_id, gone.released_at) for gone in served.refused] == [(dead.job_id, None)]


def test_the_sweep_ends_a_job_a_line_cannot_be_read_for_once_the_producer_it_names_is_gone(tmp_path: Path) -> None:
    registry = JobRegistry(tmp_path / "jobs", capacity=lambda _live: 2)
    held, job = (
        registry.create(
            user_id="u",
            principal_id="u",
            workspace=box_workspace(tmp_path),
            hop=None,
            holder=CampaignLaunch("ds1", slot="machine"),
        )
        for _ in range(2)
    )
    # A fault holds while the producer its job read under before it does: *held*'s is this process.
    _producer_died(registry, job.job_id)
    with (tmp_path / "jobs" / BOX_LOG_FILE).open("ab") as log:
        for faulted in (held, job):
            log.write(json.dumps({"event": "admitted", "job_id": faulted.job_id}).encode() + b"\n")
    registry.reap_orphans()
    box = read_box(registry.jobs_dir)
    assert not box.jobs[held.job_id].released, "the sweep ended a faulted job its live producer holds"
    assert box.jobs[job.job_id].released and job.job_id in box.refusals, "a faulted job outlived its producer unended"
    assert registry.occupied() == 1 and len(registry.unloadable()) == 2, "a line stopped being named, or held"


def test_two_registries_on_one_jobs_dir_nest_their_gate_in_one_thread(tmp_path: Path) -> None:
    outer, inner = JobRegistry.attach(tmp_path / "jobs"), JobRegistry.attach(tmp_path / "jobs")
    returned = threading.Event()

    def nested() -> None:
        with outer.admission_gate(), inner.admission_gate(), outer.admission_gate():
            returned.set()

    threading.Thread(target=nested, daemon=True).start()
    assert returned.wait(10), "a gate taken inside another registry's on the same jobs dir waited on itself"


def test_a_box_log_line_its_fold_cannot_take_is_refused_at_append_and_never_lands(tmp_path: Path) -> None:
    registry = JobRegistry(tmp_path / "jobs", capacity=lambda _live: 2)
    asked = registry.create(
        user_id="u",
        principal_id="u",
        workspace=box_workspace(tmp_path),
        hop=None,
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    log = BoxLog(registry.jobs_dir)
    before = log.path.read_bytes()
    # One its model refuses (built unvalidated, its producer missing), one naming no asked job.
    unvalidated: dict[str, Any] = {"job_id": asked.job_id, "code_revision": CODE_REVISION}
    for refused in (
        JobAdopted.model_construct(**unvalidated),
        JobAdopted(job_id="unasked", producer_id="1-dead", code_revision=CODE_REVISION),
    ):
        with pytest.raises(ValueError):
            log.append(refused)
        assert log.path.read_bytes() == before, f"{refused!r} reached the box log, its job then read past it"


def test_a_box_log_line_that_is_not_json_refuses_the_box_fold_at_its_offset(tmp_path: Path) -> None:
    # The one refusal rule (`read_model.py::_Feeder`): a schema-invalid line is a counted fault, a non-JSON one blocks.
    registry = JobRegistry(tmp_path / "jobs", capacity=lambda _live: 2)
    registry.create(
        user_id="u",
        principal_id="u",
        workspace=box_workspace(tmp_path),
        hop=None,
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    with (tmp_path / "jobs" / BOX_LOG_FILE).open("ab") as log:
        log.write(b"{torn\n")
    with pytest.raises(FileUnreadableError) as refused:
        read_box(tmp_path / "jobs")
    assert refused.value.code == "box_log_unreadable", "a non-JSON box line read as another file's fault"
    assert refused.value.details["reason"].startswith("line 1:") and "BoxFold" in refused.value.details["reason"], (
        "the refusal named neither the line nor the fold it blocks"
    )
