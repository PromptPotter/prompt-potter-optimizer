import random
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from typing import Any

from promptpotter.shared.errors import OperatorInputError, PayloadInvalidError
from promptpotter.shared.extras import Extra


class SourceKind(Enum):
    HUB = "hub"
    GITHUB = "github"
    # A file this tenant uploaded, named by its own content: pinned without a `rev`.
    UPLOAD = "upload"
    # The rows' inputs are the `source:` section itself.
    INLINE = "inline"

    @property
    def extra(self) -> Extra | None:
        return Extra.BENCHMARKS if self is SourceKind.HUB else None

    @property
    def local(self) -> bool:
        return self in (SourceKind.UPLOAD, SourceKind.INLINE)


def _source_lacks(field: str, said: str) -> PayloadInvalidError:
    return OperatorInputError(
        f"the definition's `source:` names no `{field}`: {said}.", code="source_incomplete", details={"lacks": field}
    )


@dataclass(frozen=True, slots=True)
class Source:
    """A definition's ``source:`` section: where the rows come from, at which commit, cut how; the
    recipe it names is core's (`loaders.py::BANK_RECIPES`) or its connector's (`Connector.panel_recipes`)."""

    recipe: str
    kind: SourceKind
    repo: str
    rev: str
    params: Mapping[str, object]

    @classmethod
    def of(cls, section: Mapping[str, object]) -> Source | None:
        if not section:
            return None
        params = dict(section)
        recipe = str(params.pop("recipe", ""))
        if not recipe:
            raise _source_lacks("recipe", f"it names {sorted(section)}")
        kind = next((k for k in (SourceKind.HUB, SourceKind.GITHUB, SourceKind.UPLOAD) if k.value in params), None)
        if kind is None:
            return cls(recipe, SourceKind.INLINE, "", "", params)
        repo = str(params.pop(kind.value))
        if kind is SourceKind.UPLOAD:
            return cls(recipe, kind, repo, "", params)
        # A moving ref re-cuts the bank on the next machine that fetches it, under the name it has.
        rev = str(params.pop("rev", ""))
        if not rev:
            raise _source_lacks("rev", f"it fetches {repo} at no pinned commit")
        return cls(recipe, kind, repo, rev, params)

    @property
    def configs(self) -> tuple[str, ...]:
        return (str(self["config"]),) if "config" in self.params else ()

    def __getitem__(self, key: str) -> Any:
        try:
            return self.params[key]
        except KeyError:
            raise ValueError(f"recipe {self.recipe!r} needs `source.{key}`") from None

    def get(self, key: str, default: Any = None) -> Any:
        return self.params.get(key, default)


# The one seed every cut and bank shuffle takes; changing it re-cuts each bank, so its hash.
BANK_SEED: int = 42


def row_value(row: Mapping[str, object], path: str) -> object:
    """The value at a dotted *path* into *row*: ``metadata.source_dataset``; a row without it refuses."""
    value: object = row
    for key in path.split("."):
        if not isinstance(value, Mapping) or key not in value:
            raise OperatorInputError(
                f"a source row holds no `{path}` (no `{key}` there): {str(row)[:200]}",
                code="source_incomplete",
                details={"lacks": path},
            )
        value = value[key]
    return value


def held_cut(src: Source) -> bool:
    """Whether a panel is its draw's held tail, as its `cut:` declares (`held` | `train`, the default)."""
    cut = str(src.get("cut", "train"))
    if cut not in ("train", "held"):
        raise _source_lacks("cut", f"it names `cut: {cut}`, neither `train` nor `held`")
    return cut == "held"


def stratified[Row: Mapping[str, object]](rows: list[Row], src: Source, *, held: bool, seed: int) -> list[Row]:
    """`per_stratum` rows of each value at the dotted `stratum` path (each of `strata` where it names
    them), each stratum drawn apart under *seed*; the held cut is the next `held_per_stratum` of the
    same draw, so the two never share a row."""
    path, take, strata = str(src["stratum"]), int(src["per_stratum"]), src.get("strata")
    by_stratum: dict[Any, list[Row]] = defaultdict(list)
    for row in rows:
        key = row_value(row, path)
        if strata is None or key in strata:
            by_stratum[key].append(row)
    # The tail's size is the held cut's alone: the training cut declares none.
    end = take + int(src["held_per_stratum"]) if held else take
    picked: list[Row] = []
    for key in sorted(by_stratum):
        group = by_stratum[key]
        indices = list(range(len(group)))
        random.Random(seed).shuffle(indices)
        picked.extend(group[i] for i in (indices[take:end] if held else indices[:take]))
    return picked
