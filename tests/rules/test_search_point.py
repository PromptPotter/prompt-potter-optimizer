"""Rules of what a measurement is filed under (`domain/search_point.py`, `promptpotter/infrastructure/llm/reuse_cache.py::hash_call`):
a cell's key moves with what it is graded and asked by, never with an arm id."""

from pathlib import Path
from typing import Any

import pytest
from factories import PROMPT_INFO, pipeline_schema, prompted

from promptpotter.application.datasets.loaders import archive_entry
from promptpotter.application.initialization.wiring import identity_layer
from promptpotter.application.pipeline_resolve import ParamLayers, configured, laid_reply_form
from promptpotter.application.scoring.formula.compiler import auto_scorer_id
from promptpotter.application.scoring.formula.matchers import matcher_of, reply_form
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Sample
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.opt_search_point import Locus, NodePrompt, OptSearchPoint, candidate_delta
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import NodeKind, NodePromptInfo, PipelineNode
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.reuse_cache import hash_call
from promptpotter.shared.hashing import dataset_hash, stable_hash
from rules.identity_values import _L1


def test_a_value_the_canonical_form_cannot_spell_is_refused() -> None:
    # A value the canonical form cannot spell is refused, never stringified into a stored key.
    with pytest.raises(TypeError):
        stable_hash({"when": Path(".")})


def test_the_judge_a_cell_is_graded_by_moves_its_archive_key_and_no_arm_id() -> None:
    schema = pipeline_schema(
        [
            PipelineNode(
                name="llm_only", kind=NodeKind.LLM, current_config=NodeCall(model="m", provider="p"), tunes_llm=False
            )
        ]
    )

    sent = ParamLayers(schema).fold().params

    def identity(judges: dict[str, JudgeSpec]) -> dict[str, dict[str, Any]]:
        return identity_layer(None, None, None, judges, schema.active_steps, base_url="")

    def sp_hash(judges: dict[str, JudgeSpec]) -> str:
        return schema.sp_hash(sent.keyed_by(identity(judges)))

    def judge(name: str, model: str) -> JudgeSpec:
        return JudgeSpec(name=name, stages=[JudgeStage(role="grade", temperature=0.0, model=model, provider="p")])

    hashes = {
        "none": sp_hash({}),
        "sealqa@a": sp_hash({"answer": judge("sealqa", "a")}),
        "sealqa@b": sp_hash({"answer": judge("sealqa", "b")}),
        # Same models, different rubric: the fingerprint hashes the judge's prompt text.
        "simpleqa@a": sp_hash({"answer": judge("simpleqa", "a")}),
        "rekeyed": sp_hash({"correctness": judge("sealqa", "a")}),
        "two_steps": sp_hash({"answer": judge("sealqa", "a"), "grounded": judge("simpleqa", "a")}),
    }
    assert len(set(hashes.values())) == len(hashes), f"judge identity collides: {hashes}"
    assert sp_hash({"answer": judge("sealqa", "a")}) == hashes["sealqa@a"], "an unchanged judge must not move the key"
    assert sp_hash({"grounded": judge("simpleqa", "a"), "answer": judge("sealqa", "a")}) == hashes["two_steps"], (
        "declaration order must not re-cut the measurement key"
    )
    # The point sends `sent` under every judge: its cells file apart, its arm id stays.
    point = PointContext(schema=schema, framing=TaskDecomposition(), demo=[]).job(
        configured(OptSearchPoint(pipeline_params=sent), schema)
    )
    a, b = (
        archive_entry(
            point,
            dataset_hash="bank",
            pipeline_schema=schema,
            cell_identity=identity({"answer": judge("sealqa", model)}),
        )
        for model in ("a", "b")
    )
    assert a.prompt_fields_id == b.prompt_fields_id, "a judge moved the arm id: what it sends"
    assert a.config_key != b.config_key, "two judges filed their cells under one archive address"


def test_the_default_effort_rung_and_an_empty_route_key_as_the_request_that_asks_neither() -> None:
    # Neither is sent: keyed apart, one wire request banks two answers and a replay misses its own.
    def asked(**lever: Any) -> str:
        sent = ChatRequest(messages=[{"role": "user", "content": "q"}], model="m", **lever)
        return hash_call(sent, provider="p")

    levers: list[dict[str, Any]] = [{"reasoning_effort": "default"}, {"route_order": []}]
    for lever in levers:
        assert asked(**lever) == asked(), f"{lever} keyed apart from the request that omits it"
    assert asked(reasoning_effort="none") != asked(), "reasoning OFF keyed as the omitted rung"


