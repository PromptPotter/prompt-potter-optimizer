"""The row every formula calls by name, the answer contract a row reading a reply states, and the rows reading
none: arithmetic, ``math``, ``clamp`` and ``keep`` (`ARITHMETIC`), the rows folding a run (`SERIES_ROWS`), the rows
reading an arm against a reference (`PAIR_ROWS`), and the rows reading a field of arms at once (`FIELD_SCOPE_ROWS`)."""

import itertools
import math
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from statistics import median
from typing import NamedTuple, NoReturn, cast

from promptpotter.application.intelligence.rasch import p_best_shares
from promptpotter.domain.paired_reading import MeasurandUnit
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.scoring import BindingAbsentError, MeasuredCell, NonFiniteError, ScoringFormulaError
from promptpotter.shared.answer_text import AnswerSpan
from promptpotter.shared.statistics import (
    TWO_VALUES,
    discordant_counts,
    e_process_clears,
    mean_difference,
    paired_mean_t,
    sign_test_clears,
)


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
    # Its equality of a span and a gold, by which a reply commits one label of a bank's closed set
    # (`answer_text.py::committed_label`); `None` where the row reads no such set.
    equates: Callable[[str, str], bool] | None = None
    # What a prompt block may presume of a reply this row reads.
    admits: frozenset[Presumption] = frozenset()
    # Where the truth sits in a ranking the row reads of its own, and its width; `None` where it
    # reads none, so its cells carry the backend's (`backend_rank`).
    ranking: Callable[[MeasuredCell], tuple[int | None, int]] | None = None

    def __post_init__(self) -> None:
        if not self.gold or not self.ports:
            raise ValueError("an answer contract states the gold it grades and the grader it ports")
        if self.equates and not (self.answer and self.form):
            raise ValueError("an answer contract reading a closed label set declares its span and an open bank's form")


class Range(NamedTuple):
    """What an expression answers (`compiler.py::_range`): its closed value set where it has one, its bounds, and the
    unit a level of it reads in where its text says one."""

    value_set: frozenset[float] | None = None
    lo: float = -math.inf
    hi: float = math.inf
    unit: MeasurandUnit | None = None

    @classmethod
    def of(cls, values: frozenset[float]) -> Range:
        return cls(values, min(values), max(values), "rate" if values <= TWO_VALUES else None)

    @property
    def binary(self) -> bool:
        return self.value_set is not None and self.value_set <= TWO_VALUES

    @property
    def settled(self) -> float | None:
        """Its one value, where it has one."""
        return self.lo if self.lo == self.hi else None

    @property
    def span(self) -> float | None:
        """Its bounds' width, where both are finite and apart."""
        return width if math.isfinite(width := self.hi - self.lo) and width > 0 else None


def two_valued(*_: Range) -> Range:
    return Range.of(TWO_VALUES)


def unit_interval(*_: Range) -> Range:
    return Range(lo=0.0, hi=1.0)


def _from_zero(*_: Range) -> Range:
    return Range(lo=0.0)


# The widest finite set the walk carries through an operator; past it, bounds alone.
_SET_CAP = 64


def monotone(op: Callable[..., float]) -> Callable[..., Range]:
    """The range of *op*, monotone in each argument: its arguments' sets combined where each is closed and small, else
    their bounds' corners (``0 * inf`` and ``inf - inf`` name no corner)."""

    def answers(*args: Range) -> Range:
        sets = [r.value_set or () for r in args]
        if all(sets) and math.prod(map(len, sets)) <= _SET_CAP:
            return Range.of(frozenset(float(op(*combo)) for combo in itertools.product(*sets)))
        corners = [c for combo in itertools.product(*((r.lo, r.hi) for r in args)) if (c := op(*combo)) == c]
        return Range(None, min(corners, default=0.0), max(corners, default=0.0))

    return answers


def either(*args: Range) -> Range:
    """One of *args*' values: their sets' union, else their bounds' hull; the unit they share."""
    sets = [r.value_set or frozenset() for r in args]
    if args and all(sets):
        return Range.of(frozenset().union(*sets))
    units = {r.unit for r in args}
    return Range(
        None,
        min((r.lo for r in args), default=-math.inf),
        max((r.hi for r in args), default=math.inf),
        units.pop() if len(units) == 1 else None,
    )


