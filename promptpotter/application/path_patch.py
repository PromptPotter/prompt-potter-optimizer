"""The dotted-path grammar a door spells a patch in: each ``PATH`` walks a model's own fields, so every bound is the
model's. The CLI's ``--set`` and ``--root`` lay their pairs through it, and a start is spelled back in it
(`start_command`)."""

import contextlib
import json
import re
import shlex
from collections.abc import Iterable, Mapping, Sequence
from enum import StrEnum
from types import UnionType
from typing import Annotated, Any, Literal, Union, get_args, get_origin

from pydantic import BaseModel

from promptpotter.domain.command_payloads import ROOT_GRAMMAR, SET_GRAMMAR, RootStart, StartCheckinPayload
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


def _members(annotation: object) -> list[object]:
    """The types *annotation* takes, its bounds and its null apart."""
    held = {Annotated: 1, Union: None, UnionType: None}
    if (origin := get_origin(annotation)) in held:
        return [m for arg in get_args(annotation)[: held[origin]] for m in _members(arg)]
    return [] if annotation is type(None) else [annotation]


def _laid(into: object, annotation: object, rest: list[str], raw: str, path: str) -> Any:
    """*raw* laid at *rest* under a field typed *annotation*: a model by its fields, a mapping by
    any key, ``Any`` as it comes; at the leaf ``null`` clears, text keeps *raw*, or what it holds where it is one JSON
    string whole (`spelled`), a closed set naming the word keeps it, and ``Any`` keeps a word that is no JSON for its
    own model to judge."""
    members = _members(annotation)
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
    if info is None:
        if model.model_config.get("extra") != "allow":
            raise OperatorInputError(
                f"{whole!r} names no field of {model.__name__}: {head!r} is not one of {', '.join(model.model_fields)}."
            )
        # A node's own key, its dots included.
        head, rest = ".".join(path), []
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


def root_spec(root: RootStart) -> str:
    sets = [] if root.from_ is None else [f"from={root.from_}"]
    sets += path_sets(root.model_dump(mode="json", exclude_unset=True, include={"origin_prompts", "config"}))
    return ":".join([root.label, ",".join(sets)] if sets else [root.label])


def path_sets(laid: Mapping[str, Any], under: str = "") -> list[str]:
    """Each leaf of *laid* at its dotted path, as `path_patch` lays it: a node call's key whole, a node's knob as JSON."""
    out = []
    for key, value in laid.items():
        path = f"{under}{key}"
        if isinstance(value, dict) and value and not re.search(r"\bpipeline_overlay\.[^.]+\.$", under):
            out += path_sets(value, f"{path}.")
        else:
            out.append(f"{path}={json.dumps(value) if '.nodes.' in path else spelled(value)}")
    return out


def spelled(value: object) -> str:
    """A text as it stands, or as the JSON string it is where it would read as another: it holds a next knob, opens as
    a JSON value or carries outer space."""
    if not isinstance(value, str) or value != value.strip() or value == "null" or value.startswith(("[", "{", '"')):
        return json.dumps(value)
    return json.dumps(value) if _NEXT_KNOB.search(value) else value


def evidence_command(campaign_ids: Iterable[str]) -> str:
    """The read of these roots side by side, as a terminal takes it."""
    return shlex.join(["evidence", *(word for one in campaign_ids for word in ("--subject", one))])


def start_command(press: StartCheckinPayload) -> str:
    """*press* as a terminal takes it, whole: the line parses back to the same press."""
    flags: list[tuple[str, Any]] = [("draft_id", press.draft_id), ("into", press.into)]
    flags += [("roots", root_spec(root)) for root in press.roots]
    parts = press.model_dump(mode="json", exclude_unset=True, include={"budget", "lookahead"})
    flags += [(f"{part}.{name}", value) for part, held in parts.items() for name, value in (held or {}).items()]
    line = [str(press.kind.cli_verb)]
    for path, value in flags:
        if value is not None and value is not False:
            # A flag's text is its own argument, read as it stands.
            text = [value if isinstance(value, str) else json.dumps(value)]
            line += [press.cli_spelling(path), *([] if value is True else text)]
    return shlex.join(line)
