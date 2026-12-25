import enum
import json
import re
from collections.abc import Collection, Iterable, Mapping
from typing import Annotated, Any, Literal, NamedTuple, Self, get_args

from pydantic import ConfigDict, Field, computed_field, field_validator, model_validator

from promptpotter.domain.layer_fold import Folded, Lay
from promptpotter.domain.optimizer_template import EDITABLE_TYPES
from promptpotter.domain.paired_reading import level_text
from promptpotter.domain.pipeline_params import (
    PARAM_FORBIDDEN_KEYS,
    PROVIDER_CALL_KEYS,
    RESERVED_NODE_NAMES,
    NodeCall,
    NodeChain,
    PipelineParams,
    SentKeys,
    laid_chain,
)
from promptpotter.domain.search_point import SHOTS_KEY
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.domain.value_tree import Delivery, LeafKind, ValueLeaf, visibility_of
from promptpotter.shared.errors import REFUSED_BY, InputAuthor
from promptpotter.shared.hashing import ADDRESS_HEX, ID_HEX, stable_hash
from promptpotter.shared.worded import Worded

type MovableAgent = Literal["proposer", "optimizer"]
# No OPERATOR and no L4 member: a fork moves anything, and an outer loop's axes are the proposer's one level up.
MOVABLE_AGENTS: tuple[MovableAgent, ...] = get_args(MovableAgent.__value__)
MOVABLE_AGENT_LABELS: Worded[MovableAgent, str] = Worded(
    {"proposer": "the optimizer's proposer, every round", "optimizer": "the optimizer itself, mid-run"}
)
assert tuple(MOVABLE_AGENT_LABELS) == MOVABLE_AGENTS

# The parser types `output_schema` as `object`, so a fork's overlay merges one level.
OUTPUT_SCHEMA_KEY: str = "output_schema"
# The slots the backend posts back: one is its value, several the object of them (a map-valued part reads each).
ANSWER_FIELDS_KEY: str = "answer_fields"
OUTPUT_CONTRACT_KEYS: tuple[str, str] = (OUTPUT_SCHEMA_KEY, ANSWER_FIELDS_KEY)

# Fenced off from the OPTIMIZER only — a search rule, never a display one: served rows carry them.
SCHEMA_OWNED_FIELDS: frozenset[str] = frozenset({*OUTPUT_CONTRACT_KEYS, "schema_family", "schema_version"})

# `pipeline_overlay.py::node_rule` merges an `object` one level; an `array` replaces wholesale.
NESTED_PARAM_TYPES: frozenset[str] = frozenset({"object", "array"})

ParamKind = Literal["model", "enum", "number", "bool", "string", "prompt", "description", "nested"]

# Each JSON Schema type a param declares, to the Python values it admits and the row kind it reads as.
JSON_TYPES: dict[str, tuple[tuple[type, ...], ParamKind]] = {
    "boolean": ((bool,), "bool"),
    "integer": ((int,), "number"),
    "number": ((int, float), "number"),
    "string": ((str,), "string"),
    "object": ((dict,), "nested"),
    "array": ((list,), "nested"),
}


def json_type_admits(declared: str, value: object) -> bool:
    """A type no table row names admits anything; a boolean is no integer, though `isinstance`."""
    if (row := JSON_TYPES.get(declared)) is None:
        return True
    return declared == "boolean" if isinstance(value, bool) else isinstance(value, row[0])


# The one nested param a campaign must UNLOCK before L1 may emit it (potter's `schema_field_rename`).
SCHEMA_RENAME_PARAM: str = "output_schema_field_names"

SCHEMA_DESCRIPTION_PREFIX: str = "output_schema_descriptions."


def config_key(node_configs: NodeChain) -> str:
    if not node_configs:
        raise ValueError("a configuration naming no node has no archive address: its schema runs no chain")
    return stable_hash(laid_chain(node_configs), length=ADDRESS_HEX)


def description_key(path: str) -> str:
    return SCHEMA_DESCRIPTION_PREFIX + path


def description_path(key: str) -> str | None:
    return key[len(SCHEMA_DESCRIPTION_PREFIX) :] if key.startswith(SCHEMA_DESCRIPTION_PREFIX) else None


def _fields_of(schema: object) -> dict[str, object] | None:
    """Never through a ``$ref``, whose target this schema does not carry."""
    while isinstance(schema, dict) and "$ref" not in schema:
        arms = [a for a in schema.get("anyOf") or () if isinstance(a, dict) and a.get("type") != "null"]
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


# UNSET is not a third state: a row serves what its node runs (`json` on a declared schema); the fold writes nothing.
SCHEMA_TOGGLE_PARAM: str = "response_format"
ANSWER_AS_JSON: str = "json"
ANSWER_AS_TEXT: str = "text"


class NodeRole(enum.StrEnum):
    """What a node's OUTPUT is to the evaluator; :class:`NodeKind` is the other axis, what it IS."""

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
    {NodeKind.SAMPLER, NodeKind.ELIMINATOR, NodeKind.SELECTOR, NodeKind.ALGORITHM, NodeKind.CONTROLLER}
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


