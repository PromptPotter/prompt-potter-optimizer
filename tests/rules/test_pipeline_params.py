"""Rules of the carrier's calls (`domain/pipeline_params.py`): a fold leaves the contract it read as declared."""

from typing import Any, cast

from factories import fact_root, pipeline_schema

from promptpotter.application.pipeline_resolve import ParamLayers
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode, description_key


def test_a_nested_fields_description_folds_into_the_contract_it_names() -> None:
    amount_items: dict[str, Any] = {"type": "object", "properties": {"amount": {"type": "string"}}}
    invoice = {"lines": {"type": "array", "items": amount_items}, "total": {"type": "number"}}
    nested = pipeline_schema(
        [
            PipelineNode(
                name="llm_only",
                kind=NodeKind.LLM,
                current_config=NodeCall.model_validate(
                    {"model": "m", "output_schema": {"type": "object", "properties": invoice}}
                ),
                tunes_llm=False,
            )
        ]
    )
    declared = cast(Any, nested.get_node("llm_only")).current_config.laid_keys()
    edited = {"llm_only": {**declared, description_key("lines.amount"): "Net, in CHF."}}
    ParamLayers(nested, fact_root().home, {"evolved": edited}).fold()
    assert "description" not in amount_items["properties"]["amount"], (
        "the fold mutated the declared schema it read: the parent individual still holds it"
    )
