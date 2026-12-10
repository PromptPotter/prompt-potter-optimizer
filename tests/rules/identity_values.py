"""Values the identity rules and edges share: the L1 variation, an inner panel's geometry, a connector's config."""

from typing import Any

from factories import defaulted_config, pipeline_schema, samples

from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import BankPartition, DatasetSplit, partition_bank
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.opt_search_point import Variation
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode, PipelineSchema
from promptpotter.infrastructure.store.dataset_access import campaign_defaults

_L1 = Variation(node="potter:l1_generate", mode="llm")


# A panel's `inner_campaign` that reads a held-out area: two rounds, a bench, every adoption graded,
# its potter seat drawing 4 + 2 x 3 rows, inside the smallest search split here (`_overrun_split`).
_GEOMETRY: dict[str, Any] = {
    "scoring": "label_match(predicted, ground_truth)",
    "sp_budget_origin": 4,
    "dataset_split": {"bench": 20, "demo": 0, "tolerance": 2},
    "bench_trigger": "every_adoption",
    "optimization": {"budget": {"rounds": 2}, "determinism": {"temperature": 0.0}},
}


def _connector_config(**fields: Any) -> CampaignConfig:
    threshold = campaign_defaults()["optimization"]["degradation_threshold"]
    defaults = {"degradation_threshold": threshold}
    optimization = {**defaults, **fields.pop("optimization", {})}
    return defaulted_config({"optimization": optimization, **fields})


def _chain_schema() -> PipelineSchema:
    return pipeline_schema(
        [PipelineNode(name=n, kind=NodeKind.LLM, tunes_llm=False) for n in ("web_search", "rerank", "llm_only")]
    )


def _split_bank() -> tuple[list[Sample], DatasetSplit, BankPartition]:
    bank = samples(60, "TRUE", query="claim ")
    split = DatasetSplit(bench=12, demo=6, tolerance=0)
    return bank, split, partition_bank(bank, split, seed=0)
