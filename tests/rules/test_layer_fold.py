"""Rules of a declaration's lay (`domain/layer_fold.py`): what it lays back, refuses and clears key by key."""

from typing import Annotated

import pytest
from factories import fact_root, pipeline_schema
from pydantic import BaseModel, Field

from promptpotter.application.datasets.authored import ConfigLayers, declare_run, default_laid, effective_config
from promptpotter.domain.campaign_config import CampaignConfig, refuse_code_defaults
from promptpotter.domain.command_payloads import ArmRequest
from promptpotter.domain.layer_fold import Folded, Lay, Layer, fold_layers, patch_between, rules_of
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode
from promptpotter.shared.errors import PayloadInvalidError


def test_a_declaration_lays_back_what_it_dropped_from_the_defaults() -> None:
    # A default's mapping key the config dropped, and a node map an optimizer switch rescopes.
    rule = rules_of(CampaignConfig)
    under = {
        "judges": {"kept": {"model": "a"}, "dropped": {"model": "b"}},
        "optimization": {"optimizer": "potter", "nodes": {"l1_generate": {"config": {"k": 1}}}},
    }
    for over in (
        {"judges": {"kept": {"model": "a"}}, "optimization": under["optimization"]},
        {"judges": under["judges"], "optimization": {"optimizer": "capo", "nodes": {}}},
        # A knob's "no bound" is a value the patch keeps, never the null that clears.
        {
            "judges": under["judges"],
            "optimization": {
                "optimizer": "potter",
                "nodes": {"l1_generate": {"config": {"k": 1}}, "l1_critique": {"config": {"transcripts": "unbounded"}}},
            },
        },
    ):
        patch = patch_between(rule, under, over)
        laid = fold_layers(rule, [Layer("d", under), Layer("c", patch)])
        assert laid.document == over, f"{patch} lays another config than the one it declared"
    # A raw layer's null clears as a door's does: what is validated is what every mint runs.
    for knob in ("temperature", "max_tokens", "reasoning_effort", "transcripts"):
        raw = {"optimization": {"nodes": {"l1_critique": {"config": {knob: None}}}}}
        config = ConfigLayers.over_defaults(raw).config(fact_root())
        declared = declare_run(config, dataset_hash="d", connector="llm_only", bench_defaults_pin="p")
        assert effective_config(declared) == config, f"a raw null {knob} ran another value declared"


def test_a_declaration_files_as_default_laid_only_the_leaves_it_names_none_of() -> None:
    # A leaf the declaration names runs its own value whatever the defaults become: a resume's drift never reads it.
    stated: list[tuple[dict[str, object], set[str]]] = [
        ({}, set()),
        ({"optimization": {"elimination_n_min": 9}}, {"optimization.elimination_n_min"}),
        ({"optimization": {"budget": {"usd": 1.0}}}, {"optimization.budget.usd"}),
        ({"optimization": {"budget": {"rounds": "unbounded"}}}, {"optimization.budget.rounds"}),
        ({"optimization": {"call_target": {"model": "other/model"}}}, {"optimization.call_target.model"}),
    ]
    whole = default_laid(
        declare_run(
            ConfigLayers.over_defaults({}).config(fact_root()),
            dataset_hash="d",
            connector="llm_only",
            bench_defaults_pin="p",
        )
    )
    assert whole["optimization.elimination_n_min"] == 6 and whole["optimization.budget.rounds"] == 5, whole
    for edit, named in stated:
        config = ConfigLayers.over_defaults(edit).config(fact_root())
        laid = default_laid(declare_run(config, dataset_hash="d", connector="llm_only", bench_defaults_pin="p"))
        assert whole.keys() - laid.keys() == named, f"{edit} filed its own leaf as default-laid, or dropped another"
        assert all(whole[path] == value for path, value in laid.items()), (
            f"{edit} filed another value than the defaults'"
        )


class _Listed(BaseModel):
    kept: Annotated[list[str] | None, Lay.SUBSET] = None
    gained: Annotated[list[str], Lay.UNION] = Field(default_factory=list)


