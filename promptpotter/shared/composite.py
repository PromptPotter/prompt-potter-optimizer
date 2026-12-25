import re
from collections.abc import Mapping

# A level's value: a number, or a map-valued part's number per key.
LevelValue = float | Mapping[str, float]

_NAME_RE = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")


def extract_level_names(formula: str, available: set[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for match in _NAME_RE.finditer(formula):
        name = match.group(0)
        if name in seen or name not in available:
            continue
        seen.add(name)
        out.append(name)
    return out


def _pairs(names: list[str], levels: Mapping[str, LevelValue]) -> str:
    said: list[str] = []
    for name in names:
        held = levels[name]
        if isinstance(held, Mapping):
            said += [f"{name}[{key}]={value:.3f}" for key, value in held.items()]
        else:
            said.append(f"{name}={held:.3f}")
    return "  ".join(said)


def render_composite_block(name: str, formula: str, levels: Mapping[str, LevelValue]) -> list[str]:
    """The `composite` role part *name*'s level, its *formula* and the *levels* it reads, as a request states them."""
    value = levels[name]
    assert isinstance(value, float), f"the composite part {name!r} is one number per cell"
    head = [f"{name} = {value:.4f}", f"formula:  {formula}"]
    names = extract_level_names(formula, levels.keys() - {name})
    return [*head, f"  {_pairs(names, levels)}"] if names else head
