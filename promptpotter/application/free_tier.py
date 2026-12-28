"""The free tier: what a free account may run, read off its install's `free_tier.yaml` and its
catalogue's menu."""

import functools
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any, NamedTuple

from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.free_tier_file import FREE_TIER_ADAPTER, FreeTier
from promptpotter.domain.layer_fold import Layer
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import ParamLayer, PipelineNode, PipelineSchema
from promptpotter.domain.spend import draws_coupon
from promptpotter.infrastructure.llm.registry import menu, providers
from promptpotter.infrastructure.llm.wallet import cells_paid_by, paying_key
from promptpotter.infrastructure.store.io import read_yaml
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError, PayloadInvalidError, PlainAct


def free_tier(root: Root) -> FreeTier:
    """*root*'s own copy where its operator edits one, else the shipped one: read each time, so an
    edit holds from the next check."""
    shipped = PACKAGE_ROOT / "assets" / "free_tier.yaml"
    return FREE_TIER_ADAPTER.validate_python(read_yaml(root.shadow(Path(shipped.name), shipped)))


def on_free_tier(stores: Stores) -> bool:
    """The box's DEFAULT coupon: the host and a hand-granted account are outside it, and a delegate stands where its
    delegator's account does. What the tier binds of a run is `free_fence`'s."""
    return not stores.identity.host and stores.grant.load() is None


def tier_ceiling(stores: Stores) -> float | None:
    """The USD one launch may hold on the free tier: an admission bound (`money_admit.py::capped`),
    so no operator axis lifts it. ``None`` off it."""
    return free_tier(stores.root).ceiling_usd if on_free_tier(stores) else None


class FreeFence(NamedTuple):
    """What the tier binds of a run: only what draws the host's coupon."""

    # The target's nodes, where its connector's cells draw the coupon.
    task: bool
    # The providers whose sends draw it: an optimizer node on any other is unfenced.
    providers: frozenset[str]
    # The tier as the fence read it.
    tier: FreeTier
    # Each model on it, with its levels at that seat, lowest first (`registry.py::menu`).
    task_models: Mapping[str, tuple[str, ...]]
    optimizer_models: Mapping[str, tuple[str, ...]]


def free_fence(stores: Stores, connector: Connector, calls: Iterable[NodeCall] | None) -> FreeFence | None:
    """``None`` off the free tier (`on_free_tier`). The task is fenced where its cells, sending as its
    nodes' *calls* name, draw the coupon; ``None`` binds no node, so any provider may be sent on."""
    if not on_free_tier(stores):
        return None
    keys = stores.api_keys.load()
    named = providers() if calls is None else [connector.priced_as(call, stores.root.home)[1] for call in calls]
    return FreeFence(
        task=draws_coupon(cells_paid_by(connector, named, stores=stores)),
        providers=frozenset(
            provider
            for provider in providers()
            if (key := paying_key(keys, provider)) is not None and draws_coupon(key.paid_by)
        ),
        tier=free_tier(stores.root),
        task_models={m: levels for m, levels in menu(stores.root.home, "task").items() if levels},
        optimizer_models={m: levels for m, levels in menu(stores.root.home, "optimizer").items() if levels},
    )


def free_tier_layers(schema: PipelineSchema | None, fence: FreeFence) -> list[Layer[ParamLayer]]:
    """The tier's layer where anything the run sends draws the coupon, plus per fenced task node of *schema* each
    searched axis narrowed to its model's levels within what the node permits (the model axis to the tier's models).
    ``None`` reads no node; what an unset param launches at is `free_tier_overlay`'s."""
    if not fence.task and not fence.providers:
        return []
    layers: list[Layer[ParamLayer]] = [Layer("free_tier", fence.tier.campaign)]
    if schema is not None and fence.task:
        layers.append(Layer("free_tier", functools.partial(_bounded_narrowing, schema, fence)))
    return layers


def _bounded_narrowing(schema: PipelineSchema, fence: FreeFence, laid: Mapping[str, Any]) -> dict[str, Any]:
    config = CampaignConfig.model_validate(laid)
    space = config.searched(schema)
    narrowing: dict[str, Any] = {}
    for node, _, _, levels in _bounded_nodes(config, space, fence):
        allowed: dict[str, list[str]] = {}
        if "reasoning_effort" in node.param_keys:
            kept = node.param_allowed_values.get("reasoning_effort", levels)
            allowed["reasoning_effort"] = [level for level in levels if level in kept]
        # A searched model axis offers the tier's models that admit every level searched beside them: Start
        # refuses none it offered.
        if "model" in node.param_keys:
            options, searched = space.model_options(node), set(allowed.get("reasoning_effort", ()))
            allowed["model"] = [
                m for m, admits in fence.task_models.items() if m in options and searched <= set(admits)
            ]
        narrowing[node.name] = {key: {"allowed": values} for key, values in allowed.items()}
    return {"optimizer_narrowing": narrowing}


