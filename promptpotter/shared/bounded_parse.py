from __future__ import annotations

from collections.abc import Callable

import yaml


def parse_bounded[S, T](parse: Callable[[S], T], text: S) -> T:
    """The one door for a parser that recurses on what it reads: a text it refuses, or one nested
    past the stack, is the `ValueError` every guard in this tree catches."""
    try:
        return parse(text)
    except (yaml.YAMLError, SyntaxError, RecursionError) as exc:
        raise ValueError(f"not a readable text — {exc}") from exc
