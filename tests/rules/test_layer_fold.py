"""Rules of a declaration's lay (`domain/layer_fold.py`): what it files as default-laid, and a scoring block
cleared key by key."""

from factories import fact_root

from promptpotter.application.datasets.authored import ConfigLayers, declare_run, default_laid
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.layer_fold import Layer, fold_layers, patch_between, rules_of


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
            ConfigLayers.over_defaults(fact_root(), {}).config(fact_root()),
            root=fact_root(),
            dataset_hash="d",
            connector="llm_only",
            bench_defaults_pin="p",
        ),
        fact_root(),
    )
    assert whole["optimization.elimination_n_min"] == 6 and whole["optimization.budget.rounds"] == 5, whole
    for edit, named in stated:
        config = ConfigLayers.over_defaults(fact_root(), edit).config(fact_root())
        declared = declare_run(config, root=fact_root(), dataset_hash="d", connector="llm_only", bench_defaults_pin="p")
        laid = default_laid(declared, fact_root())
        assert whole.keys() - laid.keys() == named, f"{edit} filed its own leaf as default-laid, or dropped another"
        assert all(whole[path] == value for path, value in laid.items()), (
            f"{edit} filed another value than the defaults'"
        )
    # A scoring block lays key by key and each key clears its sibling: laid whole, a fork's dials would keep a
    # locked composite beside them, a block naming two criteria.
    rule = rules_of(CampaignConfig)
    for under, patch, folded in (
        ("a", {"dials": "x=1"}, {"per_sample": "a", "dials": "x=1"}),
        ({"per_sample": "a", "per_cell": "c"}, {"dials": "x=1"}, {"per_sample": "a", "dials": "x=1"}),
        ({"per_sample": "a", "dials": "d"}, {"per_cell": "c"}, {"per_sample": "a", "per_cell": "c"}),
        ({"matcher": "m", "per_cell": "c"}, {"per_sample": "p"}, {"per_cell": "c", "per_sample": "p"}),
        ({"per_sample": "a", "per_cell": "c"}, {"per_cell": None}, "a"),
        ({"per_sample": "a", "per_cell": "c"}, "b", "b"),
    ):
        layers = [Layer("u", {"scoring": under}), Layer("p", {"scoring": patch})]
        assert fold_layers(rule, layers).document["scoring"] == folded, f"{patch} over {under}"
        made = patch_between(rule, {"scoring": under}, {"scoring": folded})
        assert fold_layers(rule, [layers[0], Layer("p", made)]).document["scoring"] == folded, f"{patch} made back"
