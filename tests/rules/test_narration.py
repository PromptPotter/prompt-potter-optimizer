"""Rules of the ledger's narration (`domain/narration.py::Narration`): what a re-entered round's arm folds."""

import pytest
from factories import arm_state, evaluator_over, pipeline_schema

from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.narration import Narration
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.passes import SampleScoredRecord
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.scoring import GradedCell
from promptpotter.shared.measurement_context import MeasurementRole


def test_a_reentered_rounds_arm_folds_only_its_new_walk() -> None:
    # A rewind re-enters round 1: every live fold reads the retraction off its record, so the arm a resume
    # re-announces folds none of the cells of the pass the rewind retracted.
    walk = ArmRecord(
        round=1, arm=ArmKey("c1"), state=arm_state("c1", position=ArmPosition(round=1, idx=0, total=1)), fold=None
    )
    cell = SampleScoredRecord(
        round=1,
        individual_id="c1",
        role=MeasurementRole.PANEL,
        walk=0,
        draw="own",
        position=0,
        result=GradedCell.from_wire({"sample_key": "k0", "answer": "a"}),
    )
    basis = FoldBasis(evaluator=evaluator_over().facts, chain=pipeline_schema([]))
    folds = Narration()
    folds.announce(walk)
    folds.take(cell, basis)
    assert folds.fold(1, walk.arm) is not None, "guard: the walked cell never folded"
    folds.enter(1, 1)
    with pytest.raises(LookupError):
        folds.take(cell, basis)
    folds.announce(walk)
    assert folds.fold(1, walk.arm) is None, "a re-announced arm folded the cells of the pass a rewind retracted"
