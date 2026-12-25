"""An optimizer's packs at the mint (`application/optimizer_manifest.py`): what re-keys a run's treatment."""

from datetime import date
from typing import Any

import pytest
from factories import fact_root, pipeline_schema

from promptpotter.application.datasets.authored import defaults_config
from promptpotter.application.optimizer_manifest import ManifestSelection, bench_choice, select_optimizer
from promptpotter.application.scoring.formula.matchers import admits
from promptpotter.domain.campaign_config import OptimizationConfig
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import (
    ManifestNodeOverlay,
    NodeKind,
    NodeRole,
    ObservationMapping,
    PipelineNode,
    PipelineSchema,
)
from promptpotter.domain.prompt_block import Authored, BlockPack, Presumption, PromptPart, Snippet
from promptpotter.infrastructure.store.stores import Stores


def _unranked() -> PipelineSchema:
    return pipeline_schema(
        [PipelineNode(name="solve", kind=NodeKind.LLM, current_config=NodeCall(model="m"), tunes_llm=False)]
    )


class _Packs:
    """Block packs installed under the fact's own home: a pack's drawable snippets are starting
    content, so two packs merging under one treatment is silent."""

    def __init__(self, stores: Stores) -> None:
        self.stores = stores
        self.every = frozenset(Presumption)
        self.ranking = {"task_intent": "Pick the single best match.", "answer_format": "End on the answer."}
        self.made = Authored(
            kind="authored", author="t", date=date(2026, 1, 1), experiment="t", version=1, supersedes=None, notes=None
        )
        self.ranked = (
            self.snippet("task_intent", self.ranking["task_intent"], Presumption.RANKING),
            self.snippet("answer_format", self.ranking["answer_format"], Presumption.LAST_LINE_ANSWER),
        )

    def snippet(self, part: str, text: str, *presumes: Presumption) -> Snippet:
        return Snippet(
            text=text, suits=frozenset({PromptPart(part)}), tags=(), presumes=frozenset(presumes), provenance=self.made
        )

    def install(self, name: str, *snippets: Snippet) -> None:
        file = fact_root().block_packs / name / "pack.json"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(BlockPack(works={}, snippets=snippets).model_dump_json(), "utf-8")

    def drawing(self, names: list[str], active: list[str]) -> ManifestSelection:
        overlay = ManifestNodeOverlay(config={"packs": names, "active": active})
        laid = {"arm_gate": "off", "nodes": {"block_pool": overlay.model_dump()}}
        choice = OptimizationConfig.model_validate({**bench_choice(fact_root(), "potter").model_dump(), **laid})
        return select_optimizer(choice, fact_root())

    def treated(self, names: list[str], active: list[str], admitted: Any = None) -> Any:
        return self.drawing(names, active).treatment(
            admitted or self.every, self.stores.block_packs, defaults_config(fact_root())
        )


@pytest.fixture
def packs(built_stores: Stores) -> _Packs:
    return _Packs(built_stores)


def test_two_block_packs_seed_two_treatments(packs: _Packs) -> None:
    # A row is a pack installed and drawn, then another (or the same, edited): a treatment is keyed by what the run
    # could draw, so only an edit to a snippet `active` keeps and its chain admits re-keys it.
    ranker = PipelineNode(
        name="rank",
        kind=NodeKind.LLM,
        role=NodeRole.RANKER,
        observation_mappings=[ObservationMapping(pipeline_key="ranking")],
        current_config=NodeCall(model="m"),
        tunes_llm=False,
    )
    unranked, ranked_chain = admits(_unranked(), ("label_match",)), admits(pipeline_schema([ranker]), ("label_match",))
    ranked, every = packs.ranked, packs.every
    edited_intent = packs.snippet("task_intent", "Pick the best match.", Presumption.RANKING)
    for why, (first, drawn), (second, redrawn), active, admitted, keyed in (
        ("campaigns seeded from two different block packs share one treatment",
         ("one", (packs.snippet("thinking_style", "Think it through."),)), ("two", ranked), ["*"], every, True),
        ("an edit to a snippet `active` excludes split one treatment in two",
         ("two", ranked), ("two", (ranked[0], packs.snippet("answer_format", "Close on the answer."))),
         ["task_intent"], every, False),
        ("an edit to a drawable snippet ran under the treatment of the unedited one",
         ("two", ranked), ("two", (packs.snippet("task_intent", "Pick the best match."), ranked[1])),
         ["task_intent"], every, True),
        ("an edit to a ranking snippet a non-ranking campaign can never draw re-keyed its treatment",
         ("two", ranked), ("two", (edited_intent, ranked[1])), ["*"], unranked, False),
        ("an edit to a ranking snippet a ranking campaign draws ran under the unedited treatment",
         ("two", ranked), ("two", (edited_intent, ranked[1])), ["*"], ranked_chain, True),
    ):  # fmt: skip
        packs.install(first, *drawn)
        before = packs.treated([first], active, admitted).behaviour
        packs.install(second, *redrawn)
        assert (packs.treated([second], active, admitted).behaviour != before) is keyed, why
