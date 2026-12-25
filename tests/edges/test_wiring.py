"""A resume over what moved (`application/initialization/wiring.py`): a moved origin, card, panel or connector."""

import asyncio
from dataclasses import replace
from typing import Any

import pytest
from factories import fact_root, fake_connector
from offline_world import Router
from world import World

from edges.identity_world import _DECL, _MODELS, _account_dataset, _DeclaredLaunch, _MintedRoot, _opened
from promptpotter.application.datasets.authored import effective_config
from promptpotter.application.embedded_run import run_campaign
from promptpotter.application.initialization import wiring
from promptpotter.application.initialization.mint import ConfigDriftError, resolve_resume
from promptpotter.application.initialization.wiring import JUDGE_INSTRUMENT_KEY, bind_resolution, declare_run_wiring
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.scoring.formula.compiler import auto_scorer_id
from promptpotter.application.session import Session
from promptpotter.connectors.dbllmbench import DbllmbenchPanel
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import PassRefusal
from promptpotter.domain.campaign import CampaignRefusedError
from promptpotter.domain.cycle_state import RESOLVED_RUN, STANDING_ROSTER
from promptpotter.domain.records.run_wiring import BackendRevision
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.llm.capabilities import refresh_model_capabilities
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError


def test_a_resume_whose_origin_moved_refuses_naming_what_moved(
    built_stores: Stores,
    offline: Router,
    declared_launch: _DeclaredLaunch,
    minted_root: _MintedRoot,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A row is what moved under the resume and the leaves its refusal names: never an origin other
    # than its rounds stand on. The candidates a ranker reads beside the bank's answers are origin
    # content too; the origin hashes what it sends alone, so only the drawn record sees a moved grader.
    opened, held_campaign = minted_root
    rows_30, last = declared_launch.rows_30, opened.pipeline_read.declared_schema().active_steps[-1]
    real = wiring.identity_layer

    def regraded(*args: Any, **kwargs: Any) -> dict[str, dict[str, Any]]:
        out = real(*args, **kwargs)
        out.setdefault(last, {})[JUDGE_INSTRUMENT_KEY] = "moved"
        return out

    def refused(at: Session, rows: list[Sample]) -> dict[str, Any]:
        with pytest.raises(ConfigDriftError) as drift:
            resolve_resume(at, held_campaign, rows)
        return drift.value.details

    refused(replace(opened, bank=Bank.of(rows_30[:-1])), rows_30[:-1])
    refused(replace(opened, answer_terms=("an unlisted label",)), rows_30)
    with monkeypatch.context() as moved:
        moved.setattr(wiring, "identity_layer", regraded)
        assert refused(opened, rows_30)["identity_moved"] == [f"{last}.{JUDGE_INSTRUMENT_KEY}"], (
            "a resume under another grader than its cells were graded by ran, or named another leaf"
        )
    # What the origin read of a card is the floor it laid: one moving it refuses, naming that leaf.
    offline.catalogue = [{"id": _MODELS[1], "supported_parameters": ["temperature"]}]
    assert asyncio.run(refresh_model_capabilities(fact_root().home)) == 1, "no snapshot refreshed"
    assert refused(opened, rows_30)["floors_moved"] == ["llm_only.reasoning_effort"], (
        "a resume past a card moving its laid floor ran, or its refusal named another leaf"
    )
    ran = BackendRevision(expected="r1", reported="r1", unread=None)
    declare_run_wiring(
        replace(opened, backend_revision=ran),
        effective_config(declared_launch.declared.spec, opened.store.root).optimization.budget,
    )
    bumped = replace(opened, backend_revision=ran.model_copy(update={"reported": "r2"}))
    assert refused(bumped, rows_30)["backend_revision_moved"], (
        "a resume on a backend that moved its revision under an unmoved origin ran"
    )
    # A drifted origin re-mints over no campaign its banked rounds stand on.
    manifest_path = CampaignLayout(built_stores.campaigns.campaign_root_dir(held_campaign.campaign_id)).manifest
    manifest = manifest_path.read_bytes()
    with pytest.raises(ConflictError):
        built_stores.campaigns.create_campaign(held_campaign.model_copy(update={"root_content_hash": "drift"}))
    assert manifest_path.read_bytes() == manifest, "a drifted origin re-minted over the campaign its rounds stand on"
    # Its dataset re-pointed at another connector refuses at the door, before any probe or bind.
    asked = (len(offline.backend.asked), len(offline.harness.asked))
    repointed = {**_DECL, "pipeline": {"connector": "n8n"}}
    write_yaml(built_stores.tenant_datasets.dataset_dir("decl") / DEFINITION_FILE, repointed)
    with pytest.raises(CampaignRefusedError) as door:
        asyncio.run(run_campaign(held_campaign.root_hop, stores=built_stores, budget=Budget(), mode=RunMode()))
    assert door.value.code == PassRefusal.CONNECTOR_MOVED.value, "a resume ran on a connector its dataset left"
    assert (len(offline.backend.asked), len(offline.harness.asked)) == asked, "a door probed before it refused"


async def test_a_moved_panel_is_banked_as_moved_while_the_measured_roster_stands(world: World) -> None:
    # Each launch restates what it resolved through run init's own door, off the panel its
    # family declares as the launch reads it.
    measured, moved = (DbllmbenchPanel(questions=[{"id": q}]) for q in ("q1", "q2"))

    async def world_rows(_stores: Any, _panel: Any) -> list[dict[str, Any]]:
        # The world's own rows, whatever the panel lists: only the panel moves.
        assert world.script is not None
        return [sample.model_dump(mode="json") for sample in world.script.samples]

    owning = fake_connector("panelled", experiment_model=DbllmbenchPanel, extract_experiment=world_rows)
    # Its cells are priced by no rate: a token ceiling bounds them.
    tokens = Budget.model_validate({"usd": "unbounded", "tokens": 10**7})
    hop = None
    with world.served_by(owning):
        for panel in (measured, moved, measured):
            with world.family() as held:
                held["panel"] = panel.model_dump(mode="json")
            launched = (
                world.campaign(rows=24, step_rounds=0, budget=tokens)
                if hop is None
                else world.resume(hop, step_rounds=0)
            )
            hop = (await launched).hop
            campaigns = world.stores.campaigns
            standing, resolved = campaigns.read(hop, STANDING_ROSTER), campaigns.read(hop, RESOLVED_RUN)
            assert standing is not None and resolved is not None
            assert standing.experiment == measured.model_dump(mode="json"), (
                "a later launch displaced the measured roster"
            )
            own = (panel.model_dump(mode="json"), panel is not measured)
            assert (resolved.experiment, resolved.panel_moved) == own, "a launch's own panel or its move went unfiled"


def test_a_resume_after_a_recut_reads_the_bank_its_cycle_drew(
    built_stores: Stores, declared_launch: _DeclaredLaunch, minted_root: _MintedRoot
) -> None:
    # Never the newer one its dataset's label moved to since.
    opened, campaign = minted_root
    recut = [*declared_launch.rows_30[:-1], declared_launch.rows_30[-1].model_copy(update={"query": "x"})]
    _account_dataset(built_stores, "decl", recut)
    reopened, _ = _opened(built_stores, "decl")
    assert reopened.bank != opened.bank, "vacuous — the label never moved"
    assert reopened.bound(campaign.root_cycle).bank == opened.bank, (
        "a resume after a re-cut switched its cycle onto the new bank"
    )
    # Nor the scorer its definition names since: the mint's `scoring` rides its declared patch.
    edited = "em_match(predicted, ground_truth)"
    rescored = {**_DECL, "campaign": {**_DECL["campaign"], "scoring": edited}}
    write_yaml(built_stores.tenant_datasets.dataset_dir("decl") / DEFINITION_FILE, rescored)
    reopened, laid = _opened(built_stores, "decl")
    assert laid.scoring == edited and auto_scorer_id(edited, None, judge_instrument=None) != opened.scoring.scorer.id, (
        "guard: the edited definition lays the scorer the mint declared"
    )
    resumed = bind_resolution(reopened.bound(campaign.root_cycle), cycle_config(built_stores, campaign.root_cycle))
    assert resumed.scoring.scorer.id == opened.scoring.scorer.id, "a resume scored on its definition's edited scorer"
