"""The LABEL arm only: the backend destructures ``answer_fields`` first, outside this repo."""

import json
import re
import string
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from typing import NamedTuple

from promptpotter.application.scoring.formula.functions import (
    ABSENT,
    ARITHMETIC,
    FIELD_SCOPE_ROWS,
    PAIR_ROWS,
    SERIES_ROWS,
    TEXT_ROWS,
    AnswerContract,
    Function,
    two_valued,
    unit_interval,
)
from promptpotter.domain.bank import Bank
from promptpotter.domain.pipeline_schema import NodeRole, PipelineNode, ReplyForm
from promptpotter.domain.scoring import (
    BindingAbsentError,
    MeasuredCell,
    ScoringFormulaError,
    extract_item_label,
    find_rank,
)
from promptpotter.shared.answer_text import (
    NO_SPAN,
    AnswerSpan,
    committed_label,
    extract_boxed_number,
    extract_gsm8k_number,
    extract_last_bold,
    extract_last_boxed,
    extract_plan_block,
    extract_solution,
    gold_number,
    span_number,
    text_list_items,
    text_list_rank,
)
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.plugin_registry import Registry
from promptpotter.shared.worded import Worded


def _number_match(reply: Callable[[str], AnswerSpan]) -> Callable[[str, str], float]:
    """The gold's number (`gold_number`) against the one *reply* reads, as the rationals they denote."""

    def match(predicted: str, ground_truth: str) -> float:
        gt = span_number(gold_number(ground_truth))
        return 1.0 if gt is not None and gt == span_number(reply(predicted)) else 0.0

    return match


def _rr(k: int | None) -> float:
    return 1.0 / k if k else 0.0


def _list_rr(predicted: str, ground_truth: str) -> float:
    return _rr(text_list_rank(predicted, ground_truth))


def _ranking_rank(facts: MeasuredCell) -> tuple[int | None, int]:
    ranking = facts.pipeline.result_ranking or ()
    return find_rank(ranking, facts.ground_truth), len(ranking)


def backend_rank(facts: MeasuredCell, nodes: Sequence[PipelineNode]) -> tuple[int | None, int] | None:
    """The truth's place among the backend's candidates, a miss where a candidate source of the chain's *nodes* ran and
    left none; ``None`` where none ran and the reply is no ranking of two (a lone LLM's one answer is a width-1 list)."""
    sought = any(n.role is NodeRole.CANDIDATE_SOURCE and facts.pipeline.ran(n.name) for n in nodes)
    return _ranking_rank(facts) if sought or len(facts.pipeline.result_ranking or ()) > 1 else None


def _line_rank(facts: MeasuredCell) -> tuple[int | None, int]:
    lines = text_list_items(facts.predicted)
    return text_list_rank(facts.predicted, facts.ground_truth), len(lines)


def _bbeh_equates(span: str, ground_truth: str) -> bool:
    """The tolerances are google-deepmind/bbeh ``evaluate.py``'s (``preprocess_sample`` + ``fuzzy_match``). Ours: over a
    closed label set it is asked of each label a span may commit (`answer_text.py::committed_label`)."""
    p = span.strip().strip("_").strip().lower()
    p = p.replace(", ", ",").replace("**", "").split("\n")[0].removesuffix(".")
    if p.startswith("$") and p.endswith("$"):
        p = p[1:-1]
    for wrapper in ("boxed{", "text{", "texttt{"):
        if wrapper in p and p.endswith("}"):
            p = p[:-1].split(wrapper)[1]
    g = extract_last_bold(ground_truth).line.lower().replace(", ", ",")
    if p == g:
        return True
    if len(p) == 3 and p[0] == "(" and p[-1] == ")":
        return p[1] == g
    if len(g) == 3 and g[0] == "(" and g[-1] == ")":
        return g[1] == p
    try:
        if float(p) == float(g):
            return True
    except ValueError:
        pass
    return (
        p.replace("'", "") == g.replace("'", "") or f"[{g}]" == p or f"[{p}]" == g or (p.endswith("?") and p[:-1] == g)
    )


