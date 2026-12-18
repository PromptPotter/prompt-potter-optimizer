"""Each answer-reading function's verdicts on a hostile table, by the revision they were read at.

`build_specs.py` files the digests in `docs/specs/function-verdicts.generated.json` and refuses a function that
reads otherwise under the revision it declared, a gold it grades that it cannot tell from another answer, a verdict
of the known-answer table read otherwise, and a per-field grading spelled in `field`, `keys` and `same` that reads
otherwise than `fields_match`."""

import json
from typing import Any

from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.formula.matchers import FUNCTIONS
from promptpotter.shared.hashing import stable_hash

# Golds a function has read as another answer: a choice letter, an article, bare punctuation, a fraction.
HOSTILE_GOLDS = ("A", "the", "An", ".", "1/3", "-1/2", "1,000", "3")
# Each gold-reading function's reply form, stating one answer.
STATED = {
    "label_match": "so **{}**",
    "em_match": "so **{}**",
    "math_match": "so \\boxed{{{}}}",
    "gsm8k_match": "so\n#### {}",
    "aime_match": "so \\boxed{{{}}}",
    "list_rr": "{}",
}
# The hostile golds each function refuses to grade (`AnswerContract.grades`).
REFUSED = {
    "label_match": ["."],
    "em_match": ["A", "the", "An", "."],
    "math_match": [],
    "gsm8k_match": ["A", "the", "An", "."],
    "aime_match": ["A", "the", "An", ".", "1/3", "-1/2", "1,000"],
    "list_rr": [".", "-1/2"],
}

_BLOCKSWORLD_GOLD = (
    '{"below":{"red":"blue","yellow":"orange","blue":"table","orange":"table"},"goal":[["orange","red"]]}'
)
_MEETING_GOLD = (
    '{"constraints":[["Marina District","9:00AM"],'
    '["Stephanie","Mission District","10:30AM to 1:30PM",120]],'
    '"dist_matrix":{"Marina District":{"Mission District":20},'
    '"Mission District":{"Marina District":19}},'
    '"golden_plan":["You start at Marina District at 9:00AM.",'
    '"You travel to Mission District in 20 minutes and arrive at 9:20AM.",'
    '"You wait until 10:30AM.",'
    '"You meet Stephanie for 120 minutes from 10:30AM to 12:30PM."]}'
)
# Each function's verdict on one reply against its gold: (function, reply, gold, verdict).
GRADED = (
    (
        "blocksworld_plan_match",
        "Clear orange first.\n[PLAN]\nunstack the yellow block from on top of the orange block\nput down the "
        "yellow block\npick up the orange block\nstack the orange block on top of the red block\n[PLAN END]",
        _BLOCKSWORLD_GOLD,
        1.0,
    ),
    # The final layout reads right, but the hand still held yellow when orange was picked up.
    (
        "blocksworld_plan_match",
        "[PLAN]\nunstack the yellow block from on top of the orange block\npick up the orange block\nstack the "
        "orange block on top of the red block\n[PLAN END]",
        _BLOCKSWORLD_GOLD,
        0.0,
    ),
    (
        "meeting_plan_match",
        "Go early and wait. SOLUTION: You start at Marina District at 9:00AM. You travel to Mission District in 20 "
        "minutes and arrive at 9:20AM. You wait until 10:30AM. You meet Stephanie for 120 minutes from 10:30AM to "
        "12:30PM.",
        _MEETING_GOLD,
        1.0,
    ),
    # No wait: the replay reaches Stephanie at 9:20AM, before her window opens.
    (
        "meeting_plan_match",
        "SOLUTION: You start at Marina District at 9:00AM. You travel to Mission District in 20 minutes and arrive at "
        "9:20AM. You meet Stephanie for 120 minutes from 9:20AM to 11:20AM.",
        _MEETING_GOLD,
        0.0,
    ),
    ("aime_match", r"First: \boxed{10}. Rechecking: \boxed{42}", "42", 1.0),
    ("aime_match", r"\boxed{undefined} The answer is 42", "42", 1.0),
    ("aime_match", "no numbers", "42", 0.0),
    # A boxed fraction or decimal is that number, never its last digits or its floor.
    ("aime_match", r"\boxed{1/3}", "3", 0.0),
    ("aime_match", r"\boxed{42.7}", "42", 0.0),
    ("aime_match", r"\boxed{42.0}", "42", 1.0),
    ("gsm8k_match", "#### 1,234", "#### 1234", 1.0),
    ("gsm8k_match", "I calculated 99 but #### 42", "#### 42", 1.0),
    ("gsm8k_match", "no numbers", "#### 42", 0.0),
    ("gsm8k_match", "42.0", "#### 42", 1.0),
    ("gsm8k_match", "#### 99", "#### 42", 0.0),
    # A fraction is the rational it denotes, on both sides: never its last number, never a rounding.
    ("gsm8k_match", "**3**", "1/3", 0.0),
    ("gsm8k_match", "**0.3333**", "1/3", 0.0),
    ("gsm8k_match", "**1/3**", "1/3", 1.0),
    ("gsm8k_match", "#### 2/6", "1/3", 1.0),
    ("gsm8k_match", "#### 0.5", "-1/2", 0.0),
    ("gsm8k_match", "so 1/0", "0", 1.0),
    ("label_match", "plain text answer", "Plain Text Answer", 1.0),
    ("label_match", "foo", "bar", 0.0),
    ("label_match", "so the answer is **D**", "(D)", 1.0),
    ("label_match", "**(b)**", "B", 1.0),
    ("label_match", "**C**", "(D)", 0.0),
    # Bolds nothing: the last non-empty line answers, the reasoning above it does not.
    ("label_match", "The story is about a merger, a business matter.\n\nBusiness\n", "Business", 1.0),
    ("label_match", "The story is about a merger.\n\nBusiness\n\nWorld", "Business", 0.0),
    # Normalized as SQuAD does, but a number keeps its point and its sign.
    ("em_match", "so it is **the Beatles**", "Beatles", 1.0),
    ("em_match", "**A Beatles.**", "the beatles", 1.0),
    ("em_match", "", "Beatles", 0.0),
    ("em_match", "**the**", "Beatles", 0.0),
    ("em_match", "**13**", "1.3", 0.0),
    ("em_match", "**.5**", "-.5", 0.0),
    ("em_match", "**-5 points.**", "-5 points", 1.0),
    # The last box, its Hendrycks spellings equated.
    ("math_match", r"\boxed{\dfrac{1}{2}} so \boxed{\left( 1, 2 \right)}", "(1,2)", 1.0),
    ("math_match", r"\boxed{\dfrac{3}{4}}", r"\frac34", 1.0),
    ("math_match", r"\boxed{10\text{ cm}}", "10", 1.0),
    ("math_match", "**x = 5**", "5", 1.0),
    ("math_match", r"\boxed{0.75}", r"\frac{3}{4}", 0.0),
)

