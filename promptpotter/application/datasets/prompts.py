from collections.abc import Collection, Mapping, Sequence
from typing import Any, NamedTuple

from promptpotter.application.datasets.authored import DatasetDefinition, load_dataset_campaign_config
from promptpotter.application.scoring.formula.compiler import fitness_rows
from promptpotter.application.scoring.formula.matchers import reply_form
from promptpotter.domain.cycle_config import CycleConfig
from promptpotter.domain.opt_search_point import Author, IndividualLineage, NodePrompt, OptSearchPoint, wrote
from promptpotter.domain.pipeline_schema import (
    DEFAULT_PIPELINE,
    PHASE_PIPELINES,
    REPLY_FORM_FIELD,
    PipelineNode,
    ReplyForm,
    refuse_scorers_field,
)
from promptpotter.infrastructure.store.dataset_access import ORIGIN_FILE, declared_pipelines
from promptpotter.shared.errors import InputAuthor


def origin_prompts(dataset: DatasetDefinition, steps: Collection[str]) -> dict[str, NodePrompt]:
    origin = dataset.origin
    return {node: NodePrompt(fields=dict(origin[node])) for node in steps if node in origin}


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
    """An origin holding `REPLY_FORM_FIELD` where its evaluator declares *form* (`held_form`)."""

    form: ReplyForm
    # The node Start lays the form on, as the definition alone names it; `None` where only its backend's graph does.
    scored: str | None


def held_form(dataset: DatasetDefinition) -> HeldForm | None:
    """Read off the definition, no backend asked: ``None`` where no origin node holds the field, its
    evaluator declares no form (`Resolution.declared`), or Start takes no origin on the node it names (excluded)."""
    if not any(REPLY_FORM_FIELD in fields for fields in dataset.origin.values()):
        return None
    config = load_dataset_campaign_config(dataset)
    if (form := reply_form(fitness_rows(config), None)) is None:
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
    """Its origin beside its evaluator's form, as Start takes it (`refuse_scorers_field`), read off the
    definition alone, where no campaign resolved it (`pipeline_resolve.py::refuse_origin_as_resolved`
    reads one that did); ``False`` where only its backend's graph names the node the form is laid on."""
    if (held := held_form(dataset)) is None:
        return True
    if held.scored is None:
        return False
    fields = dataset.origin.get(held.scored, {})
    refuse_scorers_field(fields, held.form, node=held.scored, by=_by(dataset), author=InputAuthor.OPERATOR)
    return True


def starting_point(dataset: DatasetDefinition, nodes: Sequence[PipelineNode], cycle: CycleConfig) -> OptSearchPoint:
    """C0's prompts, their writers its lineage: as the line's last start that stated them (`CycleConfig.origin`), else
    each node's served start (`NodePromptInfo.start`), the dataset's ``origin.yaml`` laid over it, field by field."""
    written = next((s.start.written for s in reversed(cycle.spans) if s.start and s.start.written), [])
    if cycle.origin is not None:
        laid = cycle.origin.origin_prompts
    else:
        served = {n.name: NodePrompt(fields=info.start) for n in nodes if (info := n.prompt_info) and info.start}
        own = declared_origin_prompts(dataset, nodes)
        laid = served | {n: NodePrompt(fields={**served.get(n, p).fields, **p.fields}) for n, p in own.items()}
        # An upload's origin is its definition's own, and its start says who wrote that (`draft_pipeline`).
        over = written or wrote(Author(kind="dataset", name=dataset.name), served, laid)
        written = [*wrote(Author(kind="backend", name=dataset.connector), {}, served), *over]
    return OptSearchPoint(prompts=laid, lineage=IndividualLineage(variations=written))