_ARTICLES_RE = re.compile(r"\b(a|an|the)\b")
# Group 1 is a point or a dash between digits, or a sign or point opening a number: kept.
_PUNCTUATION_RE = re.compile(rf"((?<=\d)[.\-](?=\d)|(?<![\w.])[.\-](?=\.?\d))|[{re.escape(string.punctuation)}]")


def _squad_normalize(text: str) -> str:
    """SQuAD's ``normalize_answer``, but a number keeps its point and sign: stripped, 1.3 is 13."""
    kept = _PUNCTUATION_RE.sub(lambda m: m.group(1) or "", text.lower())
    return " ".join(_ARTICLES_RE.sub(" ", kept).split())


def _squad_equates(span: str, ground_truth: str) -> bool:
    """SQuAD's ``normalize_answer`` on both sides; an empty span misses a graded gold."""
    return _squad_normalize(span) == _squad_normalize(ground_truth)


def _span_match(equates: Callable[[str, str], bool]) -> Callable[[str, str], float]:
    return lambda predicted, ground_truth: float(
        equates((said := extract_last_bold(predicted)).text, ground_truth) or equates(said.line, ground_truth)
    )


_MATH_TEXT_RE = re.compile(r"\\(?:text|textbf|mathrm|mbox)\{([^{}]*)\}")
_MATH_REWRITES = (
    ("\\dfrac", "\\frac"),
    ("\\tfrac", "\\frac"),
    ("\\left", ""),
    ("\\right", ""),
    ("\\!", ""),
    ("\\,", ""),
    ("\\;", ""),
    ("\\ ", ""),
    ("^{\\circ}", ""),
    ("^\\circ", ""),
    ("\\%", ""),
    ("\\$", ""),
    ("$", ""),
)


def _math_normalize(answer: str) -> str:
    """hendrycks/math ``is_equiv``'s string rules, less its decimal-to-fraction rewrite."""
    s = answer.split("\\text{ ")[0]
    for old, new in _MATH_REWRITES:
        s = s.replace(old, new)
    s = _MATH_TEXT_RE.sub(r"\1", s)
    s = "".join(s.split()).rstrip(".")
    s = re.sub(r"\\frac(\d)(\d)", r"\\frac{\1}{\2}", s)
    s = re.sub(r"\\sqrt(\d)", r"\\sqrt{\1}", s)
    if s.count("=") == 1 and len(s.split("=")[0]) <= 2:
        s = s.split("=")[1]
    if re.fullmatch(r"-?\d+\.0+", s):
        s = s.split(".")[0]
    ratio = re.fullmatch(r"(-?\d+)/(\d+)", s)
    return f"\\frac{{{ratio.group(1)}}}{{{ratio.group(2)}}}" if ratio else s


def _math_match(predicted: str, ground_truth: str) -> float:
    p = _math_normalize(_math_answer(predicted).text)
    return 1.0 if p == _math_normalize(ground_truth) else 0.0


_CLOCK_RE = re.compile(r"(\d{1,2}):(\d{2})(AM|PM)")


def _clock(text: str) -> int:
    m = _CLOCK_RE.fullmatch(text.strip())
    if m is None:
        raise ValueError(text)
    return (int(m[1]) % 12 + (12 if m[3] == "PM" else 0)) * 60 + int(m[2])


def _meetings_met(
    steps: list[str],
    friends: dict[str, tuple[str, int, int, int]],
    place: str,
    clock: int,
    travel: dict[str, dict[str, int]],
) -> int:
    """google-deepmind/natural-plan ``evaluate_meeting_planning.py::validator_from_text``: valid meetings before the first fault."""
    met: set[str] = set()
    for step in steps:
        try:
            if step.startswith("You start"):
                continue
            if step.startswith("You travel"):
                destination = step.split("travel to ")[1].split(" in")[0].strip()
                clock += travel[place][destination]
                place = destination
            elif step.startswith("You wait"):
                until = _clock(step.split("wait until ")[1].split(".")[0])
                if until <= clock:
                    raise ValueError(step)
                clock = until
            elif step.startswith("You meet"):
                person = step.split("meet ")[1].split(" for")[0].strip()
                where, opens, closes, minutes = friends[person]
                if person in met or place != where or clock < opens or clock + minutes > closes:
                    raise ValueError(step)
                met.add(person)
                clock += minutes
            else:
                raise ValueError(step)
        except KeyError, IndexError, ValueError:
            break
    return len(met)


