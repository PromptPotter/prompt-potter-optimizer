from collections.abc import Collection, Mapping, Sequence
from typing import Any, Literal, NamedTuple

from promptpotter.application.datasets.authored import DatasetDefinition, load_dataset_campaign_config
from promptpotter.application.scoring.formula.compiler import scoring_contract_rows
from promptpotter.application.scoring.formula.matchers import reply_form
from promptpotter.domain.layer_fold import Layer, fold_layers, untyped_rule
from promptpotter.domain.opt_search_point import NodePrompt
from promptpotter.domain.pipeline_schema import (
    DEFAULT_PIPELINE,
    PHASE_PIPELINES,
    REPLY_FORM_FIELD,
    PipelineNode,
    ReplyForm,
    refuse_scorers_field,
)
from promptpotter.infrastructure.store.dataset_access import ORIGIN_FILE, declared_pipelines
from promptpotter.shared.errors import InputAuthor, OperatorInputError


def _authored_fields(dataset: DatasetDefinition, node: str, authored: object) -> dict[str, str]:
    if not isinstance(authored, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in authored.items()
    ):
        raise OperatorInputError(
            f"{_by(dataset)}: node {node!r} holds {authored!r}; a starting prompt is `{{field: text}}` under its node.",
            code="pipeline_config_invalid",
        )
    return dict(authored)


def origin_prompts(dataset: DatasetDefinition, steps: Collection[str]) -> dict[str, NodePrompt]:
    origin = dataset.origin
    return {node: NodePrompt(fields=_authored_fields(dataset, node, origin[node])) for node in steps if node in origin}


def declared_origin_prompts(dataset: DatasetDefinition, nodes: Sequence[PipelineNode]) -> dict[str, NodePrompt]:
    """Each a node takes (`PipelineNode.taking`)."""
    authored = origin_prompts(dataset, [node.name for node in nodes])
    for node in nodes:
        prompt = authored.get(node.name, NodePrompt())
        node.taking(prompt.fields, by=_by(dataset), author=InputAuthor.OPERATOR)
    return authored


def _by(dataset: DatasetDefinition) -> str:
    return f"{dataset.directory}/{ORIGIN_FILE}"


class HeldForm(NamedTuple):
    """An origin holding `REPLY_FORM_FIELD` where its scorer declares *form* (`held_form`)."""

    form: ReplyForm
    # The node Start lays the form on, as the definition alone names it; `None` where only its backend's graph does.
    scored: str | None


def held_form(dataset: DatasetDefinition) -> HeldForm | None:
    """Read off the definition, no backend asked: ``None`` where no origin node holds the field, its
    scorer declares no form (`Resolution.declared`), or Start takes no origin on the node it names (excluded)."""
    if not any(REPLY_FORM_FIELD in fields for fields in dataset.origin.values()):
        return None
    config = load_dataset_campaign_config(dataset)
    if (form := reply_form(scoring_contract_rows(config), None)) is None:
        return None
    scored = _scored_node(dataset.pipeline)
    return None if scored in config.exclude_nodes else HeldForm(form, scored)


def _scored_node(pipeline: Mapping[str, Any]) -> str | None:
    """`PipelineSchema.scored_node` as the definition names it: its walks replace the served ones, its chain's last
    bears a prompt, none of its nodes runs beside it; it assumes no served node fires on its own (`fired_on`)."""
    walks = declared_pipelines(pipeline)
    nodes = pipeline.get("nodes") or {}
    chain = walks.get(DEFAULT_PIPELINE) or []
    phased = {n for walk in PHASE_PIPELINES for n in walks.get(walk, ())}
    fired = {n for n, block in nodes.items() if isinstance(block, dict) and block.get("fired_on")}
    if not chain or (phased | fired) - set(chain):
        return None
    last = nodes.get(chain[-1])
    return chain[-1] if isinstance(last, dict) and "prompt_info" in last else None


def proven_origin(dataset: DatasetDefinition) -> bool:
    """Its origin beside its scorer's form, as Start takes it (`refuse_scorers_field`), read off the
    definition alone, where no campaign resolved it (`pipeline_resolve.py::refuse_origin_as_resolved`
    reads one that did); ``False`` where only its backend's graph names the node the form is laid on."""
    if (held := held_form(dataset)) is None:
        return True
    if held.scored is None:
        return False
    fields = dataset.origin.get(held.scored, {})
    refuse_scorers_field(fields, held.form, node=held.scored, by=_by(dataset), author=InputAuthor.OPERATOR)
    return True


StartLayer = Literal["served", "dataset"]


class StartingPrompts(NamedTuple):
    prompts: dict[str, NodePrompt]
    # The layers that laid any field, in fold order.
    laid_by: tuple[StartLayer, ...]


def starting_prompts(dataset: DatasetDefinition | None, nodes: Sequence[PipelineNode]) -> StartingPrompts:
    """Each node's served start (`NodePromptInfo.start`) with the dataset's ``origin.yaml`` laid
    over it, field by field."""
    served = {n.name: n.prompt_info.start for n in nodes if n.prompt_info and n.prompt_info.start}
    authored = {} if dataset is None else declared_origin_prompts(dataset, nodes)
    layers: tuple[Layer[StartLayer], ...] = (
        Layer("served", served),
        Layer("dataset", {node: dict(p.fields) for node, p in authored.items()}),
    )
    folded = fold_layers(untyped_rule, layers)
    stamped = set(folded.stamps.values())
    return StartingPrompts(
        {node: NodePrompt(fields=fields) for node, fields in folded.document.items()},
        tuple(layer.name for layer in layers if layer.name in stamped),
    )
