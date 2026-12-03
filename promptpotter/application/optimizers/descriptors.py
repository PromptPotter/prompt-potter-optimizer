from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from typing import Literal, assert_never

from promptpotter.application.optimizer_contract import RoundSamples
from promptpotter.domain.bank import Sample
from promptpotter.domain.round import OptimizerFact
from promptpotter.domain.scoring import ROW_GRADES, CellSheet, GradedCell

DescriptorFeature = Literal["target_prompt_chars", "cell_objectives"]


def prompt_chars(rows: Iterable[GradedCell]) -> int | None:
    """Off whichever row carries it: a charged error banks none. ``None`` where no prompt node renders."""
    return next(
        (chars for cell in rows if (chars := cell.facts.pipeline.target_prompt_chars) is not None),
        None,
    )


def cell_objectives(rows: Iterable[GradedCell]) -> dict[str, float]:
    objective = ROW_GRADES["objective"]
    return {cell.key: float(objective.read(cell)) for cell in rows if cell.scored}


def shared_cells(a: Mapping[str, float], b: Mapping[str, float]) -> list[str]:
    """The cells both graded, in *a*'s order: what every peer pairs two readings on."""
    return [key for key in a if key in b]


def mean_on(scores: Mapping[str, float], cells: Collection[str] | None = None) -> float:
    """*scores*' mean on *cells*, on every cell it holds where none are named."""
    keys = scores if cells is None else cells
    return sum(scores[key] for key in keys) / len(keys)


def behaviour_descriptor(
    rows: CellSheet,
    cells: Sequence[str],
    features: Sequence[DescriptorFeature],
) -> list[float] | None:
    """``None`` where the rows cannot place the arm: a cell of ``cells`` ungraded, or no length."""
    graded = cell_objectives(rows)
    out: list[float] = []
    for feature in features:
        match feature:
            case "target_prompt_chars":
                if (chars := prompt_chars(rows)) is None:
                    return None
                out.append(float(chars))
            case "cell_objectives":
                if any(c not in graded for c in cells):
                    return None
                out.extend(graded[c] for c in cells)
            case _:
                assert_never(feature)
    return out


def round_samples(
    cells: Sequence[Sample],
    block_size: int,
    *,
    order: Sequence[Sample] | None = None,
    pool: Sequence[Sample] = (),
) -> RoundSamples:
    """A sampler's draw, walked in *cells*' own order where it names no other."""
    return RoundSamples(list(cells), list(cells if order is None else order), block_size, pool)


def stat_fact(key: str, label: str, text: str, value: float | None) -> OptimizerFact:
    return OptimizerFact(key=key, label=label, text=text, value=value, kind="stat")


def note_fact(key: str, label: str, text: str) -> OptimizerFact:
    return OptimizerFact(key=key, label=label, text=text, value=None, kind="note")
