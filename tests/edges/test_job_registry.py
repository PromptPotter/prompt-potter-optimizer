"""A stranger reads the machine's occupancy as a count, and a process refuses every ask once its root lands another
key (`promptpotter/application/jobs/registry.py`)."""

from pathlib import Path

import pytest

from edges.factories import box_workspace
from edges.security_world import _held_slot, _who
from promptpotter.application.jobs.interlock import ADMISSION_CLOSED_WORDS, AdmissionClosed
from promptpotter.application.jobs.machine_status import machine_status
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.domain.job import CampaignLaunch, Job, Slot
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