def dependencies_from_node_roles(role_by_name: Mapping[str, NodeRole]) -> tuple[PipelineDependency, ...]:
    deps: list[PipelineDependency] = []
    candidate_sources = sorted(name for name, role in role_by_name.items() if role == NodeRole.CANDIDATE_SOURCE)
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
    path: str = Field(description="Dotted from the root, the key a row is told apart by.")
    name: str
    depth: int
    type: str = Field(description="A `$defs` name, a JSON type, `T[]` or `A | B`; empty where only `fields` names it.")
    required: bool
    description: str = Field(description="The declaration site's, else its `$defs` target's: the site says the role.")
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
            ContractRow(path=f, name=f, depth=0, type="", required=False, description="", limit="", enums=[])
            for f in self.fields
        ]

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: the JSON types an authored field may take, in the order an editor "
        "offers them; an authored contract of any other is refused"
    )
    @property
    def editable_types(self) -> list[str]:
        return list(EDITABLE_TYPES)

    @property
    def description_keys(self) -> list[str]:
        """Its description params in schema order — the order every surface lists them in."""
        return [description_key(p) for p in description_paths(self.json_schema)]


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
    def _slot_is_a_field(self) -> NodePromptInfo:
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
        "retriever": NodeKindInfo("retriever", "Retriever — ranks candidates from the index by similarity. No prompt."),
        "cache": NodeKindInfo("cache", "Cache — short-circuits the pipeline on a known hit. No prompt."),
        "measurement": NodeKindInfo("system step", "System step — runs a whole pipeline rather than a prompt."),
        "member": NodeKindInfo(
            "member",
            "Optimizer member — code that samples, cuts, elects or steers the round, set by its knobs. No prompt.",
        ),
    }
)
assert set(NODE_KIND_INFO) == set(get_args(ViewKind))


class PipelineViewNode(FrozenModel):
    """One node's place in the flow, as a tier and a rank rather than as pixels."""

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
    """The graph projection derived from a manifest's nodes and pipelines, in flow order."""

    model_config = ConfigDict(populate_by_name=True)

    nodes: list[PipelineViewNode] = Field(default_factory=list)
    edges: list[PipelineViewEdge] = Field(default_factory=list)
    # The steps a round repeats, in flow order: the `loop` edge runs from the last to the first.
    cycle: list[str] = Field(default_factory=list)


class LLMSpendBound(FrozenModel):
    """In the counts its BACKEND enforces, never a price (``infrastructure/llm/pricing.py::rate_ceiling``)."""

    kind: Literal["llm"]
    # Every retry and repair included.
    attempts: int = Field(ge=1)
    # No retry lifts these two; a node config's own `input_bytes` or `max_tokens` replaces its.
    input_tokens: int = Field(ge=0)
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
        # No token is shorter than one byte.
        return held | {"input_tokens": int(served["input_bytes"])}


class WebSpendBound(FrozenModel):
    kind: Literal["web"]
    queries: int = Field(ge=0)
    usd_per_query: float = Field(ge=0)


NodeSpendBound = Annotated[LLMSpendBound | WebSpendBound, Field(discriminator="kind")]


REPLY_FORM_FIELD = "answer_format"
"""The prompt field a node's `reply_form` supplies, which no individual sets there."""


def answers_in_json(call: NodeCall, declared: NodeOutputSchema | None) -> bool:
    laid = call.laid_keys()
    laid_schema = isinstance(schema := laid.get(OUTPUT_SCHEMA_KEY), dict) and bool(schema)
    return laid.get(SCHEMA_TOGGLE_PARAM) != ANSWER_AS_TEXT and (laid_schema or declared is not None)


def reply_slot(call: NodeCall, declared: NodeOutputSchema | None) -> str | None:
    """The one JSON slot *call* answers in alone, which its backend hands back bare; ``None`` where
    it answers in text or on several slots."""
    slots = list(call.laid_keys().get(ANSWER_FIELDS_KEY) or [])
    return slots[0] if len(slots) == 1 and answers_in_json(call, declared) else None


class ReplyForm(FrozenModel):
    """The form a node's reply must take for its evaluator to read it (`matchers.py::reply_form`):
    laid on the resolved chain, spliced into `REPLY_FORM_FIELD` at render, stored on no individual."""

    # Where a reply in text commits its answer, in the matcher's words.
    text: str
    # The matcher reads one answer span, which a reply's one JSON slot can carry.
    spans: bool
    # The bank's closed label set, asked for wherever the answer is committed; empty where it is open.
    one_of: str = ""

    def asked(self, slot: str | None) -> str:
        """The whole ask, to a reply in text or on its one JSON *slot*."""
        place = self.text if slot is None else f"Put the final answer alone in the '{slot}' field."
        return place + self.one_of


