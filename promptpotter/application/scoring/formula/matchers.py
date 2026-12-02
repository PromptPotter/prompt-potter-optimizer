"""The LABEL arm only: the backend destructures ``answer_fields`` first, outside this repo."""

from __future__ import annotations

import ast
import json
import re
import string
from collections.abc import Callable
from typing import NamedTuple

from promptpotter.domain.paired_reading import MeasurandUnit
from promptpotter.domain.pipeline_schema import PipelineSchema, ReplyForm
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.scoring import MeasuredCell, find_rank
from promptpotter.shared.answer_text import (
    NO_SPAN,
    AnswerSpan,
    extract_boxed_number,
    extract_gsm8k_number,
    extract_last_bold,
    extract_last_boxed,
    extract_plan_block,
    extract_solution,
    span_number,
    text_list_items,
    text_list_rank,
)


def _gsm8k_match(predicted: str, ground_truth: str) -> float:
    gt = span_number(extract_gsm8k_number(ground_truth))
    pred = span_number(extract_gsm8k_number(predicted))
    if gt is None or pred is None:
        return 0.0
    return 1.0 if gt == pred else 0.0


def _rr(k: int | None) -> float:
    return 1.0 / k if k else 0.0


def _aime_match(predicted: str, ground_truth: str) -> float:
    try:
        gt = int(ground_truth.strip())
    except (ValueError, AttributeError):
        return 0.0

    pred_num = span_number(extract_boxed_number(predicted))
    if pred_num is None:
        return 0.0
    try:
        pred = int(pred_num)
    except (ValueError, OverflowError):
        return 0.0
    return 1.0 if pred == gt else 0.0


def _list_rr(predicted: str, ground_truth: str) -> float:
    rank = text_list_rank(predicted, ground_truth)
    return 1.0 / rank if rank else 0.0


def _ranking_rank(facts: MeasuredCell) -> tuple[int | None, int]:
    ranking = facts.pipeline.result_ranking or ()
    return find_rank(ranking, facts.ground_truth), len(ranking)


def backend_rank(facts: MeasuredCell) -> tuple[int | None, int] | None:
    """The truth's place among the backend's candidates; ``None`` where it ranked one or none."""
    ranking = facts.pipeline.result_ranking or ()
    return _ranking_rank(facts) if len(ranking) > 1 else None


def _line_rank(facts: MeasuredCell) -> tuple[int | None, int]:
    lines = text_list_items(facts.predicted)
    return text_list_rank(facts.predicted, facts.ground_truth), len(lines)


def _label_match(predicted: str, ground_truth: str) -> float:
    """The tolerances are google-deepmind/bbeh ``evaluate.py``'s (``preprocess_sample`` + ``fuzzy_match``)."""
    p = extract_last_bold(predicted).text.strip().strip("_").strip().lower()
    p = p.replace(", ", ",").replace("**", "").split("\n")[0].removesuffix(".")
    if p.startswith("$") and p.endswith("$"):
        p = p[1:-1]
    for wrapper in ("boxed{", "text{", "texttt{"):
        if wrapper in p and p.endswith("}"):
            p = p[:-1].split(wrapper)[1]
    g = extract_last_bold(ground_truth).text.strip().lower().replace(", ", ",")
    if p == g:
        return 1.0
    if len(p) == 3 and p[0] == "(" and p[-1] == ")":
        return 1.0 if p[1] == g else 0.0
    if len(g) == 3 and g[0] == "(" and g[-1] == ")":
        return 1.0 if g[1] == p else 0.0
    try:
        if float(p) == float(g):
            return 1.0
    except ValueError:
        pass
    return (
        1.0
        if p.replace("'", "") == g.replace("'", "")
        or f"[{g}]" == p
        or f"[{p}]" == g
        or (p.endswith("?") and p[:-1] == g)
        else 0.0
    )


