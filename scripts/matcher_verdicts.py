"""Each gold-reading matcher's verdicts on a hostile table, by the contract revision they were read at.

`build_specs.py` files the digests in `docs/specs/matcher-verdicts.generated.json` and refuses a matcher that
reads otherwise under the revision it declared; `tests/rules/test_scoring_formula.py` reads the table's inputs."""

from typing import Any

from promptpotter.application.scoring.formula.matchers import FUNCTIONS
from promptpotter.shared.hashing import stable_hash

# Golds a matcher has read as another answer: a choice letter, an article, bare punctuation, a fraction.
HOSTILE_GOLDS = ("A", "the", "An", ".", "1/3", "-1/2", "1,000", "3")
# Each gold-reading matcher's reply form, stating one answer.
STATED = {
    "label_match": "so **{}**",
    "em_match": "so **{}**",
    "math_match": "so \\boxed{{{}}}",
    "gsm8k_match": "so\n#### {}",
    "aime_match": "so \\boxed{{{}}}",
    "list_rr": "{}",
}


def matcher_verdicts() -> dict[str, dict[str, Any]]:
    read: dict[str, dict[str, Any]] = {}
    for name, form in STATED.items():
        matcher = FUNCTIONS.get(name)
        assert matcher.answer is not None
        replies = [*(form.format(gold) for gold in HOSTILE_GOLDS), ""]
        scores = [[matcher.call(reply, gold) for reply in replies] for gold in HOSTILE_GOLDS]
        spans = [matcher.answer(reply).text for reply in replies]
        read[name] = {"revision": matcher.revision, "digest": stable_hash([*scores, spans], length=8)}
    return read
