"""A walk's places around its cursor (`application/served_dashboard.py::walk_place`, `sample_walk`): the
server's closed set, one per row, so no surface words a place in the walk itself."""

from promptpotter.application.served_dashboard import WALK_PLACE_LABELS, sample_walk, walk_place


def test_a_walk_names_each_row_by_its_place_around_the_cursor() -> None:
    cursor = 3
    places = [walk_place(at, cursor) for at in range(7)]
    assert places == ["measured", "measured", "just_measured", "now", "next", "queued", "queued"]
    assert set(places) == set(WALK_PLACE_LABELS), "a place the walk serves has no word, or a word no place"
    assert [walk_place(at, 0) for at in range(2)] == ["now", "next"], "a walk at its first row has none behind it"


def test_a_served_walk_holds_one_place_per_row_its_cursor_on_the_first_cell_out() -> None:
    # (taken, out) -> (ids, cursor); a cell out that was taken already is one row, not two.
    table = [
        ([], [4, 9], [4, 9], 0),
        ([7, 2], [5], [7, 2, 5], 2),
        ([7, 2], [2, 5], [7, 2, 5], 1),
        ([1, 2, 3], [8, 6, 0], [1, 2, 3, 8, 6, 0], 3),
    ]
    for taken, out, ids, cursor in table:
        walk = sample_walk(taken, out, "k")
        assert (walk.ids, walk.cursor) == (ids, cursor), (taken, out)
        assert walk.places == [walk_place(at, cursor) for at in range(len(ids))], f"{taken}+{out} served {walk.places}"
