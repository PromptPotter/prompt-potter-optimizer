import re
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field
from typing import Any, ClassVar, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, ValidationInfo, create_model, model_validator

from promptpotter.domain.strict_model import StrictModel

TEMPLATE_TOKEN_RE: re.Pattern[str] = re.compile(r"\{\{(\w+)\}\}")
PROMPT_FIELDS: tuple[str, ...] = (
    "persona",
    "task_intent",
    "problem_description",
    "instruction",
    "thinking_style",
    "answer_format",
)
"""The six fields a check-in decomposes a task into, in the order a prompt node declares them."""
# The field carrying a round's changing injection: rendered last, and no lever of an outer's.
INJECTED_FIELD = "problem_description"


class OptimizerPromptTemplate(StrictModel):
    """A prompt the optimizer RUNS ON (`dispatch/llm_call`), never one it produces."""

    RENDER_ORDER: ClassVar[tuple[str, ...]] = (*(f for f in PROMPT_FIELDS if f != INJECTED_FIELD), INJECTED_FIELD)
    """Prefix-cache order: a value that CHANGES between rounds goes in `INJECTED_FIELD`, last."""

    persona: str = ""
    task_intent: str = ""
    problem_description: str = ""
    instruction: str = ""
    thinking_style: str = ""
    answer_format: str = ""

    def render(self) -> str:
        return "\n\n".join(self.prompt_fields().values())

    def slots(self) -> frozenset[str]:
        """Each ``{{slot}}`` its render names: the one parse of a template's tokens."""
        return frozenset(TEMPLATE_TOKEN_RE.findall(self.render()))

    def unknown_slots(self, known: Collection[str]) -> set[str]:
        """Its slots *known* does not fill; each reader refuses them in its own type."""
        return set(self.slots()) - set(known)

    def filled(self, values: Mapping[str, str | int]) -> Self:
        """One pass over the template's own text, so a value is data: a ``{{…}}`` inside one is never
        filled; a slot *values* does not name stays LITERAL, the backend's placeholder to fill."""

        def fill(match: re.Match[str]) -> str:
            return str(values[match[1]]) if match[1] in values else match[0]

        return self.model_copy(update={f: TEMPLATE_TOKEN_RE.sub(fill, v) for f, v in self.prompt_fields().items()})

    def compile_prompt(self, **kwargs: str | int) -> str:
        return self.filled(kwargs).render()

    def prompt_fields(self) -> dict[str, str]:
        return {f: v for f in self.RENDER_ORDER if (v := getattr(self, f))}


# A field the order omits renders nowhere — silently, in a prompt.
assert tuple(OptimizerPromptTemplate.model_fields) == PROMPT_FIELDS


class OptimizerPromptEdits(
    create_model("_Edits", __base__=StrictModel, **dict.fromkeys(PROMPT_FIELDS, (str, None)))  # type: ignore[misc]
):
    """The fields a node sets over its template: an unsent field stays ``None``, as a sent null
    does (it clears in the fold before it reaches this, `layer_fold.py::_laid`), so its
    ``exclude_none`` dump is the edit."""


def _drop_class_description(schema: dict[str, Any], _model: type[BaseModel]) -> None:
    schema.pop("description", None)


# The response model holds these after the call; a decoder held to them pads or cuts to fit.
_HELD_AFTER = frozenset({"minLength", "minProperties", "uniqueItems"})
# What a schema says of itself, which holds an answer to nothing.
_NOTES = frozenset({"$schema", "$id", "$comment", "examples", "default"})
_TYPED = frozenset({"type", "enum", "const", "anyOf", "oneOf", "$ref"})
_UNSENDABLE = frozenset({"patternProperties", "allOf", "not", "if", "dependentRequired", "dependentSchemas"})


def _nullable(schema: dict[str, Any]) -> dict[str, Any]:
    if any(s.get("type") == "null" for s in (schema, *schema.get("anyOf", ()))):
        return {k: v for k, v in schema.items() if k != "default"}
    named = {k: schema[k] for k in ("description", "title") if k in schema}
    inner = {k: v for k, v in schema.items() if k not in ("description", "title", "default")}
    return {"anyOf": [inner, {"type": "null"}], **named}


EDITABLE_TYPES = ("string", "integer", "number", "boolean", "object", "array")
# What `authored_output_schema` holds a filed contract to at its root, as its field's schema states it.
AUTHORED_ROOT: dict[str, Any] = {
    "properties": {"type": {"enum": list(EDITABLE_TYPES)}, "additionalProperties": {"const": False}},
    "required": ["type"],
}


def authored_output_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """An operator's output contract as the wire holds it: each object closed, each field said (one a `required` leaves
    out, as null); what no call can send raises, by its field."""
    try:
        return wire_closed(schema, "the answer", unstated=True)
    except (AttributeError, TypeError) as fault:
        raise ValueError("the answer is no JSON schema") from fault


