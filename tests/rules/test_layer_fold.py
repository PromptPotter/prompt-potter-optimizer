"""Rules of a declaration's lay (`domain/layer_fold.py`): an evaluator map laid name by name."""

from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.layer_fold import Layer, fold_layers, patch_between, rules_of


def test_an_evaluator_map_lays_name_by_name() -> None:
    # An evaluator map lays name by name: one name replaces one name and its siblings stand, a null removes it.
    rule = rules_of(CampaignConfig)
    for under, patch, folded in (
        ({"fitness": "a", "objective": "fitness"}, {"objective": "c"}, {"fitness": "a", "objective": "c"}),
        ({"fitness": "a"}, {"bonus": "b"}, {"fitness": "a", "bonus": "b"}),
        ({"fitness": "a", "bonus": "b"}, {"bonus": None}, {"fitness": "a"}),
    ):
        layers = [Layer("u", {"evaluator": under}), Layer("p", {"evaluator": patch})]
        assert fold_layers(rule, layers).document["evaluator"] == folded, f"{patch} over {under}"
        made = patch_between(rule, {"evaluator": under}, {"evaluator": folded})
        assert fold_layers(rule, [layers[0], Layer("p", made)]).document["evaluator"] == folded, f"{patch} made back"
