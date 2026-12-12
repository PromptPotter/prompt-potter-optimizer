"""What a launch did is its lines in the box log, and a line no fold takes is refused or named
(`promptpotter/application/jobs/registry.py`)."""

import contextlib
import io
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root

from edges.factories import box_workspace
from edges.security_world import _held_slot, _producer_died, _promoted, _who
from promptpotter.application.jobs.interlock import ADMISSION_CLOSED_WORDS, AdmissionClosed, deploy_lock
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.config.paths import BOX_LOG_FILE, PRODUCERS_DIR
from promptpotter.config.settings import APP_VERSION
from promptpotter.domain.job import CampaignLaunch, Job, LaunchMove, Slot
from promptpotter.domain.records.box import JobAdopted
from promptpotter.infrastructure.holders import BoxLog, read_box
from promptpotter.infrastructure.landed import landed_stamp, landing_key
from promptpotter.infrastructure.store.io import held_lock
from promptpotter.presentation.cli import main as cli_main
from promptpotter.shared.errors import FileUnreadableError, PotterError
from promptpotter.shared.identity import IdentityContext, TenantId, UserId, acting_principal, default_identity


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


def _deploy_wait(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], key_file: dict[str, Any]) -> str:
    """The verb `deploy-linux/update.sh` asks, the target's key file on its stdin, as the script reads it."""
    monkeypatch.setattr(sys, "argv", ["promptpotter", "deploy-wait"])
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(key_file).encode())))
    with contextlib.suppress(SystemExit):
        cli_main.main()
    return capsys.readouterr().out


def _launch(registry: JobRegistry, tmp_path: Path, slot: Slot = "machine") -> Job:
    return registry.create(
        user_id="ada-id", principal_id="ada-id", workspace=box_workspace(tmp_path),
        hop=None, holder=CampaignLaunch("ds1", slot=slot),
    )  # fmt: skip


def _refused(registry: JobRegistry, tmp_path: Path, closed: AdmissionClosed, slot: Slot = "machine") -> None:
    with pytest.raises(PotterError, check=lambda e: e.code == "landing") as refused:
        _launch(registry, tmp_path, slot)
    assert ADMISSION_CLOSED_WORDS[closed][1].capitalize() in str(refused.value), str(refused.value)


def test_a_deploy_waits_on_a_live_run_only_where_its_key_moves(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    registry, _hop, held = _held_slot(tmp_path)
    # A later release's key file may hold more than its key: the running code reads the key alone.
    said = _deploy_wait(monkeypatch, capsys, {"key": landing_key(), "kinds": {}, "a later field": 1})
    assert said.split() == ["clear", str(deploy_lock(registry.jobs_dir))], said
    registry.release(held.job_id)
    assert _launch(registry, tmp_path).job_id, "a deploy moving no shape closed the launch door"
    said = _deploy_wait(monkeypatch, capsys, {"key": "0" * 16})
    assert said.startswith("held ") and "ds1" in said, f"a landing to another key did not wait on the run: {said}"


def test_a_deploy_lock_closes_machine_launches_until_its_holder_dies_and_writes_no_line(tmp_path: Path) -> None:
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 2)
    lock, box = deploy_lock(registry.jobs_dir), registry.jobs_dir / BOX_LOG_FILE
    lock.parent.mkdir(parents=True, exist_ok=True)
    # The script's primitive in a child of its own: `fcntl.flock` on POSIX (`take_lock`'s), `msvcrt` on Windows.
    take = f"from promptpotter.infrastructure.store.io import take_lock; t = take_lock(__import__('pathlib').Path({str(lock)!r}), wait_s=0)"
    child = subprocess.Popen([sys.executable, "-c", f"{take}; print(t is not None, flush=True); input()"],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)  # fmt: skip
    assert child.stdout is not None and child.stdout.readline().strip() == "True", "the child took no lock"
    before = box.read_bytes() if box.exists() else b""
    _refused(registry, tmp_path, AdmissionClosed.DEPLOY)
    child.kill()
    child.wait()
    if sys.platform == "win32":
        # Windows releases a killed process's lock late (`tests/CLAUDE.md` § The world): wait on it.
        held_lock(lock, wait_s=math.inf).release()
    assert (box.read_bytes() if box.exists() else b"") == before, "a refused launch wrote a box line"
    assert registry.admission_closed() is None and _launch(registry, tmp_path).job_id


