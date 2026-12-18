"""The row every formula calls by name, and the rows that need no matcher: arithmetic and ``math``."""

import math
from collections.abc import Callable
from dataclasses import dataclass

from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.shared.answer_text import AnswerSpan


@dataclass(frozen=True, kw_only=True)
class Function:
    """A callable a formula names, declaring its whole contract, which every reader asks. A row stating a ``gold``
    is a matcher (`matchers.py::_matcher`): its own readings are the spans ``answer`` tags ``in_form``, and a
    ``fell_back`` span is a departure ``ports`` names."""

    name: str
    call: Callable[..., float]
    # The gold it grades, said to an operator; `""` where it grades none, so it is no matcher.
    gold: str = ""
    # Whether one row's gold is of it; `None` where it reads no gold text (a rank, a function), so no bank drafts it.
    grades: Callable[[str], bool] | None = None
    # The span `call` reads off a reply and how it found it (`AnswerSpan.form`); `None` where it reads no answer text.
    answer: Callable[[str], AnswerSpan] | None = None
    # What scoring reads; `""` where it compares the raw text, or grades nothing.
    reads: str = ""
    # The sentence a text-mode target prompt carries so scoring reads its reply (`reply_form`);
    # `""` where scoring declares no form.
    form: str = ""
    # It reads one of a closed label set, so a bank's labels are enumerated under its form.
    labels: bool = False
    # What a prompt block may presume of a reply this matcher reads.
    admits: frozenset[Presumption] = frozenset()
    # Where the truth sits in a ranking `call` reads of its own, and its width; `None` where it
    # reads none, so its cells carry the backend's (`backend_rank`).
    ranking: Callable[[MeasuredCell], tuple[int | None, int]] | None = None
    # DECLARED: `call` answers 0 or 1, never between, so its mean is a share of hits.
    two_valued: bool
    # It folds a run of numbers, so it may take a formula's one generator.
    series: bool = False
    # Each graded field's verdict, by name; `None` where `call` grades one answer.
    fields: Callable[[str, str], dict[str, bool]] | None = None
    # The grader it ports and each departure from it; `""` where it grades nothing.
    ports: str = ""
    # Which contract this is, from 1: it rises when `call` or `answer` would read some gold and reply
    # otherwise, so a reading keyed under another revision is another grader's (`contract_revisions`).
    revision: int

    @property
    def note(self) -> str:
        """What scoring reads and the form it asks, told to an optimizer."""
        return f"{self.reads} {self.form}".strip()


def numeric(value: object) -> float:
    """Every arithmetic operand passes through here: an int never grows past a float, so `9**9**9`
    raises OverflowError at once, and a string or list can never be repeated."""
    if isinstance(value, int | float):
        return float(value)
    raise TypeError(f"arithmetic takes numbers, not {type(value).__name__}")


def _pow(base: object, exponent: object) -> float:
    return float(numeric(base) ** numeric(exponent))


_ARITHMETIC: dict[str, Callable[..., float]] = {"min": min, "max": max, "float": float, "int": int, "bool": bool}
_ARITHMETIC |= {"abs": abs, "round": round, "log": math.log, "sqrt": math.sqrt, "exp": math.exp, "pow": _pow}
ARITHMETIC: tuple[Function, ...] = tuple(
    Function(name=name, call=call, two_valued=False, series=name in ("min", "max"), revision=1)
    for name, call in _ARITHMETIC.items()
)
