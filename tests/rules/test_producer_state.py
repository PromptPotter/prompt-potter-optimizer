"""Only a producer that stopped appending while it owes the run pins a line
(`promptpotter/domain/said.py`)."""

from promptpotter.domain.phases import PRODUCER_STATE_INFO, ProducerState
from promptpotter.domain.said import pins


def test_only_a_producer_that_stopped_appending_while_it_still_owes_the_run_pins_a_line() -> None:
    for state in ProducerState:
        raises = state in {ProducerState.WEDGED, ProducerState.SILENT}
        assert pins(PRODUCER_STATE_INFO[state].tone) == raises, f"{state}: {raises}"