@pytest.mark.skipif(shutil.which("flock") is None, reason="`flock(1)`, the deploy script's own, is util-linux's")
def test_a_deploy_lock_held_by_flock_1_holds_while_a_child_keeps_its_descriptor_and_a_second_taker_gives_up(
    tmp_path: Path,
) -> None:
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 2)
    lock = deploy_lock(registry.jobs_dir)
    lock.parent.mkdir(parents=True, exist_ok=True)
    # As `update.sh` leaves a killed deploy: its `uv sync` child still holding the descriptor it inherited.
    script = subprocess.Popen(["flock", str(lock), "sh", "-c", "echo $$; exec sleep 600"], stdout=subprocess.PIPE)
    assert script.stdout is not None
    child = int(script.stdout.readline())
    script.kill()
    script.wait()
    _refused(registry, tmp_path, AdmissionClosed.DEPLOY)
    taker = subprocess.run(["flock", "-w", "0.1", str(lock), "true"], check=False)
    assert taker.returncode == 1 and registry.admission_closed() is AdmissionClosed.DEPLOY, "a second deploy took it"
    os.kill(child, signal.SIGTERM)
    # The child held the pipe's last write end: its end is the lock's.
    assert script.stdout.read() == b""
    assert registry.admission_closed() is None and _launch(registry, tmp_path).job_id


def test_under_a_held_deploy_lock_a_runs_own_ask_is_admitted_and_the_queue_waits_for_the_sweep(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry, _hop, held = _held_slot(tmp_path)
    waiting = registry.request_slot(
        user_id="ada-id", principal_id="ada-id", workspace=box_workspace(tmp_path),
        holder=CampaignLaunch("ds1", slot="machine"),
    )  # fmt: skip
    registry.file_ask(waiting.job_id)
    asks = _promoted(monkeypatch)
    deploy = held_lock(deploy_lock(registry.jobs_dir), wait_s=0)
    assert _launch(registry, tmp_path, "spawner").job_id, "a live run's inner ask was refused under a deploy"
    registry.release(held.job_id)
    assert not asks, "the queue's head was claimed under a deploy"
    # The deploy killed: no line reopens the queue, so its launch reads queued and the sweep starts it.
    deploy.release()
    seen = machine_status(registry, identity=_who("ada-id"))
    assert [one.job_id for one in seen.queue] == [waiting.job_id] and not seen.refused, seen
    registry.reap_orphans()
    assert asks == [waiting.job_id], "the sweep did not start the launch a deploy held"


def test_a_process_refuses_every_ask_once_the_root_lands_another_key_and_a_keyless_or_missing_stamp_admits(
    tmp_path: Path,
) -> None:
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 2)
    stamp = landed_stamp(registry.jobs_dir)
    stamp.parent.mkdir(parents=True, exist_ok=True)
    for key in ("0" * 16, landing_key()[::-1]):
        stamp.write_text(json.dumps({"key": key, "version": APP_VERSION, "at": "t", "said": []}), encoding="utf-8")
        for slot in ("machine", "spawner", "host"):
            _refused(registry, tmp_path, AdmissionClosed.OTHER_KEY, slot)
    # A deploy in flight does not admit what the stamp refuses: a run's own ask included.
    deploy = held_lock(deploy_lock(registry.jobs_dir), wait_s=0)
    _refused(registry, tmp_path, AdmissionClosed.OTHER_KEY, "spawner")
    deploy.release()
    assert not (registry.jobs_dir / PRODUCERS_DIR).exists(), "a refused ask minted a producer token"
    stamp.write_text(json.dumps({"key": None, "version": APP_VERSION, "at": "t", "said": []}), encoding="utf-8")
    assert _launch(registry, tmp_path).job_id, "a stamp naming no key closed admission"
    stamp.unlink()
    assert _launch(registry, tmp_path).job_id, "a root never landed closed admission"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_box_log_line_no_fold_takes_is_named_and_holds_a_slot_while_its_producer_holds(tmp_path: Path) -> None:
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 2)
    kept = registry.create(
        user_id="u", principal_id="u", workspace=box_workspace(tmp_path),
        hop=None, holder=CampaignLaunch("ds1", slot="machine"),
    )  # fmt: skip
    # Each holds while the producer its line names does: one whose producer is gone holds no slot.
    with (registry.jobs_dir / BOX_LOG_FILE).open("ab") as log:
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
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 2)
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
    unvalidated: dict[str, Any] = {"job_id": asked.job_id}
    for refused in (JobAdopted.model_construct(**unvalidated), JobAdopted(job_id="unasked", producer_id="1-dead")):
        with pytest.raises(ValueError):
            log.append(refused)
        assert log.path.read_bytes() == before, f"{refused!r} reached the box log, its job then read past it"


def test_a_box_log_line_that_is_not_json_refuses_the_box_fold_at_its_offset(tmp_path: Path) -> None:
    # The one refusal rule (`read_model.py::_Feeder`): a schema-invalid line is a counted fault, a non-JSON one blocks.
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 2)
    registry.create(
        user_id="u",
        principal_id="u",
        workspace=box_workspace(tmp_path),
        hop=None,
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    with (registry.jobs_dir / BOX_LOG_FILE).open("ab") as log:
        log.write(b"{torn\n")
    with pytest.raises(FileUnreadableError) as refused:
        read_box(registry.jobs_dir)
    assert refused.value.code == "box_log_unreadable", "a non-JSON box line read as another file's fault"
    assert refused.value.details["reason"].startswith("line 1:") and "BoxFold" in refused.value.details["reason"], (
        "the refusal named neither the line nor the fold it blocks"
    )
