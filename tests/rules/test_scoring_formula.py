"""What a scorer formula grades: its matchers, its compiled expression and its dials, as tables
(`application/scoring/formula/matchers.py::matcher_of`, `application/scoring/formula/compiler.py::parse_dials`)."""

import json
from collections.abc import Callable
from typing import Any

import pytest
from factories import measurement, scorer_of, sheet

from promptpotter import connectors
from promptpotter.application.intelligence.rasch import responses_of
from promptpotter.application.pipeline_resolve import graded_scorer
from promptpotter.application.scoring.formula import compiler
from promptpotter.application.scoring.formula.compiler import origin_anchors, parse_dials, realize_dials
from promptpotter.application.scoring.formula.matchers import (
    MATCHERS,
    contract_revisions,
    drafted_matcher,
    fitting_matchers,
    matcher_of,
)
from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING
from promptpotter.application.scoring.judges.registry import two_valued_terms
from promptpotter.domain.archive_row import Grading
from promptpotter.domain.cell_terms import CELL_TERMS
from promptpotter.domain.fitness_fold import cell_channels_of, compute_composite_fitness
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import ANSWER_AS_TEXT, SCHEMA_TOGGLE_PARAM, NodeOutputSchema, reply_slot
from promptpotter.domain.scoring import NO_RESULT, GradedCell, MeasuredCell, ScoringFormulaError, turn_scalars
from promptpotter.domain.scoring_spec import anchored_criterion_dials
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.hashing import stable_hash
from rules.scoring_values import _LLM_ONLY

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


_SCORE = {name: m.score for name, m in MATCHERS.table.items()}


# Golds a matcher has read as another answer: a choice letter, an article, bare punctuation, a fraction.
_HOSTILE_GOLDS = ("A", "the", "An", ".", "1/3", "-1/2", "1,000", "3")
# Each gold-reading matcher's reply form, stating one answer.
_STATED = {
    "label_match": "so **{}**",
    "em_match": "so **{}**",
    "math_match": "so \\boxed{{{}}}",
    "gsm8k_match": "so\n#### {}",
    "aime_match": "so \\boxed{{{}}}",
    "list_rr": "{}",
}


def test_every_gold_a_matcher_grades_is_one_it_can_tell_apart() -> None:
    graded = 0
    for name, matcher in MATCHERS.table.items():
        for gold in _HOSTILE_GOLDS:
            if matcher.grades is None or not matcher.grades(gold):
                continue
            graded += 1
            for said in _HOSTILE_GOLDS:
                verdict = matcher.score(_STATED[name].format(said), gold)
                assert verdict == (said == gold), f"{name} grades the gold {gold!r}, and read {said!r} as {verdict}"
    assert graded > len(_HOSTILE_GOLDS), "the table graded next to nothing, so the rule proved nothing"
    refused = {name: [g for g in _HOSTILE_GOLDS if not (MATCHERS.get(name).grades or bool)(g)] for name in _STATED}
    assert refused == {
        "label_match": ["."],
        "em_match": ["A", "the", "An", "."],
        "math_match": [],
        "gsm8k_match": ["A", "the", "An", "."],
        "aime_match": ["A", "the", "An", ".", "1/3", "-1/2", "1,000"],
        "list_rr": [".", "-1/2"],
    }, "a contract moved: a gold a matcher can tell apart is refused, or one it cannot is graded"


# Each gold-reading matcher's verdicts on the hostile table, by the contract revision they were read at.
_VERDICTS = {
    ("label_match", 1): "d0894d33",
    ("em_match", 2): "e1fc8e32",
    ("math_match", 1): "15eb9b46",
    ("gsm8k_match", 2): "8926575d",
    ("aime_match", 2): "8926575d",
    ("list_rr", 1): "ffd1b78c",
}


