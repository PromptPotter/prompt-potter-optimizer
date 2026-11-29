from __future__ import annotations

import difflib
import re
from collections.abc import Iterable, Mapping
from typing import Any

from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, candidate_delta


def changed_words(parent: str, child: str) -> str:
    old, new = parent.split(), child.split()
    spans: list[str] = []
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        if i2 > i1:
            spans.append(f'-"{" ".join(old[i1:i2])}"')
        if j2 > j1:
            spans.append(f'+"{" ".join(new[j1:j2])}"')
    return " ".join(spans)


IDEA_STOPWORDS: frozenset[str] = frozenset(
    [
        "about",
        "after",
        "also",
        "always",
        "answer",
        "answers",
        "before",
        "being",
        "both",
        "cannot",
        "check",
        "could",
        "does",
        "each",
        "either",
        "else",
        "every",
        "from",
        "give",
        "given",
        "have",
        "here",
        "into",
        "itself",
        "just",
        "more",
        "most",
        "must",
        "never",
        "only",
        "other",
        "over",
        "same",
        "should",
        "show",
        "some",
        "such",
        "than",
        "that",
        "their",
        "them",
        "then",
        "there",
        "these",
        "they",
        "this",
        "those",
        "thus",
        "using",
        "very",
        "what",
        "when",
        "where",
        "which",
        "while",
        "will",
        "with",
        "without",
        "would",
        "your",
    ]
)
IDEA_MIN_TOKEN_CHARS: int = 4
# Fewer content words cannot support a ratio: at 3 tokens one shared word is already 33%.
IDEA_MIN_TOKENS: int = 6
# Overlap coefficient, NOT Jaccard: the union scores a short restatement of a long idea low.
IDEA_MATCH_MARK: float = 0.6
# Stricter than MARK: marking is free and reversible, a wrong rejection costs a slot invisibly.
# Never tighten it to catch missed restatements: on `changes_description` the fingerprint sits at chance.
IDEA_MATCH_REJECT = 0.70


def idea_fingerprint(values: Iterable[str]) -> frozenset[str]:
    """Catches a re-proposal that REUSES vocabulary only: a zero repeat count is no evidence of exploration."""
    words = re.findall(r"[a-z]+", " ".join(values).lower())
    return frozenset(w for w in words if len(w) >= IDEA_MIN_TOKEN_CHARS and w not in IDEA_STOPWORDS)


def same_idea(a: frozenset[str], b: frozenset[str], *, threshold: float) -> bool:
    if len(a) < IDEA_MIN_TOKENS or len(b) < IDEA_MIN_TOKENS:
        return False
    return len(a & b) / min(len(a), len(b)) >= threshold


def candidate_idea(child: OptSearchPoint, parent: OptSearchPoint) -> frozenset[str]:
    """The parent is subtracted WHOLE: the task's vocabulary in unchanged fields convicts unrelated rewrites."""
    delta, held = candidate_delta(child, parent), parent.loci()
    params = delta.params
    written = idea_fingerprint(
        [*delta.prompt.values(), *(str(v) for v in params.values() if v is not None)]
    )
    carried = idea_fingerprint(
        [text for prompt in parent.prompts.values() for text in prompt.fields.values()]
        + [str(held[locus]) for locus in params if locus in held]
    )
    return written - carried


def loci_text(loci: Mapping[Locus, Any]) -> dict[str, str]:
    """The one display spelling of a locus: ``node.key``, its shots comma-joined, a float ``:g``."""
    return {locus.name: _text(value) for locus, value in loci.items()}


def _text(value: object) -> str:
    if isinstance(value, float):
        return f"{value:g}"
    if isinstance(value, tuple):
        return ", ".join(value)
    return str(value)


def group_diff_keys(
    diff_keys: list[str],
    node_param_keys: dict[str, list[str]] | None,
) -> list[tuple[str, list[str]]]:
    """A key whose node prefix is not among *node_param_keys* lands in the ``""`` group."""
    if not node_param_keys:
        return [("", diff_keys)]
    groups: dict[str, list[str]] = {sname: [] for sname in node_param_keys}
    groups[""] = []
    for k in diff_keys:
        prefix = k.split(".", 1)[0]
        groups[prefix if prefix in groups else ""].append(k)
    return [(sname, sorted(keys)) for sname, keys in groups.items() if keys]