def _least_or_most(pick: Callable[..., float]) -> Callable[..., Range]:
    return lambda *args: args[0] if len(args) == 1 else monotone(pick)(*args)


def _hull(*args: Range) -> Range:
    """A mean or a median lies within its values' hull, and takes none of their set."""
    held = either(*args)
    return Range(None, held.lo, held.hi, held.unit)


def _median_of(*args: Range) -> Range:
    """A median of two-valued values may fall between them: no share, so its unit is no `rate`."""
    held = _hull(*args)
    return held._replace(unit=None) if held.unit == "rate" else held


def _clamped(held: Range) -> Range:
    inside = monotone(lambda v: max(0.0, min(1.0, v)))(held)
    return inside if inside.unit is not None else inside._replace(unit="rate" if held.unit == "rate" else None)


@dataclass(frozen=True, kw_only=True)
class Function:
    """A callable a formula names; a row reading an answer against a gold states its ``contract``."""

    name: str
    call: Callable[..., float]
    # Which version of `call` (and of its contract's `answer`) this is, from 1: it rises when either would read
    # some gold and reply otherwise, so a reading keyed under another revision is another grader's.
    revision: int
    # It folds a run of numbers, so it may take a formula's one generator, and one argument over a selection (`rows=`).
    series: bool = False
    # What it answers off what its arguments answer; unbounded where its row states nothing.
    answers: Callable[..., Range] = lambda *_: Range()
    # It may answer many values: a series row handed one folds the cell's own run.
    many: bool = False
    contract: AnswerContract | None = None
    # It reads an arm against a reference (`over=`), on the cells both hold: `call` takes the arm's values and the
    # reference's, paired, in the arm's order.
    pair: bool = False
    # The fewest cells a pair row reads: on fewer it is absent (`BindingAbsentError`), never 0.
    least: int = 1
    # It sends: a part whose text calls it is asked of a provider before its cell is graded (`Evaluator.sending`).
    sends: bool = False
    # It reads a text part, by name, as its first argument (`render`'s template).
    takes_text: bool = False
    # It reads a confidence at the admission its reader hands (`FieldArgs.admission`); handed none, it is absent.
    at_admission: bool = False
    # It reads its argument as a place on the argument's range (`Range.span`), so a knob's text states one that has it.
    on_span: bool = False


class _Absent:
    """A value the record does not carry (`field` of a name it lacks): read as a number, truth or order, it makes
    the cell unscorable, never a 0; it lives inside one evaluate."""

    def _unread(self, *_: object) -> NoReturn:
        raise BindingAbsentError("a formula read a value the record does not carry")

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


def _run(values: tuple[object, ...]) -> list[float]:
    """The numbers a series row folds: its arguments, the one run it is handed, or a map-valued part's values; an
    absent value raises as any arithmetic does."""
    run = values[0] if len(values) == 1 and isinstance(values[0], Iterable) else values
    return [numeric(v) for v in (run.values() if isinstance(run, Mapping) else run)]


_SERIES_FOLDS: dict[str, Callable[[Sequence[float]], float]] = {
    "average": lambda values: sum(values) / len(values),
    "median": lambda values: float(median(values)),
}


def _series(name: str) -> Callable[..., float]:
    def call(*values: object) -> float:
        if not (numbers := _run(values)):
            raise ValueError(f"{name} of no values")
        return _SERIES_FOLDS[name](numbers)

    return call


def _clamp(value: object) -> float:
    """Into 0..1; a non-finite value is missing data, never a perfect 1 (``min(1.0, nan)`` is 1.0)."""
    if not math.isfinite(number := numeric(value)):
        raise NonFiniteError(f"clamp of {number!r}")
    return max(0.0, min(1.0, number))


def _keep(value: object, weight: object, anchor: object) -> float:
    """At *anchor* or below a cell keeps its score, at twice it loses half of *weight*."""
    x, w, a = numeric(value), numeric(weight), numeric(anchor)
    if a <= 0.0 or not 0.0 <= w <= 1.0:
        raise ValueError(f"keep reads a weight in 0..1 against an anchor above 0, not {w} against {a}")
    return round(1 - w, 9) + w * a / max(a, x)


