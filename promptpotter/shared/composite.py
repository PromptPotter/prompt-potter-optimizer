import re
from collections.abc import Mapping

SHORT_NAMES: dict[str, str] = {
    "fitness": "fit",
    "error_rate": "err",
    "degraded_rate": "degr",
    "latency": "lat",
    "cost": "usd",
    "tokens": "tok",
    "source_recall": "src",
    "candidate_recall": "cand",
    "cache_hit_rate": "cache",
    "mean_retrieval_shortfall": "retr",
}

# A level's value: a number, or a map-valued part's number per key.
LevelValue = float | Mapping[str, float]

_FULL_BY_SHORT: dict[str, str] = {short: full for full, short in SHORT_NAMES.items()}

# Longest-first so the alternation never settles for a shorter prefix.
_ALL_SHORT_CODES: tuple[str, ...] = tuple(sorted(SHORT_NAMES.values(), key=len, reverse=True))
_SHORT_CODE_RE = re.compile(r"\b(" + "|".join(re.escape(c) for c in _ALL_SHORT_CODES) + r")\b")

_NAME_RE = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")


def to_short_formula(formula: str) -> str:
    return _NAME_RE.sub(lambda m: SHORT_NAMES.get(m.group(0), m.group(0)), formula)


def inline_short_formula_values(formula_short: str | None, levels: Mapping[str, LevelValue] | None) -> str | None:
    if formula_short is None:
        return None
    if not levels:
        return formula_short
    values = {short: float(v) for short, full in _FULL_BY_SHORT.items() if isinstance(v := levels.get(full), float)}

    def _sub(match: re.Match[str]) -> str:
        code = match.group(0)
        v = values.get(code)
        return f"{code}|{v:.3f}" if v is not None else code

    return _SHORT_CODE_RE.sub(_sub, formula_short)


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


def render_composite_oneliner(name: str, value: float) -> str:
    return f"{name}={value:.4f}"


def _pairs(names: list[str], levels: Mapping[str, LevelValue], *, use_short_names: bool) -> str:
    said: list[str] = []
    for name in names:
        spelled = SHORT_NAMES.get(name, name) if use_short_names else name
        held = levels[name]
        if isinstance(held, Mapping):
            said += [f"{spelled}[{key}]={value:.3f}" for key, value in held.items()]
        else:
            said.append(f"{spelled}={held:.3f}")
    return "  ".join(said)


def render_composite_block(
    name: str,
    formula: str | None,
    levels: Mapping[str, LevelValue],
    *,
    reference: float | None = None,
    use_short_names: bool = False,
    unlisted: frozenset[str] = frozenset(),
) -> list[str]:
    """The `composite` role part *name*'s level, its *formula* and the *levels* it reads; in short-names mode every
    level but *name* and the *unlisted* (the `hit` role's part)."""
    value = levels[name]
    assert isinstance(value, float), f"the composite part {name!r} is one number per cell"
    line1 = f"{name} = {value:.4f}"
    if reference is not None:
        delta = value - reference
        line1 += f"   reference={reference:.4f}  Δ{delta:+.4f}"

    if not formula:
        return [f"{line1}  (formula unavailable)"]

    if use_short_names:
        line2 = f"formula:  {inline_short_formula_values(formula, levels) or formula}"
    else:
        line2 = f"formula:  {formula}"

    shown = {n: v for n, v in levels.items() if n != name and n not in unlisted}
    names = list(shown) if use_short_names else extract_level_names(formula, set(shown))
    if not names:
        return [line1, line2]
    return [line1, line2, f"  {_pairs(names, shown, use_short_names=use_short_names)}"]
