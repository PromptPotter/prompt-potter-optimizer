"""What each answer-reading function says of a reply against its gold, as tables
(`application/scoring/formula/matchers.py::FUNCTIONS`): a grade read otherwise decides silently."""

import json

import pytest

from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.formula.matchers import FUNCTIONS, closed_calls
from promptpotter.domain.scoring import BindingAbsentError

# Golds a function has read as another answer: a choice letter, an article, bare punctuation, a fraction.
_HOSTILE = ("A", "the", "An", ".", "1/3", "-1/2", "1,000", "3")
_BLOCKS = '{"below":{"red":"blue","yellow":"orange","blue":"table","orange":"table"},"goal":[["orange","red"]]}'
_MEET = (
    '{"constraints":[["Marina District","9:00AM"],["Stephanie","Mission District","10:30AM to 1:30PM",120]],'
    '"dist_matrix":{"Marina District":{"Mission District":20},"Mission District":{"Marina District":19}},'
    '"golden_plan":["You start at Marina District at 9:00AM.","You travel to Mission District in 20 minutes and '
    'arrive at 9:20AM.","You wait until 10:30AM.","You meet Stephanie for 120 minutes from 10:30AM to 12:30PM."]}'
)
_LAID = "pick up the orange block\nstack the orange block on top of the red block\n[PLAN END]"
_GONE = "SOLUTION: You start at Marina District at 9:00AM. You travel to Mission District in 20 minutes and arrive at 9:20AM."


def test_a_matcher_tells_each_gold_it_grades_from_every_other_answer() -> None:
    for name, form, refused in (
        ("label_match", "so **{}**", ["."]),
        ("em_match", "so **{}**", ["A", "the", "An", "."]),
        ("math_match", "so \\boxed{{{}}}", []),
        ("gsm8k_match", "so\n#### {}", ["A", "the", "An", "."]),
        ("aime_match", "so \\boxed{{{}}}", ["A", "the", "An", ".", "1/3", "-1/2", "1,000"]),
        ("list_rr", "{}", [".", "-1/2"]),
    ):
        row = FUNCTIONS.get(name)
        assert row.contract is not None
        grades = row.contract.grades or bool
        assert [gold for gold in _HOSTILE if not grades(gold)] == refused, name
        for gold in (g for g in _HOSTILE if grades(g)):
            assert [s for s in _HOSTILE if row.call(form.format(s), gold)] == [gold], (name, gold)


