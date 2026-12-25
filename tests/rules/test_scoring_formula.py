"""What an evaluator's map grades: a part's compiled expression and its derived range, and the judges its names
read, as tables (`application/scoring/formula/compiler.py::compile_evaluator`, `::campaign_bindings`,
`application/scoring/judges/call.py::judge_answer`)."""

from typing import Any

import pytest
from factories import LABEL_MATCH, evaluator_over, measurement

from promptpotter import connectors
from promptpotter.application.scoring.formula.compiler import campaign_bindings, evaluator_of
from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING
from promptpotter.application.scoring.judges.registry import judge_bindings
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.scoring import NO_RESULT, MeasuredCell, PipelineData, ScoringFormulaError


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
        "max(**predicted)",
        "bool(1 for k in keys(ground_truth))",
        "average(1 for max in keys(ground_truth))",
        "average(1 for k in keys(ground_truth)) + average(1 for k in keys(ground_truth))",
        "__bounded__(keys(ground_truth))",
        "max([1, predicted])",
        "{'A': 1}",
    ):
        with pytest.raises(ScoringFormulaError):
            evaluator_over(probe=formula)
    # `turns` is compacted out of cold rows, so a formula reaching it is refused at COMPILE: a
    # bare Call reaches `eval()` as a NameError, which reads as a missing binding.
    for formula in ("turns[0]", "turns.index", "len(turns)"):
        with pytest.raises(ScoringFormulaError):
            evaluator_over(fitness=f"clamp({formula})", verifier_graded=True)

    # A cell missing a part's binding unscores that part and every part reading it, never 0 (ERRORED would abandon
    # the candidate's whole walk); an uncharged errored cell holds no part its reply would have bound, unscored none.
    def channels(error: str | None = None, **reads: float) -> MeasuredCell:
        fault: dict[str, Any] = {"error_category": "SERVER"} if error else {}
        cell: dict[str, Any] = {"query": "q", "ground_truth": "", "predicted": "p", "error": error}
        return measurement(0, None, pipeline_data=reads, **cell, **fault).facts

    rows: tuple[tuple[dict[str, str], MeasuredCell, dict[str, float], set[str]], ...] = (
        (
            {"fitness": "clamp(skill_opened)", "objective": "fitness * 0.5"},
            channels(env_reward=1.0),
            {},
            {"fitness", "objective", "hit"},
        ),
        ({}, channels("HTTP 502", tokens=0.0), {}, set()),
    )
    for texts, cell, parts, unscored in rows:
        read = evaluator_over(verifier_graded=False, **texts).grade(cell).grade
        assert (dict(read.parts), set(read.unscored)) == (parts, unscored), f"{texts} graded {read}"


def test_a_part_is_two_valued_by_the_walk_of_its_expression() -> None:
    # A two-valued fitness takes φ = 1 and an exact band; read as graded, φ is FITTED on 0/1 cells.
    stage = JudgeStage(role="grade", temperature=0.0, model="m", provider="openai")
    judges = {
        "answer": JudgeSpec(name="simpleqa", stages=[stage]),
        "grounded": JudgeSpec(name=ANSWER_GROUNDING.name, stages=[stage]),
    }
    hit_or_miss = {row.name for row in judge_bindings(judges) if row.value_set and row.value_set <= {0.0, 1.0}}
    assert hit_or_miss == {"answer"}, "a judge scoring 0.5 is graded"
    reward = frozenset({"env_reward"})
    for formula, declared, binary in (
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
        grading = LABEL_MATCH.model_copy(update={"evaluator": {**LABEL_MATCH.evaluator, "probe": formula}})
        bindings = campaign_bindings(connectors.CONNECTORS.get("dspy"), reward, judge_bindings(judges), declared)
        evaluator = evaluator_of(
            grading.model_copy(update={"judges": judges}), bindings, verifier_graded=False, nodes=()
        )
        assert evaluator.facts.parts["probe"].binary is binary, f"{formula} over {sorted(declared)}"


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
