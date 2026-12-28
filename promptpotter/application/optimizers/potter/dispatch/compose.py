from collections.abc import Mapping
from itertools import groupby

from promptpotter.application.optimizers.fence import UntrustedText, fence_untrusted
from promptpotter.application.optimizers.potter.dispatch.bundle import Item

SECTION_SEP = "\n\n"


def _text(item: Item, quoted: frozenset[int]) -> str:
    return item.short if item.short is not None and item.row in quoted else item.text


def _emit(items: list[Item], quoted: frozenset[int]) -> str:
    """Each run of dataset text in one fence, the renderer's own text bare."""
    parts: list[str] = []
    for untrusted, run in groupby(items, key=lambda i: isinstance(i.text, UntrustedText)):
        text = SECTION_SEP.join(_text(i, quoted) for i in run)
        parts.append(fence_untrusted(UntrustedText(text)) if untrusted else text)
    return SECTION_SEP.join(parts)


def joined(panels: Mapping[str, list[Item]]) -> tuple[dict[str, str], dict[int, dict[str, str]]]:
    """Each panel's text, a silent one's "", and each row's own text by panel, as shown: what a grounding citing it is
    read in. A row quoted whole in one panel says its short form in the others, and dataset text of no one row (an opening
    every query shares) is said by the first panel that needs it."""
    quoted = frozenset(i.row for items in panels.values() for i in items if i.whole and i.row is not None)
    rows: dict[int, dict[str, str]] = {}
    said: set[str] = set()
    once: dict[str, list[Item]] = {}
    for name, items in panels.items():
        once[name] = [i for i in items if i.row is not None or i.text not in said]
        said |= {i.text for i in items if i.row is None and isinstance(i.text, UntrustedText)}
        for item in items:
            if item.row is not None:
                rows.setdefault(item.row, {})[name] = _text(item, quoted)
    return {name: _emit(items, quoted) for name, items in once.items()}, rows
