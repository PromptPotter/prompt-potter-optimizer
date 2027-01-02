"""Where a person's boxes stand on a campaign's page: their own, kept with their account and never with a run."""

from collections.abc import Iterator
from typing import Annotated, Literal

from pydantic import Field, model_validator

from promptpotter.domain.strict_model import FrozenModel

MAX_BOXES = 40

type BoxKind = Literal[
    "figures",
    "chart",
    "candidate",
    "element",
    "new",
    "round",
    "question",
    "node",
    "candidates",
    "questions",
    "optimizer",
    "evidence",
    "files",
]
# The whole tree's own says how many windows high the page stands (`webapp/lib/boxes.ts::fitted`).
type BoxSize = Annotated[float, Field(gt=0, allow_inf_nan=False, description="Its share of its split.")]


class BoxLeaf(FrozenModel):
    """One box."""

    kind: BoxKind
    of: str = Field(
        default="",
        max_length=600,
        description="Which one, of a kind several stand of: a chart's number, a candidate's address. Empty: the kind's own.",
    )
    size: BoxSize


class BoxSplit(FrozenModel):
    """Boxes side by side, or one above the other."""

    dir: Literal["row", "column"]
    tied: bool = Field(description="They share one frame, a line between them; untied, each stands in its own.")
    size: BoxSize
    kids: list[BoxLeaf | BoxSplit] = Field(min_length=2)

    def leaves(self) -> Iterator[BoxLeaf]:
        for kid in self.kids:
            yield from (kid,) if isinstance(kid, BoxLeaf) else kid.leaves()


class Arrangement(FrozenModel):
    """The boxes of a campaign's page, the same on every campaign."""

    tree: BoxLeaf | BoxSplit
    charts: list[Annotated[str, Field(max_length=200)]] = Field(
        max_length=MAX_BOXES,
        description="Each chart as a link spells it (`webapp/lib/address.ts`), without the questions and the formula "
        "one campaign gave it: what a campaign opened without charts in its link starts from.",
    )

    @model_validator(mode="after")
    def _bounded(self) -> Arrangement:
        if isinstance(self.tree, BoxSplit) and sum(1 for _ in self.tree.leaves()) > MAX_BOXES:
            raise ValueError(f"at most {MAX_BOXES} boxes")
        return self
