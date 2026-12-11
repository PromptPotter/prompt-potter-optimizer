"""A cell graded by its formula: read off the wire, its dials anchored on the origin, a judge skipping a
no-result answer, a connector's declaration riding the draw (`application/scoring/formula/compiler.py::auto_scorer_id`,
`application/pipeline_resolve.py::resolved`)."""

import asyncio
import dataclasses
import json
from collections.abc import Callable
from typing import Any, NamedTuple

import pytest
from factories import fake_connector, measurement, scorer_of, sheet
from offline_run import DATASET
from offline_world import Router
from rules.scoring_values import _LLM_ONLY, _objective
from world import Shared, World

from edges.factories import revise_matcher
from promptpotter.application.intelligence.indexes.sample import SampleIndex
from promptpotter.application.mask.load import mask_reading
from promptpotter.application.pipeline_resolve import drawn_partition, graded_scorer, resolved
from promptpotter.application.scoring.formula import compiler
from promptpotter.application.scoring.formula.compiler import auto_scorer_id, origin_anchors, parse_dials, realize_dials
from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING
from promptpotter.domain.cell_fold import is_prior_dominated
from promptpotter.domain.cell_terms import CELL_TERMS
from promptpotter.domain.fitness_fold import cell_channels_of, compute_composite_fitness
from promptpotter.domain.judges import JudgeSpec, JudgeStage, JudgeVerdict
from promptpotter.domain.records.passes import PassGradedRecord, SampleScoredRecord
from promptpotter.domain.ruler import RulerReach, RulerScope
from promptpotter.domain.scoring import NO_RESULT, GradedCell, MeasuredCell, PipelineData, Scorer, ScoringFormulaError
from promptpotter.domain.scoring_spec import CRITERION_BASE, anchored_criterion_dials
from promptpotter.infrastructure.store.archive_queries import sample_fold_rows


class _WireCell(NamedTuple):
    banked: dict[str, Any]
    stale: dict[str, Any]
    answered: MeasuredCell
    plain: Scorer
    composed: Scorer
    channels: Callable[..., MeasuredCell]


@pytest.fixture
def wire_cell() -> _WireCell:
    """A banked cell's wire under a stale grade, and the formulas that regrade it."""
    banked = {
        "sample_key": "k7",
        "query": "q",
        "ground_truth": "a",
        "predicted": "b",
        "error": "ran past its envelope",
        "error_category": "HALTED",
        "pipeline_data": {
            "terminal_node": "solve",
            "step_tokens": {"solve": {"input": 692, "output": 8, "estimated": False}},
            "step_timings": {"solve": 1.5},
            "total_time": 2.0,
            "env_reward": 0.25,
        },
        "cached": True,
        "answer": "file.a1",
    }
    stale = {"fitness": 1.0, "objective": 1.0, "unscored": "an older formula's"}
    plain = scorer_of("env_reward", verifier_graded=True)
    answered = MeasuredCell.from_wire({**banked, **stale, "error": None, "error_category": None})
    composed = scorer_of("skill_opened", "fitness * 0.5", verifier_graded=True)

    def channels(error: str | None = None, **reads: float) -> MeasuredCell:
        fault: dict[str, Any] = {"error_category": "SERVER"} if error else {}
        cell: dict[str, Any] = {"query": "q", "ground_truth": "", "predicted": "p", "error": error}
        return measurement(0, None, pipeline_data=reads, **cell, **fault).facts

    return _WireCell(banked, stale, answered, plain, composed, channels)


def test_a_cell_read_off_the_wire_keeps_its_facts_and_drops_any_grade_it_arrived_with(wire_cell: _WireCell) -> None:
    banked, stale, *_ = wire_cell
    facts = MeasuredCell.from_wire({**banked, **stale})
    assert facts.wire() == banked, "a fact was lost, or a grade reached the facts"
    assert (facts.cost_s, facts.elapsed_s, facts.shown_s) == (1.5, 2.0, 1.5), (
        "latency reads the step timings, the elapsed the total"
    )


def test_a_cell_naming_a_category_this_build_does_not_know_is_refused_never_charged(wire_cell: _WireCell) -> None:
    banked, *_ = wire_cell
    with pytest.raises(ValueError, match="NEWER_CATEGORY"):
        MeasuredCell.from_wire({**banked, "error": "e", "error_category": "NEWER_CATEGORY"})


