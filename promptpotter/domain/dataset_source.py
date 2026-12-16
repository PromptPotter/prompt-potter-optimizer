import random
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from typing import Any

from promptpotter.shared.errors import OperatorInputError, PayloadInvalidError
from promptpotter.shared.extras import Extra
from promptpotter.shared.hashing import stable_hash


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
class Recipe:
    """The keys a recipe's code reads off its section; *fetches*: its rows are `dataset_hub.py::source_rows`'s."""

    keys: tuple[str, ...]
    fetches: bool = False


# Every recipe a section may name, by its builder's: core's (`loaders.py`) or a connector's (`panel_recipes`).
RECIPES: Mapping[str, Recipe] = {
    "rows": Recipe(("items", "shuffled")),
    "columns": Recipe(("query", "truth", "shuffled"), fetches=True),
    "table": Recipe(("query", "truth")),
    "repo_file": Recipe(("path", "tasks")),
    "harbor_tasks": Recipe(("agent", "environment", "template", "fields", "task_prefix"), fetches=True),
}


@dataclass(frozen=True, slots=True)
class Source:
    """A definition's ``source:`` section: where the rows come from, at which commit, cut how by its
    `RECIPES` row; a key the recipe reads and the section lacks refuses at this parse, never at a cut."""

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
        if recipe not in RECIPES:
            raise _source_lacks("recipe", f"it names `recipe: {recipe}`, none of {sorted(RECIPES)}")
        kind = next(
            (k for k in (SourceKind.HUB, SourceKind.GITHUB, SourceKind.UPLOAD) if k.value in params), SourceKind.INLINE
        )
        repo = str(params.pop(kind.value, ""))
        # A moving ref re-cuts the bank on the next machine that fetches it, under the name it has.
        rev = "" if kind.local else str(params.pop("rev", ""))
        if not kind.local and not rev:
            raise _source_lacks("rev", f"it fetches {repo} at no pinned commit")
        needs = [*RECIPES[recipe].keys]
        if RECIPES[recipe].fetches and not kind.local and "path" not in params:
            needs.append("split" if kind is SourceKind.HUB else "path")
        if "stratum" in params:
            needs += ["per_stratum", *(["held_per_stratum"] if params.get("cut") == "held" else [])]
        if lacks := next((key for key in needs if key not in params), None):
            raise _source_lacks(lacks, f"recipe `{recipe}` reads it")
        return cls(recipe, kind, repo, rev, params)

    @property
    def configs(self) -> tuple[str, ...]:
        return (str(self["config"]),) if "config" in self.params else ()

    def __getitem__(self, key: str) -> Any:
        return self.params[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.params.get(key, default)


# The one seed every cut and bank shuffle takes; changing it re-cuts each bank
# (`loaders.py::_source_identity` hashes it, beside the code a cut runs).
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
    them), each stratum drawn apart under *seed* and its own key; the held cut is the next `held_per_stratum` of the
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
        random.Random(stable_hash([seed, key])).shuffle(indices)
        picked.extend(group[i] for i in (indices[take:end] if held else indices[:take]))
    return picked