def refuse_scorers_field(
    fields: Collection[str], form: ReplyForm | None, *, node: str, by: str, author: InputAuthor
) -> None:
    """*by* (*author*'s) setting `REPLY_FORM_FIELD` on *node*, which its evaluator's *form* is laid on,
    refused: the form supplies it there, whatever else the node declares."""
    if form is not None and REPLY_FORM_FIELD in fields:
        raise REFUSED_BY[author](
            f"{by} sets [{REPLY_FORM_FIELD!r}] on node {node!r}, which its evaluator's reply form is laid on: "
            f"{REPLY_FORM_FIELD!r} is its evaluator's where the evaluator declares a form",
            code="pipeline_config_invalid",
        )


class ParamFacts(FrozenModel):
    """One key's facts on a node (`PipelineNode.params`); a `None` its declaration does not say."""

    # JSON-schema type; without it L1 may emit stringified numbers that break the wire.
    json_type: str | None = None
    description: str | None = None
    allowed: list[str] | None = None
    # A search may write it: in `optimizer.param_keys`, and no `narrow` took it.
    open: bool = False
    # A `narrow` TOOK it away — a lock — as against a key the dataset never offered.
    held: bool = False
    # A CAMPAIGN narrowed its values: a model's ladder replaces a dataset default, never these.
    narrowed: bool = False
    # Its JSON Schema as the declaration states it (`optimizer.param_schemas`); `None` where it states a type alone.
    value_schema: dict[str, Any] | None = None

    @property
    def words(self) -> list[str]:
        """What its schema admits beside `json_type`: `unbounded` over a count."""
        arm = None if self.value_schema is None else param_arm(self.value_schema)
        return arm.words if arm is not None and arm.valued else []


class PipelineNode(FrozenModel):
    name: str
    # `None` is "the producer declared no type" — a real state, never read as a default kind.
    kind: NodeKind | None = None
    role: NodeRole | None = None
    # Every key the node carries, one row of facts each, the ones with `allowed` values first, in
    # their order: `_parsed` builds it, `narrow` alone rewrites it.
    params: dict[str, ParamFacts] = Field(default_factory=dict)
    observation_name: str | None = None
    observation_mappings: list[ObservationMapping] = Field(default_factory=list)
    output_schema: NodeOutputSchema | None = None
    prompt_info: NodePromptInfo | None = None
    # Where its evaluator declares one, laid at the resolve (`pipeline_resolve.py::laid_reply_form`).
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
    def param_keys(self) -> set[str]:
        return {k for k, f in self.params.items() if f.open}

    @property
    def param_keys_held(self) -> set[str]:
        """The config axes a `narrow` locked."""
        return {k for k, f in self.params.items() if f.held and k not in self.prompt_fields}

    @property
    def prompt_fields_held(self) -> set[str]:
        """The prompt fields a `narrow` held, which no search may write."""
        return {k for k, f in self.params.items() if f.held and k in self.prompt_fields}

    @property
    def param_values_narrowed(self) -> set[str]:
        return {k for k, f in self.params.items() if f.narrowed}

    @property
    def param_types(self) -> dict[str, str]:
        return {k: f.json_type for k, f in self.params.items() if f.json_type is not None}

    @property
    def param_descriptions(self) -> dict[str, str]:
        return {k: f.description for k, f in self.params.items() if f.description is not None}

    @property
    def param_allowed_values(self) -> dict[str, list[str]]:
        return {k: f.allowed for k, f in self.params.items() if f.allowed is not None}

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

    def taking(self, fields: Mapping[str, str], *, by: str, author: InputAuthor) -> Mapping[str, str]:
        """*fields* as *by* (*author*'s) sets them here, refusing one it takes from no one: the one its
        reply form supplies (`refuse_scorers_field`), or a field it does not declare (it would render nowhere)."""
        refuse_scorers_field(fields, self.reply_form, node=self.name, by=by, author=author)
        if strays := sorted(set(fields) - set(self.authored_prompt_fields)):
            raise REFUSED_BY[author](
                f"{by} sets {strays} on node {self.name!r}, which takes the prompt fields "
                f"{list(self.authored_prompt_fields)}",
                code="pipeline_config_invalid",
            )
        return fields

    def reply_at(self, call: NodeCall) -> str:
        """Its reply form to a point sending *call* here; ``""`` where it asks nothing (no form, or a
        JSON reply on several slots or to a matcher reading no span)."""
        if (form := self.reply_form) is None:
            return ""
        slot = reply_slot(call, self.output_schema)
        if slot is None and not answers_in_json(call, self.output_schema):
            return form.asked(None)
        return form.asked(slot) if slot is not None and form.spans else ""

    @property
    def provider(self) -> str:
        """``""`` where its config names none, which prices only a model id no other vendor's list holds."""
        return self.current_config.provider or ""

    @property
    def emits_ranking(self) -> bool:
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
        return [] if self.output_schema is None else self.output_schema.description_keys

    def param_row(self, key: str) -> NodeParam:
        """*key*'s row, derived on read: `narrow` and `model_copy` carry the fields, never a kept row."""
        facts = self.params.get(key) or ParamFacts()
        json_type, allowed = facts.json_type, facts.allowed
        if description_path(key) is not None:
            kind: ParamKind = "description"
        elif key in self.prompt_fields:
            kind = "prompt"
        elif json_type in NESTED_PARAM_TYPES:
            kind = "nested"
        elif key == "model":
            kind = "model"
        elif allowed is not None:
            kind = "enum"
        else:
            kind = JSON_TYPES.get(json_type or "string", ((), "string"))[1]
        knob = self.knob_schema or {"properties": {}}
        prop = knob["properties"].get(key)
        return NodeParam(
            key=key,
            kind=kind,
            json_type=json_type,
            words=facts.words,
            description=facts.description or "",
            allowed=allowed,
            open=facts.open or key in self.open_prompt_fields,
            held=facts.held,
            value_schema=facts.value_schema,
            knob={} if prop is None else {"declared": prop["default"], **knob_row(prop, knob.get("$defs") or {})},
        )