def test_a_replys_lines_rank_only_under_the_formula_reading_them(wire_cell: _WireCell) -> None:
    answered = wire_cell.answered

    def replied(predicted: str, *ranking: str) -> MeasuredCell:
        pipeline = dataclasses.replace(answered.pipeline, result_ranking=ranking)
        return dataclasses.replace(answered, predicted=predicted, pipeline=pipeline)

    blob, ranked = replied("Weigh it.\n**a**", "Weigh it.\n**a**"), replied("x", "x", "a")
    readings = [
        (read.ground_truth_rank, read.n_candidates, read.fitness)
        for formula, row in (
            ("label_match(predicted, ground_truth)", blob),
            ("list_rr(predicted, ground_truth)", blob),
            ("label_match(predicted, ground_truth)", ranked),
            ("rr(ground_truth_rank)", ranked),
        )
        for read in [scorer_of(formula).grade(row).grade]
    ]
    assert readings == [(None, None, 1.0), (2, 2, 0.5), (2, 2, 0.0), (2, 2, 0.5)], (
        "a reply's lines rank only under the formula reading them; the backend's ranking always"
    )


def test_grading_writes_no_fact_and_a_regrade_reads_only_its_own_formula(wire_cell: _WireCell) -> None:
    _, _, _, plain, composed, channels = wire_cell
    both = channels(skill_opened=1.0, env_reward=0.25)
    as_banked = json.dumps(both.wire(), sort_keys=True)
    first = composed.grade(both)
    assert json.dumps(both.wire(), sort_keys=True) == as_banked, "grading wrote into the facts"
    assert (first.grade.fitness, first.grade.objective, first.scored) == (1.0, 0.5, True)
    second = plain.grade(first.facts)
    assert (second.grade.fitness, second.grade.objective) == (0.25, 0.25), "a regrade read the formula before it"
    assert (first.grade.fitness, first.grade.objective) == (1.0, 0.5), "a regrade moved the record it was taken from"
    ordered = scorer_of("1.0", "fitness * (0.85 + 0.15 * skill_opened)", verifier_graded=True).grade(
        channels(skill_opened=0.0)
    )
    assert (ordered.grade.fitness, ordered.grade.objective) == (1.0, 0.85), (
        "the stamps are ORDERED: a composite naming `fitness` reads the one just landed"
    )


def test_a_cell_the_formula_cannot_grade_is_unscored_and_a_regrade_recovers_it(wire_cell: _WireCell) -> None:
    _, _, _, plain, composed, channels = wire_cell
    # UNSCORED is a third state: ERRORED would stamp 0.0 and abandon the candidate's whole walk.
    first = composed.grade(channels(skill_opened=1.0, env_reward=0.25))
    unread = composed.grade(channels(env_reward=1.0))
    assert (unread.grade.fitness, unread.grade.objective, unread.scored) == (None, None, False)
    assert not unread.facts.errored and unread.facts.error_category is None, (
        "a cell the formula cannot grade is no fault of the backend"
    )
    assert first.scored and not unread.scored, "an unscored cell entered the mean"
    recovered = plain.grade(unread.facts)
    assert (recovered.grade.fitness, recovered.scored) == (1.0, True), "a regrade recovers it"


def test_a_formula_that_raises_halts_loud_and_an_errored_row_never_evaluates_it(wire_cell: _WireCell) -> None:
    channels = wire_cell.channels
    raising = scorer_of("1.0 / tokens", verifier_graded=True)
    with pytest.raises(ScoringFormulaError):
        raising.grade(channels(tokens=0.0))
    errored = raising.grade(channels("HTTP 502", tokens=0.0))
    assert (errored.grade.fitness, errored.grade.objective, errored.scored) == (0.0, 0.0, False), (
        "an errored row is graded 0.0 without evaluating a formula that would raise on it"
    )


def test_formula_arithmetic_is_on_floats_so_a_tenant_buys_no_unbounded_cpu_or_memory(wire_cell: _WireCell) -> None:
    channels = wire_cell.channels
    for formula in ("'x' * 10**10", "abs('x')", "label_match(predicted, 'x' * 10**10)"):
        with pytest.raises(ScoringFormulaError):
            scorer_of(formula)
    for formula in ("9**9**9", "pow(9, pow(9, 9))", "predicted * 10**10", "-predicted"):
        with pytest.raises(ScoringFormulaError):
            scorer_of(formula).grade(channels())
    halved = scorer_of("label_match(predicted, 'p') * 2**-1")
    assert halved.grade(channels()).grade.fitness == 0.5, "a helper's string argument or float arithmetic was refused"


class _TokenCells(NamedTuple):
    solve: Callable[..., MeasuredCell]
    per_sample: str
    per_cell: str


@pytest.fixture
def token_cells() -> _TokenCells:
    """A `solve` cell priced by its tokens, and the per-sample and per-cell formulas grading it."""

    def solve(sid: int, said: str, tokens: int, usd: dict[str, float] | None = None, **wire: Any) -> MeasuredCell:
        steps = {"solve": {"input": tokens, "output": 0, **(usd or {})}}
        cell: dict[str, Any] = {"query": "q", "predicted": said, "ground_truth": "a", "error": None}
        return measurement(sid, None, pipeline_data={"step_tokens": steps}, **cell, **wire).facts

    return _TokenCells(
        solve, "label_match(predicted, ground_truth)", "fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))"
    )


