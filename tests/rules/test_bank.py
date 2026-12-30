"""The fence of what a prompt is filled with (`domain/bank.py::Bank.fills`): never the right answer's column."""

from promptpotter.domain.bank import Bank, Sample
from promptpotter.shared.errors import OperatorInputError


def test_no_name_a_prompt_may_hold_fills_the_right_answer() -> None:
    truths = ["alpha", "beta", "gamma"]
    for told, keeps in (
        (False, lambda _truth: "a passage"),
        (True, lambda truth: truth),
        (True, lambda truth: f" {truth.upper()} "),
    ):
        rows = [
            Sample(id=i, query=f"q{i}", ground_truth=f"#### {truth}", kept_columns={"note": keeps(truth)})
            for i, truth in enumerate(truths)
        ]
        try:
            bank = Bank.of(rows)
        except OperatorInputError:
            assert told, "a column that tells no answer was refused"
            continue
        assert not told, "a column holding the right answer is kept for a prompt to name"
        for row, truth in zip(bank.samples, truths, strict=True):
            assert not [name for name, text in bank.fills(row).items() if truth in text], "a fill tells the answer"
