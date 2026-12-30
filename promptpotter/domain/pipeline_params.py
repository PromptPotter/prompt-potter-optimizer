"""The target pipeline's params, typed: parsed once off the laid document, dumped back to it whole."""

from collections.abc import Mapping
from enum import Enum
from typing import Annotated, Any, ClassVar, Self

from pydantic import (
    AfterValidator,
    ConfigDict,
    Field,
    GetJsonSchemaHandler,
    ModelWrapValidatorHandler,
    PrivateAttr,
    SerializationInfo,
    model_serializer,
    model_validator,
)
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

from promptpotter.domain.layer_fold import Laid, Lay, Layer, fold_layers
from promptpotter.domain.optimizer_template import AUTHORED_ROOT, authored_output_schema
from promptpotter.domain.strict_model import FrozenModel, as_read

# Where the laid document names the chain beside its nodes: the wire's spelling, and the dump's.
STEPS_KEY = "steps"

# Per running node, what keys its cells beside what it sends, never sent (`PipelineParams.keyed_by`).
CellIdentity = dict[str, dict[str, Any]]

# Where a campaign lays an optimizer node's config: `optimization.nodes.{node}.config`.
NODES_PATH = ("optimization", "nodes")


def node_config_path(node: str, *keys: str) -> tuple[str, ...]:
    return (*NODES_PATH, node, "config", *keys)


def resolved_key(family: object, version: object) -> str | None:
    """The `resolved_prompts` / `resolved_schemas` key a family and version name."""
    if not family:
        return None
    return f"{family}/{version}" if version is not None else str(family)


def moved_leaves(
    recorded: Mapping[str, Mapping[str, object]], running: Mapping[str, Mapping[str, object]]
) -> list[str]:
    """``outer.inner`` of every leaf *running* moved, added or dropped against *recorded*."""
    return sorted(
        f"{outer}.{inner}"
        for outer in {*recorded, *running}
        for inner in {*recorded.get(outer, {}), *running.get(outer, {})}
        if recorded.get(outer, {}).get(inner) != running.get(outer, {}).get(inner)
    )


class _Roster(Enum):
    """Which roster an engine call key joins; a key carries its rosters on its `NodeCall` field."""

    # WHO ANSWERS the call: a steer touching only these inherits its done C0.
    WHO_ANSWERS = "who_answers"
    # Never a search axis: hosts of one model disagree, so an arm moving one measures the plumbing.
    FORBIDDEN = "forbidden"
    # A sampling scope the provider request carries.
    SCOPE = "scope"
    # A number that shapes the draw, never its length: a model's row may state its range.
    SAMPLING = "sampling"


class _LaidOrder(tuple[str, ...]):
    """Keys in their laid order: the wire's, never a call's identity, so every order equals every
    other and a call's equality reads its fields alone."""

    __slots__ = ()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _LaidOrder)

    def __ne__(self, other: object) -> bool:
        return not self == other

    def __hash__(self) -> int:
        return 0


