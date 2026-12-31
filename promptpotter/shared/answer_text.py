import re
from collections.abc import Callable, Sequence
from fractions import Fraction
from typing import Literal, NamedTuple

# Whole: every matcher's answer span is read here, and a span reaches the prompt.


def truncate(s: str, max_len: int, ellipsis: str = "…") -> str:
    if len(s) <= max_len:
        return s
    cut = s[: max_len - len(ellipsis)].rsplit(" ", 1)[0]
    return (cut if cut else s[: max_len - len(ellipsis)]) + ellipsis


def tail(text: str, cap: int) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= cap else "…" + flat[-cap:]


# One number: an integer, a decimal or a fraction ``p/q`` (a zero ``q`` is no number), commas grouping digits.
NUMBER_RE = re.compile(r"-?(?:\d[\d,]*\.?\d*|\.\d+)(?:/0*[1-9]\d*)?")
# Its sign, where one stands before the currency's, then its number.
GSM8K_ANSWER_RE = re.compile(rf"####\s*(?:(-\s*(?!.\s*-))?[$€£¥]\s*)?({NUMBER_RE.pattern})")
_NUMERAL_MAX = 400  # Past it a numeral denotes no number: `int` refuses to parse one.
BOXED_RE = re.compile(r"\\boxed\{([^{}]+)\}")
_BOLD_RE = re.compile(r"\*\*([^*]+?)\*\*")
_LINE_OPENING_RE = re.compile(r"^(?:[-*•]\s+)?(?:#+\s*)?(?=\S)")
_WRAPS = dict(zip("*_`\"'“", "*_`\"'”", strict=True))
_LIST_ITEM_RE = re.compile(r"^\s*(?:\d+\s*[.)]|[-*•])\s*")


def _unwrapped(said: str) -> str:
    """*said* less the emphasis or quotes around it."""
    around = 0
    while around < (len(said) - 1) // 2 and _WRAPS.get(said[around]) == said[-1 - around]:
        around += 1
    inner = said[around : len(said) - around]
    # A sign met again inside closed there: `"a" or "b"` is no quoted line.
    return said if set(said[:around]) & set(inner) else inner.strip()


def _listed(item: str) -> str:
    return _unwrapped(item.strip(" \t.").strip("*_").strip(" \t.")).lower().strip(".")


def text_list_items(text: str) -> list[str]:
    return [item for raw in text.splitlines() if (item := _listed(_LIST_ITEM_RE.sub("", raw.strip())))]


def text_list_rank(text: str, item: str) -> int | None:
    want = _listed(item)
    if not want:
        return None
    items = text_list_items(text)
    return items.index(want) + 1 if want in items else None


# How a reply was read: where its form names the answer, by a fallback, as a span committing none of a closed set's
# labels (`committed_label`), or no span at all.
AnswerForm = Literal["in_form", "fell_back", "no_label", "none"]


class AnswerSpan(NamedTuple):
    text: str
    form: AnswerForm
    line: str = ""  # As written, its markup on: a label may be spelled with such signs.


NO_SPAN = AnswerSpan("", "none")


def extract_last_bold(text: str) -> AnswerSpan:
    """The last bold span; a response that bolds nothing answers on its last non-empty line, less the bullet or ``#``
    opening it and the emphasis or quotes around it (a number opening it may be the answer)."""
    if matches := _BOLD_RE.findall(text):
        return AnswerSpan(bold := matches[-1].strip(), "in_form", bold)
    if not (lines := text.strip().splitlines()):
        return NO_SPAN
    line = lines[-1].strip()
    return AnswerSpan(_unwrapped(_LINE_OPENING_RE.sub("", line)), "fell_back", line)


# What closes a label standing first in a span, before a space or the span's end; and a list mark before one.
_LABEL_CLOSE_RE = re.compile(r"[)\].:]+(?=\s|$)")
_LIST_MARK_RE = re.compile(r"(?:\d+[.)]|[-*•])\s+")


def _label_heads(span: str) -> list[str]:
    """What *span* may open with as a label: its text before each close, the close itself kept (``Sports (US): …``) and
    a bracket opening it dropped (``(d) …``)."""
    heads = [span]
    for close in _LABEL_CLOSE_RE.finditer(span):
        before = span[: close.start()]
        heads += [before, span[: close.start() + 1]]
        if before[:1] in ("(", "["):
            heads.append(before[1:])
    return heads