def _meeting_plan_match(predicted: str, ground_truth: str) -> float:
    gold = json.loads(ground_truth)
    (place, at), *constraints = gold["constraints"]
    friends = {
        name: (where, _clock(span.split("to")[0]), _clock(span.split("to")[1]), minutes)
        for name, where, span, minutes in constraints
    }
    start = _clock(at)
    steps = [step.strip() for step in extract_solution(predicted).text.split(".") if step.strip()]
    met = _meetings_met(steps, friends, place, start, gold["dist_matrix"])
    best = _meetings_met(gold["golden_plan"], friends, place, start, gold["dist_matrix"])
    return 1.0 if met == best else 0.0


_BLOCKSWORLD_STEP_RE = re.compile(
    r"(pick up|put down|unstack|stack) the (\w+) block(?: (from on top of|on top of) the (\w+) block)?\.?"
)


def _blocksworld_plan_match(predicted: str, ground_truth: str) -> float:
    """PlanBench task 1 as VAL grades it: every step's preconditions hold, then every goal fact."""
    gold = json.loads(ground_truth)
    below: dict[str, str] = dict(gold["below"])
    holding: str | None = None

    def clear(block: str | None) -> bool:
        return block in below and block not in below.values()

    for line in extract_plan_block(predicted).text.lower().splitlines():
        if not (step := line.strip()):
            continue
        m = _BLOCKSWORLD_STEP_RE.fullmatch(step)
        if m is None:
            return 0.0
        verb, top, preposition, under = m.groups()
        if verb == "pick up":
            ok = preposition is None and holding is None and below.get(top) == "table" and clear(top)
        elif verb == "unstack":
            ok = preposition == "from on top of" and holding is None and below.get(top) == under
            ok = ok and clear(top)
        elif verb == "put down":
            ok = preposition is None and holding == top
        else:
            ok = preposition == "on top of" and holding == top and clear(under)
        if not ok:
            return 0.0
        if verb in ("pick up", "unstack"):
            holding = top
            del below[top]
        else:
            below[top] = under or "table"
            holding = None
    return 1.0 if all(below.get(top) == under for top, under in gold["goal"]) else 0.0


_NUMBER_RE = re.compile(r"[+-]?\d+(?:\.\d+)?")


def _field_value(value: object) -> str | None:
    """One spelling per value: case, inner whitespace, a bool's spelling and ``2.0`` never decide."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int | float):
        number = float(value)
        return str(int(number)) if number.is_integer() else str(number)
    if not isinstance(value, str):
        return None
    text = " ".join(value.split()).lower()
    return _field_value(float(text)) if _NUMBER_RE.fullmatch(text) else text


class _Decimal(float):
    """A JSON number beside its text as written: ``1.50`` is read ``1.50``."""

    def __init__(self, written: str) -> None:
        self.written = written


def _whole(written: str) -> int | _Decimal:
    """A JSON integer; past the digits a float spans, its text alone, which `int` or `float` would refuse."""
    return int(written) if len(written) <= sys.float_info.max_10_exp else _Decimal(written)


def _json(text: str) -> object:
    """The JSON value *text* spells; ``None`` where it spells none."""
    try:
        return json.loads(text, parse_float=_Decimal, parse_int=_whole)
    except json.JSONDecodeError:
        return None


def _as_text(value: object) -> str | None:
    """The text a matcher reads of *value*, a field's (`_field`) or a whole reply; ``None`` where it holds none."""
    if value is None or value is ABSENT:
        return None
    if isinstance(value, _Decimal):
        return value.written
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _reading_text(match: Callable[..., float]) -> Callable[..., float]:
    """THE read of a text matcher's two sides, its options handed on: a reply holding no answer is a miss, never a
    raise, and a gold holding none leaves the cell unscored."""

    def call(predicted: object, ground_truth: object, *options: object, **named: object) -> float:
        if isinstance(ground_truth, list | dict):
            raise TypeError("a text matcher grades one gold, not a list or an object of them: `same` reads those")
        if (gold := _as_text(ground_truth)) is None:
            raise BindingAbsentError("a matcher read a gold the row does not carry")
        return 0.0 if (said := _as_text(predicted)) is None else match(said, gold, *options, **named)

    return call


