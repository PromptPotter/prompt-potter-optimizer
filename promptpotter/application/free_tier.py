"""The free tier: what a free account may run, read off its install's `free_tier.yaml` and its
catalogue's menu."""

import functools
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any, NamedTuple

from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.free_tier_file import FREE_TIER_ADAPTER, FreeTier
from promptpotter.domain.layer_fold import Folded, Layer, leaves
from promptpotter.domain.pipeline_params import NODES_PATH, NodeCall
from promptpotter.domain.pipeline_schema import ParamLayer, PipelineNode, PipelineSchema
from promptpotter.domain.spend import draws_coupon
from promptpotter.infrastructure.llm.registry import menu, providers
from promptpotter.infrastructure.llm.wallet import cells_paid_by, provider_send
from promptpotter.infrastructure.store.io import read_yaml
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores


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
    # Whether a place's sends (`CallLabel.place`) on a provider draw it: an optimizer node on its own key is unfenced.
    draws: Callable[[str, str], bool]
    # The tier as the fence read it.
    tier: FreeTier
    # Each model on it, with its levels at that seat, lowest first (`registry.py::menu`).
    task_models: Mapping[str, tuple[str, ...]]
    optimizer_models: Mapping[str, tuple[str, ...]]


def free_fence(
    stores: Stores, connector: Connector, keys: Mapping[str, str], calls: Iterable[tuple[str, NodeCall]] | None
) -> FreeFence | None:
    """``None`` off the free tier (`on_free_tier`), and where nothing the run sends draws the coupon. The task is fenced
    where its cells, sending as its nodes' *calls* name on *keys*, draw it; ``None`` binds no node: any provider may be
    sent on."""
    if not on_free_tier(stores):
        return None
    named = [("", NodeCall(provider=provider)) for provider in providers()] if calls is None else calls
    fence = FreeFence(
        task=draws_coupon(cells_paid_by(connector, named, stores=stores, laid=keys)),
        draws=lambda place, provider: draws_coupon(provider_send(stores, keys, place, provider).payer),
        tier=free_tier(stores.root),
        task_models={m: levels for m, levels in menu(stores.root.home, "task").items() if levels},
        optimizer_models={m: levels for m, levels in menu(stores.root.home, "optimizer").items() if levels},
    )
    return fence if fence.task or any(fence.draws(at, name) for at in ("", *keys) for name in providers()) else None


def free_tier_layers(
    config: CampaignConfig,
    folded: Folded[ParamLayer],
    roster: Collection[str],
    schema: PipelineSchema | None,
    fence: FreeFence,
) -> list[Layer[ParamLayer]]:
    """The tier's campaign, less the settings of an optimizer node *roster* lacks, plus per fenced task node of *schema*
    (``None`` reads no node) each searched axis narrowed to what the tier takes, over no value *folded* holds as typed:
    that runs or is refused (`preflight.py::refuse_off_tier`)."""
    bounds = {} if schema is None else {"optimizer_narrowing": _bounded_narrowing(config, schema, fence)}
    return [
        Layer("free_tier", functools.reduce(lambda held, key: {key: held}, reversed(path[:-1]), {path[-1]: value}))
        for at, value in leaves("", {**fence.tier.campaign, **bounds}).items()
        if folded.stamps.get(path := tuple(at.split("."))) != "campaign"
        and (path[:2] != NODES_PATH or path[2] in roster)
    ]


def _bounded_narrowing(config: CampaignConfig, schema: PipelineSchema, fence: FreeFence) -> dict[str, Any]:
    space = config.searched(schema)
    narrowing: dict[str, Any] = {}
    for node, _, levels in _bounded_nodes(config, space, fence):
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
    return narrowing


def free_tier_overlay(config: CampaignConfig, schema: PipelineSchema, fence: FreeFence | None) -> dict[str, NodeCall]:
    """The `free_tier` param layer (`pipeline_schema.py::ParamLayer`), which what is typed lies over: per fenced task
    node of *schema*, the model it launches on where its own is another, and that model's lowest level where its own
    sets none for it."""
    out: dict[str, NodeCall] = {}
    for node, model, levels in () if fence is None else _bounded_nodes(config, schema, fence):
        own = node.current_config
        moved = {} if own.model == model else {"model": model}
        level = {"reasoning_effort": levels[0]} if moved or own.reasoning_effort is None else {}
        out[node.name] = NodeCall.model_validate(moved | level)
    return out


def declared_call(config: CampaignConfig, node: PipelineNode) -> NodeCall:
    """What *node* calls as declared, *config*'s own picks laid: read before the tier's layer."""
    return node.current_config.model_copy(update=config.pipeline_overlay.get(node.name, NodeCall()).laid_keys())


def _bounded_nodes(
    config: CampaignConfig, schema: PipelineSchema, fence: FreeFence
) -> Iterator[tuple[PipelineNode, str, tuple[str, ...]]]:
    """Each fenced llm node of *schema* on a task model of the tier: that model, the tier's first where the node
    declares one off the tier and *config* names none, and its levels."""
    offered = fence.task_models if fence.task else {}
    for node in schema.declared_nodes:
        model = str(declared_call(config, node).model)
        if model not in offered and config.pipeline_overlay.get(node.name, NodeCall()).model is None:
            model = next(iter(offered), model)
        if node.is_llm and (levels := offered.get(model)):
            yield node, model, levels
