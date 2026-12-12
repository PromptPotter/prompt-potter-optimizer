"""`infrastructure/store/command_log.py`: what a commanded stop says, off the ask the log folds."""

from promptpotter.domain.command_payloads import ReasonedPayload
from promptpotter.infrastructure.store.command_log import PauseAsk
from promptpotter.shared.identity import Principal


def test_a_commanded_stop_says_its_commands_reason_and_author() -> None:
    # A run's `StopReading.detail` and its pause's stop read this; a cancel's reason is its target's.
    asker = Principal("default", "default")
    rows = [
        (PauseAsk("c1", asker, "now", "job", "x"), "x (pause by default)"),
        (PauseAsk("c1", asker, "now", "job"), "pause by default"),
        (PauseAsk("c1", asker, "now", None, cancels=True), "cancel by default"),
    ]
    for ask, said in rows:
        assert ask.said == said, ask
    # The reason a command files is one line: a stop's words never break across two.
    assert ReasonedPayload(reason=" a\n b ").reason == "a b" and ReasonedPayload(reason=" \n").reason == ""
