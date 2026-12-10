"""Rules of a chain of two prompt nodes (`domain/pipeline_schema.py`): what L1's wire offers, what a layout lays
back, and what a member knowing one prompt is refused."""

import random

import pytest
from factories import PROMPT_INFO, fact_root, pipeline_schema
from pydantic import ValidationError

from promptpotter.application.bench.children import carried_writes
from promptpotter.application.optimizer_contract import unfit_pipeline
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.optimizers.potter.dispatch.bundle import offers_param
from promptpotter.application.optimizers.potter.dispatch.l1_wire_schema import build_l1_response_schema
from promptpotter.application.optimizers.potter.dispatch.layout import (
    NODE_LAYOUTS,
    edit_layout,
    resolve_layout_override,
)
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.pipeline_schema import (
    SCHEMA_RENAME_PARAM,
    NodeKind,
    NodePromptInfo,
    NodeSearchNarrowing,
    PipelineNode,
    PipelineSchema,
)


def _two_prompt_nodes() -> PipelineSchema:
    return pipeline_schema(
        [
            PipelineNode(name="draft", kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True),
            PipelineNode(
                name="review",
                kind=NodeKind.LLM,
                prompt_info=NodePromptInfo(fields=("instruction", "rubric"), rewrite_field="instruction"),
                tunes_llm=True,
            ),
        ]
    )


def test_l1s_wire_offers_the_roster_the_second_prompt_node_declares() -> None:
    # A SECOND prompt node, on a roster of its own, is written as the first is.
    two = _two_prompt_nodes()
    wire = build_l1_response_schema(two, field_names={}, length_budget=800)
    edits = wire["properties"]["variants"]["items"]["properties"]["edits"]
    offered = {at for at in edits["items"]["properties"]["at"]["enum"] if at.startswith("review.")}
    assert offered == {"review.instruction", "review.rubric"}, (
        "L1 was offered another roster than the second prompt node declares"
    )


