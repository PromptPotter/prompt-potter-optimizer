"""A stranger reads the machine's occupancy as a count, and a process refuses every ask once its root lands another
key (`promptpotter/application/jobs/registry.py`)."""

import json
from pathlib import Path

import pytest
from factories import fact_root

from edges.factories import box_workspace
from edges.security_world import _held_slot, _who
from promptpotter.application.jobs.interlock import ADMISSION_CLOSED_WORDS, AdmissionClosed, deploy_lock
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.config.paths import PRODUCERS_DIR
from promptpotter.config.settings import APP_VERSION
from promptpotter.domain.job import CampaignLaunch, Job, Slot
from promptpotter.infrastructure.landed import landed_stamp, landing_key
from promptpotter.infrastructure.store.io import held_lock
from promptpotter.shared.errors import PotterError
from promptpotter.shared.identity import IdentityContext, TenantId, UserId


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


def _launch(registry: JobRegistry, tmp_path: Path, slot: Slot = "machine") -> Job:
    return registry.create(
        user_id="ada-id", principal_id="ada-id", workspace=box_workspace(tmp_path),
        hop=None, holder=CampaignLaunch("ds1", slot=slot),
    )  # fmt: skip


def _refused(registry: JobRegistry, tmp_path: Path, closed: AdmissionClosed, slot: Slot = "machine") -> None:
    with pytest.raises(PotterError, check=lambda e: e.code == "landing") as refused:
        _launch(registry, tmp_path, slot)
    assert ADMISSION_CLOSED_WORDS[closed][1].capitalize() in str(refused.value), str(refused.value)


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
