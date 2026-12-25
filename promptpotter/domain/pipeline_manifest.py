from collections.abc import Collection, Mapping
from functools import cached_property
from typing import Any, Literal, Self

from pydantic import ConfigDict, Field, TypeAdapter, ValidationError, model_validator

from promptpotter.domain.optimizer_template import PROMPT_FIELDS, OptimizerPromptEdits, OptimizerPromptTemplate
from promptpotter.domain.pipeline_params import CALL_CONFIG_KEYS, NodeCall, lay_nodes, node_config_path, resolved_key
from promptpotter.domain.pipeline_schema import MEMBER_KINDS, NodeKind, ObservationMapping
from promptpotter.domain.strict_model import FrozenModel


def prompt_key(config: NodeCall) -> str | None:
    """The `resolved_prompts` key a node's config names; ``None`` where it runs no prompt."""
    return resolved_key(config.prompt_family, config.prompt_version)


def prompt_edits(config: NodeCall) -> dict[str, str]:
    """The prompt fields *config* sets over its template (`checked_call` typed each a string)."""
    return {f: v for f, v in config.laid_keys().items() if f in PROMPT_FIELDS}


def checked_call(owner: str, node: str, cfg: NodeCall, *, knobs: Collection[str]) -> NodeCall:
    """An llm node's call: *cfg*'s call keys and, on a node running a prompt, its prompt fields; a
    key not one of *knobs* (its member's to type) refuses, as do a call naming no provider/model
    and a prompt field no string (at `node_config_path`)."""
    laid = cfg.laid_keys()
    prompt = laid.keys() & set(PROMPT_FIELDS) if prompt_key(cfg) else set()
    if unknown := sorted(laid.keys() - CALL_CONFIG_KEYS - set(knobs) - prompt):
        raise ValueError(
            f"{owner} node {node!r} names {unknown} in its config, which is neither a call "
            f"setting ({sorted(CALL_CONFIG_KEYS)}), one of its knobs ({sorted(knobs)}) nor, on a "
            f"node running a prompt, a prompt field ({list(PROMPT_FIELDS)})."
        )
    cfg.answered_by()
    try:
        OptimizerPromptEdits.model_validate({f: laid[f] for f in prompt})
    except ValidationError as exc:
        words = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors(include_url=False))
        raise ValueError(f"{owner} node {node!r} at {'.'.join(node_config_path(node))} sets {words}") from exc
    return NodeCall.model_validate({k: v for k, v in laid.items() if k in CALL_CONFIG_KEYS | prompt})


class NodeOptimizerBlock(FrozenModel):
    """A node's `optimizer` block, the backend-shaped menu of its searchable params, typed as
    `pipeline_parsing.py::_parsed` reads it; a key it never reads is ignored. On an optimizer manifest's row,
    `param_keys` are its levers, what an outer run may write there: a knob of its member or a key it renders
    (`NodeMember.lever_schemas`), and `param_allowed_values` on a lever its menu, each value as text. A permission, so no measurement identity reads the block."""

    model_config = ConfigDict(extra="ignore")

    param_keys: list[str] | None = None
    param_types: dict[str, str] | None = None
    param_descriptions: dict[str, str] | None = None
    param_allowed_values: dict[str, list[str]] | None = None
    # A key's JSON Schema, its `type` the key's: the shape a proposer is offered.
    param_schemas: dict[str, dict[str, Any]] | None = None
    observation_name: str | None = None
    observation_mappings: list[ObservationMapping] | None = None


class _RowFields(FrozenModel):
    """What an authored row and the row it resolves to both hold."""

    description: str | None = None
    # What a proposer's arms are, in plain words, as a setup surface names them; prose, so no treatment reads it.
    makes: str | None = None
    optimizer: NodeOptimizerBlock | None = None
    config: NodeCall = Field(default_factory=NodeCall)


# A RESOLVED row, as every reader holds it: its kind stated by the bench's row, its member's on a member's
# (`optimizer_manifest.py::_read_manifest`).
class ManifestNode(_RowFields):
    type: NodeKind
    # The library member the row instantiates (`optimizer_contract.py::ENTRY_POINT_GROUP`); none, the bench runs the row itself.
    member: str | None = None
    # What a data-built member is made of, typed by that member (`optimizer_contract.py::NodeMember.made_of`).
    member_data: dict[str, Any] | None = None

    @model_validator(mode="after")
    def _member_as_typed(self) -> Self:
        """The halves a `type` decides; an llm row's is its manifest's (an optimizer's names one, the check-in's none)."""
        if self.type in MEMBER_KINDS and self.member is None:
            raise ValueError(f"a {self.type} row names the `member` it instantiates")
        if self.type not in MEMBER_KINDS | {NodeKind.LLM} and self.member is not None:
            raise ValueError(f"the bench runs a {self.type} row itself, and it names `member: {self.member}`")
        if self.member is None and self.member_data is not None:
            raise ValueError("`member_data` is what a row's `member` is made of, and the row names none")
        return self


