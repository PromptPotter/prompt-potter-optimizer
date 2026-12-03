"""The `evidence` read on a terminal: every field it serves, a section per subject, a line per field."""

from __future__ import annotations

from enum import Enum
from typing import cast, get_args, get_origin

from pydantic import BaseModel

from promptpotter.application.evidence.read import Evidence
from promptpotter.application.views.render.primitives import said_text
from promptpotter.domain.money_text import usd_text
from promptpotter.domain.paired_reading import Estimate
from promptpotter.domain.said import Said

_UNKNOWN = "unknown"
_INDENT = "  "
_WIDE = 100
_TITLES = ("label", "key", "subject", "name")


def _money(name: str) -> bool:
    return name.endswith("_usd") or "spend" in name


def _scalar(name: str, value: object) -> str:
    if value is None:
        return _UNKNOWN
    if isinstance(value, Said):
        return said_text(value)
    if isinstance(value, Estimate):
        n = _UNKNOWN if value.n is None else value.n
        se = _UNKNOWN if value.se is None else f"{value.se:.4g}"
        return f"{value.text} (n={n}, se={se})"
    if isinstance(value, Enum):
        return str(value.value)
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return usd_text(value) if _money(name) else f"{value:.4g}"
    return str(value)


def _leaf(value: object) -> bool:
    return not isinstance(value, BaseModel | list | tuple | dict) or isinstance(
        value, Said | Estimate
    )


def _title(model: BaseModel) -> str:
    named = next((v for k in _TITLES if isinstance(v := getattr(model, k, None), str)), None)
    first = next((v for _, v in _fields(model) if isinstance(v, str) and v), None)
    return _key(named or first or type(model).__name__)


def _key(key: object) -> str:
    """A cell's key is its query: one line, clipped; `--json` serves it whole."""
    text = " ".join(str(key).split())
    return text if len(text) <= _WIDE // 2 else f"{text[: _WIDE // 2 - 1]}…"


def _absent_section(model: BaseModel, name: str) -> bool:
    """A null section (a model or a list) was not asked or does not apply; a null value is unknown."""
    field = type(model).model_fields.get(name)
    return field is not None and any(
        get_origin(a) in (list, dict) or (isinstance(a, type) and issubclass(a, BaseModel))
        for a in get_args(field.annotation)
    )


def _field_lines(name: str, value: object, depth: int) -> list[str]:
    pad = _INDENT * depth
    if _leaf(value):
        return [f"{pad}{name}: {_scalar(name, value)}"]
    if isinstance(value, BaseModel):
        return [f"{pad}{name}:", *_model_lines(value, depth + 1)]
    keyed = isinstance(value, dict)
    items: list[tuple[object, object]] = (
        list(value.items())
        if isinstance(value, dict)
        else list(enumerate(cast(list[object], value)))
    )
    if not items:
        return [f"{pad}{name}: none"]
    if all(_leaf(v) for _, v in items):
        said = ", ".join(f"{k}={_scalar(name, v)}" if keyed else _scalar(name, v) for k, v in items)
        if not keyed or (len(said) <= _WIDE and "\n" not in said):
            return [f"{pad}{name}: {said}"]
    lines = [f"{pad}{name}:"]
    for k, v in items:
        title = _key(k) if keyed or not isinstance(v, BaseModel) else _title(v)
        lines += _field_lines(f"- {title}", v, depth + 1)
    return lines


def _fields(model: BaseModel) -> list[tuple[str, object]]:
    names = [*type(model).model_fields, *type(model).model_computed_fields]
    return [
        (name, value)
        for name in names
        if (value := getattr(model, name)) is not None or not _absent_section(model, name)
    ]


def _model_lines(model: BaseModel, depth: int) -> list[str]:
    return [line for name, value in _fields(model) for line in _field_lines(name, value, depth)]


def evidence_lines(ev: Evidence) -> list[str]:
    lines: list[str] = []
    for name, value in _fields(ev):
        if isinstance(value, list) and value and all(isinstance(v, BaseModel) for v in value):
            for item in value:
                lines += ["", f"[{name}] {_title(item)}", *_model_lines(item, 1)]
        elif isinstance(value, BaseModel) and not _leaf(value):
            lines += ["", f"[{name}]", *_model_lines(value, 1)]
        else:
            lines += _field_lines(name, value, 0)
    return lines
