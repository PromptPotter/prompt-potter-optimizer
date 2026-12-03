import enum
import json
import re
from collections.abc import Collection, Iterable, Mapping
from typing import Annotated, Any, Literal, NamedTuple, Self, get_args

from pydantic import ConfigDict, Field, computed_field, field_validator, model_validator

from promptpotter.domain.layer_fold import Folded, Lay
from promptpotter.domain.optimizer_template import wire_closed
from promptpotter.domain.pipeline_params import (
    PARAM_FORBIDDEN_KEYS,
    RESERVED_NODE_NAMES,
    NodeCall,
    NodeChain,
    PipelineParams,
    laid_chain,
)
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.value_tree import Delivery, ValueLeaf, visibility_of
from promptpotter.shared.errors import REFUSED_BY, InputAuthor
from promptpotter.shared.hashing import ADDRESS_HEX, ID_HEX, stable_hash
from promptpotter.shared.worded import Worded

# A locus's kind, decided by the roster: a prompt field, a prompt node's shots, or a config param.
type LocusKind = Literal["prompt", "shots", "config"]

type MovableAgent = Literal["proposer", "optimizer"]
# No OPERATOR and no L4 member: a fork moves anything, and an outer loop's axes are the proposer's one level up.
MOVABLE_AGENTS: tuple[MovableAgent, ...] = get_args(MovableAgent.__value__)
MOVABLE_AGENT_LABELS: Worded[MovableAgent, str] = Worded(
    {
        "proposer": "the optimizer's proposer, every round",
        "optimizer": "the optimizer itself, mid-run",
    }
)
assert tuple(MOVABLE_AGENT_LABELS) == MOVABLE_AGENTS

# The parser types `output_schema` as `object`, so a fork's overlay merges one level.
OUTPUT_SCHEMA_KEY: str = "output_schema"
# The slots the backend posts back: one is its value, several the object of them (`fields_match`).
ANSWER_FIELDS_KEY: str = "answer_fields"
OUTPUT_CONTRACT_KEYS: tuple[str, str] = (
    OUTPUT_SCHEMA_KEY,
    ANSWER_FIELDS_KEY,
)

# Fenced off from the OPTIMIZER only — a search rule, never a display one: served rows carry them.
SCHEMA_OWNED_FIELDS: frozenset[str] = frozenset(
    {*OUTPUT_CONTRACT_KEYS, "schema_family", "schema_version"}
)

# `pipeline_overlay.py::node_rule` merges an `object` one level; an `array` replaces wholesale.
NESTED_PARAM_TYPES: frozenset[str] = frozenset({"object", "array"})

# Each JSON Schema type a param declares, to the Python values it admits.
JSON_TYPES: dict[str, tuple[type, ...]] = {
    "boolean": (bool,),
    "integer": (int,),
    "number": (int, float),
    "string": (str,),
    "object": (dict,),
    "array": (list,),
}


def json_type_admits(declared: str, value: object) -> bool:
    """A type no table row names admits anything; a boolean is no integer, though `isinstance`."""
    if (admitted := JSON_TYPES.get(declared)) is None:
        return True
    return declared == "boolean" if isinstance(value, bool) else isinstance(value, admitted)


def json_type_of(value: object) -> str | None:
    """The first type admitting *value*, `JSON_TYPES`' order; ``None`` for a value none admits."""
    return next((t for t in JSON_TYPES if json_type_admits(t, value)), None)


# The one nested param a campaign must UNLOCK before L1 may emit it (potter's `schema_field_rename`).
SCHEMA_RENAME_PARAM: str = "output_schema_field_names"

SCHEMA_DESCRIPTION_PREFIX: str = "output_schema_descriptions."


def config_key(node_configs: NodeChain) -> str:
    """A configuration's archive address: one hash of its chain, laid."""
    if not node_configs:
        raise ValueError(
            "a configuration naming no node has no archive address: its schema runs no chain"
        )
    return stable_hash(laid_chain(node_configs), length=ADDRESS_HEX)


def description_key(path: str) -> str:
    return SCHEMA_DESCRIPTION_PREFIX + path


def description_path(key: str) -> str | None:
    return (
        key[len(SCHEMA_DESCRIPTION_PREFIX) :] if key.startswith(SCHEMA_DESCRIPTION_PREFIX) else None
    )


def _fields_of(schema: object) -> dict[str, object] | None:
    """Never through a ``$ref``, whose target this schema does not carry."""
    while isinstance(schema, dict) and "$ref" not in schema:
        arms = [
            a for a in schema.get("anyOf") or () if isinstance(a, dict) and a.get("type") != "null"
        ]
        if len(arms) == 1:
            schema = arms[0]
        elif schema.get("type") == "array":
            schema = schema.get("items")
        else:
            props = schema.get("properties")
            return props if isinstance(props, dict) else None
    return None


def description_paths(json_schema: object) -> list[str]:
    out: list[str] = []

    def walk(schema: object, prefix: str) -> None:
        for name, sub in (_fields_of(schema) or {}).items():
            if "." in name:
                raise ValueError(f"output schema field {prefix + name!r}: a name may not hold '.'")
            if isinstance(sub, dict):
                out.append(prefix + name)
                walk(sub, f"{prefix}{name}.")

    walk(json_schema, "")
    return out


def described_field(json_schema: object, path: str) -> dict[str, object] | None:
    node: dict[str, object] | None = None
    fields = _fields_of(json_schema)
    for name in path.split("."):
        sub = (fields or {}).get(name)
        if not isinstance(sub, dict):
            return None
        node, fields = sub, _fields_of(sub)
    return node


# UNSET is not a third state: `schema_toggle_default` reads it and the fold writes nothing.
SCHEMA_TOGGLE_PARAM: str = "response_format"
ANSWER_AS_JSON: str = "json"
ANSWER_AS_TEXT: str = "text"


def schema_toggle_default(node: "PipelineNode") -> str:
    return ANSWER_AS_JSON if node.output_schema else ANSWER_AS_TEXT


def _narrowing_stated(permitted: list[str], options: list[str], absent: list[str]) -> bool:
    """Stated where it differs from the menu OR from the declaration; unstated, it IS the menu."""
    return permitted != options or set(permitted) != set(absent)


class NodeRole(enum.StrEnum):
    """What a node's OUTPUT is to the scorer; :class:`NodeKind` is the other axis, what it IS."""

    CANDIDATE_SOURCE = "candidate_source"
    RANKER = "ranker"
    ENRICHER = "enricher"
    CACHE = "cache"


class NodeKind(enum.StrEnum):
    """Closed: an unlisted ``type:`` is refused at parse. A GATEWAY runs another pipeline and owns no config."""

    LLM = "llm"
    AGENT = "agent"
    RETRIEVER = "retriever"
    TOOL = "tool"
    CACHE = "cache"
    # `measurement` is the WIRE spelling the manifests and `PipelineViewNode.kind` say.
    GATEWAY = "measurement"
    SAMPLER = "sampler"
    ELIMINATOR = "eliminator"
    SELECTOR = "selector"
    ALGORITHM = "algorithm"
    CONTROLLER = "controller"


THINKING_KINDS: frozenset[NodeKind] = frozenset({NodeKind.LLM, NodeKind.AGENT})
assert frozenset(NodeKind) >= THINKING_KINDS

MEMBER_KINDS: frozenset[NodeKind] = frozenset(
    {
        NodeKind.SAMPLER,
        NodeKind.ELIMINATOR,
        NodeKind.SELECTOR,
        NodeKind.ALGORITHM,
        NodeKind.CONTROLLER,
    }
)
assert not (MEMBER_KINDS & THINKING_KINDS) and frozenset(NodeKind) >= MEMBER_KINDS


ANSWER_TERMS = "answer_terms"
ANSWER_TERMS_FILE = "answer_terms.txt"