class AuthoredMemberRow(_RowFields):
    """An authored row naming its member, whose kind is the row's: it states no `type`."""

    member: str
    member_data: dict[str, Any] | None = None

    @model_validator(mode="before")
    @classmethod
    def _kind_is_its_member(cls, data: Any) -> Any:
        if isinstance(data, Mapping) and "type" in data:
            raise ValueError("names its member, whose kind is its type: state `member` alone")
        return data


class AuthoredBenchRow(_RowFields):
    """An authored row naming no member: it states the `type` the bench runs it as."""

    type: NodeKind


# One validates, never both: each forbids the other's key (`extra="forbid"`).
AuthoredRow = AuthoredMemberRow | AuthoredBenchRow


class _Manifest[Row](FrozenModel):
    """What an authored manifest and the manifest it resolves to both hold, each its own rows."""

    name: str
    version: str
    paper: str | None = None
    available_models: list[str]
    nodes: dict[str, Row]
    pipelines: dict[str, list[str]]
    # `node.knob` refs a setup surface leads with, in order; presentation, so no treatment reads it.
    main: list[str]
    # Whether `initial_population` is a round of its own or heads round 1 (`RoundPlan.walk`).
    initial_population_walks: Literal["alone", "before_default"] | None = None
    resolved_prompts: dict[str, OptimizerPromptTemplate] = Field(default_factory=dict)


class AuthoredManifest(_Manifest[AuthoredRow]):
    """A whole optimizer `pipeline.yaml` as its file states it, each row authored."""


class PipelineManifest(_Manifest[ManifestNode]):
    """A `pipeline.yaml` typed at load — an optimizer's, or the bench's check-in."""

    def laid_over(
        self, overlay: Mapping[str, Mapping[str, Any]], target: Mapping[str, str] | None = None
    ) -> PipelineManifest:
        """*overlay* over each node's config, and every llm node's over *target*."""
        llm = [n for n, node in self.nodes.items() if node.type is NodeKind.LLM]
        laid = lay_nodes(
            dict.fromkeys(llm, target) if target else {},
            {name: node.config.laid_keys() for name, node in self.nodes.items()},
            {name: cfg for name, cfg in overlay.items() if name in self.nodes},
        )
        nodes = {
            n: node.model_copy(update={"config": NodeCall.model_validate(laid[n])}) for n, node in self.nodes.items()
        }
        return self.model_copy(update={"nodes": nodes})


class ManifestSwap(FrozenModel):
    # Takes the swapped node's place in every walk, as manifest `of` declares and configures it,
    # with `config` laid over that config as a fold patch.
    node: str
    of: str
    config: dict[str, Any] = Field(default_factory=dict)


class ManifestSwitch(FrozenModel):
    """A switch: the whole manifest ``extends`` names, each node ``swap`` names replaced by another manifest's node of its type."""

    name: str
    version: str
    paper: str | None = None
    extends: str
    swap: dict[str, ManifestSwap]
    # Its own, never what it extends: a swapped node takes its knobs with it.
    main: list[str]


AUTHORED_MANIFEST: TypeAdapter[AuthoredManifest | ManifestSwitch] = TypeAdapter(AuthoredManifest | ManifestSwitch)
CHECKIN_NODE = "checkin"


class CheckinPipelineManifest(PipelineManifest):
    """The bench's check-in `pipeline.yaml`: one llm node, `checkin`, whose config holds no knob."""

    @cached_property
    def config(self) -> NodeCall:
        return checked_call("the check-in", CHECKIN_NODE, self.nodes[CHECKIN_NODE].config, knobs=())

    @model_validator(mode="after")
    def _one_checkin(self) -> Self:
        # A second node is one no reader of `config` would run.
        if list(self.nodes) != [CHECKIN_NODE] or self.nodes[CHECKIN_NODE].type is not NodeKind.LLM:
            raise ValueError(
                f"the check-in manifest declares {sorted(self.nodes)}; it declares one llm node, {CHECKIN_NODE!r}"
            )
        if self.nodes[CHECKIN_NODE].member is not None:
            raise ValueError(f"the bench runs {CHECKIN_NODE!r} itself: its row names no `member`")
        _ = self.config
        return self


CHECKIN_MANIFEST = TypeAdapter(CheckinPipelineManifest)