# What stands between two digits, a number's sign or point, and any one space or punctuation mark: only the last is
# spelling (`<`, `>`, `=` and `+` are no punctuation).
_SPELLING_RE = re.compile(r"((?<=\d)[\W_]+(?=\d)|(?<![^\W_])[-.](?=\.?\d))|[^\w<>=+]|_")


def _unspelled(label: str) -> str:
    """*label* less what two spellings of it may differ in: case, spaces and punctuation."""
    return _SPELLING_RE.sub(lambda m: "".join(m[1].split()) or " " if m[1] else "", label.casefold())


def committed_label(span: AnswerSpan, labels: Sequence[str], equates: Callable[[str, str], bool]) -> AnswerSpan:
    """The one of a closed set's *labels* that *span* commits, in form bold or not: the label it equals whole
    (*equates*, else less its spelling where that is one label's alone), else the one standing first in it and closed
    by ``)``, ``.``, ``:`` or a bracket pair, past a list mark. A span opening on two labels, or on none, commits
    ``no_label``: prose is never searched."""
    if span.form == "none":
        return span

    def named(text: str) -> str | None:
        # Labels *equates* cannot tell apart are one: the longest is the one it finds every such gold in.
        if same := [label for label in labels if equates(text, label)]:
            return max(same, key=len)
        alike = [label for label in labels if _unspelled(label) == said] if (said := _unspelled(text)) else []
        return alike[0] if len(alike) == 1 else None

    if (whole := named(span.line) or named(span.text)) is not None:
        return AnswerSpan(whole, "in_form")
    marked = _LIST_MARK_RE.match(span.text)
    heads = [*_label_heads(span.text), *(_label_heads(span.text[marked.end() :]) if marked else ())]
    found = {label for head in heads if (label := named(head)) is not None}
    return AnswerSpan(found.pop(), "in_form") if len(found) == 1 else span._replace(form="no_label")


def extract_plan_block(text: str) -> AnswerSpan:
    _head, marker, tail = text.rpartition("[PLAN]")
    return AnswerSpan(tail.split("[PLAN END]", 1)[0].strip(), "in_form") if marker else NO_SPAN


def extract_solution(text: str) -> AnswerSpan:
    _head, marker, tail = text.rpartition("SOLUTION:")
    return AnswerSpan(tail.strip(), "in_form") if marker else NO_SPAN


def _numeral(text: str, form: AnswerForm) -> AnswerSpan:
    return AnswerSpan(text.replace(",", ""), form) if len(text) <= _NUMERAL_MAX else NO_SPAN


def _last_number(text: str) -> AnswerSpan:
    matches = NUMBER_RE.findall(text)
    return _numeral(matches[-1], "fell_back") if matches else NO_SPAN


def extract_gsm8k_number(text: str) -> AnswerSpan:
    """A REPLY's '#### N' field, else its last number; its text is one number unless ``none``."""
    m = GSM8K_ANSWER_RE.search(text)
    return _numeral(("-" if m.group(1) else "") + m.group(2), "in_form") if m else _last_number(text)


def extract_boxed_number(text: str) -> AnswerSpan:
    """A REPLY's last box where it holds one number, else its last number; one number unless ``none``."""
    if (boxed := BOXED_RE.findall(text)) and NUMBER_RE.fullmatch(number := boxed[-1].strip()):
        return _numeral(number, "in_form")
    return _last_number(text)


def gold_number(text: str) -> AnswerSpan:
    """A GOLD's number: the '#### N' field ending it, or the text where it is one number whole; never a last number."""
    field = GSM8K_ANSWER_RE.search(text)
    whole = (("-" if field.group(1) else "") + text[field.start(2) :] if field else text).strip()
    return _numeral(whole, "in_form") if NUMBER_RE.fullmatch(whole) else NO_SPAN


def span_number(span: AnswerSpan) -> Fraction | None:
    """The rational a number span denotes: ``0.3333`` is not ``1/3``."""
    if span.form == "none":
        return None
    numerator, _, denominator = span.text.partition("/")
    return Fraction(numerator) / int(denominator or 1)


def extract_last_boxed(text: str) -> str | None:
    # The LAST opener decides: a truncated final box is a miss, never an earlier box's answer.
    start = text.rfind("\\boxed{")
    if start < 0:
        return None
    depth = 0
    for i in range(start + len("\\boxed"), len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + len("\\boxed{") : i]
    return None
