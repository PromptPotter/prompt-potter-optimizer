"""Rules of a check-in's draft (`domain/checkin_draft.py`, `application/datasets/draft_campaign.py`): the axis an
upload searches, the keys a mint refuses, and a finding the draft cannot take."""

import pytest
from offline_world import LLM_ONLY_NODE

from promptpotter.application.bench.task_context import CheckinOutput, OriginFinding
from promptpotter.application.datasets.authored import with_node_templates
from promptpotter.application.datasets.draft_campaign import draft_modes, upload_pipeline_json
from promptpotter.application.datasets.draft_patch import _authored_contract
from promptpotter.application.datasets.origin_resolve import raised_commands
from promptpotter.application.pipeline_resolve import ServedPipeline
from promptpotter.application.preflight import refuse_off_contract
from promptpotter.connectors import CONNECTORS, upload_connector
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.draft_edit import NodeOutputEdit
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.shared.errors import PayloadInvalidError


def test_an_upload_searches_the_model_axis_its_connectors_menu_bounds() -> None:
    # An upload searches the `model` axis TermNorm serves, bounded by its connector's menu.
    uploads = upload_connector().uploads
    assert uploads is not None
    served_termnorm = ServedPipeline(
        CONNECTORS.get("termnorm"),
        None,
        {"nodes": {"llm_only": LLM_ONLY_NODE}, "pipelines": {"llm_only": ["llm_only"]}},
        frozenset(),
    )
    upload_graph = parse_pipeline_response(
        served_termnorm.over(with_node_templates(upload_pipeline_json(CONNECTORS.get("termnorm"), None, {})))
    )
    answering = upload_graph.get_node("llm_only")
    assert answering is not None and "model" in answering.param_keys, (
        "an upload closed the model axis its backend serves"
    )
    assert upload_graph.model_options(answering) == list(uploads.available_models), (
        "the upload's menu does not bound the model axis L1 searches"
    )


def test_a_key_a_nodes_door_does_not_read_is_refused_at_the_mint() -> None:
    # TermNorm 11b1dbe's `accepts`: only `llm_only` reads `answer_fields` and `response_format`.
    shared = ["prompt", "output_schema", "structured_output_mode", "route_order", "seed", "top_p"]
    schema = parse_pipeline_response(
        {
            "nodes": {
                "llm_ranking": {
                    "type": "llm",
                    "config": {"provider": "p", "model": "m"},
                    "prompt_info": {"fields": ["instruction"]},
                    "accepts": [*shared, "reasoning_effort"],
                },
                "llm_only": {
                    "type": "llm",
                    "config": {"provider": "p", "model": "m", "response_format": "text"},
                    "prompt_info": {"fields": ["instruction"]},
                    "accepts": [*shared, "answer_fields"],
                },
            }
        }
    )
    ranking, only = schema.get_node("llm_ranking"), schema.get_node("llm_only")
    assert ranking is not None and only is not None
    assert "response_format" not in ranking.param_keys, "an axis its door refuses is offered"
    assert "response_format" in only.param_keys, "the axis its door reads is not offered"
    answer_schema = {"type": "object", "properties": {"reasoning": {"type": "string"}, "answer": {"type": "string"}}}

    def minted(node: str, answer_fields: list[str] | None) -> None:
        edit = NodeOutputEdit(node=node, output_schema=answer_schema, answer_fields=answer_fields)
        declared = schema.get_node(node)
        assert declared is not None
        overlay = _authored_contract({}, PipelineParams(), edit, declared)["pipeline_overlay"]
        refuse_off_contract(PipelineParams.model_validate(overlay), schema)

    with pytest.raises(PayloadInvalidError):
        minted("llm_ranking", ["answer"])
    minted("llm_ranking", None)  # inferred, never laid where the door refuses it
    minted("llm_only", ["answer"])


def test_a_check_in_offers_each_chain_under_one_mode_name() -> None:
    # Two names for one chain: a pick of the second read back as the first, a 200 undone.
    for declaration, offered in (
        ({"nodes": {"llm_only": {}}, "pipelines": {"llm_only": ["llm_only"]}}, {"default": ["llm_only"]}),
        ({"nodes": {"a": {}, "b": {}}, "pipelines": {"b_only": ["b"]}}, {"default": ["a", "b"], "b_only": ["b"]}),
    ):
        assert draft_modes(declaration) == offered, f"{declaration} offered a chain twice"


# ---------------------------------------------------------------------------
# A dropped origin finding is served with its reason
# ---------------------------------------------------------------------------


def test_a_finding_the_draft_cannot_take_is_refused_by_its_reason() -> None:
    # A finding dropped without a word leaves the turn's `degraded_cause` silent on paid output.
    draft = DraftFile(
        slug="s",
        n_samples=1,
        sample_preview=(),
        basis=DatasetBasis(dataset="s"),
        config={},
        raw_task_description=None,
        created_at="",
        updated_at="",
        headers=("q", "a"),
        column_query=None,
        column_ground_truth=None,
        first_blank_row={},
        field_provenance={},
        origin_prompts={},
        decomposed_task_context={},
        answer_terms=(),
        resolver_ran=False,
    )
    dropped = [
        OriginFinding(field="no.such", proposed_value="q", confidence="high", evidence="row 1"),
        OriginFinding(field="column.query", proposed_value="q", confidence="high", evidence=" "),
        OriginFinding(field="column.query", proposed_value="b", confidence="high", evidence="r1"),
    ]
    raised, refused = raised_commands(
        draft, CheckinOutput(task_intent="map", answer_format="a label", findings=dropped)
    )
    assert (raised, len(refused)) == ([], 3), f"a finding was dropped unsaid: {refused}"
