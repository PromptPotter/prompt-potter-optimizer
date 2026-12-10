"""A round's file is due where its standing close is not the one the file holds
(`application/scoring/closed_rounds.py::files_due`)."""

from typing import Any

from promptpotter.application.scoring.closed_rounds import files_due


def test_a_round_file_is_written_where_its_close_moved_and_unlinked_where_it_stands_no_more() -> None:
    # own, landed (round -> close offset), on disk, written (None: the first sync), the landing line
    # -> stale, due, kept
    rows: list[tuple[Any, ...]] = [
        ({0, 1}, {0: 5, 1: 9}, {0, 1}, None, 9, set(), [1], {0: 5}),
        ({0}, {0: 5}, {0, 1}, {0: 5, 1: 9}, 12, {1}, [], {0: 5}),
        ({0, 1}, {0: 5, 1: 14}, {0, 1}, {0: 5, 1: 9}, 14, set(), [1], {0: 5, 1: 9}),
        ({0}, {0: 5}, set(), None, 20, set(), [0], {}),
        ({0, 1}, {0: 5}, {0}, {0: 5}, 20, set(), [], {0: 5}),
    ]
    for own, landed, on_disk, written, at, *expected in rows:
        got = files_due(own, landed, on_disk, written, at)
        assert got == tuple(expected), f"{own=} {landed=} {on_disk=} {written=}: {got}"