def test_a_matchers_verdicts_move_only_with_its_revision() -> None:
    read: dict[tuple[str, int], str] = {}
    for name, form in _STATED.items():
        matcher = MATCHERS.get(name)
        assert matcher.answer is not None
        replies = [*(form.format(gold) for gold in _HOSTILE_GOLDS), ""]
        scores = [[matcher.score(reply, gold) for reply in replies] for gold in _HOSTILE_GOLDS]
        spans = [matcher.answer(reply).text for reply in replies]
        read[name, matcher.revision] = stable_hash([*scores, spans], length=8)
    assert read == _VERDICTS, (
        "a matcher reads some gold and reply otherwise under the revision it declared: raise `Matcher.revision` "
        "(its grader's id and its L4 cells' keys move with it), then pin the new digest"
    )


def test_a_graders_id_moves_with_a_called_matchers_revision_and_with_nothing_else() -> None:
    # Literal ids, each as it read at d1526bc71 and as it reads now: the five shipped em_match and
    # gsm8k_match definitions are these two formulas, and a first-revision matcher adds nothing.
    for formula, at_base, now in (
        ("em_match(predicted, ground_truth)", "auto_66a9370e", "auto_45f68503"),
        ("gsm8k_match(predicted, ground_truth)", "auto_125d6728", "auto_2b67a27b"),
        ("aime_match(predicted, ground_truth)", "auto_0b890704", "auto_ed0b6c74"),
        ("label_match(predicted, ground_truth)", "auto_a303c3bb", "auto_a303c3bb"),
        ("math_match(predicted, ground_truth)", "auto_909f51d4", "auto_909f51d4"),
        ("list_rr(predicted, ground_truth)", "auto_22e5a782", "auto_22e5a782"),
        ("rr(ground_truth_rank)", "auto_d35d8d00", "auto_d35d8d00"),
    ):
        read = compiler.auto_scorer_id(formula, None, judge_instrument=None)
        moved = MATCHERS.get(formula.split("(")[0]).revision > 1
        assert (read, read != at_base) == (now, moved), f"{formula} reads {read}, at d1526bc71 {at_base}"
    both = "max(em_match(predicted, ground_truth), gsm8k_match(predicted, ground_truth))"
    assert contract_revisions(both) == {"em_match": 2, "gsm8k_match": 2}, "a formula calling two names both"
    assert contract_revisions("label_match(predicted, ground_truth)") == contract_revisions(None) == {}


def _assert_graded(rows: tuple[tuple[Callable[..., Any], tuple[str, ...], float | None], ...]) -> None:
    for match, args, expected in rows:
        assert match(*args) == expected, f"{match.__name__}{args!r} must grade {expected}"


def test_the_blocksworld_matcher_replays_the_plan_against_its_gold() -> None:
    match = _SCORE["blocksworld_plan_match"]
    _assert_graded(
        (
            (
                match,
                (
                    "Clear orange first.\n[PLAN]\nunstack the yellow block from on top of the "
                    "orange block\nput down the yellow block\npick up the orange block\nstack the "
                    "orange block on top of the red block\n[PLAN END]",
                    _BLOCKSWORLD_GOLD,
                ),
                1.0,
            ),
            # The final layout reads right, but the hand still held yellow when orange was picked up.
            (
                match,
                (
                    "[PLAN]\nunstack the yellow block from on top of the orange block\npick up the "
                    "orange block\nstack the orange block on top of the red block\n[PLAN END]",
                    _BLOCKSWORLD_GOLD,
                ),
                0.0,
            ),
        )
    )


def test_the_meeting_matcher_replays_the_plan_against_its_gold() -> None:
    match = _SCORE["meeting_plan_match"]
    _assert_graded(
        (
            (
                match,
                (
                    "Go early and wait. SOLUTION: You start at Marina District at 9:00AM. You "
                    "travel to Mission District in 20 minutes and arrive at 9:20AM. You wait until "
                    "10:30AM. You meet Stephanie for 120 minutes from 10:30AM to 12:30PM.",
                    _MEETING_GOLD,
                ),
                1.0,
            ),
            # No wait: the replay reaches Stephanie at 9:20AM, before her window opens.
            (
                match,
                (
                    "SOLUTION: You start at Marina District at 9:00AM. You travel to Mission "
                    "District in 20 minutes and arrive at 9:20AM. You meet Stephanie for 120 "
                    "minutes from 9:20AM to 11:20AM.",
                    _MEETING_GOLD,
                ),
                0.0,
            ),
        )
    )


