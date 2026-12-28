"""The one fold of a document's layers: each key laid by the rule the document's schema declares,
each path stamped with the layer that last laid it."""

import copy
import functools
import json
import types
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Annotated, Any, Literal, Union, get_args, get_origin

from pydantic import BaseModel

from promptpotter.shared.errors import OperatorInputError


class Lay(Enum):
    """How a layer's value at a key lays over the fold's, declared as the key's field metadata."""

    # Key by key, each by its own rule: a model's or a mapping's default.
    KEYS = "keys"
    # Replaced whole: every other value's default.
    WHOLE = "whole"
    # A node's call: key by key, and a new model laid without its own route or thinking level drops the old one's.
    CALL = "call"
    # A `CALL` that is a patch of what a later fold lays under it: a key it clears stays a ``null`` for that fold.
    PATCH = "patch"


@dataclass(frozen=True)
class ScopedBy:
    """Declared on a field whose keys address *sibling*: a layer naming another value than the one laid clears it."""

    sibling: str


@dataclass(frozen=True)
class Laid:
    lay: Lay
    # The sibling a change of which clears this key; a fold holding no value of it clears nothing.
    scope: str | None = None


@dataclass(frozen=True)
class LaidAs:
    """Declared on a mapping field holding a partial of *model*: its keys lay by *model*'s rule."""

    model: type[BaseModel]


type Rule = Callable[[tuple[str, ...]], Laid]


def untyped_rule(_at: tuple[str, ...]) -> Laid:
    """A document no schema declares: every mapping laid key by key, every other value whole."""
    return Laid(Lay.KEYS)


# A knob's "no bound", on every layer and every wire: ``null`` is no value but a clear.
Unbounded = Literal["unbounded"]
UNBOUNDED: Unbounded = "unbounded"


@dataclass(frozen=True)
class Layer[N: str]:
    name: N
    # A patch, or a function of the fold so far that returns one.
    patch: Mapping[str, Any] | Callable[[Mapping[str, Any]], Mapping[str, Any]]
    # Typed at this press: a clear of it that meets no value is refused, where one on file is met.
    pressed: bool = False


@dataclass(frozen=True)
class Folded[N: str]:
    document: dict[str, Any] = field(default_factory=dict)
    # Each path a layer laid, to the last layer that laid it.
    stamps: dict[tuple[str, ...], N] = field(default_factory=dict)

    def stamped(self, *at: str) -> dict[str, dict[str, N]]:
        """Per key under *at*, the stamp of each of its own keys."""
        out: dict[str, dict[str, N]] = {}
        for path, name in self.stamps.items():
            if len(path) == len(at) + 2 and path[: len(at)] == at:
                out.setdefault(path[-2], {})[path[-1]] = name
        return out


def laid_by[N: str](rule: Rule, stamps: Mapping[tuple[str, ...], N], path: tuple[str, ...]) -> N | None:
    """The layer that laid *path*'s value: its own stamp, or the stamp of the ancestor a layer laid
    whole over it; ``None`` where no layer laid it (a mapping laid key by key stamps each key)."""
    for end in range(len(path), 0, -1):
        if (name := stamps.get(path[:end])) is not None:
            laid_whole = rule(path[:end]).lay is Lay.WHOLE
            return name if end == len(path) or laid_whole else None
    return None


def fold_layers[N: str](
    rule: Rule,
    layers: Iterable[Layer[N]],
    *,
    under: Folded[N] | None = None,
    as_patch: bool = False,
    onto: Mapping[str, object] | None = None,
) -> Folded[N]:
    """*as_patch*: *layers* are one patch's own, so a key they clear stays a ``null`` for the fold it is laid on, and what
    one name typed under the sibling it leaves (`ScopedBy`) is refused. *onto*: what a later fold lays under them: a
    ``null`` stays over a value of it alone."""
    document = copy.deepcopy(under.document) if under is not None else {}
    stamps = dict(under.stamps) if under is not None else {}
    for layer in layers:
        patch = layer.patch(document) if callable(layer.patch) else layer.patch
        document = _laid(rule, (), document, patch, layer, stamps, as_patch, onto)
    return Folded(document, stamps)


