"""The row every formula calls by name, the answer contract a row reading a reply states, and the rows reading
none: arithmetic, ``math`` and ``average``."""

import itertools
import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import NoReturn

from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.scoring import MeasuredCell, ScoringFormulaError, ScoringTermMissingError
from promptpotter.shared.answer_text import AnswerSpan


@dataclass(frozen=True, kw_only=True)
class AnswerContract:
    """What a row reading an answer against a gold states of it, which every reader of a reply asks: its own
    readings are the spans ``answer`` tags ``in_form``, and a ``fell_back`` span is a departure ``ports`` names."""

    # The gold it grades, said to an operator.
    gold: str
    # The grader it ports and each departure from it.
    ports: str
    # Whether one row's gold is of it; `None` where it reads no gold text (a rank), so no bank drafts it.
    grades: Callable[[str], bool] | None = None
    # The span the row reads off a reply and how it found it (`AnswerSpan.form`); `None` where it reads no answer text.
    answer: Callable[[str], AnswerSpan] | None = None
    # What scoring reads; `""` where it compares the raw text.
    reads: str = ""
    # The sentence a text-mode target prompt carries so scoring reads its reply (`reply_form`);
    # `""` where scoring declares no form.
    form: str = ""
    # It reads one of a closed label set, so a bank's labels are enumerated under its form.
    labels: bool = False
    # What a prompt block may presume of a reply this row reads.
    admits: frozenset[Presumption] = frozenset()
    # Where the truth sits in a ranking the row reads of its own, and its width; `None` where it
    # reads none, so its cells carry the backend's (`backend_rank`).
    ranking: Callable[[MeasuredCell], tuple[int | None, int]] | None = None
    # Each graded field's verdict, by name; `None` where the row grades one answer.
    fields: Callable[[str, str], dict[str, bool]] | None = None

    def __post_init__(self) -> None:
        if not self.gold or not self.ports:
            raise ValueError("an answer contract states the gold it grades and the grader it ports")
        if self.labels and not self.form:
            raise ValueError("an answer contract reading a closed label set declares a form to enumerate it under")

    @property
    def note(self) -> str:
        """What scoring reads and the form it asks, told to an optimizer."""
        return f"{self.reads} {self.form}".strip()


@dataclass(frozen=True, kw_only=True)
class Function:
    """A callable a formula names; a row reading an answer against a gold states its ``contract``."""

    name: str
    call: Callable[..., float]
    # Which version of `call` (and of its contract's `answer`) this is, from 1: it rises when either would read
    # some gold and reply otherwise, so a reading keyed under another revision is another grader's.
    revision: int
    # It folds a run of numbers, so it may take a formula's one generator.
    series: bool = False
    # DECLARED: `call` answers 0 or 1, never between, so its mean is a share of hits.
    two_valued: bool
    contract: AnswerContract | None = None


class _Absent:
    """A value the record does not carry (`field` of a name it lacks): read as a number, truth or order, it makes
    the cell unscorable, never a 0; it lives inside one evaluate."""

    def _unread(self, *_: object) -> NoReturn:
        raise ScoringTermMissingError("a formula read a value the record does not carry")

    __bool__ = __float__ = __int__ = __index__ = __abs__ = __round__ = _unread
    __eq__ = __lt__ = __le__ = __gt__ = __ge__ = _unread

    def __repr__(self) -> str:
        return "ABSENT"


ABSENT = _Absent()


def numeric(value: object) -> float:
    """Every arithmetic operand passes through here: an int never grows past a float, so `9**9**9`
    raises OverflowError at once, and a string or list can never be repeated."""
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, _Absent):
        value._unread()
    raise TypeError(f"arithmetic takes numbers, not {type(value).__name__}")


# A formula's one generator reads at most this many items (`bounded`, which the compiler wraps its iterable in).
SERIES_CAP = 256


def bounded(items: Iterable[object]) -> list[object]:
    if len(taken := list(itertools.islice(items, SERIES_CAP + 1))) > SERIES_CAP:
        raise ScoringFormulaError(f"a formula's generator runs over more than {SERIES_CAP} items")
    return taken


def _pow(base: object, exponent: object) -> float:
    return float(numeric(base) ** numeric(exponent))


def _average(*values: object) -> float:
    """Of its arguments, or of the one run it is handed; an absent value raises as any arithmetic does."""
    run = values[0] if len(values) == 1 and isinstance(values[0], Iterable) else values
    if not (numbers := [numeric(v) for v in run]):
        raise ValueError("average of no values")
    return sum(numbers) / len(numbers)


_ARITHMETIC: dict[str, Callable[..., float]] = {"min": min, "max": max, "float": float, "int": int, "bool": bool}
_ARITHMETIC |= {"abs": abs, "round": round, "log": math.log, "sqrt": math.sqrt, "exp": math.exp, "pow": _pow}
ARITHMETIC: tuple[Function, ...] = (
    *(
        Function(name=name, call=call, two_valued=False, series=name in ("min", "max"), revision=1)
        for name, call in _ARITHMETIC.items()
    ),
    Function(name="average", call=_average, two_valued=False, series=True, revision=1),
)