def test_a_dial_reads_its_term_against_the_origin_and_never_sums_a_raw_unit(token_cells: _TokenCells) -> None:
    solve, per_sample, _ = token_cells

    def composite(scorer: Scorer, *cells: MeasuredCell) -> float | None:
        return compute_composite_fitness(scorer.sheet(cells), scorer, _LLM_ONLY).composite_fitness

    core = CELL_TERMS
    anchors = origin_anchors(
        sheet(GradedCell.from_wire(solve(0, said, t).wire()) for said, t in (("a", 600), ("b", 784))), core
    )
    assert anchors["tokens"] == pytest.approx(692.0), "the anchor is the origin's mean"
    dialled = scorer_of(per_sample, realize_dials(parse_dials("tokens=0.08, latency=0", core), anchors, core))
    for tokens, expected in ((692, 1.0), (6920, 0.92 + 0.08 * 0.1), (100, 1.0)):
        assert composite(dialled, solve(0, "a", tokens)) == pytest.approx(expected), (
            f"a hit at {tokens} tokens reads its tokens against the origin's"
        )
    read_back = anchored_criterion_dials(
        realize_dials(parse_dials("tokens=0.08,cached=0.1,errored=0.2", core), anchors, core)
    )
    assert read_back is not None and read_back["tokens"].anchor == pytest.approx(692.0)
    assert {name: dial.weight for name, dial in read_back.items()} == {"tokens": 0.08, "cached": 0.1, "errored": 0.2}, (
        "a dial reads back at the weight it was spelled"
    )
    assert anchored_criterion_dials("0.9 * fitness + 0.1 * (1 - tokens)") is None, "a hand-written formula is no dial"


