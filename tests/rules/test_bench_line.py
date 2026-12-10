"""A bench line's reading and a selection pass's roster and set-aside
(`application/bench/line.py::read_bench`, `domain/verification.py::BenchPasses`)."""

import pytest

from promptpotter.application.bench import line as line_bench
from promptpotter.domain.paired_reading import ArmKey, ArmName
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.verification import BenchPass, BenchPasses


def test_a_moved_member_is_banked_unsent_and_the_roster_sends_the_rest_in_order() -> None:
    sp = JobSearchPoint(prompt_fields={"n": {"f": "x"}})
    adopted = {"a": "A", "b": "B", "c": "C"}
    # rebuilt (a text is a moved point's refusal), answered -> sent in order, refused
    rows: list[tuple[dict[str, JobSearchPoint | str], set[str], list[str], dict[str, str]]] = [
        ({"a": sp, "b": sp, "c": sp}, set(), ["A", "B", "C"], {}),
        ({"a": sp, "b": "moved", "c": sp}, set(), ["A", "C"], {"b": "moved"}),
        ({"a": "moved", "b": "gone", "c": sp}, set(), ["C"], {"a": "moved", "b": "gone"}),
        ({"a": sp, "b": sp, "c": sp}, {"b"}, ["A", "C"], {}),
    ]
    for rebuilt, answered, sent, refused in rows:
        sends, got = line_bench.selection_sends(adopted, rebuilt, answered)
        assert ([member for member, _ in sends], got) == (sent, refused), f"{rebuilt} {answered}"


def test_a_selection_pass_replaces_only_its_own_and_a_later_pass_clears_its_refusal() -> None:
    def taken(key: str) -> BenchPass:
        arm = ArmName(key=ArmKey(key), round=1, label="C1")
        return BenchPass(arm=arm, sp_hash=key, cells=[], sample_keys=["s"], stop=None, scorer_id="", reads_before=0)

    held, mine = taken("held"), taken("mine")
    banked = BenchPasses(
        tolerance=0,
        origin=taken("origin"),
        reserve_usd=0.0,
        reserve_tokens=0,
        selections={"held": held},
        refused={"mine": "moved", "other": "gone"},
    )
    for refusal, refused in ((None, {"other": "gone"}), ("again", {"other": "gone", "mine": "again"})):
        after = banked.with_selection(mine, refusal)
        assert after.selections == {"held": held, "mine": mine}, "a held pass beside it was dropped"
        assert after.selections["held"] is held and after.refused == refused, refusal


def test_a_selection_pass_sets_aside_its_rows_at_the_mean_and_one_dearest_cell_per_pass() -> None:
    # passes, the costs its origin's cells read -> the set-aside over 4 rows (`None`: none read)
    rows: list[tuple[int, list[float], float | None]] = [
        (1, [0.01, 0.03], 4 * 0.02 + 0.03),
        (2, [0.01, 0.03], 2 * (4 * 0.02 + 0.03)),
        (0, [0.01], 0.0),
        (1, [], None),
    ]
    for passes, costs, expected in rows:
        got = line_bench.selection_set_aside(passes, 4, costs)
        assert got == expected or got == pytest.approx(expected), f"{passes} {costs}: {got}"