def runs_at(node: PipelineNode, key: str, laid: Mapping[str, object]) -> object:
    """The value *node* runs *key* at under *laid*: UNSET is a value too, since the fold writes nothing."""
    current = node.current_config.laid_keys()
    if key in laid or key in current:
        return laid.get(key, current.get(key))
    if key == SCHEMA_TOGGLE_PARAM:
        return ANSWER_AS_JSON if node.output_schema else ANSWER_AS_TEXT
    if (path := description_path(key)) is None:
        return None
    declared = node.output_schema.json_schema if node.output_schema else None
    return str((described_field(laid.get(OUTPUT_SCHEMA_KEY) or declared, path) or {}).get("description") or "")


class NodeParam(NamedTuple):
    """One key a node carries (`PipelineNode.param_row`): its facts from the node's one source."""

    key: str
    kind: ParamKind
    json_type: str | None  # `None`: the node declared no type
    words: list[str]  # what it admits beside that type
    description: str
    allowed: list[str] | None  # `None` is no declared space, never an empty one
    open: bool  # a proposer may write it: an opened axis or an unheld prompt field
    held: bool  # `narrow` took it away
    value_schema: dict[str, Any] | None  # its stated JSON Schema; `None`: the node states a type alone
    knob: Mapping[str, Any]  # the `NodeConfigParam` facts its member's knob declares; `{}` where none


# The layer that laid a value, stamped BY a fold, never diffed against it; declared in fold order,
# a later layer winning. A run's config folds `default` (`defaults.yaml`) through `start`, a
# target's params `dataset` on (`pipeline_resolve.py::PARAM_LAYERS`); `unset` where none laid it.
ParamLayer = Literal[
    "default",
    "dataset",
    "campaign",
    "outer_arm",  # an L4 seat's: the asking run's individual laid on this inner run's config, not its own search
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


NeverAxis = Literal["", "cost_lever", "schema_owned"]


def never_axis(key: str) -> NeverAxis:
    """Why *key* could never be a search axis: a billing key, or the structured-output contract."""
    return "cost_lever" if key in PARAM_FORBIDDEN_KEYS else "schema_owned" if key in SCHEMA_OWNED_FIELDS else ""


class AxisValue(FrozenModel):
    value: str
    inert: bool = Field(description="The node's model answers this axis and refuses the value: listed, never run")
    user_added: bool = Field(description="Neither the declaration nor the node's model offers it")


class NodeConfigParam(FrozenModel):
    """One param a node carries, in the complete per-node list a reader sums `movable_by` over."""

    key: str
    value: Any = None
    declared: Any = Field(default=None, description="The value the manifest declares — a campaign's floor")
    kind: ParamKind
    integer: bool = Field(default=False, description="A `number` row takes whole numbers only")
    nullable: bool = Field(default=False, description="Whether null is a legal value (an opt-in knob, off)")
    minimum: float | None = Field(default=None, description="The least legal value, itself legal")
    exclusive_minimum: float | None = Field(default=None, description="A bound every legal value lies above")
    maximum: float | None = Field(default=None, description="The greatest legal value, itself legal")
    exclusive_maximum: float | None = Field(default=None, description="A bound every legal value lies below")
    options: list[str] = Field(default_factory=list, description="The declaration's menu; `permitted` is what is laid")
    description: str = ""
    summary: str = Field(default="", description="The description's first sentence, cut at a clause where long")
    never_axis: NeverAxis = ""
    movable_by: list[MovableAgent] = Field(default_factory=list)
    held: bool = False
    # "unset" on a DATASET-scoped read, which has no campaign to attribute to.
    source: ParamLayer = "unset"
    # The ticks an axis draws; `[]` on one is "nothing may be picked", never "not stated".
    permitted: list[str] = Field(default_factory=list)
    role: ParamRole = Field(default="", description="The call fact a surface keys this row's control on")
    pickable: Pickable = Field(description="What its reader may steer it to without the babysit act")
    axis: list[AxisValue] = Field(
        default_factory=list, description="A `model`/`enum` row's values in drawing order, the running one first"
    )

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: a free value a lock holds at origin or opens to tuning, one row at a time"
    )
    @property
    def lockable(self) -> bool:
        return self.kind not in ("model", "enum", "prompt") and not self.never_axis