def _graded_fields(gold: object) -> dict[str, set[str]] | None:
    """Each graded field's accepted spellings, in the gold's order (``""`` is a value, "not stated";
    a ``null`` gold grades its field on no row); ``None`` where *gold* is no object holding one."""
    if not isinstance(gold, dict):
        return None
    accepted: dict[str, set[str]] = {}
    for name, values in gold.items():
        spelled = [_field_value(v) for v in (values if isinstance(values, list) else [values])]
        if values is not None and (not spelled or None in spelled):
            return None
        accepted |= {} if values is None else {name: {v for v in spelled if v is not None}}
    return accepted or None


def _field(value: object, name: str) -> object:
    """The named value of a JSON object's text or of a mapping a report bound; `ABSENT` where there is none."""
    try:
        held = _json(value) if isinstance(value, str) else value
    except RecursionError:  # A reply that looped on an opening bracket.
        return ABSENT
    return held[name] if isinstance(held, Mapping) and name in held else ABSENT


def spelled_fields(text: str, names: Sequence[str]) -> dict[str, str]:
    return {name: said for name in names if (said := _as_text(_field(text, name))) is not None}


def _rank_within(rank: int | None, k: int) -> float:
    """1.0 where the truth sits at *k* or better in its ranking; a rank outside it (``None``) is a miss."""
    return 1.0 if rank is not None and rank <= k else 0.0


def _in_ranking(rankings: Mapping[str, Sequence[object]], node: str, label: str) -> float:
    """1.0 where *node*'s ranking holds an item labelled *label*."""
    return 1.0 if any(extract_item_label(item) == label for item in rankings[node]) else 0.0


def _keys(text: str) -> list[str]:
    """The graded field names of an object gold, in its order (`_graded_fields`)."""
    if (accepted := _graded_fields(json.loads(text))) is None:
        raise ValueError(f"keys reads an object gold holding each graded field's value: {text!r}")
    return list(accepted)


def is_object_gold(text: str) -> bool:
    """Whether *text* holds each graded field's value, or a list of accepted ones, as `keys` and `field` read it."""
    return _graded_fields(_json(text)) is not None


# Each field of an object gold a JSON reply spells, and the share of them: what a draft grades such a bank by.
FIELD_VERDICTS = "(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))"
FIELD_SHARE = f"clamp(average{FIELD_VERDICTS})"


def _same(said: object, accepted: object) -> float:
    """1.0 where *said* spells *accepted*, or one of its list of spellings, as `_field_value` spells them; a gold the
    row does not hold leaves the cell unscored."""
    if _as_text(accepted) is None:
        raise BindingAbsentError("a matcher read a gold the row does not carry")
    if said is ABSENT or (spelled := _field_value(said)) is None:
        return 0.0
    return (
        1.0 if spelled in {_field_value(v) for v in (accepted if isinstance(accepted, list) else [accepted])} else 0.0
    )


def _number_answer(read: Callable[[str], AnswerSpan]) -> Callable[[str], AnswerSpan]:
    def answer(text: str) -> AnswerSpan:
        span = read(text)
        if (n := span_number(span)) is None:
            return span
        return span._replace(text=str(n) if n.is_integer() or "/" in span.text else str(float(n)))

    return answer


def _list_answer(text: str) -> AnswerSpan:
    items = text_list_items(text)
    return AnswerSpan(" | ".join(items), "in_form") if items else NO_SPAN


def _math_answer(text: str) -> AnswerSpan:
    """The last box; a reply that boxes nothing falls back to its last bold span, else last line, whose dash is a sign."""
    if (boxed := extract_last_boxed(text)) is not None:
        return AnswerSpan(boxed, "in_form")
    said = extract_last_bold(text)
    text = said.line if said.line.startswith("-") else said.text
    return said if said.form == "none" else AnswerSpan(text, "fell_back")


