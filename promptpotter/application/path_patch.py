"""The dotted-path grammar a door spells a patch in: each ``PATH`` walks a model's own fields, so every bound is the
model's. The CLI's ``--set`` and ``--arm`` lay their pairs through it, and an arm is spelled back in it (`arm_spec`)."""

import contextlib
import json
import re
from collections.abc import Iterable, Sequence
from enum import StrEnum
from types import UnionType
from typing import Any, Literal, Union, get_args, get_origin

from pydantic import BaseModel

from promptpotter.domain.command_payloads import ARM_GRAMMAR, SET_GRAMMAR, ArmRequest
from promptpotter.domain.draft_edit import OptimizationOverrides
from promptpotter.domain.layer_fold import wire_value
from promptpotter.shared.errors import OperatorInputError


def path_patch(model: type[BaseModel], sets: Iterable[tuple[str, str]]) -> dict[str, Any]:
    """Each ``(PATH, VALUE)`` laid by *model*'s own dotted paths."""
    body: dict[str, Any] = {}
    for path, raw in sets:
        _lay(body, model, path.split("."), raw, path)
    return body


def _words(member: object) -> tuple[object, ...]:
    if isinstance(member, type) and issubclass(member, StrEnum):
        return tuple(member)
    return get_args(member) if get_origin(member) is Literal else ()


def _laid(into: object, annotation: object, rest: list[str], raw: str, path: str) -> Any:
    """*raw* laid at *rest* under a field typed *annotation*: a model by its fields, a mapping by
    any key, ``Any`` as it comes; at the leaf text, or a closed set naming the word, keeps it."""
    split = get_origin(annotation) in (Union, UnionType)
    members = [m for m in get_args(annotation) if m is not type(None)] if split else [annotation]
    if not rest:
        words = [w for m in members for w in _words(m)]
        try:
            return raw if raw in words else wire_value(raw, text=str in members)
        except ValueError as exc:
            said = f"{raw!r} is none of {', '.join(map(str, words))}" if words else exc
            raise OperatorInputError(f"{path}: {said}") from None
    for member in members:
        if isinstance(member, type) and issubclass(member, BaseModel):
            return _lay(into if isinstance(into, dict) else {}, member, rest, raw, path)
        if get_origin(member) is dict or member is Any:
            value_type = get_args(member)[1] if member is not Any else Any
            key, *more = rest
            out = into if isinstance(into, dict) else {}
            out[key] = _laid(out.get(key), value_type, more, raw, path)
            return out
    raise OperatorInputError(f"{path!r} reaches past a field that takes a value.")


def _lay(body: dict[str, Any], model: type[BaseModel], path: list[str], raw: str, whole: str) -> Any:
    head, *rest = path
    info = model.model_fields.get(head)
    if info is None and model.model_config.get("extra") != "allow":
        raise OperatorInputError(
            f"{whole!r} names no field of {model.__name__}: {head!r} is not one of {', '.join(model.model_fields)}."
        )
    body[head] = _laid(body.get(head), Any if info is None else info.annotation, rest, raw, whole)
    return body


def set_pairs(sets: Sequence[str]) -> list[tuple[str, str]]:
    pairs = []
    for item in sets:
        path, sep, raw = item.partition("=")
        if not sep:
            raise OperatorInputError(f"expected {SET_GRAMMAR}, got {item!r}.")
        pairs.append((path.strip(), raw.strip()))
    return pairs


# A comma opens a knob only where `name=` follows it.
_NEXT_KNOB = re.compile(r",(?=[\w.]+=)")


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


def arm_request(raw: str) -> dict[str, Any]:
    arm_key, sep, spec = raw.partition("=")
    if not sep or not spec:
        raise OperatorInputError(f"an arm is spelled {ARM_GRAMMAR}, got {raw!r}")
    optimizer, *knobs = _knob_split(spec)
    return {
        "arm_key": arm_key,
        "optimization": path_patch(OptimizationOverrides, set_pairs([f"optimizer={optimizer}", *knobs])),
    }


def spelled(value: object) -> str:
    return value if isinstance(value, str) else json.dumps(value)


def arm_spec(arm: ArmRequest) -> str:
    knobs = arm.optimization.model_dump(mode="json", exclude_unset=True)
    head = f"{arm.arm_key}={knobs.pop('optimizer')}"
    nodes = (knobs.pop("nodes", None) or {}).items()
    sets = [f"{field}={spelled(value)}" for field, value in sorted(knobs.items())]
    # A node knob is laid as JSON (`_laid`), a string's quotes included.
    sets += [f"nodes.{n}.config.{k}={json.dumps(v)}" for n, o in nodes for k, v in o["config"].items()]
    return ",".join([head, *sets])