def _row_text(row: NodeConfigParam | None) -> str:
    return "" if row is None or row.value is None else str(row.value)


def _axis(row: NodeConfigParam, caps: ModelCapability | None, models: list[str]) -> list[AxisValue]:
    """*models*: every one declared. A model row's `options` are those a price or a tier left, so they offer fewer."""
    answered = row.role == "effort" and caps is not None and caps.reasoning_efforts is not None
    ladder = list(caps.reasoning_efforts or []) if answered and caps else row.options
    text = _row_text(row)
    listed = [text] if text else []
    listed += [v for v in dict.fromkeys([*ladder, *row.permitted, *row.options]) if v != text]
    offered = {*(models if row.kind == "model" else row.options), *ladder}
    return [AxisValue(value=v, inert=answered and v not in ladder, user_added=v not in offered) for v in listed]


def _with_axis(params: list[NodeConfigParam], menu: CapabilityMenu, models: list[str]) -> list[NodeConfigParam]:
    """Each axis row's values, flagged against the model and provider its node's rows carry."""
    model = next((p for p in params if p.kind == "model"), None)
    provider = next((p for p in params if p.role == "provider"), None)
    caps = menu.get(_row_text(provider), {}).get(_row_text(model)) if model else None
    return [p.model_copy(update={"axis": _axis(p, caps, models)}) if p.kind in ("model", "enum") else p for p in params]


_RST_LITERAL = re.compile(r"``(.+?)``", re.DOTALL)
# Read on the marked text: a stop before a capital, a literal or the end ends a sentence; "e.g. x" and "0.15" end none.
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


class TypedArm(NamedTuple):
    arm: Mapping[str, Any]
    json_type: str
    words: list[str]
    valued: int  # its arms taking any value of their type
    nullable: bool


def typed_arm(prop: Mapping[str, Any], defs: Mapping[str, Any]) -> TypedArm:
    """The one reading of a property's typed arm: its widest valued arm (a `number` over an
    `integer`), else its first typed one; every word arm (`unbounded`) an option beside it."""
    stated = [prop] if "type" in prop else prop.get("anyOf") or [prop]
    arms = [defs[a["$ref"].rsplit("/", 1)[-1]] if "$ref" in a else a for a in stated]
    typed = [a for a in arms if a.get("type") != "null"]
    words = [str(v) for a in typed for v in a.get("enum") or ([a["const"]] if "const" in a else [])]
    valued = [a for a in typed if "enum" not in a and "const" not in a]
    arm = next((a for a in valued if a.get("type") == "number"), (valued or typed or arms)[0])
    json_type = arm.get("type") or ("object" if "properties" in arm else "string")
    return TypedArm(arm, json_type, words, len(valued), len(typed) < len(arms))


def param_arm(schema: Mapping[str, object]) -> TypedArm | None:
    """The typed arm a param's own schema states: `None` where it reaches a `$ref`, names no type, or takes values of two."""
    if "$ref" in json.dumps(schema):
        return None
    read = typed_arm(schema, {})
    return read if isinstance(read.arm.get("type"), str) and read.valued < 2 else None


def knob_row(prop: Mapping[str, Any], defs: Mapping[str, Any]) -> dict[str, Any]:
    """The `NodeConfigParam` fields a knob's JSON Schema property declares."""
    read = typed_arm(prop, defs)
    description = str(prop.get("description") or "")
    return {
        "kind": JSON_TYPES[read.json_type][1] if read.valued else "enum",
        "integer": read.arm.get("type") == "integer",
        "nullable": read.nullable,
        "minimum": read.arm.get("minimum"),
        "exclusive_minimum": read.arm.get("exclusiveMinimum"),
        "maximum": read.arm.get("maximum"),
        "exclusive_maximum": read.arm.get("exclusiveMaximum"),
        "options": read.words,
        "permitted": read.words,
        "description": _plain(description),
        "summary": _summary(description),
    }


class NodeReach(FrozenModel):
    """How far the search reaches on one node: an unmoved param is SHUT, an absent node unknown."""

    open: int
    openable: int
    agents: list[MovableAgent] = Field(default_factory=list)
    held: bool = False
    state: Literal["open", "partial", "locked", "nothing"]
    lockable: int = Field(description="The node's lockable params but its output descriptions")
    params_locked: bool = Field(description="Every one of `lockable` is held at origin; false where there is none")
    descriptions: int = Field(description="Its output schema's described fields")
    descriptions_open: int = Field(description="Those of `descriptions` the search may tune")