def _scalar(gold: str) -> bool:
    """One answer, never a JSON object or list: what a label, a span or an expression is."""
    return bool(gold.strip()) and not isinstance(_json(gold), dict | list)


def _object_of(*keys: str) -> Callable[[str], bool]:
    def grades(gold: str) -> bool:
        return isinstance(held := _json(gold), dict) and all(k in held for k in keys)

    return grades


# What `label_match` and a row reading a closed label set (`AnswerContract.equates`) ask of a reply; the latter's read.
_CLOSED_FORM = "Commit the final answer on its own last line wrapped in double asterisks."
_CLOSED_READS = (
    "Scoring reads the LAST bolded span, else the last line, and takes the one label it commits: the label alone, or "
    "standing first and closed by ')', '.' or ':' before other text. Case, spaces and punctuation inside it do not "
    "count unless they tell two labels apart; a span committing no label scores as a miss."
)
ENTRY_POINT_GROUP = "promptpotter.functions"
"""Published: renaming it un-registers every third-party function at once."""

# Declaration order is the draft's: the first member whose gold fits a bank is drafted (`fitting_texts`).
_BUILTIN: tuple[Function, ...] = (
    Function(
        name="label_match",
        revision=4,
        call=_span_match(_bbeh_equates),
        answers=two_valued,
        contract=AnswerContract(
            gold="one label or short answer its own last bold span reads back: one line, no closing full stop",
            grades=lambda gold: _scalar(gold) and _bbeh_equates(extract_last_bold(f"**{gold}**").text, gold),
            answer=extract_last_bold,
            reads="Scoring matches the LAST bolded span (the last **…** run) of the output, lowercased; an "
            "unbolded answer stays buried in the reasoning and scores as a miss.",
            form=_CLOSED_FORM,
            equates=_bbeh_equates,
            ports="google-deepmind/bbeh evaluate.py (preprocess_sample, fuzzy_match) on the last bold span; "
            "departs: an unbolded reply falls back to its last line, less the markup around it; over a bank's closed "
            "label set, the label the span commits, its case, spaces and punctuation aside",
        ),
    ),
    Function(
        name="em_match",
        revision=5,
        call=_span_match(_squad_equates),
        answers=two_valued,
        contract=AnswerContract(
            gold="one answer span holding a word or a number, never a bare article (a, an, the) or punctuation alone",
            grades=lambda gold: _scalar(gold) and bool(_squad_normalize(gold)),
            answer=extract_last_bold,
            reads="Scoring compares the LAST bolded span to the gold answer after SQuAD normalization "
            "(lowercased, punctuation and a/an/the removed, whitespace collapsed); a sentence around "
            "it, an extra word or a dropped one scores as a miss.",
            form="Commit the final answer on its own last line wrapped in double asterisks, as the exact "
            "span the source states — e.g. **Arthur's Magazine**.",
            # A closed gold set is the answers an exact match reads (trec's classes).
            equates=_squad_equates,
            ports="SQuAD normalize_answer exact match; departs: a number keeps its point and sign, read off "
            "the last bold span, else the last line less the markup around it; over a bank's closed label set, the "
            "label the span commits, its case, spaces and punctuation aside; a gold SQuAD normalization empties is not graded",
        ),
    ),
    Function(
        name="math_match",
        revision=2,
        call=_math_match,
        answers=two_valued,
        contract=AnswerContract(
            gold="one LaTeX answer",
            grades=_scalar,
            answer=_math_answer,
            reads="Scoring compares the LAST \\boxed{…} (else the last bolded span) to the gold answer after "
            "normalising LaTeX spacing, \\left/\\right, \\dfrac, \\text{}, degree and dollar signs.",
            form="Put the final answer alone in \\boxed{} on the last line, in the simplest exact form the "
            "problem asks for — no units, no words and no equals sign inside the box.",
            ports="hendrycks/math is_equiv's string rules; departs: no decimal-to-fraction rewrite, and an "
            "unboxed reply falls back to its last bold span, else its last line less the markup around it",
        ),
    ),
    Function(
        name="gsm8k_match",
        revision=3,
        call=_number_match(extract_gsm8k_number),
        answers=two_valued,
        contract=AnswerContract(
            gold="a solution ending '#### N', or the number N alone: an integer, a decimal or a fraction p/q",
            grades=lambda gold: gold_number(gold).form != "none",
            answer=_number_answer(extract_gsm8k_number),
            reads="Scoring reads the answer from the '#### N' field (else the last number in the text).",
            form="End with the final number alone on its own last line, after '#### '.",
            ports="openai/grade-school-math's '#### N' answer; departs: a reply without one falls back to its last "
            "number, and a fraction p/q is the rational it denotes on both sides",
        ),
    ),
    Function(
        name="aime_match",
        revision=2,
        call=_number_match(extract_boxed_number),
        answers=two_valued,
        contract=AnswerContract(
            gold="one integer",
            grades=lambda gold: gold.strip().removeprefix("-").isdigit(),
            answer=_number_answer(extract_boxed_number),
            reads="Scoring reads the final integer from the last \\boxed{N} (else the last number).",
            form="Put the answer in \\boxed{} on the last line — e.g. \\boxed{42}.",
            ports="the AIME integer read off the last box; departs: an unboxed reply falls back to its last number, "
            "and a boxed decimal or fraction is read whole, never truncated to an integer",
        ),
    ),
    Function(
        name="list_rr",
        revision=1,
        call=_list_rr,
        answers=unit_interval,
        contract=AnswerContract(
            gold="the one item an ordered list should hold: one line that opens on no bullet and closes on no full stop",
            grades=lambda gold: _scalar(gold) and _list_rr(gold, gold) == 1.0,
            answer=_list_answer,
            reads="Scoring looks for the held-out item in an ORDERED LIST, earlier scoring higher; bullets "
            "and '1.' are stripped, and prose around the list makes its own line an item.",
            form="Emit only the list: one item per line, nothing before or after it, no commentary on the same line.",
            ranking=_line_rank,
            ports="reciprocal rank (1/k) of the held-out item among the reply's lines",
        ),
    ),
    Function(
        name="meeting_plan_match",
        revision=1,
        call=_meeting_plan_match,
        answers=two_valued,
        contract=AnswerContract(
            gold="a NaturalPlan meeting instance (constraints, dist_matrix, golden_plan)",
            grades=_object_of("constraints", "dist_matrix", "golden_plan"),
            answer=extract_solution,
            reads="Scoring replays the itinerary after the LAST 'SOLUTION:' sentence by sentence with the "
            "official NaturalPlan checker (travel takes the matrix's minutes, a meeting counts only "
            "in the friend's window for their minimum, each friend once, stopping at the first broken "
            "rule); it scores when the friends validly met equal the gold plan's count.",
            form="End with 'SOLUTION:' and the itinerary alone, each sentence one of 'You start at X at "
            "9:00AM.', 'You travel to Y in N minutes and arrive at 9:20AM.', 'You wait until 10:30AM.' "
            "or 'You meet NAME for M minutes from 10:30AM to 12:30PM.'",
            ports="google-deepmind/natural-plan evaluate_meeting_planning.py::validator_from_text, as is",
        ),
    ),
    Function(
        name="blocksworld_plan_match",
        revision=1,
        call=_blocksworld_plan_match,
        answers=two_valued,
        contract=AnswerContract(
            gold="a Blocksworld instance (below, goal)",
            grades=_object_of("below", "goal"),
            answer=extract_plan_block,
            reads="Scoring simulates the plan from the initial conditions: a line in another form or an "
            "action whose preconditions fail is a miss, a hit only when every goal fact holds.",
            form="Finish with '[PLAN]', one action per line ('pick up the red block', 'unstack the red block "
            "from on top of the blue block', 'put down the red block', 'stack the red block on top of "
            "the blue block'), then '[PLAN END]', with nothing else between the markers.",
            ports="PlanBench task 1 as VAL grades it",
        ),
    ),
    Function(
        name="rr",
        revision=1,
        call=_rr,
        answers=unit_interval,
        contract=AnswerContract(
            gold="no gold text: the truth's rank among the backend's candidates",
            ranking=_ranking_rank,
            ports="reciprocal rank (1/k) of the truth in the backend's ranking",
        ),
    ),
)