class PipelineDependency(FrozenModel):
    """Surfaced to the operator as a missing input, never a hidden fabricated default."""

    kind: str
    node: str
    title: str
    hint: str


def dependencies_from_node_roles(
    role_by_name: Mapping[str, NodeRole],
) -> tuple[PipelineDependency, ...]:
    deps: list[PipelineDependency] = []
    candidate_sources = sorted(
        name for name, role in role_by_name.items() if role == NodeRole.CANDIDATE_SOURCE
    )
    if candidate_sources:
        served = ", ".join(candidate_sources)
        deps.append(
            PipelineDependency(
                kind=ANSWER_TERMS,
                node=served,
                title="Answer terms",
                hint=(
                    f"The candidate-source stage ({served}) ranks each query against a target "
                    "library. Drop the full target list (one entry per line, or a single-column "
                    "CSV/Excel) so ranking isn't limited to the answers already in your data."
                ),
            )
        )
    return tuple(deps)


class ObservationMapping(FrozenModel):
    pipeline_key: str
    output_field: str | None = None
    is_llm: bool = False


class ContractRow(FrozenModel):
    """One field of a node's output contract, flattened at the depth its schema has."""

    path: str = Field(description="Dotted from the root, the key a row is told apart by.")
    name: str
    depth: int
    type: str = Field(
        description="A `$defs` name, a JSON type, `T[]` for an array, `A | B` for a union; empty "
        "where only `fields` names the field."
    )
    required: bool
    description: str = Field(
        description="The declaration site's, else its `$defs` target's: the site says the role."
    )
    limit: str = Field(description="Its caps; the declaration site's bind where it sets any.")
    enums: list[str]


class _Resolved(NamedTuple):
    schema: Mapping[str, object]
    type: str
    ref: str | None
    optional: bool


def _resolve(raw: object, defs: Mapping[str, object], chain: frozenset[str]) -> _Resolved | None:
    if not isinstance(raw, dict):
        return None
    if isinstance(ref := raw.get("$ref"), str):
        name = ref.rsplit("/", 1)[-1]
        target = defs.get(name)
        if name in chain or not isinstance(target, dict):
            return _Resolved({}, name, name, False)
        inner = _resolve(target, defs, chain | {name})
        return None if inner is None else inner._replace(type=name, ref=name)
    if isinstance(any_of := raw.get("anyOf"), list):
        live = [b for b in any_of if not (isinstance(b, dict) and b.get("type") == "null")]
        optional = len(live) < len(any_of)
        if len(live) == 1:
            inner = _resolve(live[0], defs, chain)
            return None if inner is None else inner._replace(optional=inner.optional or optional)
        kinds = [r.type if (r := _resolve(b, defs, chain)) else "?" for b in live]
        return _Resolved({}, " | ".join(kinds) or "any", None, optional)
    if raw.get("type") == "array":
        item = _resolve(raw.get("items"), defs, chain)
        if item is None:
            return _Resolved({}, "any[]", None, False)
        return item._replace(type=f"{item.type}[]", optional=False)
    kind = raw.get("type")
    return _Resolved(raw, kind if isinstance(kind, str) and kind else "object", None, False)


_CAPS = (
    ("maxLength", "≤{} chars"),
    ("maxItems", "≤{} items"),
    ("minItems", "≥{} items"),
    ("minimum", "≥{}"),
    ("maximum", "≤{}"),
)


def _caps(decl: Mapping[str, object], target: Mapping[str, object]) -> str:
    for site in (decl, target):
        parts = [
            word.format(int(v) if float(v).is_integer() else v)
            for key, word in _CAPS
            if isinstance(v := site.get(key), int | float) and not isinstance(v, bool)
        ]
        if parts:
            return " · ".join(parts)
    return ""


def _enums(decl: Mapping[str, object], target: Mapping[str, object]) -> list[str]:
    for site in (decl, target):
        if isinstance(values := site.get("enum"), list):
            return [v if isinstance(v, str) else json.dumps(v) for v in values]
    return []


def _said(schema: Mapping[str, object]) -> str:
    said = schema.get("description")
    return said if isinstance(said, str) else ""


def _flatten(
    obj: Mapping[str, object],
    depth: int,
    path: str,
    defs: Mapping[str, object],
    seen: frozenset[str],
    out: list[ContractRow],
) -> None:
    props = obj.get("properties")
    if not isinstance(props, dict):
        return
    named = obj.get("required")
    required = {r for r in named if isinstance(r, str)} if isinstance(named, list) else set()
    for name, raw in props.items():
        if (r := _resolve(raw, defs, frozenset())) is None:
            continue
        at = f"{path}.{name}" if path else name
        out.append(
            ContractRow(
                path=at,
                name=name,
                depth=depth,
                type=r.type,
                required=name in required and not r.optional,
                description=_said(raw) or _said(r.schema),
                limit=_caps(raw, r.schema),
                enums=_enums(raw, r.schema),
            )
        )
        # A `$defs` name already on the path is a cycle: its rows are above.
        if r.ref is None or r.ref not in seen:
            _flatten(r.schema, depth + 1, at, defs, seen if r.ref is None else seen | {r.ref}, out)


class NodeOutputSchema(FrozenModel):
    """The structured output a target pipeline node produces, parsed from ``GET /pipeline``."""

    fields: list[str] = Field(default_factory=list)
    json_schema: dict[str, Any] = Field(default_factory=dict)

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: every field of `json_schema` at every depth it has, parents first, "
        "else one row per `fields` name; empty on a node that answers in free text."
    )
    @property
    def contract(self) -> list[ContractRow]:
        # Both arrive: an optimizer manifest's envelope `{name, strict, schema}` and a bare schema.
        envelope = self.json_schema.get("schema")
        root = envelope if isinstance(envelope, dict) else self.json_schema
        defs = root.get("$defs")
        out: list[ContractRow] = []
        _flatten(root, 0, "", defs if isinstance(defs, dict) else {}, frozenset(), out)
        return out or [
            ContractRow(
                path=f, name=f, depth=0, type="", required=False, description="", limit="", enums=[]
            )
            for f in self.fields
        ]

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: the JSON types an authored field may take, in the order an editor "
        "offers them; an authored contract of any other is refused"
    )
    @property
    def editable_types(self) -> list[str]:
        return list(_EDITABLE_TYPES)

    @staticmethod
    def authored(schema: dict[str, Any]) -> dict[str, Any]:
        """An authored contract as the wire holds it: each field of an editable type and said
        (required), each object closed; an open map or another type raises."""
        return wire_closed(_every_field_said(schema))


_EDITABLE_TYPES = ("string", "number", "boolean", "object", "array")


def _every_field_said(schema: dict[str, Any]) -> dict[str, Any]:
    if schema.get("type") not in _EDITABLE_TYPES:
        raise ValueError(f"an authored field is one of {_EDITABLE_TYPES}: {schema!r:.200}")
    if schema["type"] == "array":
        return {**schema, "items": _every_field_said(dict(schema.get("items") or {}))}
    if schema["type"] != "object":
        return schema
    props = {k: _every_field_said(dict(v)) for k, v in (schema.get("properties") or {}).items()}
    return {**schema, "properties": props, "required": list(props)}