def wire_closed(schema: dict[str, Any], at: str = "a reply", unstated: bool = False) -> dict[str, Any]:
    """The one wire rule a strict host enforces: every object closed, every property required, one the model may leave
    unsaid nullable (all of them, or *unstated* none, where no `required` says). What it cannot state raises, by its
    place under *at*."""
    kind = schema.get("type")
    if isinstance(kind, list):
        arms = [{"type": "null"} if one == "null" else {**schema, "type": one} for one in kind]
        return wire_closed({"anyOf": arms}, at, unstated)
    out = {k: v for k, v in schema.items() if k not in _HELD_AFTER | _NOTES}
    unsent = [k for k in out if k in _UNSENDABLE or (k == "additionalProperties" and out[k] is not False)]
    if kind not in (None, "null", *EDITABLE_TYPES) or not out.get("$ref", "#/$defs/").startswith("#/$defs/"):
        unsent.append(repr(kind or out.get("$ref")))
    if unsent or not _TYPED & out.keys():
        raise ValueError(f"{at} holds {', '.join(unsent) or 'no type'}, which no call can send")
    # A strict host takes `anyOf` alone.
    if arms := [*out.get("anyOf", ()), *out.pop("oneOf", ())]:
        out["anyOf"] = [wire_closed(arm, at, unstated) for arm in arms]
    if kind == "array":
        out["items"] = wire_closed(out.get("items", {}), f"{at}[]", unstated)
    for key in {"$defs", "properties"} & out.keys():
        out[key] = {name: wire_closed(s, f"{at}.{name}", unstated) for name, s in out[key].items()}
    if kind != "object":
        return out
    props = out.get("properties", {})
    said = set(out.get("required", props if unstated else ()))
    out["properties"] = {n: s if n in said else _nullable(s) for n, s in props.items()}
    out["required"] = list(props)
    out["additionalProperties"] = False
    return out


def unbounded_arrays(node: object, at: str = "") -> list[str]:
    """Each array under a wire schema *node* declaring no `maxItems`, by path: a list with no bound is one a decoder
    may run to `max_tokens`, re-asked at a full call's price. An `edits` list is exempt: it is bounded by its arm's
    `length_budget`, stated in prose, since several edits may land on one field."""
    if isinstance(node, list):
        return [found for i, v in enumerate(node) for found in unbounded_arrays(v, f"{at}[{i}]")]
    if not isinstance(node, dict):
        return []
    here = [at] if node.get("type") == "array" and "maxItems" not in node else []
    return here + [found for k, v in node.items() if k != "edits" for found in unbounded_arrays(v, f"{at}/{k}")]


# The validation context a filed reply is read under (`records/llm_calls.py::ReplyKindTable`).
FILED = object()


def on_arrival[T](check: Callable[[T], T]) -> AfterValidator:
    """*check* where a reply comes in, once: no schema states what it refuses, so a filed reply loads by its shape alone."""

    def _v(value: T, info: ValidationInfo) -> T:
        return value if info.context is FILED else check(value)

    return AfterValidator(_v)


def _unsaid(value: object) -> object:
    if not isinstance(value, dict):
        return value
    kept = {k: _unsaid(v) for k, v in value.items() if v is not None}
    return {k: v for k, v in kept.items() if v != {} or value[k] == {}}


class OptimizerResponseModel(StrictModel):
    """Every model whose JSON Schema goes on the wire; class descriptions are dropped from it."""

    model_config = ConfigDict(json_schema_extra=_drop_class_description)

    @classmethod
    def __pydantic_init_subclass__(cls, **kwargs: Any) -> None:
        # Generation order is field order: a model says what a list of ids holds before the list
        # opens, or the list runs on to `max_tokens` (two banked minimax replies, healed at a price).
        super().__pydantic_init_subclass__(**kwargs)
        named = list(cls.model_fields)
        if (ids := [n for n in named if n.endswith("_ids")]) and named[-len(ids) :] != ids:
            raise TypeError(f"{cls.__name__}: its id lists {ids} must close it, after {named}")

    @classmethod
    def model_json_schema(cls, *args: Any, **kwargs: Any) -> dict[str, Any]:
        return wire_closed(super().model_json_schema(*args, **kwargs))

    # A null is a key left unsaid, and a map it empties is unsaid too: the field keeps its default.
    @model_validator(mode="before")
    @classmethod
    def _null_is_unsaid(cls, data: object) -> object:
        return _unsaid(data)


@dataclass(frozen=True)
class FilledPrompt:
    """``rendered`` is what the node was SHOWN, by panel, so the ledger's breakdown and the prompt agree."""

    prompt_vars: dict[str, str]
    # Its panels' text by the field it stands behind.
    panels: dict[str, str] = field(default_factory=dict)
    rendered: dict[str, str] = field(default_factory=dict)
    # Each `[#id]` row's own placed text, by panel: what a grounding citing that row is read in.
    rows: dict[int, dict[str, str]] = field(default_factory=dict)

    def compose(self, template: OptimizerPromptTemplate) -> OptimizerPromptTemplate:
        """Injected text is data: no slot inside a panel or a slot's value is ever filled."""
        own = template.filled(self.prompt_vars)
        behind = {at: "\n\n".join(t for t in (getattr(own, at), text) if t) for at, text in self.panels.items()}
        return own.model_copy(update=behind)
