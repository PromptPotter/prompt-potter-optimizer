"""The dotted-path grammar a door spells a patch in: each ``PATH`` walks a model's own fields, so every bound is the
model's. The CLI's ``--set`` and ``--root`` and a host's settings lay their pairs through it."""

import contextlib
import heapq
import json
import re
import shlex
from collections.abc import Iterable, Iterator, Sequence
from difflib import SequenceMatcher
from enum import StrEnum
from types import UnionType
from typing import Annotated, Any, Literal, Union, get_args, get_origin

from pydantic import BaseModel

from promptpotter.domain.campaign_config import ConfigPatch
from promptpotter.domain.command_payloads import ROOT_GRAMMAR, SET_GRAMMAR
from promptpotter.domain.draft_edit import EditDraftPatch, RootStart
from promptpotter.domain.layer_fold import wire_value
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.shared.errors import OperatorInputError

# The models a host writes as one map, each setting's path to its value.
SETTINGS: tuple[type[BaseModel], ...] = (EditDraftPatch, ConfigPatch, CycleStart, RootStart)


class Typed(str):
    """A value typed at a terminal, read by the field it is laid at; any other is laid as it is."""


def path_patch(model: type[BaseModel], sets: Iterable[tuple[str, Any]]) -> dict[str, Any]:
    """Each ``(PATH, VALUE)`` laid by *model*'s own dotted paths."""
    body: dict[str, Any] = {}
    for path, raw in sets:
        _lay(body, model, path.split("."), raw, path)
    return body


def opened(annotation: object, value: Any) -> Any:
    """A host's *value* for a field typed *annotation*, each of `SETTINGS` in it laid from its paths."""
    for member in _members(annotation):
        if member in SETTINGS and isinstance(value, dict):
            return path_patch(member, value.items())
        if get_origin(member) is list and isinstance(value, list):
            return [opened(get_args(member)[0], item) for item in value]
    return value


def _nested(annotation: object) -> list[type[BaseModel]]:
    return [m for m in _members(annotation) if isinstance(m, type) and issubclass(m, BaseModel)]


def _paths(model: type[BaseModel]) -> Iterator[str]:
    for name, info in model.model_fields.items():
        nested = _nested(info.annotation)
        yield from (f"{name}.{path}" for inner in nested for path in _paths(inner)) if nested else (name,)


def _words(member: object) -> tuple[object, ...]:
    if isinstance(member, type) and issubclass(member, StrEnum):
        return tuple(member)
    return get_args(member) if get_origin(member) is Literal else ()


def _members(annotation: object) -> list[object]:
    """The types *annotation* takes, its bounds and its null apart."""
    held = {Annotated: 1, Union: None, UnionType: None}
    if (origin := get_origin(annotation)) in held:
        return [m for arg in get_args(annotation)[: held[origin]] for m in _members(arg)]
    return [] if annotation is type(None) else [annotation]


def _laid(into: object, annotation: object, rest: list[str], raw: Any, path: str) -> Any:
    """*raw* laid at *rest* under a field typed *annotation*: a model by its fields, a mapping by
    any key, ``Any`` as it comes; at the leaf of a `Typed` one ``null`` clears, text keeps *raw*, or what it holds
    where it is one JSON string whole, a closed set naming the word keeps it, and ``Any`` keeps a word that is no JSON
    for its own model to judge."""
    members = _members(annotation)
    if not rest and not isinstance(raw, Typed):
        if isinstance(raw, dict) and (nested := _nested(annotation)):
            raise OperatorInputError(f"{path!r} is set by the paths under it: {', '.join(_paths(nested[0]))}.")
        return opened(annotation, raw)
    if not rest:
        if raw == "null":
            return None
        words = [w for m in members for w in _words(m)]
        if str in members and raw.startswith('"'):
            with contextlib.suppress(ValueError):
                return json.loads(raw)
        try:
            return raw if raw in words else wire_value(raw, text=str in members)
        except ValueError as exc:
            if Any in members:
                return raw
            said = f"{raw!r} is none of {', '.join(map(str, words))}" if words else exc
            raise OperatorInputError(f"{path}: {said}") from None
    for member in members:
        if member in _nested(annotation):
            return _lay(into if isinstance(into, dict) else {}, member, rest, raw, path)
        if get_origin(member) is dict or member is Any:
            value_type = get_args(member)[1] if member is not Any else Any
            key, *more = rest
            out = into if isinstance(into, dict) else {}
            out[key] = _laid(out.get(key), value_type, more, raw, path)
            return out
    raise OperatorInputError(f"{path!r} reaches past a field that takes a value.")