def _laid[N: str](
    rule: Rule,
    at: tuple[str, ...],
    held: Mapping[str, object],
    patch: Mapping[str, object],
    layer: Layer[N],
    stamps: dict[tuple[str, ...], N],
    as_patch: bool,
    onto: Mapping[str, object] | None,
) -> dict[str, object]:
    out = dict(held)
    for key in list(out):
        scope = rule((*at, key)).scope
        if scope is not None and scope in patch and scope in held and patch[scope] != held[scope]:
            if as_patch and stamps.get((*at, key)) == layer.name and isinstance(gone := out[key], Mapping) and gone:
                raise OperatorInputError(
                    f"`{'.'.join((*at, key))}` sets {', '.join(gone)} for {scope} {held[scope]!r}, and {patch[scope]!r} "
                    f"is named beside it. Name one {scope}, and set its own.",
                    code="campaign_config_invalid",
                )
            del out[key]
            _unstamp(stamps, (*at, key), itself=True)
    for key, value in patch.items():
        path = (*at, key)
        if value is None:
            stays = as_patch or (rule(at).lay is Lay.PATCH if onto is None else value_at(onto, path) is not None)
            if out.pop(key, None) is None and layer.pressed and not stays:
                said = f"`{'.'.join(path)}`: nobody set a value there, so there is nothing to clear and its default runs on"
                raise OperatorInputError(said, code="campaign_config_invalid")
            _unstamp(stamps, path, itself=True)
            if stays:
                out[key] = None
            continue
        laid_at = rule(path)
        current, lay = out.get(key), laid_at.lay
        if lay is not Lay.WHOLE and isinstance(value, Mapping):
            base: Mapping[str, object] = current if isinstance(current, Mapping) else {}
            if base is not current:
                _unstamp(stamps, path, itself=False)
            laid = _laid(rule, path, base, value, layer, stamps, as_patch, onto)
            # A container a patch only clears, left empty, goes with it: it reads as never laid.
            if not laid and value:
                out.pop(key, None)
                _unstamp(stamps, path, itself=True)
                continue
            if lay is not Lay.KEYS and value.get("model", base.get("model")) != base.get("model"):
                for of_model in {"route_order", "reasoning_effort"} - value.keys():
                    laid.pop(of_model, None)
                    _unstamp(stamps, (*path, of_model), itself=True)
            out[key] = laid
        else:
            _unstamp(stamps, path, itself=False)
            out[key] = copy.deepcopy(value)
        stamps[path] = layer.name
    return out


def value_at(held: Any, path: tuple[str, ...]) -> Any:
    """What the document *held* holds at *path*; ``None`` where it holds nothing."""
    for key in path:
        held = held.get(key) if isinstance(held, Mapping) else None
    return held


def leaves(at: str, held: object) -> dict[str, object]:
    if not isinstance(held, dict) or not held:
        return {at: held}
    return {path: v for key, value in held.items() for path, v in leaves(f"{at}.{key}" if at else key, value).items()}


def patch_between(rule: Rule, under: Mapping[str, object], over: Mapping[str, object], *at: str) -> dict[str, object]:
    """The patch (``null`` clears) *rule* lays over *under* to make *over*: what *over* states beyond *under*, and nothing
    *under* already holds."""
    out: dict[str, object] = {}
    rescoped = {
        k
        for k in under
        if (scope := rule((*at, k)).scope) is not None and scope in under and over.get(scope) != under[scope]
    }
    for key in under.keys() - over.keys() - rescoped:
        out[key] = None
    for key, value in over.items():
        path = (*at, key)
        laid_at = rule(path)
        held = {} if key in rescoped else under.get(key)
        if laid_at.lay is not Lay.WHOLE and isinstance(value, Mapping) and isinstance(held, Mapping):
            sub = patch_between(rule, held, value, *path)
            if sub or key not in under or key in rescoped:
                out[key] = sub
        elif held != value:
            out[key] = value
    return out


def wire_value(raw: str, *, text: bool) -> Any:
    """A value typed in as text, read by its declared type: a field taking text keeps the word, any other reads *raw* as
    JSON (``null`` the clear), the bare ``unbounded`` its word; every door's typing."""
    if text:
        return raw
    if raw == UNBOUNDED:
        return raw
    try:
        return json.loads(raw)
    except ValueError:
        raise ValueError(
            f"{raw!r} is no value it takes: a number, true, false, null, or a JSON list or object"
        ) from None


def _unstamp(stamps: dict[tuple[str, ...], Any], path: tuple[str, ...], *, itself: bool) -> None:
    for stamped in [p for p in stamps if p[: len(path)] == path and (itself or p != path)]:
        del stamps[stamped]


def rules_of(model: type[BaseModel]) -> Rule:
    """*model*'s declared rule at each path: a `Lay` in a field's metadata, else its type's default."""
    return functools.cache(functools.partial(_rule, model))


def _rule(model: type[BaseModel], at: tuple[str, ...]) -> Laid:
    annotation: Any = model
    metadata: list[object] = []
    for key in at:
        annotation, _ = unwrapped(annotation)
        if get_origin(annotation) is dict:
            annotation, metadata = get_args(annotation)[1], []
        elif is_block(annotation) and (info := annotation.model_fields.get(key)) is not None:
            annotation, metadata = info.annotation, list(info.metadata)
            if (laid_as := next((m for m in metadata if isinstance(m, LaidAs)), None)) is not None:
                annotation = laid_as.model
        else:
            return Laid(Lay.WHOLE)
    base, more = unwrapped(annotation)
    metadata += more
    lay = next((m for m in metadata if isinstance(m, Lay)), Lay.KEYS if is_block(base) else Lay.WHOLE)
    return Laid(lay, next((m.sibling for m in metadata if isinstance(m, ScopedBy)), None))


def unwrapped(annotation: object) -> tuple[Any, list[object]]:
    """*annotation* less its ``Annotated`` and its ``None`` arm, and the metadata it carried."""
    metadata: list[object] = []
    while True:
        if get_origin(annotation) is Annotated:
            annotation, *carried = get_args(annotation)
            metadata += carried
        elif get_origin(annotation) in (Union, types.UnionType):
            arms = [a for a in get_args(annotation) if a is not type(None)]
            if len(arms) != 1:
                return annotation, metadata
            annotation = arms[0]
        else:
            return annotation, metadata


def is_block(annotation: object) -> bool:
    """Whether a value of it has keys of its own: a model, or a mapping."""
    held, _ = unwrapped(annotation)
    return get_origin(held) is dict or (isinstance(held, type) and issubclass(held, BaseModel))