def node_reach(params: list[NodeConfigParam]) -> NodeReach:
    openable = [p for p in params if not p.never_axis]
    opened = [p for p in openable if p.movable_by]
    lockable = [p for p in params if p.lockable and p.kind != "description"]
    described = [p for p in params if p.kind == "description"]
    agents = sorted({a for p in opened for a in p.movable_by}, key=MOVABLE_AGENTS.index)
    state: Literal["open", "partial", "locked", "nothing"] = (
        "nothing" if not openable else "locked" if not opened else "open" if len(opened) == len(openable) else "partial"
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
        schema: PipelineSchema,
        rows: dict[str, list[NodeConfigParam]],
        menu: CapabilityMenu,
        *,
        declared: PipelineSchema,
        **fields: Any,
    ) -> Self:
        """*schema*'s graph, each axis row flagged against the model its node's rows carry and what *declared*, the
        schema before narrowing, offers."""
        models = declared.selectable_models()
        axes = {n: _with_axis(p, menu, models) for n, p in rows.items()}
        return cls(view=schema.view, node_config_schema=axes, **fields)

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
    """What one model accepts and costs on one provider; null reasoning efforts are unknown."""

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

    @computed_field(description="SERVED: `context_length` in tokens; null beside it.")  # type: ignore[prop-decorator]
    @property
    def context_length_text(self) -> str | None:
        return None if self.context_length is None else level_text(self.context_length, "tokens")

    @computed_field(description="SERVED: `max_output_tokens` in tokens; null beside it.")  # type: ignore[prop-decorator]
    @property
    def max_output_tokens_text(self) -> str | None:
        return None if self.max_output_tokens is None else level_text(self.max_output_tokens, "tokens")

    @computed_field(description="SERVED: `input_usd_per_mtok` in dollars; null beside it.")  # type: ignore[prop-decorator]
    @property
    def input_usd_per_mtok_text(self) -> str | None:
        return None if self.input_usd_per_mtok is None else level_text(self.input_usd_per_mtok, "usd")

    @computed_field(description="SERVED: `output_usd_per_mtok` in dollars; null beside it.")  # type: ignore[prop-decorator]
    @property
    def output_usd_per_mtok_text(self) -> str | None:
        return None if self.output_usd_per_mtok is None else level_text(self.output_usd_per_mtok, "usd")


# `provider -> model -> capability`; the key is `PipelineNode.provider`, so `""` holds the nodes naming none.
CapabilityMenu = dict[str, dict[str, ModelCapability]]

# One member per `ModelCapability` answer field: a param with no answer field empties its axis in silence.
CAPABILITY_ANSWERED_PARAMS: frozenset[str] = frozenset({"reasoning_effort"})

# NOMINAL rung order, never a measured cost. `default` omits the field, so it has no position.
_EFFORT_LADDER_ORDER: tuple[str, ...] = ("none", "minimal", "low", "medium", "high")


def sent_effort(effort: str | None) -> str | None:
    """``default`` is the one rung that OMITS the field; ``none`` is a provider value, reasoning OFF, never absent."""
    return None if effort == "default" else effort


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


