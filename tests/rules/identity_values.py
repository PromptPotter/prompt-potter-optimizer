"""Values the identity rules and edges share: the L1 variation, an inner panel's geometry, a connector's config."""

from typing import Any

from factories import defaulted_config, fact_root, samples

from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import BankPartition, DatasetSplit, partition_bank
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.opt_search_point import Variation
from promptpotter.infrastructure.store.dataset_access import campaign_defaults

_L1 = Variation(node="potter:l1_generate", mode="llm")


# A panel's `inner_campaign` that reads a held-out area: two rounds, a bench, every adoption graded,
# its potter seat drawing 4 + 2 x 3 rows, inside the smallest search split here (`overrun_split`).
_GEOMETRY: dict[str, Any] = {
    "evaluator": {
        "fitness": "clamp(label_match(predicted, ground_truth))",
        "objective": "fitness",
        "hit": "fitness >= 1",
    },
    "sp_budget_origin": 4,
    "dataset_split": {"bench": 20, "demo": 0, "tolerance": 2},
    "bench_trigger": "every_adoption",
    "optimization": {"budget": {"rounds": 2}, "determinism": {"temperature": 0.0}},
}


def _connector_config(**fields: Any) -> CampaignConfig:
    threshold = campaign_defaults(fact_root())["optimization"]["degradation_threshold"]
    defaults = {"degradation_threshold": threshold}
    optimization = {**defaults, **fields.pop("optimization", {})}
    return defaulted_config({"optimization": optimization, **fields})


def _split_bank() -> tuple[list[Sample], DatasetSplit, BankPartition]:
    bank = samples(60, "TRUE", query="claim ")
    split = DatasetSplit(bench=12, demo=6, validation=6, tolerance=0)
    return bank, split, partition_bank(bank, split, seed=0)
