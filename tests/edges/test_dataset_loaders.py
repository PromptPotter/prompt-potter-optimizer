"""A dataset recipe's rows (`application/datasets/loaders.py`): a paragraphs row's rendering."""

from typing import Any

import pytest

from promptpotter.application.datasets import loaders
from promptpotter.domain.dataset_source import Source

pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")


def test_a_paragraphs_row_renders_as_one_title_and_text_paragraph_per_entry(monkeypatch: pytest.MonkeyPatch) -> None:
    row = {
        "question": "Who?",
        "answer": "Ada",
        "context": {"title": ["One", "Two"], "sentences": [["a. ", "b."], ["c."]]},
    }
    monkeypatch.setattr(loaders, "source_rows", lambda *_args, **_kwargs: [row])
    section: dict[str, Any] = {
        "recipe": "columns",
        "hub": "org/repo",
        "rev": "c1",
        "split": "validation",
        "shuffled": False,
        "query": "Question: {question}\n\nContext:\n\n{context}",
        "truth": "answer",
        "paragraphs": {"column": "context", "title": "title", "text": "sentences"},
    }
    src = Source.of(section)
    assert src is not None
    (sample,) = loaders.BANK_RECIPES["columns"](src).load()
    assert (sample.query, sample.ground_truth) == ("Question: Who?\n\nContext:\n\nOne: a. b.\n\nTwo: c.", "Ada"), (
        "paragraphs rendered another query than the title: text paragraphs of the context"
    )
    row["context"] = {"title": ["One"], "sentences": [["a."], ["b."]]}
    with pytest.raises(ValueError):
        loaders.BANK_RECIPES["columns"](src).load()