def free_tier_overlay(config: CampaignConfig, schema: PipelineSchema, fence: FreeFence | None) -> dict[str, NodeCall]:
    """The `free_tier` param layer (`pipeline_schema.py::ParamLayer`): per fenced task node of
    *schema*, the model `_bounded_nodes` launches where the node's own is off the tier, and that
    model's lowest level where nothing chosen for it sets one."""
    if fence is None or not fence.task:
        return {}
    return {
        node.name: NodeCall.model_validate(
            {
                **({} if node.current_config.model == model else {"model": model}),
                **({} if "reasoning_effort" in cfg else {"reasoning_effort": levels[0]}),
            }
        )
        for node, model, cfg, levels in _bounded_nodes(config, schema, fence)
    }


def declared_call(config: CampaignConfig, node: PipelineNode) -> NodeCall:
    """What *node* calls as declared, *config*'s own picks laid: read before the tier's layer."""
    return node.current_config.model_copy(update=config.pipeline_overlay.get(node.name, NodeCall()).laid_keys())


def _bounded_nodes(
    config: CampaignConfig, schema: PipelineSchema, fence: FreeFence
) -> Iterator[tuple[PipelineNode, str, dict[str, Any], tuple[str, ...]]]:
    """Each llm node of *schema* on a task model of the tier: that model, the tier's first where the node declares
    one off the tier and *config* names none; the config chosen for it (the node's own beside its own model);
    and the model's levels."""
    offered = fence.task_models
    first = next(iter(offered), None)
    for node in schema.declared_nodes:
        laid = config.pipeline_overlay.get(node.name, NodeCall()).laid_keys()
        call = declared_call(config, node)
        model = str(call.model)
        if model not in offered and "model" not in laid and first is not None:
            model, chosen = first, laid
        else:
            chosen = call.laid_keys()
        if node.is_llm and (levels := offered.get(model)):
            yield node, model, chosen, levels


def outside_free_tier(
    calls: Sequence[tuple[str, NodeCall]], pipeline_params: PipelineParams, space: PipelineSchema, fence: FreeFence
) -> list[str]:
    """What the run could send on the coupon, launched or searched, that the tier does not list:
    its *calls* (`ManifestSelection.model_calls`), and its params over the *space* it searches."""
    task = fence.task
    out = [f"the node {s}" for s in (pipeline_params.steps or () if task else ()) if s not in fence.tier.task_nodes]
    for node, cfg in pipeline_params.nodes.items() if task else ():
        if not (model := cfg.model):
            continue
        declared = space.get_node(node)
        searched = set() if declared is None else declared.param_keys
        models = [model]
        if declared is not None and "model" in searched:
            models += space.model_options(declared)
        for m in dict.fromkeys(models):
            if (levels := fence.task_models.get(m)) is None:
                out.append(f"the task model {m}")
                continue
            values = [cfg.reasoning_effort or "default"] if m == model else []
            if declared is not None and "reasoning_effort" in searched:
                values += space.param_options(declared, "reasoning_effort", model=m) or ["any"]
            out += [f"reasoning_effort {v} on {m}" for v in values if v not in levels]
    # A judge runs on the box's models under the optimizer's bar: one table, one rule.
    for role, called in calls:
        if called.provider not in fence.providers:
            continue
        model = called.answered_by()[1]
        if (levels := fence.optimizer_models.get(model)) is None:
            out.append(f"the {role} model {model}")
        elif (level := called.reasoning_effort or "default") not in levels:
            out.append(f"reasoning_effort {level} on the {role} model {model}")
    return list(dict.fromkeys(out))


def outside_free_tier_refusal(outside: Sequence[str], tier: FreeTier) -> PayloadInvalidError | None:
    """A sentence per pick outside the tier, then the ask; its two doors are its acts, as links."""
    if outside:
        said = " ".join(f"{w[:1].upper()}{w[1:]} is not part of the free tier yet." for w in outside)
        return OperatorInputError(
            f"{said} Ask for it in an issue or a LinkedIn message.",
            code="not_on_free_tier",
            next_acts=(PlainAct(reads=f"{settings.BRAND_DOCS_URL}/issues"), PlainAct(reads=tier.ask.linkedin)),
        )
    return None
