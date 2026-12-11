"""`domain/cycle_state.py`: a pass's standing cell and the bench bracket are folds of what was filed."""

from factories import measurement, pipeline_schema, scorer_of

from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.records.passes import FoldBasisRecord, SampleScoredRecord
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.records.run_wiring import BenchOpenFold, RunWiringRecord
from promptpotter.domain.spend import Budget
from promptpotter.shared.measurement_context import MeasurementRole


def _wiring() -> RunWiringRecord:
    return RunWiringRecord(
        round_walk_cells_ceiling=1,
        display_metric="fitness",
        elects_on="fitness",
        max_cells_in_flight=1,
        measured_unit="sample",
        measurement_node="l1_score",
        budget=Budget(),
        optimizer_limits=[],
        defaults_drift=None,
        backend_revision=None,
    )


def test_a_bench_bracket_a_pass_died_inside_is_closed_by_its_runs_next_wiring() -> None:
    enter = PhaseRecord(phase=CampaignPhase.BENCH, step="enter")
    leave = PhaseRecord(phase=CampaignPhase.BENCH, step="exit")
    runs: list[tuple[list[PhaseRecord | RunWiringRecord], bool]] = [
        ([enter], True),
        ([enter, leave], False),
        ([enter, _wiring()], False),
        ([enter, _wiring(), enter], True),
    ]
    for lines, open_ in runs:
        fold = BenchOpenFold()
        for line in lines:
            fold.feed(line)
        assert fold.value() is open_, [type(line).__name__ for line in lines]


def test_a_pass_cell_refiled_worse_stands_on_its_graded_fill_never_its_last_line() -> None:
    state = CycleState()
    state.feed(FoldBasisRecord(basis=FoldBasis.of(scorer_of(), pipeline_schema([]))))

    def scored(fitness: float | None, answer: str) -> SampleScoredRecord:
        cell = measurement(3, fitness, answer=answer, sample_key="k3")
        return SampleScoredRecord(
            round=1, individual_id="c1", role=MeasurementRole.BENCH, walk=None, draw=None, position=3, result=cell
        )

    state.feed(scored(1.0, "a.1"))
    state.feed(scored(None, "a.2"))
    [standing] = state.standing.passes[1, "c1", MeasurementRole.BENCH].addresses()
    assert standing[1] == "a.1", "the scored row stands over a later unscored line"
