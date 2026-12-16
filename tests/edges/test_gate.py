"""What the gate refuses: an offline leg serving a number its records do not file
(`tests/journeys/served_leg.py::INVARIANTS`)."""

import asyncio

import pytest
from journeys.served_leg import ServedLeg, counted_as_drawn
from world import Shared

from promptpotter.domain.arm_reading import ArmSamples
from promptpotter.domain.arms import ArmState
from promptpotter.domain.cell_fold import ScoreSummary


# A leg whose stores serve a number its records do not file fails its journey fact.
def test_a_leg_serving_otherwise_than_filed_fails(ran_24: Shared, monkeypatch: pytest.MonkeyPatch) -> None:
    def said() -> list[str]:
        with ran_24.reading() as stores:
            return list(counted_as_drawn(asyncio.run(ServedLeg.read(stores))))

    assert said() == []
    own = ArmSamples.of

    def of_another(arm: ArmState, fold: ScoreSummary | None, caught: int) -> ArmSamples:
        return own(arm, fold, caught).model_copy(update={"own": 99})

    monkeypatch.setattr(ArmSamples, "of", of_another)
    assert said()