class MatcherInfo(NamedTuple):
    text: str
    gold: str


def fitness_text(name: str, contract: AnswerContract) -> str:
    """The `fitness` text naming one row alone."""
    return f"clamp({name}({'ground_truth_rank' if contract.grades is None else 'predicted, ground_truth'}))"


# The shipped matchers as a pick list words them; a plugin's reads as its text.
MATCHER_INFO: Worded[str, MatcherInfo] = Worded(
    {f.name: MatcherInfo(fitness_text(f.name, f.contract), f.contract.gold) for f in _BUILTIN if f.contract}
)
# The cell-time rows over a JSON reply and gold: each reads a value off a record, and `keys` alone needs a gold's shape.
_FIELD_ROWS: tuple[Function, ...] = (
    Function(
        name="field",
        call=_field,  # type: ignore[arg-type]
        answers=lambda held, *_: held,
        many=True,
        revision=1,
        said="field(x, 'name'): that field of a JSON answer or truth",
    ),
    Function(
        name="keys",
        call=_keys,  # type: ignore[arg-type]
        many=True,
        revision=1,
        contract=AnswerContract(
            gold='an object of each graded field\'s value, or the list of accepted ones ({"field": "value"}; null grades none)',
            grades=is_object_gold,
            ports="no published grader: the graded field names of an object gold",
        ),
    ),
    Function(name="same", call=_same, answers=two_valued, revision=1, said="same(x, y): 1 where they agree, else 0"),
    Function(name="rank_within", call=_rank_within, answers=two_valued, revision=1),
    Function(name="in_ranking", call=_in_ranking, answers=two_valued, revision=1),
)