_ARTICLES_RE = re.compile(r"\b(a|an|the)\b")
# Group 1 is a point or a dash between digits, or a sign or point opening a number: kept.
_PUNCTUATION_RE = re.compile(
    rf"((?<=\d)[.\-](?=\d)|(?<![\w.])[.\-](?=\.?\d))|[{re.escape(string.punctuation)}]"
)


def _squad_normalize(text: str) -> str:
    """SQuAD's ``normalize_answer``, but a number keeps its point and sign: stripped, 1.3 is 13."""
    kept = _PUNCTUATION_RE.sub(lambda m: m.group(1) or "", text.lower())
    return " ".join(_ARTICLES_RE.sub(" ", kept).split())


def _em_match(predicted: str, ground_truth: str) -> float:
    """SQuAD's ``normalize_answer`` on both sides, read off the span ``label_match`` reads; a reply with no span misses."""
    span = extract_last_bold(predicted).text
    if not span:
        return 0.0
    return 1.0 if _squad_normalize(span) == _squad_normalize(ground_truth) else 0.0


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
        except (KeyError, IndexError, ValueError):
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
            ok = (
                preposition is None and holding is None and below.get(top) == "table" and clear(top)
            )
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


def _accepted(name: str, expected: object) -> set[str]:
    """``""`` is a value, "not stated"."""
    spelled = [_field_value(v) for v in expected] if isinstance(expected, list) else [None]
    if not spelled or None in spelled:
        raise ValueError(
            f"the gold of field {name!r} is {expected!r}, not a list of accepted values"
        )
    return {value for value in spelled if value is not None}


def _field_hits(predicted: str, ground_truth: str) -> dict[str, bool]:
    """Keyed by the gold's GRADED fields, in its order: a ``null`` gold grades its field on no row."""
    gold = json.loads(ground_truth)
    accepted = (
        {name: _accepted(name, values) for name, values in gold.items() if values is not None}
        if isinstance(gold, dict)
        else {}
    )
    if not accepted:
        raise ValueError(f"fields_match grades an object gold naming a field: {ground_truth!r}")
    try:
        said = json.loads(predicted)
    except json.JSONDecodeError:
        said = {}
    if not isinstance(said, dict):
        said = {}
    return {
        name: name in said and _field_value(said[name]) in values
        for name, values in accepted.items()
    }


def _fields_match(predicted: str, ground_truth: str) -> float:
    hits = _field_hits(predicted, ground_truth)
    return sum(hits.values()) / len(hits)


def _number_answer(read: Callable[[str], AnswerSpan]) -> Callable[[str], AnswerSpan]:
    def answer(text: str) -> AnswerSpan:
        span = read(text)
        if (n := span_number(span)) is None:
            return span
        return span._replace(text=str(int(n)) if n.is_integer() else str(n))

    return answer


def _list_answer(text: str) -> AnswerSpan:
    items = text_list_items(text)
    return AnswerSpan(" | ".join(items), "in_form") if items else NO_SPAN


def _math_answer(text: str) -> AnswerSpan:
    """The last box; a reply that boxes nothing falls back to its last bold span, else last line."""
    if (boxed := extract_last_boxed(text)) is not None:
        return AnswerSpan(boxed, "in_form")
    bold = extract_last_bold(text)
    return bold if bold.form == "none" else bold._replace(form="fell_back")


