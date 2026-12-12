"""A loop press's end (`application/commands/cycle_acts.py::accepted_standing`)."""

from promptpotter.application.commands.cycle_acts import accepted_standing
from promptpotter.domain.command_effects import StandingEffect
from promptpotter.domain.phases import worded_refusal
from promptpotter.domain.refusal import Refusal, RefusalError

NO_RUN = worded_refusal("run_declined", "no run")
NOT_WALKING = worded_refusal("run_declined", "not walking")


def test_a_loop_press_stands_on_the_hold_of_its_ask_or_raises_its_kinds_refusal_whole() -> None:
    # (hold of its ask, its kind's refusal at the act, its unheld refusal) -> the refusal raised whole, else the stamp.
    rows: tuple[tuple[str | None, Refusal | None, Refusal | None, Refusal | StandingEffect], ...] = (
        (None, None, NO_RUN, NO_RUN),
        ("job-0", None, NO_RUN, StandingEffect(hold="job-0")),
        (None, None, None, StandingEffect(hold=None)),
        ("job-0", NOT_WALKING, NO_RUN, NOT_WALKING),
        (None, NOT_WALKING, NO_RUN, NOT_WALKING),
    )
    for hold, refusal, unheld, expected in rows:
        try:
            handled = accepted_standing(hold, refusal, unheld)
        except RefusalError as refused:
            assert refused.refusal == expected, (hold, refusal, unheld)
            continue
        assert (handled.ack, handled.effect) == ("accepted", expected), (hold, refusal, unheld)