_PLAIN: dict[str, Callable[..., float]] = {"float": float, "int": int, "round": round, "log": math.log, "pow": _pow}
_FROM_ZERO: dict[str, Callable[..., float]] = {"abs": abs, "sqrt": math.sqrt, "exp": math.exp}
ARITHMETIC: tuple[Function, ...] = (
    Function(name="min", call=min, series=True, answers=_least_or_most(min), revision=1),
    Function(name="max", call=max, series=True, answers=_least_or_most(max), revision=1),
    Function(name="bool", call=bool, answers=two_valued, revision=1),
    *(Function(name=name, call=call, revision=1) for name, call in _PLAIN.items()),
    *(Function(name=name, call=call, answers=_from_zero, revision=1) for name, call in _FROM_ZERO.items()),
    Function(name="clamp", call=_clamp, answers=_clamped, revision=1),
    Function(name="keep", call=_keep, answers=unit_interval, revision=1),
)
_SLOT_RE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


def slots_of(template: str) -> frozenset[str]:
    """The `{name}` slots of a template; a brace pair holding no identifier is no slot."""
    return frozenset(_SLOT_RE.findall(template))


def _render(template: object, **slots: object) -> str:
    """One pass: a `{name}` inside a slot's value is not filled."""
    return _SLOT_RE.sub(lambda m: _text(slots[m.group(1)]), _text(template))


def _tail(text: object, n: object) -> str:
    held, keep = _text(text), int(numeric(n))
    return held[-keep:] if len(held) > keep else held


def _text(value: object) -> str:
    if isinstance(value, _Absent):
        value._unread()
    if not isinstance(value, str):
        raise TypeError(f"a text is asked for, not {type(value).__name__}")
    return value


class NoVerdictError(BindingAbsentError):
    """A grader's reply names none of its table's letters: the part is absent, never a 0, and the reply stays filed."""


def letter_of(reply: str, letters: Iterable[str], pick: str) -> str | None:
    """The table's letter *reply* names, its first or last as *pick* says; ``None`` where it names none."""
    found = re.findall(rf"\b([{''.join(sorted(letters))}])\b", reply.strip().upper())
    return (found[0] if pick == "first" else found[-1]) if found else None


def score_of(
    reply: object, table: Mapping[str, float], *, pick: str = "first", labels: Mapping[str, str] | None = None
) -> float:
    """The table's number for the letter *reply* names (`letter_of`)."""
    if (letter := letter_of(_text(reply), table, pick)) is None:
        said = sorted((labels or {}).values()) or sorted(table)
        raise NoVerdictError(f"grader returned no verdict in {said}: {_text(reply)[:120]!r}")
    return float(table[letter])


def _unsent(*_: object, **__: object) -> NoReturn:
    raise BindingAbsentError("a model's reply is read inside a grade alone, where a reply store is held")


# The rows a grader is written in: a text part rendered, a model asked, its reply scored (J6).
TEXT_ROWS: tuple[Function, ...] = (
    Function(name="render", call=_render, takes_text=True, revision=1),  # type: ignore[arg-type]
    Function(name="tail", call=_tail, revision=1),  # type: ignore[arg-type]
    Function(name="model", call=_unsent, sends=True, revision=1),
    Function(name="score_of", call=score_of, answers=lambda _reply, table, *_: table, revision=1),
)
# The rows folding a run, each of which may read a selection's rows (`rows=`).
SERIES_ROWS: tuple[Function, ...] = (
    Function(name="average", call=_series("average"), series=True, answers=_hull, revision=1),
    Function(name="median", call=_series("median"), series=True, answers=_median_of, revision=1),
)


def _lift(arm: list[float], reference: list[float]) -> float:
    """The arm's mean minus the reference's, over the cells both hold (`statistics.py::mean_difference`)."""
    if not arm:
        raise BindingAbsentError("lift over no shared cell")
    return mean_difference(arm, reference)


def _wins(arm: list[float], reference: list[float]) -> float:
    """The shared cells where the arm scores above the reference."""
    return float(discordant_counts(arm, reference)[0])


def _losses(arm: list[float], reference: list[float]) -> float:
    """The shared cells where the arm scores below the reference."""
    return float(discordant_counts(arm, reference)[1])


def _difference(*args: Range) -> Range:
    """A difference of two values in one hull."""
    held = _hull(*args)
    return Range(None, held.lo - held.hi, held.hi - held.lo)