class Matcher(NamedTuple):
    score: Callable[..., float]
    # The span `score` reads off a reply and how it found it (`AnswerSpan.form`); `None` where it
    # reads no answer text.
    answer: Callable[[str], AnswerSpan] | None
    # What scoring reads; `""` where it compares the raw text.
    reads: str
    # The sentence a text-mode target prompt carries so scoring reads its reply (`reply_form`);
    # `""` where scoring declares no form.
    form: str
    # What a prompt block may presume of a reply this matcher reads.
    admits: frozenset[Presumption]
    # Where the truth sits in a ranking `score` reads of its own, and its width; `None` where it
    # reads none, so its cells carry the backend's (`backend_rank`).
    ranking: Callable[[MeasuredCell], tuple[int | None, int]] | None
    # DECLARED: `score` answers 0 or 1, never between, so its mean is a share of hits.
    two_valued: bool
    # Each graded field's verdict, by name; `None` where `score` grades one answer.
    fields: Callable[[str, str], dict[str, bool]] | None = None

    @property
    def note(self) -> str:
        """What scoring reads and the form it asks, told to an optimizer."""
        return f"{self.reads} {self.form}".strip()


_LAST_LINE = frozenset({Presumption.LAST_LINE_ANSWER})

MATCHERS: dict[str, Matcher] = {
    "rr": Matcher(_rr, None, "", "", frozenset(), _ranking_rank, False),
    "gsm8k_match": Matcher(
        _gsm8k_match,
        _number_answer(extract_gsm8k_number),
        "Scoring reads the answer from the '#### N' field (else the last number in the text).",
        "End with the final number on its own line as '#### 42'.",
        _LAST_LINE,
        None,
        True,
    ),
    "aime_match": Matcher(
        _aime_match,
        _number_answer(extract_boxed_number),
        "Scoring reads the final integer from the last \\boxed{N} (else the last number).",
        "Put the answer in \\boxed{} on the last line — e.g. \\boxed{42}.",
        _LAST_LINE,
        None,
        True,
    ),
    "label_match": Matcher(
        _label_match,
        extract_last_bold,
        "Scoring matches the LAST bolded span (the last **…** run) of the output, lowercased; an "
        "unbolded answer stays buried in the reasoning and scores as a miss.",
        "Commit the final answer on its own last line wrapped in double asterisks — e.g. **TRUE**.",
        _LAST_LINE,
        None,
        True,
    ),
    "em_match": Matcher(
        _em_match,
        extract_last_bold,
        "Scoring compares the LAST bolded span to the gold answer after SQuAD normalization "
        "(lowercased, punctuation and a/an/the removed, whitespace collapsed); a sentence around "
        "it, an extra word or a dropped one scores as a miss.",
        "Commit the final answer on its own last line wrapped in double asterisks, as the exact "
        "span the source states — e.g. **Arthur's Magazine**.",
        _LAST_LINE,
        None,
        True,
    ),
    "math_match": Matcher(
        _math_match,
        _math_answer,
        "Scoring compares the LAST \\boxed{…} (else the last bolded span) to the gold answer after "
        "normalising LaTeX spacing, \\left/\\right, \\dfrac, \\text{}, degree and dollar signs.",
        "Put the final answer alone in \\boxed{} on the last line, in the simplest exact form the "
        "problem asks for — no units, no words and no equals sign inside the box.",
        _LAST_LINE,
        None,
        True,
    ),
    "fields_match": Matcher(
        _fields_match,
        None,
        "Scoring reads the reply as one JSON object and compares each graded field to its gold "
        "value, ignoring case, extra whitespace and how a true/false or a number is spelled; a "
        "field whose gold lists several values accepts any of them, and an empty string is a real "
        "answer meaning not stated. The score is the share of graded fields right.",
        "",
        frozenset(),
        None,
        False,
        _field_hits,
    ),
    "list_rr": Matcher(
        _list_rr,
        _list_answer,
        "Scoring looks for the held-out item in an ORDERED LIST, earlier scoring higher; bullets "
        "and '1.' are stripped, and prose around the list makes its own line an item.",
        "Emit only the list: one item per line, nothing before or after it, no commentary on the "
        "same line.",
        frozenset(),
        _line_rank,
        False,
    ),
    "meeting_plan_match": Matcher(
        _meeting_plan_match,
        extract_solution,
        "Scoring replays the itinerary after the LAST 'SOLUTION:' sentence by sentence with the "
        "official NaturalPlan checker (travel takes the matrix's minutes, a meeting counts only "
        "in the friend's window for their minimum, each friend once, stopping at the first broken "
        "rule); it scores when the friends validly met equal the gold plan's count.",
        "End with 'SOLUTION:' and the itinerary alone, each sentence one of 'You start at X at "
        "9:00AM.', 'You travel to Y in N minutes and arrive at 9:20AM.', 'You wait until 10:30AM.' "
        "or 'You meet NAME for M minutes from 10:30AM to 12:30PM.'",
        frozenset(),
        None,
        True,
    ),
    "blocksworld_plan_match": Matcher(
        _blocksworld_plan_match,
        extract_plan_block,
        "Scoring simulates the plan from the initial conditions: a line in another form or an "
        "action whose preconditions fail is a miss, a hit only when every goal fact holds.",
        "Finish with '[PLAN]', one action per line ('pick up the red block', 'unstack the red block "
        "from on top of the blue block', 'put down the red block', 'stack the red block on top of "
        "the blue block'), then '[PLAN END]', with nothing else between the markers.",
        frozenset(),
        None,
        True,
    ),
}


