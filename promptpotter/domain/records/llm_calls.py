"""One LLM call: its start, its heartbeat while blocked, and its answer."""

from collections.abc import Iterator, Mapping
from typing import Any, Literal, get_args

from pydantic import BaseModel, Field, GetJsonSchemaHandler, SerializeAsAny, model_validator
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

from promptpotter.domain.kinds import KindTable
from promptpotter.domain.optimizer_template import FILED
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.spend import TokenAccount
from promptpotter.domain.strict_model import FrozenModel


class ReplyKindTable(KindTable[BaseModel]):
    """A reply kind is stated once, as its member registers it: its shape, and the request model whose
    replies it files. A request model built per call files under its base's kind, found by its MRO."""

    context = FILED

    def __init__(self) -> None:
        super().__init__("reply")
        self._filing: dict[type[BaseModel], str] = {}

    def files(self, kind: str, shape: type[BaseModel], *, request: type[BaseModel] | None = None) -> None:
        self.register(kind, shape)
        self._filing[shape if request is None else request] = kind

    def kind_filing(self, request: type[BaseModel]) -> str | None:
        """The kind a call whose reply *request* validates files its reply under; ``None`` files it untyped."""
        self.registered()
        return next((self._filing[c] for c in request.__mro__ if c in self._filing), None)


# Completed at `maintenance/landing.py::complete_registries`, once every member declaring a kind has loaded.
REPLY_KINDS = ReplyKindTable()


def _model_in(annotation: object) -> type[BaseModel] | None:
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation
    return next((m for arg in get_args(annotation) if (m := _model_in(arg)) is not None), None)


def offered_paths(schema: Mapping[str, object], read_as: type[BaseModel] | None) -> list[str]:
    """Every property path a wire schema offers, dotted, through array items, ``anyOf`` and ``$ref``s, each
    property named as *read_as* names the field it validates into: a field renamed on the wire is offered
    under the name its reply is filed by, and a wire key *read_as* has no field for is the envelope its parse opens,
    so what it holds is offered in its place."""
    defs = schema.get("$defs")

    def walk(node: object, at: str, model: type[BaseModel] | None) -> Iterator[str]:
        if isinstance(node, dict) and isinstance(ref := node.get("$ref"), str) and isinstance(defs, dict):
            node = defs[ref.rsplit("/", 1)[-1]]
        if not isinstance(node, dict):
            return
        for member in node.get("anyOf") or ():
            yield from walk(member, at, model)
        yield from walk(node.get("items"), at, model)
        fields = {} if model is None else model.model_fields
        for wire, held in (node.get("properties") or {}).items():
            name = next((n for n, f in fields.items() if f.validation_alias == wire), wire)
            if model is not None and name not in fields:
                yield from walk(held, at, model)
                continue
            yield (path := f"{at}.{name}" if at else name)
            yield from walk(held, path, _model_in(fields[name].annotation) if name in fields else None)

    return sorted(set(walk(schema, "", read_as)))


class FiledReply(FrozenModel):
    """A parsed reply as its line files it: its kind, what the call offered, and what it said, read
    as the kind's shape. A path of ``said`` not in ``offered`` was never asked, so its value says nothing."""

    kind: str
    offered: list[str]
    said: SerializeAsAny[BaseModel]

    @model_validator(mode="before")
    @classmethod
    def _read_by_kind(cls, data: object) -> object:
        if isinstance(data, dict) and isinstance(kind := data.get("kind"), str):
            return {**data, "said": REPLY_KINDS.parse(kind, data.get("said"))}
        return data

    @classmethod
    def __get_pydantic_json_schema__(cls, _core: CoreSchema, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        """One arm per registered kind, tagged by ``kind``: what `scripts/build_ts_types.py` emits too."""
        shapes = REPLY_KINDS.registered()
        for shape in shapes.values():
            shape.model_rebuild()  # waits out another thread's build, as `StrictModel.model_json_schema` does
        arms = [
            {
                "type": "object",
                "properties": {
                    "kind": {"const": kind},
                    "offered": {"type": "array", "items": {"type": "string"}},
                    "said": handler(shape.__pydantic_core_schema__),
                },
                "required": ["kind", "offered", "said"],
                "additionalProperties": False,
            }
            for kind, shape in shapes.items()
        ]
        return {"oneOf": arms, "discriminator": {"propertyName": "kind"}}


class LLMCallStartRecord(CycleRecord):
    """Pairs with :class:`LLMCallRecord` via ``call_id``, so a long call does not look frozen."""

    record_type: Literal["llm_call_start"] = "llm_call_start"
    call_id: str
    node: str
    round: int | None = None
    model: str | None = None
    prompt_chars: int = 0
    # Injection name → rendered chars. Empty for a node composing no layout and on a cache replay.
    injection_chars: dict[str, int] = Field(default_factory=dict)
    # What the node's ceiling REFUSED, per panel; `injection_chars` reports only what SURVIVED.
    injection_dropped: dict[str, int] = Field(default_factory=dict)

    @property
    def refused_panels(self) -> list[str]:
        """Dropped WHOLE, nothing surviving in ``injection_chars``; a THINNED panel is not one."""
        return sorted(n for n in self.injection_dropped if n not in self.injection_chars)


class LLMCallProgressRecord(CycleRecord):
    """Heartbeat while the provider call is blocked; cache replays skip it."""

    record_type: Literal["llm_call_progress"] = "llm_call_progress"
    call_id: str
    node: str
    round: int | None = None
    elapsed_s: float
    detail: str | None = None


class LLMCallRecord(CycleRecord):
    record_type: Literal["llm_call"] = "llm_call"
    node: str
    round: int | None = None
    call_id: str
    usage: TokenAccount | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
    # None where the call's model files no kind or no parsed reply came back (`payload`'s `error` or `content`).
    reply: FiledReply | None = None