class NodePromptInfo(FrozenModel):
    """Its PRESENCE marks the node prompt-bearing: the injection point for the candidate prompt."""

    # `extra="ignore"`: the backend owns this sub-object; PP reads `template_variables` and `fields`.
    model_config = ConfigDict(extra="ignore")

    template_variables: list[str] = Field(default_factory=list)
    # The node's prompt loci, IN RENDER ORDER: the order sits inside every cell key it renders.
    fields: tuple[str, ...]
    # The field a whole-prompt rewrite lands in; `None` declares none, and such a rewrite is refused.
    rewrite_field: str | None = None
    # The node takes its fields one by one (`prompt` laid as the field map), never their render.
    field_wise: bool = False
    # What the node runs where nothing is laid: an origin's start, under the dataset's `origin.yaml`.
    start: dict[str, str] = Field(default_factory=dict)

    @field_validator("fields")
    @classmethod
    def _fields_are_loci(cls, fields: tuple[str, ...]) -> tuple[str, ...]:
        if not fields or len(set(fields)) != len(fields):
            raise ValueError(f"a prompt node declares distinct fields, at least one: {fields}")
        if taken := sorted({SHOTS_KEY, "prompt"} & set(fields)):
            raise ValueError(f"{taken} name the node's shots and its render, never a field")
        return fields

    @model_validator(mode="after")
    def _slot_is_a_field(self) -> "NodePromptInfo":
        if self.rewrite_field is not None and self.rewrite_field not in self.fields:
            raise ValueError(f"rewrite_field {self.rewrite_field!r} is none of {self.fields}")
        if undeclared := sorted(set(self.start) - set(self.fields)):
            raise ValueError(f"start sets {undeclared}, none of {self.fields}")
        return self


# Exactly what `pipeline_parsing.py::_derive_node_kind` can emit, plus the two `io` ends.
ViewKind = Literal["io", "llm", "tool", "retriever", "cache", "measurement", "member"]


class NodeKindInfo(NamedTuple):
    """``role`` is the line a node reads with where its manifest gives it no ``description``."""

    label: str
    role: str


NODE_KIND_INFO: Worded[ViewKind, NodeKindInfo] = Worded(
    {
        "io": NodeKindInfo("I/O", "Pipeline terminal."),
        "llm": NodeKindInfo("LLM", "LLM call — runs the prompt below."),
        "tool": NodeKindInfo("tool", "Tool — a step that runs code, not a prompt."),
        "retriever": NodeKindInfo(
            "retriever", "Retriever — ranks candidates from the index by similarity. No prompt."
        ),
        "cache": NodeKindInfo(
            "cache", "Cache — short-circuits the pipeline on a known hit. No prompt."
        ),
        "measurement": NodeKindInfo(
            "system step", "System step — runs a whole pipeline rather than a prompt."
        ),
        "member": NodeKindInfo(
            "member",
            "Optimizer member — code that samples, cuts, elects or steers the round, set by its "
            "knobs. No prompt.",
        ),
    }
)
assert set(NODE_KIND_INFO) == set(get_args(ViewKind))

ParamKind = Literal["model", "enum", "number", "bool", "string", "prompt", "description", "nested"]


class PipelineViewNode(FrozenModel):
    """One node's place in the flow, as a tier and a rank rather than as pixels.

    Tier 0 is the chain a sample runs, tier n>0 the n-th nested alternative pipeline; rank is the tier-0 position it acts on.
    """

    id: str
    description: str = ""
    kind: ViewKind
    tier: int = 0
    rank: int = 0


class PipelineViewEdge(FrozenModel):
    model_config = ConfigDict(populate_by_name=True)

    from_: str = Field(alias="from")
    to: str
    # `alternative` runs from the chain's end to a node a controller's alternative pipeline adds.
    kind: Literal["forward", "loop", "directive", "alternative"] = "forward"


class PipelineView(FrozenModel):
    """The graph projection derived from a manifest's nodes and pipelines; no manifest declares one.
    Its nodes stand in flow order (by tier, then rank), which the browser lays out as served."""

    model_config = ConfigDict(populate_by_name=True)

    nodes: list[PipelineViewNode] = Field(default_factory=list)
    edges: list[PipelineViewEdge] = Field(default_factory=list)
    # The steps a round repeats, in flow order: the `loop` edge runs from the last to the first.
    cycle: list[str] = Field(default_factory=list)


def token_bound_of_bytes(utf8_bytes: int) -> int:
    """An upper bound: no token is shorter than one byte."""
    return utf8_bytes


class LLMSpendBound(FrozenModel):
    """In the counts its BACKEND enforces, never a price (``infrastructure/llm/pricing.py::rate_ceiling``)."""

    kind: Literal["llm"]
    # Every retry and repair included.
    attempts: int = Field(ge=1)
    input_tokens: int = Field(ge=0)
    # No retry lifts it; a node config's own `max_tokens` replaces it.
    max_tokens: int = Field(ge=1)
    # Set where the sender forbade fallbacks: priced at the dearest of THEM. `None`: any host.
    hosts: tuple[str, ...] | None = None

    @model_validator(mode="before")
    @classmethod
    def _served_in_bytes(cls, served: object) -> object:
        if not isinstance(served, Mapping) or "input_bytes" not in served:
            return served
        if "input_tokens" in served:
            raise ValueError("a spend bound names its input once: `input_bytes` or `input_tokens`")
        held = {key: value for key, value in served.items() if key != "input_bytes"}
        return held | {"input_tokens": token_bound_of_bytes(int(served["input_bytes"]))}


class WebSpendBound(FrozenModel):
    kind: Literal["web"]
    queries: int = Field(ge=0)
    usd_per_query: float = Field(ge=0)


NodeSpendBound = Annotated[LLMSpendBound | WebSpendBound, Field(discriminator="kind")]


REPLY_FORM_FIELD = "answer_format"
"""The prompt field a node's `reply_form` supplies, which no individual sets there."""


def answers_in_json(call: NodeCall, declared: NodeOutputSchema | None) -> bool:
    """Whether a point sending *call* to a node declaring *declared* answers in a JSON object."""
    laid = call.laid_keys()
    laid_schema = isinstance(schema := laid.get(OUTPUT_SCHEMA_KEY), dict) and bool(schema)
    return laid.get(SCHEMA_TOGGLE_PARAM) != ANSWER_AS_TEXT and (laid_schema or declared is not None)


class ReplyForm(FrozenModel):
    """The form a node's reply must take for its scorer to read it (`matchers.py::reply_form`):
    laid on the resolved chain, spliced into `REPLY_FORM_FIELD` at render, stored on no individual."""

    # The matcher's sentence, to a reply in text.
    text: str
    # The matcher reads one answer span, which a reply's one JSON slot can carry.
    spans: bool
    # The bank's closed label set, enumerated under the form; empty where it is open.
    labels: tuple[str, ...] = ()