class NodeCall(FrozenModel):
    """A node's engine call keys typed as laid (strict: a wrong type refuses, a number stays the int
    or float it was hashed as), each field its key's one spelling; other keys are its backend's."""

    model_config = ConfigDict(strict=True, extra="allow")
    # The dump keeps the laid order (pydantic's lists the declared fields first); a copy, which
    # validates nothing, keeps its source's, and its updated keys follow.
    _laid: _LaidOrder = PrivateAttr(_LaidOrder())
    # A null key is unset, a backend's as a call key: equality and the digest read one shape.
    keeps_nulls: ClassVar[bool] = False

    provider: Annotated[str | None, _Roster.WHO_ANSWERS, _Roster.FORBIDDEN] = None
    model: Annotated[str | None, _Roster.WHO_ANSWERS] = None
    route_order: Annotated[list[str] | None, _Roster.WHO_ANSWERS, _Roster.FORBIDDEN] = None
    temperature: Annotated[int | float | None, _Roster.SCOPE, _Roster.SAMPLING] = None
    max_tokens: Annotated[int | None, _Roster.SCOPE] = None
    reasoning_effort: Annotated[str | None, _Roster.SCOPE] = None
    top_p: Annotated[int | float | None, _Roster.SCOPE, _Roster.SAMPLING] = None
    seed: int | None = None
    prompt_family: str | None = None
    prompt_version: int | None = None
    schema_family: str | None = None
    schema_version: int | None = None

    @model_validator(mode="wrap")
    @classmethod
    def _keeps_order(cls, laid: object, handler: ModelWrapValidatorHandler[Self]) -> Self:
        if not isinstance(laid, Mapping):
            return handler(laid)
        laid = {k: v for k, v in laid.items() if v is not None or cls.keeps_nulls}
        call = handler(laid)
        call._laid = _LaidOrder(laid)
        return call

    @model_serializer(mode="plain")
    def _dump(self, info: SerializationInfo) -> dict[str, object]:
        include, exclude = info.include, info.exclude or ()
        # A backend's key is read off the extras, never `getattr`: `schema` would be pydantic's method.
        laid = self.__dict__ | (self.model_extra or {})
        held = {
            key: value
            for key, value in laid.items()
            if key in self.model_fields_set and (include is None or key in include) and key not in exclude
        }
        return {**{key: held[key] for key in self._laid if key in held}, **held}

    @classmethod
    def __get_pydantic_json_schema__(cls, core: CoreSchema, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        return handler(as_read(core))

    def laid_keys(self) -> dict[str, Any]:
        """Each key as laid to its value, in its laid order, the backend's beside the call keys: what
        the wire sends, and every dump of a call."""
        return self.model_dump()

    def answered_by(self) -> tuple[str, str]:
        """``(provider, model)``: who answers a call the bench sends, refused where either is unset."""
        if self.provider is None or self.model is None:
            raise ValueError(f"a call names no provider/model: {self.laid_keys()}")
        return self.provider, self.model


def _needed(value: object) -> object:
    if value is None:
        raise ValueError("takes no null, since no run goes without it: set another value, or leave it out")
    return value


# On a patch's key no run goes without: a ``null`` there is refused at its path.
NEEDED = AfterValidator(_needed)


class CallPatch(NodeCall):
    """A patch of a call, never a finished one: a key it empties stays its ``null``, for the fold to read."""

    keeps_nulls = True
    model: Annotated[str | None, _Roster.WHO_ANSWERS, NEEDED] = None
    # What any provider takes; a model's narrower range is its catalogue row's.
    temperature: Annotated[int, Field(ge=0, le=2)] | Annotated[float, Field(ge=0, le=2)] | None = None
    top_p: Annotated[int, Field(ge=0, le=1)] | Annotated[float, Field(ge=0, le=1)] | None = None
    max_tokens: Annotated[int, Field(ge=1)] | None = None


def _closed_contract(call: NodeCall) -> NodeCall:
    """*call* with the output contract it lays closed as an authored one is (`authored_output_schema`)."""
    if (schema := (call.model_extra or {}).get("output_schema")) is None:
        return call
    if not isinstance(schema, dict):
        raise ValueError(f"an output_schema is a JSON schema object, not {type(schema).__name__}")
    return type(call).model_validate({**call.laid_keys(), "output_schema": authored_output_schema(schema)})


# An operator's call (a dataset's or a campaign's overlay): a contract it lays is closed, an open one refused;
# a backend's served call keeps its own.
_AUTHORED = Field(json_schema_extra={"properties": {"output_schema": {"type": ["object", "null"], **AUTHORED_ROOT}}})
OperatorCall = Annotated[NodeCall, AfterValidator(_closed_contract), _AUTHORED]
# A campaign's lies over its dataset's (`pipeline_resolve.py::ParamLayers`), so it is a patch of one.
OperatorPatch = Annotated[CallPatch, AfterValidator(_closed_contract), _AUTHORED, Lay.PATCH]


def laid_calls(calls: Mapping[str, NodeCall]) -> dict[str, dict[str, Any]]:
    return {node: call.laid_keys() for node, call in calls.items()}


# The archive's carrier: each node's call in chain order, the order its address hashes.
NodeChain = list[tuple[str, NodeCall]]


def laid_chain(chain: NodeChain) -> list[tuple[str, dict[str, Any]]]:
    """What an archive address hashes: each call's laid dump, in chain order."""
    return [(node, call.laid_keys()) for node, call in chain]


def _call_keys_in(roster: _Roster) -> frozenset[str]:
    return frozenset(name for name, info in NodeCall.model_fields.items() if roster in info.metadata)


WHO_ANSWERS_KEYS: frozenset[str] = _call_keys_in(_Roster.WHO_ANSWERS)
PARAM_FORBIDDEN_KEYS: frozenset[str] = _call_keys_in(_Roster.FORBIDDEN)
# A forbidden key changes who answers: else a steer of one inherits a C0 measured by another host.
assert PARAM_FORBIDDEN_KEYS <= WHO_ANSWERS_KEYS, PARAM_FORBIDDEN_KEYS - WHO_ANSWERS_KEYS
PARAM_SCOPE_KEYS: frozenset[str] = _call_keys_in(_Roster.SCOPE)
# The keys a model's catalogue row may state a range for (`model_catalogue.py::Accepts.ranges`).
SAMPLING_KEYS: frozenset[str] = _call_keys_in(_Roster.SAMPLING)
assert SAMPLING_KEYS <= PARAM_SCOPE_KEYS, SAMPLING_KEYS - PARAM_SCOPE_KEYS
# Every key an llm node's config may set beside its knobs and prompt fields.
CALL_CONFIG_KEYS: frozenset[str] = frozenset(NodeCall.model_fields)


class PipelineParams(FrozenModel):
    """The chain's ``steps`` (``None`` where none is named) beside each node's laid config, dumped as that document: the
    wire sends it and every key hashes it; empty is the one "carries none". Built only by reading that document, so
    whatever it dumps reads back; no node takes a field's name (`RESERVED_NODE_NAMES`)."""

    steps: list[str] | None = None
    nodes: dict[str, NodeCall] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def _split(cls, laid: object) -> object:
        if not isinstance(laid, Mapping):
            return laid
        # The keyword `PipelineParams(nodes=...)` arrives as a laid key: it refuses, never a node.
        if taken := sorted(laid.keys() & cls.model_fields.keys() - {STEPS_KEY}):
            raise ValueError(f"a node may not be named {taken}: the pipeline params read it")
        nodes = {k: v for k, v in laid.items() if k != STEPS_KEY}
        return {"nodes": nodes, **({"steps": laid[STEPS_KEY]} if STEPS_KEY in laid else {})}

    @model_serializer(mode="plain")
    def dump(self) -> dict[str, Any]:
        return {**({} if self.steps is None else {STEPS_KEY: list(self.steps)}), **self.laid_nodes}

    @classmethod
    def __get_pydantic_json_schema__(cls, core: CoreSchema, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        """The laid document both ways: ``steps`` beside each node's call, under the node's own name."""
        served = handler(as_read(core))
        document = handler.resolve_ref_schema(served)
        document |= {"additionalProperties": document["properties"].pop("nodes")["additionalProperties"]}
        return served

    @property
    def laid_nodes(self) -> dict[str, dict[str, Any]]:
        return laid_calls(self.nodes)

    @property
    def models(self) -> dict[str, str]:
        """The model each node pins; a node pinning none is absent."""
        return {node: call.model for node, call in self.nodes.items() if call.model is not None}

    def __bool__(self) -> bool:
        return self.steps is not None or bool(self.nodes)

    def node(self, name: str) -> NodeCall:
        return self.nodes.get(name) or NodeCall()

    def with_nodes(self, nodes: Mapping[str, NodeCall | Mapping[str, object]]) -> Self:
        return self.model_validate({STEPS_KEY: self.steps, **nodes})

    def keyed_by(self, identity: Mapping[str, Mapping[str, object]]) -> Self:
        """As the archive files a cell of it: each node's *identity* (what keys a cell, never sent)
        laid over what it sends. A point's own params never hold it, so its id is what it sends."""
        laid = self.laid_nodes
        return self.with_nodes(
            {
                node: {**laid.get(node, {}), **identity.get(node, {})}
                for node in [*laid, *(n for n in identity if n not in laid)]
            }
        )


# A node never takes the name of a carrier field: the laid document reads `steps` as the chain, and
# refuses `nodes` (`_split`), so no door builds a node of either name.
RESERVED_NODE_NAMES = frozenset(PipelineParams.model_fields)


def call_rule(at: tuple[str, ...]) -> Laid:
    """A node document's rule where no schema types a param: each node a call, each key whole."""
    return Laid(Lay.CALL if len(at) == 1 else Lay.WHOLE)


def lay_nodes(*layers: Mapping[str, Mapping[str, Any]], as_patch: bool = False) -> dict[str, dict[str, Any]]:
    """*layers* of a node document, each over the last, by `call_rule`."""
    return fold_layers(call_rule, [Layer("node", layer) for layer in layers], as_patch=as_patch).document