def test_the_aime_and_gsm8k_matchers_read_the_number_they_name() -> None:
    aime, gsm8k = _SCORE["aime_match"], _SCORE["gsm8k_match"]
    _assert_graded(
        (
            (aime, (r"First: \boxed{10}. Rechecking: \boxed{42}", "42"), 1.0),
            (aime, (r"\boxed{undefined} The answer is 42", "42"), 1.0),
            (aime, ("no numbers", "42"), 0.0),
            # A boxed fraction or decimal is that number, never its last digits or its floor.
            (aime, (r"\boxed{1/3}", "3"), 0.0),
            (aime, (r"\boxed{42.7}", "42"), 0.0),
            (aime, (r"\boxed{42.0}", "42"), 1.0),
            (gsm8k, ("#### 1,234", "#### 1234"), 1.0),
            (gsm8k, ("I calculated 99 but #### 42", "#### 42"), 1.0),
            (gsm8k, ("no numbers", "#### 42"), 0.0),
            (gsm8k, ("42.0", "#### 42"), 1.0),
            (gsm8k, ("#### 99", "#### 42"), 0.0),
            # A fraction is the rational it denotes, on both sides: never its last number, never a rounding.
            (gsm8k, ("**3**", "1/3"), 0.0),
            (gsm8k, ("**0.3333**", "1/3"), 0.0),
            (gsm8k, ("**1/3**", "1/3"), 1.0),
            (gsm8k, ("#### 2/6", "1/3"), 1.0),
            (gsm8k, ("#### 0.5", "-1/2"), 0.0),
            (gsm8k, ("so 1/0", "0"), 1.0),
        )
    )


def test_the_label_matcher_reads_the_last_bold_or_the_last_line() -> None:
    label = _SCORE["label_match"]
    _assert_graded(
        (
            (label, ("First try **No**. Corrected: **Yes**", "yes"), 1.0),
            (label, ("plain text answer", "Plain Text Answer"), 1.0),
            (label, ("foo", "bar"), 0.0),
            (label, ("so the answer is **D**", "(D)"), 1.0),
            (label, ("**(b)**", "B"), 1.0),
            (label, ("**C**", "(D)"), 0.0),
            # Bolds nothing: the last non-empty line answers, the reasoning above it does not.
            (label, ("The story is about a merger, a business matter.\n\nBusiness\n", "Business"), 1.0),
            (label, ("The story is about a merger.\n\nBusiness\n\nWorld", "Business"), 0.0),
        )
    )


def test_a_grade_files_whether_the_reply_carried_its_answer_in_form() -> None:
    words = "bandwidth hidebound wreak"
    for formula, said, truth, slot, span, form in (
        ("label_match", "x\n\nbandwidth\nhidebound\nwreak", words, "", "wreak", "fell_back"),
        ("label_match", f"so **{words}**", words, "", words, "in_form"),
        ("label_match", "", "a", "", "", "none"),
        ("math_match", "so **3**", "3", "", "3", "fell_back"),
        ("math_match", "\\boxed{3}", "3", "", "3", "in_form"),
        ("gsm8k_match", "it is 42", "#### 42", "", "42", "fell_back"),
        ("blocksworld_plan_match", "no plan", '{"below": {}, "goal": []}', "", "", "none"),
        # Asked in one JSON slot: its backend found the slot, whatever the matcher reads off the bare value.
        ("label_match", "Uncertain", "TRUE", "answer", "Uncertain", "in_form"),
        ("gsm8k_match", "42", "#### 42", "answer", "42", "in_form"),
        ("label_match", NO_RESULT, "TRUE", "answer", NO_RESULT, "none"),
        # How it was asked unrecorded: no claim.
        ("label_match", "Uncertain", "TRUE", None, "Uncertain", None),
    ):
        asked = measurement(0, None, predicted=said, ground_truth=truth, pipeline_data={"reply_slot": slot})
        grade = scorer_of(f"{formula}(predicted, ground_truth)").grade(asked.facts).grade
        assert (grade.span, grade.answer_form) == (span, form), f"{formula} read {said!r} asked in {slot!r}"
    rr = scorer_of("rr(ground_truth_rank)").grade(measurement(0, None, predicted="a").facts)
    assert rr.grade.answer_form is None, "a formula reading no answer text filed a form"


