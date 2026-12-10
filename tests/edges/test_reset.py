"""A reset refuses a held draft or cycle and never refills the launch quota
(`promptpotter/application/maintenance/reset.py`)."""

import sys
from pathlib import Path

import pytest
from factories import fact_root

from edges.factories import run_holding
from edges.security_world import _HeldCycle
from promptpotter.application.datasets.draft_campaign import new_draft
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.landing import plan_landing
from promptpotter.application.maintenance.reset import apply_reset, plan_reset
from promptpotter.domain.checkin_draft import DatasetBasis
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import CampaignLaunch, Job, ScoringPass
from promptpotter.infrastructure.store import io as store_io
from promptpotter.infrastructure.store.io import write_bytes
from promptpotter.infrastructure.store.layout import draft_dirs
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError
from promptpotter.shared.measurement_context import MeasurementRole

pytestmark = pytest.mark.usefixtures("served_home")


def _pass_started(stores: Stores, on: CycleHop) -> tuple[JobRegistry, Job]:
    """A pass on *on* that registers after a plan was read."""
    since_jobs = JobRegistry(stores.jobs_dir, capacity=lambda _live: 1)
    since = since_jobs.create(
        user_id="u",
        principal_id="u",
        workspace=stores.campaigns.workspace,
        hop=on,
        holder=ScoringPass(MeasurementRole.BENCH),
    )
    return since_jobs, since


@pytest.mark.usefixtures("optimizing_memory")
def test_a_resets_plan_carries_its_refusal_of_a_held_draft_or_cycle_so_a_dry_run_shows_it(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    campaigns = built_stores.campaigns
    held_draft = new_draft(slug="held", basis=DatasetBasis(dataset="held"), n_samples=1, sample_preview=[], headers=[])
    built_stores.drafts.write_draft(held_draft)
    written = plan_landing(built_stores.root, reset=False)
    assert not (written.refused or written.caches or written.rows), (
        f"a writer files what no data-root row names, or what its reader refuses: {written}"
    )
    with built_stores.drafts.hold(held_draft.draft_id):
        held = plan_reset(built_stores.projects_root, tenant_id=None)
    assert held.refusal is not None, "a reset's plan missed a held draft"
    producer = run_holding(built_stores, held_cycle.hop)
    live = plan_reset(built_stores.projects_root, tenant_id=None)
    assert live.refusal is not None, "a reset's plan missed a live producer"
    with pytest.raises(ConflictError):
        apply_reset(live)
    JobRegistry.attach(built_stores.jobs_dir).release(producer)
    assert campaigns.iter_campaign_dirs(), "a refused reset dropped a campaign"


@pytest.mark.skipif(sys.platform == "win32", reason="Windows replaces only a closed file")
@pytest.mark.usefixtures("optimizing_memory")
def test_a_reset_racing_a_write_before_its_replace_is_refused_and_the_write_lands_whole(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = built_stores.projects_root.parent / "racer.json"
    replace = store_io._atomic_replace
    raced: list[str] = []

    def racing(tmp: str, path: Path) -> None:
        with pytest.raises(ConflictError):
            apply_reset(plan_reset(built_stores.projects_root, tenant_id=None))
        raced.append(tmp)
        replace(tmp, path)

    monkeypatch.setattr(store_io, "_atomic_replace", racing)
    write_bytes(target, b"whole")
    assert raced and target.read_bytes() == b"whole", "a reset in a write's gap cut the write"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_reset_asks_again_at_its_act_and_never_refills_the_daily_launch_quota(
    built_stores: Stores, held_cycle: _HeldCycle
) -> None:
    # Every wipe that reads no ledger asks again: a run started since its plan refuses it.
    campaigns, hop = built_stores.campaigns, held_cycle.hop
    # The account's one launch today, withdrawn.
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 0)
    (job,) = request_jobs(
        stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    ).jobs
    registry.cancel_queued(job.job_id)
    planned = plan_reset(built_stores.projects_root, tenant_id=None)
    assert planned.refusal is None
    since_jobs, since = _pass_started(built_stores, hop)
    with pytest.raises(ConflictError):
        apply_reset(planned)
    assert campaigns.iter_campaign_dirs(), "a reset dropped a run started since its plan"
    since_jobs.release(since.job_id)
    launched = len(registry.list_launched_today())
    apply_reset(plan_reset(built_stores.projects_root, tenant_id=None))
    assert not campaigns.iter_campaign_dirs() and not draft_dirs(campaigns.workspace)
    assert launched == len(registry.list_launched_today()) == 1, "a reset refilled the account's daily launch quota"
