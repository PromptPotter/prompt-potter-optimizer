from __future__ import annotations

import re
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


GSM8K_ANSWER_RE = re.compile(r"####\s*(-?[\d,]+\.?\d*)")
NUMBER_RE = re.compile(r"-?\d[\d,]*\.?\d*")
BOXED_RE = re.compile(r"\\boxed\{([^{}]+)\}")
_BOLD_RE = re.compile(r"\*\*([^*]+?)\*\*")
_LIST_ITEM_RE = re.compile(r"^\s*(?:\d+\s*[.)]|[-*•])\s*")


def text_list_items(text: str) -> list[str]:
    out: list[str] = []
    for raw in text.splitlines():
        line = _LIST_ITEM_RE.sub("", raw.strip()).strip().strip("*_").strip().lower().strip(".")
        if line:
            out.append(line)
    return out


def text_list_rank(text: str, item: str) -> int | None:
    want = item.strip().lower().strip(".")
    if not want:
        return None
    items = text_list_items(text)
    return items.index(want) + 1 if want in items else None


# How an extractor found its span: where the reply form names it, by a fallback, or not at all.
AnswerForm = Literal["in_form", "fell_back", "none"]


class AnswerSpan(NamedTuple):
    text: str
    form: AnswerForm


NO_SPAN = AnswerSpan("", "none")


def extract_last_bold(text: str) -> AnswerSpan:
    """The last bold span; a response that bolds nothing answers on its last non-empty line."""
    matches = _BOLD_RE.findall(text)
    if matches:
        last: str = matches[-1]
        return AnswerSpan(last.strip(), "in_form")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return AnswerSpan(lines[-1], "fell_back") if lines else NO_SPAN


def extract_plan_block(text: str) -> AnswerSpan:
    _head, marker, tail = text.rpartition("[PLAN]")
    return AnswerSpan(tail.split("[PLAN END]", 1)[0].strip(), "in_form") if marker else NO_SPAN


def extract_solution(text: str) -> AnswerSpan:
    _head, marker, tail = text.rpartition("SOLUTION:")
    return AnswerSpan(tail.strip(), "in_form") if marker else NO_SPAN


def _last_number(text: str) -> AnswerSpan:
    matches = NUMBER_RE.findall(text)
    return AnswerSpan(matches[-1].replace(",", ""), "fell_back") if matches else NO_SPAN


def extract_gsm8k_number(text: str) -> AnswerSpan:
    """The '#### N' field, else the last number; its text parses as a float unless ``none``."""
    m = GSM8K_ANSWER_RE.search(text)
    return AnswerSpan(m.group(1).replace(",", ""), "in_form") if m else _last_number(text)


def extract_boxed_number(text: str) -> AnswerSpan:
    """The last boxed number, else the last number; its text parses as a float unless ``none``."""
    if boxed := BOXED_RE.findall(text):
        number = boxed[-1].strip().replace(",", "")
        try:
            float(number)
        except ValueError:
            pass
        else:
            return AnswerSpan(number, "in_form")
    return _last_number(text)


def span_number(span: AnswerSpan) -> float | None:
    return None if span.form == "none" else float(span.text)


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