class PipelineNode(FrozenModel):
    name: str
    # `None` is "the producer declared no type" — a real state, never read as a default kind.
    kind: NodeKind | None = None
    role: NodeRole | None = None
    param_keys: set[str] = Field(default_factory=set)
    # The config axes ``narrow`` TOOK AWAY — a lock — as against axes the dataset never offered.
    param_keys_held: set[str] = Field(default_factory=set)
    # The prompt fields ``narrow`` held, which no search may write.
    prompt_fields_held: set[str] = Field(default_factory=set)
    # Params a CAMPAIGN narrowed: a model's ladder replaces a dataset default, never these.
    param_values_narrowed: set[str] = Field(default_factory=set)
    param_descriptions: dict[str, str] = Field(default_factory=dict)
    param_allowed_values: dict[str, list[str]] = Field(default_factory=dict)
    # JSON-schema type per param; without it L1 may emit stringified numbers that break the wire.
    param_types: dict[str, str] = Field(default_factory=dict)
    observation_name: str | None = None
    observation_mappings: list[ObservationMapping] = Field(default_factory=list)
    output_schema: NodeOutputSchema | None = None
    prompt_info: NodePromptInfo | None = None
    # Where its scorer declares one, laid at the resolve (`pipeline_resolve.py::laid_reply_form`).
    reply_form: ReplyForm | None = None
    current_config: NodeCall = Field(default_factory=NodeCall)
    # A gateway's: the pipelines (dataset slugs) its measurement runs, as its declaration names them.
    nested_datasets: list[str] = Field(default_factory=list)
    # The walks whose runs fire this node though none lists it (an escalation, a fallback). A node
    # no walk lists or fires is served but never run: a backend runs only the steps it is sent.
    fired_on: list[str] = Field(default_factory=list)
    # Decided at parse, before `narrow`: no campaign's closing moves which node carries the model rows.
    tunes_llm: bool
    # `None`: its backend bounds nothing. Rides the schema, never the identity.
    spend_bound: NodeSpendBound | None = None
    # A member's knob model as JSON Schema, each property's `default` what its manifest declares.
    knob_schema: dict[str, Any] | None = None
    # The keys its backend's door reads (`config` ∪ `optimizer.param_keys` ∪ the served `accepts`);
    # `None`: the backend serves no `accepts`, a declared absence that bounds nothing.
    wire_keys: frozenset[str] | None = None

    def reads(self, key: str) -> bool:
        return self.wire_keys is None or key in self.wire_keys

    @property
    def output_keys(self) -> list[str]:
        return [m.pipeline_key for m in self.observation_mappings]

    @property
    def prompt_fields(self) -> tuple[str, ...]:
        """In render order; ``()`` on a node that bears no prompt."""
        return () if self.prompt_info is None else self.prompt_info.fields

    @property
    def authored_prompt_fields(self) -> tuple[str, ...]:
        """The ones an individual may set: every declared field its reply form does not supply."""
        return tuple(f for f in self.prompt_fields if f != REPLY_FORM_FIELD or not self.reply_form)

    @property
    def open_prompt_fields(self) -> list[str]:
        """The ones a search may write: every authored field the operator did not hold."""
        return [f for f in self.authored_prompt_fields if f not in self.prompt_fields_held]

    def taking(
        self, fields: Mapping[str, str], *, by: str, author: InputAuthor
    ) -> Mapping[str, str]:
        """*fields* as *by* (*author*'s) sets them here, refusing one it takes from no one: a field
        it does not declare (it would render nowhere), or the one its reply form supplies."""
        if strays := sorted(set(fields) - set(self.authored_prompt_fields)):
            raise REFUSED_BY[author](
                f"{by} sets {strays} on node {self.name!r}, which takes the prompt fields "
                f"{list(self.authored_prompt_fields)}: {REPLY_FORM_FIELD!r} is its scorer's "
                "where the scorer declares a form",
                code="pipeline_config_invalid",
            )
        return fields

    def reply_at(self, call: NodeCall) -> str:
        """Its reply form to a point sending *call* here; ``""`` where it asks nothing (no form, or a
        JSON reply on several slots or to a matcher reading no span)."""
        if (form := self.reply_form) is None:
            return ""
        if not answers_in_json(call, self.output_schema):
            ask = form.text
        elif form.spans and len(slots := list(call.laid_keys().get(ANSWER_FIELDS_KEY) or [])) == 1:
            ask = f"Put the final answer alone in the '{slots[0]}' field."
        else:
            return ""
        labels = " | ".join(form.labels)
        return f"{ask}\nChoose exactly one of these labels: {labels}" if labels else ask

    @property
    def provider(self) -> str:
        """``""`` where its config names none, which prices only a model id no other vendor's list holds."""
        return self.current_config.provider or ""

    @property
    def emits_ranking(self) -> bool:
        """A new ranking node role is admitted here and nowhere else."""
        return self.role in (NodeRole.RANKER, NodeRole.CANDIDATE_SOURCE)

    def ranking_in(self, pipeline_data: Mapping[str, object]) -> list[Any] | None:
        """``None`` where the node emitted nothing: it did not run, which is not an empty ranking."""
        for key in self.output_keys:
            if key in pipeline_data:
                emitted = pipeline_data[key]
                return emitted if isinstance(emitted, list) else []
        return None

    @property
    def is_llm(self) -> bool:
        """Narrow on purpose: an in-process optimizer prompt node runs an LLM but owns no model, so it is exempt."""
        return any(m.is_llm for m in self.observation_mappings)

    @property
    def description_keys(self) -> list[str]:
        """Its description params in schema order — the order every surface lists them in."""
        if self.output_schema is None:
            return []
        return [description_key(p) for p in description_paths(self.output_schema.json_schema)]

    def param_kind(self, key: str) -> ParamKind:
        if description_path(key) is not None:
            return "description"
        if key in self.prompt_fields:
            return "prompt"
        if self.param_types.get(key) in NESTED_PARAM_TYPES:
            return "nested"
        if key == "model":
            return "model"
        if key in self.param_allowed_values:
            return "enum"
        declared = self.param_types.get(key, "string")
        return knob_kind(declared) if declared in JSON_TYPES else "string"


# The layer that laid a value, stamped BY a fold, never diffed against it; declared in fold order,
# a later layer winning. A run's config folds `default` (`defaults.yaml`) through `start`, a
# target's params `dataset` on (`pipeline_resolve.py::PARAM_LAYERS`); `unset` where none laid it.
ParamLayer = Literal[
    "default",
    "dataset",
    "campaign",
    "free_tier",
    "start",
    "model_floor",
    "evolved",
    "origin_prompt",
    "output_contract",
    "unset",
]

# The call fact a surface keys a control on; a model row is `kind`'s.
ParamRole = Literal["", "provider", "effort", "answer_format", "schema_family"]
_PARAM_ROLES: dict[str, ParamRole] = {
    "provider": "provider",
    "reasoning_effort": "effort",
    SCHEMA_TOGGLE_PARAM: "answer_format",
    "schema_family": "schema_family",
}


Pickable = Literal["any", "permitted", "none"]


def pickable(key: str, *, steer_bound: bool) -> Pickable:
    """What a steer *steer_bound* may move *key* to without the babysit act (decisions.md § 0005):
    a cost lever nothing, a model what its node permits."""
    if not steer_bound or key not in PARAM_FORBIDDEN_KEYS | {"model"}:
        return "any"
    return "none" if key in PARAM_FORBIDDEN_KEYS else "permitted"


class AxisValue(FrozenModel):
    value: str
    inert: bool = Field(
        description="The node's model answers this axis and refuses the value: listed, never run"
    )
    user_added: bool = Field(
        description="Neither the declaration nor the node's model offers it: the campaign added it"
    )


class NodeConfigParam(FrozenModel):
    """One param a node carries, in the COMPLETE per-node list a reader sums `movable_by` over.

    `kind` names the surface that owns it: `model`/`enum` a select, `number`/`bool`/`string` a typed
    input, `prompt` the prompt editor's, `description` one output-schema field's prose, `nested`
    structured text that is still renderable.
    `movable_by` names the agents that may move it now; the empty list is the only true lock, and
    changing it costs a fork.
    `never_axis` says it could never be an axis (`cost_lever`: a billing key; `schema_owned`: the
    structured-output contract); `held` says this campaign closed an axis the dataset offered,
    reversibly. `model` is in neither: an ordinary axis.
    """

    key: str
    value: Any = None
    declared: Any = Field(
        default=None, description="The value the manifest declares — a campaign's floor"
    )
    kind: ParamKind
    integer: bool = Field(default=False, description="A `number` row takes whole numbers only")
    nullable: bool = Field(
        default=False, description="Whether null is a legal value (an opt-in knob, off)"
    )
    minimum: float | None = Field(
        default=None, description="The least legal value, itself legal; null when none"
    )
    exclusive_minimum: float | None = Field(
        default=None, description="A bound every legal value lies strictly above; null when none"
    )
    maximum: float | None = Field(
        default=None, description="The greatest legal value, itself legal; null when none"
    )
    exclusive_maximum: float | None = Field(
        default=None, description="A bound every legal value lies strictly below; null when none"
    )
    options: list[str] = Field(default_factory=list)
    description: str = ""
    summary: str = Field(
        default="",
        description="The description's first sentence, cut at its first clause where that runs "
        "long: the one line a setup surface shows before the whole text",
    )
    never_axis: Literal["", "cost_lever", "schema_owned"] = ""
    movable_by: list[MovableAgent] = Field(default_factory=list)
    held: bool = False
    # "unset" on a DATASET-scoped read, which has no campaign to attribute to.
    source: ParamLayer = "unset"
    # The ticks an axis draws; `[]` on one is "nothing may be picked", never "not stated".
    permitted: list[str] = Field(default_factory=list)
    permitted_stated: bool = False
    role: ParamRole = Field(
        default="",
        description="`provider` the route's host, `effort` the reasoning ladder a model answers, "
        "`answer_format` the text/json toggle, `schema_family` a registry schema the backend owns",
    )
    pickable: Pickable = Field(
        description="What its reader may steer it to without the babysit act: `any` value; only a "
        "`permitted` one (a model); `none` (a cost lever, which any move steers outside). A steer "
        "binds only a campaign read by an account without `campaign.babysit`; a declaration binds none"
    )
    axis: list[AxisValue] = Field(
        default_factory=list,
        description="A `model`/`enum` row's values in drawing order, what the node runs first, "
        "each flagged against its node's served model (`PipelineGraph.of`); empty on every other kind",
    )

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: a free value a lock holds at origin or opens to tuning, one row at a "
        "time; an axis locks by its ticks, a prompt in the prompt editor, a never-axis never"
    )
    @property
    def lockable(self) -> bool:
        return self.kind not in ("model", "enum", "prompt") and not self.never_axis


