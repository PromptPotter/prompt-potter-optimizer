"""The LABEL arm only: the backend destructures ``answer_fields`` first, outside this repo."""

import ast
import json
import re
import string
from collections.abc import Callable, Mapping, Sequence

from promptpotter.application.scoring.formula.functions import ABSENT, ARITHMETIC, AnswerContract, Function
from promptpotter.domain.bank import Bank
from promptpotter.domain.paired_reading import MeasurandUnit
from promptpotter.domain.pipeline_schema import PipelineSchema, ReplyForm
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.scoring import MeasuredCell, ScoringFormulaError, find_rank
from promptpotter.shared.answer_text import (
    NO_SPAN,
    AnswerSpan,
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
_PUNCTUATION_RE = re.compile(rf"((?<=\d)[.\-](?=\d)|(?<![\w.])[.\-](?=\.?\d))|[{re.escape(string.punctuation)}]")


def _squad_normalize(text: str) -> str:
    """SQuAD's ``normalize_answer``, but a number keeps its point and sign: stripped, 1.3 is 13."""
    kept = _PUNCTUATION_RE.sub(lambda m: m.group(1) or "", text.lower())
    return " ".join(_ARTICLES_RE.sub(" ", kept).split())


def _em_match(predicted: str, ground_truth: str) -> float:
    """SQuAD's ``normalize_answer`` on both sides, off the span ``label_match`` reads; no span misses a graded gold."""
    return 1.0 if _squad_normalize(extract_last_bold(predicted).text) == _squad_normalize(ground_truth) else 0.0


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


def _json(text: str) -> object:
    """The JSON value *text* spells; ``None`` where it spells none."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def _graded_fields(gold: object) -> dict[str, set[str]] | None:
    """Each graded field's accepted spellings, in the gold's order (``""`` is a value, "not stated";
    a ``null`` gold grades its field on no row); ``None`` where *gold* is no object listing one."""
    if not isinstance(gold, dict):
        return None
    accepted: dict[str, set[str]] = {}
    for name, values in gold.items():
        spelled = [_field_value(v) for v in values] if isinstance(values, list) else [None]
        if values is not None and (not spelled or None in spelled):
            return None
        accepted |= {} if values is None else {name: {v for v in spelled if v is not None}}
    return accepted or None


def _field_hits(predicted: str, ground_truth: str) -> dict[str, bool]:
    if (accepted := _graded_fields(json.loads(ground_truth))) is None:
        raise ValueError(f"fields_match grades an object gold listing each graded field's values: {ground_truth!r}")
    said = _json(predicted)
    said = said if isinstance(said, dict) else {}
    return {name: name in said and _field_value(said[name]) in values for name, values in accepted.items()}


def _fields_match(predicted: str, ground_truth: str) -> float:
    hits = _field_hits(predicted, ground_truth)
    return sum(hits.values()) / len(hits)


def _field(value: object, name: str) -> object:
    """The named value of a JSON object's text or of a mapping a report bound; `ABSENT` where there is none."""
    held = _json(value) if isinstance(value, str) else value
    return held[name] if isinstance(held, Mapping) and name in held else ABSENT


def _keys(text: str) -> list[str]:
    """The graded field names of an object gold, as `fields_match` grades them."""
    if (accepted := _graded_fields(json.loads(text))) is None:
        raise ValueError(f"keys reads an object gold listing each graded field's values: {text!r}")
    return list(accepted)


def _same(said: object, accepted: object) -> float:
    """1.0 where *said* spells *accepted*, or one of its list of spellings, as `_field_value` spells them."""
    if said is ABSENT or accepted is ABSENT or (spelled := _field_value(said)) is None:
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
    """The last box; a reply that boxes nothing falls back to its last bold span, else last line."""
    if (boxed := extract_last_boxed(text)) is not None:
        return AnswerSpan(boxed, "in_form")
    bold = extract_last_bold(text)
    return bold if bold.form == "none" else bold._replace(form="fell_back")


def _scalar(gold: str) -> bool:
    """One answer, never a JSON object or list: what a label, a span or an expression is."""
    return bool(gold.strip()) and not isinstance(_json(gold), dict | list)


def _object_of(*keys: str) -> Callable[[str], bool]:
    def grades(gold: str) -> bool:
        return isinstance(held := _json(gold), dict) and all(k in held for k in keys)

    return grades


_LAST_LINE = frozenset({Presumption.LAST_LINE_ANSWER})
ENTRY_POINT_GROUP = "promptpotter.functions"
"""Published: renaming it un-registers every third-party function at once."""

# Declaration order is the draft's: the first member whose gold fits a bank is drafted (`drafted_matcher`).
_BUILTIN: tuple[Function, ...] = (
    Function(
        name="label_match",
        revision=1,
        call=_label_match,
        two_valued=True,
        contract=AnswerContract(
            gold="one label or short answer its own last bold span reads back: one line, no closing full stop",
            grades=lambda gold: _scalar(gold) and _label_match(f"**{gold}**", gold) == 1.0,
            answer=extract_last_bold,
            reads="Scoring matches the LAST bolded span (the last **…** run) of the output, lowercased; an "
            "unbolded answer stays buried in the reasoning and scores as a miss.",
            form="Commit the final answer on its own last line wrapped in double asterisks — e.g. **TRUE**.",
            labels=True,
            admits=_LAST_LINE,
            ports="google-deepmind/bbeh evaluate.py (preprocess_sample, fuzzy_match) on the last bold span; "
            "departs: an unbolded reply falls back to its last line",
        ),
    ),
    Function(
        name="fields_match",
        revision=1,
        call=_fields_match,
        two_valued=False,
        contract=AnswerContract(
            gold="a JSON object listing each graded field's accepted values",
            grades=lambda gold: _graded_fields(_json(gold)) is not None,
            reads="Scoring reads the reply as one JSON object and compares each graded field to its gold "
            "value, ignoring case, extra whitespace and how a true/false or a number is spelled; a "
            "field whose gold lists several values accepts any of them, and an empty string is a real "
            "answer meaning not stated. The score is the share of graded fields right.",
            fields=_field_hits,
            ports="none: PromptPotter's own share of graded fields right",
        ),
    ),
    Function(
        name="em_match",
        revision=2,
        call=_em_match,
        two_valued=True,
        contract=AnswerContract(
            gold="one answer span holding a word or a number, never a bare article (a, an, the) or punctuation alone",
            grades=lambda gold: _scalar(gold) and bool(_squad_normalize(gold)),
            answer=extract_last_bold,
            reads="Scoring compares the LAST bolded span to the gold answer after SQuAD normalization "
            "(lowercased, punctuation and a/an/the removed, whitespace collapsed); a sentence around "
            "it, an extra word or a dropped one scores as a miss.",
            form="Commit the final answer on its own last line wrapped in double asterisks, as the exact "
            "span the source states — e.g. **Arthur's Magazine**.",
            # A closed gold set is the answers an exact match reads (the L4 seats' labels on justlogic).
            labels=True,
            admits=_LAST_LINE,
            ports="SQuAD normalize_answer exact match; departs: a number keeps its point and sign, read off "
            "the last bold span, else the last line; a gold SQuAD normalization empties is not graded",
        ),
    ),
    Function(
        name="math_match",
        revision=1,
        call=_math_match,
        two_valued=True,
        contract=AnswerContract(
            gold="one LaTeX answer",
            grades=_scalar,
            answer=_math_answer,
            reads="Scoring compares the LAST \\boxed{…} (else the last bolded span) to the gold answer after "
            "normalising LaTeX spacing, \\left/\\right, \\dfrac, \\text{}, degree and dollar signs.",
            form="Put the final answer alone in \\boxed{} on the last line, in the simplest exact form the "
            "problem asks for — no units, no words and no equals sign inside the box.",
            admits=_LAST_LINE,
            ports="hendrycks/math is_equiv's string rules; departs: no decimal-to-fraction rewrite, and an "
            "unboxed reply falls back to its last bold span, else its last line",
        ),
    ),
    Function(
        name="gsm8k_match",
        revision=2,
        call=_number_match(extract_gsm8k_number),
        two_valued=True,
        contract=AnswerContract(
            gold="a solution ending '#### N', or the number N alone: an integer, a decimal or a fraction p/q",
            grades=lambda gold: gold_number(gold).form != "none",
            answer=_number_answer(extract_gsm8k_number),
            reads="Scoring reads the answer from the '#### N' field (else the last number in the text).",
            form="End with the final number on its own line as '#### 42'.",
            admits=_LAST_LINE,
            ports="openai/grade-school-math's '#### N' answer; departs: a reply without one falls back to its last "
            "number, and a fraction p/q is the rational it denotes on both sides",
        ),
    ),
    Function(
        name="aime_match",
        revision=2,
        call=_number_match(extract_boxed_number),
        two_valued=True,
        contract=AnswerContract(
            gold="one integer",
            grades=lambda gold: gold.strip().removeprefix("-").isdigit(),
            answer=_number_answer(extract_boxed_number),
            reads="Scoring reads the final integer from the last \\boxed{N} (else the last number).",
            form="Put the answer in \\boxed{} on the last line — e.g. \\boxed{42}.",
            admits=_LAST_LINE,
            ports="the AIME integer read off the last box; departs: an unboxed reply falls back to its last number, "
            "and a boxed decimal or fraction is read whole, never truncated to an integer",
        ),
    ),
    Function(
        name="list_rr",
        revision=1,
        call=_list_rr,
        two_valued=False,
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
        two_valued=True,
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
        two_valued=True,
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
        two_valued=False,
        contract=AnswerContract(
            gold="no gold text: the truth's rank among the backend's candidates",
            ranking=_ranking_rank,
            ports="reciprocal rank (1/k) of the truth in the backend's ranking",
        ),
    ),
)
# The cell-time rows over a JSON reply and gold: they read a value off a record, so none states a contract.
_FIELD_ROWS: tuple[Function, ...] = (
    Function(name="field", call=_field, two_valued=False, revision=1),  # type: ignore[arg-type]
    Function(name="keys", call=_keys, two_valued=False, revision=1),  # type: ignore[arg-type]
    Function(name="same", call=_same, two_valued=True, revision=1),
)


def _validate(f: object, origin: str) -> Function:
    if not isinstance(f, Function):
        raise TypeError(f"[{origin}] resolved to {type(f).__name__}, not a Function.")
    where = f"function {f.name!r} [{origin}]"
    if not f.name.isidentifier():
        raise ValueError(f"{where}: its name is no Python identifier, so no formula can call it.")
    if f.contract is not None and f.contract.fields is not None and f.two_valued:
        raise ValueError(f"{where}: grades fields, so its score is a share, never two-valued.")
    return f


FUNCTIONS = Registry(
    ENTRY_POINT_GROUP,
    lambda: (*((Function.__module__, f) for f in ARITHMETIC), *((__name__, f) for f in (*_BUILTIN, *_FIELD_ROWS))),
    _validate,
)


def fitting_rows(truths: Sequence[str]) -> list[str]:
    """The rows stating a contract a bank of *truths* may be scored by, in declaration order: each whose gold every
    truth is, and each reading no gold text (`AnswerContract.grades`)."""
    stated = ((name, f.contract) for name, f in FUNCTIONS.table.items() if f.contract is not None)
    return [name for name, c in stated if c.grades is None or all(c.grades(truth) for truth in truths)]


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


def drafted_matcher(running: str, truths: Sequence[str]) -> str:
    """What a bank of *truths* drafts over the *running* row: itself where its gold fits every row
    or no row's does, else the first row whose gold does."""
    if running in (fit := fitting_rows(truths)):
        return running
    return next((name for name in fit if contracts((name,))[0].grades is not None), running)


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
    if (row := FUNCTIONS.table.get(node.func.id)) is not None and row.two_valued:
        return True
    clamp = node.func.id in ("min", "max") and not node.keywords
    return clamp and all(_emits_two_valued(arg, emitters) for arg in node.args)


def fitness_scale_of(per_sample: str, emitters: frozenset[str]) -> tuple[MeasurandUnit, bool]:
    """A rate where the formula IS one matcher's call, its mean that matcher's share, else a score; two-valued where its
    expression over what emits (the matchers, and ``emitters``: the terms a judge or connector declares 0/1) is."""
    body = parsed_formula(per_sample).body
    called = body.func.id if isinstance(body, ast.Call) and isinstance(body.func, ast.Name) else ""
    return ("rate" if called in contract_rows(per_sample) else "score"), _emits_two_valued(body, emitters)


def contract_rows(formula: str | None) -> tuple[str, ...]:
    """The rows stating a contract *formula* calls, sorted: each one's contract shapes what a reply must be."""
    called = (
        node.func.id
        for node in (ast.walk(parsed_formula(formula)) if formula else ())
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    )
    return tuple(sorted({name for name in called if (row := FUNCTIONS.table.get(name)) and row.contract}))


def contracts(rows: Sequence[str]) -> tuple[AnswerContract, ...]:
    """The contracts *rows* (`contract_rows`) state, in their order."""
    return tuple(c for name in rows if (c := FUNCTIONS.get(name).contract) is not None)


def contract_revisions(formula: str | None) -> dict[str, int]:
    """Each contract row *formula* calls whose revision is past its first, by name: what a grader's id and an
    L4 cell's key say beside the formula's text. A first revision is no entry, the id's one canonical form."""
    return {name: held for name in contract_rows(formula) if (held := FUNCTIONS.get(name).revision) > 1}


def parsed_formula(formula: str) -> ast.Expression:
    """A formula that does not parse is refused typed, naming it, so a landing step names the file it read."""
    try:
        return ast.parse(formula, mode="eval")
    except SyntaxError as exc:
        raise ScoringFormulaError(f"the scoring formula {formula!r} does not parse: {exc.msg}") from exc


def one_reading[T](rows: Sequence[str], read: Callable[[AnswerContract], T | None], what: str) -> T | None:
    """The one *what* the contracts of *rows* state; ``None`` where none does. Two that differ are refused: a reply
    read two ways is graded by neither."""
    held = {v: v for c in contracts(rows) if (v := read(c)) is not None}
    if len(held) > 1:
        raise ScoringFormulaError(f"the rows {list(rows)} state {len(held)} different {what}s of one reply.")
    return next(iter(held.values()), None)


def reply_form(rows: Sequence[str], labels: tuple[str, ...] | None) -> ReplyForm | None:
    """THE form a reply takes for the contracts of *rows* (`contract_rows`) to read it, its bank's closed *labels*
    (`tabular_ingest.py::closed_label_set`) enumerated under it; ``None`` where none states one, so the field stays
    authored."""
    if (form := one_reading(rows, lambda c: c.form or None, "form")) is None:
        return None
    spans = any(c.answer is not None for c in contracts(rows) if c.form == form)
    return ReplyForm(text=form, spans=spans, labels=labels or ())


def admits(schema: PipelineSchema, rows: Sequence[str]) -> frozenset[Presumption]:
    """The one admission rule: what a run's chain and the contracts its cells' formula calls (`contract_rows`) let a
    block presume."""
    ranking = {Presumption.RANKING} if schema.emits_ranking else set()
    return frozenset(ranking).union(*(c.admits for c in contracts(rows)))
