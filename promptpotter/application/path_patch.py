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

from promptpotter.domain.command_payloads import (
    ROOT_GRAMMAR,
    SET_GRAMMAR,
    MintCampaignPayload,
    RootPatch,
    RootStart,
    StartCheckinPayload,
    StartRunPayload,
    sent,
)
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
    any key, ``Any`` as it comes; at the leaf text keeps *raw*, or what it holds where it is one JSON string whole
    (`spelled`), a closed set naming the word keeps it, and ``Any`` keeps a word that is no JSON for its own model to
    judge."""
    members = _members(annotation)
    if not rest:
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
    """`from` is the address it starts from; every other path is its patch's own."""
    label, sep, spec = raw.partition(":")
    pairs = set_pairs(_knob_split(spec)) if spec else []
    sources = [value for path, value in pairs if path == "from"]
    if not label or bool(sep) != bool(spec) or len(sources) > 1:
        raise OperatorInputError(f"a root is spelled {ROOT_GRAMMAR}, got {raw!r}")
    root = {"label": label, "patch": path_patch(RootPatch, [pair for pair in pairs if pair[0] != "from"])}
    return {**root, "from_": sources[0]} if sources else root


def root_spec(root: RootStart) -> str:
    sets = [] if root.from_ is None else [f"from={root.from_}"]
    sets += path_sets(root.patch.model_dump(mode="json", exclude_unset=True))
    return ":".join([root.label, ",".join(sets)] if sets else [root.label])


def path_sets(laid: Mapping[str, Any], under: str = "") -> list[str]:
    """Each leaf of *laid* at its dotted path, as `path_patch` lays it; a node's knob is laid as JSON (`_laid`), a string's quotes included."""
    out = []
    for key, value in laid.items():
        path = f"{under}{key}"
        if isinstance(value, dict) and value:
            out += path_sets(value, f"{path}.")
        else:
            out.append(f"{path}={json.dumps(value) if '.nodes.' in path else spelled(value)}")
    return out


def spelled(value: object) -> str:
    """A text as it stands, or as the JSON string it is where it would read as another: it holds a next knob, opens as
    a JSON value or carries outer space."""
    if not isinstance(value, str) or value != value.strip() or value.startswith(("[", "{", '"')):
        return json.dumps(value)
    return json.dumps(value) if _NEXT_KNOB.search(value) else value


def evidence_command(campaign_ids: Iterable[str]) -> str:
    """The read of these roots side by side, as a terminal takes it."""
    return shlex.join(["evidence", *(word for one in campaign_ids for word in ("--subject", one))])


def start_command(press: MintCampaignPayload | StartCheckinPayload | StartRunPayload) -> str:
    """*press*, any start or a resume, as a terminal takes it, whole: the line parses back to the same press, but for a
    definition file's block, which no flag spells and its FILE is named for."""
    laid = sent(press)
    flags = [(name, laid.get(name)) for name in ("draft_id", "into", "task_text", "step_rounds")]
    if isinstance(press, StartRunPayload):
        flags = [("campaign_id", press.hop.campaign_id), ("cycle_id", press.hop.cycle_id), *flags]
    else:
        flags += [("roots", root_spec(root)) for root in press.roots]
    for part in ("mode", "budget", "lookahead"):
        flags += [(f"{part}.{name}", value) for name, value in sent(getattr(press, part, None)).items()]
    line = [str(press.kind.cli_verb), *([press.dataset_name] if isinstance(press, MintCampaignPayload) else [])]
    for path, value in flags:
        if value is not None and value is not False:
            # A flag's text is its own argument, read as it stands.
            text = [value if isinstance(value, str) else json.dumps(value)]
            line += [press.cli_spelling(path), *([] if value is True else text)]
    line += ["--config", "FILE"] if laid.get("campaign_config") is not None else []
    config = {
        key: laid[key] for key in ("optimization", "dataset_split", "run_seed") if laid.get(key) not in (None, {})
    }
    for pair in path_sets({"config": config} if config else {}):
        line += ["--set", pair]
    return shlex.join(line)
