"""What an evaluator's map grades: a part's compiled expression and its derived range, a grader's part among them, as
tables (`application/scoring/formula/compiler.py::compile_evaluator`, `::campaign_bindings`)."""

from typing import Any

import pytest
from factories import LABEL_MATCH, LABEL_PARTS, evaluator_over, measurement

from promptpotter import connectors
from promptpotter.application.scoring.formula.compiler import campaign_bindings, compile_evaluator
from promptpotter.domain.scoring import NO_RESULT, MeasuredCell, ScoringFormulaError


def _graded(rubric: str, table: str) -> dict[str, str]:
    """A grader's two parts, its term the rubric's name less `_rubric`."""
    term = rubric.removesuffix("_rubric")
    sent = f'model("m", render({rubric}, answer=answer), provider="openai", temperature=0.0, max_tokens=16)'
    return {rubric: repr("Grade {answer}."), term: f'score_of({sent}, {table}, pick="first")'}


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
    # The cell is a hole where a role's part is unscored, never where only a grader no role reads is.
    def channels(error: str | None = None, **reads: float) -> MeasuredCell:
        fault: dict[str, Any] = {"error_category": "SERVER"} if error else {}
        cell: dict[str, Any] = {"query": "q", "ground_truth": "", "predicted": "p", "error": error}
        return measurement(0, None, pipeline_data=reads, **cell, **fault).facts

    verdict = _graded("verdict_rubric", '{"A": 1.0, "B": 0.0}')
    said = measurement(0, None, query="q", ground_truth="g", predicted="g").facts
    # A grader's part over the no-result sentinel: its `answer` is absent, so nothing is sent or graded.
    silent = measurement(0, None, query="q", ground_truth="g", predicted=NO_RESULT).facts
    opened = {"fitness": "clamp(skill_opened)", "objective": "fitness * 0.5"}
    every = {"fitness", "objective", "hit"}
    rows: tuple[tuple[dict[str, str], MeasuredCell, dict[str, float], set[str], bool], ...] = (
        (opened, channels(env_reward=1.0), {}, every, True),
        ({}, channels("HTTP 502", tokens=0.0), {}, set(), True),
        ({**verdict, "fitness": "clamp(verdict)"}, silent, {}, {"verdict", *every}, True),
        (verdict, said, dict.fromkeys(every, 1.0), {"verdict"}, False),
    )
    for texts, cell, parts, unscored, hole in rows:
        evaluator = evaluator_over(verifier_graded=False, **texts)
        graded = evaluator.grade(cell)
        read = (dict(graded.grade.parts), set(graded.grade.unscored), evaluator.graded([graded]).hole(graded))
        assert read == (parts, unscored, hole), f"{texts} graded {graded.grade}"


def test_a_part_is_two_valued_by_the_walk_of_its_expression() -> None:
    # A two-valued fitness takes φ = 1 and an exact band; read as graded, φ is FITTED on 0/1 cells.
    graders = {
        **_graded("verdict_rubric", '{"A": 1.0, "B": 0.0}'),
        **_graded("grounded_rubric", '{"A": 1.0, "B": 0.5}'),
    }
    reward = frozenset({"env_reward"})
    for formula, declared, binary in (
        ("label_match(predicted, ground_truth)", reward, True),
        ("verdict", reward, True),
        ("max(0.0, min(1.0, env_reward))", reward, True),
        # A 0/1 reward clamped is two-valued only where its connector declares the observation so.
        ("max(0.0, min(1.0, env_reward))", frozenset(), False),
        ("label_match(predicted, ground_truth) * em_match(predicted, ground_truth)", reward, True),
        ("0.0 if error else 1.0", reward, True),
        ("0.5 * label_match(predicted, ground_truth)", reward, False),
        ("grounded", reward, False),
        ("rr(ground_truth_rank)", reward, False),
    ):
        texts = {**LABEL_MATCH, **graders, "probe": formula}
        bindings = campaign_bindings(connectors.CONNECTORS.get("dspy"), reward, declared)
        evaluator = compile_evaluator(
            texts, LABEL_PARTS, bindings, verifier_graded=False, labels=None, bound_values={}, nodes=()
        )
        assert evaluator.facts.parts["probe"].binary is binary, f"{formula} over {sorted(declared)}"
