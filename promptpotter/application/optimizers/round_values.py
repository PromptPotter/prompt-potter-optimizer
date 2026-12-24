from collections.abc import Collection, Mapping, Sequence

from promptpotter.application.optimizer_contract import RoundSamples
from promptpotter.domain.bank import Sample
from promptpotter.domain.round import OptimizerFact


def mean_on(scores: Mapping[str, float], cells: Collection[str] | None = None) -> float:
    """*scores*' mean on *cells*, on every cell it holds where none are named."""
    keys = scores if cells is None else cells
    return sum(scores[key] for key in keys) / len(keys)


def round_samples(cells: Sequence[Sample], block_size: int) -> RoundSamples:
    """A sampler's draw, walked in *cells*' own order."""
    return RoundSamples(list(cells), list(cells), block_size)


def stat_fact(key: str, label: str, text: str, value: float | None) -> OptimizerFact:
    return OptimizerFact(key=key, label=label, text=text, value=value, kind="stat")


def note_fact(key: str, label: str, text: str) -> OptimizerFact:
    return OptimizerFact(key=key, label=label, text=text, value=None, kind="note")