def _row_text(row: NodeConfigParam | None) -> str:
    return "" if row is None or row.value is None else str(row.value)


def _axis(row: NodeConfigParam, caps: "ModelCapability | None") -> list[AxisValue]:
    answered = row.role == "effort" and caps is not None and caps.reasoning_efforts is not None
    ladder = list(caps.reasoning_efforts or []) if answered and caps else row.options
    text = _row_text(row)
    listed = [text] if text else []
    listed += [v for v in dict.fromkeys([*ladder, *row.permitted, *row.options]) if v != text]
    offered = {*row.options, *ladder}
    return [
        AxisValue(value=v, inert=answered and v not in ladder, user_added=v not in offered)
        for v in listed
    ]


def with_axes(
    rows: dict[str, list[NodeConfigParam]], menu: "CapabilityMenu"
) -> dict[str, list[NodeConfigParam]]:
    """Each axis row's values, flagged against the model and provider its node's rows carry."""
    out: dict[str, list[NodeConfigParam]] = {}
    for node, params in rows.items():
        model = next((p for p in params if p.kind == "model"), None)
        provider = next((p for p in params if p.role == "provider"), None)
        caps = menu.get(_row_text(provider), {}).get(_row_text(model)) if model else None
        out[node] = [
            p.model_copy(update={"axis": _axis(p, caps)}) if p.kind in ("model", "enum") else p
            for p in params
        ]
    return out


def knob_kind(json_type: object) -> ParamKind:
    match json_type:
        case "boolean":
            return "bool"
        case "integer" | "number":
            return "number"
        case "string":
            return "string"
        case "array" | "object":
            return "nested"
        case declared:
            raise ValueError(f"knob type {declared!r} is no JSON Schema type a knob takes")


_RST_LITERAL = re.compile(r"``(.+?)``", re.DOTALL)
# Read on the marked text: a stop before a capital, a literal or the end ends a sentence; "e.g. x"
# and "0.15" end none.
_SENTENCE_END = re.compile(r"(?<=[.!?])(?=\s+[A-Z(`]|\s*$)")
_CLAUSE_END = re.compile(r"[:;](?=\s)|\s—\s")
_SUMMARY_CHARS = 120
# A clause shorter than this is a symbol being named (`T: …`, `b: …`), no summary.
_CLAUSE_MIN_CHARS = 24


def _plain(text: str) -> str:
    return _RST_LITERAL.sub(r"\1", text)


def _summary(marked: str) -> str:
    first = _plain(_SENTENCE_END.split(marked.strip(), maxsplit=1)[0].strip())
    if len(first) <= _SUMMARY_CHARS:
        return first
    clause = _CLAUSE_END.search(first, _CLAUSE_MIN_CHARS)
    return first[: clause.start()].rstrip() if clause else first


def _knob_row(row: NodeConfigParam, node: "PipelineNode") -> NodeConfigParam:
    assert node.knob_schema is not None, "only a member with knobs has knob rows"
    prop = node.knob_schema["properties"][row.key]
    defs = node.knob_schema.get("$defs") or {}
    options = [
        defs[ref["$ref"].rsplit("/", 1)[-1]] if "$ref" in ref else ref
        for ref in prop.get("anyOf") or [prop]
    ]
    typed = [o for o in options if o.get("type") != "null"]
    # Every arm is read: a word arm (`unbounded`) is an option beside a number arm's value.
    words = [str(v) for o in typed for v in o.get("enum") or ([o["const"]] if "const" in o else [])]
    valued = [o for o in typed if "enum" not in o and "const" not in o]
    kind = valued[0] if valued else typed[0]
    description = str(prop.get("description") or "")
    json_type = kind.get("type") or ("object" if "properties" in kind else "string")
    return row.model_copy(
        update={
            "declared": prop["default"],
            "kind": knob_kind(json_type) if valued else "enum",
            "integer": kind.get("type") == "integer",
            "nullable": any(o.get("type") == "null" for o in options),
            "minimum": kind.get("minimum"),
            "exclusive_minimum": kind.get("exclusiveMinimum"),
            "maximum": kind.get("maximum"),
            "exclusive_maximum": kind.get("exclusiveMaximum"),
            "options": words,
            "permitted": words,
            "description": _plain(description),
            "summary": _summary(description),
        }
    )


class NodeReach(FrozenModel):
    """How far the search reaches on one node: an unmoved param is SHUT, an absent node unknown."""

    open: int
    openable: int
    agents: list[MovableAgent] = Field(default_factory=list)
    held: bool = False
    state: Literal["open", "partial", "locked", "nothing"]
    lockable: int = Field(
        description="The node's lockable params but its output descriptions: what its one "
        "params lock holds or opens"
    )
    params_locked: bool = Field(
        description="Every one of `lockable` is held at origin; false where there is none"
    )
    descriptions: int = Field(description="Its output schema's described fields")
    descriptions_open: int = Field(description="Those of `descriptions` the search may tune")


def node_reach(params: list[NodeConfigParam]) -> NodeReach:
    openable = [p for p in params if not p.never_axis]
    opened = [p for p in openable if p.movable_by]
    lockable = [p for p in params if p.lockable and p.kind != "description"]
    described = [p for p in params if p.kind == "description"]
    agents = sorted({a for p in opened for a in p.movable_by}, key=MOVABLE_AGENTS.index)
    state: Literal["open", "partial", "locked", "nothing"] = (
        "nothing"
        if not openable
        else "locked"
        if not opened
        else "open"
        if len(opened) == len(openable)
        else "partial"
    )
    return NodeReach(
        open=len(opened),
        openable=len(openable),
        agents=agents,
        held=any(p.held for p in openable),
        state=state,
        lockable=len(lockable),
        params_locked=bool(lockable) and not any(p.movable_by for p in lockable),
        descriptions=len(described),
        descriptions_open=sum(bool(p.movable_by) for p in described),
    )