def test_a_declaration_refuses_a_list_its_lay_cannot_make() -> None:
    # A subset keeps only what the fold already held: a new name would be dropped in silence. A
    # union only gains: a dropped or reordered default would come back under the patch.
    rule = rules_of(_Listed)
    for under, over, patch in (
        ({"kept": ["a", "b"]}, {"kept": ["b"]}, {"kept": ["b"]}),
        ({"kept": ["a"]}, {"kept": ["a", "c"]}, None),
        ({"gained": ["a"]}, {"gained": ["a", "c"]}, {"gained": ["a", "c"]}),
        ({"gained": ["a"]}, {"gained": ["c"]}, None),
        ({"gained": ["a"]}, {"gained": ["c", "a"]}, None),
    ):
        if patch is None:
            with pytest.raises(PayloadInvalidError):
                patch_between(rule, under, over)
        else:
            assert patch_between(rule, under, over) == patch, f"{under} -> {over} patched wrong"


def test_a_scoring_block_lays_key_by_key_and_each_key_clears_its_sibling() -> None:
    # Laid whole, a fork's dials would keep a locked composite beside them: a block naming two criteria.
    rule = rules_of(CampaignConfig)
    for under, patch, laid in (
        ("a", {"dials": "x=1"}, {"per_sample": "a", "dials": "x=1"}),
        ({"per_sample": "a", "per_cell": "c"}, {"dials": "x=1"}, {"per_sample": "a", "dials": "x=1"}),
        ({"per_sample": "a", "dials": "d"}, {"per_cell": "c"}, {"per_sample": "a", "per_cell": "c"}),
        ({"matcher": "m", "per_cell": "c"}, {"per_sample": "p"}, {"per_cell": "c", "per_sample": "p"}),
        ({"per_sample": "a", "per_cell": "c"}, {"per_cell": None}, "a"),
        ({"per_sample": "a", "per_cell": "c"}, "b", "b"),
    ):
        layers = [Layer("u", {"scoring": under}), Layer("p", {"scoring": patch})]
        assert fold_layers(rule, layers).document["scoring"] == laid, f"{patch} over {under}"
        made = patch_between(rule, {"scoring": under}, {"scoring": laid})
        assert fold_layers(rule, [layers[0], Layer("p", made)]).document["scoring"] == laid


def test_an_arm_sets_an_operators_knobs_only() -> None:
    # A dataset knob of its own is a difference no arm names.
    with pytest.raises(ValueError):
        ArmRequest.model_validate(
            {"arm_key": "d1", "optimization": {"optimizer": "potter", "degradation_threshold": 0.5}}
        )


def test_a_factory_default_deep_in_the_tree_refuses_as_a_plain_one_does() -> None:
    class Leaf(BaseModel):
        held: list[int] = Field(default_factory=list)
        listed: list[int] = Field(default_factory=lambda: [1])

    class Root(BaseModel):
        leaves: dict[str, Leaf | None] = Field(default_factory=dict)

    with pytest.raises(RuntimeError, match=r"\['Leaf\.listed'\] default in code"):
        refuse_code_defaults(Root)


# 1. A carrier's model row is the model row a declared model gets


def test_the_carriers_model_row_is_movable_by_the_optimizer_that_steers_it() -> None:
    # It was synthesized apart, last and movable by none, though the optimizer moves the model it steers.
    node = PipelineNode(
        name="n", kind=NodeKind.LLM, param_keys={"top_p"}, param_types={"top_p": "number"}, tunes_llm=True
    )
    schema = pipeline_schema([node], available_models=["a", "b"])
    table: list[tuple[dict[str, set[str]] | None, list[str]]] = [(None, []), ({"n": {"model"}}, ["optimizer"])]
    for own_axes, movable in table:
        rows = schema.node_config_schema(own_axes, steer_bound=False, laid=Folded())["n"]
        assert [r.key for r in rows] == ["model", "top_p"], own_axes
        assert rows[0].movable_by == movable, own_axes
