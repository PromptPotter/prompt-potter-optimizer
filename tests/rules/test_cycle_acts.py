"""A loop press's end (`application/commands/cycle_acts.py::accepted_standing`)."""

from promptpotter.application.commands.cycle_acts import accepted_standing
from promptpotter.domain.command_effects import StandingEffect
from promptpotter.shared.errors import ConflictError


def test_a_loop_press_stands_on_the_hold_of_its_ask_or_is_refused_where_no_run_takes_it() -> None:
    # (hold of its ask, its kind's refusal at the act, its unheld sentence) -> the sentence refused, else the stamp.
    for hold, refusal, unheld, expected in (
        (None, "", "no run", "no run"),
        ("job-0", "", "no run", "job-0"),
        (None, "", "", None),
        ("job-0", "not walking", "no run", "not walking"),
        (None, "not walking", "no run", "not walking"),
    ):
        try:
            handled = accepted_standing(hold, refusal, unheld)
        except ConflictError as refused:
            assert str(refused) == expected, (hold, refusal, unheld)
            continue
        assert (handled.ack, handled.effect) == ("accepted", StandingEffect(hold=expected)), (hold, refusal, unheld)