class PipelineGraph(StrictModel):
    """One pipeline's graph block, as every pipeline read serves it: its topology and each node's
    typed config rows, with where the search reaches summed off them."""

    view: PipelineView | None = Field(description="The graph topology")
    node_config_schema: dict[str, list[NodeConfigParam]] = Field(
        description="Per node, its typed config rows — an llm node's call config and prompt "
        "fields, a member's knobs; valueless on a declared read: what its graph and node detail draw"
    )

    @classmethod
    def of(
        cls,
        schema: "PipelineSchema",
        rows: dict[str, list[NodeConfigParam]],
        menu: "CapabilityMenu",
        **fields: Any,
    ) -> Self:
        """*schema*'s graph, each axis row flagged against the model its node's rows carry."""
        return cls(view=schema.view, node_config_schema=with_axes(rows, menu), **fields)

    @computed_field(  # type: ignore[prop-decorator]
        description="Where the search reaches per node, summed off `node_config_schema`"
    )
    @property
    def reach(self) -> dict[str, NodeReach]:
        return {node: node_reach(rows) for node, rows in self.node_config_schema.items()}


class NestedPipelineRef(StrictModel):
    """Which node of this pipeline runs another whole pipeline, and whose."""

    node: str = Field(description="Node id in this pipeline whose measurement runs `dataset`.")
    dataset: str = Field(description="Slug of the pipeline that node runs; fetch it the same way.")


class ModelCapability(FrozenModel):
    """What one model accepts and what it costs on one provider, resolved server-side.

    `reasoning_efforts` `None` is UNKNOWN, never "unsupported": keep the node's declared ladder.
    `reasoning_note` is populated in every arm. Card fields are optional and a third party's claim,
    except the two prices, which are the rate table's for `provider`.
    """

    model: str
    provider: str
    reasoning_efforts: list[str] | None
    reasoning_note: str
    # `None` is UNKNOWN, never "accepts everything"; `[]` is the real "takes everything we send".
    unsupported_params: list[str] | None = None
    # `None` UNMEASURED, `[]` all distinct. Never subtracted from `reasoning_efforts`.
    indistinct_efforts: list[str] | None = None
    # Measured to fail on the wire: struck from whichever ladder answers, the declared one included.
    refused_efforts: list[str] = Field(default_factory=list)
    source: str
    display_name: str = ""
    context_length: int | None = None
    max_output_tokens: int | None = None
    input_usd_per_mtok: float | None = None
    output_usd_per_mtok: float | None = None
    modality: str = ""
    fetched_at: str = ""


# `provider -> model -> capability`; the key is `PipelineNode.provider`, so `""` holds the nodes naming none.
CapabilityMenu = dict[str, dict[str, ModelCapability]]

# One member per `ModelCapability` answer field: a param with no answer field empties its axis in silence.
CAPABILITY_ANSWERED_PARAMS: frozenset[str] = frozenset({"reasoning_effort"})

_MODEL_ANSWER_FIELDS: frozenset[str] = frozenset(
    f.removesuffix("s") for f in ModelCapability.model_fields if f.endswith("_efforts")
)
assert CAPABILITY_ANSWERED_PARAMS.issubset(_MODEL_ANSWER_FIELDS)

# NOMINAL rung order, never a measured cost. `default` omits the field, so it has no position.
_EFFORT_LADDER_ORDER: tuple[str, ...] = ("none", "minimal", "low", "medium", "high")


class NodeSearchNarrowing(FrozenModel):
    """A campaign's own declaration over the dataset's, whose three parts compose differently.

    ``param_keys`` SUBSETS the dataset's config axes and never touches a prompt field;
    ``prompt_fields_held`` holds the prompt fields it names, and only those;
    ``param_allowed_values`` REPLACES its value space, so an operator may ADD a value.
    """

    param_keys: Annotated[list[str] | None, Lay.SUBSET] = None
    prompt_fields_held: Annotated[list[str], Lay.UNION] = Field(default_factory=list)
    param_allowed_values: dict[str, list[str]] = Field(default_factory=dict)


class ParamIntent(FrozenModel):
    """What an operator set on one config row: a free param's padlock, or an axis's ticks."""

    key: str
    open: bool
    allowed: list[str]


def narrowing_of(
    params: Iterable[NodeConfigParam], intents: list[ParamIntent]
) -> NodeSearchNarrowing:
    """A value space is written where it DIFFERS from the menu, never "is a subset": axes may widen."""
    served = {p.key: p for p in params}
    keys: list[str] = []
    held: list[str] = []
    allowed: dict[str, list[str]] = {}
    for intent in intents:
        param = served.get(intent.key)
        if param is None:
            raise ValueError(f"{intent.key!r} is not a param of this node")
        if param.kind == "prompt":
            if not intent.open:
                held.append(intent.key)
            continue
        axis = param.kind in ("enum", "model")
        if (len(intent.allowed) > 1) if axis else intent.open:
            keys.append(intent.key)
        stated = param.permitted_stated or set(intent.allowed) != set(param.options)
        if axis and intent.allowed and stated:
            allowed[intent.key] = intent.allowed
    return NodeSearchNarrowing(
        param_keys=keys, prompt_fields_held=held, param_allowed_values=allowed
    )


class ManifestNodeOverlay(FrozenModel):
    """One optimizer node's delta over its manifest's ``config``."""

    config: Annotated[dict[str, Any], Lay.CALL] = Field(default_factory=dict)


DEFAULT_PIPELINE = "default"
"""The chain a schema runs: a backend's per cell, an optimizer manifest's per round."""

RUN_INIT = "run_init"
INITIAL_POPULATION = "initial_population"
PHASE_PIPELINES = (RUN_INIT, INITIAL_POPULATION)
"""The walks an optimizer's phases take beside ``default``; any other walk is an alternative chain."""


