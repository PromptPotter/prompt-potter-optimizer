from collections.abc import Mapping
from typing import Any

from promptpotter.domain.opt_search_point import Locus


def loci_text(loci: Mapping[Locus, Any]) -> dict[str, str]:
    """The one display spelling of a locus: ``node.key``, its shots comma-joined, a float ``:g``."""
    return {locus.name: _text(value) for locus, value in loci.items()}


def _text(value: object) -> str:
    if isinstance(value, float):
        return f"{value:g}"
    if isinstance(value, tuple):
        return ", ".join(value)
    return str(value)


def group_diff_keys(diff_keys: list[str], node_param_keys: dict[str, list[str]] | None) -> list[tuple[str, list[str]]]:
    """A key whose node prefix is not among *node_param_keys* lands in the ``""`` group."""
    if not node_param_keys:
        return [("", diff_keys)]
    groups: dict[str, list[str]] = {sname: [] for sname in node_param_keys}
    groups[""] = []
    for k in diff_keys:
        prefix = k.split(".", 1)[0]
        groups[prefix if prefix in groups else ""].append(k)
    return [(sname, sorted(keys)) for sname, keys in groups.items() if keys]