def narrowing_of(params: Iterable[NodeConfigParam], intents: list[ParamIntent]) -> NodeSearchNarrowing:
    """*intents* over *params*, the rows of the layer it is laid over. An axis whose ticks are its row's `permitted`, as
    a set, is untouched and states nothing; any other states its list. Never "is a subset": axes may widen."""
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
        moved = axis and set(intent.allowed) != set(param.permitted)
        if (len(intent.allowed) > 1) if moved else (not param.held if axis else intent.open):
            keys.append(intent.key)
        if moved and intent.allowed:
            allowed[intent.key] = intent.allowed
    return NodeSearchNarrowing(param_keys=keys, prompt_fields_held=held, param_allowed_values=allowed)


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
    # Per node, its `Connector.sent_keys`, laid with them; a node absent here is sent by no connector.
    sent_keys: dict[str, SentKeys] = Field(default_factory=dict)

    def sends(self, node: str, key: str, provider: object) -> bool:
        """Whether *key* laid on *node* reaches *provider*; a key no provider's request carries is its backend's own."""
        if key not in PROVIDER_CALL_KEYS or (sent := self.sent_keys.get(node)) is None:
            return True
        return key in sent and ((to := sent[key]) is None or provider in to)

    @model_validator(mode="after")
    def _names_the_chain_a_round_runs(self) -> PipelineSchema:
        if DEFAULT_PIPELINE not in self.pipelines:
            raise ValueError(f"pipelines declares {sorted(self.pipelines)} and no `default`, the chain a round runs")
        if reserved := sorted(RESERVED_NODE_NAMES & {n.name for n in self.declared_nodes}):
            raise ValueError(f"a node may not be named {reserved}: the pipeline params read it")
        return self

    # Derived on read, never cached: `model_copy` (`narrow`, `running_only`) skip init hooks.

    @property
    def _node_map(self) -> dict[str, PipelineNode]:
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
    def scored_node(self) -> PipelineNode | None:
        """The node scoring reads, the last that runs: its reply is the cell's answer."""
        running = self.running_nodes
        return running[-1] if running else None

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

    def model_options(self, node: PipelineNode) -> list[str]:
        """Empty is a real answer: no value space, so a caller emits nothing, never a free string."""
        declared = node.param_allowed_values.get("model")
        return list(declared) if declared else list(self.available_models)

    def param_options(self, node: PipelineNode, param: str, *, model: str | None = None) -> list[str] | None:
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

    def effort_floor(self, node: PipelineNode) -> str | None:
        """``None`` on an unknown model with no declared ladder: the field is then omitted."""
        offered = self.param_options(node, "reasoning_effort") or ()
        return next((rung for rung in _EFFORT_LADDER_ORDER if rung in offered), None)

    def pinned(self, node: PipelineNode, param: str) -> bool:
        """``None`` (free-valued) and ``[]`` (nothing legal) are NOT pinned."""
        options = self.param_options(node, param)
        return options is not None and len(options) == 1

    def param_indistinct(self, node: PipelineNode, param: str) -> list[str]:
        """Reported only: these values stay legal and offered."""
        answered = self._answering(node, param, None)
        if answered is None or not answered.indistinct_efforts:
            return []
        offered = set(self.param_options(node, param) or ())
        return [v for v in answered.indistinct_efforts if v in offered]

    def _refused(self, node: PipelineNode, param: str, model: str | None) -> list[str] | None:
        """``None`` = not refused, or unknown: a catalogue that said nothing strikes no axis."""
        caps = self._capability(node, model)
        if caps is None or caps.unsupported_params is None:
            return None
        if param not in caps.unsupported_params:
            return None
        current = node.current_config.laid_keys().get(param)
        return [str(current)] if isinstance(current, str | int | float | bool) else []

    def _capability(self, node: PipelineNode, model: str | None) -> ModelCapability | None:
        picked = model if model is not None else node.current_config.model
        if not picked:
            return None
        return self.model_capabilities.get(node.provider, {}).get(picked)

    def _answering(self, node: PipelineNode, param: str, model: str | None) -> ModelCapability | None:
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
        declared: PipelineSchema | None = None,
    ) -> dict[str, list[NodeConfigParam]]:
        """COMPLETE by contract — filter downstream. *laid* is the param fold a node runs (empty on
        a declared read: each node its own config); *declared* is the schema BEFORE narrowing;
        *steer_bound* whether a steer binds its reader to what `pickable` leaves it: a
        campaign read by an account without `campaign.babysit`."""
        # A model row joins the carrier only when no node OWNS a model: an outer L4 search evolves
        # one model fanned across every node, so the carrier is the chain's first that tunes an llm.
        model_declared = any("model" in n.param_keys or n.current_config.model is not None for n in self.declared_nodes)
        carrier = next((s.name for s in self.nodes if s.tunes_llm), None)
        out: dict[str, list[NodeConfigParam]] = {}
        for n in self.declared_nodes:
            params: list[NodeConfigParam] = []
            current = n.current_config.laid_keys()
            resolved = laid.document.get(n.name, current)
            # `param_keys_held` joins: a closed axis unset in `current_config` otherwise leaves the surface.
            keys = n.param_keys | n.param_keys_held | set(current) | set(n.prompt_fields)
            if n.name == carrier and self.available_models and not model_declared:
                keys.add("model")
            declared_node = declared.get_node(n.name) if declared else None
            # The prompt rows lead in the node's declared order: that roster is the editor's.
            ordered = [*n.prompt_fields, *sorted(keys - set(n.prompt_fields) - {OUTPUT_SCHEMA_KEY})]
            for key in ordered:
                row = n.param_row(key)
                # No control for a key no request carries; an axis open on it is shown, to be closed.
                if not row.open and not self.sends(n.name, key, runs_at(n, "provider", resolved)):
                    continue
                # What THIS CAMPAIGN states, as a steer's verdict reads it, never the model-resolved space nor
                # `model_options`, a search's draw where no list is stated: the editor emits it back.
                permitted = list((row.allowed if row.kind in ("model", "enum") else row.words) or ())
                options = permitted
                if row.kind == "model":
                    # The CATALOGUE, never the permitted set: narrowing must not shrink `options`.
                    options = list(self.available_models if model_menu is None else model_menu)
                elif row.kind == "enum":
                    # The toggle's whole space is its menu; the run refuses `json` until a schema exists.
                    toggles = [ANSWER_AS_TEXT, ANSWER_AS_JSON] if key == SCHEMA_TOGGLE_PARAM else None
                    options = toggles or list((declared_node or n).param_row(key).allowed or ())
                never = never_axis(key)
                reach = {"proposer": row.open, "optimizer": key in (own_axes or {}).get(n.name, set())}
                movable: list[MovableAgent] = (
                    [] if never or self.pinned(n, key) else [a for a in MOVABLE_AGENTS if reach[a]]
                )
                params.append(
                    NodeConfigParam(
                        # What its member's knob declares stands over what the node declares.
                        **{
                            "kind": row.kind,
                            "integer": row.json_type == "integer",
                            "options": options,
                            "permitted": permitted,
                            "description": row.description,
                            **row.knob,
                        },
                        key=key,
                        value=runs_at(n, key, resolved),
                        never_axis=never,
                        movable_by=movable,
                        source=laid.stamps.get((n.name, key), "unset"),
                        # A key that could never be an axis is never HELD: there was none to close.
                        held=not never and row.held,
                        role=_PARAM_ROLES.get(key, ""),
                        pickable=pickable(key, steer_bound=steer_bound),
                    )
                )
            out[n.name] = params
        return out

    def node_output_schemas(self) -> dict[str, NodeOutputSchema | None]:
        """Absent is a node that gives no answer; ``None`` one that answers in free text."""
        return {
            n.name: n.output_schema
            for n in self.declared_nodes
            if n.kind in THINKING_KINDS or n.output_schema is not None
        }

    def get_node(self, name: str) -> PipelineNode | None:
        return self._node_map.get(name)

    @property
    def declared_llm_nodes(self) -> list[PipelineNode]:
        """Its declared llm nodes, in declaration order."""
        return [n for n in self.declared_nodes if n.kind is NodeKind.LLM]

    def narrow(self, narrowing: dict[str, NodeSearchNarrowing] | None) -> PipelineSchema:
        """Keys SUBSET, values REPLACE (:class:`NodeSearchNarrowing`)."""
        if not narrowing:
            return self

        out: list[PipelineNode] = []
        for n in self.declared_nodes:
            nv = narrowing.get(n.name)
            if nv is None:
                out.append(n)
                continue
            kept = None if nv.param_keys is None else set(nv.param_keys)
            held = set(n.prompt_fields) & set(nv.prompt_fields_held)
            params: dict[str, ParamFacts] = {}
            # The replaced lists first, as `params` keeps them; then every other key, in its order.
            for key in dict.fromkeys([*n.param_allowed_values, *nv.param_allowed_values, *n.params, *held]):
                facts = n.params.get(key) or ParamFacts()
                update: dict[str, object] = {}
                # Accumulated: narrowing composes (config, frozen snapshot, fork seed).
                if facts.open and kept is not None and key not in kept:
                    update |= {"open": False, "held": True}
                if key in held:
                    update["held"] = True
                if (values := nv.param_allowed_values.get(key)) is not None:
                    # A list restating the declaration closed nothing.
                    narrowed = facts.narrowed or set(values) != set(facts.allowed or ())
                    update |= {"allowed": list(values), "narrowed": narrowed}
                params[key] = facts.model_copy(update=update)
            out.append(n.model_copy(update={"params": params}))
        return self.model_copy(update={"declared_nodes": out})

    def node_configs(self, pipeline_params: PipelineParams) -> NodeChain:
        """Off-chain nodes LEAD, configured ones only: trailing, ``ReplayFeed`` reads a reusable partial."""
        in_chain = {node.name for node in self.nodes}
        result: NodeChain = [
            (node.name, call)
            for node in self.declared_nodes
            if node.name not in in_chain and (call := pipeline_params.nodes.get(node.name)) and call.laid_keys()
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
            for key in sorted(k for k in step.param_keys if not never_axis(k)):
                path, movable = f"{step.name}.harness.{key}", not self.pinned(step, key)
                leaves.append(ValueLeaf(path=path, kind="config", delivery="harness", mutable=movable))
            if step.name not in prompt_nodes:
                continue
            if visibility_of(prompt_delivery) == "on_demand":
                # PINNED: a candidate free to write its own advert wins by making itself uninviting.
                advert = f"{step.name}.artifact.description"
                leaves.append(ValueLeaf(path=advert, kind="prompt", delivery="artifact_meta", mutable=False))
            for key in step.open_prompt_fields:
                path = f"{step.name}.prompt.{key}"
                leaves.append(ValueLeaf(path=path, kind="prompt", delivery=prompt_delivery, mutable=True))
        return tuple(leaves)

    def node_param_keys(self) -> dict[str, set[str]]:
        """Per node, its config axes a search may move: no never-axis and no pinned one."""
        movable = {
            n.name: {k for k in n.param_keys if not never_axis(k) and not self.pinned(n, k)}
            for n in self.declared_nodes
        }
        return {node: keys for node, keys in movable.items() if keys}

    @property
    def emits_ranking(self) -> bool:
        """Some node of the chain ranks AND maps that ranking into what a cell carries."""
        return any(node.emits_ranking and node.output_keys for node in self.nodes)

    def prompt_nodes(self) -> list[PipelineNode]:
        """The running set's prompt-bearing nodes, the chain's first: every one renders its own prompt."""
        return [node for node in self.running_nodes if node.prompt_info is not None]

    def locus_kind(self, node: str, key: str) -> LeafKind:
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
        }
    )