class PipelineSchema(FrozenModel):
    description: str = ""
    # Every DECLARED node, on the chain or not; the chain a round runs is `nodes`.
    declared_nodes: list[PipelineNode] = Field(default_factory=list)
    # `default` is the chain a round runs; the manifest digest folds the others.
    pipelines: dict[str, list[str]] = Field(default_factory=lambda: {DEFAULT_PIPELINE: list[str]()})
    available_models: list[str] = Field(default_factory=list)
    view: PipelineView | None = None
    # Rides the schema, NOT the identity. Empty is UNKNOWN, never "accepts nothing".
    model_capabilities: CapabilityMenu = Field(default_factory=dict)
    # Per gateway provider, each model's default host order — written into a node naming no
    # `route_order` before its config is keyed (`pipeline_overlay.py::pin_default_routes`).
    default_routes: dict[str, dict[str, list[str]]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _names_the_chain_a_round_runs(self) -> "PipelineSchema":
        if DEFAULT_PIPELINE not in self.pipelines:
            raise ValueError(
                f"pipelines declares {sorted(self.pipelines)} and no `default`, the chain a round runs"
            )
        if reserved := sorted(RESERVED_NODE_NAMES & {n.name for n in self.declared_nodes}):
            raise ValueError(f"a node may not be named {reserved}: the pipeline params read it")
        return self

    # Derived on read, never cached: `model_copy` (`narrow`, `running_only`) skip init hooks.

    @property
    def _node_map(self) -> dict[str, "PipelineNode"]:
        # Over DECLARED nodes: an off-chain node resolving to None merges its nested params shallow.
        return {n.name: n for n in self.declared_nodes}

    @property
    def nodes(self) -> list[PipelineNode]:
        """The chain a round RUNS; identity stays on it, since folding every declared node into ``sp_hash`` re-keys each measurement."""
        declared = self._node_map
        return [declared[name] for name in self.pipelines[DEFAULT_PIPELINE] if name in declared]

    @property
    def active_steps(self) -> tuple[str, ...]:
        return tuple(n.name for n in self.nodes)

    @property
    def running_nodes(self) -> list[PipelineNode]:
        """Which nodes a run reaches: the chain, then each a phase walk lists or a run walk fires
        (`PipelineNode.fired_on`). A node only on an alternative walk runs on the chain alone; one
        no walk lists or fires runs on none."""
        on_chain = set(self.active_steps)
        runs = {DEFAULT_PIPELINE, *PHASE_PIPELINES}
        phased = {n for name in PHASE_PIPELINES for n in self.pipelines.get(name, ())}
        return [
            *self.nodes,
            *(
                n
                for n in self.declared_nodes
                if n.name not in on_chain and (n.name in phased or not runs.isdisjoint(n.fired_on))
            ),
        ]

    @property
    def running(self) -> tuple[str, ...]:
        return tuple(n.name for n in self.running_nodes)

    @property
    def is_single_node(self) -> bool:
        """The acute case for the lock invariant and the node-row UI guard."""
        return len(self.nodes) == 1

    @property
    def observation_keys(self) -> frozenset[str]:
        return frozenset(
            m.pipeline_key
            for n in self.nodes
            if n.observation_name and n.observation_mappings
            for m in n.observation_mappings
        )

    def model_options(self, node: "PipelineNode") -> list[str]:
        """Empty is a real answer: no value space, so a caller emits nothing, never a free string."""
        declared = node.param_allowed_values.get("model")
        return list(declared) if declared else list(self.available_models)

    def param_options(
        self, node: "PipelineNode", param: str, *, model: str | None = None
    ) -> list[str] | None:
        """``None`` is no declared space, ``[]`` declared with nothing legal left: never collapse them."""
        if param == "model":
            return self.model_options(node)
        declared = list(node.param_allowed_values.get(param) or ()) or None
        refused = self._refused(node, param, model)
        if param == SCHEMA_TOGGLE_PARAM and declared is not None:
            # Not left to :meth:`_refused`, which reads an unset toggle as no legal value.
            if refused is not None or node.output_schema is None:
                return [ANSWER_AS_TEXT]
            return declared
        if refused is not None:
            return refused
        answered = self._answering(node, param, model)
        offered = answered.reasoning_efforts if answered else None
        if offered is None:
            struck = set(answered.refused_efforts) if answered else set()
            return declared if declared is None else [r for r in declared if r not in struck]
        # The model may strike a rung a campaign kept, never hand back one the operator took away.
        if param in node.param_values_narrowed and declared is not None:
            return [rung for rung in offered if rung in set(declared)]
        return list(offered)

    def effort_floor(self, node: "PipelineNode", *, model: str | None) -> str | None:
        """``None`` on an unknown model with no declared ladder: the field is then omitted."""
        offered = self.param_options(node, "reasoning_effort", model=model) or ()
        return next((rung for rung in _EFFORT_LADDER_ORDER if rung in offered), None)

    def pinned(self, node: "PipelineNode", param: str) -> bool:
        """``None`` (free-valued) and ``[]`` (nothing legal) are NOT pinned."""
        options = self.param_options(node, param)
        return options is not None and len(options) == 1

    def param_indistinct(self, node: "PipelineNode", param: str) -> list[str]:
        """Reported only: these values stay legal and offered."""
        answered = self._answering(node, param, None)
        if answered is None or not answered.indistinct_efforts:
            return []
        offered = set(self.param_options(node, param) or ())
        return [v for v in answered.indistinct_efforts if v in offered]

    def _refused(self, node: "PipelineNode", param: str, model: str | None) -> list[str] | None:
        """``None`` = not refused, or unknown: a catalogue that said nothing strikes no axis."""
        caps = self._capability(node, model)
        if caps is None or caps.unsupported_params is None:
            return None
        if param not in caps.unsupported_params:
            return None
        current = node.current_config.laid_keys().get(param)
        return [str(current)] if isinstance(current, str | int | float | bool) else []

    def _capability(self, node: "PipelineNode", model: str | None) -> "ModelCapability | None":
        picked = model if model is not None else node.current_config.model
        if not picked:
            return None
        return self.model_capabilities.get(node.provider, {}).get(picked)

    def _answering(
        self, node: "PipelineNode", param: str, model: str | None
    ) -> "ModelCapability | None":
        if param not in CAPABILITY_ANSWERED_PARAMS:
            return None
        return self._capability(node, model)

    def selectable_models(self) -> list[str]:
        """A UNION where :meth:`model_options` PREFERS: an operator-typed model is in no catalogue."""
        models = set(self.available_models)
        for node in self.declared_nodes:
            models.update(node.param_allowed_values.get("model", ()))
            if picked := node.current_config.model:
                models.add(picked)
        return sorted(models)

    def node_config_schema(
        self,
        own_axes: dict[str, set[str]] | None = None,
        *,
        steer_bound: bool,
        laid: Folded[ParamLayer],
        model_menu: list[str] | None = None,
        declared: "PipelineSchema | None" = None,
    ) -> dict[str, list[NodeConfigParam]]:
        """COMPLETE by contract — filter downstream. *laid* is the param fold a node runs (empty on
        a declared read: each node its own config); *declared* is the schema BEFORE narrowing;
        *steer_bound* whether a steer binds its reader to what `pickable` leaves it: a
        campaign read by an account without `campaign.babysit`."""
        # A model row is synthesized on the carrier only when no node OWNS a model.
        model_declared = any(
            "model" in n.param_keys or n.current_config.model is not None
            for n in self.declared_nodes
        )
        model_carrier = None if model_declared else self._model_carrier()
        out: dict[str, list[NodeConfigParam]] = {}
        for n in self.declared_nodes:
            params: list[NodeConfigParam] = []
            current = n.current_config.laid_keys()
            resolved = laid.document.get(n.name, current)
            # `param_keys_held` joins: a closed axis unset in `current_config` otherwise leaves the surface.
            keys = n.param_keys | n.param_keys_held | set(current) | set(n.prompt_fields)
            declared_node = declared.get_node(n.name) if declared else None
            # The prompt rows lead in the node's declared order: that roster is the editor's.
            ordered = [
                *n.prompt_fields,
                *sorted(keys - set(n.prompt_fields) - {OUTPUT_SCHEMA_KEY}),
            ]
            for key in ordered:
                options: list[str] = []
                permitted: list[str] = []
                stated = False
                # UNSET is a value the node RUNS: the fold writes nothing, so serve what it resolves to.
                unset = schema_toggle_default(n) if key == SCHEMA_TOGGLE_PARAM else None
                kind = n.param_kind(key)
                if kind == "description":
                    field = described_field(
                        resolved.get(OUTPUT_SCHEMA_KEY)
                        or (n.output_schema.json_schema if n.output_schema else None),
                        key.removeprefix(SCHEMA_DESCRIPTION_PREFIX),
                    )
                    unset = str((field or {}).get("description") or "")
                elif kind == "model":
                    # The CATALOGUE, never the permitted set: narrowing must not shrink `options`.
                    options = list(self.available_models if model_menu is None else model_menu)
                    permitted = self.model_options(n)
                    stated = _narrowing_stated(
                        permitted,
                        options,
                        declared.model_options(declared_node)
                        if declared and declared_node
                        else permitted,
                    )
                elif kind == "enum":
                    # What THIS CAMPAIGN declared, never the model-resolved space: the editor emits it back.
                    permitted = list(n.param_allowed_values[key])
                    absent = (
                        list(declared_node.param_allowed_values.get(key, ()))
                        if declared_node
                        else permitted
                    )
                    # The toggle's whole space is its menu; the run refuses `json` until a schema exists.
                    menu = (
                        [ANSWER_AS_TEXT, ANSWER_AS_JSON] if key == SCHEMA_TOGGLE_PARAM else absent
                    )
                    options = list(dict.fromkeys([*menu, *permitted]))
                    stated = _narrowing_stated(permitted, options, absent)
                never: Literal["", "cost_lever", "schema_owned"] = (
                    "cost_lever"
                    if key in PARAM_FORBIDDEN_KEYS
                    else "schema_owned"
                    if key in SCHEMA_OWNED_FIELDS
                    else ""
                )
                reach: dict[MovableAgent, Collection[str]] = {
                    "proposer": n.param_keys | set(n.open_prompt_fields),
                    "optimizer": (own_axes or {}).get(n.name, set()),
                }
                movable: list[MovableAgent] = (
                    []
                    if never or self.pinned(n, key)
                    else [a for a in MOVABLE_AGENTS if key in reach[a]]
                )
                row = NodeConfigParam(
                    key=key,
                    value=resolved.get(key, current.get(key, unset)),
                    kind=kind,
                    integer=n.param_types.get(key) == "integer",
                    options=options,
                    permitted=permitted,
                    permitted_stated=stated,
                    description=n.param_descriptions.get(key, ""),
                    never_axis=never,
                    movable_by=movable,
                    source=laid.stamps.get((n.name, key), "unset"),
                    # A key that could never be an axis is never HELD: there was none to close.
                    held=not never and key in n.param_keys_held | n.prompt_fields_held,
                    role=_PARAM_ROLES.get(key, ""),
                    pickable=pickable(key, steer_bound=steer_bound),
                )
                knobs = n.knob_schema
                params.append(_knob_row(row, n) if knobs and key in knobs["properties"] else row)
            if n.name == model_carrier and self.available_models:
                # The node never DECLARED a model: plain configuration, so `never_axis` stays empty.
                menu = list(self.available_models if model_menu is None else model_menu)
                allowed = self.model_options(n)
                params.append(
                    NodeConfigParam(
                        key="model",
                        value=resolved.get("model", n.current_config.model),
                        kind="model",
                        options=menu,
                        permitted=allowed,
                        permitted_stated=_narrowing_stated(allowed, menu, allowed),
                        description="Optimizer model for this node — install-global by "
                        "default, operator-steerable on a fork.",
                        source=laid.stamps.get((n.name, "model"), "unset"),
                        pickable=pickable("model", steer_bound=steer_bound),
                    )
                )
            out[n.name] = params
        return out

    def _model_carrier(self) -> str | None:
        """ONE carrier, not per-node: an outer L4 search evolves one model fanned across every node."""
        return next((s.name for s in self.nodes if s.tunes_llm), None)

    def node_output_schemas(self) -> dict[str, NodeOutputSchema | None]:
        """Absent is a node that gives no answer; ``None`` one that answers in free text."""
        return {
            n.name: n.output_schema
            for n in self.declared_nodes
            if n.kind in THINKING_KINDS or n.output_schema is not None
        }

    def get_node(self, name: str) -> PipelineNode | None:
        return self._node_map.get(name)

    def narrow(self, narrowing: dict[str, NodeSearchNarrowing] | None) -> "PipelineSchema":
        """Keys SUBSET, values REPLACE (:class:`NodeSearchNarrowing`)."""
        if not narrowing:
            return self

        def _narrowed(source: list[PipelineNode]) -> list[PipelineNode]:
            out: list[PipelineNode] = []
            for n in source:
                nv = narrowing.get(n.name)
                if nv is None:
                    out.append(n)
                    continue
                keys = n.param_keys if nv.param_keys is None else n.param_keys & set(nv.param_keys)
                allowed = {
                    **n.param_allowed_values,
                    **{k: list(v) for k, v in nv.param_allowed_values.items()},
                }
                out.append(
                    n.model_copy(
                        update={
                            "param_keys": keys,
                            # Accumulated: narrowing composes (config, frozen snapshot, fork seed).
                            "param_keys_held": n.param_keys_held | (n.param_keys - keys),
                            "prompt_fields_held": n.prompt_fields_held
                            | (set(n.prompt_fields) & set(nv.prompt_fields_held)),
                            "param_allowed_values": allowed,
                            # A list restating the declaration closed nothing.
                            "param_values_narrowed": n.param_values_narrowed
                            | {
                                k
                                for k, v in nv.param_allowed_values.items()
                                if set(v) != set(n.param_allowed_values.get(k, ()))
                            },
                        }
                    )
                )
            return out

        return self.model_copy(update={"declared_nodes": _narrowed(self.declared_nodes)})

    def node_configs(self, pipeline_params: PipelineParams) -> NodeChain:
        """Off-chain nodes LEAD, configured ones only: trailing, ``ReplayFeed`` reads a reusable partial."""
        in_chain = {node.name for node in self.nodes}
        result: NodeChain = [
            (node.name, call)
            for node in self.declared_nodes
            if node.name not in in_chain
            and (call := pipeline_params.nodes.get(node.name))
            and call.laid_keys()
        ]
        result.extend((node.name, pipeline_params.node(node.name)) for node in self.nodes)
        return result

    def sp_hash(self, pipeline_params: PipelineParams) -> str:
        """The archive address's prefix, so a stored `prompt_fields_id` joins; a schema running
        no chain has none."""
        return config_key(self.node_configs(pipeline_params))[:ID_HEX]

    def value_tree(self, *, prompt_delivery: Delivery) -> tuple[ValueLeaf, ...]:
        """``prompt_delivery`` is ``Connector.prompt_delivery``: a default would claim "always arrives"."""
        leaves: list[ValueLeaf] = []
        prompt_nodes = {node.name for node in self.prompt_nodes()}
        for step in self.declared_nodes:
            declared = set(step.param_keys) - PARAM_FORBIDDEN_KEYS - SCHEMA_OWNED_FIELDS
            for key in sorted(declared):
                leaves.append(
                    ValueLeaf(
                        path=f"{step.name}.harness.{key}",
                        node=step.name,
                        key=key,
                        kind="config",
                        delivery="harness",
                        mutable=not self.pinned(step, key),
                    )
                )
            if step.name not in prompt_nodes:
                continue
            if visibility_of(prompt_delivery) == "on_demand":
                # PINNED: a candidate free to write its own advert wins by making itself uninviting.
                leaves.append(
                    ValueLeaf(
                        path=f"{step.name}.artifact.description",
                        node=step.name,
                        key="description",
                        kind="prose",
                        delivery="artifact_meta",
                        mutable=False,
                    )
                )
            for key in step.open_prompt_fields:
                leaves.append(
                    ValueLeaf(
                        path=f"{step.name}.prompt.{key}",
                        node=step.name,
                        key=key,
                        kind="prose",
                        delivery=prompt_delivery,
                        mutable=True,
                    )
                )
        return tuple(leaves)

    def node_param_keys(self) -> dict[str, set[str]]:
        """``prompt_delivery`` changes no key's presence, so any channel serves."""
        out: dict[str, set[str]] = {}
        for leaf in self.value_tree(prompt_delivery="request"):
            if leaf.mutable and leaf.delivery == "harness":
                out.setdefault(leaf.node, set()).add(leaf.key)
        return out

    @property
    def emits_ranking(self) -> bool:
        """Some node of the chain ranks AND maps that ranking into what a cell carries."""
        return any(node.emits_ranking and node.output_keys for node in self.nodes)

    def prompt_nodes(self) -> list[PipelineNode]:
        """The running set's prompt-bearing nodes, the chain's first: every one renders its own prompt."""
        return [node for node in self.running_nodes if node.prompt_info is not None]

    def locus_kind(self, node: str, key: str) -> LocusKind:
        """The roster's answer; a node it does not declare holds no locus."""
        declared = self.get_node(node)
        if declared is None:
            raise ValueError(f"locus {node}.{key}: the pipeline declares no node {node!r}")
        if key in declared.prompt_fields:
            return "prompt"
        if key == SHOTS_KEY and declared.prompt_info is not None:
            return "shots"
        return "config"


def running_only(schema: PipelineSchema, *, exclude: Iterable[str]) -> PipelineSchema:
    """*schema* declaring its running set alone, less *exclude*."""
    dropped = set(exclude)
    chain = [n for n in schema.pipelines[DEFAULT_PIPELINE] if n not in dropped]
    running = set(schema.running) - dropped
    return schema.model_copy(
        update={
            "declared_nodes": [n for n in schema.declared_nodes if n.name in running],
            "pipelines": {**schema.pipelines, DEFAULT_PIPELINE: chain},
        },
    )
