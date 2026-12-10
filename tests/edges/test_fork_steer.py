"""A steered fork on its own menu (`domain/fork.py`, `application/commands/launching.py`): what it closes, permits
and serves."""

from dataclasses import replace
from typing import Any, NamedTuple

import pytest
import yaml
from factories import defaulted_config
from offline_run import DATASET
from offline_world import LLM_ONLY_NODE
from pydantic import SecretStr
from world import Shared, World, shared_run

from edges.identity_world import _MODELS, _opened
from promptpotter.application.bench.fork import cut_operator_fork, operator_start
from promptpotter.application.commands.launching import fork_preview, fork_start
from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.initialization.mint import ConfigDriftError, resolve_resume
from promptpotter.application.initialization.wiring import bind_resolution
from promptpotter.application.jobs.launcher.opening import supersede_parent
from promptpotter.application.mask.divergence import VerdictOutcome, find_divergences
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.pipeline_resolve import cycle_config, laid_config, permitted_narrowing
from promptpotter.application.pipeline_responses import ForkPreviewResponse, campaign_config_map, resolve_pipeline_at
from promptpotter.config.settings import settings
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.campaign import CampaignCycle
from promptpotter.domain.command_payloads import ForkCyclePayload, ForkStart
from promptpotter.domain.cycle_state import RESOLVED_RUN
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import NodeSearchNarrowing
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.lineage import ArmAct, ArmActRecord, CycleStart
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import campaign_defaults
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.identity import CAMPAIGN_BABYSIT_CAP

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")


_SERVED = LLM_ONLY_NODE["optimizer"]["param_allowed_values"]


class _Steered(NamedTuple):
    stores: Stores
    root: CampaignCycle
    fork: CampaignCycle