def test_a_layout_laid_back_from_its_carried_edit_is_itself_on_every_node() -> None:
    # 9,000 random move-edits, each on the last one's layout: the form every overlay, steer and
    # lever carries (`NodeLayoutSpec.edit`), resolved on the floor, is that layout again.
    rng = random.Random(14)
    for node, spec in NODE_LAYOUTS.items():
        layout, panels = spec.floor, sorted(spec.possible)
        for _ in range(9000 // len(NODE_LAYOUTS)):
            moves: dict[str, list[str]] = {}
            for panel in rng.sample(panels, rng.randint(1, 4)):
                moves.setdefault(rng.choice(spec.regions), []).append(panel)
            laid, _ = edit_layout(moves, spec, base=layout)
            assert laid is not None, f"{node}: a move-edit {moves} was refused"
            back = resolve_layout_override(node, spec.edit(laid))
            assert back == (laid, []), f"{node}: {moves} on {layout} laid back as {back}"
            layout = laid


def test_a_nested_lever_is_offered_only_on_a_node_the_wire_can_graft_it_on() -> None:
    # The catalogue, the critique's axes and the wire all ask `offers_param`; the wire grafts a
    # layout or a rename only on a `NODE_LAYOUTS` node, so a non-potter target is offered neither.
    for name in ("solve", "l1_generate"):
        node = PipelineNode(name=name, kind=NodeKind.LLM, tunes_llm=True)
        schema = pipeline_schema([node])
        for param, unlocked in (("layout", False), (SCHEMA_RENAME_PARAM, False), (SCHEMA_RENAME_PARAM, True)):
            offered = offers_param(schema, node, param, schema_field_rename=unlocked)
            grafts = name in NODE_LAYOUTS and (param == "layout" or unlocked)
            assert offered == grafts, f"{name}.{param} (unlocked={unlocked}) offered={offered}"


def test_a_member_knowing_one_prompt_is_refused_pre_spend_on_a_chain_of_two() -> None:
    two = _two_prompt_nodes()
    gepa = select_optimizer(bench_choice("gepa"), fact_root())
    capo = select_optimizer(bench_choice("capo"), fact_root())
    assert unfit_pipeline(capo, two, "termnorm") is not None, (
        "a member rewriting the one prompt node was admitted on a chain of two"
    )
    assert unfit_pipeline(gepa, two, "termnorm") is None, "GEPA was refused a chain it can walk"


def test_only_a_held_prompt_field_withdraws_it_from_l1() -> None:
    # The shipped defaults' config-axis narrowing leaves every prompt field to L1; only
    # `prompt_fields_held` withdraws one, and a surface with nothing open is refused pre-spend.
    two = _two_prompt_nodes()
    gepa = select_optimizer(bench_choice("gepa"), fact_root())
    axes_only = two.narrow(
        {"review": NodeSearchNarrowing(param_keys=["temperature", "max_tokens", "reasoning_effort"])}
    )
    axes_review = axes_only.get_node("review")
    assert axes_review is not None and axes_review.open_prompt_fields == ["instruction", "rubric"], (
        "a config-axis narrowing withdrew a prompt field from L1"
    )
    one_held = two.narrow({"review": NodeSearchNarrowing(prompt_fields_held=["rubric"])})
    review = one_held.get_node("review")
    assert review is not None and review.open_prompt_fields == ["instruction"], (
        "a held prompt field withdrew another than itself"
    )
    # The child door refuses an optimizer's child the held field; the operator who held it writes it.
    both = {Locus("review", "rubric"): "x", Locus("review", "instruction"): "y"}
    held_writes, _, held_refusals = carried_writes(one_held, writer="llm", prompt_loci=both, overlay={}, demo=())
    assert list(held_writes) == [Locus("review", "instruction")], "a held field was written"
    assert [(f.axis, f.reason) for f in held_refusals] == [("review.rubric", "forbidden_axis")], (
        "a held field's write carried no refusal"
    )
    authored, _, authored_refusals = carried_writes(one_held, writer="operator", prompt_loci=both, overlay={}, demo=())
    assert (list(authored), authored_refusals) == (list(both), []), (
        "the operator's own arm was refused the field they held"
    )
    # An operator's arm (`round.py::author_arm`) still writes nothing off the roster.
    stray = {Locus("review", "persona"): "x", Locus("ghost", "rubric"): "x"}
    _, _, off_roster = carried_writes(one_held, writer="operator", prompt_loci=stray, overlay={}, demo=())
    assert sorted(str(f.axis) for f in off_roster) == ["ghost", "review.persona"], (
        "an operator's arm writing off the roster was measured"
    )
    all_held = two.narrow(
        {
            n.name: NodeSearchNarrowing(param_keys=[], prompt_fields_held=list(n.prompt_fields))
            for n in two.declared_nodes
        }
    )
    assert unfit_pipeline(gepa, all_held, "termnorm") is not None, (
        "a campaign leaving its optimizer nothing to edit was admitted"
    )


def test_a_whole_prompt_rewrite_lands_in_the_slot_the_node_declares() -> None:
    two = _two_prompt_nodes()
    gepa = select_optimizer(bench_choice("gepa"), fact_root())
    rubric_only = pipeline_schema(
        [PipelineNode(name="review", kind=NodeKind.LLM, prompt_info=NodePromptInfo(fields=("rubric",)), tunes_llm=True)]
    )
    # A whole-prompt rewrite lands in the slot the node declares: none, or a held one, refuses.
    unslotted = unfit_pipeline(gepa, rubric_only, "termnorm")
    assert unslotted is not None, "a peer was admitted on a node declaring no slot"
    slot_held = two.narrow({"review": NodeSearchNarrowing(prompt_fields_held=["instruction"])})
    assert unfit_pipeline(gepa, slot_held, "termnorm") is not None, (
        "a peer was admitted to rewrite a slot its campaign holds"
    )
    with pytest.raises(ValidationError):
        NodePromptInfo(fields=("rubric",), rewrite_field="instruction")
