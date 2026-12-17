"""What a scorer formula grades: its matchers, its compiled expression, its dials and a miss's charged share, and
the judges its terms name, as tables (`application/scoring/formula/matchers.py::matcher_of`,
`application/scoring/formula/compiler.py::compile_scorer`, `::parse_dials`,
`application/scoring/judges/call.py::judge_answer`)."""

import json
from typing import Any
from unittest.mock import patch

import pytest
from factories import measurement, scorer_of, sheet

from promptpotter import connectors
from promptpotter.application.pipeline_resolve import graded_scorer
from promptpotter.application.scoring.formula import compiler
from promptpotter.application.scoring.formula.compiler import origin_anchors, parse_dials, realize_dials
from promptpotter.application.scoring.formula.matchers import MATCHERS, contract_revisions
from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING
from promptpotter.application.scoring.judges.registry import two_valued_terms
from promptpotter.domain.archive_row import Grading
from promptpotter.domain.cell_fold import is_prior_dominated
from promptpotter.domain.cell_terms import CELL_TERMS
from promptpotter.domain.fitness_fold import cell_channels_of, compute_composite_fitness
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.l4.cells import cell_key
from promptpotter.domain.scoring import NO_RESULT, GradedCell, MeasuredCell, PipelineData, ScoringFormulaError
from promptpotter.domain.scoring_spec import CRITERION_BASE, anchored_criterion_dials
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.hashing import stable_hash
from rules.scoring_values import _LLM_ONLY, _objective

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


