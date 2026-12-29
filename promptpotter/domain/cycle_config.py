"""What one cycle runs: its chain's starts laid over its campaign's declaration."""

import functools
from collections.abc import Mapping, Sequence
from typing import Any

from pydantic import JsonValue

from promptpotter.domain.arms import ArmState, Cut, Measured, Measuring, Proposed
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig
from promptpotter.domain.evaluator import BoundValue
from promptpotter.domain.layer_fold import Folded, Layer, fold_layers, laid_by
from promptpotter.domain.opt_search_point import NodePrompt
from promptpotter.domain.pipeline_overlay import steers_disallowed_model
from promptpotter.domain.pipeline_params import NODES_PATH, PipelineParams
from promptpotter.domain.pipeline_schema import ParamLayer
from promptpotter.domain.pool import PoolEntry
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.domain.records.run_wiring import EvaluatorBoundRecord, PayersRecord
from promptpotter.domain.strict_model import FrozenModel


class LaidSpan(FrozenModel):
    """One ledger of a cycle's chain: its own start as asked, the ``rows=origin`` values it bound and the keys a resume
    moved it onto. A fork's start
    is laid over what its cut read: the mint's own (*cut*) and its parent's span as it stood then (*candidate*, the
    arm the ask named)."""

    start: CycleStart | None
    bound: EvaluatorBoundRecord | None = None
    cut: CutRead | None = None
    candidate: ArmState | None = None
    blocks: tuple[PoolEntry, ...] | None = None
    payers: PayersRecord | None = None

    @property
    def walked(self) -> Measuring | Cut | Measured | None:
        """Its named candidate, where it ran a config of its own: a proposal never did."""
        return None if isinstance(self.candidate, Proposed) else self.candidate

    @property
    def origin_prompts(self) -> dict[str, NodePrompt]:
        """C0's prompts as the start states them, over its named candidate's."""
        if self.start is None:
            return {}
        return {**(self.candidate.individual.prompts if self.candidate else {}), **self.start.origin_prompts}

    @functools.cached_property
    def edit(self) -> dict[str, dict[str, JsonValue]]:
        """The node values the start sets, a ``null`` the clear."""
        return {} if self.start is None else self.start.config.block("pipeline_overlay")

    @functools.cached_property
    def nodes(self) -> list[dict[str, dict[str, Any]]]:
        """The node documents the start lays, in order: its named candidate's, where it walked, then the edit."""
        ran = [PipelineParams.model_validate(arm.resolved_params).laid_nodes] if (arm := self.walked) else []
        return [*ran, self.edit]

    def layers(self) -> list[Layer[str]]:
        """What it lays of the config, its node values apart (`nodes`); a rounds axis the ask names
        wins over what its cut left, ``0`` and a lift included."""
        paid = [] if self.payers is None else [Layer("start", {"keys": self.payers.keys})]
        if self.start is None:
            return paid
        left = {} if self.cut is None or self.cut.rounds is None else {"budget": {"rounds": self.cut.rounds}}
        own = {key: value for key, value in self.start.config.stated.items() if key != "pipeline_overlay"}
        return [Layer("start", {"optimization": left}), Layer("start", own), *paid]


def is_node_knob(path: tuple[str, ...]) -> bool:
    """An optimizer node's config key (`pipeline_params.py::node_config_path`)."""
    return len(path) == 5 and path[:2] == NODES_PATH


class CycleConfig(FrozenModel):
    """What one cycle runs: its chain's spans laid in order over the declaration, each child's over
    its parent's, so no reader lays a part of one again. Built by ``laid`` alone."""

    config: CampaignConfig
    # One per ledger of the cycle's chain, its root's first and its own last.
    spans: tuple[LaidSpan, ...]
    # The node documents its line's starts lay, in order.
    start_nodes: list[dict[str, dict[str, Any]]]
    # Each path a start of the line laid.
    start_laid: frozenset[tuple[str, ...]]

    @classmethod
    def laid(cls, declared: CampaignConfig, spans: Sequence[LaidSpan]) -> CycleConfig:
        under: Folded[str] = Folded(declared.model_dump(mode="json", exclude_unset=True))
        folded = fold_layers(CAMPAIGN_RULE, [layer for span in spans for layer in span.layers()], under=under)
        return cls(
            config=CampaignConfig.model_validate(folded.document),
            spans=tuple(spans),
            start_nodes=[nodes for span in spans for nodes in span.nodes],
            start_laid=frozenset(p for p, layer in folded.stamps.items() if layer == "start"),
        )

    def steers_outside(self, permitted: Mapping[str, list[str]]) -> bool:
        """The babysit act (decisions.md § 0005): a start of the line steers outside what the nodes *permitted*."""
        return any(steers_disallowed_model(permitted, span.edit) for span in self.spans)

    def stamps(self, recorded: Mapping[str, ParamLayer]) -> dict[tuple[str, ...], ParamLayer]:
        """The layer that last set each knob, by its config path: a start of the line, else the
        one *recorded* at the mint (`run_wiring.py::MintLaid.stamps`)."""
        starts: dict[tuple[str, ...], ParamLayer] = dict.fromkeys(self.start_laid, "start")
        laid = {path: layer for path, layer in starts.items() if is_node_knob(path)}
        for dotted, layer in recorded.items():
            path = tuple(dotted.split("."))
            laid.setdefault(path, laid_by(CAMPAIGN_RULE, starts, path) or layer)
        return laid

    @property
    def bound(self) -> dict[str, BoundValue]:
        """Each ``rows=origin`` aggregate's value as its line bound it, a later span's over an earlier's."""
        return {k: v for span in self.spans if span.bound is not None for k, v in span.bound.values.items()}

    def binding(self, values: Mapping[str, BoundValue]) -> CycleConfig:
        """Itself with *values* bound on its own ledger, whose last record states every value its line holds."""
        *above, own = self.spans
        held = own.model_copy(update={"bound": EvaluatorBoundRecord(values={**self.bound, **values})})
        return self.model_copy(update={"spans": (*above, held)})

    @property
    def blocks(self) -> tuple[PoolEntry, ...]:
        """The phrasings the last mint of its line that named a pool kept."""
        return next((span.blocks for span in reversed(self.spans) if span.blocks is not None), ())

    def drawing(self, blocks: tuple[PoolEntry, ...]) -> CycleConfig:
        *above, own = self.spans
        return self.model_copy(update={"spans": (*above, own.model_copy(update={"blocks": blocks}))})

    @property
    def own_start(self) -> CycleStart | None:
        """The start the cycle's own ledger holds; ``None`` where it wrote none."""
        return self.spans[-1].start if self.spans else None

    @property
    def origin(self) -> LaidSpan | None:
        """The last span whose start stated C0's prompts: a child that states none runs its parent's."""
        return next((span for span in reversed(self.spans) if span.origin_prompts), None)