def test_a_miss_is_charged_its_cost_and_a_solved_cell_scores_its_composite(token_cells: _TokenCells) -> None:
    solve, per_sample, per_cell = token_cells
    charged = scorer_of(per_sample, per_cell)
    walked = charged.sheet(
        [
            solve(0, "a", 692),
            solve(1, "a", 2076),
            solve(2, "b", 692),
            solve(3, "b", 2076),
            solve(4, "b", 20760, error_category="SERVER"),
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

    solved = objectives(*(solve(i, "a", t) for i, t in enumerate((100, 692, 1000, 2076, 10**7))))
    assert solved[0] == solved[1] and solved[1:] == sorted(set(solved[1:]), reverse=True)
    costliest_hit, cheapest_miss = objectives(solve(0, "a", 10**7), solve(1, "b", 100))
    assert costliest_hit > cheapest_miss, "length made a miss outscore a hit"
    long_perfect = objectives(*(solve(i, "a", 10**6) for i in range(4)))
    short_half = objectives(*(solve(i, "ab"[i % 2], 100) for i in range(4)))
    assert sum(long_perfect) > sum(short_half), "length outranked a 2x accuracy gap"
    by_cost = scorer_of(per_sample, "fitness / (1.0 + cost)")
    at_rate, billed = by_cost.sheet(
        [solve(0, "a", 692, {"rate_priced_usd": 1.0}), solve(0, "a", 692, {"cost_usd": 3.0})]
    )
    assert (at_rate.grade.objective, billed.grade.objective) == (0.5, 0.25), (
        "a cost term reads the provider's bill, else our rate's price"
    )
    assert "cost" not in cell_channels_of(solve(0, "a", 692), None), (
        "most cells report no dollars, and an unpriced cell has no cost term"
    )
    assert "cost" not in cell_channels_of(solve(0, "a", 692, cost=9.0), None), (
        "a dataset observation named for a core channel filled it, undeclared"
    )


def test_the_scorer_id_names_the_grading_function(token_cells: _TokenCells, monkeypatch: pytest.MonkeyPatch) -> None:
    # A ruler must never pool grades across two grading functions.
    solve, per_sample, per_cell = token_cells
    defaulted = scorer_of(per_sample, None).grade(solve(2, "b", 692))
    assert defaulted.grade.objective == 0.0, "only a DECLARED cell formula charges a miss"
    assert auto_scorer_id(per_sample, None, judge_instrument=None) != auto_scorer_id(
        per_sample, CRITERION_BASE, judge_instrument=None
    ), "the id, never the text, names the grader"
    before = auto_scorer_id(per_sample, per_cell, judge_instrument=None)
    assert auto_scorer_id(per_sample, per_cell, judge_instrument="a judge") != before, (
        "one text over two graders is two"
    )
    monkeypatch.setattr(compiler, "MISS_COST_SHARE", 0.3)
    assert auto_scorer_id(per_sample, per_cell, judge_instrument=None) != before, (
        "the miss share is half the grading function"
    )


def test_a_judge_never_grades_or_bills_a_cell_whose_answer_is_the_no_result_sentinel(offline: Router) -> None:
    offline.llm.says = lambda _body: "A"
    # A cell that RAN and left a trace, so the no-trace arm cannot be what fired.
    traced = MeasuredCell(
        sample_key="k0",
        predicted=NO_RESULT,
        pipeline=PipelineData(reasoning_trace="searched the docs, found the founding date"),
    )
    spec = JudgeSpec(
        name="answer_grounding", stages=[JudgeStage(role="grade", temperature=0.0, model="m", provider="openai")]
    )

    async def grounded() -> JudgeVerdict:
        return await ANSWER_GROUNDING.grade(spec, traced)

    verdict = asyncio.run(grounded())
    assert verdict.score is None, f"a sentinel answer was graded as {verdict.label!r}"
    billed = offline.llm.sent
    assert billed == [], f"a cell with no answer was billed a grading: {billed}"


async def test_a_connectors_declaration_rides_the_draw_every_reader_compiles_under(world: World) -> None:
    # A reader holding no `Resolution` compiled another scale than the run, so a merge refused.
    declared = frozenset({"env_reward"})
    declaring = fake_connector("declaring", two_valued_observations=lambda _panel: declared)
    async with world.opened(connector=declaring) as session:
        stores, opened = world.stores, session.bound_resolution.scorer.two_valued
        drawn = drawn_partition(stores.campaigns, session.hop)
        read = resolved(stores, stores.campaigns.campaign_cycle(session.hop))
    assert drawn.two_valued_observations == declared, "the draw filed another declaration"
    assert read.scorer.two_valued == opened, "a read off records compiled another scale"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_reading_filed_under_another_revision_is_never_read_as_this_graders(
    world: World, line: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # `compiler.py::auto_scorer_id` holds each called matcher's contract revision (`matchers.py::contract_revisions`).
    # `line` ran under `label_match` at its first contract. Its next one reads every reply a miss.
    adopted, (hop, was) = world.adopt(line), line.made
    stores = adopted.stores
    records = adopted.records(hop)
    cells = [r.result.facts for r in records if isinstance(r, SampleScoredRecord)]
    filed = stores.archive.answer(next(c.answer for c in cells if c.answer is not None))
    assert filed is not None

    def reader() -> Scorer:
        """The grader a read compiles for a filed answer: its filed formula, under the matcher as it stands."""
        return graded_scorer(filed.grading, verifier_graded=False, two_valued_observations=frozenset())

    assert reader().id == was.id, "guard: the line's answers are filed under another formula than its grader's"
    sheet = was.sheet(cells)
    then = mask_reading(sheet, was)
    revise_matcher(monkeypatch, "label_match", revision=2, score=lambda *_: 0.0)
    now = reader()
    assert now.id != was.id, "a matcher's changed contract kept its grader's id"

    bank = stores.tenant_datasets.labelled(DATASET)
    assert bank is not None
    every = frozenset(bank.position_of.values())
    for scorer in (was, now):
        assert SampleIndex.ensure_for(stores, scorer=scorer, bank=bank, sample_ids=every) is not None
        folded = sample_fold_rows(stores, dataset_hash=bank.dataset_hash)
        assert folded and {row.fk for row in folded} == {scorer.id}, "the sample fold carried another grader's rows"

    reach = RulerReach(version=stores.ruler.version(), own=None)
    spans = {fold.scope for fold in stores.ruler._folds() if fold is not None}
    assert {scope.scorer for scope in spans} == {was.id}, "guard: the line folded no ruler line under its grader"
    for scope in spans:
        assert stores.ruler.rows(scope, reach), "guard"
        assert stores.ruler.rows(RulerScope(scorer=now.id, dataset=scope.dataset), reach) == [], (
            "a δ fit under the revised grader read rows the old one graded"
        )

    passes = [r.verification for r in records if isinstance(r, PassGradedRecord)]
    held = [p for p in passes if p.answers(p.sp_hash, p.sample_keys, was.id)]
    assert held and not any(p.answers(p.sp_hash, p.sample_keys, now.id) for p in held), (
        "a pass filed under the old grader answered for the revised one, so it is never re-read"
    )

    regraded = mask_reading(sheet, now)
    assert then is not None and regraded is not None and then.fitness and regraded.fitness == 0.0, (
        "a sheet graded under the old id was read as the revised grader's, never re-graded from its answers"
    )