# Each matcher's verdict on one reply against its gold: (matcher, reply, gold, verdict).
_GRADED = (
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


_FIELDS_GOLD = json.dumps(
    {"type_of_document": ["invoice"], "requires_action": [True], "extract_depth": [2, 3], "who": [""], "issuer": None}
)


# Case, spacing, a bool's or a number's spelling never decide a field, a listed gold accepts any of its values,
# '' is a value and a null gold grades nothing: (reply, the fields it misses).
_FIELD_ROWS: tuple[tuple[str, list[str]], ...] = (
    ('{"type_of_document":" Invoice ","requires_action":"TRUE","extract_depth":3,"who":" "}', []),
    ('{"type_of_document":"invoice","requires_action":"yes","extract_depth":2.0,"who":""}', ["requires_action"]),
    ('{"type_of_document":"invoice","requires_action":true,"extract_depth":1,"who":null}', ["extract_depth", "who"]),
    ('{"type_of_document":"invoice","requires_action":true,"extract_depth":"2"}', ["who"]),
    ("NO_RESULT", ["type_of_document", "requires_action", "extract_depth", "who"]),
)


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
    for name, reply, gold, expected in _GRADED:
        assert _SCORE[name](reply, gold) == expected, f"{name} must grade {reply!r} against {gold!r} {expected}"
    fields = MATCHERS.get("fields_match").fields
    assert fields is not None
    for said, missed in _FIELD_ROWS:
        hits = fields(said, _FIELDS_GOLD)
        assert [field for field, hit in hits.items() if not hit] == missed, f"{said!r} must miss exactly {missed}"
        assert _SCORE["fields_match"](said, _FIELDS_GOLD) == pytest.approx(1 - len(missed) / len(hits)), (
            f"{said!r}: a cell's fitness is the share of its graded fields it got right"
        )


# Each gold-reading matcher's verdicts on the hostile table, by the contract revision they were read at.
_VERDICTS = {
    ("label_match", 1): "d0894d33",
    ("em_match", 2): "e1fc8e32",
    ("math_match", 1): "15eb9b46",
    ("gsm8k_match", 2): "8926575d",
    ("aime_match", 2): "8926575d",
    ("list_rr", 1): "ffd1b78c",
}


_PER_SAMPLE = "label_match(predicted, ground_truth)"
_PER_CELL = "fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))"


def _solve(sid: int, said: str, tokens: int, usd: dict[str, float] | None = None, **wire: Any) -> MeasuredCell:
    """A `solve` cell priced by its tokens, graded against the gold "a"."""
    steps = {"solve": {"input": tokens, "output": 0, **(usd or {})}}
    cell: dict[str, Any] = {"query": "q", "predicted": said, "ground_truth": "a", "error": None}
    return measurement(sid, None, pipeline_data={"step_tokens": steps}, **cell, **wire).facts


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
    # A revision moves its grader's id and nothing else does: each literal as it read at d1526bc71 and as it
    # reads now. The five shipped em_match and gsm8k_match definitions are the first two formulas.
    for formula, at_base, now in (
        ("em_match(predicted, ground_truth)", "auto_66a9370e", "auto_45f68503"),
        ("gsm8k_match(predicted, ground_truth)", "auto_125d6728", "auto_2b67a27b"),
        ("aime_match(predicted, ground_truth)", "auto_0b890704", "auto_ed0b6c74"),
        ("label_match(predicted, ground_truth)", "auto_a303c3bb", "auto_a303c3bb"),
        ("math_match(predicted, ground_truth)", "auto_909f51d4", "auto_909f51d4"),
        ("list_rr(predicted, ground_truth)", "auto_22e5a782", "auto_22e5a782"),
        ("rr(ground_truth_rank)", "auto_d35d8d00", "auto_d35d8d00"),
    ):
        id_read = compiler.auto_scorer_id(formula, None, judge_instrument=None)
        moved = MATCHERS.get(formula.split("(")[0]).revision > 1
        assert (id_read, id_read != at_base) == (now, moved), f"{formula} reads {id_read}, at d1526bc71 {at_base}"
    both = "max(em_match(predicted, ground_truth), gsm8k_match(predicted, ground_truth))"
    assert contract_revisions(both) == {"em_match": 2, "gsm8k_match": 2}, "a formula calling two names both"
    assert contract_revisions("label_match(predicted, ground_truth)") == contract_revisions(None) == {}
    # An L4 cell's answer is its inner run's outcome, graded once: under another contract it is another cell.
    assert cell_key("root", 4, "t", {"em_match": 3}) != cell_key("root", 4, "t", {"em_match": 2}), (
        "a matcher's revision left its L4 cells' key"
    )
    # The id names the grading function, never its text: a ruler never pools grades across two of them.
    charged = compiler.auto_scorer_id(_PER_SAMPLE, _PER_CELL, judge_instrument=None)
    with patch.object(compiler, "MISS_COST_SHARE", 0.3):
        reshared = compiler.auto_scorer_id(_PER_SAMPLE, _PER_CELL, judge_instrument=None)
    for one, other, why in (
        (
            compiler.auto_scorer_id(_PER_SAMPLE, None, judge_instrument=None),
            compiler.auto_scorer_id(_PER_SAMPLE, CRITERION_BASE, judge_instrument=None),
            "the id, never the text, names the grader",
        ),
        (charged, compiler.auto_scorer_id(_PER_SAMPLE, _PER_CELL, judge_instrument="a judge"), "one text, two graders"),
        (charged, reshared, "the miss share is half the grading function"),
    ):
        assert one != other, why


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


def test_a_connectors_declared_dial_parses_and_anchors_as_a_core_one_does() -> None:
    core = CELL_TERMS
    l4 = compiler.campaign_terms(connectors.CONNECTORS.get("promptpotter"))
    with pytest.raises(PayloadInvalidError):
        parse_dials("rounds=0.1", core)

    def inner(sid: int, rounds: int) -> GradedCell:
        report = {"floored": 0, "held_out_lift": 0.0, "rounds": rounds}
        return GradedCell.from_wire(measurement(sid, None, pipeline_data={"cell_report": report}).facts.wire())

    tokens = [GradedCell.from_wire(_solve(0, said, t).wire()) for said, t in (("a", 600), ("b", 784))]
    # A dial anchors on its origin's mean and reads back at the weight it was spelled: (terms, origin, dials).
    for terms, origin, spelled, term, anchor in (
        (core, tokens, {"tokens": 0.08, "cached": 0.1, "errored": 0.2}, "tokens", 692.0),
        (l4, [inner(0, 3), inner(1, 5)], {"rounds": 0.2}, "rounds", 4.0),
    ):
        anchors = origin_anchors(sheet(origin), terms)
        assert anchors[term] == pytest.approx(anchor), f"the {term} dial lost the origin's mean as its anchor"
        dials = ",".join(f"{name}={weight}" for name, weight in spelled.items())
        read_back = anchored_criterion_dials(realize_dials(parse_dials(dials, terms), anchors, terms))
        assert read_back is not None and read_back[term].anchor == pytest.approx(anchor), f"{dials} lost its anchor"
        assert {name: dial.weight for name, dial in read_back.items()} == spelled, f"{dials} read back otherwise"
    anchors = origin_anchors(sheet(tokens), core)
    dialled = scorer_of(_PER_SAMPLE, realize_dials(parse_dials("tokens=0.08, latency=0", core), anchors, core))
    for spent, expected in ((692, 1.0), (6920, 0.92 + 0.08 * 0.1), (100, 1.0)):
        read = compute_composite_fitness(dialled.sheet([_solve(0, "a", spent)]), dialled, _LLM_ONLY)
        assert read.composite_fitness == pytest.approx(expected), f"a hit at {spent} tokens summed a raw unit"
    assert anchored_criterion_dials("0.9 * fitness + 0.1 * (1 - tokens)") is None, "a hand-written formula is no dial"


def test_a_formula_is_two_valued_by_its_expression_over_what_emits() -> None:
    # A two-valued fitness takes φ = 1 and an exact band; read as graded, φ is FITTED on 0/1 cells.
    stage = JudgeStage(role="grade", temperature=0.0, model="m", provider="openai")
    judges = {
        "answer": JudgeSpec(name="simpleqa", stages=[stage]),
        "grounded": JudgeSpec(name=ANSWER_GROUNDING.name, stages=[stage]),
    }
    assert two_valued_terms(judges) == {"answer"}, "a judge scoring 0.5 is graded"
    reward = frozenset({"env_reward"})
    for formula, declared, two_valued in (
        ("label_match(predicted, ground_truth)", reward, True),
        ("answer", reward, True),
        ("max(0.0, min(1.0, env_reward))", reward, True),
        # A 0/1 reward clamped is two-valued only where its connector declares the observation so.
        ("max(0.0, min(1.0, env_reward))", frozenset(), False),
        ("label_match(predicted, ground_truth) * em_match(predicted, ground_truth)", reward, True),
        ("0.0 if error else 1.0", reward, True),
        ("0.5 * label_match(predicted, ground_truth)", reward, False),
        ("grounded", reward, False),
        ("rr(ground_truth_rank)", reward, False),
    ):
        grading = Grading(scoring=formula, judges=judges)
        scorer = graded_scorer(grading, verifier_graded=False, two_valued_observations=declared)
        assert ("fitness" in scorer.two_valued) is two_valued, f"{formula} over {sorted(declared)}"


def test_a_miss_is_charged_its_cost_and_a_solved_cell_scores_its_composite() -> None:
    charged = scorer_of(_PER_SAMPLE, _PER_CELL)
    walked = charged.sheet(
        [
            _solve(0, "a", 692),
            _solve(1, "a", 2076),
            _solve(2, "b", 692),
            _solve(3, "b", 2076),
            _solve(4, "b", 20760, error_category="SERVER"),
        ]
    )
    rows = walked.cells
    assert len(rows) == 5, "the walk measured every cell it was given"
    solved_cheap, solved_costly, miss_cheap, miss_costly = (_objective(r) for r in rows[:4])
    assert solved_cheap == 1.0, "a solved cell moved off its composite"
    assert solved_costly == pytest.approx(0.92 + 0.08 / 3)
    assert miss_cheap == pytest.approx(compiler.MISS_COST_SHARE), "a miss is charged its share"
    assert miss_costly == pytest.approx(compiler.MISS_COST_SHARE * solved_costly)
    assert compute_composite_fitness(walked, charged, _LLM_ONLY).composite_fitness == pytest.approx(
        (solved_cheap + solved_costly + miss_cheap + miss_costly) / 4
    ), "the faulted cell left the mean"
    assert is_prior_dominated(rows[2:4]) and not is_prior_dominated(rows[1:4]), (
        "the 0% floor is a fact about correctness, never about a charged miss's objective"
    )
    assert is_prior_dominated(rows[:2]), "the ceiling is the floor's twin: a costly hit is a hit"

    def objectives(*cells: MeasuredCell) -> list[float]:
        return [_objective(r) for r in charged.sheet(cells)]

    solved = objectives(*(_solve(i, "a", t) for i, t in enumerate((100, 692, 1000, 2076, 10**7))))
    assert solved[0] == solved[1] and solved[1:] == sorted(set(solved[1:]), reverse=True)
    costliest_hit, cheapest_miss = objectives(_solve(0, "a", 10**7), _solve(1, "b", 100))
    assert costliest_hit > cheapest_miss, "length made a miss outscore a hit"
    long_perfect = objectives(*(_solve(i, "a", 10**6) for i in range(4)))
    short_half = objectives(*(_solve(i, "ab"[i % 2], 100) for i in range(4)))
    assert sum(long_perfect) > sum(short_half), "length outranked a 2x accuracy gap"
    by_cost = scorer_of(_PER_SAMPLE, "fitness / (1.0 + cost)")
    at_rate, billed = by_cost.sheet(
        [_solve(0, "a", 692, {"rate_priced_usd": 1.0}), _solve(0, "a", 692, {"cost_usd": 3.0})]
    )
    assert (at_rate.grade.objective, billed.grade.objective) == (0.5, 0.25), (
        "a cost term reads the provider's bill, else our rate's price"
    )
    assert "cost" not in cell_channels_of(_solve(0, "a", 692), None), (
        "most cells report no dollars, and an unpriced cell has no cost term"
    )
    assert "cost" not in cell_channels_of(_solve(0, "a", 692, cost=9.0), None), (
        "a dataset observation named for a core channel filled it, undeclared"
    )

    # A cell missing the formula's channel is unscored, never 0 (ERRORED would abandon the candidate's
    # whole walk); an errored row grades 0 without evaluating a formula that would raise on it.
    def channels(error: str | None = None, **reads: float) -> MeasuredCell:
        fault: dict[str, Any] = {"error_category": "SERVER"} if error else {}
        cell: dict[str, Any] = {"query": "q", "ground_truth": "", "predicted": "p", "error": error}
        return measurement(0, None, pipeline_data=reads, **cell, **fault).facts

    for formulas, cell, graded in (
        (("skill_opened", "fitness * 0.5"), channels(env_reward=1.0), (None, None, False)),
        (("1.0 / tokens", None), channels("HTTP 502", tokens=0.0), (0.0, 0.0, False)),
    ):
        read = scorer_of(*formulas, verifier_graded=True).grade(cell)
        assert (read.grade.fitness, read.grade.objective, read.scored) == graded, f"{formulas} graded {read.grade}"


def test_a_judge_never_grades_or_bills_a_cell_whose_answer_is_the_no_result_sentinel() -> None:
    # A cell that RAN and left a trace, so the no-trace arm cannot be what fired.
    traced = MeasuredCell(
        sample_key="k0",
        predicted=NO_RESULT,
        pipeline=PipelineData(reasoning_trace="searched the docs, found the founding date"),
    )
    spec = JudgeSpec(
        name="answer_grounding", stages=[JudgeStage(role="grade", temperature=0.0, model="m", provider="openai")]
    )
    # Stepped once by hand, on no loop: a grade that sends suspends on its send, so one that returns at once
    # sent nothing and billed nothing.
    grading = ANSWER_GROUNDING.grade(spec, traced)
    try:
        grading.send(None)
    except StopIteration as returned:
        verdict = returned.value
    else:
        grading.close()
        pytest.fail("a cell with no answer was sent to its judge, so billed a grading")
    assert verdict.score is None, f"a sentinel answer was graded as {verdict.label!r}"
