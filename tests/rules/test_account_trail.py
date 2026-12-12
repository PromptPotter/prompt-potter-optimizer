"""A command as the account trail names it (`infrastructure/store/account_trail.py::command_what`)."""

from promptpotter.domain.command_events import CommandStatus
from promptpotter.infrastructure.store.account_trail import command_what


def test_a_command_reads_as_its_kind_only_where_it_acted_stands_or_still_acts() -> None:
    # (its status as the log folds it, whether its end kept a refusal) -> the trail's words.
    rows: tuple[tuple[CommandStatus, bool, str], ...] = (
        ("applied", False, "pause"),
        ("accepted", False, "pause"),
        ("filed", False, "pause"),
        ("rejected", True, "pause refused"),
        ("rejected", False, "pause failed"),
        ("voided", False, "pause voided"),
        ("cancelled", False, "pause cancelled"),
    )
    for status, refused, said in rows:
        assert command_what("pause", status, refused) == said, (status, refused)