def _validate(f: object, origin: str) -> Function:
    if not isinstance(f, Function):
        raise TypeError(f"[{origin}] resolved to {type(f).__name__}, not a Function.")
    where = f"function {f.name!r} [{origin}]"
    if not f.name.isidentifier():
        raise ValueError(f"{where}: its name is no Python identifier, so no formula can call it.")
    grades_text = f.contract is not None and f.contract.grades is not None and not f.many
    return replace(f, call=_reading_text(f.call)) if grades_text else f


FUNCTIONS = Registry(
    ENTRY_POINT_GROUP,
    lambda: (
        *((Function.__module__, f) for f in (*ARITHMETIC, *SERIES_ROWS, *PAIR_ROWS, *TEXT_ROWS, *FIELD_SCOPE_ROWS)),
        *((__name__, f) for f in (*_BUILTIN, *_FIELD_ROWS)),
    ),
    _validate,
)


def fitting_texts(bank: Bank | None) -> list[str]:
    """The `fitness` texts *bank* may be scored by, in declaration order: each row whose gold its every truth is, or
    that reads no gold text (`AnswerContract.grades`), under the `FIELD_SHARE` where none grades object golds."""
    truths = [] if bank is None else [s.ground_truth or "" for s in bank.samples]
    stated = [(name, f.contract) for name, f in FUNCTIONS.table.items() if f.contract is not None and not f.many]
    fit = [(name, c) for name, c in stated if c.grades is None or all(map(c.grades, truths))]
    shared = all(c.grades is None for _, c in fit) and all(map(is_object_gold, truths))
    return [*([FIELD_SHARE] if shared else ()), *(fitness_text(name, c) for name, c in fit)]


def functions_said(bank: Bank | None) -> list[str]:
    """The table as an author of a formula over *bank* is told it: the arithmetic, then a line a function."""
    fit, rows = fitting_texts(bank), FUNCTIONS.table.values()
    graders = [(fitness_text(f.name, f.contract), f.contract.gold) for f in rows if f.contract]
    said = [f.said for f in rows if f.said] + [
        f"{text}: 0 to 1 against {gold}" for text, gold in graders if text in fit
    ]
    return [", ".join(f.name for f in ARITHMETIC if not f.said), *said]