def test_a_call_answers_in_one_slot_only_in_json_on_exactly_one() -> None:
    schema = {"type": "object", "properties": {"answer": {"type": "string"}}}
    declared = NodeOutputSchema(fields=["answer"])
    for call, served, slot in (
        ({"output_schema": schema, "answer_fields": ["answer"]}, None, "answer"),
        ({"answer_fields": ["answer"]}, declared, "answer"),
        ({"answer_fields": ["answer"]}, None, None),
        ({"output_schema": schema, "answer_fields": ["answer"], SCHEMA_TOGGLE_PARAM: ANSWER_AS_TEXT}, None, None),
        ({"output_schema": schema, "answer_fields": ["answer", "why"]}, None, None),
        ({"output_schema": schema}, None, None),
    ):
        assert reply_slot(NodeCall.model_validate(call), served) == slot, f"{call} on {served}"


def test_the_exact_matcher_normalizes_as_squad_does_but_a_number_keeps_its_point_and_sign() -> None:
    em = _SCORE["em_match"]
    _assert_graded(
        (
            (em, ("so it is **the Beatles**", "Beatles"), 1.0),
            (em, ("**A Beatles.**", "the beatles"), 1.0),
            (em, ("", "Beatles"), 0.0),
            (em, ("**the**", "Beatles"), 0.0),
            (em, ("**13**", "1.3"), 0.0),
            (em, ("**.5**", "-.5"), 0.0),
            (em, ("**-5 points.**", "-5 points"), 1.0),
        )
    )


def test_the_math_matcher_takes_the_last_box_and_equates_hendrycks_spellings() -> None:
    math = _SCORE["math_match"]
    _assert_graded(
        (
            (math, (r"\boxed{\dfrac{1}{2}} so \boxed{\left( 1, 2 \right)}", "(1,2)"), 1.0),
            (math, (r"\boxed{\dfrac{3}{4}}", r"\frac34"), 1.0),
            (math, (r"\boxed{10\text{ cm}}", "10"), 1.0),
            (math, ("**x = 5**", "5"), 1.0),
            (math, (r"\boxed{0.75}", r"\frac{3}{4}"), 0.0),
        )
    )


def test_a_formula_reaching_past_the_ast_allowlist_is_refused_at_compile() -> None:
    # The AST allowlist is the boundary: a restricted `eval()` namespace is bypassable.
    for formula in (
        "().__class__",
        "__import__('os').system('echo pwn')",
        "(lambda: 1)()",
        "[x for x in range(10)][0]",
        "predicted.__class__",
        "label_match(predicted, ground_truth) := 1",
        "(",
    ):
        with pytest.raises(ScoringFormulaError):
            scorer_of(formula)
    # `turns` is compacted out of cold rows, so a formula reaching it is refused at COMPILE: a
    # bare Call reaches `eval()` as a NameError, which reads as a missing TERM.
    for formula in ("turns[0]", "turns.index", "len(turns)"):
        with pytest.raises(ScoringFormulaError):
            scorer_of(formula, verifier_graded=True)


_FIELDS_GOLD = json.dumps(
    {"type_of_document": ["invoice"], "requires_action": [True], "extract_depth": [2, 3], "who": [""], "issuer": None}
)


_FIELDS = ("type_of_document", "requires_action", "extract_depth", "who")


_JOINT = "fields_match(predicted, ground_truth)"


def _classified(sid: int, said: str) -> MeasuredCell:
    cell: dict[str, Any] = {"query": f"q{sid}", "predicted": said, "ground_truth": _FIELDS_GOLD}
    return measurement(sid, None, **cell).facts