def test_each_matcher_reads_its_known_answers() -> None:
    for name, reply, gold, verdict in (
        ("blocksworld_plan_match", f"[PLAN]\nunstack the yellow block from on top of the orange block\nput down the yellow block\n{_LAID}", _BLOCKS, 1),
        # The final layout reads right, but the hand still held yellow when orange was picked up.
        ("blocksworld_plan_match", f"[PLAN]\nunstack the yellow block from on top of the orange block\n{_LAID}", _BLOCKS, 0),
        ("meeting_plan_match", f"{_GONE} You wait until 10:30AM. You meet Stephanie for 120 minutes from 10:30AM to 12:30PM.", _MEET, 1),
        # No wait: the replay reaches Stephanie at 9:20AM, before her window opens.
        ("meeting_plan_match", f"{_GONE} You meet Stephanie for 120 minutes from 9:20AM to 11:20AM.", _MEET, 0),
        ("aime_match", r"First: \boxed{10}. Rechecking: \boxed{42}", "42", 1),
        ("aime_match", r"\boxed{undefined} The answer is 42", "42", 1),
        ("aime_match", "no numbers", "42", 0),
        # A boxed fraction or decimal is that number, never its last digits or its floor.
        ("aime_match", r"\boxed{1/3}", "3", 0),
        ("aime_match", r"\boxed{42.7}", "42", 0),
        ("aime_match", r"\boxed{42.0}", "42", 1),
        ("gsm8k_match", "#### 1,234", "#### 1234", 1),
        ("gsm8k_match", "I calculated 99 but #### 42", "#### 42", 1),
        ("gsm8k_match", "no numbers", "#### 42", 0),
        ("gsm8k_match", "42.0", "#### 42", 1),
        ("gsm8k_match", "#### 99", "#### 42", 0),
        # A fraction is the rational it denotes, on both sides: never its last number, never a rounding.
        ("gsm8k_match", "**3**", "1/3", 0),
        ("gsm8k_match", "**0.3333**", "1/3", 0),
        ("gsm8k_match", "#### 2/6", "1/3", 1),
        ("gsm8k_match", "#### 0.5", "-1/2", 0),
        ("gsm8k_match", "so 1/0", "0", 1),
        ("label_match", "plain text answer", "Plain Text Answer", 1),
        ("label_match", "foo", "bar", 0),
        ("label_match", "so the answer is **D**", "(D)", 1),
        ("label_match", "**(b)**", "B", 1),
        ("label_match", "**C**", "(D)", 0),
        # Bolds nothing: the last non-empty line answers, the reasoning above it does not.
        ("label_match", "The story is about a merger, a business matter.\n\nBusiness\n", "Business", 1),
        ("label_match", "The story is about a merger.\n\nBusiness\n\nWorld", "Business", 0),
        # Normalized as SQuAD does, but a number keeps its point and its sign.
        ("em_match", "**A Beatles.**", "the beatles", 1),
        ("em_match", "", "Beatles", 0),
        ("em_match", "**the**", "Beatles", 0),
        ("em_match", "**13**", "1.3", 0),
        ("em_match", "**.5**", "-.5", 0),
        ("em_match", "**-5 points.**", "-5 points", 1),
        # The last box, its Hendrycks spellings equated.
        ("math_match", r"\boxed{\dfrac{1}{2}} so \boxed{\left( 1, 2 \right)}", "(1,2)", 1),
        ("math_match", r"\boxed{\dfrac{3}{4}}", r"\frac34", 1),
        ("math_match", r"\boxed{10\text{ cm}}", "10", 1),
        ("math_match", "**x = 5**", "5", 1),
        ("math_match", r"\boxed{0.75}", r"\frac{3}{4}", 0),
        # A place counts a label its line quotes or emphasizes; two quoted on one line are neither.
        *(("list_rr", f"1. World\n2. {line}", "Sports", 0.5) for line in ('"Sports"', "'Sports'.", "**Sports**", "`Sports`")),
        ("list_rr", '"Sports" or "World"', "Sports", 0),
    ):  # fmt: skip
        assert FUNCTIONS.get(name).call(reply, gold) == verdict, (name, reply, gold)
    # Over a closed set, the one label the reply commits: never a search through prose, never a guess between two.
    for name, labels, reply, gold, verdict in (
        ("label_match", ("a", "d"), "d) Cedar", "d", 1),
        ("label_match", ("a", "d"), "**(d) Cedar**", "d", 1),
        ("label_match", ("a", "d"), "a patient walks in", "a", 0),
        ("label_match", ("1", "2"), "1. 2", "2", 0),
        ("label_match", ("1", "1.5"), "1.5) the oval", "1", 0),
        ("em_match", ("joins", "single join"), "single join: one key", "single join", 1),
        # An unbolded line is read less its markup, unless a label is spelled with it.
        *(("label_match", ("x", "y"), line, "x", 1) for line in ("*x*", "_x_", "`x`", '"x"', "- x", "# x", "- *x*")),
        ("label_match", ("x", "`x`"), "`x`", "`x`", 1),
        ("label_match", ("x", "y"), '"x" or "y"', "x", 0),
    ):
        assert closed_calls(labels)[name](reply, gold) == verdict, (name, labels, reply, gold)


def test_a_per_field_grade_is_the_share_of_the_fields_right() -> None:
    # Case, spacing, a bool's or a number's spelling never decide a field, a listed gold accepts any of its values,
    # '' is a value and a null gold grades nothing.
    golds = {"kind": ["invoice"], "act": [True], "depth": [2, 3], "who": [""], "issuer": None}
    spelled = "average(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))"
    graded = compile_expression(spelled, source="a table")
    for reply, right in (
        ('{"kind":" Invoice ","act":"TRUE","depth":3,"who":" "}', 4),
        ('{"kind":"invoice","act":"yes","depth":2.0,"who":""}', 3),
        ('{"kind":"invoice","act":true,"depth":1,"who":null}', 2),
        ('{"kind":"invoice","act":true,"depth":"2"}', 3),
        ("NO_RESULT", 0),
    ):
        assert graded.number({"predicted": reply, "ground_truth": json.dumps(golds)}, "a row") == right / 4, reply
    # A field no gold holds is no miss: 0 would read as a measured share.
    misspelled = compile_expression("same(predicted, field(ground_truth, 'knid'))", source="a table")
    with pytest.raises(BindingAbsentError):
        misspelled.number({"predicted": "invoice", "ground_truth": json.dumps(golds)}, "a row")