def refuse_gold_outside_contract(rows: Sequence[str], bank: Bank | None) -> None:
    """RAISES where a row of *bank* holds a gold one of the contract *rows* does not grade (`AnswerContract.grades`),
    named by bank row: asked where a run is bound and where a dataset is listed, so no such gold is ever compared."""
    if bank is None:
        return
    for name in rows:
        contract = contracts((name,))[0]
        if contract.grades is None:
            continue
        outside = [s.id for s in bank.samples if s.ground_truth is not None and not contract.grades(s.ground_truth)]
        if outside:
            raise OperatorInputError(
                f"`{name}` grades {contract.gold}, and {len(outside)} of this bank's rows hold a gold it cannot "
                f"tell from another answer (row ids {outside[:5]}): score it by a function whose gold fits, or "
                "correct those rows.",
                code="gold_outside_contract",
                details={"matcher": name, "rows": outside[:5], "count": len(outside)},
            )


def contracts(rows: Sequence[str]) -> tuple[AnswerContract, ...]:
    """The contracts *rows* (`contract_rows`) state, in their order."""
    return tuple(c for name in rows if (c := FUNCTIONS.get(name).contract) is not None)


def one_reading[T](rows: Sequence[str], read: Callable[[AnswerContract], T | None], what: str) -> T | None:
    """The one *what* the contracts of *rows* state; ``None`` where none does. Two that differ are refused: a reply
    read two ways is graded by neither."""
    held = {v: v for c in contracts(rows) if (v := read(c)) is not None}
    if len(held) > 1:
        raise ScoringFormulaError(f"the rows {list(rows)} state {len(held)} different {what}s of one reply.")
    return next(iter(held.values()), None)


def reply_reader(rows: Sequence[str], labels: tuple[str, ...] | None) -> Callable[[str], AnswerSpan] | None:
    """THE read of a reply by the contracts of *rows*, over a bank holding the closed *labels* or an open one
    (``None``); ``None`` where none reads a span."""
    answer = one_reading(rows, lambda c: c.answer, "answer span")
    if answer is None or labels is None or (equates := one_reading(rows, lambda c: c.equates, "equality")) is None:
        return answer
    return lambda text: committed_label(answer(text), labels, equates)


def closed_calls(labels: tuple[str, ...] | None) -> dict[str, Callable[..., float]]:
    """Each row reading a closed label set, as a cell of a bank holding *labels* calls it: its own `call` on the label
    the reply commits (`reply_reader`), a miss where it commits none. A gold outside *labels* is read as on an open
    bank."""
    if labels is None:
        return {}

    def over(row: Function) -> Callable[..., float]:
        read = reply_reader((row.name,), labels)
        assert read is not None, "a row reading a closed label set reads a span"

        def committed(predicted: str, ground_truth: str, *options: object, **named: object) -> float:
            if ground_truth.strip() in labels:
                predicted = f"**{said.text}**" if (said := read(predicted)).form == "in_form" else ""
            return row.call(predicted, ground_truth, *options, **named)

        return _reading_text(committed)

    return {name: over(row) for name, row in FUNCTIONS.table.items() if row.contract and row.contract.equates}


def reads_said(rows: Sequence[str], form: ReplyForm | None) -> str:
    """What scoring reads of a reply asked *form*, to an optimizer: over a closed label set, the label it commits."""
    closed = form is not None and bool(form.one_of)
    return " ".join(said for c in contracts(rows) if (said := _CLOSED_READS if closed and c.equates else c.reads))


def reply_form(rows: Sequence[str], labels: tuple[str, ...] | None) -> ReplyForm | None:
    """THE form a reply takes for the contracts of *rows* (`contract_rows`) to read it of a bank holding the closed
    *labels* (`Bank.closed_labels`), or an open one (``None``); ``None`` where none states one, so
    the field stays authored."""
    if (form := one_reading(rows, lambda c: c.form or None, "form")) is None:
        return None
    spans = any(c.answer is not None for c in contracts(rows) if c.form == form)
    if not labels or not any(c.equates for c in contracts(rows)):
        return ReplyForm(text=form, spans=spans)
    one_of = f" It is exactly one of these labels, as spelled: {' | '.join(labels)}"
    return ReplyForm(text=_CLOSED_FORM, spans=spans, one_of=one_of)
