"""Served reads (`evidence/`): what a view serves off what the world ran."""

import pytest
from world import Shared

from promptpotter.application.evidence.comparison import ComparabilityReason, comparability, replicates
from promptpotter.application.evidence.grid import levels_by_subject
from promptpotter.application.evidence.read import select_evidence
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.domain.cycle_paths import Subject

# Two subjects compare when they measured the same bank


@pytest.mark.usefixtures("optimizing_memory")
def test_subjects_compare_on_the_bank_they_measured_never_its_name(ran_24: Shared) -> None:
    # Two names on one bank read `datasets_differ`, so `evidence <dataset>` refused its own pool.
    hop = ran_24.made
    with ran_24.reading() as stores:
        [read] = select_evidence(stores, subjects=[Subject(hop.campaign_id)]).subjects

    def twin(**moved: object) -> SubjectReading:
        return read.model_copy(update={"key": "twin", **moved})

    def reason_of(*rows: SubjectReading) -> ComparabilityReason:
        with ran_24.reading() as stores:
            return comparability(stores, list(rows)).reason

    campaign_of = {read.key: hop.campaign_id, "twin": "twin"}

    alone = reason_of(read)
    cases: list[tuple[dict[str, object], ComparabilityReason, int, bool]] = [
        # moved on the twin -> the selection's reason, its replicate arms, a dataset factor
        ({"cycle": read.cycle.model_copy(update={"dataset_name": "relabelled"})}, alone, 1, False),
        ({"cycle": read.cycle.model_copy(update={"dataset_hash": "another-bank"})}, "datasets_differ", 0, True),
        ({"models": {"n": "another-model"}}, alone, 0, False),
    ]
    for moved, reason, n_replicates, factor in cases:
        rows = [read, twin(**moved)]
        assert reason_of(*rows) == reason, f"{moved}: {reason_of(*rows)}"
        assert len(replicates(rows, campaign_of)) == n_replicates, f"{moved}: {replicates(rows, campaign_of)}"
        levels = levels_by_subject(rows, {})
        assert ("dataset" in levels[read.key]) == factor, f"{moved}: {levels}"
