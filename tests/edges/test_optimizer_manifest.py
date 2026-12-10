"""An optimizer's packs and pools at the mint (`application/optimizer_manifest.py`): what re-keys a run and what
refuses it."""

from datetime import date
from pathlib import Path
from typing import Any

import pytest
import yaml
from factories import BENCH_TARGET, fact_root, pipeline_schema

from promptpotter.application.optimizer_contract import MintFacts
from promptpotter.application.optimizer_manifest import ManifestSelection, bench_choice, manifest_file, select_optimizer
from promptpotter.application.scoring.formula.matchers import admits
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import OptimizerChoice
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import (
    ManifestNodeOverlay,
    NodeKind,
    NodeRole,
    ObservationMapping,
    PipelineNode,
    PipelineSchema,
)
from promptpotter.domain.pool import EARNED_SOURCE, entry_id
from promptpotter.domain.prompt_block import Authored, BlockPack, Presumption, PromptPart, Snippet
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PayloadInvalidError

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")


def _unranked() -> PipelineSchema:
    return pipeline_schema(
        [PipelineNode(name="solve", kind=NodeKind.LLM, current_config=NodeCall(model="m"), tunes_llm=False)]
    )


def test_a_selection_reads_the_shadow_of_the_root_it_is_handed(tmp_path: Path) -> None:
    # Two homes in one process: an operator's edit under one is never read under the other.
    home, other = fact_root(), Root.at(tmp_path / "other")
    shipped = select_optimizer(bench_choice("capo"), home)
    directory = shipped.directories[0]
    authored = yaml.safe_load(manifest_file(other, directory).read_text("utf-8"))
    shadow = other.home / "optimizers" / directory.name / "pipeline.yaml"
    shadow.parent.mkdir(parents=True)
    shadow.write_text(yaml.safe_dump({**authored, "version": "edited"}), "utf-8")
    assert manifest_file(other, directory) == shadow, "the root's shadow is not its manifest"
    assert select_optimizer(bench_choice("capo"), other).manifest.version == "edited"
    assert select_optimizer(bench_choice("capo"), home).manifest.version == shipped.manifest.version, (
        "a shadow under one root reached a selection under another"
    )


def test_a_pool_its_readers_could_draw_nothing_from_never_runs(built_stores: Stores) -> None:
    # The silent outcome is a pool-less search.
    earned_only = ManifestNodeOverlay(config={"active": [f"persona/{EARNED_SOURCE}"]})
    closed = ManifestNodeOverlay(config={"block_access": "closed"})
    select_optimizer(
        OptimizerChoice(
            arm_gate="off", call_target=BENCH_TARGET, optimizer="potter", nodes={"block_pool": earned_only}
        ),
        fact_root(),
    )
    with pytest.raises(PayloadInvalidError):
        select_optimizer(
            OptimizerChoice(
                arm_gate="off",
                call_target=BENCH_TARGET,
                optimizer="potter",
                nodes={"block_pool": earned_only, "l1_generate": closed},
            ),
            fact_root(),
        )
    stray_shot = ManifestNodeOverlay(config={"active": ["not-a-sample-key"]})
    named = select_optimizer(
        OptimizerChoice(arm_gate="off", call_target=BENCH_TARGET, optimizer="capo", nodes={"demo_pool": stray_shot}),
        fact_root(),
    )
    unranked = _unranked()
    assert named.pool_refusals(
        mint=MintFacts([Sample(id=1, query="q", ground_truth="a")], admits(unranked, None), built_stores.block_packs)
    ), "a demo pool naming a key its partition lacks reached a mint"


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
        return select_optimizer(
            OptimizerChoice(
                arm_gate="off", call_target=BENCH_TARGET, optimizer="potter", nodes={"block_pool": overlay}
            ),
            fact_root(),
        )

    def treated(self, names: list[str], active: list[str], admitted: Any = None) -> Any:
        return self.drawing(names, active).treatment(admitted or self.every, self.stores.block_packs)


@pytest.fixture
def packs(built_stores: Stores) -> _Packs:
    return _Packs(built_stores)


def test_two_block_packs_seed_two_treatments(packs: _Packs) -> None:
    packs.install("one", packs.snippet("thinking_style", "Think it through."))
    packs.install("two", *packs.ranked)
    assert packs.treated(["one"], ["*"]).behaviour != packs.treated(["two"], ["*"]).behaviour, (
        "campaigns seeded from two different block packs share one treatment"
    )


def test_only_an_edit_to_a_snippet_active_keeps_re_keys_the_run(packs: _Packs) -> None:
    ranked = packs.ranked
    packs.install("two", *ranked)
    intent_only = packs.treated(["two"], ["task_intent"]).digest
    packs.install("two", ranked[0], packs.snippet("answer_format", "Close on the answer."))
    assert packs.treated(["two"], ["task_intent"]).digest == intent_only, (
        "an edit to a snippet `active` excludes split one treatment in two"
    )
    packs.install("two", packs.snippet("task_intent", "Pick the best match."), ranked[1])
    assert packs.treated(["two"], ["task_intent"]).digest != intent_only, (
        "an edit to a drawable snippet ran under the treatment of the unedited one"
    )


def test_only_an_edit_to_what_a_campaigns_chain_admits_re_keys_that_campaign(packs: _Packs) -> None:
    ranker = PipelineNode(
        name="rank",
        kind=NodeKind.LLM,
        role=NodeRole.RANKER,
        observation_mappings=[ObservationMapping(pipeline_key="ranking")],
        current_config=NodeCall(model="m"),
        tunes_llm=False,
    )
    admitted_by = {
        "unranked": admits(_unranked(), "label_match"),
        "ranked": admits(pipeline_schema([ranker]), "label_match"),
    }
    packs.install("two", *packs.ranked)
    unedited = {k: packs.treated(["two"], ["*"], a).digest for k, a in admitted_by.items()}
    edited_intent = packs.snippet("task_intent", "Pick the best match.", Presumption.RANKING)
    packs.install("two", edited_intent, packs.ranked[1])
    edited = {k: packs.treated(["two"], ["*"], a).digest for k, a in admitted_by.items()}
    assert edited["unranked"] == unedited["unranked"], (
        "an edit to a ranking snippet a non-ranking campaign can never draw re-keyed its treatment"
    )
    assert edited["ranked"] != unedited["ranked"], (
        "an edit to a ranking snippet a ranking campaign draws ran under the unedited treatment"
    )


def test_a_block_presuming_what_the_run_lacks_refuses_the_mint(packs: _Packs) -> None:
    packs.install("two", *packs.ranked)
    ranks = entry_id("task_intent", packs.ranking["task_intent"])
    last_line = entry_id("answer_format", packs.ranking["answer_format"])
    for path, matcher, admitted in (
        (ranks, "label_match", False),
        (last_line, "list_rr", False),
        (last_line, "label_match", True),
    ):
        refused = packs.drawing(["two"], [path]).pool_refusals(
            mint=MintFacts((), admits(_unranked(), matcher), packs.stores.block_packs)
        )
        assert (not refused) == admitted, f"{path} under {matcher}: admission missed a presumption"