def _lay(body: dict[str, Any], model: type[BaseModel], path: list[str], raw: Any, whole: str) -> Any:
    head, *rest = path
    info = model.model_fields.get(head)
    if info is None:
        asked = ".".join(path)
        if model.model_config.get("extra") != "allow":
            under = [(p.split(".")[-1] == path[-1], SequenceMatcher(None, asked, p).ratio(), p) for p in _paths(model)]
            near = (whole.removesuffix(asked) + p for *_, p in heapq.nlargest(3, under))
            raise OperatorInputError(
                f"{whole!r} names no field of {model.__name__}: {head!r} is not one of {', '.join(model.model_fields)}. "
                f"Nearest: {', '.join(near)}. A `draft`'s `setup` rows and a campaign's `config-map` say what each takes."
            )
        # A node's own key, its dots included.
        head, rest = asked, []
    body[head] = _laid(body.get(head), Any if info is None else info.annotation, rest, raw, whole)
    return body


def set_pairs(sets: Sequence[str]) -> list[tuple[str, Typed]]:
    pairs = []
    for item in sets:
        path, sep, raw = item.partition("=")
        if not sep:
            raise OperatorInputError(f"expected {SET_GRAMMAR}, got {item!r}.")
        pairs.append((path.strip(), Typed(raw.strip())))
    return pairs


# A comma opens a knob only where `name=` follows it.
_NEXT_KNOB = re.compile(r",(?=[\w.-]+=)")


def _knob_split(spec: str) -> list[str]:
    """A value that is one JSON list, object or string up to the next knob is read whole, commas included; any other
    is plain text to the next knob, its quotes and brackets no grammar's."""
    parts: list[str] = []
    start = 0
    while True:
        at = spec.find("=", start) + 1
        if spec.startswith(("[", "{", '"'), at):
            with contextlib.suppress(ValueError):
                _, end = json.JSONDecoder().raw_decode(spec, at)
                at = end if end == len(spec) or _NEXT_KNOB.match(spec, end) else at
        if (knob := _NEXT_KNOB.search(spec, at)) is None:
            return [*parts, spec[start:]]
        parts.append(spec[start : knob.start()])
        start = knob.end()


def root_request(raw: str) -> dict[str, Any]:
    """`from` is the address it starts from; every other path is the root's own."""
    label, sep, spec = raw.partition(":")
    pairs = set_pairs(_knob_split(spec)) if spec else []
    sources = [value for path, value in pairs if path == "from"]
    if not label or bool(sep) != bool(spec) or len(sources) > 1:
        raise OperatorInputError(f"a root is spelled {ROOT_GRAMMAR}, got {raw!r}")
    if said := {"label", "from_"} & {path for path, _ in pairs}:
        raise OperatorInputError(f"`{said.pop()}` is no setting of a root, spelled {ROOT_GRAMMAR}, got {raw!r}")
    root = {**path_patch(RootStart, [pair for pair in pairs if pair[0] != "from"]), "label": label}
    return {**root, "from_": sources[0]} if sources else root


def evidence_command(campaign_ids: Iterable[str]) -> str:
    """The read of these roots side by side, as a terminal takes it."""
    return shlex.join(["evidence", *(word for one in campaign_ids for word in ("--subject", one))])