FIELDS_GOLD = json.dumps(
    {"type_of_document": ["invoice"], "requires_action": [True], "extract_depth": [2, 3], "who": [""], "issuer": None}
)
# Case, spacing, a bool's or a number's spelling never decide a field, a listed gold accepts any of its values,
# '' is a value and a null gold grades nothing: (reply, the fields it misses).
FIELD_ROWS: tuple[tuple[str, list[str]], ...] = (
    ('{"type_of_document":" Invoice ","requires_action":"TRUE","extract_depth":3,"who":" "}', []),
    ('{"type_of_document":"invoice","requires_action":"yes","extract_depth":2.0,"who":""}', ["requires_action"]),
    ('{"type_of_document":"invoice","requires_action":true,"extract_depth":1,"who":null}', ["extract_depth", "who"]),
    ('{"type_of_document":"invoice","requires_action":true,"extract_depth":"2"}', ["who"]),
    ("NO_RESULT", ["type_of_document", "requires_action", "extract_depth", "who"]),
)
# The per-field grading in the language's own rows, which must read as `fields_match` reads on every row.
SPELLED_FIELDS = "average(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))"


def _refusals() -> list[str]:
    """Every row of the tables above that reads otherwise now."""
    said: list[str] = []
    for name, form in STATED.items():
        row = FUNCTIONS.get(name)
        assert row.contract is not None
        grades = row.contract.grades or bool
        if (refused := [g for g in HOSTILE_GOLDS if not grades(g)]) != REFUSED[name]:
            said.append(f"{name} refuses the golds {refused}, not {REFUSED[name]}")
        for gold in (g for g in HOSTILE_GOLDS if grades(g)):
            said += [
                f"{name} grades the gold {gold!r} and read {s!r} as {v}"
                for s in HOSTILE_GOLDS
                if (v := row.call(form.format(s), gold)) != (s == gold)
            ]
    said += [
        f"{name} grades {reply!r} against {gold!r} {v}, not {expected}"
        for name, reply, gold, expected in GRADED
        if (v := FUNCTIONS.get(name).call(reply, gold)) != expected
    ]
    fields_match, spelled = FUNCTIONS.get("fields_match"), compile_expression(SPELLED_FIELDS, source="verdict corpus")
    assert fields_match.contract is not None and fields_match.contract.fields is not None
    for reply, missed in FIELD_ROWS:
        hits = fields_match.contract.fields(reply, FIELDS_GOLD)
        if [field for field, hit in hits.items() if not hit] != missed:
            said.append(f"fields_match misses {hits} on {reply!r}, not {missed}")
        whole = fields_match.call(reply, FIELDS_GOLD)
        if abs(whole - (1 - len(missed) / len(hits))) > 1e-12:
            said.append(f"fields_match reads {whole} on {reply!r}, not the share of its fields right")
        cell = {"predicted": reply, "ground_truth": FIELDS_GOLD}
        if (by_rows := spelled.evaluate(cell, "a corpus row")) != whole:
            said.append(f"{SPELLED_FIELDS} reads {by_rows} on {reply!r}, where fields_match reads {whole}")
    return said


def function_verdicts() -> dict[str, dict[str, Any]]:
    """Each answer-reading function's revision and the digest of its verdicts; RAISES where a table reads otherwise."""
    if refused := _refusals():
        raise SystemExit("the verdict corpus reads otherwise:\n  " + "\n  ".join(refused))
    read: dict[str, dict[str, Any]] = {}
    for name, form in STATED.items():
        row = FUNCTIONS.get(name)
        assert row.contract is not None and row.contract.answer is not None
        replies = [*(form.format(gold) for gold in HOSTILE_GOLDS), ""]
        scores = [[row.call(reply, gold) for reply in replies] for gold in HOSTILE_GOLDS]
        spans = [row.contract.answer(reply).text for reply in replies]
        read[name] = {"revision": row.revision, "digest": stable_hash([*scores, spans], length=8)}
    field, keys, same = (FUNCTIONS.get(name) for name in ("field", "keys", "same"))
    names = (*json.loads(FIELDS_GOLD), "absent")
    said = [[(field.call(reply, k), field.call(FIELDS_GOLD, k)) for k in names] for reply, _ in FIELD_ROWS]
    for row, outputs in (
        (field, [[repr(pair) for pair in reply] for reply in said]),
        (keys, [repr(keys.call(FIELDS_GOLD))]),
        (same, [[same.call(*pair) for pair in reply] for reply in said]),
    ):
        read[row.name] = {"revision": row.revision, "digest": stable_hash(outputs, length=8)}
    return read