def _outscored_p(arm: list[float], reference: list[float]) -> float:
    """The one-sided p that the reference scores above the arm, on the cells both hold (a paired t-test)."""
    if (p := paired_mean_t(reference, arm, tail="greater")[3]) is None:
        raise BindingAbsentError("outscored_p over fewer than two shared cells")
    return p


# The rows reading an arm against a reference (`over=`), each over the cells both hold.
PAIR_ROWS: tuple[Function, ...] = (
    Function(name="lift", call=_lift, answers=_difference, revision=1, pair=True),
    Function(name="outscored_p", call=_outscored_p, answers=unit_interval, revision=1, pair=True, least=2),
    Function(name="wins", call=_wins, answers=_from_zero, revision=1, pair=True),
    Function(name="losses", call=_losses, answers=_from_zero, revision=1, pair=True),
)


# A member's values of a field row's argument, and its reference's, each by cell key.
type FieldPair = tuple[Mapping[str, float], Mapping[str, float]]


class FieldArgs(NamedTuple):
    """What a field row reads (`compiler.py::CompiledExpression.read_field`): by member, its argument's values and
    its reference's by cell key, and the pairs it carries from earlier rounds, a key free to repeat; how many cells
    the members were handed, valued or not; the admission its reader hands; and what the argument answers. A
    row answers, by member, its value and the cells it read, ``None`` where absent."""

    members: Mapping[str, FieldPair]
    earlier: Mapping[str, Sequence[FieldPair]]
    handed: int
    admission: float | None
    answers: Range


type MemberReads = dict[str, tuple[float, int] | None]


def _counts(field: FieldArgs) -> dict[str, tuple[int, int, int] | None]:
    """Each member's wins and losses over its reference on the cells both hold, its earlier pairs' added (each a
    fresh draw), and their count; ``None`` on none."""
    out: dict[str, tuple[int, int, int] | None] = {}
    for key, pair in field.members.items():
        both = [
            (own[cell], ref[cell]) for own, ref in (pair, *field.earlier.get(key, ())) for cell in own if cell in ref
        ]
        out[key] = (*discordant_counts([a for a, _ in both], [b for _, b in both]), len(both)) if both else None
    return out


def _confidence(clears: Callable[..., list[bool]]) -> Callable[[FieldArgs], MemberReads]:
    """A flag per member at its reader's admission, the family every member it is handed; a member with no shared cell
    is absent and still counted; read with no admission, every member is absent."""

    def call(field: FieldArgs) -> MemberReads:
        counts = _counts(field)
        if field.admission is None:
            return dict.fromkeys(counts)
        read = {key: held for key, held in counts.items() if held is not None}
        flags = clears([(won, lost) for won, lost, _ in read.values()], field.admission, len(counts))
        cleared = {key: (float(flag), read[key][2]) for key, flag in zip(read, flags, strict=True)}
        return {key: cleared.get(key) for key in counts}

    return call


def _p_best(field: FieldArgs) -> MemberReads:
    """Each member's share of the posterior draws in which it is the field's best (`rasch.py::p_best_shares`), each
    read on its own cells on the argument's range, seeded by the count of cells handed; a member with none is
    absent."""
    lo = field.answers.lo
    if (span := field.answers.span) is None:
        return dict.fromkeys(field.members)
    responses = {key: {c: (v - lo) / span for c, v in own.items()} for key, (own, _) in field.members.items()}
    shares, _, _ = p_best_shares(responses, field.handed, binary=field.answers.binary)
    return {key: None if key not in shares else (shares[key], len(responses[key])) for key in field.members}


# The rows reading every member of a field at once (`over=<field>`), each against the adopted pick.
FIELD_SCOPE_ROWS: tuple[Function, ...] = (
    Function(
        name="sign_test",
        call=cast("Callable[..., float]", _confidence(sign_test_clears)),
        answers=two_valued,
        revision=1,
        at_admission=True,
    ),
    Function(
        name="e_process",
        call=cast("Callable[..., float]", _confidence(e_process_clears)),
        answers=two_valued,
        revision=1,
        at_admission=True,
    ),
    Function(
        name="p_best", call=cast("Callable[..., float]", _p_best), answers=unit_interval, revision=2, on_span=True
    ),
)