def test_an_edit_on_the_second_prompt_node_is_scored_with_it_and_filed_apart() -> None:
    # The individual is {locus: value} over the roster: a child written on the SECOND prompt
    # node's field is scored with it and filed apart, each node rendering its own declared order.
    chain = pipeline_schema(
        [
            PipelineNode(
                name=name,
                kind=NodeKind.LLM,
                current_config=NodeCall(model="m"),
                prompt_info=NodePromptInfo(fields=fields),
                tunes_llm=True,
            )
            for name, fields in (
                ("extract", ("instruction", "answer_format")),
                ("classify", ("persona", "instruction")),
            )
        ]
    )
    two = configured(
        OptSearchPoint(
            prompts={
                "extract": NodePrompt(fields={"instruction": "Pull the amount.", "answer_format": "N"}),
                "classify": NodePrompt(fields={"persona": "You book.", "instruction": "Pick a code."}),
            }
        ),
        chain,
    )
    second = OptSearchPoint.derive(
        [two], schema=chain, variation=_L1, changes={Locus("classify", "instruction"): "Pick the four-digit code."}
    )
    assert second.lineage.variations[0].loci == ["classify.instruction"], (
        "the variation wrote another locus than the second node's instruction"
    )
    assert second.prompt("extract") == two.prompt("extract"), "an edit on one node moved another"

    def scored(point: OptSearchPoint) -> tuple[dict[str, Any], str]:
        job = PointContext(schema=chain, framing=TaskDecomposition(), demo=[]).job(point)
        key = archive_entry(job, dataset_hash="d", pipeline_schema=chain, cell_identity={}).config_key
        return job.pipeline_params.laid_nodes, key

    (before, before_key), (after, after_key) = scored(two), scored(second)
    assert after["classify"]["prompt"] == "You book.\n\nPick the four-digit code.", (
        "the second node's edited instruction never reached the prompt it scores"
    )
    assert after["extract"]["prompt"] == before["extract"]["prompt"] == "Pull the amount.\n\nN", (
        "the first node's prompt moved, or rendered in another order than it declares"
    )
    assert after_key != before_key, "an edit on the second prompt node was filed with its parent"


def test_a_question_alone_tells_two_banks_apart() -> None:
    # A bank is its rows' content.
    asked_as = [[Sample(id=0, query="q", ground_truth="g", question=question)] for question in ("a", "b")]
    assert dataset_hash(asked_as[0]) != dataset_hash(asked_as[1]), (
        "two banks differing only in their question share one identity"
    )


def test_a_childs_delta_is_every_locus_it_moved_over_its_parent_each_at_its_empty_value() -> None:
    def point(fields: dict[str, str], shots: list[str], config: dict[str, Any]) -> OptSearchPoint:
        prompts = {"solve": NodePrompt(fields=fields, shots=shots)}
        return OptSearchPoint(prompts=prompts, pipeline_params=PipelineParams().with_nodes(config))

    parent = point({"persona": "P", "instruction": "I"}, ["s1"], {"solve": {"temperature": 0.0}})
    child = point({"instruction": "J"}, [], {"solve": {"max_tokens": 9}})
    delta = candidate_delta(child, parent)
    assert delta.moved == {
        Locus("solve", "persona"): "",
        Locus("solve", "instruction"): "J",
        Locus("solve", "shots"): (),
        Locus("solve", "temperature"): None,
        Locus("solve", "max_tokens"): 9,
    }, "a locus the child moved was missed, or an emptied one not at its empty value"
    assert (delta.prompt, delta.shots) == (
        {Locus("solve", "persona"): "", Locus("solve", "instruction"): "J"},
        {"solve": ()},
    ), "a prompt locus was read as config, or config as a prompt"
    assert set(delta.params) == {Locus("solve", "temperature"), Locus("solve", "max_tokens")}
    assert not candidate_delta(parent, parent), "a clone moved a locus"
    assert delta.signature() == candidate_delta(child, parent).signature()


def test_one_individual_under_two_scorers_files_under_two_keys_and_two_graders() -> None:
    # The form is spliced at render: one individual, never one cell under two forms.
    chain = pipeline_schema([PipelineNode(name="llm_only", kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True)])
    point = configured(prompted("llm_only", instruction="Tag the row."), chain)
    keys, graders = set(), set()
    for per_sample, labels in (
        ("label_match(predicted, ground_truth)", ("FALSE", "TRUE")),
        ("em_match(predicted, ground_truth)", None),
    ):
        laid = laid_reply_form(chain, reply_form(matcher_of(per_sample), labels))
        job = PointContext(schema=laid, framing=TaskDecomposition(), demo=[]).job(point)
        entry = archive_entry(job, dataset_hash="d", pipeline_schema=laid, cell_identity={})
        keys.add(entry.config_key)
        graders.add(auto_scorer_id(per_sample, None, judge_instrument=None))
    assert len(keys) == 2, "two scorers' forms filed one individual's cells under one key"
    assert len(graders) == 2, "two scorers grade under one id"
