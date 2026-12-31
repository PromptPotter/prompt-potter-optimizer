"""A number as a person reads it in its unit, a level or a lift."""

import math
from typing import Literal, NamedTuple

from promptpotter.shared.worded import Worded

# Every unit a read number is in: θ is a fit's logit, which a seed cell carries off its inner run.
# `none` is a formula's whose text says none.
type MeasurandUnit = Literal["rate", "score", "theta", "seconds", "usd", "tokens", "rank", "rounds", "none"]


class UnitFormat(NamedTuple):
    """A level reads ``prefix``, value times ``scale`` at ``digits`` (``None``: `money_places`), ``suffix``."""

    scale: float
    digits: int | None
    prefix: str
    suffix: str
    lift_digits: int | None
    lift_word: str
    compact: bool


# A rate's lift reads in percentage points, never in percent.
UNIT_FORMATS: Worded[MeasurandUnit, UnitFormat] = Worded(
    {
        "rate": UnitFormat(100.0, 0, "", "%", 1, "pts", False),
        "score": UnitFormat(1.0, 3, "", "", 3, "score", False),
        "theta": UnitFormat(1.0, 2, "θ ", "", 3, "logits", False),
        "seconds": UnitFormat(1.0, 2, "", "s", 2, "s", False),
        "usd": UnitFormat(1.0, None, "$", "", None, "USD", False),
        "tokens": UnitFormat(1.0, 0, "", " tok", 0, "tok", True),
        "rank": UnitFormat(1.0, 2, "", "", 2, "ranks", False),
        "rounds": UnitFormat(1.0, 1, "", "", 1, "rounds", False),
        "none": UnitFormat(1.0, 3, "", "", 3, "in no unit", False),
    }
)

_COMPACT_STEPS = ((1_000_000.0, "M"), (1_000.0, "k"))


def money_places(value: float) -> int:
    """THE money rule: three significant digits under a dollar, so a cheap model's cent reads,
    else two places."""
    if value == 0 or abs(value) >= 1:
        return 2
    places = 2 - math.floor(math.log10(abs(value)))
    return places if abs(round(value, places)) < 1 else 2


def _number(value: float, fmt: UnitFormat, digits: int | None, sign: str) -> str:
    scaled = fmt.scale * value
    for step, mark in _COMPACT_STEPS if fmt.compact else ():
        if abs(scaled) >= step:
            return f"{scaled / step:{sign}.1f}{mark}"
    return f"{scaled:{sign}.{money_places(scaled) if digits is None else digits}f}"


def level_text(value: float | None, unit: MeasurandUnit) -> str:
    """A level as a person reads it in its unit; `—` where it is absent."""
    if value is None:
        return "—"
    fmt = UNIT_FORMATS[unit]
    return f"{fmt.prefix}{_number(value, fmt, fmt.digits, '')}{fmt.suffix}"


def numbered(n: int | None, noun: str) -> str:
    return f"{'?' if n is None else n} {noun}{'' if n == 1 else 's'}"


def lift_number(value: float, unit: MeasurandUnit, sign: str = "+") -> str:
    fmt = UNIT_FORMATS[unit]
    return _number(value, fmt, fmt.lift_digits, sign)


# Ties a value to its word and a bound to its pair, so a narrow line breaks only between them.
NBSP = "\N{NO-BREAK SPACE}"


def lift_text(value: float, unit: MeasurandUnit, sign: str = "+") -> str:
    """A lift as a person reads it in its unit: every surface that prints one prints this."""
    return f"{lift_number(value, unit, sign)}{NBSP}{UNIT_FORMATS[unit].lift_word}"
