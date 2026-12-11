"""Rules of a definition's `source:` cut (`domain/dataset_source.py`): which rows a panel holds."""

import pytest

from promptpotter.domain.dataset_source import Source, held_cut, stratified
from promptpotter.shared.errors import OperatorInputError

_ROWS = [{"id": n, "family": family} for n, family in enumerate("aaaaabbbbb")]


def _source(**params: object) -> Source:
    harbor = dict.fromkeys(("agent", "environment", "template", "fields", "task_prefix"), "x")
    source = Source.of({"recipe": "harbor_tasks", **harbor, "stratum": "family", "per_stratum": 2, **params})
    assert source is not None
    return source


def test_a_panel_is_the_held_tail_only_where_its_cut_says_so() -> None:
    # A held size declares the tail's length, never the panel's role: a train cut stays the train rows.
    for params, held in (
        ({}, False),
        ({"held_per_stratum": 1}, False),
        ({"cut": "train", "held_per_stratum": 1}, False),
        ({"cut": "held", "held_per_stratum": 1}, True),
    ):
        source = _source(**params)
        assert held_cut(source) is held, params
        train = {row["id"] for row in stratified(_ROWS, source, held=False, seed=42)}
        cut = {row["id"] for row in stratified(_ROWS, source, held=held_cut(source), seed=42)}
        assert (cut.isdisjoint(train) and bool(cut)) if held else cut == train, params


def test_a_cut_naming_neither_role_refuses() -> None:
    with pytest.raises(OperatorInputError):
        held_cut(_source(cut="holdout", held_per_stratum=1))