def test_each_graded_field_is_matched_alone_and_the_cell_reads_its_share() -> None:
    joint = scorer_of(_JOINT)
    for said, missed in (
        ('{"type_of_document":" Invoice ","requires_action":"TRUE","extract_depth":3,"who":" "}', []),
        ('{"type_of_document":"invoice","requires_action":"yes","extract_depth":2.0,"who":""}', ["requires_action"]),
        (
            '{"type_of_document":"invoice","requires_action":true,"extract_depth":1,"who":null}',
            ["extract_depth", "who"],
        ),
        ('{"type_of_document":"invoice","requires_action":true,"extract_depth":"2"}', ["who"]),
        ("NO_RESULT", list(_FIELDS)),
    ):
        graded = joint.grade(_classified(0, said))
        hits = dict(graded.grade.field_hits or ())
        assert [name for name, hit in hits.items() if not hit] == missed, (
            f"{said!r} must miss exactly {missed}: case, spacing, a bool's or a number's spelling "
            "never decide, a listed gold accepts any of its values, '' is a value and a null "
            "gold grades nothing"
        )
        assert graded.grade.fitness == pytest.approx(1 - len(missed) / len(_FIELDS)), (
            "a cell's fitness is the share of its graded fields it got right"
        )
        assert GradedCell.from_wire(graded.wire()) == graded, "the per-field verdicts left the wire"


def test_theta_reads_each_cells_share_of_fields_and_the_fold_says_which_field_moved() -> None:
    joint = scorer_of(_JOINT)
    walked = joint.sheet(
        [
            _classified(0, '{"type_of_document":"invoice","requires_action":true,"extract_depth":3,"who":""}'),
            _classified(1, '{"type_of_document":"receipt","requires_action":true,"extract_depth":1,"who":""}'),
        ]
    )
    assert sorted(responses_of(walked).values()) == [0.5, 1.0], (
        "θ is fit on each cell's share of fields, never on one item per field"
    )
    assert compute_composite_fitness(walked, joint, _LLM_ONLY).field_accuracy == {
        "type_of_document": 0.5,
        "requires_action": 1.0,
        "extract_depth": 0.5,
        "who": 1.0,
    }, "the arm's fold says which field moved"


def test_a_bank_drafts_the_matcher_whose_gold_fits_it() -> None:
    objects = ['{"tag": ["billing"], "urgent": ["yes", "no"]}', '{"tag": [""], "urgent": null}']
    for running, truths, drafted in (
        ("label_match", objects, "fields_match"),
        ("label_match", ["TRUE", "FALSE"], "label_match"),
        ("fields_match", ["TRUE", "FALSE"], "label_match"),
        ("em_match", ["Arthur's Magazine"], "em_match"),
        # Choice letters hold an article, which the exact matcher cannot tell from an empty span.
        ("em_match", ["A", "B"], "label_match"),
        ("gsm8k_match", ["1/3", "#### 4"], "gsm8k_match"),
        ("gsm8k_match", ["1/0"], "label_match"),
        ("label_match", [_MEETING_GOLD], "meeting_plan_match"),
        # A gold no member grades keeps the running one; one row off the shape fits it to none.
        ("label_match", ['{"tag": "billing"}'], "label_match"),
        ("label_match", [*objects, "TRUE"], "label_match"),
    ):
        assert drafted_matcher(running, truths) == drafted, f"{running} over {truths[0]!r}"
    assert "fields_match" not in fitting_matchers(["TRUE"]) and "rr" in fitting_matchers(objects), (
        "an offer holds a member whose gold the bank is not, or drops one reading no gold"
    )
    with pytest.raises(ScoringFormulaError):
        matcher_of("label_match(predicted,")


def test_a_gold_the_field_matcher_cannot_read_is_refused() -> None:
    joint = scorer_of(_JOINT)
    for refused in ("not json", '{"who": "x"}', '{"issuer": null}'):
        with pytest.raises(ScoringFormulaError):
            joint.grade(measurement(0, None, predicted="{}", ground_truth=refused).facts)