@pytest.fixture(scope="module")
def steered_line(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    # A root and its fork, each on the menu the backend served it: the fork's carries one rung more
    # and one model less. The facts read menus, so the root runs no round past its origin.
    # Run once for the module (~1.7 s), ~25 ms a fact.
    async def act(world: World) -> tuple[CampaignCycle, CampaignCycle]:
        with pytest.MonkeyPatch.context() as served:
            served.setitem(_SERVED, "model", _MODELS)
            root = await world.campaign(rounds=0, rows=24)
            served.setitem(_SERVED, "reasoning_effort", [*_SERVED["reasoning_effort"], "xhigh"])
            served.setitem(_SERVED, "model", _MODELS[:1])
            fork = await world.fork(root.hop, 0)
        return root.session.at, fork.session.at

    return shared_run(tmp_path_factory, act)


@pytest.fixture
def steered(world: World, steered_line: Shared) -> _Steered:
    return _Steered(world.adopt(steered_line).stores, *steered_line.made)


def _narrowed(rungs: list[str]) -> dict[str, list[dict[str, Any]]]:
    closed = [{"key": k, "open": False, "allowed": []} for k in ("temperature", "max_tokens")]
    return {"llm_only": [{"key": "reasoning_effort", "open": True, "allowed": rungs}, *closed]}


def _fork_start(steered: _Steered, asked: dict[str, Any]) -> CycleStart:
    payload = ForkCyclePayload(**dict(steered.fork.hop), start=ForkStart.model_validate(asked))
    return fork_start(steered.stores, steered.fork, payload)


def test_a_cut_at_round_0_forks_at_0_and_a_parting_there_dims_none_of_it(steered: _Steered) -> None:
    # A cut at 0 lifts no round, so no election of its parent's stands under the fork.
    index = steered.stores.campaigns.load(steered.fork.hop, moment=None)
    assert index is not None and index.stood_below == 0, "a cut at round 0 read as no cut"
    mask = load_mask_record(steered.stores, steered.root.hop.campaign_id, lens=None)
    assert {c.cycle_id: c.stood_below for c in mask.cycles} == {
        steered.root.hop.cycle_id: None,
        steered.fork.hop.cycle_id: 0,
    }, "the mask forks a cut at round 0 somewhere other than 0"
    root = steered.root.hop.cycle_id
    parted = find_divergences(mask, lambda rnd: VerdictOutcome(diverged=(rnd.cycle_id, rnd.round) == (root, 0)))
    assert parted.divergent == [], "a parting at the origin dimmed a fork that stands below it"


def test_a_fork_closes_the_axis_its_operator_closed_on_its_own_menu(steered: _Steered) -> None:
    # Ticks equal to the ROOT's whole menu still close the rung only the fork's menu carries.
    rungs = _SERVED["reasoning_effort"]
    started = _fork_start(steered, {"node_narrowing": _narrowed(rungs)})
    assert started.optimizer_narrowing == {
        "llm_only": NodeSearchNarrowing(
            param_keys=["reasoning_effort"], param_allowed_values={"reasoning_effort": rungs}
        )
    }, "the fork left open a rung its operator closed"


def test_a_seed_never_steers_outside_its_own_menu_or_off_its_keys_type(steered: _Steered) -> None:
    # A steer off its engine key's type is refused typed at the door, never minted.
    for asked in (
        {
            "node_narrowing": _narrowed(_SERVED["reasoning_effort"]),
            "pipeline_overlay": {"llm_only": {"reasoning_effort": "xhigh"}},
        },
        {"pipeline_overlay": {"llm_only": {"temperature": '"warm"'}}},
    ):
        with pytest.raises(PayloadInvalidError):
            _fork_start(steered, asked)


def test_a_node_permits_what_its_recorded_schema_serves_under_the_line(steered: _Steered) -> None:
    # So the backend's menu sanctions a model the campaign's own (empty) layer never names.
    stores, root = steered.stores, steered.root.hop
    plain = {"llm_only": {"model": _MODELS[1]}}
    assert fork_preview(stores, root, plain) == ForkPreviewResponse(
        steer="clean", permitted={"llm_only": _MODELS}, refusal=None
    ), "a steer inside the served model list was graded the babysit act"
    assert fork_preview(stores, root, {"llm_only": {"model": "z"}}).steer != "clean", (
        "a model no layer permits forked clean"
    )
    at_fork = permitted_narrowing(stores, steered.fork)["llm_only"].param_allowed_values
    assert (at_fork["reasoning_effort"], at_fork["model"]) == ([*_SERVED["reasoning_effort"], "xhigh"], _MODELS[:1]), (
        "a fork's steer was checked against its root's menu, not its own"
    )
    # A launch at the fork answers to its line's narrowing: the root-only model is the babysit act.
    assert fork_preview(stores, steered.fork.hop, plain).steer != "clean", (
        "a steer outside its fork's narrowing read clean off the root's"
    )


def test_a_fork_preview_serves_the_refusal_its_press_meets(steered: _Steered, monkeypatch: pytest.MonkeyPatch) -> None:
    # No key pays the fork's sends: the preview refuses as the cycle's own Start does.
    for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.setattr(settings, key, SecretStr(""))
    preview = fork_preview(steered.stores, steered.root.hop, {"llm_only": {"model": _MODELS[1]}})
    assert preview.refusal is not None and preview.refusal.code == "no_api_key", (
        "a fork's preview offered a launch its press refuses"
    )


def test_a_served_row_says_whether_its_reader_may_steer_it_past_permitted(steered: _Steered) -> None:
    # An account without `campaign.babysit` is held there on the route (model, provider), an axis
    # stays free, and an account that may babysit is held nowhere.
    stores = steered.stores
    unbabysat = replace(
        stores, identity=replace(stores.identity, capabilities=stores.identity.capabilities - {CAMPAIGN_BABYSIT_CAP})
    )
    for reader, held_keys in ((unbabysat, {"model", "provider"}), (stores, set())):
        served_rows = resolve_pipeline_at(reader, steered.root.campaign.campaign_id, "").node_config_schema
        row_at = {row.key: row for row in served_rows["llm_only"]}
        assert {k for k, row in row_at.items() if row.pickable != "any"} == held_keys, (
            "a served row let its reader steer past what babysit binds, or held one it does not"
        )
        assert row_at["model"].permitted == _MODELS and row_at["temperature"].pickable == "any"


def test_an_optimizer_knob_names_the_layer_its_mint_recorded_behind_it(steered: _Steered) -> None:
    # Never the layer today's definition would lay; an edit restating the dataset's value is the edit's.
    stores = steered.stores
    restated = {"optimization": {"nodes": {"l1_generate": {"config": {"n_variants": 3}}}}}
    on_dataset = defaulted_config(restated).model_dump(mode="json")
    laid = laid_config(
        stores,
        ConfigLayers((Layer("dataset", on_dataset),), restated),
        connector=CONNECTORS.get("termnorm"),
        schema=None,
    )
    assert laid[1].stamps["optimization.nodes.l1_generate.config.n_variants"] == "campaign", (
        "an edit restating the dataset's value read as the dataset's"
    )
    # An install upgrade lays the knob at the dataset after the mint recorded it the campaign's.
    family = stores.install_datasets_root / DATASET.split("/")[0] / "family.yaml"
    upgraded = yaml.safe_load(family.read_text(encoding="utf-8"))
    nodes = upgraded.setdefault("campaign", {}).setdefault("optimization", {})
    nodes.setdefault("nodes", {})["l1_generate"] = {"config": {"n_variants": 5}}
    write_yaml(family, upgraded)
    root = steered.root
    record = stores.campaigns.read(root.hop, RESOLVED_RUN)
    assert record is not None
    recorded = {
        dotted.rsplit(".", 1)[-1]: layer
        for dotted, layer in record.read.laid.stamps.items()
        if dotted.startswith("optimization.nodes.l1_generate.")
    }
    sources = {
        knob.key.rsplit(".", 1)[-1]: knob.source
        for group in campaign_config_map(stores, root.campaign.campaign_id).groups
        for knob in group.knobs
        if ".l1_generate." in knob.key
    }
    keys = sources.keys() & recorded.keys()
    assert "n_variants" in keys, "guard: the upgraded knob is one the mint recorded"
    assert {k: sources[k] for k in keys} == {k: recorded[k] for k in keys}, (
        "a knob named another layer than its mint recorded behind it"
    )


def test_a_bench_knob_names_the_layer_that_laid_it_even_at_the_default(steered: _Steered) -> None:
    # The stamp, never a diff: an edit stating `defaults.yaml`'s own value is the edit's.
    restated = {"run_seed": campaign_defaults()["run_seed"], "hard_sample_order": "info_gain"}
    on_dataset = {"display_metric": campaign_defaults()["display_metric"]}
    laid = laid_config(
        steered.stores,
        ConfigLayers((Layer("default", campaign_defaults()), Layer("dataset", on_dataset)), restated),
        connector=CONNECTORS.get("termnorm"),
        schema=None,
    )
    expected = {
        "run_seed": "campaign",
        "hard_sample_order": "campaign",
        "display_metric": "dataset",
        "task_framing": "default",
        "origin_replicates": "default",
    }
    assert {k: laid[1].stamps[k] for k in expected} == expected, (
        "a bench knob named another layer than the one that laid it"
    )


def test_a_steering_seed_is_its_forks_declared_delta_never_a_waiver_of_drift(steered: _Steered) -> None:
    # Never a waiver of the root's own drift: a fork the operator's door cut off a measured origin.
    stores, campaign = steered.stores, steered.root.campaign
    root = campaign.root_hop
    asked = ForkCyclePayload(campaign_id=root.campaign_id, cycle_id=root.cycle_id)
    steering = CycleStart(pipeline_overlay={"llm_only": NodeCall(temperature=0.3)})
    fork = cut_operator_fork(stores, asked, operator_start(stores, asked, steering))
    supersede_parent(stores, fork)
    opened, _ = _opened(stores, campaign.dataset_name)
    at = CampaignCycle(campaign, fork.cycle_id)
    bound = opened.bound(at)
    steered_fork = bind_resolution(bound, cycle_config(stores, at))
    steered_fork.record_resolved_run()
    rows = opened.bank.samples
    resolve_resume(steered_fork, campaign, rows)
    with pytest.raises(ConfigDriftError):
        resolve_resume(steered_fork, campaign, rows[:-1])


def test_a_store_door_append_on_the_scopes_own_cycle_lands_through_its_handle(steered: _Steered) -> None:
    # A second handle on one file is a second appender; another cycle's append opens its own.
    stores, hop, other = steered.stores, steered.root.hop, steered.fork.hop
    lent: list[CycleRecord] = []

    class _Lent(CycleEventLog):
        def append(self, *records: CycleRecord) -> int:
            lent.extend(records)
            return super().append(*records)

    with scoped(ledger=_Lent(stores.campaigns.ledger(hop))):
        stores.campaigns.append(other, ArmActRecord(act=ArmAct.SKIP))
        assert not lent and ArmAct.SKIP in stores.campaigns.ledger(other).read_text(), (
            "an append on another cycle landed through the scope's handle"
        )
        stores.campaigns.append(hop, ArmActRecord(act=ArmAct.SKIP))
    assert [type(record) for record in lent] == [ArmActRecord], (
        "an append on the scope's own cycle opened a second handle on its ledger"
    )