def _emits_two_valued(node: ast.expr, emitters: frozenset[str]) -> bool:
    """Over what EMITS: a declared emitter, the constants 0 and 1, and a clamp, product or
    conditional of those; anything else is graded."""
    if isinstance(node, ast.Constant):
        return node.value in (0, 1)
    if isinstance(node, ast.Name):
        return node.id in emitters
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        return _emits_two_valued(node.left, emitters) and _emits_two_valued(node.right, emitters)
    if isinstance(node, ast.IfExp):
        return _emits_two_valued(node.body, emitters) and _emits_two_valued(node.orelse, emitters)
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)):
        return False
    if (matcher := MATCHERS.get(node.func.id)) is not None:
        return matcher.two_valued
    clamp = node.func.id in ("min", "max") and not node.keywords
    return clamp and all(_emits_two_valued(arg, emitters) for arg in node.args)


def fitness_scale_of(per_sample: str, emitters: frozenset[str]) -> tuple[MeasurandUnit, bool]:
    """A rate where the formula IS one matcher's call, its mean that matcher's share, else a score;
    two-valued where its expression over what emits (the matchers, and ``emitters``: the terms a
    judge or connector declares 0/1) is."""
    body = ast.parse(per_sample, mode="eval").body
    called = body.func.id if isinstance(body, ast.Call) and isinstance(body.func, ast.Name) else ""
    return ("rate" if called in MATCHERS else "score"), _emits_two_valued(body, emitters)


def matcher_of(per_sample: str | None) -> str | None:
    """The one matcher a per-sample formula calls; ``None`` where it calls none, or several."""
    if not per_sample:
        return None
    called = {
        node.func.id
        for node in ast.walk(ast.parse(per_sample, mode="eval"))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in MATCHERS
    }
    return called.pop() if len(called) == 1 else None


def reply_form(matcher: str | None, labels: tuple[str, ...] | None) -> ReplyForm | None:
    """THE form a reply takes for *matcher* (`matcher_of`) to read it, its bank's closed *labels*
    (`tabular_ingest.py::closed_label_set`) enumerated under it; ``None`` where scoring declares
    none (no matcher, several, or one stating no form), so the field stays authored."""
    read = MATCHERS.get(matcher or "")
    if read is None or not read.form:
        return None
    return ReplyForm(text=read.form, spans=read.answer is not None, labels=labels or ())


def admits(schema: PipelineSchema, matcher: str | None) -> frozenset[Presumption]:
    """The one admission rule: what a run's chain and its cell's matcher (`matchers.py::matcher_of`) let a block presume."""
    ranking = {Presumption.RANKING} if schema.emits_ranking else set()
    return frozenset(ranking) | (frozenset() if matcher is None else MATCHERS[matcher].admits)