def test_a_connectors_declared_dial_parses_and_anchors_as_a_core_one_does() -> None:
    core = CELL_TERMS
    l4 = compiler.campaign_terms(connectors.CONNECTORS.get("promptpotter"))
    with pytest.raises(PayloadInvalidError):
        parse_dials("rounds=0.1", core)

    def inner(sid: int, rounds: int) -> GradedCell:
        report = {"floored": 0, "held_out_lift": 0.0, "rounds": rounds}
        row = measurement(sid, None, pipeline_data={"cell_report": report}).facts
        return GradedCell.from_wire(row.wire())

    l4_anchors = origin_anchors(sheet([inner(0, 3), inner(1, 5)]), l4)
    assert l4_anchors["rounds"] == pytest.approx(4.0), "the inner rounds dial lost its anchor"
    l4_dials = anchored_criterion_dials(realize_dials(parse_dials("rounds=0.2", l4), l4_anchors, l4))
    assert l4_dials is not None and l4_dials["rounds"].anchor == pytest.approx(4.0)


def test_a_reported_core_channel_is_one_value_on_a_dial_and_in_a_formula() -> None:
    spent = measurement(
        0,
        1.0,
        pipeline_data={"cell_report": {"cost": 99.0}, "step_tokens": {"n": {"input": 1, "output": 1, "cost_usd": 2.0}}},
    )
    channel = cell_channels_of(spent.facts, spent.grade)["cost"]
    assert compiler.objective_namespace(spent.facts, spent.grade)["cost"] == channel == 2.0, (
        "a reported core channel read one value on a dial and another in a formula"
    )


def test_a_conversation_reaches_the_formula_only_as_projected_scalars() -> None:
    # A step named `n` keeps the total.
    turns = [
        {"index": 1, "source": "agent", "step": "retrieve", "tools": ["bash", "bash"]},
        {"index": 2, "source": "agent", "step": "retrieve", "tools": []},
        {"index": 3, "source": "agent", "step": "n", "tools": ["bash"]},
    ]
    scalars = turn_scalars(turns)  # type: ignore[arg-type]
    assert scalars == {"n_turns": 3.0, "n_tool_calls": 3.0, "retrieve_step_turns": 2.0, "n_step_turns": 1.0}
    assert turn_scalars([]) == {}, "no conversation is absence, never a zeroed count"
    talked = measurement(0, 0.0, pipeline_data={"env_reward": 1.0, "turns": turns, **scalars})
    assert (
        scorer_of(
            "env_reward * (1.0 if n_turns <= 4 else 0.5) * min(1.0, retrieve_step_turns / 2.0)", verifier_graded=True
        )
        .grade(talked.facts)
        .grade.fitness
        == 1.0
    ), "a formula reads the projected scalars"


def test_a_formula_is_two_valued_by_its_expression_over_what_emits() -> None:
    # A two-valued fitness takes φ = 1 and an exact band; read as graded, φ is FITTED on 0/1 cells.
    stage = JudgeStage(role="grade", temperature=0.0, model="m", provider="openai")
    judges = {
        "answer": JudgeSpec(name="simpleqa", stages=[stage]),
        "grounded": JudgeSpec(name=ANSWER_GROUNDING.name, stages=[stage]),
    }
    emitters = two_valued_terms(judges) | {"env_reward"}
    assert two_valued_terms(judges) == {"answer"}, "a judge scoring 0.5 is graded"
    for formula, two_valued in (
        ("label_match(predicted, ground_truth)", True),
        ("answer", True),
        ("max(0.0, min(1.0, env_reward))", True),
        ("label_match(predicted, ground_truth) * em_match(predicted, ground_truth)", True),
        ("0.0 if error else 1.0", True),
        ("0.5 * label_match(predicted, ground_truth)", False),
        ("grounded", False),
        ("rr(ground_truth_rank)", False),
    ):
        scorer = scorer_of(formula, two_valued_terms=emitters)
        assert ("fitness" in scorer.two_valued) is two_valued, formula


def test_a_clamp_over_a_declared_two_valued_observation_reads_two_valued() -> None:
    # A 0/1 reward clamped read as graded, so every reader past the scorer drew a mean's CI.
    clamp = Grading(scoring="max(0.0, min(1.0, env_reward))", judges={})
    for declared, two_valued in (({"env_reward"}, True), (set(), False)):
        scorer = graded_scorer(clamp, verifier_graded=True, two_valued_observations=frozenset(declared))
        assert ("fitness" in scorer.two_valued) == two_valued, f"{declared} read {scorer.two_valued}"
