"""`domain/arms.py::gene_sources`: where a child's moved loci may have come from, matched once at its proposal."""

from factories import prompted

from promptpotter.domain.arms import gene_sources
from promptpotter.domain.opt_search_point import IndividualLineage, OptSearchPoint
from promptpotter.domain.paired_reading import ArmKey, RoundArm


def test_a_moved_locus_names_the_earlier_candidate_closer_to_it_than_its_parent_the_later_at_a_tie() -> None:
    # A source named for a candidate no closer than the parent draws a descent the child never had.
    parent = prompted(task="sort the list ascending", tone="plain")
    near = prompted(task="rank every answer by its evidence", tone="plain")
    far = prompted(task="zzzz", tone="plain")
    moved = prompted(task="rank each answer by its evidence", tone="plain")
    child = moved.model_copy(update={"lineage": IndividualLineage(parent_ids=[parent.id])})
    at = {p.id: (RoundArm(round=n, arm=ArmKey(p.id)), p) for n, p in enumerate([parent, far, near])}
    again = {**at, "twin": (RoundArm(round=9, arm=ArmKey("twin")), near)}
    table: list[tuple[str, dict[str, tuple[RoundArm, OptSearchPoint]], OptSearchPoint, list[tuple[str, int]]]] = [
        ("the closest earlier candidate past the parent", at, child, [("solve.task", 2)]),
        ("of two as close, the later round's", again, child, [("solve.task", 9)]),
        ("none where the parent is the closest", {parent.id: at[parent.id], far.id: at[far.id]}, child, []),
        ("none for a child whose parent no round before it holds", {near.id: at[near.id]}, child, []),
        ("none for an origin", at, moved, []),
    ]
    for case, earlier, individual, expected in table:
        got = gene_sources(individual, earlier)
        assert [(m.locus, m.source.round) for m in got] == expected, case
    [match] = gene_sources(child, at)
    assert 0.5 < match.similarity < 1.0, "the similarity filed is the matched one, rounded"
